"""The composed profiles of the generated model (own rows plus the 1.1 chain, common.CHAIN_1_1, D57, D93) against the
CDIF 1.1 JSON Schemas and SHACL files (review-1.1/inputs). This is the checklist the downstream generators verify
their output against (D28): each line says what changes from 1.1 and why.

JSON Schema nodes are assigned to classes as extract/schema_compare.py does (by @type and path); SHACL property
shapes by sh:targetClass, or, for SPARQL and objects-of targets, by the class named in the shape IRI; property shapes
inside sh:or / sh:xone count as present but not required, warning-severity minCounts as not required. Both sides are composed: the 1.1 files of a profile and of the profiles it depends on
count together (see Artifacts.chain). 1.1 keys are translated with the Properties column '1.1 key' (D29, D41) and the D05
OWL-Time renames; anything else is compared as written.
"""
from __future__ import annotations
import os, re, sys
from ..load import Workbook, ROOT, INF, local, prefix
from .common import Diff, classify, card, CHAIN_1_1

sys.path.insert(0, os.path.join(ROOT, 'extract'))
from schema_index import index, SCHEMAS  # noqa: E402

SHACL = {'cdifCore': 'coreRules.shacl', 'cdifDiscovery': 'discoveryRules.shacl', 'cdifDataDescription': 'dataDescriptionRules.shacl',
         'cdifDataStructure': 'dataStructureRules.shacl', 'cdifCodelist': 'codelistRules.shacl',
         'cdifConceptScheme': 'conceptSchemeRules.shacl', 'cdifManifest': 'manifestRules.shacl'}
RENAMES = {'time:startedBy': 'time:intervalStartedBy', 'time:finishedBy': 'time:intervalFinishedBy',
           'schema:query-input': 'schema:queryInput'}
ROOTS = {'cdifCodelist': 'skos:ConceptScheme', 'cdifConceptScheme': 'skos:ConceptScheme'}


class Composed:
    """(class, property) -> {'min','max','types','row'} of a profile with its 1.1 chain (D93); the own rows narrow."""

    def __init__(self, wb: Workbook):
        self.wb = wb

    def __call__(self, profile: str) -> tuple[dict, set]:
        merged, _ = self.wb.compose(profile, CHAIN_1_1.get(profile, []))
        own = {(s.cls, s.prop): self.wb.effective(s) for s in self.wb.expand(profile)}
        out = {}
        for k, m in merged.items():
            m = dict(m)
            if k in own and own[k] is not m:
                o = own[k]
                m['min'], m['max'] = max(m['min'], o['min']), min(m['max'], o['max'])
                m['row'] = o['row']
            if m['max'] == 0:
                continue
            out[k] = m
        classes = set()
        for p in [profile] + CHAIN_1_1.get(profile, []):
            classes |= set(self.wb.selected(p))
        return out, classes


