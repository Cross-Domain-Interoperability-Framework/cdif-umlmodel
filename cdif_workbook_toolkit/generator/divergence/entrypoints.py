"""D75 (1) entry points, as a reference set next to the XMI (out/entrypoints/).

Per profile:
  <profile>.entry.schema.json   JSON Schema 2020-12: allOf of $refs to <p>.schema.json for the profile and every
                                profile it depends on (transitively, D57 order); open world, like the profile
                                schemas. The referenced files are written by the downstream generators.
  <profile>.unselected.schema.json  the unselected-properties report (D82 (3), D84 (2), amended by D88): a closed
                                $defs entry per class the record can reach, whose keys are the union of the selections
                                of all profiles (unselected classes: their Universe properties; co-types added). Each
                                error names a property no CDIF profile selects, for a human to review (a typo or an
                                extension); it is a report, not a validity test.
  <profile>.entry.shacl.ttl     an owl:Ontology <conformsTo>/shapes/entry that owl:imports <conformsTo>/shapes of the
                                profile and of each dependency, plus closed shapes (sh:closed, sh:ignoredProperties
                                rdf:type; sh:severity sh:Info, D88: a report, not a violation): one per Type value,
                                targeted by sh:targetClass; a Type value shared by
                                several reached classes is the sh:or of a closed shape per class (review 2 N1);
                                untyped value classes and DataTypes are closed through sh:node where a property
                                reaches only them, on the list members for an ordered property (F53, N3).
  D91: both reports also list undeclared profile content: a property another CDIF profile selects but none of the
  entry point's profiles does (a JSON Schema error whose key description names the profiles; an sh:Info result with
  sh:maxCount 0 and that message), for a class the entry point's profiles select.
and entrypoints.json: per profile its roots, conformsTo, dependency closure and file names.
D92: the same three files per composite profile (Composites sheet): the conjunction of its members, whose roots are the
members' roots; composites.json lists them (members, entry IRI, file names). Composites are not in the XMI.
Deterministic: sorted keys, no dates.
"""
from __future__ import annotations
import json, os
from ..load import Workbook, prefix


def closure(wb: Workbook, profile: str) -> list[str]:
    """The profiles of an entry point: a profile and its dependencies (D57), or a composite's members with theirs (D92)."""
    if profile in wb.composites:
        out: list[str] = []
        for m in wb.composites[profile].members:
            out += [p for p in closure(wb, m) if p not in out]
        return out
    return [profile] + wb.deps(profile)


def record(wb: Workbook, entry: str):
    """The Profiles or Composites row of an entry point."""
    return wb.profiles.get(entry) or wb.composites[entry]


def entry_roots(wb: Workbook, entry: str) -> list[str]:
    """A profile's roots; a composite's are its members' roots (D92)."""
    if entry in wb.composites:
        out: list[str] = []
        for m in wb.composites[entry].members:
            out += [r for r in wb.profiles[m].roots if r not in out]
        return out
    return wb.profiles[entry].roots


def base_iri(wb: Workbook, entry: str) -> str:
    return (wb.profiles[entry].raw.get('conformsTo', '') if entry in wb.profiles else wb.composites[entry].iri).rstrip('/')


# ------------------------------------------------------------------ D82 (3): the closed check

def json_key(wb: Workbook, curie: str) -> str:
    """The key written in instances: the CURIE, with the catalogue's serialized key (D41 (4); @value, @language)."""
    k = wb.catalogue.get(curie)
    if k and k.key:
        return k.key if k.key.startswith('@') else f'{prefix(curie)}:{k.key}'
    return curie


