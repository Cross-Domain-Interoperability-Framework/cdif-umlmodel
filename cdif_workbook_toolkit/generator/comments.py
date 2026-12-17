"""Stage 5: one ownedComment per element, in rST (D26, D43; GENERATOR_PLAN.md).

The comment body is the docs/ text (Definition, Examples, Explanatory notes; docs_tools/docs_reader.py drops
'.. bootstrap:' lines and expands literalinclude, D43 (10)) plus the Source definition computed from the pinned source
release (D26, D51; same rules as the workbook's Source definition column), in the DDI-CDI heading layout:

  Definition / Source definition / Examples / Explanatory notes

Elements without a docs/ file get generated text where the decisions say so:
  unions and their alternatives (D71 (4)), enumerations without a file (D71 (4)), catalogue classes (D15), Universe
  packages (Namespaces: Title, IRI, source release), primitive and pattern types (D46, D36), information data types
  and their attributes (D22, D36, D41 (4), D48, D56, D66, D75, D78), profile unions (D78).
Profile notes (docs/<profile>/<Class>.rst) go to the class's SelectionInformation attribute and to the profile class
where one exists (D72 GQ-33 as amended by D75); a profile's property notes go to the redefinition where one exists,
otherwise into the SelectionInformation attribute under 'Property notes'.
Every docs/ entry must find its element; the ones that do not are returned as problems.
"""
from __future__ import annotations
import os, re, sys
from .load import Workbook, ROOT, local, prefix
from .names import Namer, selection_attr, catalogue_class
from .model import Model

sys.path.insert(0, os.path.join(ROOT, 'docs_tools'))
from docs_reader import read_docs, comment_body  # noqa: E402

PI_TEXT = {
    'acronym': 'Short name of the package.', 'documentationUri': 'Address of the human-readable documentation.',
    'fieldLevelDocumentationUri': 'Address of the field-level documentation.', 'language': 'Language of the documentation texts.',
    'majorVersion': 'Major version of the CDIF release (D48 (4)).', 'minorVersion': 'Minor version of the CDIF release (D48 (4)).',
    'rdfNamespacePrefix': 'Prefix of the RDF namespace of the package (D31).', 'rdfNamespaceUri': 'RDF namespace IRI of the package (D31).',
    'subtitle': 'Subtitle of the package.', 'title': 'Title of the package.',
    'xmiNamespacePrefix': 'Prefix of the package\'s xmi:ids (D42).', 'xmiNamespaceUri': 'XMI namespace IRI; xmi:uuid = this IRI + "#" + xmi:id (D42).',
    'profileRoot': 'Entry classes of the profile: Universe qualified names, space-separated (D65, D75, D78 (2)).',
    'repeatableValueForm': 'How properties with an upper bound above 1 may be written in JSON: array or single-or-array (D66).'}


def rst_escape(s: str) -> str:
    """Make source text safe as rST body text: escape inline markup characters and a trailing underscore."""
    s = s.replace('\\', '\\\\')
    s = re.sub(r'([*`|])', r'\\\1', s)
    s = re.sub(r'(\w)_(?=\W|$)', r'\1\\_', s)
    return s


class Sources:
    """Source definitions (D26) from the pinned releases, as wb_build.py computes the Source definition column."""

    def __init__(self, wb: Workbook):
        sys.path.insert(0, ROOT)
        from schemaorg_info import SchemaOrg
        from ddicdi_info import DDICDI
        from vocab_info import Vocabularies
        rows = [n.raw for n in wb.namespace_list]
        self.wb, self.so, self.dd, self.voc = wb, SchemaOrg(), DDICDI(), Vocabularies(rows)
        self.voc.init_ns(rows)

    def term(self, curie: str, owner: str | None = None, maps_to: str = '') -> str:
        if maps_to and maps_to.startswith('cdi:'):
            d, iri = self.dd.def_by_local(maps_to.split(',')[0].strip().split(':', 1)[1])
            if iri:
                return f'{d or "(no definition in source)"} [DDI-CDI 1.1b, provisional; mapped (D29): {iri}]'
        if ':' not in curie:
            return ''
        pre, loc = curie.split(':', 1)
        if pre == 'schema' and (curie in self.so.props or curie in self.so.classes):
            d = re.sub(r'\s*(\\n)+\s*', ' ', self.so.definition(curie) or '')     # review 2 F50: literal \n of schema.org
            return f'{d or "(no definition in source)"} [schema.org: https://schema.org/{loc}]'
        if pre == 'cdi':
            d, iri = self.dd.class_def(loc) if owner is None else self.dd.property_def(owner.split(':', 1)[-1], loc)
            if iri:
                return f'{d or "(no definition in source)"} [DDI-CDI 1.1b, provisional: {iri}]'
        return self.voc.src_def(curie)

    def cls(self, c: str) -> str:
        d = self.term(c)
        if d:
            return d
        for t in self.wb.rdf_types(c):                 # context classes (D40): the class they serialize as
            if t != c:
                d = self.term(t)
                if d:
                    return d
        return ''


