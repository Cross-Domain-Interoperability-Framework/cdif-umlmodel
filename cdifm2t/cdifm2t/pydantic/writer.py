"""Pydantic profile modules `cdif_models/<profile>.py` (spec section 6, PY-01 to PY-17, Q-29).

Each module mirrors the profile's `$defs` (PY-11): the same classes (jsonschema.profile.entry_classes), the same
selected and narrowed properties, the same stub classes for value classes the profile does not select (JS-13) and
the same rule placement (RT-01). Each composite profile gets a module without classes, `cdif_models/<composite>.py`,
holding its composition, roots, composed rules and review data for `validate_entry` (PY-10, D93).
Pydantic v2, Python 3.11 (PY-01); descriptions from Definition and Source definition (PY-07); value forms keep the
input's shape so the round trip holds (PY-08); `model_json_schema()` is not used (PY-16); the generated package is
checked with `mypy --strict` and ruff (PY-09).
"""
from __future__ import annotations

import keyword
import re
import shutil
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .. import __version__
from ..jsonschema.profile import effective, entry_classes, selected, unreached
from ..model import Classifier, Composite, Model, Profile, Property, Rule
from ..rules import JsonRules
from ..scope import (
    allowed_properties,
    reach,
    selected_anywhere,
    selected_by_entry,
    undeclared,
    undeclared_message,
    universe_alternatives,
)
from .compile import Compiler, GraphOnly

NODE = ('ordinary', 'value')
RUNTIME = Path(__file__).parent / '_runtime.py'
RESERVED = {'id', 'type_'} | set(dir(BaseModel))
PACKAGE_PATCH = 0                     # PY-17: the tool's own changes to the package, on top of the model release


class NameCollision(Exception):
    """PY-03: two generated names would collide."""


def snake(name: str) -> str:
    s = re.sub(r'(?<=[a-z0-9])([A-Z])', r'_\1', name)
    s = re.sub(r'(?<=[A-Z])([A-Z][a-z])', r'_\1', s).lower()
    s = re.sub(r'\W', '_', s)
    if s[:1].isdigit():
        s = 'f_' + s
    if keyword.iskeyword(s) or s in RESERVED or s.startswith('_'):
        s += '_'
    return s


def docstring(text: str, indent: str) -> str:
    text = text.strip().replace('\\', '\\\\').replace('"""', '\\"\\"\\"')
    if not text:
        return ''
    if text.endswith('"'):
        text = text[:-1] + '\\"'
    lines = text.splitlines()
    if len(lines) == 1:
        return f'{indent}"""{lines[0]}"""\n'
    body = '\n'.join((indent + x) if x.strip() else '' for x in lines[1:])
    return f'{indent}"""{lines[0]}\n{body}\n{indent}"""\n'


