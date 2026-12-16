"""SHACL profile shapes `<profile>.shacl.ttl` (spec section 5, SH-01 to SH-09; RT-08; IS 4 to 7).

The shapes graph is `<conformsTo>/shapes`. Every class the entry point reaches gets a shape, so that untargeted classes
(context, value and DataType classes) are checked where they occur; properties the profile does not select are
route-only (no constraint of their own beyond leading to the class shapes).
"""
from __future__ import annotations

import re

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


def exclusion(m: Model, c: Classifier) -> str | None:
    """D59 (1): a class whose Type value is also a context class's excludes that class's nodes; the condition is the
    context class's `schema:additionalType has value X` rule (ruleCORE11)."""
    if not targeted(c):
        return None
    for o in m.classifiers.values():
        if o.id != c.id and o.kind in NODE and c.type_values[0] in o.type_values and not targeted(o):
            for r in m.rules.values():
                if r.applies_to == o.id:
                    mm = re.search(r'then=schema:additionalType has value (\S+)$', r.line)
                    if mm:
                        return t.bnode([('sh:property', t.bnode([('sh:path', 'schema:additionalType'), ('sh:hasValue', mm.group(1))]))])
    return None


def sparql_target(m: Model, c: Classifier) -> str:
    """RT-08 (Q-24): the nodes reached through the properties whose resolved type is the class."""
    keys = sorted({p.key for k in m.classifiers.values() if k.kind in NODE + ('abstract', 'datatype', 'profile-class') for p in k.properties
                   if any(a.type == c.id for a in p.alternatives) and p.iri})
    typed = f' ?this a <{m.expand(c.type_values[0])}> .' if c.type_values else ''
    vals = ' '.join(f'<{m.expand(k)}>' for k in keys)
    sel = f'SELECT DISTINCT ?this WHERE {{ ?s ?p ?this . VALUES ?p {{ {vals} }}{typed} }}'
    return t.bnode([('a', 'sh:SPARQLTarget'), ('sh:select', '"""' + sel + '"""')])


class ProfileShapes:
    def __init__(self, m: Model, pr: Profile):
        self.m, self.pr = m, pr
        self.g = graph_iri(pr)
        self.entries = entry_classes(m, pr)
        self.coverage: list[tuple[str, str, str, str]] = []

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

    def alternative(self, tid: str, embedding: str | None) -> list[tuple[str, str]]:
        m = self.m
        if tid.startswith('prim:'):
            return self.literal(tid)
        c = m.classifiers[tid]
        if c.kind == 'reference':
            return [('sh:nodeKind', 'sh:IRI')]
        if c.kind in NODE or c.kind == 'datatype':
            node = [('sh:node', self.shape(tid))] if tid in self.entries else [('sh:nodeKind', 'sh:BlankNodeOrIRI')]
            if embedding == 'none':
                return [('sh:nodeKind', 'sh:IRI')]
            if embedding == 'shared':
                return [('sh:or', t.lst([t.bnode(node), t.bnode([('sh:nodeKind', 'sh:IRI')])]))]
            return node
        return self.literal(tid)

    def values(self, p: Property) -> list[tuple[str, str]]:
        alts: list[list[tuple[str, str]]] = []
        for a in p.alternatives:
            x = self.alternative(a.type, a.embedding)
            if x not in alts:
                alts.append(x)
        return alts[0] if len(alts) == 1 else [('sh:or', t.lst(t.bnode(a) for a in alts))]

    def route(self, p: Property) -> list[tuple[str, str]] | None:
        """Route-only: values of untargeted classes are checked by sh:node; any other value passes."""
        m = self.m
        inner = [a.type for a in p.alternatives if a.type in self.entries and not targeted(m.classifiers[a.type])]
        if not inner:
            return None
        alts = [t.bnode([('sh:node', self.shape(x))]) for x in inner]
        others = [a.type for a in p.alternatives if a.type not in inner]
        if others:
            alts.append(t.bnode([('sh:not', t.bnode([('sh:or', t.lst(t.bnode([('sh:node', self.shape(x))]) for x in inner))]))]))
        return [('sh:or', t.lst(alts))] if len(alts) > 1 else [('sh:node', self.shape(inner[0]))]

    def property_shapes(self, up: Property, p: Property) -> list[tuple[str, str]]:
        """SH-04, IS 5.2/5.3: one property shape; an ordered property gets the list head and the member shape."""
        info = [('sh:name', t.lit(up.key))]
        if p.comment and p.comment.description():
            info.append(('sh:description', t.lit(p.comment.description())))
        if p.upper == 0:
            return [('sh:property', t.bnode([('sh:path', up.key), ('sh:maxCount', '0')]))]
        if p.ordered:                                  # IS 5.3: a non-empty list, or the members as plain values
            head = [('sh:path', up.key), ('sh:or', t.lst([list_head(), t.bnode(self.values(p))])),
                    ('sh:not', t.bnode([('sh:hasValue', 'rdf:nil')]))]        # an empty @list is rdf:nil
            head += ([('sh:minCount', '1')] if p.lower else []) + ([('sh:maxCount', str(p.upper))] if p.upper is not None else [])
            member = [('sh:path', f'( {up.key} [ sh:zeroOrMorePath rdf:rest ] rdf:first )')] + info + self.values(p)
            if p.upper is not None:
                member.append(('sh:maxCount', str(p.upper)))
            return [('sh:property', t.bnode(head)), ('sh:property', t.bnode(member))]
        pairs = [('sh:path', up.key)] + info
        if p.lower:
            pairs.append(('sh:minCount', str(p.lower)))
        if p.upper is not None:
            pairs.append(('sh:maxCount', str(p.upper)))
        return [('sh:property', t.bnode(pairs + self.values(p)))]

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
            body += self.property_shapes(up, effective(m, self.pr, up.id, cid))
        keys = {p.key for p in sel}
        for p in c.properties:
            if p.key not in keys and not p.key.startswith('@'):
                r = self.route(p)
                if r:
                    body.append(('sh:property', t.bnode([('sh:path', member_or_plain(p))] + r)))
        out = [t.subject(self.shape(cid), body)]
        if targeted(c):
            ex = exclusion(m, c)
            tv = c.type_values[0]
            if ex:
                out.append(t.subject(t.iri(f'{self.g}#{local(cid)}-target'),
                                     [('sh:targetClass', tv), ('sh:or', t.lst([ex, t.bnode([('sh:node', self.shape(cid))])]))]))
            else:
                out.append(t.subject(t.iri(f'{self.g}#{local(cid)}-target'), [('sh:targetClass', tv), ('sh:node', self.shape(cid))]))
        return '\n'.join(out)

    # ------------------------------------------------------------------ rule shapes (RT-01 to RT-12)
    def rule_shapes(self, r: Rule, places: list[str] | None = None) -> list[str]:
        out = []
        places = [p for p in (places if places is not None else r.places) if p in self.entries]
        for place in places:
            name = r.name if len(r.places) == 1 else f'{r.name}-{local(place)}'
            out.append(rule_shape(self.m, r, place, f'{self.g}#{name}'))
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
            parts += self.rule_shapes(r)
        return '\n'.join(parts)


