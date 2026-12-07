"""schema.org vocabulary facts for the Property catalogue (D24): declared rangeIncludes / domainIncludes,
subclass closure, and the check whether a CDIF type or class lies inside them."""
import json, re, os
from collections import defaultdict

SRC = os.environ.get('SCHEMAORG_JSONLD', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'schemaorg-current-https.jsonld'))
PRIM = {'xsd:anyURI': 'schema:URL', 'xsd:decimal': 'schema:Number', 'xsd:date': 'schema:Date', 'xsd:dateTime': 'schema:DateTime',
        'xsd:gYear': 'schema:Date', 'xsd:gYearMonth': 'schema:Date', 'xsd:language': 'schema:Text',   # D46
        'String': 'schema:Text', 'URI': 'schema:URL', 'Boolean': 'schema:Boolean', 'Integer': 'schema:Integer',
        'Decimal': 'schema:Number', 'Double': 'schema:Number', 'Date': 'schema:Date', 'DateTime': 'schema:DateTime',
        'Time': 'schema:Time'}

def _ids(v):
    if v is None: return []
    v = v if isinstance(v, list) else [v]
    return [x['@id'] if isinstance(x, dict) else x for x in v]

class SchemaOrg:
    def __init__(self, path=SRC):
        g = json.load(open(path))['@graph']
        self.props, self.sub, self.classes = {}, defaultdict(set), {}
        for n in g:
            t = n.get('@type'); t = t if isinstance(t, list) else [t]
            if 'rdf:Property' in t:
                c = n.get('rdfs:comment', '')
                c = c if isinstance(c, str) else c.get('@value', '') if isinstance(c, dict) else ''
                self.props[n['@id']] = dict(range=_ids(n.get('schema:rangeIncludes')),
                                            domain=_ids(n.get('schema:domainIncludes')),
                                            comment=c, superseded=_ids(n.get('schema:supersededBy')))
            if 'rdfs:Class' in t:
                c = n.get('rdfs:comment', '')
                self.classes[n['@id']] = c if isinstance(c, str) else c.get('@value', '') if isinstance(c, dict) else ''
            for p in _ids(n.get('rdfs:subClassOf')):
                self.sub[p].add(n['@id'])
        self.known_classes = {n['@id'] for n in g if 'rdfs:Class' in (n.get('@type') if isinstance(n.get('@type'), list) else [n.get('@type')])}

    def closure(self, classes):
        out, todo = set(), list(classes)
        while todo:
            c = todo.pop()
            if c in out: continue
            out.add(c); todo += list(self.sub.get(c, ()))
        return out

    def definition(self, term):
        c = self.props[term]['comment'] if term in self.props else self.classes.get(term, '')
        c = re.sub(r'\[\[([^\]]+)\]\]', r'\1', c)               # [[Dataset]] -> Dataset
        c = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', c)          # [text](url) -> text
        return re.sub(r'\s+', ' ', c).strip()

    def range_ext(self, prop, cdif_types):
        """CDIF alternatives (CURIEs or primitives) not inside the declared range or its subclasses."""
        rng = self.closure(self.props[prop]['range'])
        out = []
        for t in cdif_types:
            s = 'schema:Text' if t.startswith('patterns:') else PRIM.get(t, t)
            if s not in rng and not ((t.startswith('xsd:') or t == 'String') and 'schema:Text' in rng):   # D46 R2: plain string literals
                out.append(t if s == t else f'{t} ({s})')
        return out

    def domain_ext(self, prop, rdf_types):
        """RDF types (of the classes using the property) outside the declared domain or its subclasses."""
        dom = self.props[prop]['domain']
        if 'schema:Thing' in dom: return []
        cl = self.closure(dom)
        return [t for t in rdf_types if t not in cl]