class ProfileModule:
    def __init__(self, m: Model, pr: Profile):
        self.m, self.pr = m, pr
        self.entries = entry_classes(m, pr)
        self.stubs: list[str] = []                    # JS-13: value classes the profile does not select
        self.jr = JsonRules(m)
        self.compiler = Compiler(m)
        self.aliases: dict[str, str] = {}             # type expression -> alias name
        self.alias_lines: list[str] = []
        self.literal_types: dict[str, str] = {}       # classifier id -> name, emitted before the classes
        self.literal_lines: list[str] = []
        self.value_classes: list[str] = []            # LangString / TypedLiteral subclasses
        self.rules: dict[str, tuple[Any, ...]] = {}
        self.graph_only: list[str] = []
        self.scope: list[str] = []                  # scope rules (D90): notes only
        self.warnings: list[str] = []                 # REP-07: profile::Class::rule
        self.coverage: list[tuple[str, str, str, str]] = []
        self.smart_unions: list[str] = []
        self.names: dict[str, str] = {}               # generated top-level names -> what they are (PY-03)
        self.field_names = self._field_names()

    # ------------------------------------------------------------------ names (PY-03)
    def claim(self, name: str, what: str) -> str:
        if name in self.names and self.names[name] != what:
            raise NameCollision(f'{self.pr.id}: {name} for {what} and {self.names[name]}')
        if not name.isidentifier() or keyword.iskeyword(name):
            raise NameCollision(f'{self.pr.id}: {name} ({what}) is not a Python identifier')
        self.names[name] = what
        return name

    def _field_names(self) -> dict[str, str]:
        """One field name per key across the module; keys whose names collide in a class get their prefix."""
        by_key: dict[str, str] = {}
        classes = [self.m.classifiers[c] for c in self.entries]
        for c in classes:
            for p in c.properties:
                by_key.setdefault(p.key, snake(p.name))
        for c in classes:
            seen: dict[str, str] = {}
            for p in c.properties:
                n = by_key[p.key]
                if n in seen and seen[n] != p.key:
                    for k in (seen[n], p.key):
                        by_key[k] = snake(k.replace(':', '_'))
                seen[n] = p.key
        return by_key

    # ------------------------------------------------------------------ leaf types (IS 4.6)
    def literal(self, tid: str) -> str:
        if tid == 'prim:String':
            return 'rt.Str'
        if tid == 'prim:Integer':
            return 'rt.Int'
        if tid == 'prim:Boolean':
            return 'rt.Bool'
        if tid in self.literal_types:
            return self.literal_types[tid]
        c = self.m.classifiers[tid]
        name = self.claim(c.name, tid)
        if c.kind == 'xsd' and c.name == 'decimal':
            line = f'{name} = rt.Number'
        elif c.kind in ('xsd', 'pattern'):
            patterns = [x.pattern for x in self._pattern_chain(c) if x.pattern]
            if c.kind == 'pattern' or patterns:
                cons = ', '.join(f'AfterValidator(rt.pattern({x!r}))' for x in patterns)
                line = f'{name} = Annotated[rt.Str{", " + cons if cons else ""}]'
            else:
                line = f'{name} = rt.Str'
        elif c.kind == 'enumeration':
            vals = ', '.join(repr(v) for _, v in c.literals)
            line = f'{name} = Literal[{vals}]'
        else:
            raise ValueError(f'no Pydantic form for {tid}')
        doc = c.comment.description() if c.comment else ''
        self.literal_lines.append(line + '\n' + (docstring(doc, '') if doc else ''))
        self.literal_types[tid] = name
        return name

    def _pattern_chain(self, c: Classifier) -> list[Classifier]:
        out = [c]
        while c.base and c.base in self.m.classifiers:
            c = self.m.classifiers[c.base]
            out.append(c)
        return list(reversed(out))

    def value_class(self, tid: str) -> str:
        """LangString and typed-literal subclasses carrying the model's pattern or datatype."""
        c = self.m.classifiers[tid]
        name = self.claim(c.name, tid)
        if tid not in self.value_classes:
            self.value_classes.append(tid)
        return name

    def value_class_code(self, tid: str) -> str:
        c, m = self.m.classifiers[tid], self.m
        doc = docstring(c.comment.description() if c.comment else c.name, '    ')
        if c.kind == 'langstring':
            lang = m.classifiers.get('xsd.language')
            pat = lang.pattern if lang and lang.pattern else '^.+$'
            return (f'class {c.name}(rt.LangString):\n{doc}\n'
                    f"    language: Annotated[str, AfterValidator(rt.pattern({pat!r}))] = Field(alias='@language')\n")
        forms = tuple(x for x in (c.curie, c.iri) if x)
        return (f'class {c.name}(rt.TypedLiteral):\n{doc}\n'
                f"    type_: Literal[{', '.join(repr(f) for f in forms)}] = Field(alias='@type')\n")

    # ------------------------------------------------------------------ values (IS 5)
    def alternatives(self, p: Property) -> list[tuple[str, str, tuple[str, ...]]]:
        """(type expression, kind, forms) per value alternative; kinds as rt.pick."""
        m = self.m
        out: list[tuple[str, str, tuple[str, ...]]] = []
        for a in p.alternatives:
            tid = a.type
            if tid.startswith('prim:'):
                out.append((self.literal(tid), 'literal', ()))
                continue
            c = m.classifiers[tid]
            if c.kind == 'reference':
                out.append(('rt.IdRef', 'idref', ()))
            elif c.kind in NODE:
                if a.embedding != 'none':
                    if tid not in self.entries and tid not in self.stubs:
                        self.stubs.append(tid)         # JS-13: Type values and identity only
                    out.append(self.node_alt(c))
                if a.embedding in ('shared', 'none'):
                    out.append(('rt.IdRef', 'idref', ()))
            elif c.kind == 'datatype':
                if tid not in self.entries:
                    self.entries.append(tid)
                out.append(self.node_alt(c))
            elif c.kind == 'langstring':
                out.append((self.value_class(tid), 'lang', ()))
            elif c.kind == 'primitive':
                out.append((self.value_class(tid), 'typed', tuple(x for x in (c.curie, c.iri) if x)))
            else:
                out.append((self.literal(tid), 'literal', ()))
        uniq: list[tuple[str, str, tuple[str, ...]]] = []
        for x in out:
            if x not in uniq:
                uniq.append(x)
        return uniq

    def node_alt(self, c: Classifier) -> tuple[str, str, tuple[str, ...]]:
        if c.type_values:
            return (c.name, 'node', tuple(f for tv in c.type_values for f in self.jr.forms(tv)))
        return (c.name, 'untyped', ())

    def element(self, alts: list[tuple[str, str, tuple[str, ...]]], where: str) -> str:
        """One value: a type, or a union with a callable discriminator (PY-04); a smart union where Type values do
        not decide between the alternatives (the JSON Schema `anyOf` semantics)."""
        lits = [a for a in alts if a[1] == 'literal']
        rest = [a for a in alts if a[1] != 'literal']
        if lits:
            lit_t = ' | '.join(a[0] for a in lits)
            rest.append((lit_t, 'literal', ()))
        if len(rest) == 1:
            return rest[0][0]
        forms = [f for a in rest if a[1] == 'node' for f in a[2]]
        ambiguous = len(forms) != len(set(forms)) or sum(a[1] in ('untyped', 'anynode', 'other') for a in rest) > 1
        if ambiguous:
            self.smart_unions.append(where)
            return ' | '.join(a[0] for a in rest)
        tags = []
        spec = []
        for t, k, f in rest:
            tag = {'literal': 'literal', 'anynode': 'node', 'other': 'other', 'idref': 'IdRef'}.get(k, t)
            tags.append(f'Annotated[{t}, Tag({tag!r})]')
            spec.append((tag, k, f))
        expr = f'Annotated[{" | ".join(tags)}, Discriminator(rt.pick({tuple(spec)!r}))]'
        return self.alias(expr)

    def alias(self, expr: str) -> str:
        if expr not in self.aliases:
            name = f'_V{len(self.aliases) + 1}'
            self.aliases[expr] = name
            self.alias_lines.append(f'{name} = {expr}')
        return self.aliases[expr]

    def annotation(self, p: Property, where: str) -> str:
        e = self.element(self.alternatives(p), where)
        if p.ordered:                                  # IS 5.3: {"@list"} or a plain array, at least one value
            lo = max(p.lower, 1)
            lv = f'Annotated[rt.ListValue[{e}], AfterValidator(rt.list_len({lo}, {p.upper}))]'
            cons = [f'min_length={lo}'] + ([f'max_length={p.upper}'] if p.upper is not None else [])
            return f'{lv} | Annotated[list[{e}], Field({", ".join(cons)}), AfterValidator(rt.unique)]'
        if not p.repeatable:
            return e
        cons = [f'min_length={p.lower}'] if p.lower else []
        if p.upper is not None:
            cons.append(f'max_length={p.upper}')
        arr = f'Annotated[list[{e}], {"Field(" + ", ".join(cons) + "), " if cons else ""}AfterValidator(rt.unique)]'
        if self.pr.form == 'single-or-array' and p.lower <= 1:
            return f'{e} | {arr}'
        return arr

    def default(self, p: Property) -> str:
        t = self.m.classifiers.get(p.type)
        if t is not None and t.kind == 'reference':
            return f"Field(default_factory=lambda: rt.IdRef.model_validate({{'@id': {p.default!r}}}), alias={p.key!r}"
        return f'Field(default={p.default!r}, alias={p.key!r}'

    # ------------------------------------------------------------------ classes
    def field_line(self, p: Property, ann: str, required: bool, desc: str) -> str:
        name = self.field_names.get(p.key) or snake(p.name)
        d = f', description={desc!r}' if desc else ''
        if p.default is not None:
            return f'    {name}: {ann} = {self.default(p)}{d})\n'
        if required:
            return f'    {name}: {ann} = Field(alias={p.key!r}{d})\n'
        return f'    {name}: {ann} | None = Field(default=None, alias={p.key!r}{d})\n'

    def fields(self, cid: str) -> dict[str, str]:
        """key -> field line of the class, as the profile sees it (selected, narrowed)."""
        m, c = self.m, self.m.classifiers[cid]
        out: dict[str, str] = {}
        sel = selected(m, self.pr, cid) if c.kind != 'abstract' else self.selected_abstract(cid)
        for up in sel:
            p = effective(m, self.pr, up.id, cid)
            if p.upper == 0:
                name = self.field_names.get(up.key) or snake(up.name)
                out[up.key] = f'    {name}: rt.Forbidden = Field(default=None, alias={up.key!r})\n'
                continue
            desc = p.comment.description() if p.comment else ''
            out[up.key] = self.field_line(p, self.annotation(p, f'{c.name}.{up.key}'), p.lower >= 1, desc)
        return out

    def selected_abstract(self, cid: str) -> list[Property]:
        ids: list[str] = []
        c: Classifier | None = self.m.classifiers[cid]
        while c is not None:
            ids += self.pr.selection.get(c.id, [])
            c = self.m.classifiers.get(c.general or '')
        keys = {self.m.properties[pid].key for pid in ids}
        return [p for p in self.m.classifiers[cid].properties if p.key in keys]

    def abstract_parent(self, c: Classifier) -> str | None:
        g = self.m.classifiers.get(c.general or '')
        while g is not None and g.kind != 'abstract':
            g = self.m.classifiers.get(g.general or '')
        return g.id if g is not None else None

    def identity_lines(self, c: Classifier) -> str:
        out = ''
        if c.type_values:
            forms = ', '.join(repr(tuple(self.jr.forms(tv))) for tv in c.type_values)
            out += f"    type_: Annotated[rt.TypeValue, AfterValidator(rt.has_types({forms}))] = Field(alias='@type')\n"
        if c.identity == 'required':
            out += "    id: Annotated[str, AfterValidator(rt.pattern('^(?!_:)'))] = Field(alias='@id')\n"
        elif c.identity == 'optional':
            out += "    id: Annotated[str, AfterValidator(rt.pattern('^(?!_:)'))] | None = Field(default=None, alias='@id')\n"
        else:
            out += "    id: rt.Forbidden = Field(default=None, alias='@id')\n"
        return out

    def placed(self, cid: str) -> list[Rule]:
        return [r for r in self.m.rules.values()
                if cid in r.places and not r.composed and (r.profile == self.pr.id or r.profile is None)]

    def rule_key(self, r: Rule, cid: str) -> str | None:
        if r.kind == 'scope':                       # RT-13, D90: narrows the SHACL target, not a constraint
            self.scope.append(f'{r.name} on {self.m.classifiers[cid].name}: {r.message} ({r.line})')
            self.coverage.append((r.name, cid, 'note', 'scope'))
            return None
        try:
            data, dropped = self.compiler.rule(r, cid)
        except GraphOnly as g:
            self.graph_only.append(f'{r.name} on {self.m.classifiers[cid].name}: {g} ({r.line})')
            self.warnings.append(f'{self.pr.id}::{self.m.classifiers[cid].name}::{r.name}: graph-only ({g}); '
                                 'the Pydantic models leave it to SHACL (RT-09)')
            self.coverage.append((r.name, cid, 'graph-only', str(g)))
            return None
        if dropped:
            self.graph_only.append(f'{r.name} on {self.m.classifiers[cid].name}, in part: {", ".join(dropped)} ({r.line})')
            self.warnings.append(f'{self.pr.id}::{self.m.classifiers[cid].name}::{r.name}: in part graph-only '
                                 f'({", ".join(dropped)}); that part is left to SHACL (RT-09)')
        key = f'{r.name}@{self.m.classifiers[cid].name}'
        self.rules[key] = data
        self.coverage.append((r.name, cid, 'partial' if dropped else 'emitted', ', '.join(dropped)))
        return key

    def class_code(self, cid: str, abstract_fields: dict[str, dict[str, str]]) -> str:
        m, c = self.m, self.m.classifiers[cid]
        name = self.claim(c.name, cid)
        parent = self.abstract_parent(c)
        base = m.classifiers[parent].name if parent else ('rt.Data' if c.kind == 'datatype' else 'rt.Node')
        own = self.fields(cid)
        inherited = abstract_fields.get(parent or '', {})
        lines = [line for k, line in own.items() if inherited.get(k) != line]
        if c.kind == 'abstract':
            abstract_fields[cid] = {**inherited, **own}
        doc = c.comment.description() if c.comment else ''
        head = f'{c.curie or c.name}' + (f' (Type values: {", ".join(c.type_values)})' if c.type_values else '')
        out = f'class {name}({base}):\n' + docstring(f'{head}\n\n{doc}' if doc else head, '    ') + '\n'
        if c.kind in NODE:
            out += self.identity_lines(c)
        out += ''.join(lines)
        if c.kind == 'abstract':
            return out
        for sup in c.co_types:
            s = m.classifiers[sup]
            if sup in self.entries and s.type_values:
                forms = tuple(self.jr.forms(s.type_values[0]))
                out += (f"\n    @model_validator(mode='after')\n    def _co_type_{snake(s.name)}(self, info: ValidationInfo) -> Self:\n"
                        f'        """Co-type (IS 6): a node typed {s.type_values[0]} is also a {s.name}."""\n'
                        f'        rt.co_type(self, info, {s.name}, {forms!r})\n        return self\n')
        for r in self.placed(cid):
            key = self.rule_key(r, cid)
            if key is None:
                continue
            out += (f"\n    @model_validator(mode='after')\n    def _{snake(r.name)}(self, info: ValidationInfo) -> Self:\n"
                    + docstring(f'{r.name} ({r.severity}): {r.line}', '        ')
                    + f'        rt.check(self, info, RULES[{key!r}])\n        return self\n')
        return out

    def stub_code(self, cid: str) -> str:
        """JS-13 (D93): a class a selected property leads to that the profile does not select: Type values and identity
        only, its properties open (the module is open, PY-05)."""
        c = self.m.classifiers[cid]
        name = self.claim(c.name, cid)
        doc = f'{c.curie or c.name}: not selected by {self.pr.id}. Only its Type values and identity are checked here (JS-13, D93).'
        return f'class {name}(rt.Node):\n' + docstring(doc, '    ') + '\n' + self.identity_lines(c)

    # ------------------------------------------------------------------ unselected properties (Q-29, D88, D91)
    def closed_table(self) -> dict[str, Any]:
        m = self.m
        sel = selected_anywhere(m)
        table: dict[str, Any] = {}
        reached = reach(m, self.pr)
        for cid in reached:
            c = m.classifiers[cid]
            node = c.kind in NODE and (c.identity != 'forbidden' or bool(c.type_values))
            props: dict[str, Any] = {}
            for p in allowed_properties(m, cid, sel):
                classes, ref_ok, lit = [], False, False
                for t in universe_alternatives(m, p):
                    if t.startswith('prim:'):
                        lit = True
                        continue
                    k = m.classifiers[t].kind
                    if k in NODE + ('datatype', 'langstring'):
                        classes.append(t)
                    if k in NODE or k == 'reference':
                        ref_ok = True
                    if k in ('primitive', 'xsd', 'pattern', 'enumeration'):
                        lit = True
                props[p.key] = (tuple(classes), ref_ok, lit)
            table[cid] = (node and c.identity != 'forbidden', node and bool(c.type_values), node, props)
        out = self.shared_type_values(table, reached)
        for cid, keys in self.undeclared_table(reached).items():      # D91: the key's members become its review message
            *flags, props = out[cid]
            out[cid] = (*flags, {k: undeclared_message(k, sorted(keys[k]), self.pr) if k in keys else v
                                 for k, v in props.items()})
        return out

    def type_value_classes(self, reached: list[str]) -> dict[str, list[str]]:
        """Type value -> the reached classes with it, and the co-type clients of such a class (D88)."""
        m = self.m
        by_tv: dict[str, list[str]] = {}
        for cid in reached:
            c = m.classifiers[cid]
            for tv in c.type_values:
                by_tv.setdefault(tv, []).append(cid)
            for sup in (x for x in c.co_types if x in reached and c.type_values):
                for tv in m.classifiers[sup].type_values:
                    by_tv.setdefault(tv, []).append(cid)
        return by_tv

    def undeclared_table(self, reached: list[str]) -> dict[str, dict[str, set[str]]]:
        """D91, as the SHACL entry graph: per class, the keys listed as undeclared profile content and the profiles
        that select them. For a Type value shared by several classes: listed if some member class lists it and no
        member class the entry point's profiles select declares it."""
        m, pr = self.m, self.pr
        sel = selected_anywhere(m)
        per = {cid: undeclared(m, pr, cid) for cid in reached}

        def merged(cids: list[str]) -> dict[str, set[str]]:
            und: dict[str, set[str]] = {}
            declared: set[str] = set()
            for cid in cids:
                for p in allowed_properties(m, cid, sel):
                    if p.key in per[cid]:
                        und.setdefault(p.key, set()).update(per[cid][p.key])
                    elif selected_by_entry(m, pr, cid):
                        declared.add(p.key)
            return {k: v for k, v in und.items() if k not in declared}
        by_tv = self.type_value_classes(reached)
        out: dict[str, dict[str, set[str]]] = {}
        for cid in reached:
            tvs = m.classifiers[cid].type_values
            keys: dict[str, set[str]] = {}
            for group in ([by_tv[tv] for tv in tvs] if tvs else [[cid]]):
                for k, v in merged(sorted(set(group))).items():
                    keys.setdefault(k, set()).update(v)
            if keys:
                out[cid] = keys
        return out

    def shared_type_values(self, table: dict[str, Any], reached: list[str]) -> dict[str, Any]:
        """D88, as the SHACL entry graph: a Type value shared by several reached classes (and the co-type clients of
        such a class) allows the union of their properties, so a node of one of them may carry any of them."""
        m = self.m
        by_tv = self.type_value_classes(reached)
        union: dict[str, tuple[bool, bool, bool, dict[str, Any]]] = {}
        for tv, cids in by_tv.items():
            flags = [False, False, False]
            props: dict[str, Any] = {}
            for cid in sorted(set(cids)):
                *f, ps = table[cid]
                flags = [a or b for a, b in zip(flags, f)]
                for k, (classes, ref_ok, lit) in ps.items():
                    old = props.get(k, ((), False, False))
                    props[k] = (tuple(dict.fromkeys(old[0] + classes)), old[1] or ref_ok, old[2] or lit)
            union[tv] = (flags[0], flags[1], flags[2], props)
        out = dict(table)
        for cid in reached:
            tvs = m.classifiers[cid].type_values
            if not tvs:
                continue
            keys = set.intersection(*(set(union[tv][3]) for tv in tvs))      # a node meets the shape of each Type value
            first = union[tvs[0]]
            out[cid] = (*(any(union[tv][i] for tv in tvs) for i in range(3)),
                        {k: v for k, v in first[3].items() if k in keys})
        return out

    def composed(self) -> list[tuple[tuple[Any, ...], tuple[str, ...]]]:
        out = []
        for r in self.m.rules.values():
            if r.composed and all(x in self.pr.closure for x in r.composed):
                for place in r.places:
                    if place in self.pr.roots:
                        try:
                            data, _ = self.compiler.rule(r, place)
                        except GraphOnly:
                            continue
                        out.append((data, tuple(self.jr.forms(self.m.classifiers[place].type_values[0]))))
        return out

    # ------------------------------------------------------------------ module
    def build(self) -> str:
        m, pr = self.m, self.pr
        for n in ('RULES', 'CLOSED', 'WALK', 'ROOTS', 'COMPOSED', 'COMPOSITION', 'PREFIXES', 'PROFILE', 'CONFORMS_TO', 'Root',
                  'load', 'validate', 'rt', 'Any', 'Annotated', 'Literal', 'Union', 'Self', 'Field', 'Tag',
                  'Discriminator', 'AfterValidator', 'TypeAdapter', 'ValidationInfo', 'model_validator', 'Mapping'):
            self.claim(n, 'module name')
        order = self.class_order()
        abstract_fields: dict[str, dict[str, str]] = {}
        classes = [self.class_code(cid, abstract_fields) for cid in order]
        # datatypes discovered while building fields
        for cid in self.entries:
            if cid not in order:
                order.append(cid)
                classes.append(self.class_code(cid, abstract_fields))
        classes += [self.stub_code(cid) for cid in self.stubs]
        values = [self.value_class_code(t) for t in self.value_classes]
        roots = [m.classifiers[r] for r in pr.roots]
        root_alts = [self.node_alt(c) for c in roots]
        root = self.element(root_alts, 'Root') if len(roots) > 1 else roots[0].name
        definition = pr.comment.plain.get('Definition', '') if pr.comment else ''
        head = (f'{pr.title} {".".join(m.release)}: Pydantic models (PY-01 to PY-17).\n\n{definition}\n\n'
                f'Generated by cdifm2t {__version__} from the CDIF UML model; do not edit. Conformance IRI: {pr.conforms_to}.\n'
                f'Validate a record with `validate(record)` (`validate_entry`), which also runs '
                f'the record-level checks and lists properties no CDIF profile selects (D88) and undeclared profile content (D91) as '
                f'warnings; `load(record)` checks this '
                f'module only.')
        if self.graph_only:
            head += '\n\nGraph-only rules, checked by SHACL only (RT-09):\n\n' + '\n'.join(f'- {g}' for g in self.graph_only)
        if self.scope:
            head += '\n\nScope rules, which narrow the SHACL targets of their class (D90):\n\n' + '\n'.join(f'- {g}' for g in self.scope)
        prefixes = {p: m.prefixes[p] for p in sorted(m.prefixes)}
        out = [docstring(head, ''),
               ('@@IMPORTS@@'
               f'PROFILE = {pr.id!r}\nCONFORMS_TO = {pr.conforms_to!r}\n'
               f'COMPOSITION = {tuple(pr.closure)!r}\n"""The profiles of the entry point: this profile, which stands alone (PY-10, D93)."""\n'
               f'ROOTS = {tuple(pr.roots)!r}\n'
               f'PREFIXES: dict[str, str] = {pyrepr(prefixes)}\n')]
        out += [x + '\n' for x in self.literal_lines]
        out += [x + '\n' for x in values]
        out += [x + '\n' for x in classes]
        out.append('\n'.join(self.alias_lines) + '\n\n' if self.alias_lines else '')
        out.append(f'Root = {root}\n"""The root classes of the profile (profileRoot, PY-14)."""\n'
                   f'_ROOT: TypeAdapter[Root] = TypeAdapter(Root)\n\n')
        walk = tuple((m.classifiers[c].name, tuple(tuple(self.jr.forms(tv)) for tv in m.classifiers[c].type_values))
                     for c in unreached(m, pr, self.entries))
        out.append('WALK: rt.Walk = (' + ''.join(f'({n}, {pyrepr(f)}), ' for n, f in walk).rstrip(' ') + ')\n'
                   '"""Selected classes no selected property leads to, each applied to every node carrying all its Type '
                   'values, as SHACL targets them (JS-14, D93): (class, Type value forms)."""\n\n')
        out.append(f'RULES: dict[str, tuple[Any, ...]] = {pyrepr(dict(sorted(self.rules.items())))}\n'
                   '"""The rules placed on the classes of this module, as data for the runtime interpreter (PY-06)."""\n\n')
        out.append(f'COMPOSED: tuple[tuple[tuple[Any, ...], tuple[str, ...]], ...] = {pyrepr(tuple(self.composed()))}\n'
                   '"""Rules applied when two profiles are composed (RT-04): (rule, root Type value forms)."""\n\n')
        out.append(f'CLOSED: rt.Closed = {pyrepr(dict(sorted(self.closed_table().items())))}\n'
                   '"""The keys some CDIF profile selects and their members, per reached class (IS 7.3, Q-29), or the '
                   'review message of undeclared profile content (D91); other keys are reported, not rejected (D88)."""\n\n')
        out.append('\ndef load(data: str | bytes | Mapping[str, Any]) -> Root:\n'
                   '    """PY-14: validate a record against this module and return the typed root."""\n'
                   '    return rt.load(_ROOT, data, PREFIXES, PROFILE, WALK)\n\n\n'
                   'def validate(data: str | bytes | Mapping[str, Any]) -> Root:\n'
                   '    """PY-10: `validate_entry` for this profile."""\n'
                   '    result: Root = rt.validate_entry(data, PROFILE)\n'
                   '    return result\n\n\n'
                   f'for _model in ({", ".join(m.classifiers[c].name for c in order + self.stubs + self.value_classes)},):\n'
                   '    _model.model_rebuild()\n')
        text = '\n'.join(x.rstrip('\n') + '\n' for x in out if x).replace('\n\n\n\n', '\n\n\n')
        return text.replace('@@IMPORTS@@', imports(text))

    def class_order(self) -> list[str]:
        """Abstract ancestors first, then the classes, in entry order (RM-11)."""
        out: list[str] = []
        for cid in list(self.entries):
            c = self.m.classifiers[cid]
            chain = []
            p = self.abstract_parent(c)
            while p is not None:
                chain.append(p)
                p = self.abstract_parent(self.m.classifiers[p])
            for a in reversed(chain):
                if a not in out:
                    out.append(a)
            out.append(cid)
        return out