class Closure:
    """The classes a record of a profile (with its dependencies) can reach, and the property CURIEs each may carry."""

    def __init__(self, wb: Workbook, profile: str):
        self.wb = wb
        self.declared_profiles = closure(wb, profile)    # D91: the profiles of this entry point
        self.per_profile = {p: wb.selected(p) for p in wb.profiles}
        self.sel: dict[str, set] = {}
        for p in wb.profiles:                             # D84 (2): the union of the selections of all profiles, so a
            for c, props in wb.selected(p).items():       # record that declares any combination of profiles passes
                self.sel.setdefault(c, set()).update(props)
        self.allowed: dict[str, list[str]] = {}
        self.targets: dict[tuple, list[str]] = {}         # (class, property) -> reached leaf classes
        self.scalar: dict[tuple, bool] = {}
        self.ref: dict[tuple, bool] = {}                  # an {"@id"} reference is allowed (class leaf or common:Resource)
        todo = [c for r in entry_roots(wb, profile) for c in self.concrete(r)]
        while todo:
            c = todo.pop(0)
            if c in self.allowed:
                continue
            self.allowed[c] = self.props(c)
            for p in self.allowed[c]:
                u = self.owner_row(c, p)
                leaves = wb.leaves(u.value_type) if u else {}
                cls, scalar, ref = [], False, False
                for l in leaves:
                    if l == 'common:Resource':
                        ref = True
                    elif wb.type_kind(l) in ('class', 'datatype'):
                        for x in self.concrete(l):
                            if x not in cls:
                                cls.append(x)
                    else:
                        scalar = True
                self.targets[(c, p)] = cls
                self.scalar[(c, p)] = scalar or not leaves
                self.ref[(c, p)] = ref or any(wb.type_kind(x) == 'class' for x in cls)
                todo += [x for x in cls if x not in self.allowed]

    def concrete(self, c: str) -> list[str]:
        """D84 (2): reach follows the Universe types of the allowed properties, reference ends included, without
        subclass expansion (D16: an end typed by a class accepts exactly that class; no end is typed by an abstract
        class). Profile unions are ignored: the closure is about keys."""
        return [] if c in self.wb.classes and self.wb.classes[c].abstract else [c]

    def base(self, c: str) -> set:
        hit = [a for a in [c] + self.wb.parents(c) if a in self.sel]
        if hit:
            return set().union(*(self.sel[a] for a in hit))
        return set(self.wb.class_props(c))                    # not selected: its Universe definition (D82 (3))

    def props(self, c: str) -> list[str]:
        out = self.base(c)
        for t in self.wb.classes[c].co_types if c in self.wb.classes else []:
            out |= self.base(t)                                # a co-typed node carries both classes' properties
        return sorted(out)

    def _sel_in(self, q: str, c: str) -> set | None:
        """The properties profile q selects on c (its ancestors and co-types included); None if q selects none of them."""
        wb, sel = self.wb, self.per_profile[q]
        classes = [c] + wb.parents(c)
        for t in wb.classes[c].co_types if c in wb.classes else []:
            classes += [t] + wb.parents(t)
        hit = [a for a in classes if a in sel]
        return set().union(*(set(sel[a]) for a in hit)) if hit else None

    def undeclared(self, c: str) -> dict[str, list[str]]:
        """D91: the properties of c that another CDIF profile selects but no profile of this entry point does, each
        with the profiles that select it. Only for a class this entry point's profiles select: a class reached only
        through undeclared content is reported at its parent's key."""
        mine = [x for q in self.declared_profiles if (x := self._sel_in(q, c)) is not None]
        if not mine:
            return {}
        declared = set().union(*mine)
        out: dict[str, list[str]] = {}
        for q in self.wb.profiles:
            if q in self.declared_profiles:
                continue
            for p in sorted((self._sel_in(q, c) or set()) - declared):
                out.setdefault(p, []).append(q)
        return {p: sorted(v) for p, v in out.items() if p in self.allowed.get(c, [])}

    def owner_row(self, c: str, p: str):
        wb = self.wb
        u = wb.universe_prop(c, p)
        for t in wb.classes[c].co_types if not u and c in wb.classes else []:
            u = u or wb.universe_prop(t, p)
        return u

    def typed(self, c: str) -> bool:
        return bool(self.wb.rdf_types(c))