def section(title: str, text: str) -> str:
    return f'{title}\n{"=" * len(title)}\n\n{text}' if text else ''


def join(*parts) -> str:
    return '\n\n'.join(p for p in parts if p)


class CommentBuilder:
    def __init__(self, wb: Workbook, model: Model, docs_root: str | None = None):
        self.wb, self.m, self.nm = wb, model, Namer(wb)
        self.docs = read_docs(docs_root or os.path.join(ROOT, 'docs'))
        self.src = Sources(wb)
        self.used: set[str] = set()
        self.problems: list[str] = []

    def doc(self, key: str) -> dict:
        if key in self.docs:
            self.used.add(key)
            return self.docs[key]
        return {}

    def set(self, eid: str, body: str):
        if body and eid in self.m.index:
            self.m.index[eid].comment = body

    def tid(self, curie: str) -> str:
        return f'{self.nm.pkg(curie)}.{local(curie)}'

    # ------------------------------------------------------------ Universe
    def universe(self):
        wb = self.wb
        for ns in wb.namespaces.values():                                     # packages
            if ns.xmi_prefix in self.m.index:
                d = self.doc(ns.xmi_prefix)
                gen = f'{rst_escape(ns.raw.get("Title", ns.prefix))}' + (f', namespace {ns.iri}' if ns.iri else '') + \
                      (f'; source release: {rst_escape(ns.raw["Source release"])}' if ns.raw.get('Source release') else '') + '.'
                self.set(ns.xmi_prefix, comment_body({**d, 'Definition': d.get('Definition') or gen}))
        for c in wb.classes.values():
            eid = self.tid(c.name); d = self.doc(eid)
            if c.kind == 'union':                                             # D71 (4)
                alts = wb.unions.get(c.name, [])
                gen = 'Union (U1-U3, D73): a value is exactly one of ' + ', '.join(f'{a.name} ({a.type})' for a in alts) + \
                      '. The union is transparent in instances: no wrapper object, no @type.'
                self.set(eid, comment_body({**d, 'Definition': d.get('Definition') or gen}))
                for a in alts:
                    self.set(f'{eid}.{a.name}', section('Definition', f'Alternative: a value of type {a.type}' +
                                                         (f', {a.embedding}' if a.embedding not in ('', 'n/a') else '') + '.'))
                continue
            if c.kind == 'enumeration' and not d.get('Definition'):            # D71 (4)
                lits = wb.enums.get(c.name, [])
                d = {**d, 'Definition': 'Closed value set: ' + ', '.join(rst_escape(l.value or l.name) for l in lits) + '.'}
            self.set(eid, comment_body(d, rst_escape(self.src.cls(c.name))))
            for l in wb.enums.get(c.name, []):
                ld = self.doc(f'{eid}.{l.name}')
                if ld:
                    self.set(f'{eid}.{l.name}', comment_body(ld))
            if c.identity in ('required', 'optional'):
                self.set(f'{eid}.id', section('Definition', f'The node identifier, written as @id (D38, GQ-16); {c.identity}.'))
        for (c, p), r in wb.properties.items():                                # class members
            eid = f'{self.tid(c)}.{local(p)}'
            d = self.doc(eid)
            cat = self.doc_peek(f'{self.nm.pkg(p)}.{catalogue_class(prefix(p))}.{local(p)}')
            if not d.get('Definition') and cat.get('Definition'):
                d = {**d, 'Definition': cat['Definition']}
            self.set(eid, comment_body(d, rst_escape(self.src.term(p, c, r.raw.get('Maps to', '')))))
        for pfx in sorted({prefix(k) for k in wb.catalogue}):                  # catalogue classes (D15)
            cid = f'{self.nm.pkg(pfx)}.{catalogue_class(pfx)}'; d = self.doc(cid)
            gen = f'The {pfx}: properties CDIF uses, each with its widest type and multiplicity across the classes that use it (D15, D63). Abstract; not instantiated.'
            self.set(cid, comment_body({**d, 'Definition': d.get('Definition') or gen}))
        users = {}
        for r in wb.property_list:                                             # as wb_build: the first class row's
            if r.active and r.cls in wb.classes:                               # Source definition (Maps to, D29)
                users.setdefault(r.name, []).append(r)
        for k in wb.catalogue.values():
            eid = f'{self.nm.pkg(k.name)}.{catalogue_class(prefix(k.name))}.{local(k.name)}'
            d = self.doc(eid)
            src = next((x for x in (self.src.term(u.name, u.cls, u.raw.get('Maps to', '')) for u in users.get(k.name, [])) if x), '') \
                or self.src.term(k.name)
            notes = d.get('Explanatory notes', '')
            if k.rationale:
                notes = join(notes, f'Range outside the source vocabulary: {rst_escape(k.rationale)}')
            self.set(eid, comment_body({**d, 'Explanatory notes': notes}, rst_escape(src)))
        self.information()

    def doc_peek(self, key: str) -> dict:
        return self.docs.get(key, {})

    def information(self):
        """Primitive and pattern types, PackageInformation, PatternInformation, KeyInformation, RuleInformation."""
        wb = self.wb
        from .load import PRIMITIVES
        for p, v in PRIMITIVES.items():
            if v['package'] != 'UML':
                self.set(self.tid(p), comment_body(self.doc(self.tid(p)), rst_escape(self.src.term(p))) or
                         section('Definition', f'Primitive type {p} (D46).'))
        for p in wb.patterns.values():
            from .names import pattern_attr
            self.set(self.tid(p.name), section('Definition', f'Pattern type (D36): a {p.base} matching the regular expression '
                                                             f'PatternInformation.{pattern_attr(p.name)}.'))
            self.set(f'patterns.PatternInformation.{pattern_attr(p.name)}', section('Definition', f'Regular expression of {p.name} (D36).'))
        from wb_schema import LEXICAL_PATTERNS
        for t in LEXICAL_PATTERNS:
            self.set(f'{self.nm.pkg(t)}.PatternInformation.{pattern_attr(t)}',
                     section('Definition', f'Lexical space of {t} (XML Schema 1.1 Datatypes), for the JSON Schema pattern and the '
                                           f'SHACL sh:pattern of plain-string values (D46 R2, D83 (1)).'))
        for e in list(self.m.elements()):
            if e.kind != 'DataType' or e.name not in ('PackageInformation', 'PatternInformation', 'KeyInformation', 'LiteralInformation', 'PropertyInformation', 'RuleInformation', 'SelectionInformation'):
                continue
            text = {'PackageInformation': 'Metadata of the package: titles, versions and namespaces (D48, D65); read-only default values.',
                    'PatternInformation': ('The regular expressions of the pattern types, one attribute per pattern (D36).' if e.id.startswith('patterns.')
                                           else 'The lexical spaces of the xsd types, one attribute per type (D46 R2, D83 (1)).'),
                    'KeyInformation': 'Serialized keys that are not UML identifiers, one attribute per property (D41 (4)).',
                    'PropertyInformation': 'The CURIEs of the class properties that come from another vocabulary than '
                                           'their class, one attribute per property, named class + property (D82 (1)).',
                    'LiteralInformation': 'The serialized values of enumeration literals whose value is not their name, one attribute '
                                          'per literal, named enumeration + literal (D23, D81 (3)).',
                    'RuleInformation': 'Rules of the package as RuleText, one attribute per rule (D22, GQ-07): the profile\'s rules, '
                                       'recommended properties (D56), range rules (D66), the conformance rule (D78 (5)).',
                    'SelectionInformation': 'The classes and properties the profile selects (D75 (2)): one attribute per class, typed by '
                                            'the Universe class, its default value the selected property CURIEs.'}[e.name]
            self.set(e.id, section('Definition', text))
            for a in e.attributes:
                if e.name == 'PackageInformation':
                    self.set(a.id, section('Definition', PI_TEXT.get(a.name, '')))
                elif e.name == 'PropertyInformation':
                    self.set(a.id, section('Definition', f'Vocabulary of a class property: the property is {self.prop_of(e, a.name)} (D82 (1)).'))
                elif e.name == 'LiteralInformation':
                    self.set(a.id, section('Definition', f'Serialized value of the literal {self.literal_of(e, a.name)} (D23, D81 (3)).'))
                elif e.name == 'KeyInformation':
                    self.set(a.id, section('Definition', f'JSON key of {a.name} as serialized (D41 (4)).'))
                elif e.name == 'RuleInformation':
                    t = self.rule_text(e.id.split('.')[0], a.name)
                    if not t or re.fullmatch(r'R-[A-Z]+-\w+', t):          # D83 (7): every rule has a message text
                        self.problems.append(f'{a.id}: rule without a description (D83 (7)); fill Rules: Description')
                    self.set(a.id, section('Definition', t))

    def prop_of(self, dt, attr: str) -> str:
        from .names import property_attr
        for (c, n) in self.wb.properties:
            if property_attr(c, n) == attr and dt.id.split('.')[0] == self.nm.pkg(c):
                return f'{n} on {c}'
        return attr

    def literal_of(self, dt, attr: str) -> str:
        from .names import literal_attr
        for c in self.wb.classes.values():
            for l in self.wb.enums.get(c.name, []):
                if literal_attr(c.name, l.name) == attr and dt.id.split('.')[0] == self.nm.pkg(c.name):
                    return f'{local(c.name)}.{l.name}'
        return attr

    def rule_text(self, pkg: str, attr: str) -> str:
        from .names import rule_attr
        for r in self.wb.rules:
            if rule_attr(r.id) == attr:
                return f'{r.id}: {rst_escape(r.raw.get("Description", ""))}'.rstrip(': ')
        # D83 (7): generated rules get a specific text, which generators use as the error message
        el = self.m.index.get(f'{pkg}.RuleInformation.{attr}')
        f = rule_fields(el.default.value if el is not None and el.default is not None else '')
        cls, then, prof = f.get('appliesTo', ''), f.get('then', ''), f.get('profile', '')
        if attr.startswith('rec'):
            prop = then.replace(' present', '')
            return (f'{prop} is recommended on {cls}{" in " + prof if prof else ""}: a record without it gets a warning (D56).')
        if attr.startswith('range'):
            m = re.match(r'every value of (\S+) is (.+)$', then)
            if m:
                return f'Every value of {m.group(1)} on {cls} must be {m.group(2)} (D66).'
        if attr.endswith('Conformance'):
            m = re.search(r'has value \\?"([^"\\]+)', then)
            iri = m.group(1) if m else 'its conformance IRI'
            return (f'A record of {prof} declares conformance to it: its catalog record (schema:subjectOf) has '
                    f'dcterms:conformsTo {iri} (D78 (5)).')
        return ''

    # ------------------------------------------------------------ profiles
    def profiles(self):
        wb = self.wb
        for pr in wb.profiles.values():
            self.set(pr.id, comment_body(self.doc(pr.id)))
            sel = wb.selected(pr.id)
            by_local = {}
            for c in sel:
                by_local.setdefault(local(c), []).append(c)
            for key in [k for k in self.docs if k.startswith(pr.id + '.') and k.count('.') == 1]:
                name = key.split('.', 1)[1]
                cands = by_local.get(name, [])
                if len(cands) != 1:
                    self.problems.append(f'docs/{pr.id}/{name}.rst: {"no" if not cands else "several"} selected class named {name} in {pr.id}')
                    continue
                c = cands[0]; d = self.doc(key)
                notes = []
                for pk in sorted(k for k in self.docs if k.startswith(key + '.')):
                    pd = self.doc(pk); role = pk.rsplit('.', 1)[1]
                    red = f'{pr.id}.{name}.{role}'
                    if red in self.m.index and self.m.index[red].kind == 'Property':
                        self.set(red, comment_body(pd))
                    else:
                        if f'{prefix(c)}:{role}' not in ' '.join(sel[c]) and not any(local(x) == role for x in sel[c]):
                            self.problems.append(f'docs/{pr.id}/{name}.rst: property {role} is not selected for {c} in {pr.id}')
                        body = join(*(pd.get(t, '') for t in ('Definition', 'Examples', 'Explanatory notes')))
                        notes.append(f'{role}\n' + '\n'.join('   ' + l if l.strip() else '' for l in body.split('\n')))
                body = join(comment_body(d), section('Property notes', '\n\n'.join(notes)))
                self.set(f'{pr.id}.SelectionInformation.{selection_attr(c)}', body)
                if f'{pr.id}.{name}' in self.m.index:
                    self.set(f'{pr.id}.{name}', comment_body(d))
            si = self.m.index.get(f'{pr.id}.SelectionInformation')
            for a in (si.attributes if si else []):                            # selections without profile notes
                if not a.comment:
                    self.set(a.id, section('Definition', f'{self.m.get(a.type).name}: the properties {pr.id} selects (D75 (2)).'))
            for e in self.m.get(pr.id).members:
                if e.kind != 'Class':
                    continue
                general = e.generalizations[0].general
                if general.startswith('unions.'):                               # profile unions (D78)
                    if not e.comment:
                        self.set(e.id, section('Definition', f'{e.name} as narrowed in {pr.id} (D12 (5), D78): the alternatives '
                                                             + ', '.join(a.name for a in e.attributes) + ' are excluded [0..0].'))
                    for a in e.attributes:
                        self.set(a.id, section('Definition', f'Excluded in {pr.id} [0..0] (D78).'))
                    continue
                if not e.comment:                                               # profile classes (D75 (3))
                    self.set(e.id, section('Definition', f'{e.name} as narrowed in {pr.id} (D75 (3)): '
                                                         + ', '.join(a.name for a in e.attributes) + '.'))
                for a in e.attributes:
                    if not a.comment:
                        u = self.m.get(a.redefined[0])
                        self.set(a.id, section('Definition', f'Narrowed in {pr.id}: [{a.lower}..{a.upper}] {self.m.get(a.type).name if a.type in self.m.index else a.type.split(":")[-1]}'
                                                             f' (Universe: [{u.lower}..{u.upper}] {self.m.get(u.type).name if u.type in self.m.index else u.type.split(":")[-1]}).'))

    def build(self) -> list[str]:
        self.set('CDIFModels', section('Definition', 'The CDIF UML model (D27, D48): the Universe of classes in vocabulary packages and '
                                                     'the profile packages. Generated from the workbook; do not edit.'))
        self.set('CDIFUniverse', section('Definition', 'One package per vocabulary and the reserved packages common, unions, patterns, '
                                                       'in Namespaces order (D48 (2)).'))
        self.set('CDIFProfiles', section('Definition', 'One package per CDIF profile, in Profiles order (D48 (2), D75). '
                                                       'Each profile stands alone (D93).'))
        self.set('CDIFComposites', section('Definition', 'One package per composite profile, in Composites order (D92, D93): '
                                                         'the conjunction of its member profiles, named by its dependencies.'))
        for co in self.wb.composites.values():
            self.set(co.id, section('Definition', f'Composite profile {co.raw.get("Title", co.id)}: a record valid for it is '
                                                  f'valid for each of {", ".join(co.members)} and declares their conformsTo IRIs (D93).'))
        self.universe()
        self.profiles()
        for k in sorted(set(self.docs) - self.used):
            self.problems.append(f'docs entry {k} has no element in the model')
        return self.problems


