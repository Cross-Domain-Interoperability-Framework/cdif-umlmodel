"""Runtime support for the generated CDIF Pydantic modules (artifact specification, sections 4 to 8).

Shipped next to the generated modules; it holds what every profile module shares: the base node model, the helper
models (IdRef, LangString, WktLiteral, ListOf), the value access on the JSON document that the generated rule
validators use, and the record-level checks (duplicate @id, D83 (4); A2 walk).

Rules (D84 (8)): violations raise ValueError (a ValidationError at the model); warnings are Python warnings of the
class CdifRuleWarning. Rules that need the RDF graph are not evaluated here; each module lists them in its docstring.
"""
from __future__ import annotations
import re
import warnings
from typing import Any, ClassVar, Generic, List, Optional, TypeVar, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

T = TypeVar('T')
IRI_RE = re.compile(r'^(?!_:)')                  # an IRI, never a blank-node label (interface specification 4.3)


class CdifRuleWarning(UserWarning):
    """A rule of severity warning, or a recommended property (D39, D56, D84 (8))."""


class CdifRuleError(ValueError):
    pass


def report(rule_id: str, severity: str, message: str):
    if severity == 'warning':
        warnings.warn(CdifRuleWarning(message), stacklevel=2)
    else:
        raise CdifRuleError(message)


# ---------------------------------------------------------------- base models

class CdifModel(BaseModel):
    model_config = ConfigDict(extra='allow', populate_by_name=True, regex_engine='python-re')


class CdifNode(CdifModel):
    """A node object. TYPE_VALUES: the @type values it must contain (D40, D72 GQ-14); IDENTITY: required, optional or
    forbidden (D38)."""
    TYPE_VALUES: ClassVar[tuple] = ()
    IDENTITY: ClassVar[str] = ''
    CLASS: ClassVar[str] = ''

    @model_validator(mode='before')
    @classmethod
    def _node(cls, d):
        if isinstance(d, BaseModel):
            return d
        if not isinstance(d, dict):
            raise ValueError(f'{cls.CLASS}: a node object is expected')
        if cls.TYPE_VALUES and not type_contains(d, cls.TYPE_VALUES):
            raise ValueError(f'{cls.CLASS}: @type must contain {", ".join(cls.TYPE_VALUES)}')
        if cls.IDENTITY == 'forbidden' and '@id' in d:
            raise ValueError(f'{cls.CLASS}: no @id (a blank node, D81 (6))')
        if cls.IDENTITY == 'required' and '@id' not in d:
            raise ValueError(f'{cls.CLASS}: @id is required')
        if '@id' in d and not (isinstance(d['@id'], str) and d['@id'] and IRI_RE.match(d['@id'])):
            raise ValueError(f'{cls.CLASS}: @id must be an IRI')
        return d


class IdRef(BaseModel):
    """A reference {"@id": IRI} (D21, D55)."""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, regex_engine='python-re')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')


class LangString(CdifModel):
    """A language-tagged string (D25, D60 (2)): {"@value": ..., "@language": ...}."""
    value: str = Field(alias='@value', min_length=1, strict=True)
    language: str = Field(alias='@language', pattern=r'^[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*$', strict=True)


class WktLiteral(CdifModel):
    """A geosparql:wktLiteral value object (D46, D50)."""
    type_: str = Field(alias='@type', pattern=r'^geosparql:wktLiteral$')
    value: str = Field(alias='@value', min_length=1, strict=True)


class ListOf(CdifModel, Generic[T]):
    """An ordered value, {"@list": [...]} (D35)."""
    model_config = ConfigDict(extra='forbid', populate_by_name=True, regex_engine='python-re')
    items: List[T] = Field(alias='@list')


def list_len(lo: int, hi: Optional[int]):
    def check(v):
        n = len(v.items)
        if n < lo or (hi is not None and n > hi):
            raise ValueError(f'the list has {n} members; {lo}..{"*" if hi is None else hi} expected')
        return v
    return check


