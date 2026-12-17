"""Runtime of the generated CDIF Pydantic models (cdifm2t, specification section 6, PY-02).

Hand-written and copied unchanged next to the generated profile modules. It holds the JSON-LD value types, the
`@type` discriminator, the rule interpreter (PY-06, RT-09), the record-level checks (PY-15), the unselected properties
report (Q-29, PY-18, D88) with undeclared profile content (D91), `load` (PY-14), `validate_entry` (PY-10),
`unselected_properties`, `undeclared_properties`, `as_list` (PY-12) and `resolve` (PY-13). It depends only on Pydantic and the standard library.
"""
from __future__ import annotations

import importlib
import json
import re
import warnings
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Annotated, Any, Generic, TypeAlias, TypeVar

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictBool,
    StrictFloat,
    StrictInt,
    StringConstraints,
    TypeAdapter,
    ValidationError,
    ValidationInfo,
    model_validator,
)
from pydantic_core import PydanticCustomError

__all__ = [
    'Bool',
    'CdifRuleWarning',
    'CdifUndeclaredWarning',
    'CdifUnselectedWarning',
    'EntryError',
    'Forbidden',
    'IdRef',
    'Int',
    'LangString',
    'ListValue',
    'Node',
    'Number',
    'Str',
    'TypedLiteral',
    'as_list',
    'load',
    'pattern',
    'resolve',
    'undeclared_properties',
    'unselected_properties',
    'validate_entry',
]

T = TypeVar('T')

# --------------------------------------------------------------------------------------------- value types

Str: TypeAlias = Annotated[str, StringConstraints(min_length=1)]
Int: TypeAlias = StrictInt
Bool: TypeAlias = StrictBool
Number: TypeAlias = StrictInt | StrictFloat


class CdifRuleWarning(UserWarning):
    """A rule of severity warning does not hold (PY-06)."""


class CdifUnselectedWarning(UserWarning):
    """A property no CDIF profile selects, for review: a typo or an extension (D88); the record stays valid."""


class CdifUndeclaredWarning(UserWarning):
    """Undeclared profile content (D91): a property another CDIF profile selects but none of the entry point's profiles
    does, naming the profiles that select it, for review; the record stays valid."""


class EntryError(ValueError):
    """`validate_entry` or `load` rejected a record; `errors` lists (profile, location, message)."""

    def __init__(self, errors: list[tuple[str, str, str]]):
        self.errors = errors
        super().__init__('\n'.join(f'{p}: {loc or "/"}: {msg}' for p, loc, msg in errors))


def _no_null(data: Any) -> Any:
    if isinstance(data, dict):
        for k, v in data.items():
            if v is None:
                raise PydanticCustomError('cdif_null', 'JSON null is not a CDIF value ({key})', {'key': k})
    return data


class CdifModel(BaseModel):
    """Base of all generated models: open (PY-05), by name or alias (PY-03), Python regular expressions."""

    model_config = ConfigDict(extra='allow', populate_by_name=True, regex_engine='python-re', protected_namespaces=())

    @model_validator(mode='before')
    @classmethod
    def _cdif_no_null(cls, data: Any) -> Any:
        return _no_null(data)


class Node(CdifModel):
    """A node of the record: an ordinary, value or abstract class."""


class Data(CdifModel):
    """A structured value without identity and type (DataType)."""


class IdRef(BaseModel):
    """A reference to a node: `{"@id": "..."}` and nothing else."""

    model_config = ConfigDict(extra='forbid', populate_by_name=True)
    id: str = Field(alias='@id')


class LangString(BaseModel):
    """A language-tagged string `{"@value", "@language"}`; generated subclasses set the language pattern."""

    model_config = ConfigDict(extra='forbid', populate_by_name=True, regex_engine='python-re')
    value: Str = Field(alias='@value')
    language: str = Field(alias='@language')


