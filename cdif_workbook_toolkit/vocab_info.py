"""Source definitions (D26) for the external vocabularies other than schema.org and DDI-CDI (D51).
One pinned file per vocabulary in sources/vocab/, named in Namespaces: Source file. Definition, in this order:
skos:definition, prov:definition, rdfs:comment, dcterms:description (English or untagged). PROV-O properties without
their own text take the definition of the class that names them as prov:unqualifiedForm (e.g. wasGeneratedBy -> Generation)."""
import os, rdflib
from rdflib.namespace import RDFS, SKOS, DCTERMS, OWL
HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB_DIR = os.path.join(HERE, 'sources', 'vocab')
PROV = rdflib.Namespace('http://www.w3.org/ns/prov#')
PREDS = [SKOS.definition, PROV.definition, RDFS.comment, DCTERMS.description]
FORMAT = {'.ttl': 'turtle', '.rdf': 'xml', '.xml': 'xml', '.owl': 'xml', '.nq': 'nquads', '.jsonld': 'json-ld'}

def _norm(s):
    return ' '.join(str(s).split())

class Vocab:
    def __init__(self, prefix, ns, path, release):
        self.prefix, self.ns, self.path, self.release = prefix, ns, path, release
        self.g = rdflib.Graph()
        self.g.parse(path, format=FORMAT[os.path.splitext(path)[1]])
        self.version = next((str(o) for o in self.g.objects(None, OWL.versionIRI)), '') or \
                       next((str(o) for o in self.g.objects(None, OWL.versionInfo)), '')

    def _text(self, s):
        for p in PREDS:
            vals = [o for o in self.g.objects(s, p) if isinstance(o, rdflib.Literal) and o.language in (None, 'en') and str(o).strip()]
            en = [o for o in vals if o.language == 'en']
            if en or vals: return _norm((en or vals)[0])
        return ''

    def definition(self, local):
        s = rdflib.URIRef(self.ns + local)
        if self.prefix == 'prov':          # own prov:definition, else the qualified class's, else rdfs:comment
            own = next((o for o in self.g.objects(s, PROV.definition) if o.language in (None, 'en')), None)
            if own: return _norm(own)
            for c in self.g.subjects(PROV.unqualifiedForm, s):
                q = next((o for o in self.g.objects(c, PROV.definition) if o.language in (None, 'en')), None)
                if q: return f'(definition of the qualified class prov:{str(c).split("#")[-1]}) {_norm(q)}'
        return self._text(s)

    def has(self, local):
        return (rdflib.URIRef(self.ns + local), None, None) in self.g

class Vocabularies:
    """Loads every Namespaces row that names a Source file. src_def(curie) -> 'text [release: IRI]' or ''."""
    def __init__(self, ns_rows, vocab_dir=VOCAB_DIR):
        self.v, self.problems = {}, []
        for r in ns_rows:
            f = (r.get('Source file') or '').strip()
            if not f: continue
            path = os.path.join(vocab_dir, f)
            if not os.path.exists(path):
                self.problems.append(f'{r["Prefix"]}: source file {f} missing'); continue
            try:
                self.v[r['Prefix']] = Vocab(r['Prefix'], r['Namespace IRI'], path, r.get('Source release', ''))
            except Exception as e:
                self.problems.append(f'{r["Prefix"]}: {f} not parsed ({e})')

    def src_def(self, curie):
        if not isinstance(curie, str) or ':' not in curie: return ''
        pre, loc = curie.split(':', 1)
        v = self.v.get(pre)
        if not v: return ''
        d = v.definition(loc)
        if not d and not v.has(loc): return f'(term not in {v.release or v.path}) [{v.ns}{loc}]'
        rel = (v.release or '').split(';')[0].strip()
        return f'{d or "(no definition in source)"} [{rel}: {v.ns}{loc}]'

# ---- D71 (review R-042): declared ranges and domains of the pinned vocabularies, for the catalogue's extension check
from rdflib import RDF, URIRef, BNode
from rdflib.collection import Collection
SDO = rdflib.Namespace('http://schema.org/'); DCAM = rdflib.Namespace('http://purl.org/dc/dcam/')
LITERAL_XSD = {'String': 'xsd:string', 'Boolean': 'xsd:boolean', 'Integer': 'xsd:integer'}

def _members(g, node):
    if isinstance(node, BNode):
        for p in (OWL.unionOf,):
            lst = g.value(node, p)
            if lst is not None: return [m for m in Collection(g, lst)]
        return []
    return [node]