def _key(v):
    if isinstance(v, BaseModel):
        return repr(v.model_dump(by_alias=True))
    return repr(v)


def unique(v: list):
    """D83 (4): unordered repeated values are unique."""
    seen = set()
    for x in v:
        k = _key(x)
        if k in seen:
            raise ValueError('repeated value')
        seen.add(k)
    return v


def base_pattern(rx: str):
    def check(v):
        if not re.search(rx, v):
            raise ValueError(f'not in the lexical space {rx}')
        return v
    return check


# ---------------------------------------------------------------- the JSON document (rule evaluation)

def raw(d):
    return d.model_dump(by_alias=True, exclude_none=True) if isinstance(d, BaseModel) else d


def vals(v) -> list:
    """Values of a property as written: absent or null = none; an array; an @list object; else one value."""
    if v is None:
        return []
    if isinstance(v, list):
        return [x for x in v if x is not None]
    if isinstance(v, dict) and '@list' in v:
        return [x for x in (v['@list'] or []) if x is not None]
    return [v]


def get(n, key) -> list:
    n = raw(n)
    return vals(n.get(key)) if isinstance(n, dict) else []


def present(n, key) -> bool:
    return bool(get(n, key))


def types(n) -> list:
    t = n.get('@type') if isinstance(n, dict) else None
    return [t] if isinstance(t, str) else [x for x in (t or []) if isinstance(x, str)]


def type_contains(n, tv) -> bool:
    ts = types(raw(n))
    return all(t in ts for t in tv)


def is_ref(v) -> bool:
    v = raw(v)
    return isinstance(v, dict) and set(v) == {'@id'}


def is_literal(v) -> bool:
    v = raw(v)
    return not isinstance(v, dict) or '@value' in v


def lex(v):
    v = raw(v)
    if isinstance(v, dict):
        return v.get('@value', v.get('@id'))
    return v


def has_value(v, forms) -> bool:
    v = raw(v)
    if isinstance(v, dict):
        return v.get('@id') in forms or v.get('@value') in forms
    return v in forms


def matches(v, rx) -> bool:
    x = lex(v)
    return isinstance(x, str) and re.search(rx, x) is not None


def number(v):
    x = lex(v)
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def ident(v):
    """What identifies a value across the document: the @id of a node or reference, else the literal."""
    v = raw(v)
    if isinstance(v, dict):
        return ('@id', v['@id']) if '@id' in v else ('lit', repr(v))
    return ('lit', repr(v))


def every(xs, f) -> bool:
    return all(f(x) for x in xs)


def some(xs, f) -> bool:
    return any(f(x) for x in xs)


def count(xs, f) -> int:
    return sum(1 for x in xs if f(x))


def unique_lang(xs) -> bool:
    langs = [raw(x).get('@language', '').lower() for x in xs if isinstance(raw(x), dict) and '@language' in raw(x)]
    return len(langs) == len(set(langs))


# ---------------------------------------------------------------- record-level checks

def walk_nodes(doc):
    """Every node object of the document (dicts that are not value objects or lists)."""
    stack = [doc]
    while stack:
        x = stack.pop()
        if isinstance(x, list):
            stack.extend(x)
        elif isinstance(x, dict):
            if '@value' not in x and '@list' not in x:
                yield x
            for k, v in x.items():
                if k != '@context':
                    stack.append(v)


def duplicate_ids(doc) -> list[str]:
    """D83 (4), D84 (5): two node objects with the same @id (JSON-LD would merge them)."""
    seen, dup = set(), []
    for n in walk_nodes(doc):
        if '@id' in n and len(n) > 1:
            if n['@id'] in seen and n['@id'] not in dup:
                dup.append(n['@id'])
            seen.add(n['@id'])
    return dup


def apply_targets(doc, targets: dict):
    """A2: classes a profile selects but cannot reach through its own properties are checked wherever a node of their
    Type values occurs."""
    for n in walk_nodes(doc):
        for tv, model in targets.items():
            if type_contains(n, tv):
                model.model_validate(n)
