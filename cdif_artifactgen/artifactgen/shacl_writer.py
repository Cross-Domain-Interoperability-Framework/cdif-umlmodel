"""SHACL profile artifacts: the shapes graph <conformsTo>/shapes, written as <profile>.shacl.ttl (sections 4 to 9).

Open (D82 (3)): the closed shapes and the root check are the entry point's (D75 (1), D83 (8), D84 (2)); the closed shapes
report the properties no CDIF profile selects with sh:severity sh:Info, not as violations (D88).

  shp:<prefix>_<Local>            one node shape per selected class (flattened, D16); sh:targetClass only for an ordinary
                                  class (own CURIE as Type value, D30, D33, D40); a context, value or datatype class is
                                  reached by sh:node from the property that leads to it
  shp:<prefix>_<Local>-target     where a targeted class shares its Type value with a context class (D59 (1), D89): the
                                  target shape that excludes the context nodes (catalog records, package parts); for an
                                  untargeted class reached through a recursive property (D89): a SPARQL target of the
                                  nodes of its Type values reached through the properties typed by it, narrowed by the
                                  class's scope rules (D90: one FILTER per conjunct); a property whose value class has
                                  such a target shape checks only the value's type (D90)
  shp:<prefix>_<Local>-stub       a class a selected property reaches that the profile does not select (A3)
  shp:rule-<ID>-<prefix>_<Local>  one shape per rule and concrete class (D84 (3) copy-down), with sh:severity and
                                  sh:message (D83 (7)); targeted like the class, or by sh:targetObjectsOf the properties
                                  that lead to an untargeted class, guarded by the class's Type values (A5) and narrowed
                                  by its scope rules (D90: sh:or ( [ sh:not scope ] [ body ] ), or FILTERs in SPARQL);
                                  a scope rule (R-MF-15) has no shape of its own
"""
from __future__ import annotations
import json, re
from functools import cached_property
from generator.load import local, prefix
from generator.rule_grammar import _unquote as unquote
from .resolved import ResolvedModel, RProperty, Alt, INF
from .turtle import I, L, Lst, document
from .docs import rst_to_text

SH, RDF = 'sh:', 'rdf:'
FIXED = {'sh': 'http://www.w3.org/ns/shacl#', 'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
         'rdfs': 'http://www.w3.org/2000/01/rdf-schema#', 'owl': 'http://www.w3.org/2002/07/owl#',
         'xsd': 'http://www.w3.org/2001/XMLSchema#'}


class NotExpressible(Exception):
    pass


class Composed(Exception):
    pass


def sname(c: str) -> str:
    return c.replace(':', '_')