def _vocab_prop_info(self, local):
    s = URIRef(self.ns + local); g = self.g
    rng, dom = [], []
    for p in (RDFS.range, SDO.rangeIncludes, DCAM.rangeIncludes):
        for o in g.objects(s, p): rng += _members(g, o)
    for p in (RDFS.domain, SDO.domainIncludes):
        for o in g.objects(s, p): dom += _members(g, o)
    kind = 'object' if (s, RDF.type, OWL.ObjectProperty) in g else 'datatype' if (s, RDF.type, OWL.DatatypeProperty) in g else ''
    return rng, dom, kind
Vocab.prop_info = _vocab_prop_info

ALL_GRAPHS = []      # every loaded vocabulary graph: subclass closure across vocabularies (sf:Point < geo:Geometry)
def _closure(self, iris):
    out, todo = set(), list(iris)
    while todo:
        c = todo.pop()
        if c in out: continue
        out.add(c)
        for g in ALL_GRAPHS or [self.g]: todo += list(g.subjects(RDFS.subClassOf, c))
    return out
Vocab.closure = _closure
_orig_init = Vocab.__init__
def _init(self, *a, **k):
    _orig_init(self, *a, **k); ALL_GRAPHS.append(self.g)
Vocab.__init__ = _init

def _curie(self, iri):
    s = str(iri)
    for pre, ns in sorted(self.nsmap.items(), key=lambda x: -len(x[1])):
        if ns and s.startswith(ns): return f'{pre}:{s[len(ns):]}'
    return s
Vocabularies.curie = _curie

def _iri(self, curie):
    pre, loc = curie.split(':', 1)
    return URIRef(self.nsmap[pre] + loc) if pre in self.nsmap else None
Vocabularies.iri = _iri

def _vocabs_init_ns(self, ns_rows):
    self.nsmap = {r['Prefix']: r['Namespace IRI'] for r in ns_rows if r.get('Namespace IRI')}
    self.nsmap.setdefault('xsd', 'http://www.w3.org/2001/XMLSchema#'); self.nsmap.setdefault('rdfs', 'http://www.w3.org/2000/01/rdf-schema#')
    self.nsmap.setdefault('rdf', 'http://www.w3.org/1999/02/22-rdf-syntax-ns#')
Vocabularies.init_ns = _vocabs_init_ns

def _compare(self, prop, alts, dom_types, is_class, base_of):
    """(source range, source domain, range extension, domain extension) for a non-schema.org property; '' if the vocabulary is not loaded.
    alts: CDIF alternatives (classes by their RDF type, primitives, patterns); is_class(t): t is a class (not a literal type);
    base_of(t): primitive a pattern narrows."""
    pre, loc = prop.split(':', 1)
    v = self.v.get(pre)
    if not v or not v.has(loc): return None
    rng, dom, kind = v.prop_info(loc)
    srng = ', '.join(self.curie(x) for x in rng) or ('(object property)' if kind == 'object' else '(datatype property)' if kind == 'datatype' else '')
    sdom = ', '.join(self.curie(x) for x in dom)
    rcl = {self.curie(x) for x in v.closure(rng)} if rng else set()
    literal_ok = (kind == 'datatype') or any(self.curie(x) in ('rdfs:Literal', 'xsd:string') or self.curie(x).startswith('xsd:') for x in rng) and kind != 'object'
    rext = []
    for t in alts:
        if t == 'common:Resource': continue
        if is_class(t):
            if kind == 'datatype' or (rcl and t not in rcl): rext.append(t)
        else:
            lit = LITERAL_XSD.get(t, t if t.startswith('xsd:') else LITERAL_XSD.get(base_of(t), 'xsd:string'))
            if kind == 'object' or (rcl and not literal_ok) or (rcl and literal_ok and 'rdfs:Literal' not in rcl and lit not in rcl and not (lit == 'xsd:string' and not any(x.startswith('xsd:') for x in rcl))):
                rext.append(t if lit == t else f'{t} ({lit})')
    dext = []
    if dom:
        dcl = {self.curie(x) for x in v.closure(dom)}
        dext = [t for t in dom_types if t not in dcl]
    return srng, sdom, ', '.join(dict.fromkeys(rext)), ', '.join(dict.fromkeys(dext))
Vocabularies.compare = _compare