class TypedLiteral(BaseModel):
    """A typed literal `{"@type", "@value"}`; generated subclasses fix the datatype."""

    model_config = ConfigDict(extra='allow', populate_by_name=True)
    type_: str = Field(alias='@type')
    value: Str = Field(alias='@value')


class ListValue(BaseModel, Generic[T]):
    """An ordered value `{"@list": [...]}`."""

    model_config = ConfigDict(extra='forbid', populate_by_name=True)
    items: list[T] = Field(alias='@list')


def _forbid(v: Any) -> None:
    raise PydanticCustomError('cdif_forbidden', 'the profile does not allow this property ([0..0])')


Forbidden: TypeAlias = Annotated[None, BeforeValidator(_forbid)]


def as_list(value: Any) -> list[Any]:
    """PY-12: the values of a property as a list, whatever the form (absent, single, array, `@list`)."""
    if value is None:
        return []
    if isinstance(value, ListValue):
        return list(value.items)
    if isinstance(value, dict) and set(value) == {'@list'}:
        return list(value['@list'])
    if isinstance(value, list):
        return value
    return [value]


def _key(v: Any) -> str:
    if isinstance(v, BaseModel):
        v = v.model_dump(by_alias=True, exclude_unset=True)
    return json.dumps(v, sort_keys=True)


def unique(values: list[T]) -> list[T]:
    """uniqueItems (D83 (4))."""
    keys = [_key(v) for v in values]
    if len(set(keys)) != len(keys):
        raise PydanticCustomError('cdif_unique', 'array items are not unique')
    return values


def list_len(lo: int, hi: int | None) -> Callable[[ListValue[T]], ListValue[T]]:
    def check(v: ListValue[T]) -> ListValue[T]:
        if len(v.items) < lo or (hi is not None and len(v.items) > hi):
            raise PydanticCustomError('cdif_list_len', '@list has {n} members, allowed {lo}..{hi}',
                                      {'n': len(v.items), 'lo': lo, 'hi': '*' if hi is None else hi})
        return v
    return check


def pattern(regex: str) -> Callable[[str], str]:
    """A JSON Schema `pattern`: the regular expression is searched in the string, not anchored."""
    rx = re.compile(regex)

    def check(v: str) -> str:
        if not rx.search(v):
            raise PydanticCustomError('cdif_pattern', 'does not match {pattern}', {'pattern': regex})
        return v
    return check


def has_types(*forms: tuple[str, ...]) -> Callable[[Any], Any]:
    """`@type` contains each of the class's Type values (each given as CURIE and IRI)."""
    def check(v: Any) -> Any:
        types = set(as_list(v))
        if not all(isinstance(t, str) for t in types):
            raise PydanticCustomError('cdif_type', '@type values are strings')
        for f in forms:
            if not types & set(f):
                raise PydanticCustomError('cdif_type', '@type does not contain {t}', {'t': f[0]})
        return v
    return check


TypeValue: TypeAlias = list[str]                    # PY-04, JS-15 (D97): @type is always an array

# --------------------------------------------------------------------------------------------- discriminator

Alt: TypeAlias = tuple[str, str, tuple[str, ...]]
"""(tag, kind, Type value forms); kinds: node, untyped, idref, lang, typed, literal, anynode, other."""


def pick(alts: tuple[Alt, ...]) -> Callable[[Any], str | None]:
    """PY-04: a callable discriminator over the `@type` array; None lets Pydantic report a union tag error."""
    tags = {a[0] for a in alts}
    kinds = {a[1]: a[0] for a in reversed(alts)}

    def tag(v: Any) -> str | None:
        if isinstance(v, BaseModel) and not isinstance(v, ListValue):
            name = type(v).__name__
            if name in tags:
                return name
            v = v.model_dump(by_alias=True, exclude_unset=True)
        if isinstance(v, dict):
            keys = set(v)
            if keys == {'@id'} and 'idref' in kinds:
                return kinds['idref']
            if '@language' in keys and 'lang' in kinds:
                return kinds['lang']
            if '@value' in keys:
                for t, k, f in alts:
                    if k == 'typed' and v.get('@type') in f:
                        return t
            if '@type' in keys:
                types = {x for x in as_list(v['@type']) if isinstance(x, str)}
                for t, k, f in alts:
                    if k == 'node' and types & set(f):
                        return t
            for k in ('untyped', 'anynode', 'other'):
                if k in kinds:
                    return kinds[k]
            return None
        if isinstance(v, list):
            return kinds.get('other')
        return kinds.get('literal', kinds.get('other'))
    return tag