class CompositeModule(ProfileModule):
    """PY-10, D93: the module of a composite profile. No classes: `validate_entry(record, composite)` validates the record
    against each member's module; the module holds the composition, the roots, the composed rules (RT-04) and the review
    data (PY-18) of the composite's entry point."""

    def __init__(self, m: Model, co: Composite):          # not super().__init__, which needs a profile's selection
        self.m, self.pr = m, co                             # type: ignore[assignment]
        self.jr = JsonRules(m)
        self.compiler = Compiler(m)

    def build(self) -> str:
        m, co = self.m, self.pr
        definition = co.comment.plain.get('Definition', '') if co.comment else ''
        head = (f'{co.title} {".".join(m.release)}: composite profile (PY-10, D93).\n\n{definition}\n\n'
                f'Generated by cdifm2t {__version__} from the CDIF UML model; do not edit. Entry IRI: {co.base}.\n'
                'Validate a record with `validate(record)` (`validate_entry`): the record against the module of each member '
                'profile, the record-level checks and the composed rules; properties no CDIF profile selects (D88) and '
                'undeclared profile content (D91) are warnings.')
        text = (docstring(head, '') + '\nfrom __future__ import annotations\n\nfrom collections.abc import Mapping\nfrom typing import Any\n\n'
                'from . import _runtime as rt\n\n'
                f'PROFILE = {co.id!r}\nENTRY_IRI = {co.base!r}\n'
                f'COMPOSITION = {tuple(co.closure)!r}\n"""The member profiles, each checked by its own module (PY-10, D93)."""\n'
                f'ROOTS = {tuple(co.roots)!r}\n\n'
                f'COMPOSED: tuple[tuple[tuple[Any, ...], tuple[str, ...]], ...] = {pyrepr(tuple(self.composed()))}\n'
                '"""Rules applied when two profiles are composed (RT-04): (rule, root Type value forms)."""\n\n'
                f'CLOSED: rt.Closed = {pyrepr(dict(sorted(self.closed_table().items())))}\n'
                '"""The keys some CDIF profile selects and their members, per reached class (IS 7.3, Q-29), or the review '
                'message of undeclared profile content (D91); other keys are reported, not rejected (D88)."""\n\n\n'
                'def validate(data: str | bytes | Mapping[str, Any]) -> Any:\n'
                '    """PY-10: `validate_entry` for this composite; returns the typed root of the first member\'s module."""\n'
                '    return rt.validate_entry(data, PROFILE)\n')
        return text