class ShaclWriter:
    def __init__(self, rm: ResolvedModel, profile: str):
        self.rm, self.p = rm, rm.profiles[profile]
        self.docs = rm.doc()
        from .plan import ProfilePlan
        self.plan = ProfilePlan(rm, profile)
        self.selected = self.plan.selected
        self.used = set(FIXED)
        self.subjects: list[tuple[str, dict]] = []
        self.trace: list[tuple[str, str, str]] = []
        self.rule_report: list[dict] = []
        self.stubs: set[str] = set()
        self._excl: dict[str, list] = {}

    # ------------------------------------------------------------ names
    def c(self, curie: str) -> I:
        """A CURIE as Turtle term; keys that are not valid local names (schema:query-input is) stay CURIEs."""
        p = prefix(curie)
        if p in self.rm.ns:
            self.used.add(p)
        return I(curie)

    def shape(self, name: str) -> I:
        return I(f'shp:{name}')

    def path_iri(self, pr: RProperty) -> I:
        return self.c(pr.key)

    # ------------------------------------------------------------ build
    def build(self) -> str:
        p = self.p
        onto = {'a': I('owl:Ontology'), 'rdfs:label': L(f'{p.title} {p.version} - profile shapes'.strip()),
                'rdfs:comment': L(f'Shapes graph of {p.id} ({p.conforms_to}). Open (D82 (3)): properties the profile does not '
                                  f'select are not constrained here; the entry point {p.shapes_iri}/entry imports this graph '
                                  f'and those of the profiles it depends on, and adds the root check and the closed shapes, which '
                                  f'report the properties no CDIF profile selects as sh:Info, not as violations '
                                  f'(D75 (1), D83 (8), D84 (2), D88). Generated from the resolved workbook model; do not edit.')}
        self.subjects.append((f'<{p.shapes_iri}>', onto))
        self.trace.append((f'<{p.shapes_iri}>', 'ontology', p.row.where))
        for c in sorted(self.selected):
            self.class_shapes(c)
        for c in self.plan.rule_classes:
            for r in self.class_rules(c):
                self.rule_shape(r, c)
        self.stubs |= set(self.plan.stubs)
        for c in sorted(self.stubs):
            self.stub_shape(c)
        prefixes = {x: FIXED.get(x) or self.rm.ns[x] for x in self.used}
        prefixes['shp'] = p.shapes_iri + '#'
        return document(prefixes, self.subjects)

    # ------------------------------------------------------------ classes
    def type_props(self, types) -> list[dict]:
        return [{'sh:path': I('rdf:type'), 'sh:hasValue': self.c(t)} for t in types]

    def exclusion(self, c: str) -> list[tuple[dict, str]]:
        """D59 (1), D89: the conditions that identify the context nodes sharing c's Type value, as (SHACL node
        constraint, SPARQL FILTER NOT EXISTS), from every rule on every context class of that Type value, in any
        profile: a restrict-values rule `P has value V` (ruleCORE11: schema:additionalType has value dcat:CatalogRecord)
        or a consistency rule `(inverse of P) present` (ruleMF14: a cdif:DatasetPart is the value of a schema:hasPart)."""
        if c in self._excl:
            return self._excl[c]
        k = self.rm.classes[c]
        if not k.targeted:
            return []
        ctx = [x for x in self.rm.classes.values() if x.role == 'context' and set(x.type_values) & set(k.type_values)]
        conds = []
        for x in ctx:
            t = RuleTranslator(self, x.curie, False)
            for r in self.rm.rules:
                if r.applies_to != x.curie or not r.then_ast:
                    continue
                for e in r.then_ast[1]:
                    if e[0] != 'holds':
                        continue
                    cond, steps = e[1], e[1][1][1] if e[1][0] in ('hasValue', 'present') else None
                    if r.kind == 'restrict-values' and cond[0] == 'hasValue' and len(steps) == 1 and steps[0][0] == 'prop':
                        _, sp, _ = t.path(cond[1], [x.curie])
                        kind, raw = cond[2]
                        val = f'<{self.rm.iri(raw)}>' if kind == 'curie' else f'<{raw.strip("<>")}>' if kind == 'iri' \
                            else json.dumps(unquote(raw)) if kind == 'string' else raw
                        flt = f'FILTER NOT EXISTS {{ $this {sp} {val} }}'
                    elif r.kind == 'consistency' and cond[0] == 'present' and len(steps) == 1 and steps[0][0] == 'inverse':
                        _, sp, _ = t.path(cond[1], [x.curie])
                        flt = f'FILTER NOT EXISTS {{ $this {sp} ?ctx{len(conds)} }}'
                    else:
                        continue
                    sh = t.cond(cond, [x.curie])
                    if all(sh != s for s, _ in conds):
                        conds.append((sh, flt))
        self._excl[c] = conds
        return conds

    @cached_property
    def recursive(self) -> set:
        """D89: (class, property CURIE) of each selected property whose embedded value classes can reach the class
        again through embedded values and untargeted co-types (a cycle). Such a property checks only each value's type;
        the value is validated by its own target shape: nested sh:node through a cycle grows with the depth of the data
        (pyshacl stops at a depth of 15 by default)."""
        def nodes(pr):
            return {a.type for a in pr.alts if a.form == 'class' and a.embedding != 'reference' and a.type in self.selected}
        edges = {c: set().union(*(nodes(pr) for pr in s.props.values()), {ct for ct in self.rm.classes[c].co_types
                 if ct in self.selected and not self.rm.classes[ct].targeted}) for c, s in self.selected.items()}
        reach = {}
        for c in edges:
            seen, todo = set(), list(edges[c])
            while todo:
                x = todo.pop()
                if x not in seen:
                    seen.add(x)
                    todo += edges.get(x, ())
            reach[c] = seen
        return {(c, pr.curie) for c, s in self.selected.items() for pr in s.props.values()
                if any(t == c or c in reach[t] for t in nodes(pr))}

    @cached_property
    def own_target(self) -> set:
        """D89: the untargeted classes reached through a recursive property, which get a SPARQL target shape of their own."""
        return {c for c in self.selected if not self.rm.classes[c].targeted and self.rm.classes[c].type_values
                and any(a.type == c for c2, p2 in self.recursive for a in self.selected[c2].props[p2].alts)}

    def scope(self, c: str):
        """D90: (SHACL node constraint, [SPARQL FILTER]) of the scope rules on c (the nodes that belong to c), or None."""
        rs = [r for r in self.class_rules(c) if r.kind == 'scope']
        if not rs:
            return None
        t = RuleTranslator(self, c, False)
        conds = [e[1] for r in rs for e in r.then_ast[1] if e[0] == 'holds']
        node = t.cond(conds[0], [c]) if len(conds) == 1 else {'sh:and': Lst([t.cond(x, [c]) for x in conds])}
        return node, [f for x in conds for f in t.filters(x, [c])]

    def class_shapes(self, c: str):
        rm, k, sel = self.rm, self.rm.classes[c], self.selected[c]
        d = {'a': I('sh:NodeShape'), 'rdfs:label': L(c)}
        desc = self.class_description(c)
        if desc:
            d['sh:description'] = L(desc)
        excl = self.exclusion(c)
        if k.targeted and not excl:
            d['sh:targetClass'] = [self.c(t) for t in k.type_values]
        if k.identity:
            d['sh:nodeKind'] = I(f'sh:{k.node_kind}')
        props = self.type_props(k.type_values)
        for curie, pr in sel.props.items():
            props += self.prop_shapes(c, pr)
            self.trace.append((f'shp:{sname(c)} {pr.key}', 'property',
                               (pr.narrowed_by.where + ' (narrowing)') if pr.narrowed_by is not None else pr.row.where))
        if props:
            d['sh:property'] = props
        ors = []
        for ct in k.co_types:                                       # D18, D58: an untargeted co-type supplier is applied here
            kt = rm.classes[ct]
            if ct in self.selected and not kt.targeted:
                ors.append(Lst([{'sh:not': {'sh:property': self.type_props(kt.type_values)}}, self.shape(sname(ct))]))
        if ors:
            d['sh:or'] = ors
        self.subjects.append((f'shp:{sname(c)}', d))
        self.trace.append((f'shp:{sname(c)}', 'class', k.row.where))
        if excl:
            t = {'a': I('sh:NodeShape'), 'rdfs:label': L(f'{c} (target, D59 (1))'),
                 'sh:description': L(f'Applies the shape of {c} to the nodes of its Type values that are not context nodes '
                                     f'of the same Type value (D59 (1), D89).'),
                 'sh:targetClass': [self.c(x) for x in k.type_values],
                 'sh:or': Lst([x for x, _ in excl] + [{'sh:node': self.shape(sname(c))}])}
            self.subjects.append((f'shp:{sname(c)}-target', t))
            self.trace.append((f'shp:{sname(c)}-target', 'D59 exclusion', 'D59 (1), D89'))
        elif c in self.own_target:
            self.recursive_target(c)

    def recursive_target(self, c: str):
        """D89: an untargeted class reached through a recursive property (cdif:DatasetPart through schema:hasPart) is
        validated by a target shape of its own: the nodes of its Type values reached through the properties typed by it."""
        k, paths = self.rm.classes[c], []
        for s in self.selected.values():
            for pr in s.props.values():
                if any(a.type == c and a.is_node for a in pr.alts):
                    iri = f'<{self.rm.iri(pr.curie)}>'
                    x = f'{iri}/<http://www.w3.org/1999/02/22-rdf-syntax-ns#rest>*/<http://www.w3.org/1999/02/22-rdf-syntax-ns#first>|{iri}' \
                        if pr.ordered else iri
                    if x not in paths:
                        paths.append(x)
        typed = ' '.join(f'?this a <{self.rm.iri(t)}> .' for t in k.type_values)
        sc = self.scope(c)
        flt = ''.join(' ' + f.replace('$this', '?this') for f in sc[1]) if sc else ''
        q = f'SELECT ?this WHERE {{ ?s {"|".join(paths)} ?this . {typed}{flt} }}'
        if sc:
            self.trace.append((f'shp:{sname(c)}-target', 'scope', 'D90'))
        t = {'a': I('sh:NodeShape'), 'rdfs:label': L(f'{c} (target, D89)'),
             'sh:description': L(f'Applies the shape of {c} to the nodes of its Type values reached through the properties '
                                 f'typed by it: a recursive property checks only the type of its values (D89).'
                                 + (f' Only the nodes within the scope rules of {c} (D90).' if sc else '')),
             'sh:target': {'a': I('sh:SPARQLTarget'), 'sh:select': L(q)},
             'sh:node': self.shape(sname(c))}
        self.subjects.append((f'shp:{sname(c)}-target', t))
        self.trace.append((f'shp:{sname(c)}-target', 'recursive target', 'D89'))

    def class_description(self, c: str) -> str:
        parts = [self.docs.text(self.docs.cls(c))]
        sp = self.docs.selection(self.p.id, c)
        pn = rst_to_text('\n\n'.join(sp.get(x, '') for x in ('Definition', 'Explanatory notes') if sp.get(x)))
        if pn and 'the properties' not in pn[:60]:
            parts.append(f'Profile notes ({self.p.id}): {pn}')
        return '\n\n'.join(x for x in parts if x)

    def stub_shape(self, c: str):
        k = self.rm.classes[c]
        d = {'a': I('sh:NodeShape'), 'rdfs:label': L(f'{c} (not selected)'),
             'sh:description': L(f'{c}: not selected by {self.p.id}. Only its Type values and identity are checked here (A3).')}
        if k.identity:
            d['sh:nodeKind'] = I(f'sh:{k.node_kind}')
        if k.type_values:
            d['sh:property'] = self.type_props(k.type_values)
        self.subjects.append((f'shp:{sname(c)}-stub', d))
        self.trace.append((f'shp:{sname(c)}-stub', 'stub', k.row.where))

    def node_ref(self, c: str) -> I:
        if c in self.selected:
            return self.shape(sname(c))
        self.stubs.add(c)
        return self.shape(sname(c) + '-stub')

    # ------------------------------------------------------------ properties
    def prop_shapes(self, c: str, pr: RProperty) -> list[dict]:
        meta = {'sh:name': L(pr.key)}
        desc = self.docs.text(self.docs.prop(pr.owner, pr.curie))
        note = rst_to_text(self.docs.profile_note(self.p.id, c, pr.curie))
        if note:
            desc = (desc + '\n\n' if desc else '') + f'Profile note ({self.p.id}): {note}'
        if desc:
            meta['sh:description'] = L(desc)
        flat = (c, pr.curie) in self.recursive
        if flat:
            self.trace.append((f'shp:{sname(c)} {pr.key}', 'recursive: value types only', 'D89'))
        elif any(a.type in self.own_target for a in pr.alts if a.form == 'class'):
            self.trace.append((f'shp:{sname(c)} {pr.key}', 'value with own target shape: its type only', 'D90'))
        v = self.value_constraint(pr.alts, flat)
        path = self.path_iri(pr)
        if pr.ordered:                         # D35, D85 (B): a non-empty list, or the members as plain values
            head = {'sh:path': path, **meta,
                    'sh:or': Lst([{'sh:property': {'sh:path': I('rdf:first'), 'sh:minCount': L(1)}}, v]),
                    'sh:not': {'sh:hasValue': I('rdf:nil')}}                 # an empty @list is rdf:nil
            if pr.required:
                head['sh:minCount'] = L(1)
            mem = {'sh:path': Lst([path, {'sh:zeroOrMorePath': I('rdf:rest')}, I('rdf:first')]),
                   'sh:name': L(f'{pr.key} (list members)'), **v}
            if pr.upper != INF:
                head['sh:maxCount'] = L(int(pr.upper))
                mem['sh:maxCount'] = L(int(pr.upper))
            return [head, mem]
        s = {'sh:path': path, **meta}
        if pr.lower >= 1:
            s['sh:minCount'] = L(pr.lower)
        if pr.upper != INF:
            s['sh:maxCount'] = L(int(pr.upper))
        s.update(v)
        return [s]

    def value_constraint(self, alts, flat: bool = False) -> dict:
        cs = []
        for a in alts:
            x = self.type_constraint(a) if a.form == 'class' and self.rm.classes[a.type].type_values \
                and (flat or a.type in self.own_target) else self.alt_constraint(a)
            if x not in cs:
                cs.append(x)
        return cs[0] if len(cs) == 1 else {'sh:or': Lst(cs)}       # never sh:xone (review 2 F26)

    def lexical(self, t: str) -> dict:
        return {'sh:or': Lst([{'sh:datatype': I(t)}, {'sh:datatype': I('xsd:string'), 'sh:pattern': L(self.rm.lexical(t))}])}

    def type_constraint(self, a: Alt) -> dict:
        """D89: a value of a recursive property, or (D90) of a class with a target shape of its own: its type only (the
        class's first Type value); its own target shape validates it."""
        cl = {'sh:class': self.c(self.rm.classes[a.type].type_values[0])}
        if a.embedding == 'reference':
            return {'sh:nodeKind': I('sh:IRI')}
        if a.embedding == 'either':
            return {'sh:or': Lst([cl, {'sh:nodeKind': I('sh:IRI')}])}
        return cl

    def alt_constraint(self, a: Alt) -> dict:
        rm, f = self.rm, a.form
        if f == 'string':
            return {'sh:datatype': I('xsd:string'), 'sh:minLength': L(1)}
        if f == 'integer':
            return {'sh:datatype': I('xsd:integer')}
        if f == 'boolean':
            return {'sh:datatype': I('xsd:boolean')}
        if f == 'lexical':                                         # D46 R2, D83 (1)
            return {**self.lexical(a.type), 'sh:minLength': L(1)}
        if f == 'decimal':
            return {'sh:or': Lst([{'sh:datatype': I('xsd:decimal')}, {'sh:datatype': I('xsd:integer')}, {'sh:datatype': I('xsd:double')}])}
        if f == 'wkt':
            self.used.add('geosparql')
            return {'sh:datatype': I('geosparql:wktLiteral')}
        if f == 'pattern':
            base = rm.pattern_base(a.type)
            b = {'sh:or': Lst([{'sh:datatype': I('xsd:anyURI')}, {'sh:datatype': I('xsd:string')}])} if base == 'xsd:anyURI' \
                else {'sh:datatype': I('xsd:string')}
            return {**b, 'sh:pattern': L(rm.pattern(a.type)), 'sh:minLength': L(1)}
        if f == 'enum':
            return {'sh:in': Lst([L(v) for v in rm.enum_values(a.type)])}
        if f == 'langString':
            return {'sh:datatype': I('rdf:langString')}
        if f == 'reference' or a.embedding == 'reference':
            return {'sh:nodeKind': I('sh:IRI')}                    # never sh:class (D21)
        if a.embedding == 'either':
            return {'sh:or': Lst([{'sh:node': self.node_ref(a.type)}, {'sh:nodeKind': I('sh:IRI')}])}
        return {'sh:node': self.node_ref(a.type)}

    # ------------------------------------------------------------ rules (section 7)
    def class_rules(self, c: str):
        return self.plan.class_rules(c)

    def leading(self, c: str) -> list[str]:
        """Property keys whose values can be nodes of the untargeted class c: in this profile, else in the profiles it
        depends on (A5)."""
        out = []
        for prof in (self.p.id,) + self.p.depends_on:
            for cl, s in self.rm.profiles[prof].selection.items():
                for pr in s.props.values():
                    if any(a.type == c and a.is_node for a in pr.alts) and pr.key not in out:
                        out.append(pr.key)
            if out:
                break
        return out

    def guard(self, c: str):
        """The nodes a rule on an untargeted class c applies to, beyond the targeting: the Type values, or no type at
        all. A targeted class skips the context nodes instead (exclusion, D59 (1), D89)."""
        k = self.rm.classes[c]
        if k.targeted:
            return None
        if k.type_values:
            return {'sh:property': self.type_props(k.type_values)}
        return {'sh:not': {'sh:property': {'sh:path': I('rdf:type'), 'sh:minCount': L(1)}}}

    def rule_shape(self, r, c: str):
        k = self.rm.classes[c]
        name = f'rule-{r.id}-{sname(c)}'
        if r.kind == 'scope':                            # D90: not a constraint; it narrows the class's targets
            self.rule_report.append({'rule': r.id, 'class': c, 'how': f'scope (D90): narrows the targets of {c}'})
            self.trace.append((f'shp:{sname(c)}', f'scope rule {r.id}', r.row.where if hasattr(r.row, 'where') else r.id))
            return
        d = {'a': I('sh:NodeShape'), 'rdfs:label': L(f'{r.id} on {c}')}
        msg = self.docs.rule_message(r)
        d['sh:message'] = L(msg)
        d['sh:severity'] = I('sh:Warning' if r.warning else 'sh:Violation')
        if k.targeted:
            d['sh:targetClass'] = [self.c(t) for t in k.type_values]
            how = 'targeted'
        else:
            lead = self.leading(c)
            if not lead:
                self.rule_report.append({'rule': r.id, 'class': c, 'how': 'no property leads to the class'})
                return
            d['sh:targetObjectsOf'] = [self.c(x) for x in lead]
            how = 'objects of ' + ', '.join(lead)
        try:
            body = self.rule_body(r, c)
            state = 'enforced'
        except Composed:
            body, state = self.rule_body(r, c, composed=True), 'deactivated: profiles A and B composed needs the entry point (A7)'
            d['sh:deactivated'] = L(True)
        except NotExpressible as e:
            self.rule_report.append({'rule': r.id, 'class': c, 'how': f'not expressed: {e}'})
            return
        g, excl, sc = self.guard(c), self.exclusion(c), self.scope(c)
        if sc and set(body) == {'sh:sparql'}:            # D90: one FILTER per conjunct of the scope
            q = body['sh:sparql']['sh:select'].v
            i = q.rindex('}')
            body = {'sh:sparql': {**body['sh:sparql'], 'sh:select': L(q[:i] + ' '.join(sc[1]) + ' ' + q[i:])}}
        elif sc:
            body = {'sh:or': Lst([{'sh:not': sc[0]}, body])}
        if excl and set(body) == {'sh:sparql'}:          # D59 (1), D89: one FILTER NOT EXISTS per condition
            q = body['sh:sparql']['sh:select'].v
            i = q.rindex('}')
            body = {'sh:sparql': {**body['sh:sparql'], 'sh:select': L(q[:i] + ' '.join(f for _, f in excl) + ' ' + q[i:])}}
        elif excl:                                       # the conditions are sh:or alternatives before the body
            body = {'sh:or': Lst([x for x, _ in excl] + [body])}
        elif g is not None:
            body = {'sh:or': Lst([{'sh:not': g}, body])}
        elif not (set(body) <= {'sh:or', 'sh:and', 'sh:not', 'sh:xone', 'sh:sparql'}):
            body = {'sh:and': Lst([body])}       # results at the rule shape: its severity and message (F8)
        d.update(self.merge(d, body))
        self.subjects.append((f'shp:{name}', d))
        self.rule_report.append({'rule': r.id, 'class': c, 'how': f'{state} ({how})'})
        self.trace.append((f'shp:{name}', f'rule {r.id}', r.row.where if hasattr(r.row, 'where') else r.id))

    @staticmethod
    def merge(base: dict, body: dict) -> dict:
        out = {}
        for k2, v in body.items():
            if k2 in base or k2 in out:
                prev = out.get(k2, base.get(k2))
                prev = prev if isinstance(prev, list) and not isinstance(prev, Lst) else [prev]
                v = v if isinstance(v, list) and not isinstance(v, Lst) else [v]
                out[k2] = prev + v
            else:
                out[k2] = v
        return out

    def rule_body(self, r, c: str, composed: bool = False) -> dict:
        t = RuleTranslator(self, c, composed)
        parts = []
        if r.then_ast is not None:
            parts += [t.effect(e, [c]) for e in r.then_ast[1]]
        if r.group:
            parts.append(t.group(r.kind, r.group, [c]))
        eff = parts[0] if len(parts) == 1 else {'sh:and': Lst(parts)}
        if r.if_ast is not None:
            return {'sh:or': Lst([{'sh:not': t.cond(r.if_ast, [c])}, eff])}       # section 7: if/then
        return eff

    def value(self, v):
        kind, val = v
        if kind == 'iri':
            return I(val)
        if kind == 'curie':
            return self.c(val)
        if kind == 'string':
            return L(unquote(val))
        if kind == 'boolean':                                            # D87 (R-DD-14)
            return L(val == 'true')
        return L(float(val) if '.' in val else int(val))