# --------------------------------------------------------------------------------------------- record context

@dataclass
class Context:
    record: Any
    index: dict[str, dict[str, Any]]


def _walk_nodes(v: Any, loc: str = '') -> Iterable[tuple[str, dict[str, Any]]]:
    if isinstance(v, dict):
        yield loc, v
        for k, x in v.items():
            if k != '@context':
                yield from _walk_nodes(x, f'{loc}/{k}')
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from _walk_nodes(x, f'{loc}/{i}')


def _is_ref(v: Any) -> bool:
    return isinstance(v, dict) and set(v) == {'@id'}


def _is_node(v: Any) -> bool:
    return isinstance(v, dict) and '@id' in v and not _is_ref(v) and '@value' not in v and '@list' not in v


def context(record: Any) -> Context:
    index: dict[str, dict[str, Any]] = {}
    for _, n in _walk_nodes(record):
        if _is_node(n) and isinstance(n['@id'], str):
            index.setdefault(n['@id'], n)
    return Context(record, index)


def resolve(record: Any, ref: IdRef | Mapping[str, Any] | str) -> dict[str, Any] | None:
    """PY-13: the node of the record whose `@id` equals the reference; None if the record has none."""
    rid = ref.id if isinstance(ref, IdRef) else ref if isinstance(ref, str) else ref.get('@id')
    return context(record).index.get(str(rid))


def _ctx(info: ValidationInfo | None) -> Context | None:
    c = info.context if info is not None else None
    if isinstance(c, dict):
        x = c.get('cdif')
        return x if isinstance(x, Context) else None
    return None


# --------------------------------------------------------------------------------------------- rule interpreter
# Kleene logic: True, False, None (unknown). A rule fails only when its result is False. Without a record context
# a reference cannot be followed: it counts as unknown (RT-07); with one, an unresolvable reference is a node without
# properties, as SHACL sees it on a one-record graph (RT-09, Q-25).

Tri: TypeAlias = bool | None
Rule: TypeAlias = tuple[Any, ...]


def _not(a: Tri) -> Tri:
    return None if a is None else not a


def _and(xs: Iterable[Tri]) -> Tri:
    out: Tri = True
    for x in xs:
        if x is False:
            return False
        if x is None:
            out = None
    return out


def _or(xs: Iterable[Tri]) -> Tri:
    out: Tri = False
    for x in xs:
        if x is True:
            return True
        if x is None:
            out = None
    return out


_UNKNOWN = object()


def _deref(v: Any, ctx: Context | None) -> Any:
    if _is_ref(v):
        if ctx is None:
            return _UNKNOWN
        return ctx.index.get(v['@id'], {})
    return v


def _flat(raw: Any, ordered: bool) -> list[Any]:
    if raw is None:
        return []
    if isinstance(raw, dict) and set(raw) == {'@list'}:
        return list(raw['@list']) if isinstance(raw['@list'], list) else []
    if isinstance(raw, list):
        return raw
    return [raw]


def _values(focus: Any, path: Rule, ctx: Context | None) -> tuple[list[Any], bool]:
    """Values at the end of a path ('path', this, ((key, ordered), ...)); the bool says some were unreachable."""
    current = [focus]
    unknown = False
    for key, ordered in path[2]:
        nxt: list[Any] = []
        for v in current:
            n = _deref(v, ctx)
            if n is _UNKNOWN:
                unknown = True
            elif isinstance(n, dict):
                nxt += _flat(n.get(key), ordered)
        current = nxt
    return current, unknown


