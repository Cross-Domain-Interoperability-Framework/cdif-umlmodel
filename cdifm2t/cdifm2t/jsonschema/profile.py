"""JSON Schema profile artifacts `<profile>.schema.json` (spec section 4, JS-01 to JS-09, JS-11; IS 4 to 7)."""
from __future__ import annotations

import json
from typing import Any

from ..model import Classifier, Model, Profile, Property, Rule
from ..rules import JsonRules, Untranslatable
from ..scope import narrowing
from .common import DIALECT, ID_REF, TYPED_LITERAL, ref

NODE = ('ordinary', 'value')


def entry_classes(m: Model, pr: Profile) -> list[str]:
    """The classes the profile checks (JS-02, D93): its selected classes, the roots and the classes its rules are placed
    on; abstract classes excluded (copy-down). A profile checks only what it selects: no reach, no route-only
    properties (JS-04a, removed by D93)."""
    ids = set(pr.selection) | set(pr.roots)
    for rid in pr.rules:
        r = m.rules[rid]
        if not r.composed:
            ids |= set(r.places)
    return sorted(c for c in ids if m.classifiers[c].kind in NODE + ('datatype',))


def unreached(m: Model, pr: Profile, entries: list[str]) -> list[str]:
    """JS-14 (D93): the checked classes with Type values that no path of the profile's own selected properties leads to
    from the roots (embedded or shared values, co-types included). Only the head of an unreached chain is listed: the
    classes it leads to are checked through its entry. They are applied wherever a node carrying all their Type values
    occurs, as SHACL's targets do (cdif_artifactgen's walk, its assumption A2)."""
    seen: set[str] = set()

    def visit(todo: list[str]) -> None:
        while todo:
            cid = todo.pop()
            if cid in seen:
                continue
            seen.add(cid)
            nxt = [s for s in m.classifiers[cid].co_types if s in entries]
            for up in selected(m, pr, cid):
                p = effective(m, pr, up.id, cid)
                if p.upper != 0:
                    nxt += [a.type for a in p.alternatives if a.embedding != 'none' and a.type in entries]
            todo += [x for x in nxt if x not in seen]

    visit([r for r in pr.roots if r in entries])
    gaps = []
    for c in entries:
        if c not in seen and m.classifiers[c].kind in NODE and m.classifiers[c].type_values:
            gaps.append(c)
            visit([c])
    return gaps


def effective(m: Model, pr: Profile, pid: str, cid: str) -> Property:
    """The property as the profile sees it on class `cid`: the narrowed profile property where there is one (IS 7.2, JS-06)."""
    n = narrowing(m, pr, pid, cid)
    return m.properties[n] if n else m.properties[pid]


def selected(m: Model, pr: Profile, cid: str) -> list[Property]:
    """Selected properties of a class, including those selected on an abstract ancestor (copy-down)."""
    ids: list[str] = []
    c: Classifier | None = m.classifiers[cid]
    while c is not None:
        for pid in pr.selection.get(c.id, []):
            if pid not in ids:
                ids.append(pid)
        c = m.classifiers.get(c.general or '')
    keys = {m.properties[pid].key for pid in ids}
    return [p for p in m.classifiers[cid].properties if p.key in keys]      # flattened: one property per key, model order