def undeclared_message(p: str, profiles: list[str], entry: list[str]) -> str:
    return (f'{p}: undeclared profile content (D91): selected by {", ".join(profiles)}, which this entry point '
            f'({", ".join(entry)}) does not include. Review: declare the profile, or the key is outside CDIF.')


def closed_defs(wb: Workbook, cl: Closure) -> dict:
    name = lambda c: 'closed-' + c.replace(':', '.')
    defs = {
        'idRef': {'type': 'object', 'properties': {'@id': {'type': 'string'}}, 'required': ['@id'], 'additionalProperties': False},
        'typedLiteral': {'type': 'object', 'properties': {'@value': {}, '@type': {'type': 'string'}, '@language': {'type': 'string'}},
                         'required': ['@value'], 'additionalProperties': False},
    }
    for c in sorted(cl.allowed):
        k = wb.classes.get(c)
        props = {}
        if k and k.kind == 'class' and k.identity in ('required', 'optional') or any(
                wb.classes[a].identity in ('required', 'optional') for a in wb.parents(c) if a in wb.classes):
            props['@id'] = {}
        if cl.typed(c) or (k and k.co_types):
            props['@type'] = {}
            props['@context'] = {}
        und = cl.undeclared(c)
        for p in cl.allowed[c]:
            if p in und:                                      # D91: listed for review, with the selecting profiles
                props[json_key(wb, p)] = {'not': {}, 'description': undeclared_message(p, und[p], cl.declared_profiles)}
                continue
            alts = [{'$ref': f'#/$defs/{name(x)}'} for x in cl.targets[(c, p)]]
            if cl.ref[(c, p)]:
                alts.append({'$ref': '#/$defs/idRef'})
            if cl.scalar[(c, p)]:
                alts += [{'not': {'type': ['object', 'array']}}, {'$ref': '#/$defs/typedLiteral'}]
            one = {'anyOf': alts} if len(alts) > 1 else alts[0]
            props[json_key(wb, p)] = {'anyOf': [one, {'type': 'array', 'items': one},
                                                {'type': 'object', 'properties': {'@list': {'type': 'array', 'items': one}},
                                                 'required': ['@list'], 'additionalProperties': False}]}
        defs[name(c)] = {'type': 'object', 'properties': props, 'additionalProperties': False}
    return defs


def schema_entry(wb: Workbook, profile: str) -> dict:
    pr = record(wb, profile)
    cl = Closure(wb, profile)
    roots = [c for r in entry_roots(wb, profile) for c in cl.concrete(r)]
    what = ('A record valid for this composite is valid for each member profile and every profile they depend on '
            '(conjunction, D92).' if profile in wb.composites else
            'A record valid for this profile is valid for the profile and every profile it depends on '
            '(conjunction, D57, D75 (1)).')
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema',
        '$id': f'{profile}.entry.schema.json',
        'title': f'{pr.raw.get("Title", profile)} {pr.raw.get("Version", "")} - entry point'.replace('  ', ' '),
        'description': what + ' Open world: properties no profile selects are allowed; '
                       f'{profile}.unselected.schema.json lists them for review (D88). Generated reference; the '
                       'referenced schemas come from the downstream generators.',
        'allOf': [{'$ref': f'{p}.schema.json'} for p in closure(wb, profile)],
    }