def list_head() -> str:
    """IS 5.3: a value that is a non-empty RDF list (an empty @list is rdf:nil and has no rdf:first)."""
    return t.bnode([('sh:property', t.bnode([('sh:path', 'rdf:first'), ('sh:minCount', '1')]))])


def member_or_plain(p: Property) -> str:
    return f'( {p.key} [ sh:zeroOrMorePath rdf:rest ] rdf:first )' if p.ordered else p.key


def rule_shape(m: Model, r: Rule, place: str, iri: str) -> str:
    """One rule shape: target, severity, message, constraints (RT-03, RT-08), D59 exclusion where needed."""
    c = m.classifiers[place]
    sr = ShaclRules(m)
    try:
        body = sr.rule(r, place, r.severity)
    except Untranslatable as e:                        # SHACL expresses every construct of the grammar (spec 6A)
        raise ValueError(f'{r.name}: {e}') from e
    sev = 'sh:Warning' if r.severity == 'warning' else 'sh:Violation'
    head: list[tuple[str, str]] = []
    ex = exclusion(m, c)
    if targeted(c):
        head.append(('sh:targetClass', c.type_values[0]))
    else:
        head.append(('sh:target', sparql_target(m, c)))
    head += [('sh:severity', sev), ('sh:message', t.lit(r.message))]
    if ex is not None:
        sparql = [b for b in body if b[0] == 'sh:sparql']
        if sparql:                                     # SPARQL rules: the exclusion is a filter in the query
            cond = re.search(r'sh:hasValue (\S+) \] \] \]$', ex)
            excl = f'FILTER NOT EXISTS {{ $this <{m.expand("schema:additionalType")}> <{m.expand(cond.group(1)) if cond else ""}> }} '
            body = [(p, o.replace(' WHERE { ', ' WHERE { ' + excl, 1)) for p, o in body]
        else:
            body = [('sh:or', t.lst([ex, t.bnode(body)]))]
    return t.subject(t.iri(iri), head + body)


def profile_shapes(m: Model, pr: Profile) -> tuple[str, list[tuple[str, str, str, str]]]:
    ps = ProfileShapes(m, pr)
    return ps.build(), ps.coverage