class ProfileSchema:
    def __init__(self, m: Model, pr: Profile):
        self.m, self.pr = m, pr
        self.defs: dict[str, Any] = {}
        self.entries = entry_classes(m, pr)
        self.stubs: list[str] = []                               # JS-13: reached value classes the profile does not select
        self.rules = JsonRules(m)
        self.coverage: list[tuple[str, str, str, str]] = []     # (rule, place, outcome, construct) for REP-03

    # ------------------------------------------------------------------ leaf types (IS 4.6)
    def literal(self, tid: str) -> dict[str, Any]:
        m = self.m
        if tid == 'prim:String':
            return {'type': 'string', 'minLength': 1}
        if tid == 'prim:Integer':
            return {'type': 'integer'}
        if tid == 'prim:Boolean':
            return {'type': 'boolean'}
        c = m.classifiers[tid]
        if c.kind == 'xsd':
            if c.name == 'decimal':
                return {'type': 'number'}
            return {'type': 'string', 'minLength': 1, 'pattern': c.pattern} if c.pattern else {'type': 'string', 'minLength': 1}
        if c.kind == 'pattern':
            base = self.literal(c.base or 'prim:String')
            return dict(base, pattern=c.pattern) if 'pattern' not in base else {'allOf': [base, {'pattern': c.pattern}]}
        if c.kind == 'enumeration':
            self.defs.setdefault(tid, {'title': c.name, 'type': 'string', 'enum': [v for _, v in c.literals],
                                       **({'description': c.comment.description()} if c.comment and c.comment.description() else {})})
            return ref(tid)
        if c.kind == 'langstring':
            lang = m.classifiers.get('xsd.language')
            self.defs.setdefault(tid, {'title': c.name, 'type': 'object', 'additionalProperties': False, 'required': ['@value', '@language'],
                                       'properties': {'@value': {'type': 'string', 'minLength': 1},
                                                      '@language': {'type': 'string', 'pattern': lang.pattern if lang and lang.pattern else '^.+$'}}})
            return ref(tid)
        if c.kind == 'primitive':                       # geosparql:wktLiteral and the like: a typed literal object
            return {'type': 'object', 'required': ['@type', '@value'],
                    'properties': {'@type': {'enum': [c.curie, c.iri]}, '@value': {'type': 'string', 'minLength': 1}}}
        raise ValueError(f'no JSON Schema form for {tid}')

    # ------------------------------------------------------------------ values (IS 5)
    def alternative(self, tid: str, embedding: str | None) -> dict[str, Any]:
        m = self.m
        if tid.startswith('prim:'):
            return self.literal(tid)
        c = m.classifiers[tid]
        if c.kind == 'reference':
            return ref('idRef')
        if c.kind in NODE:
            if tid not in self.entries and tid not in self.stubs and embedding != 'none':
                self.stubs.append(tid)                   # JS-13: Type values and identity only
            node = ref(tid)
            if embedding == 'none':
                return ref('idRef')
            if embedding == 'shared':
                return {'anyOf': [node, ref('idRef')]}
            return node
        if c.kind == 'datatype':
            if tid not in self.entries:
                self.entries.append(tid)
                self.defs[tid] = self.entry(tid)
            return ref(tid)
        return self.literal(tid)

    def value(self, p: Property) -> dict[str, Any]:
        alts = [self.alternative(a.type, a.embedding) for a in p.alternatives]
        uniq: list[dict[str, Any]] = []
        for a in alts:
            if a not in uniq:
                uniq.append(a)
        one = uniq[0] if len(uniq) == 1 else {'anyOf': uniq}
        if p.ordered:                                   # IS 5.3: {"@list"} or a plain array, at least one value
            lst: dict[str, Any] = {'type': 'array', 'items': one, 'minItems': max(p.lower, 1)}
            if p.upper is not None:
                lst['maxItems'] = p.upper
            s: dict[str, Any] = {'anyOf': [
                {'type': 'object', 'additionalProperties': False, 'required': ['@list'], 'properties': {'@list': lst}},
                dict(lst, uniqueItems=True)]}                                                   # D83 (4) for the plain array
        elif not p.repeatable:
            s = dict(one) if '$ref' not in one else {'allOf': [one]}
        else:
            arr: dict[str, Any] = {'type': 'array', 'items': one, 'uniqueItems': True}     # D83 (4)
            if p.lower:
                arr['minItems'] = p.lower
            if p.upper is not None:
                arr['maxItems'] = p.upper
            s = {'anyOf': [one, arr]} if self.pr.form == 'single-or-array' and p.lower <= 1 else arr
        if p.default is not None:
            t = self.m.classifiers.get(p.type)
            s['default'] = {'@id': p.default} if t is not None and t.kind == 'reference' else p.default
        if p.comment and p.comment.description():
            s['description'] = p.comment.description()
        return s

    # ------------------------------------------------------------------ class entries (JS-02, JS-04 to JS-08)
    def type_check(self, c: Classifier) -> list[dict[str, Any]]:
        return [self.rules.type_contains(tv) for tv in c.type_values]

    def identity(self, c: Classifier, props: dict[str, Any], required: list[str], all_of: list[dict[str, Any]]) -> None:
        """IS 4.2, 4.3: identity and Type values of a node."""
        if c.identity == 'required':
            props['@id'] = {'type': 'string', 'pattern': '^(?!_:)'}
            required.append('@id')
        elif c.identity == 'optional':
            props['@id'] = {'type': 'string', 'pattern': '^(?!_:)'}
        else:
            props['@id'] = False
        if c.type_values:
            required.append('@type')
            props['@type'] = {'type': 'array', 'items': {'type': 'string'}}      # JS-15 (D97): always an array
            all_of += self.type_check(c)
        props['@context'] = {}

    def stub(self, cid: str) -> dict[str, Any]:
        """JS-13 (D93): a class a selected property leads to that the profile does not select. Only its Type values and
        identity are checked; its properties are open (as cdif_artifactgen's stub entries, its assumption A3)."""
        c = self.m.classifiers[cid]
        props: dict[str, Any] = {}
        required: list[str] = []
        all_of: list[dict[str, Any]] = []
        self.identity(c, props, required, all_of)
        e: dict[str, Any] = {'title': c.name, 'type': 'object', 'properties': props,
                             'description': f'{c.curie or c.name}: not selected by {self.pr.id}. Only its Type values and '
                                            'identity are checked here; its properties are open (JS-13, D93).'}
        if required:
            e['required'] = required
        if all_of:
            e['allOf'] = all_of
        return e

    def entry(self, cid: str) -> dict[str, Any]:
        m, c = self.m, self.m.classifiers[cid]
        props: dict[str, Any] = {}
        required: list[str] = []
        all_of: list[dict[str, Any]] = []
        notes: list[str] = []
        if c.kind in NODE:
            self.identity(c, props, required, all_of)
        sel = selected(m, self.pr, cid)
        for up in sel:
            p = effective(m, self.pr, up.id, cid)
            if p.upper == 0:
                props[up.key] = False
                continue
            props[up.key] = self.value(p)
            if p.lower >= 1:
                required.append(up.key)
        for sup in c.co_types:                         # IS 6: if @type contains the supplier's type, then its schema
            if sup in self.entries and m.classifiers[sup].type_values:
                all_of.append({'if': self.rules.type_contains(m.classifiers[sup].type_values[0]), 'then': ref(sup)})
        for r in self.placed(cid):
            form, note = self.rule(r, cid)
            if form is not None:
                all_of.append(form)
            if note:
                notes.append(note)
        e: dict[str, Any] = {'title': c.name, 'type': 'object', 'properties': props}
        desc = '\n\n'.join(x for x in [c.comment.description() if c.comment else '', '\n'.join(notes)] if x)
        if desc:
            e['description'] = desc
        if required:
            e['required'] = required
        if all_of:
            e['allOf'] = all_of
        ex = self.examples(c)
        if ex:
            e['examples'] = ex
        return e

    def walk(self, gaps: list[str]) -> dict[str, Any]:
        """JS-14 (D93): applies the entries of the unreached classes to every node that carries all their Type values."""
        cond = [{'if': {'allOf': self.type_check(self.m.classifiers[c])}, 'then': ref(c)} for c in gaps]
        return {'description': 'Applies the entries of ' + ', '.join(gaps) + f' to every node carrying all their Type '
                               f'values: {self.pr.id} selects these classes, but no property it selects leads to them '
                               '(JS-14, D93; as SHACL targets them).',
                'anyOf': [{'type': ['string', 'number', 'boolean', 'null']},
                          {'type': 'array', 'items': ref('walk')},
                          {'type': 'object', 'allOf': cond, 'additionalProperties': ref('walk')}]}

    def placed(self, cid: str) -> list[Rule]:
        """Rules of this profile, and Universe rules, placed on the class (RT-01); composed rules go to entry points (RT-04)."""
        out = []
        for r in self.m.rules.values():
            if cid in r.places and not r.composed and (r.profile == self.pr.id or r.profile is None):
                out.append(r)
        return out

    def rule(self, r: Rule, cid: str) -> tuple[dict[str, Any] | None, str]:
        """RT-03, RT-10: violations as subschemas; warnings and inexpressible constructs as notes."""
        note = f'{r.name} ({r.severity}): {r.message}'
        if r.kind == 'scope':                          # RT-13, D90: narrows the SHACL target, not a constraint
            self.coverage.append((r.name, cid, 'note', 'scope'))
            return None, f'{r.name} (scope): {r.message} (narrows the SHACL target)'
        if r.severity == 'warning':
            self.coverage.append((r.name, cid, 'note', 'warning'))
            return None, note
        try:
            form = self.rules.rule(r, cid)
        except Untranslatable as e:
            self.coverage.append((r.name, cid, 'note', str(e)))
            return None, note + ' (checked in SHACL only)'
        self.coverage.append((r.name, cid, 'emitted', ''))
        return form, ''

    @staticmethod
    def examples(c: Classifier) -> list[Any]:
        """JS-09: Examples sections whose snippets parse as JSON."""
        out = []
        if c.comment and c.comment.plain.get('Examples'):
            for block in c.comment.plain['Examples'].split('\n\n'):
                try:
                    out.append(json.loads(block))
                except ValueError:
                    pass
        return out

    # ------------------------------------------------------------------ document (JS-01, JS-03)
    def build(self) -> dict[str, Any]:
        m, pr = self.m, self.pr
        for cid in list(self.entries):
            if m.classifiers[cid].kind in NODE:
                self.defs[cid] = self.entry(cid)
        for cid in list(self.entries):
            if cid not in self.defs:
                self.defs[cid] = self.entry(cid)
        for cid in self.stubs:
            self.defs[cid] = self.stub(cid)
        gaps = unreached(m, pr, self.entries)
        if gaps:
            self.defs['walk'] = self.walk(gaps)
        self.defs['idRef'] = ID_REF
        self.defs['typedLiteral'] = TYPED_LITERAL
        self.defs['context'] = context_schema(m)
        doc: dict[str, Any] = {
            '$schema': DIALECT, '$id': f'{pr.id}.schema.json', 'title': f'{pr.title} {".".join(m.release)}',
            'description': (pr.comment.plain.get('Definition', '') if pr.comment else '') or pr.title,
            'type': 'object', 'required': ['@context'], 'properties': {'@context': ref('context')},
            'anyOf': [ref(r) for r in pr.roots], '$defs': dict(sorted(self.defs.items()))}
        if gaps:
            doc['allOf'] = [ref('walk')]
        return doc


def context_schema(m: Model) -> dict[str, Any]:
    """CTX-03: an object, an IRI string or an array of these; in the object form every prefix the model defines maps
    to the model's namespace; other entries are free; no prefix is required on its own."""
    obj = {'type': 'object', 'properties': {p: {'const': n} for p, n in m.prefixes.items()}}
    one = {'anyOf': [{'type': 'string', 'minLength': 1}, obj]}
    return {'anyOf': [one, {'type': 'array', 'items': one, 'minItems': 1}]}


def profile_schema(m: Model, pr: Profile) -> tuple[dict[str, Any], list[tuple[str, str, str, str]]]:
    ps = ProfileSchema(m, pr)
    return ps.build(), ps.coverage