def unselected_schema(wb: Workbook, profile: str) -> dict:
    """D82 (3), D84 (2), amended by D88: the closed check as a report. Each validation error names a property that no
    CDIF profile selects (additionalProperties), for a human to review; the record is still valid."""
    pr = record(wb, profile)
    cl = Closure(wb, profile)
    roots = [c for r in entry_roots(wb, profile) for c in cl.concrete(r)]
    refs = [{'$ref': f'#/$defs/closed-{c.replace(":", ".")}'} for c in roots]
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema',
        '$id': f'{profile}.unselected.schema.json',
        'title': f'{pr.raw.get("Title", profile)} {pr.raw.get("Version", "")} - unselected properties report'.replace('  ', ' '),
        'description': 'Not a validity test (D88). Validating a record against this schema lists, as errors, each '
                       'property that no CDIF profile selects (the union of all profiles\' selections, D84 (2)), for a '
                       'human reviewer to tell a typo from an intended extension, and (D91) each property that another '
                       'CDIF profile selects but this entry point\'s profiles do not (undeclared profile content; the '
                       'schema description of the key names the profiles). Validity is decided by '
                       f'{profile}.entry.schema.json.',
        **({'anyOf': refs} if len(refs) > 1 else refs[0]),
        '$defs': closed_defs(wb, cl),
    }


def shacl_entry(wb: Workbook, profile: str) -> str:
    def iri(p):
        return base_iri(wb, p)
    pr = record(wb, profile)
    lines = ['@prefix owl: <http://www.w3.org/2002/07/owl#> .', '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .', '',
             f'<{iri(profile)}/shapes/entry> a owl:Ontology ;',
             f'    rdfs:label "{pr.raw.get("Title", profile)} {pr.raw.get("Version", "")} - shapes entry point" ;',
             '    rdfs:comment "Imports the shape graphs of ' + ('the member profiles and of every profile they depend on (D92). '
                                                          if profile in wb.composites else
                                                          'the profile and of every profile it depends on (D57, D75 (1)). ') +
             'Generated reference; the imported graphs come from the downstream generators." ;']
    imps = [f'    owl:imports <{iri(p)}/shapes>' for p in closure(wb, profile)]
    lines += [x + (' ;' if i < len(imps) - 1 else ' .') for i, x in enumerate(imps)]
    return '\n'.join(lines) + '\n' + closed_shapes(wb, Closure(wb, profile), iri(profile)) + single_root(wb, profile, iri(profile))


BACK_LINKS = ('schema:about', 'skos:inScheme', 'skos:topConceptOf')


def single_root(wb: Workbook, profile: str, base: str) -> str:
    """D83 (8), D84 (5): a root is a node of a profileRoot Type value that is not the object of any triple other than
    the back-links the model requires (schema:about of the catalog record, skos:inScheme, skos:topConceptOf). SHACL
    checks 'at most one root': every root is reported when there are two or more ('at least one' is enforced by the
    JSON Schema root and by each profile's conformance rule)."""
    def full(curie):
        ns = wb.namespaces.get(prefix(curie)); return f'<{ns.iri}{curie.split(":", 1)[1]}>'
    types = sorted({t for r in entry_roots(wb, profile) for t in wb.rdf_types(r)})
    if not types:
        return ''
    values = ', '.join(full(t) for t in types)
    back = ', '.join(full(b) for b in BACK_LINKS)
    query = (f'SELECT $this WHERE {{ FILTER NOT EXISTS {{ ?s ?p $this FILTER (?p NOT IN ({back})) }} '
             f'?other a ?t . FILTER (?t IN ({values})) FILTER (?other != $this) '
             f'FILTER NOT EXISTS {{ ?s2 ?p2 ?other FILTER (?p2 NOT IN ({back})) }} }}')
    tgt = ' , '.join(full(t) for t in types)
    return '\n'.join(['', f'<{base}/shapes/entry#singleRoot> a sh:NodeShape ;', f'    sh:targetClass {tgt} ;',
                      '    sh:sparql [ a sh:SPARQLConstraint ;',
                      '        sh:message "A record has at most one root node (D83 (8), D84 (5))." ;',
                      f'        sh:select """{query}""" ] .', ''])