def _eq(a: Any, b: Any) -> bool:
    return isinstance(a, bool) == isinstance(b, bool) and a == b


def _lexical(v: Any) -> Any:
    return v.get('@value') if isinstance(v, dict) else v


def _ident(v: Any) -> Any:
    if isinstance(v, dict) and '@id' in v:
        return ('id', v['@id'])
    if isinstance(v, dict) and '@value' not in v:                # an embedded node without @id: a blank node, distinct (RT-12)
        return ('b', id(v))
    return ('v', json.dumps(_lexical(v), sort_keys=True))


def _types(n: Any) -> set[str]:
    return {t for t in as_list(n.get('@type')) if isinstance(t, str)} if isinstance(n, dict) else set()


def _match_value(v: Any, spec: Rule) -> bool:
    if spec[0] == 'id':
        return isinstance(v, dict) and v.get('@id') in spec[1]
    c = spec[1]
    return _eq(v, c) or (isinstance(v, dict) and '@value' in v and _eq(v['@value'], c))


def _all(vals: list[Any], unknown: bool, f: Callable[[Any], Tri]) -> Tri:
    r = _and(f(v) for v in vals)
    return None if r is True and unknown else r


def _some(vals: list[Any], unknown: bool, f: Callable[[Any], Tri]) -> Tri:
    r = _or(f(v) for v in vals)
    return None if r is False and unknown else r


def cond(c: Rule, focus: Any, ctx: Context | None) -> Tri:
    k = c[0]
    if k == 'true':
        return True
    if k == 'and':
        return _and(cond(x, focus, ctx) for x in c[1:])
    if k == 'or':
        return _or(cond(x, focus, ctx) for x in c[1:])
    if k == 'not':
        return _not(cond(c[1], focus, ctx))
    if k == 'literal':
        return not isinstance(focus, dict) or '@value' in focus
    if k == 'type':
        n = _deref(focus, ctx)
        return None if n is _UNKNOWN else bool(_types(n) & set(c[1]))
    vals, unknown = _values(focus, c[1], ctx)
    if k == 'present':
        return True if vals else (None if unknown else False)
    if k == 'absent':
        return False if vals else (None if unknown else True)
    if k == 'hasValue':
        return _some(vals, unknown, lambda v: _match_value(v, c[2]))
    if k == 'matches':
        return _all(vals, unknown, lambda v: pred(('matches', c[2]), v, ctx))
    raise ValueError(f'unknown condition {k}')


def _num(v: Any) -> float | None:
    x = _lexical(v)
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def pred(p: Rule, v: Any, ctx: Context | None) -> Tri:
    k = p[0]
    if k == 'not':
        return _not(pred(p[1], v, ctx))
    if k == 'matches':
        s = _lexical(v)
        return not isinstance(s, str) or re.search(p[1], s) is not None
    if k in ('between', 'atLeast', 'atMost'):
        x = _num(v)
        if x is None:
            return True
        lo = p[1] if k != 'atMost' else None
        hi = p[2] if k == 'between' else (p[1] if k == 'atMost' else None)
        return (lo is None or x >= lo) and (hi is None or x <= hi)
    if k == 'inNamespace':
        s = v.get('@id') if isinstance(v, dict) else v
        if isinstance(v, dict) and not isinstance(s, str):
            return False
        return not isinstance(s, str) or any(s.startswith(ns) for ns in p[1])
    if k == 'inScheme':
        n = _deref(v, ctx)
        if n is _UNKNOWN:
            return None
        schemes, unknown = _values(n, ('path', False, (('skos:inScheme', False),)), ctx)
        return _some(schemes, unknown, lambda s: isinstance(s, dict) and s.get('@id') in p[1])
    raise ValueError(f'unknown predicate {k}')


