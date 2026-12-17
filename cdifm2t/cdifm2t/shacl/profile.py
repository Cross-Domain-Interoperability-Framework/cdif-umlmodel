"""SHACL profile shapes `<profile>.shacl.ttl` (spec section 5, SH-01 to SH-09; RT-08; IS 4 to 7).

The shapes graph is `<conformsTo>/shapes`. Every class the profile checks gets a shape (jsonschema.profile.entry_classes:
its selected classes, roots and rule places, D93); untargeted classes are checked by sh:node from the selected properties
that lead to them. A value class the profile does not select gets a stub shape: Type values and identity only (SH-04,
JS-13). Properties the profile does not select are not constrained (JS-04a removed by D93).
"""
from __future__ import annotations

import re
from typing import Any

from ..jsonschema.profile import effective, entry_classes, selected
from ..model import Classifier, Model, Profile, Property, Rule
from ..rules import ShaclRules, Untranslatable
from . import turtle as t

NODE = ('ordinary', 'value')


def graph_iri(pr: Profile) -> str:
    return f'{pr.conforms_to}/shapes'


def local(x: str) -> str:
    return x.replace(':', '_').replace('.', '_')


def targeted(c: Classifier) -> bool:
    """SH-03: sh:targetClass only where the Type value is the class's own CURIE."""
    return c.kind == 'ordinary' and c.type_values == [c.curie]


def exclusion(m: Model, c: Classifier) -> list[tuple[str, str]]:
    """SH-07, D59 (1), D89: a class whose Type value is also a context class's excludes that class's nodes. The conditions are
    every context class's `schema:additionalType has value X` rule (ruleCORE11), as ('additionalType', X), and its
    `(inverse of P) present` rule (ruleMF14), as ('inverse', P); in every profile."""
    if not targeted(c):
        return []
    out: list[tuple[str, str]] = []
    for o in m.classifiers.values():
        if o.id != c.id and o.kind in NODE and c.type_values[0] in o.type_values and not targeted(o):
            for r in m.rules.values():
                if r.applies_to == o.id:
                    mm = re.search(r'then=schema:additionalType has value (\S+)$', r.line)
                    mi = re.search(r'then=\(inverse of (\S+)\) present$', r.line)
                    cond = ('additionalType', mm.group(1)) if mm else ('inverse', mi.group(1)) if mi else None
                    if cond and cond not in out:
                        out.append(cond)
    return out


def exclusion_shape(cond: tuple[str, str]) -> str:
    """The SHACL condition of an exclusion: the node is a context node."""
    kind, x = cond
    path = 'schema:additionalType' if kind == 'additionalType' else t.bnode([('sh:inversePath', x)])
    return t.bnode([('sh:property', t.bnode([('sh:path', path)] + ([('sh:hasValue', x)] if kind == 'additionalType' else [('sh:minCount', '1')])))])


def exclusion_filter(m: Model, cond: tuple[str, str]) -> str:
    """The SPARQL form of an exclusion condition (a filter in the rule's query)."""
    kind, x = cond
    if kind == 'additionalType':
        return f'FILTER NOT EXISTS {{ $this <{m.expand("schema:additionalType")}> <{m.expand(x)}> }} '
    return f'FILTER NOT EXISTS {{ ?s0 <{m.expand(x)}> $this }} '


def scope(m: Model, c: Classifier, closure: list[str] | None = None) -> list[Any]:
    """RT-13, D90: the conditions of the scope rules placed on the class (one per conjunct of `then`), from the profiles in
    `closure` and the Universe (all profiles when `closure` is None). They narrow every target of the class's nodes."""
    return [e[1] for r in m.rules.values() if r.kind == 'scope' and c.id in r.places
            and (closure is None or r.profile is None or r.profile in closure) for e in r.effect[1]]


def scope_filters(m: Model, c: Classifier, conds: list[Any]) -> str:
    """D90: a scope as SPARQL filters on ?this (FILTER EXISTS, or FILTER NOT EXISTS for a `not`)."""
    sr = ShaclRules(m)
    return ''.join(sr.sparql_cond(x, [c.id]) + ' ' for x in conds)