def closed_shapes(wb: Workbook, cl: Closure, base: str) -> str:
    """D82 (3), amended by D88: sh:closed shapes with sh:severity sh:Info (a report of the properties no CDIF profile
    selects, not a violation), one per Type value, targeted by sh:targetClass. A Type value shared by several reached
    classes (such as cdif:CatalogRecord, cdif:DatasetPart and schema:Dataset, or a co-type client and its supplier) is
    closed over the union of their properties, so every unreported property gets its own result (review 2 N1's
    per-class sh:or reported only the node). Untyped value classes and DataTypes (review 2 F53) get a closed shape
    without target, reached by sh:node (sh:or for several) from a property that reaches only such classes; an ordered
    property (D23) constrains its list members through rdf:rest*/rdf:first (review 2 N3)."""
    groups: dict[str, set] = {}
    for c in cl.allowed:
        for t in wb.rdf_types(c):
            groups.setdefault(t, set()).add(c)
    for t, members in groups.items():                         # a co-typed node also meets the supplier's shape:
        for c in cl.allowed:                                  # one alternative is the client (its props include the
            if wb.classes.get(c) and set(wb.classes[c].co_types) & members:   # supplier's, Closure.props)
                members.add(c)
    untyped = {c for c in cl.allowed if not cl.typed(c) and wb.classes.get(c) and wb.classes[c].kind in ('class', 'datatype')}
    used = {'rdf'}
    def term(curie):
        used.add(prefix(curie)); return json_key(wb, curie)
    sid = lambda k: f'<{base}/shapes/entry#closed-{k.replace(":", "_")}>'
    def ordered(classes, p):
        return any((u := cl.owner_row(c, p)) is not None and u.ordered for c in classes)
    def prop_lines(classes):
        out = []
        und = {}
        for c in classes:
            for p, qs in cl.undeclared(c).items():
                und.setdefault(p, set()).update(qs)
        declared = set().union(*[set(cl.allowed[c]) - set(cl.undeclared(c)) for c in classes if cl.undeclared(c) or
                                 any(cl._sel_in(q, c) is not None for q in cl.declared_profiles)] or [set()])
        for p in sorted({p for c in classes for p in cl.allowed[c]}):
            if prefix(p) == 'common':
                continue
            if p in und and p not in declared:               # D91: undeclared profile content, an Info result
                msg = undeclared_message(p, sorted(und[p]), cl.declared_profiles).replace('"', '\\"')
                out.append(f'    sh:property [ sh:path {term(p)} ; sh:maxCount 0 ; sh:severity sh:Info ; sh:message "{msg}" ] ;')
                continue
            tg = sorted({x for c in classes if (c, p) in cl.targets for x in cl.targets[(c, p)]})
            only_untyped = tg and set(tg) <= untyped and not any(cl.scalar.get((c, p)) for c in classes)
            node = ''
            if only_untyped:
                node = f' ; sh:node {sid(tg[0])}' if len(tg) == 1 else f' ; sh:or ( {" ".join(sid(x) for x in tg)} )'
            if node and ordered(classes, p):             # D85 (B): a list head, or a member given as a plain value
                out.append(f'    sh:property [ sh:path {term(p)} ; sh:severity sh:Info ; sh:or ( [ sh:property [ sh:path rdf:first ; sh:minCount 1 ] ] '
                           f'[{node.lstrip(" ;")} ] ) ] ;')
                out.append(f'    sh:property [ sh:path ( {term(p)} [ sh:zeroOrMorePath rdf:rest ] rdf:first ) ; sh:severity sh:Info{node} ] ;')
            else:
                out.append(f'    sh:property [ sh:path {term(p)}{(" ; sh:severity sh:Info" + node) if node else ""} ] ;')
        return out
    info = ['    sh:severity sh:Info ;',          # D88: a report for review, not a violation
            '    sh:message "Property not selected by any CDIF profile: review (a typo or an extension; D88)." ;']
    closing = info + ['    sh:closed true ;', '    sh:ignoredProperties ( rdf:type ) .']
    body = []
    for t in sorted(groups):                 # D88: a report per property, so a Type value shared by several classes
        members = sorted(groups[t])          # is closed over the union of their properties (no sh:or, which names
        body += ['', f'{sid(t)} a sh:NodeShape ;', f'    sh:targetClass {term(t)} ;'] + prop_lines(members) + closing
    for c in sorted(untyped):
        body += ['', f'{sid(c)} a sh:NodeShape ;'] + prop_lines([c]) + closing
    pre = ['', '@prefix sh: <http://www.w3.org/ns/shacl#> .']
    for x in sorted(used):
        ns = wb.namespaces.get(x)
        if x == 'rdf':
            pre.append('@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .')
        elif ns:
            pre.append(f'@prefix {x}: <{ns.iri}> .')
    return '\n'.join(pre + body) + '\n'