def _present_key(node: Any, key: str) -> bool:
    return isinstance(node, dict) and bool(_flat(node.get(key), False))


def effect(e: Rule, node: dict[str, Any], ctx: Context | None) -> Tri:
    k = e[0]
    if k == 'all':
        return _and(effect(x, node, ctx) for x in e[1])
    if k == 'holds':
        return cond(e[1], node, ctx)
    if k == 'requirement':
        return _and(cond(('present' if e[2] else 'absent', p), node, ctx) for p in e[1])
    if k == 'cardinality':
        out = []
        for p in e[1]:
            n = len(_values(node, p, ctx)[0])
            out.append(n >= e[2] and (e[3] is None or n <= e[3]))
        return _and(out)
    if k == 'restrictedTo':
        def allowed(v: Any) -> Tri:
            n = _deref(v, ctx)
            return None if n is _UNKNOWN else bool(_types(n) & set(e[2]))
        return _and(_all(*_values(node, p, ctx), allowed) for p in e[1])
    if k == 'items':
        vals, unknown = _values(node, e[2], ctx)
        f = (_some if e[1] == 'some' else _all)
        return f(vals, unknown, lambda v: cond(e[3], v, ctx))
    if k == 'exactly':
        vals, unknown = _values(node, e[1], ctx)
        rs = [cond(e[3], v, ctx) for v in vals]
        t, u = rs.count(True), rs.count(None)
        if t > e[2] or (t + u < e[2] and not unknown):
            return False
        return True if u == 0 and not unknown and t == e[2] else None
    if k == 'values':
        vals, unknown = _values(node, e[1], ctx)
        filt, pr = e[2], e[3]

        def each(v: Any) -> Tri:
            if pr is None:
                return cond(filt, v, ctx)
            if filt is None:
                return pred(pr, v, ctx)
            return _or([_not(cond(filt, v, ctx)), pred(pr, v, ctx)])
        return _all(vals, unknown, each)
    if k == 'countEquals':
        a, ua = _values(node, e[1], ctx)
        b, ub = _values(node, e[2], ctx)
        if ua or ub:
            return None
        return len({_ident(x) for x in a}) == len({_ident(x) for x in b})
    if k == 'compare':
        op, pa, pb = e[1], e[2], e[3]
        if pb[1] or pa[1]:                             # `this`: the node itself, by its @id
            other = pa if pb[1] else pb
            vals, unknown = _values(node, other, ctx)
            me = node.get('@id')
            if me is None:
                return True
            return _all(vals, unknown, lambda v: not (isinstance(v, dict) and v.get('@id') == me))
        a, ua = _values(node, pa, ctx)
        b, ub = _values(node, pb, ctx)
        if op in ('equals', 'disjoint'):
            sa, sb = {_ident(x) for x in a}, {_ident(x) for x in b}
            r = sa == sb if op == 'equals' else not (sa & sb)
            return None if (ua or ub) and r else r
        na = [x for x in (_num(v) for v in a) if x is not None]
        nb = [x for x in (_num(v) for v in b) if x is not None]
        ok = all((x < y) if op == 'lessThan' else (x <= y) for x in na for y in nb)
        return None if (ua or ub) and ok else ok
    if k == 'uniqueLang':
        vals, _ = _values(node, e[1], ctx)
        langs = [v['@language'].lower() for v in vals if isinstance(v, dict) and isinstance(v.get('@language'), str)]
        return len(langs) == len(set(langs))
    if k == 'group':
        groups = [any(_present_key(node, key) for key in g) for g in e[2]]
        n = sum(groups)
        if e[1] == 'at-least-one-of':
            return n >= 1
        if e[1] == 'exactly-one-of':
            return n == 1
        return n <= 1                                  # mutually-exclusive
    raise ValueError(f'unknown effect {k}')


