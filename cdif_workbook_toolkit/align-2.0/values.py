"""Stage 2 of align-2.0: the value types of the properties both sides have, which the structural comparison
(generator/divergence/artifacts.py) does not look at.

Both sides are reduced to the same atoms. The toolkit side is the composed Value type, with unions flattened (U7) and
the Embedding per alternative. The 2.0 side is the property's alternatives (schema_index.summarize), with $defs resolved.
  @id         a reference: common:Resource, a class with Embedding reference or either, a bare {"@id"} branch
  obj         an embedded object; its @type values are compared separately
  string      a free string;  uri  (xsd:anyURI, format uri);  uri~http  (patterns:HttpUrl);  uri~scheme  (patterns:AbsoluteUri, the 2.0
              format uri with the scheme pattern, D94);  date  (xsd date types, a date pattern)
  string~X    a string with a pattern: email, hex, lang, interval, mediatype
  enum        an enumeration (the toolkit enumeration, a 2.0 enum)
  number, integer, boolean, langstring (common:LanguageTaggedValue; on the 2.0 side an object with no @type)

Kinds of difference:
  value.reference  one side accepts an @id reference, the other does not
  value.object     one side accepts an embedded object, the other does not, or the object @type values differ
  value.literal    one side accepts a literal (string, number, boolean) the other does not
  value.format     both accept a string, but differ in format or pattern (uri, date, email, enum ...)
  value.enum       both are enumerations, with different values
  value.ordered    the toolkit property is ordered (written {"@list": [...]}, D35); 2.0 has no @list wrapper (an object
                   with no @type), or also accepts the items without it
"""
import json, os, re
import schema_index
from generator.divergence.common import Diff

TK_ATOM = {'String': 'string', 'xsd:language': 'string~lang', 'common:LanguageTaggedValue': 'langstring',
           'xsd:anyURI': 'uri', 'patterns:HttpUrl': 'uri~http', 'patterns:AbsoluteUri': 'uri~scheme', 'xsd:date': 'date', 'xsd:dateTime': 'date',
           'xsd:gYear': 'date', 'xsd:gYearMonth': 'date', 'patterns:Email': 'string~email', 'patterns:HexBinary': 'string~hex',
           'patterns:Iso8601Interval': 'string~interval', 'patterns:MediaType': 'string~mediatype',
           'Integer': 'integer', 'xsd:decimal': 'number', 'Boolean': 'boolean', 'common:Resource': '@id'}
STRINGY = {'string', 'uri', 'date', 'enum', 'langstring'}


SCHEME = r'^[a-zA-Z][a-zA-Z0-9+.-]*:[^\s]*$'     # D94: 2.0's pattern at every format: uri site


def pattern_atom(rx):
    if rx == SCHEME:
        return 'uri~scheme'
    if re.match(r'^\^(\[0-9\]\{4\}|-\?\\d\{4)', rx):
        return 'date'
    if '@' in rx:
        return 'string~email'
    if rx.startswith('^[A-Za-z]{2,3}'):
        return 'string~lang'
    if rx in ('^[0-9a-fA-F]+$', '^([0-9A-Fa-f]{2})*$'):
        return 'string~hex'
    return 'string~pattern'


def stringy(a):
    return a in STRINGY or a.startswith(('string~', 'uri~'))