def write_entrypoints(wb: Workbook, outdir: str) -> list[str]:
    os.makedirs(outdir, exist_ok=True)
    written, summary = [], {}
    for p, pr in wb.profiles.items():
        js, ttl, un = f'{p}.entry.schema.json', f'{p}.entry.shacl.ttl', f'{p}.unselected.schema.json'
        with open(os.path.join(outdir, js), 'w', encoding='utf-8') as fh:
            json.dump(schema_entry(wb, p), fh, indent=2, sort_keys=True, ensure_ascii=False)
            fh.write('\n')
        with open(os.path.join(outdir, un), 'w', encoding='utf-8') as fh:
            json.dump(unselected_schema(wb, p), fh, indent=2, sort_keys=True, ensure_ascii=False)
            fh.write('\n')
        with open(os.path.join(outdir, ttl), 'w', encoding='utf-8') as fh:
            fh.write(shacl_entry(wb, p))
        summary[p] = {'title': pr.raw.get('Title', ''), 'version': pr.raw.get('Version', ''), 'conformsTo': pr.raw.get('conformsTo', ''),
                      'roots': pr.roots, 'dependsOn': closure(wb, p)[1:], 'jsonSchemaEntry': js, 'shaclEntry': ttl, 'unselectedReport': un,
                      'jsonSchemas': [f'{x}.schema.json' for x in closure(wb, p)],
                      'shapeGraphs': [wb.profiles[x].raw.get('conformsTo', '').rstrip('/') + '/shapes' for x in closure(wb, p)]}
        written += [js, un, ttl]
    with open(os.path.join(outdir, 'entrypoints.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write('\n')
    composites = {}                                   # D92: composite profiles, in their own index
    for c, co in wb.composites.items():
        js, ttl, un = f'{c}.entry.schema.json', f'{c}.entry.shacl.ttl', f'{c}.unselected.schema.json'
        for name, text in ((js, json.dumps(schema_entry(wb, c), indent=2, sort_keys=True, ensure_ascii=False) + '\n'),
                           (un, json.dumps(unselected_schema(wb, c), indent=2, sort_keys=True, ensure_ascii=False) + '\n'),
                           (ttl, shacl_entry(wb, c))):
            with open(os.path.join(outdir, name), 'w', encoding='utf-8') as fh:
                fh.write(text)
        composites[c] = {'title': co.raw.get('Title', ''), 'version': co.raw.get('Version', ''), 'entryIri': co.iri,
                         'members': co.members, 'profiles': closure(wb, c), 'roots': entry_roots(wb, c),
                         'conformsTo': [wb.profiles[m].raw.get('conformsTo', '') for m in co.members],
                         'jsonSchemaEntry': js, 'shaclEntry': ttl, 'unselectedReport': un,
                         'jsonSchemas': [f'{x}.schema.json' for x in closure(wb, c)],
                         'shapeGraphs': [base_iri(wb, x) + '/shapes' for x in closure(wb, c)]}
        written += [js, un, ttl]
    with open(os.path.join(outdir, 'composites.json'), 'w', encoding='utf-8') as fh:
        json.dump(composites, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write('\n')
    return written + ['entrypoints.json', 'composites.json']