def evaluate(rule: Rule, node: dict[str, Any], ctx: Context | None) -> Tri:
    """('rule', name, severity, message, condition or None, body)."""
    c, body = rule[4], rule[5]
    if c is None:
        return effect(body, node, ctx)
    return _or([_not(cond(c, node, ctx)), effect(body, node, ctx)])


def _report(rule: Rule) -> None:
    name, severity, message = rule[1], rule[2], rule[3]
    if severity == 'warning':
        warnings.warn(f'{name}: {message}', CdifRuleWarning, stacklevel=4)
        return
    raise PydanticCustomError('cdif_rule', '{rule}: {message}', {'rule': name, 'message': message})


def check(model: BaseModel, info: ValidationInfo, rule: Rule) -> None:
    """PY-06, PY-19: evaluate a rule on the node's JSON form; violations raise, warnings warn."""
    if evaluate(rule, model.model_dump(by_alias=True, exclude_unset=True), _ctx(info)) is False:
        _report(rule)


def co_type(model: BaseModel, info: ValidationInfo, supplier: type[BaseModel], forms: tuple[str, ...]) -> None:
    """IS 6, PY-04: a node whose `@type` contains the supplier's Type value is also valid as the supplier."""
    data = model.model_dump(by_alias=True, exclude_unset=True)
    if _types(data) & set(forms):
        supplier.model_validate(data, context=info.context)


# --------------------------------------------------------------------------------------------- record level

Members: TypeAlias = tuple[tuple[str, ...], bool, bool]
"""(closed classes, reference allowed, literal allowed) of a property (IS 7.3)."""
Closed: TypeAlias = dict[str, tuple[bool, bool, bool, dict[str, Members | str]]]
"""class -> (allows @id, allows @type, allows @context, key -> members, or the review message of undeclared profile
content, D91)."""
Problem: TypeAlias = tuple[str, str, bool]
"""(location, message, undeclared profile content (D91) rather than a property no profile selects (D88))."""


def _closed_problems(v: Any, members: Members, table: Closed, loc: str) -> list[Problem]:
    items = _flat(v, False) if not (isinstance(v, dict) and set(v) == {'@list'}) else _flat(v, True)
    out: list[Problem] = []
    for i, x in enumerate(items):
        out += _one_problems(x, members, table, f'{loc}/{i}' if isinstance(v, list) else loc)
    return out


def _one_problems(x: Any, members: Members, table: Closed, loc: str) -> list[Problem]:
    classes, ref_ok, lit_ok = members
    if ref_ok and _is_ref(x):
        return []
    if lit_ok and (not isinstance(x, (dict, list)) or (isinstance(x, dict) and '@value' in x
                                                         and set(x) <= {'@value', '@type', '@language'})):
        return []
    if not isinstance(x, dict):
        return [(loc, 'value form not allowed here', False)]
    best: list[Problem] | None = None
    for c in classes:
        p = _entry_problems(x, c, table, loc)
        if not p:
            return []
        if best is None or len(p) < len(best):
            best = p
    return best if best is not None else [(loc, 'no class of this property accepts the node', False)]


def _entry_problems(x: dict[str, Any], cls: str, table: Closed, loc: str) -> list[Problem]:
    allow_id, allow_type, allow_ctx, props = table[cls]
    out: list[Problem] = []
    for k, v in x.items():
        if (k == '@id' and allow_id) or (k == '@type' and allow_type) or (k == '@context' and allow_ctx):
            continue
        if k not in props:
            out.append((f'{loc}/{k}', f'property not selected by any CDIF profile on {cls} (review: a typo or an extension; D88)',
                        False))
            continue
        members = props[k]
        if isinstance(members, str):                 # D91: reported, its value not checked
            out.append((f'{loc}/{k}', members, True))
            continue
        out += _closed_problems(v, members, table, f'{loc}/{k}')
    return out