def write_package(m: Model, out: Path) -> tuple[list[Path], list[list[str]], dict[str, list[str]], list[str]]:
    """`cdif_models/` with one module per profile, `_runtime.py`, `__init__.py`, `py.typed` and `pyproject.toml`
    (PY-02, PY-17). Returns the files, coverage rows (REP-03) and notes per profile (smart unions, graph-only)."""
    pkg = out / 'cdif_models'
    pkg.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    coverage: list[list[str]] = []
    notes: dict[str, list[str]] = {}
    warnings: list[str] = []
    for pr in m.profiles.values():
        pm = ProfileModule(m, pr)
        (pkg / f'{pr.id}.py').write_text(pm.build(), encoding='utf-8')
        files.append(pkg / f'{pr.id}.py')
        coverage += [[pr.id, 'pydantic', *c] for c in pm.coverage]
        warnings += pm.warnings
        notes[pr.id] = [f'smart union (Type values do not decide): {w}' for w in pm.smart_unions] + \
                       [f'graph-only: {g}' for g in pm.graph_only]
    for co in m.composites.values():                      # PY-10, D93
        (pkg / f'{co.id}.py').write_text(CompositeModule(m, co).build(), encoding='utf-8')
        files.append(pkg / f'{co.id}.py')
    shutil.copyfile(RUNTIME, pkg / '_runtime.py')
    version = f'{".".join(m.release)}.{PACKAGE_PATCH}'
    names = sorted(m.profiles)
    (pkg / '__init__.py').write_text(
        f'"""CDIF {".".join(m.release)} Pydantic models, one module per profile (generated by cdifm2t {__version__})."""\n\n'
        f'from ._runtime import (\n    CdifRuleWarning,\n    CdifUndeclaredWarning,\n    CdifUnselectedWarning,\n    EntryError,\n'
        f'    as_list,\n    resolve,\n    undeclared_properties,\n    unselected_properties,\n    validate_entry,\n)\n\n'
        f'__version__ = {version!r}\nPROFILES = {tuple(names)!r}\nCOMPOSITES = {tuple(m.composites)!r}\n\n'
        f"__all__ = [\n    'COMPOSITES',\n    'PROFILES',\n    'CdifRuleWarning',\n    'CdifUndeclaredWarning',\n    'CdifUnselectedWarning',\n"
        f"    'EntryError',\n    'as_list',\n    'resolve',\n    'undeclared_properties',\n    'unselected_properties',\n"
        f"    'validate_entry',\n]\n", encoding='utf-8')
    (pkg / 'py.typed').write_text('', encoding='utf-8')
    (out / 'pyproject.toml').write_text(
        '[build-system]\nrequires = ["setuptools>=68"]\nbuild-backend = "setuptools.build_meta"\n\n'
        f'[project]\nname = "cdif-models"\nversion = "{version}"\n'
        f'description = "Pydantic models of the CDIF {".".join(m.release)} profiles (generated by cdifm2t)"\n'
        'requires-python = ">=3.11"\ndependencies = ["pydantic>=2.7,<3"]\n\n'
        '[tool.setuptools]\npackages = ["cdif_models"]\n\n[tool.setuptools.package-data]\ncdif_models = ["py.typed"]\n\n'
        '[tool.mypy]\nstrict = true\n\n[tool.ruff]\nline-length = 120\n\n[tool.ruff.lint]\n'
        'select = ["E", "F", "W", "B", "UP", "I", "C4", "ISC", "RUF"]\n'
        'ignore = ["E501"]  # generated docstrings and data keep the model text on one line\n', encoding='utf-8')
    files += [pkg / '_runtime.py', pkg / '__init__.py', pkg / 'py.typed', out / 'pyproject.toml']
    return files, coverage, notes, warnings