class Artifacts:
    def __init__(self, wb: Workbook, inputs: str | None = None):
        self.wb = wb
        self.inputs = inputs or os.path.join(ROOT, 'review-1.1', 'inputs')
        self.classes = {c: k for c, k in wb.classes.items() if k.active}
        self.d11 = {f'cdif:{local(c)}': c for c in self.classes if prefix(c) == 'cdi'}
        self.compose = Composed(wb)
        self.out: list[Diff] = []
        self.unassigned: dict[str, list[str]] = {}
        # align-2.0: a class's node also counts the properties of its ancestors' nodes (the 2.0 schemas declare
        # TextMapping's inherited properties on the PhysicalMapping node). False keeps the 1.1 comparison as it was.
        self.inherit = False

    # ------------------------------------------------------------ keys
    def key_map(self, cls: str) -> dict[str, str]:
        """1.1 key -> generated property for cls (own rows and inherited)."""
        out = {}
        for c in [cls] + self.wb.parents(cls) + self.wb.children(cls):
            for (x, p), r in self.wb.properties.items():
                if x == c and r.active and r.raw.get('1.1 key', '').strip():
                    out.setdefault(r.raw['1.1 key'].strip(), p)
        return out

    def our_key(self, cls: str, k: str) -> str:
        """1.1 key -> generated key: the 1.1 key column, the D05 renames, else the D29/D41 rule for keys taken from
        DDI-CDI (cdi:/cdif: lowerCamel, underscores removed: cdif:uses_Concept -> cdif:usesConcept)."""
        k = RENAMES.get(k, k)
        m = self.key_map(cls)
        if k in m:
            return m[k]
        pre, _, loc = k.partition(':')
        if pre in ('cdi', 'cdif') and loc[:1].islower():
            return 'cdif:' + re.sub(r'_([A-Za-z])', lambda x: x.group(1).upper(), loc)
        return k

    def ours(self, comp: dict, c: str) -> dict:
        """The composed properties of c, plus those of its selected co-types (D18, D58): an instance typed both
        carries both shapes, as the 1.1 files put them on one node."""
        out = {p: m for (x, p), m in comp.items() if x == c}
        for ct in self.classes[c].co_types if c in self.classes else []:
            for (x, p), m in comp.items():
                if x == ct and p not in out:
                    out[p] = dict(m, via=ct)
        return out

    def extra_source(self, c: str, key: str, p: str):
        """Where the workbook records a 1.1 property the composed profile lacks: a Universe row of the class, an ancestor
        or a co-type (not selected), a dropped row, or the class row's Issue / Resolution text."""
        related = [c] + self.wb.parents(c) + list(self.classes[c].co_types if c in self.classes else [])
        for x in self.wb.children(c):
            if (x, p) in self.wb.properties:
                return self.wb.properties[(x, p)], f'declared on the subclass {x} (D16, D30, D53)'
        for x in related:
            u = self.wb.universe_prop(x, p)
            if u is not None:
                return u, (f'Universe property of {x}, not selected by the profile' + (' (co-type, D18, D58)' if x != c and x not in self.wb.parents(c) else ''))
        for r in self.wb.property_list:
            if r.name in (p, key) and (r.cls in related or local(r.cls) == local(c)) and not r.active:
                return r, f'dropped ({r.where})'
        for r in self.wb.property_list:
            if r.name in (p, key) and not r.active:
                return r, f'dropped ({r.where}, on {r.cls})'
        for x in related:
            k = self.classes.get(x)
            if k is not None and key in (k.raw.get('Issue / divergence', '') + k.raw.get('Resolution', '') + k.raw.get('Schema text (as found)', '')):
                return k, f'recorded on the class row of {x}'
        return None, 'not in the workbook'

    def uprop(self, cls: str, prop: str):
        return self.wb.universe_prop(cls, prop)

    # ------------------------------------------------------------ JSON Schema
    def node_class(self, prof: str, n: dict) -> str | None:
        keys = [x for x in n['path'] if isinstance(x, str) and (':' in x or x[:1].isupper())]
        last = keys[-1] if keys else ''
        ts = [self.d11.get(t, t) for t in n['types']]
        if not n['path'] or n['path'] in (['allOf', 0], ['then']) or (not ts and not keys):
            return ROOTS.get(prof, 'schema:Dataset')
        if 'schema:PropertyValue' in ts:
            return 'cdif:VariableMeasured' if last == 'schema:variableMeasured' else 'cdif:Identifier'
        if 'schema:EntryPoint' in ts:
            return 'cdif:ActionEntryPoint' if 'schema:potentialAction' in keys else 'cdif:LinkEntryPoint'
        if 'schema:Role' in ts:
            return 'cdif:Contributor'
        if 'schema:CreativeWork' in ts and prof != 'cdifManifest' or 'cdif:Reference' in ts or last == 'Reference':
            return 'cdif:LabeledLink'
        if 'schema:Dataset' in ts and last == 'schema:subjectOf' or last == 'schema:subjectOf':
            return 'cdif:CatalogRecord'
        if ts:
            return ts[0] if ts[0] in self.classes else None
        if self.inherit and n['path'][-2:] == ['$defs', 'DataStructureComponent']:
            return 'cdi:DataStructureComponent'     # 2.0: the abstract component's $def, which has no @type
        return {'schema:variableMeasured': 'cdi:InstanceVariable' if prof == 'cdifDataDescription' else 'cdif:VariableMeasured',
                'CdifInstanceVariable': 'cdi:InstanceVariable', 'schema:distribution': 'schema:DataDownload',
                'geosparql:hasGeometry': 'sf:Geometry'}.get(last)

    def schema_facts(self) -> dict:
        idx = index(os.path.join(self.inputs, 'json_schemas'))
        facts: dict = {}
        for prof, nodes in idx.items():
            for n in nodes:
                c = self.node_class(prof, n)
                if not c:
                    self.unassigned.setdefault(f'JSON Schema {prof}', []).append('/'.join(str(x) for x in n['path'][-4:]))
                    continue
                d = facts.setdefault((prof, c), {})
                for k, v in n['props'].items():
                    if k.startswith('@') or ':' not in k:
                        continue
                    e = d.setdefault(k, {'req': False, 'array': False, 'alts': []})
                    e['req'] |= k in n['required']
                    e['array'] |= v['array']
                    e['alts'] = list(dict.fromkeys(e['alts'] + v['alts']))
        return facts

    def chain(self, facts: dict, prof: str, c: str, kind: str) -> dict | None:
        """The 1.1 side composed like the model (D75 (1)): a record is validated against its profile and every declared
        dependency, so a property counts as present if any file in the chain has it; required if any requires it;
        array only if every file that has it allows an array (JSON Schema) or the tightest sh:min/maxCount (SHACL)."""
        parts = [facts[(p, c)] for p in [prof] + CHAIN_1_1.get(prof, []) if (p, c) in facts]
        if not parts:
            return None
        out: dict = {}
        for f in parts:
            for k, v in f.items():
                e = out.get(k)
                if e is None:
                    out[k] = dict(v)
                elif kind == 'json':
                    e['req'] |= v['req']; e['array'] &= v['array']
                else:
                    e['min'] = max(e['min'], v['min'])
                    e['max'] = v['max'] if e['max'] is None else (e['max'] if v['max'] is None else min(e['max'], v['max']))
        return out

    def compare_schemas(self):
        facts = self.schema_facts()
        for prof in SCHEMAS:
            comp, classes = self.compose(prof)
            for c in sorted(classes):
                f = self.chain(facts, prof, c, 'json')
                rec = self.classes.get(c)
                if f is None:
                    if rec is not None and rec.kind in ('class', 'datatype') and rec.type_values is not None:
                        anc = [a for a in self.wb.parents(c) if self.chain(facts, prof, a, 'json') is not None]
                        self.out.append(classify(Diff('schema', 'schema.class', f'{prof} {c}', 'no node', 'selected',
                                                      note=f'subclass of {anc[0]}, whose node the 1.1 schema has (GQ-29)' if anc else ''), rec))
                    continue
                if self.inherit:
                    for a in self.wb.parents(c):
                        for k, v in (self.chain(facts, prof, a, 'json') or {}).items():
                            f.setdefault(k, v)
                ours = self.ours(comp, c)
                theirs = {self.our_key(c, k): (k, v) for k, v in f.items()}
                for p, m in sorted(ours.items()):
                    u = self.uprop(c, p)
                    if p not in theirs:
                        src = m['row'].cls if m.get('row') is not None else c
                        self.out.append(classify(Diff('schema', 'schema.missing', f'{prof} {c} {p}', '', card(m['min'], m['max']),
                                                      note=f'selected on {src}, applies to its subclasses (GQ-29)' if src != c else ''), u))
                        continue
                    k, v = theirs[p]
                    if m.get('via'):
                        u = self.uprop(m['via'], p) or u
                    if k != p:
                        self.out.append(classify(Diff('schema', 'schema.key', f'{prof} {c} {p}', k, p), u))
                    smin, smax = (1 if v['req'] else 0), ('*' if v['array'] else 1)
                    gmin, gmax = m['min'], m['max']
                    if smin != gmin or (smax == '*') != (gmax == INF or gmax > 1):
                        self.out.append(classify(Diff('schema', 'schema.multiplicity', f'{prof} {c} {p}', f'{smin}..{smax}',
                                                      card(gmin, gmax), note='array vs single value only' if smin == gmin else ''), u))
                for p in sorted(set(theirs) - set(ours)):
                    k, v = theirs[p]
                    rec, note = self.extra_source(c, k, p)
                    self.out.append(classify(Diff('schema', 'schema.extra', f'{prof} {c} {k}', f'{1 if v["req"] else 0}..{"*" if v["array"] else 1}', '',
                                                  note=note), rec))

    # ------------------------------------------------------------ SHACL
    def shacl_facts(self) -> dict:
        import rdflib, rdflib.collection
        SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
        iri2pre = {ns.iri: ns.prefix for ns in self.wb.namespaces.values() if ns.iri}
        iri2pre.update({'https://schema.org/': 'schema', 'http://schema.org/': 'schema',
                        'http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/': 'cdi'})

        def curie(u) -> str | None:
            s = str(u)
            m = re.match(r'https?://schema\.org(Dataset)/?$', s)        # the published file's 'http://schema.orgDataset/'
            if m:
                return 'schema:Dataset'
            for base in sorted(iri2pre, key=len, reverse=True):
                if s.startswith(base):
                    return f'{iri2pre[base]}:{s[len(base):]}'
            return None
        facts: dict = {}
        by_local: dict[str, list[str]] = {}
        for x in self.classes:
            by_local.setdefault(local(x), []).append(x)

        def shape_class(shape) -> str | None:
            """Shapes with a SPARQL or objects-of target: the class named in the shape IRI (cdifd:CDIFDatasetMandatoryShape)."""
            m = re.match(r'(?:CDIF)?([A-Z][A-Za-z]*?)(?:Mandatory|Recommended|Optional)?Shape$', re.split(r'[#/]', str(shape))[-1])
            cands = by_local.get(m.group(1), []) if m else []
            return cands[0] if len(cands) == 1 else None

        def props(g, shape, required=True, seen=()):
            """Property shapes of a node shape: sh:property, and the members of sh:and (as is) and sh:or / sh:xone
            (alternatives: present, not required)."""
            if shape in seen:
                return
            for ps in g.objects(shape, SH.property):
                yield ps, required
            for op, req in ((SH['and'], required), (SH['or'], False), (SH.xone, False)):
                for lst in g.objects(shape, op):
                    for member in rdflib.collection.Collection(g, lst):
                        yield from props(g, member, req, seen + (shape,))

        for prof, fn in SHACL.items():
            g = rdflib.Graph()
            g.parse(os.path.join(self.inputs, 'shacl', fn), format='turtle')
            targets = [(shape, tc, None) for shape, tc in g.subject_objects(SH.targetClass)]
            targets += [(shape, None, shape_class(shape)) for shape in set(g.subjects(SH.target, None)) | set(g.subjects(SH.targetObjectsOf, None))
                        if (shape, SH.targetClass, None) not in g]
            for shape, tc, c in sorted(targets, key=lambda x: (str(x[0]), str(x[1]))):
                if tc is not None:
                    t = curie(tc)
                    c = self.d11.get(t, t) if t else None
                    if c not in self.classes:
                        ctx = [x for x, k in self.classes.items() if t in (k.type_values or [])]
                        c = ctx[0] if len(ctx) == 1 else None
                if c is None:
                    self.unassigned.setdefault(f'SHACL {prof}', []).append(str(tc if tc is not None else shape))
                    continue
                d = facts.setdefault((prof, c), {})
                for ps, required in props(g, shape):
                    path = g.value(ps, SH.path)
                    if not isinstance(path, rdflib.URIRef):
                        continue
                    k = curie(path)
                    if not k:
                        continue
                    mn, mx = g.value(ps, SH.minCount), g.value(ps, SH.maxCount)
                    sev = g.value(ps, SH.severity)
                    e = d.setdefault(k, {'min': 0, 'max': None})
                    if mn is not None and required and sev in (None, SH.Violation):
                        e['min'] = max(e['min'], int(mn))
                    if mx is not None:
                        e['max'] = int(mx) if e['max'] is None else min(e['max'], int(mx))
        return facts

    def compare_shacl(self):
        facts = self.shacl_facts()
        for prof in SHACL:
            comp, classes = self.compose(prof)
            for c in sorted(classes):
                f = self.chain(facts, prof, c, 'shacl')
                if f is None:
                    continue
                ours = self.ours(comp, c)
                theirs = {self.our_key(c, k): (k, v) for k, v in f.items()}
                for p, m in sorted(ours.items()):
                    u = self.uprop(c, p)
                    if p not in theirs:
                        if m['min'] >= 1:                  # the 1.1 SHACL files state constraints only, not the property set
                            self.out.append(classify(Diff('shacl', 'shacl.missing', f'{prof} {c} {p}', '', card(m['min'], m['max']),
                                                          note='required, but no property shape'), u))
                        continue
                    k, v = theirs[p]
                    smax = '*' if v['max'] is None else v['max']
                    if v['min'] != m['min'] or (v['max'] is not None and m['max'] != v['max']):   # no sh:maxCount = no constraint
                        self.out.append(classify(Diff('shacl', 'shacl.multiplicity', f'{prof} {c} {p}', f'{v["min"]}..{smax}', card(m['min'], m['max'])), u))
                for p in sorted(set(theirs) - set(ours)):
                    k, v = theirs[p]
                    rec, note = self.extra_source(c, k, p)
                    self.out.append(classify(Diff('shacl', 'shacl.extra', f'{prof} {c} {k}', f'{v["min"]}..{"*" if v["max"] is None else v["max"]}', '',
                                                  note=note), rec))

    def run(self) -> list[Diff]:
        self.compare_schemas()
        self.compare_shacl()
        return self.out