def closed_check(record: Any, roots: tuple[str, ...], table: Closed) -> list[Problem]:
    """Q-29, PY-18: the closed check (IS 7.3), from the same scope data as the unselected properties report of JSON
    Schema; since D88 a report for review, not a rejection. Also lists undeclared profile content (D91)."""
    return _one_problems(record, (roots, False, False), table, '')


def _closed_report(data: str | bytes | Mapping[str, Any], profile: str, d91: bool) -> list[tuple[str, str]]:
    own = importlib.import_module(f'{__name__.rsplit(".", 1)[0]}.{profile}')
    return [(loc, msg) for loc, msg, u in closed_check(_parse(data), own.ROOTS, own.CLOSED) if u == d91]


def unselected_properties(data: str | bytes | Mapping[str, Any], profile: str) -> list[tuple[str, str]]:
    """D88: (location, message) of each property of the record that no CDIF profile selects, for a human to review
    (a typo or an extension). The record is still valid; `validate_entry` warns with `CdifUnselectedWarning`."""
    return _closed_report(data, profile, False)


def undeclared_properties(data: str | bytes | Mapping[str, Any], profile: str) -> list[tuple[str, str]]:
    """D91: (location, message) of each property of the record that another CDIF profile selects but none of the
    entry point's profiles (the profile alone, or a composite's members, D93) does; the message names the selecting profiles.
    Not a validity test; `validate_entry` warns with `CdifUndeclaredWarning`. A record declaring several profiles
    outside one chain: a key is undeclared only if every declared profile's report lists it."""
    return _closed_report(data, profile, True)


def record_checks(record: Any) -> list[tuple[str, str]]:
    """PY-15 and Q-28: one tree, at most one full node per @id."""
    out: list[tuple[str, str]] = []
    if not isinstance(record, dict):
        return [('', 'a record is a JSON object')]
    if '@graph' in record:
        out.append(('/@graph', 'a record is one tree with one root node; @graph is not used (Q-28)'))
    seen: dict[str, str] = {}
    for loc, n in _walk_nodes(record):
        if _is_node(n) and isinstance(n['@id'], str):
            if n['@id'] in seen:
                out.append((loc, f'second node with @id {n["@id"]} (first at {seen[n["@id"]] or "/"}); use a reference'))
            else:
                seen[n['@id']] = loc
    return out


def check_context(record: Any, prefixes: Mapping[str, str]) -> list[tuple[str, str]]:
    """CTX-03: `@context` is required at the root; where it maps a model prefix, it maps it to the model's namespace."""
    if not isinstance(record, dict) or '@context' not in record:
        return [('/@context', '@context is required')]
    out = []
    for i, c in enumerate(as_list(record['@context'])):
        if isinstance(c, dict):
            for p, ns in c.items():
                if p in prefixes and ns != prefixes[p]:
                    out.append((f'/@context/{p}', f'prefix {p} must map to {prefixes[p]}'))
        elif not (isinstance(c, str) and c):
            out.append((f'/@context/{i}', '@context entries are IRIs or objects'))
    return out


def _parse(data: str | bytes | Mapping[str, Any]) -> Any:
    return json.loads(data) if isinstance(data, (str, bytes)) else data


def _loc(e: Mapping[str, Any]) -> str:
    """The JSON location of an error: array indexes and keys (CURIEs and @-keywords); Pydantic's union labels go."""
    return ''.join(f'/{x}' for x in e['loc'] if isinstance(x, int) or ((':' in x or x.startswith('@')) and '[' not in x))


_BRANCH = {'union_tag_not_found', 'union_tag_invalid', 'list_type', 'dict_type', 'model_type', 'model_attributes_type',
           'is_instance_of'}