def imports(text: str) -> str:
    """The import block, with only the names the module uses (ruff F401)."""
    def used(n: str) -> bool:
        return re.search(rf'(?<![\w.]){n}\b', text.replace('@@IMPORTS@@', '')) is not None
    typing_ = [n for n in ('Annotated', 'Any', 'Literal', 'Self') if used(n)]
    pyd = [n for n in ('AfterValidator', 'Discriminator', 'Field', 'Tag', 'TypeAdapter', 'ValidationInfo', 'model_validator') if used(n)]
    return ('from __future__ import annotations\n\nfrom collections.abc import Mapping\n'
            f'from typing import {", ".join(typing_)}\n\nfrom pydantic import {", ".join(pyd)}\n\nfrom . import _runtime as rt\n\n')


def pyrepr(x: Any, indent: str = '') -> str:
    """Deterministic Python literal, one dict entry per line, strings never split (ruff ISC)."""
    if isinstance(x, dict) and x:
        inner = indent + '    '
        return '{\n' + ''.join(f'{inner}{k!r}: {pyrepr(v, inner)},\n' for k, v in x.items()) + indent + '}'
    if isinstance(x, (list, tuple)) and len(x) > 1 and any(isinstance(v, dict) for v in x):
        inner = indent + '    '
        body = ''.join(f'{inner}{pyrepr(v, inner)},\n' for v in x)
        return ('(' if isinstance(x, tuple) else '[') + '\n' + body + indent + (')' if isinstance(x, tuple) else ']')
    return repr(x)