def add_comments(wb: Workbook, model: Model, docs_root: str | None = None) -> list[str]:
    return CommentBuilder(wb, model, docs_root).build()


def invalid_comments(model: Model) -> list[str]:
    """Every comment body must be valid rST (docutils, warnings count), as the docs check requires for docs/ (D43)."""
    import io
    from docutils.core import publish_doctree
    from docutils.utils import Reporter
    out = []
    for e in model.elements():
        if not e.comment:
            continue
        stream = io.StringIO()
        publish_doctree(e.comment, settings_overrides={'report_level': Reporter.WARNING_LEVEL, 'halt_level': 5,
                                                       'warning_stream': stream, 'syntax_highlight': 'none'})
        if stream.getvalue().strip():
            out.append(f'{e.id}: {stream.getvalue().strip().splitlines()[0]}')
    return out


def rule_fields(text: str) -> dict:
    """The key=value fields of a rule text (D72 GQ-07): '; '-separated, values in double quotes may hold ';', '=' or \\"."""
    out, i, n = {}, 0, len(text)
    while i < n:
        j = text.find('=', i)
        if j < 0:
            break
        key = text[i:j].strip(); i = j + 1
        if i < n and text[i] == '"':
            k, buf = i + 1, []
            while k < n and text[k] != '"':
                if text[k] == '\\' and k + 1 < n:
                    k += 1
                buf.append(text[k]); k += 1
            out[key] = ''.join(buf); i = text.find('; ', k)
            i = n if i < 0 else i + 2
        else:
            k = text.find('; ', i)
            out[key] = text[i:] if k < 0 else text[i:k]
            i = n if k < 0 else k + 2
    return out