class Values:
    def __init__(self, arts):
        self.a, self.wb = arts, arts.wb
        self.defs = {}     # $def name -> its alternatives (the same name means the same $def in every 2.0 file)
        d = os.path.join(arts.inputs, 'json_schemas')
        for f in schema_index.SCHEMAS.values():
            root = json.load(open(os.path.join(d, f), encoding='utf-8'))
            for k, v in root.get('$defs', {}).items():
                self.defs.setdefault(k, (v, root))

    # ------------------------------------------------------------ the two sides as atoms
    def toolkit(self, vt, emb):
        atoms, types, enum = set(), set(), set()
        for leaf, e in (self.wb.leaves(vt, emb or 'n/a') if vt else {}).items():
            if leaf in TK_ATOM:
                atoms.add(TK_ATOM[leaf])
            elif leaf in self.wb.enums:
                atoms.add('enum'); enum |= {l.value or l.name for l in self.wb.enums[leaf]}
            elif leaf in self.wb.patterns:
                atoms.add(TK_ATOM.get(self.wb.patterns[leaf].base, 'string~pattern'))
            else:
                if e in ('reference', 'either'):
                    atoms.add('@id')
                if e != 'reference':
                    atoms.add('obj'); types |= set(self.wb.rdf_types(leaf) or [leaf])
        return atoms, types, enum

    def schema(self, alts, depth=0):
        atoms, types, enum = set(), set(), set()
        for t in alts:
            if t.startswith('$') and t[1:] in self.defs and depth < 6:
                v, root = self.defs[t[1:]]
                a2, t2, e2 = self.schema(schema_index.summarize(v, root), depth + 1)
                atoms |= a2; types |= t2; enum |= e2
            elif t.startswith('$'):
                atoms.add('obj')
            elif t == '@id':
                atoms.add('@id')
            elif t.startswith('{'):
                atoms.add('obj')
                types |= {self.a.d11.get(x, x) for x in t[1:-1].split('|') if x != 'object'}
            elif t.startswith('enum('):
                atoms.add('enum')
                if len(t) < 66:     # summarize cuts the value list at 60 characters
                    enum |= set(t[5:-1].split(','))
            else:
                base, _, rx = t.partition('~')
                if rx:
                    atoms.add(pattern_atom(rx))
                elif base in ('string:uri', 'string:iri', 'string:uri-reference'):
                    atoms.add('uri')
                elif base in ('string:date', 'string:date-time'):
                    atoms.add('date')
                elif base.startswith('string'):
                    atoms.add('string')
                elif base in ('number', 'integer', 'boolean'):
                    atoms.add(base)
        if 'enum' in atoms:
            atoms.discard('string')     # {"type": "string", "enum": [...]} is one alternative
        return atoms, types, enum

    # ------------------------------------------------------------ comparison
    def run(self):
        out = []
        keep = {k: list(v) for k, v in self.a.unassigned.items()}
        facts = self.a.schema_facts()
        self.a.unassigned = keep     # schema_facts adds the unassigned nodes again
        for prof in schema_index.SCHEMAS:
            comp, classes = self.a.compose(prof)
            for c in sorted(classes):
                f = self.a.chain(facts, prof, c, 'json')
                if f is None:
                    continue
                for an in self.wb.parents(c):
                    for k, v in (self.a.chain(facts, prof, an, 'json') or {}).items():
                        f.setdefault(k, v)
                theirs = {self.a.our_key(c, k): v for k, v in f.items()}
                for p, m in sorted(self.a.ours(comp, c).items()):
                    if p not in theirs:
                        continue
                    u = self.wb.universe_prop(m.get('via') or c, p)
                    row = m.get('row')
                    vt = (row.value_type if row is not None and row.value_type else '') or (u.value_type if u else '')
                    if not vt:
                        continue
                    ta, tt, te = self.toolkit(vt, u.embedding if u else '')
                    sa, st, se = self.schema(theirs[p]['alts'])
                    if not sa:
                        continue        # 2.0 says nothing about the value (e.g. a bare {} or a condition only)
                    out += self.diff(f'{prof} {c} {p}', vt, (ta, tt, te), (sa, st, se))
                    if u is not None and u.ordered:
                        alts = theirs[p]['alts']
                        if '{object}' not in alts or len(alts) > 1:
                            out.append(Diff('schema', 'value.ordered', f'{prof} {c} {p}', ', '.join(alts), 'ordered (@list)',
                                            note='2.0 also accepts the items without @list' if '{object}' in alts else '2.0 has no @list'))
        return out

    def diff(self, subj, vt, tk, s2):
        (ta, tt, te), (sa, st, se) = tk, s2
        if 'langstring' in ta and 'obj' in sa and not st:
            sa = sa - {'obj'} | {'langstring'}      # 2.0 writes a language-tagged value as an object with no @type
        show = lambda a, t: ', '.join(sorted(a)) + (f' [{"|".join(sorted(t))}]' if t else '')
        L = []
        def add(kind, note=''):
            L.append(Diff('schema', kind, subj, show(sa, st), show(ta, tt), note=note or f'toolkit Value type {vt}'))
        if ('@id' in ta) != ('@id' in sa):
            add('value.reference')
        if ('obj' in ta) != ('obj' in sa):
            add('value.object')
        elif 'obj' in ta and st and tt and not tt & st:
            add('value.object', f'object types differ; toolkit Value type {vt}')
        tl, sl = {x for x in ta if stringy(x)}, {x for x in sa if stringy(x)}
        to, so = ta - tl - {'@id', 'obj'}, sa - sl - {'@id', 'obj'}
        if bool(tl) != bool(sl) or to != so:
            add('value.literal')
        elif tl != sl:
            add('value.format')
        elif 'enum' in tl and te and se and te != se:
            add('value.enum', f'toolkit {",".join(sorted(te))}; 2.0 {",".join(sorted(se))}')
        return L