def scoped(m: Model, c: Classifier, conds: list[Any], body: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """D90: a sh:targetClass shape checks its body only on the nodes in scope: sh:or ( [ sh:not scope ] [ body ] )."""
    if not conds:
        return body
    sr = ShaclRules(m)
    inside = [pair for x in conds for pair in sr.cond(x, [c.id], False)]
    return [('sh:or', t.lst([t.bnode([('sh:not', t.bnode(inside))]), t.bnode(body)]))]


def sparql_target(m: Model, c: Classifier, filters: str = '') -> str:
    """RT-08 (Q-24): the nodes reached through the properties whose resolved type is the class; `filters` narrow them (D90)."""
    keys = sorted({p.key for k in m.classifiers.values() if k.kind in NODE + ('abstract', 'datatype', 'profile-class') for p in k.properties
                   if any(a.type == c.id for a in p.alternatives) and p.iri})
    typed = f' ?this a <{m.expand(c.type_values[0])}> .' if c.type_values else ''
    vals = ' '.join(f'<{m.expand(k)}>' for k in keys)
    sel = f'SELECT DISTINCT ?this WHERE {{ ?s ?p ?this . VALUES ?p {{ {vals} }}{typed} {filters}}}'
    return t.bnode([('a', 'sh:SPARQLTarget'), ('sh:select', '"""' + sel + '"""')])


class Recursive:
    """SH-04, D89: the properties whose values can reach the property's own class again through embedded values (a cycle);
    `(class, key) in r`. Edges: the alternatives in the profile's classes that a class shape could check by sh:node."""

    def __init__(self, m: Model, pr: Profile, entries: list[str]):
        ents = set(entries)
        edges: dict[str, set[tuple[str, str]]] = {}
        for cid in entries:
            edges[cid] = {(p.key, a.type) for p in selected(m, pr, cid)
                          for a in effective(m, pr, p.id, cid).alternatives
                          if a.type in ents and a.embedding != 'none' and m.classifiers[a.type].kind in NODE + ('datatype',)}
        reach: dict[str, set[str]] = {}
        for cid in entries:
            seen = {cid}
            todo = [cid]
            while todo:
                for _, v in edges[todo.pop()]:
                    if v not in seen:
                        seen.add(v)
                        todo.append(v)
            reach[cid] = seen
        self.pairs = {(cid, k) for cid in entries for k, v in edges[cid] if cid in reach[v]}
        self.values_reached = {v for cid in entries for k, v in edges[cid] if (cid, k) in self.pairs}

    def __contains__(self, x: object) -> bool:
        return x in self.pairs


class ProfileShapes:
    def __init__(self, m: Model, pr: Profile):
        self.m, self.pr = m, pr
        self.g = graph_iri(pr)
        self.entries = entry_classes(m, pr)
        self.stubs: list[str] = []                     # SH-04, JS-13: reached value classes the profile does not select
        self.coverage: list[tuple[str, str, str, str]] = []
        self.recursive = Recursive(m, pr, self.entries)
        self.own_target = {cid for cid in self.entries if self.has_own_target(m.classifiers[cid])}

    def has_own_target(self, c: Classifier) -> bool:
        """SH-03, D89: a context class reached through a recursive property gets a `-target` shape of its own."""
        return (not targeted(c) and c.kind in NODE and bool(c.type_values) and c.id in self.pr.selection
                and c.id in self.recursive.values_reached)

    def shape(self, cid: str) -> str:
        return t.iri(f'{self.g}#{local(cid)}')

    # ------------------------------------------------------------------ values (IS 4.6, 5.4, 9)
    def literal(self, tid: str) -> list[tuple[str, str]]:
        m = self.m
        if tid == 'prim:String':
            return [('sh:datatype', 'xsd:string'), ('sh:minLength', '1')]
        if tid == 'prim:Integer':
            return [('sh:datatype', 'xsd:integer')]
        if tid == 'prim:Boolean':
            return [('sh:datatype', 'xsd:boolean')]
        c = m.classifiers[tid]
        if c.kind == 'xsd':
            if c.name == 'decimal':
                return [('sh:or', '( [ sh:datatype xsd:decimal ] [ sh:datatype xsd:integer ] [ sh:datatype xsd:double ] )')]
            alt = [('sh:datatype', 'xsd:string')] + ([('sh:pattern', t.lit(c.pattern))] if c.pattern else [])
            return [('sh:or', t.lst([t.bnode([('sh:datatype', c.curie or '')]), t.bnode(alt)]))]
        if c.kind == 'pattern':
            return self.literal(c.base or 'prim:String') + [('sh:pattern', t.lit(c.pattern or ''))]
        if c.kind == 'enumeration':
            return [('sh:in', t.lst(t.lit(v) for _, v in c.literals))]
        if c.kind == 'langstring':
            return [('sh:datatype', 'rdf:langString')]
        if c.kind == 'primitive':
            return [('sh:datatype', c.curie or '')]
        raise ValueError(tid)

    def alternative(self, tid: str, embedding: str | None, flat: bool = False) -> list[tuple[str, str]]:
        """`flat` (D89): a recursive property checks the value's type (sh:class), not its shape; so does a value whose class
        has a `-target` shape of its own (D90), so that a failing value is reported once, on the value."""
        m = self.m
        if tid.startswith('prim:'):
            return self.literal(tid)
        c = m.classifiers[tid]
        if c.kind == 'reference':
            return [('sh:nodeKind', 'sh:IRI')]
        if c.kind in NODE or c.kind == 'datatype':
            if (flat or tid in self.own_target) and c.type_values:
                node = [('sh:class', c.type_values[0])]
            elif tid in self.entries:
                node = [('sh:node', self.shape(tid))]
            elif c.kind == 'datatype':
                node = [('sh:nodeKind', 'sh:BlankNodeOrIRI')]
            else:                                      # JS-13: a class the profile does not select
                if tid not in self.stubs and embedding != 'none':
                    self.stubs.append(tid)
                node = [('sh:node', t.iri(f'{self.g}#{local(tid)}-stub'))]
            if embedding == 'none':
                return [('sh:nodeKind', 'sh:IRI')]
            if embedding == 'shared':
                return [('sh:or', t.lst([t.bnode(node), t.bnode([('sh:nodeKind', 'sh:IRI')])]))]
            return node
        return self.literal(tid)

    def values(self, p: Property, flat: bool = False) -> list[tuple[str, str]]:
        alts: list[list[tuple[str, str]]] = []
        for a in p.alternatives:
            x = self.alternative(a.type, a.embedding, flat)
            if x not in alts:
                alts.append(x)
        return alts[0] if len(alts) == 1 else [('sh:or', t.lst(t.bnode(a) for a in alts))]

    def property_shapes(self, up: Property, p: Property, flat: bool = False) -> list[tuple[str, str]]:
        """SH-04, IS 5.2/5.3: one property shape; an ordered property gets the list head and the member shape."""
        info = [('sh:name', t.lit(up.key))]
        if p.comment and p.comment.description():
            info.append(('sh:description', t.lit(p.comment.description())))
        if p.upper == 0:
            return [('sh:property', t.bnode([('sh:path', up.key), ('sh:maxCount', '0')]))]
        if p.ordered:                                  # IS 5.3: a non-empty list, or the members as plain values
            head = [('sh:path', up.key), ('sh:or', t.lst([list_head(), t.bnode(self.values(p, flat))])),
                    ('sh:not', t.bnode([('sh:hasValue', 'rdf:nil')]))]        # an empty @list is rdf:nil
            head += ([('sh:minCount', '1')] if p.lower else []) + ([('sh:maxCount', str(p.upper))] if p.upper is not None else [])
            member = [('sh:path', f'( {up.key} [ sh:zeroOrMorePath rdf:rest ] rdf:first )')] + info + self.values(p, flat)
            if p.upper is not None:
                member.append(('sh:maxCount', str(p.upper)))
            return [('sh:property', t.bnode(head)), ('sh:property', t.bnode(member))]
        pairs = [('sh:path', up.key)] + info
        if p.lower:
            pairs.append(('sh:minCount', str(p.lower)))
        if p.upper is not None:
            pairs.append(('sh:maxCount', str(p.upper)))
        return [('sh:property', t.bnode(pairs + self.values(p, flat)))]

    # ------------------------------------------------------------------ class shapes (SH-02, SH-03, SH-05, SH-07, SH-08)
    def class_shape(self, cid: str) -> str:
        m, c = self.m, self.m.classifiers[cid]
        body: list[tuple[str, str]] = [('sh:name', t.lit(c.name))]
        if c.comment and c.comment.description():
            body.append(('sh:description', t.lit(c.comment.description())))
        if c.kind in NODE:
            body.append(('sh:nodeKind', {'required': 'sh:IRI', 'optional': 'sh:BlankNodeOrIRI', 'forbidden': 'sh:BlankNode'}[c.identity]))
            for tv in c.type_values:
                body.append(('sh:property', t.bnode([('sh:path', 'rdf:type'), ('sh:hasValue', tv)])))
        sel = selected(m, self.pr, cid)
        for up in sel:
            body += self.property_shapes(up, effective(m, self.pr, up.id, cid), (cid, up.key) in self.recursive)
        out = [t.subject(self.shape(cid), body)]
        sc = scope(m, c, self.pr.closure)
        if targeted(c):
            ex = exclusion(m, c)
            tv = c.type_values[0]
            if ex:
                check = [('sh:or', t.lst([exclusion_shape(x) for x in ex] + [t.bnode([('sh:node', self.shape(cid))])]))]
            else:
                check = [('sh:node', self.shape(cid))]
            out.append(t.subject(t.iri(f'{self.g}#{local(cid)}-target'), [('sh:targetClass', tv)] + scoped(m, c, sc, check)))
        elif cid in self.own_target:                   # SH-03, D89: checked here, not by sh:node; D90: in scope only
            out.append(t.subject(t.iri(f'{self.g}#{local(cid)}-target'),
                                 [('sh:target', sparql_target(m, c, scope_filters(m, c, sc))), ('sh:node', self.shape(cid))]))
        return '\n'.join(out)

    def stub_shape(self, cid: str) -> str:
        """SH-04, JS-13 (D93): a class a selected property leads to that the profile does not select: its Type values
        and identity only (as cdif_artifactgen's stub shapes, its assumption A3)."""
        c = self.m.classifiers[cid]
        body: list[tuple[str, str]] = [
            ('sh:name', t.lit(f'{c.name} (not selected)')),
            ('sh:description', t.lit(f'{c.curie or c.name}: not selected by {self.pr.id}. Only its Type values and identity '
                                     'are checked here (JS-13, D93).')),
            ('sh:nodeKind', {'required': 'sh:IRI', 'optional': 'sh:BlankNodeOrIRI', 'forbidden': 'sh:BlankNode'}[c.identity])]
        for tv in c.type_values:
            body.append(('sh:property', t.bnode([('sh:path', 'rdf:type'), ('sh:hasValue', tv)])))
        return t.subject(t.iri(f'{self.g}#{local(cid)}-stub'), body)

    # ------------------------------------------------------------------ rule shapes (RT-01 to RT-12)
    def rule_shapes(self, r: Rule, places: list[str] | None = None) -> list[str]:
        out = []
        places = [p for p in (places if places is not None else r.places) if p in self.entries]
        for place in places:
            name = r.name if len(r.places) == 1 else f'{r.name}-{local(place)}'
            out.append(rule_shape(self.m, r, place, f'{self.g}#{name}', self.pr.closure))
            self.coverage.append((r.name, place, 'emitted', ''))
        return out

    def build(self) -> str:
        m, pr = self.m, self.pr
        parts = [t.prefixes(m.prefixes),
                 f'{t.iri(self.g)} a owl:Ontology ;\n    rdfs:label {t.lit(pr.title + " " + ".".join(m.release) + " - shapes")} .\n']
        for cid in self.entries:
            parts.append(self.class_shape(cid))
        for r in m.rules.values():
            if r.composed or not (r.profile == pr.id or r.profile is None):
                continue
            if r.kind == 'scope':                      # D90: narrows the class's targets (scope()), no shape of its own
                self.coverage += [(r.name, place, 'note', 'scope') for place in r.places if place in self.entries]
                continue
            parts += self.rule_shapes(r)
        parts += [self.stub_shape(cid) for cid in self.stubs]
        return '\n'.join(parts)


def list_head() -> str:
    """IS 5.3: a value that is a non-empty RDF list (an empty @list is rdf:nil and has no rdf:first)."""
    return t.bnode([('sh:property', t.bnode([('sh:path', 'rdf:first'), ('sh:minCount', '1')]))])


def rule_shape(m: Model, r: Rule, place: str, iri: str, closure: list[str] | None = None) -> str:
    """One rule shape: target, severity, message, constraints (RT-03, RT-08), D59 exclusion where needed, narrowed to the
    class's scope (D90; the scope rules of `closure`, see scope())."""
    c = m.classifiers[place]
    sr = ShaclRules(m)
    try:
        body = sr.rule(r, place, r.severity)
    except Untranslatable as e:                        # SHACL expresses every construct of the grammar (spec 6A)
        raise ValueError(f'{r.name}: {e}') from e
    sev = 'sh:Warning' if r.severity == 'warning' else 'sh:Violation'
    head: list[tuple[str, str]] = []
    ex = exclusion(m, c)
    sc = scope(m, c, closure)
    if targeted(c):
        head.append(('sh:targetClass', c.type_values[0]))
    else:
        head.append(('sh:target', sparql_target(m, c, scope_filters(m, c, sc))))
    head += [('sh:severity', sev), ('sh:message', t.lit(r.message))]
    if ex:
        sparql = [b for b in body if b[0] == 'sh:sparql']
        if sparql:                                     # SPARQL rules: one filter per exclusion condition in the query
            excl = ''.join(exclusion_filter(m, x) for x in ex)
            body = [(p, o.replace(' WHERE { ', ' WHERE { ' + excl, 1)) for p, o in body]
        else:
            body = [('sh:or', t.lst([exclusion_shape(x) for x in ex] + [t.bnode(body)]))]
    if sc and targeted(c):                             # D90: a SPARQL target is narrowed above
        if any(b[0] == 'sh:sparql' for b in body):
            body = [(p, o.replace(' WHERE { ', ' WHERE { ' + scope_filters(m, c, sc), 1)) for p, o in body]
        else:
            body = scoped(m, c, sc, body)
    return t.subject(t.iri(iri), head + body)


def profile_shapes(m: Model, pr: Profile) -> tuple[str, list[tuple[str, str, str, str]]]:
    ps = ProfileShapes(m, pr)
    return ps.build(), ps.coverage