class RuleTranslator:
    """Rule grammar AST -> SHACL node constraints (section 7): Core where possible, SPARQL for counts, value-of and
    `this`."""

    def __init__(self, w: ShaclWriter, cls: str, composed: bool):
        self.w, self.rm, self.cls, self.composed = w, w.rm, cls, composed
        self.n = 0

    # paths --------------------------------------------------------------------
    def path(self, path, ctx):
        """(SHACL path term, SPARQL path string, last RProperty)."""
        sh, sp, cur, last = [], [], ctx, None
        for st in path[1]:
            if st[0] == 'prop':
                pr = self.rm.step_prop(cur, st[1])
                if pr is None:
                    raise NotExpressible(f'path step {st[1]} not resolved')
                iri = self.w.path_iri(pr)
                k = f'<{self.rm.iri(pr.curie)}>'
                if pr.ordered:                          # D84 (3), D85 (B): list members or plain values
                    sh.append({'sh:alternativePath': Lst([Lst([iri, {'sh:zeroOrMorePath': I('rdf:rest')}, I('rdf:first')]), iri])})
                    rf = '<http://www.w3.org/1999/02/22-rdf-syntax-ns#rest>*/<http://www.w3.org/1999/02/22-rdf-syntax-ns#first>'
                    sp.append(f'({k}/{rf}|{k})')
                else:
                    sh.append(iri); sp.append(k)
                cur, last = self.rm.step_targets(pr) or cur, pr
            elif st[0] == 'inverse':
                ish, isp, ilast = self.path(st[1], cur)
                sh.append({'sh:inversePath': ish}); sp.append(f'^({isp})')
                last = ilast
            elif st[0] == 'oneOrMore':                  # D90
                osh, osp, olast = self.path(st[1], cur)
                sh.append({'sh:oneOrMorePath': osh}); sp.append(f'({osp})+')
                last = olast
            else:
                raise NotExpressible('this as a path step')
        return (sh[0] if len(sh) == 1 else Lst(sh)), '/'.join(sp), last

    def targets(self, path, ctx):
        _, _, last = self.path(path, ctx)
        return (self.rm.step_targets(last) if last else []) or ctx

    def simple(self, path) -> I | None:
        if len(path[1]) == 1 and path[1][0][0] == 'prop':
            pr = self.rm.step_prop([self.cls], path[1][0][1])
            if pr is not None and not pr.ordered:
                return self.w.path_iri(pr)
        return None

    def prop(self, path, ctx, **kw) -> dict:
        p, _, _ = self.path(path, ctx)
        return {'sh:property': {'sh:path': p, **kw}}

    # conditions -------------------------------------------------------------
    def cond(self, c, ctx) -> dict:
        tag = c[0]
        if tag == 'and':
            return {'sh:and': Lst([self.cond(c[1], ctx), self.cond(c[2], ctx)])}
        if tag == 'or':
            return {'sh:or': Lst([self.cond(c[1], ctx), self.cond(c[2], ctx)])}
        if tag == 'not':
            return {'sh:not': self.cond(c[1], ctx)}
        if tag == 'typeContains':
            return {'sh:property': self.w.type_props(self.rm.type_of(c[1]))}
        if tag == 'literal':
            return {'sh:nodeKind': I('sh:Literal')}
        if tag == 'composed':
            if not self.composed:
                raise Composed()
            return {'sh:property': {'sh:path': I('rdf:type'), 'sh:minCount': L(0)}}      # placeholder: true
        if tag == 'present':
            return self.prop(c[1], ctx, **{'sh:minCount': L(1)})
        if tag == 'absent':
            return self.prop(c[1], ctx, **{'sh:maxCount': L(0)})
        if tag == 'hasValue':
            return self.prop(c[1], ctx, **{'sh:hasValue': self.w.value(c[2])})
        if tag == 'matches':
            return self.prop(c[1], ctx, **{'sh:pattern': L(unquote(c[2]))})
        if tag == 'hasType':                            # D90: some value is typed X
            return self.prop(c[1], ctx, **{'sh:qualifiedValueShape': self.classes(c[2]), 'sh:qualifiedMinCount': L(1)})
        raise NotExpressible(f'condition {tag}')

    def classes(self, x: str) -> dict:
        ts = self.rm.type_of(x)
        cs = [{'sh:class': self.w.c(t)} for t in ts]
        return cs[0] if len(cs) == 1 else {'sh:or': Lst(cs)}

    def filters(self, c, ctx) -> list[str]:
        """D90: a condition as SPARQL FILTERs on $this, one per conjunct (FILTER NOT EXISTS for a `not`)."""
        if c[0] == 'and':
            return self.filters(c[1], ctx) + self.filters(c[2], ctx)
        if c[0] == 'not':
            return [f'FILTER NOT EXISTS {{ {self.pattern(c[1], ctx)} }}']
        return [f'FILTER EXISTS {{ {self.pattern(c, ctx)} }}']

    def pattern(self, c, ctx) -> str:
        """A condition as a SPARQL graph pattern on $this (present, has type, and)."""
        if c[0] == 'and':
            return self.pattern(c[1], ctx) + ' ' + self.pattern(c[2], ctx)
        if c[0] in ('present', 'hasType'):
            _, sp, _ = self.path(c[1], ctx)
            self.n += 1
            v = f'?scope{self.n}'
            if c[0] == 'present':
                return f'$this {sp} {v} .'
            ts = [f'<{self.rm.iri(t)}>' for t in self.rm.type_of(c[2])]
            if len(ts) == 1:
                return f'$this {sp} {v} . {v} a {ts[0]} .'
            return f'$this {sp} {v} . {v} a ?t{self.n} . FILTER (?t{self.n} IN ({", ".join(ts)}))'
        raise NotExpressible(f'condition {c[0]} as a SPARQL pattern')

    def vpred(self, p) -> dict:
        tag = p[0]
        if tag == 'not':
            return {'sh:not': self.vpred(p[1])}
        if tag == 'matches':
            return {'sh:pattern': L(unquote(p[1]))}
        if tag == 'between':
            return {'sh:minInclusive': L(_num(p[1])), 'sh:maxInclusive': L(_num(p[2]))}
        if tag == 'atLeast':
            return {'sh:minInclusive': L(_num(p[1]))}
        if tag == 'atMost':
            return {'sh:maxInclusive': L(_num(p[1]))}
        if tag == 'inNamespace':
            return {'sh:nodeKind': I('sh:IRI'), 'sh:pattern': L('^' + re.escape(p[1][1:-1]))}
        if tag == 'inScheme':
            return {'sh:property': {'sh:path': self.w.c('skos:inScheme'), 'sh:hasValue': I(p[1])}}
        raise NotExpressible(f'value predicate {tag}')

    # effects ----------------------------------------------------------------
    def effect(self, e, ctx) -> dict:
        tag = e[0]
        if tag == 'requirement':
            kw = {'sh:minCount': L(1)} if e[2] == 'required' else {'sh:maxCount': L(0)}
            return self.all([self.prop(p, ctx, **kw) for p in e[1]])
        if tag == 'cardinality':
            lo, hi = e[2].split('..')
            kw = {'sh:minCount': L(int(lo))} if int(lo) else {}
            if hi != '*':
                kw['sh:maxCount'] = L(int(hi))
            return self.all([self.prop(p, ctx, **kw) for p in e[1]])
        if tag == 'restrictedTo':
            alts = Lst([{'sh:property': self.w.type_props(self.rm.type_of(x))} for x in e[2]])
            return self.all([self.prop(p, ctx, **{'sh:or': alts}) for p in e[1]])
        if tag == 'items':
            inner = self.cond(e[3], self.targets(e[2], ctx))
            if e[1] == 'some':
                return self.prop(e[2], ctx, **{'sh:qualifiedValueShape': inner, 'sh:qualifiedMinCount': L(1)})
            return self.prop(e[2], ctx, **{'sh:node': inner})
        if tag == 'exactly':
            inner = self.cond(e[3], self.targets(e[1], ctx))
            return self.prop(e[1], ctx, **{'sh:qualifiedValueShape': inner, 'sh:qualifiedMinCount': L(e[2]),
                                           'sh:qualifiedMaxCount': L(e[2])})
        if tag == 'values':
            path, filt, pred = e[1], e[2], e[3]
            tctx = self.targets(path, ctx)
            if pred is not None and pred[0] == 'valueOf':
                if filt is not None:
                    raise NotExpressible('is a value of with a where clause')
                _, a, _ = self.path(path, ctx)
                _, b, _ = self.path(pred[1], ctx)
                return self.sparql(f'SELECT $this ?value WHERE {{ $this {a} ?value . FILTER NOT EXISTS {{ $this {b} ?value }} }}')
            if pred is None:
                return self.prop(path, ctx, **{'sh:node': self.cond(filt, tctx)})
            ps = self.vpred(pred)
            if filt is not None:
                ps = {'sh:or': Lst([{'sh:not': self.cond(filt, tctx)}, ps])}
            return self.prop(path, ctx, **{'sh:node': ps} if 'sh:property' in ps or 'sh:or' in ps or 'sh:not' in ps else ps)
        if tag == 'countEquals':
            _, a, _ = self.path(e[1], ctx)
            _, b, _ = self.path(e[2], ctx)
            return self.sparql('SELECT $this WHERE { '
                               f'OPTIONAL {{ SELECT $this (COUNT(?a) AS ?ca) WHERE {{ $this {a} ?a }} GROUP BY $this }} '
                               f'OPTIONAL {{ SELECT $this (COUNT(?b) AS ?cb) WHERE {{ $this {b} ?b }} GROUP BY $this }} '
                               'FILTER (COALESCE(?ca, 0) != COALESCE(?cb, 0)) }')
        if tag == 'equals':
            q = self.simple(e[2])
            if q is not None:
                return self.prop(e[1], ctx, **{'sh:equals': q})
            raise NotExpressible('equals with a longer second path')
        if tag == 'disjoint':
            if e[2][1] == [('this',)]:
                _, a, _ = self.path(e[1], ctx)
                return self.sparql(f'SELECT $this ?value WHERE {{ $this {a} $this . BIND ($this AS ?value) }}')
            q = self.simple(e[2])
            if q is None:
                raise NotExpressible('disjoint with a longer path')
            return self.prop(e[1], ctx, **{'sh:disjoint': q})
        if tag == 'uniqueLang':
            return self.prop(e[1], ctx, **{'sh:uniqueLang': L(True)})
        if tag in ('lessThan', 'atMostPath'):
            q = self.simple(e[2])
            op = 'sh:lessThan' if tag == 'lessThan' else 'sh:lessThanOrEquals'
            if q is not None:
                return self.prop(e[1], ctx, **{op: q})
            _, a, _ = self.path(e[1], ctx)
            _, b, _ = self.path(e[2], ctx)
            cmp = '>=' if tag == 'lessThan' else '>'
            return self.sparql(f'SELECT $this ?value WHERE {{ $this {a} ?value . $this {b} ?other . FILTER (?value {cmp} ?other) }}')
        if tag == 'holds':
            return self.cond(e[1], ctx)
        raise NotExpressible(f'effect {tag}')

    def all(self, parts):
        if len(parts) == 1:
            return parts[0]
        out = {}
        for p in parts:
            for k, v in p.items():
                out.setdefault(k, []).append(v)
        return out

    def sparql(self, q: str) -> dict:
        return {'sh:sparql': {'a': I('sh:SPARQLConstraint'), 'sh:select': L(q)}}

    def group(self, kind, groups, ctx) -> dict:
        def pres(g):
            ss = [self.prop(('path', [('prop', x)]), ctx, **{'sh:minCount': L(1)}) for x in g]
            return ss[0] if len(ss) == 1 else {'sh:or': Lst(ss)}
        gs = [pres(g) for g in groups]
        if kind == 'at-least-one-of':
            return {'sh:or': Lst(gs)}
        if kind == 'exactly-one-of':
            return {'sh:xone': Lst(gs)}
        if kind == 'mutually-exclusive':
            pairs = [{'sh:not': {'sh:and': Lst([gs[i], gs[j]])}} for i in range(len(gs)) for j in range(i + 1, len(gs))]
            return pairs[0] if len(pairs) == 1 else {'sh:and': Lst(pairs)}
        raise NotExpressible(f'group kind {kind}')


def _num(x: float):
    return int(x) if float(x).is_integer() else x


def write(rm: ResolvedModel, profile: str) -> tuple[str, ShaclWriter]:
    w = ShaclWriter(rm, profile)
    return w.build(), w