def errors_of(profile: str, e: ValidationError) -> list[tuple[str, str, str]]:
    """Errors of a union branch that does not apply (a list tried as one value, a dict as a list) are dropped where
    another error exists at the same location or below it."""
    es = [(_loc(x), x['type'], x['msg']) for x in e.errors()]
    out = []
    for loc, typ, msg in es:
        if typ in _BRANCH and any(t not in _BRANCH and (l2 + '/').startswith(loc + '/') for l2, t, _ in es):
            continue
        if (profile, loc, msg) not in out:
            out.append((profile, loc, msg))
    return out


Walk: TypeAlias = tuple[tuple[type[BaseModel], tuple[tuple[str, ...], ...]], ...]
"""JS-14: (class, the forms of each of its Type values) of the classes applied to every node that carries them."""


def walk_problems(record: Any, walk: Walk, profile: str, ctx: Context) -> list[tuple[str, str, str]]:
    """JS-14 (D93): every node carrying all Type values of a walked class is validated against that class."""
    out: list[tuple[str, str, str]] = []
    for loc, node in _walk_nodes(record):
        types = _types(node)
        for model, forms in walk:
            if all(types & set(f) for f in forms):
                try:
                    model.model_validate(node, context={'cdif': ctx})
                except ValidationError as e:
                    out += [(p, loc + x, msg) for p, x, msg in errors_of(profile, e) if (p, loc + x, msg) not in out]
    return out


def load(adapter: TypeAdapter[T], data: str | bytes | Mapping[str, Any], prefixes: Mapping[str, str], profile: str,
         walk: Walk = ()) -> T:
    """PY-14: validate the record against one profile module and return the typed root; JS-14: then the walked classes.
    Raises ValidationError, or EntryError where the walk finds problems."""
    record = _parse(data)
    problems = check_context(record, prefixes)
    if problems:
        raise EntryError([(profile, loc, msg) for loc, msg in problems])
    ctx = context(record)
    walked = walk_problems(record, walk, profile, ctx)
    try:
        result = adapter.validate_python(record, context={'cdif': ctx})
    except ValidationError as e:
        if walked:
            raise EntryError(errors_of(profile, e) + [w for w in walked if w not in errors_of(profile, e)]) from e
        raise
    if walked:
        raise EntryError(walked)
    return result


def validate_entry(data: str | bytes | Mapping[str, Any], profile: str) -> Any:
    """PY-10 with Q-29: the record against the profile's module, or against every member module of a composite profile
    (D93), and the record-level checks, once; returns the typed root from the profile's module, for a composite from its
    first member's module. Raises EntryError. Properties no CDIF profile selects
    are not errors (D88): each is reported by a `CdifUnselectedWarning`; undeclared profile content (D91) by a
    `CdifUndeclaredWarning`."""
    record = _parse(data)
    package = __name__.rsplit('.', 1)[0]
    own = importlib.import_module(f'{package}.{profile}')
    errors: list[tuple[str, str, str]] = [(profile, loc, msg) for loc, msg in record_checks(record)]
    if not errors:
        for loc, msg, u in closed_check(record, own.ROOTS, own.CLOSED):
            warnings.warn(f'{loc or "/"}: {msg}', CdifUndeclaredWarning if u else CdifUnselectedWarning, stacklevel=2)
    result: Any = None
    for pid in own.COMPOSITION:
        module = own if pid == profile else importlib.import_module(f'{package}.{pid}')
        try:
            obj = module.load(record)
        except EntryError as e:
            errors += e.errors
            continue
        except ValidationError as e:
            errors += errors_of(pid, e)
            continue
        if result is None:
            result = obj
    ctx = context(record)
    for rule, place in own.COMPOSED:                     # RT-04: rules that apply when two profiles are composed
        if isinstance(record, dict) and _types(record) & set(place) and evaluate(rule, record, ctx) is False:
            if rule[2] == 'warning':
                warnings.warn(f'{rule[1]}: {rule[3]}', CdifRuleWarning, stacklevel=2)
            else:
                errors.append((profile, '/', f'{rule[1]}: {rule[3]}'))
    if errors:
        raise EntryError(errors)
    return result

