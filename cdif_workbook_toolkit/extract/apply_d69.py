"""D69 (5 Dec): eight open Properties questions. Run after apply_d68.py, before catalogue_widest.py."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
def ref(r, d):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d
def add(r, col, t):
    if t not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + t
C, P, U, PS = rd('Classes'), rd('Properties'), rd('Unions'), rd('Profile selection')
have = {c['Class'] for c in C}
def newclass(**kv):
    if kv['Class'] not in have: C.append({c: '' for c in SHEETS['Classes'][1]} | kv); have.add(kv['Class'])
def newunion(name, ig, alts, why):
    newclass(Class=name, Kind='union', Abstract='no', **{'Source IG': ig}, Status='decided', **{'Decision refs': 'D14, D69'}, Resolution=why)
    if not any(u['Union'] == name for u in U):
        for a, t, e in alts: U.append({'Union': name, 'Alternative': a, 'Alternative type': t, 'Embedding': e, 'Status': 'decided', 'Notes': 'D69'})
newunion('unions:PackagePart', 'cdifManifest', [('creativeWork', 'schema:CreativeWork', 'either'), ('dataDownload', 'schema:DataDownload', 'either'),
         ('dataset', 'schema:Dataset', 'either'), ('mediaObject', 'schema:MediaObject', 'either')],
         'D69 (6): the part types named in the Manifest schema (Dataset, CreativeWork, MediaObject, DataDownload); other CreativeWork subclasses pass when the part also carries schema:CreativeWork (contains).')
newclass(Class='prov:Entity', Kind='class', Abstract='no', **{'Type values': '["prov:Entity"]', 'Type match': 'contains'}, Identity='optional', **{'Source IG': 'cdifCore'},
         Status='decided', **{'Decision refs': 'D69'}, Resolution='D69 (7): inline value of prov:used allowed by the Core schema; no properties of its own (open world).')
newunion('unions:EntityOrResourceOrString', 'cdifCore', [('entity', 'prov:Entity', 'embedded'), ('resource', 'common:Resource', 'reference'), ('string', 'String', 'n/a')],
         'D69 (7): prov:used per the Core schema (string, @id or prov:Entity).')
def row(c, p): return next(r for r in P if r['Class'] == c and r['Property'] == p)
def done(r, txt, **ch):
    for k, v in ch.items(): r[k] = v
    r['Status'] = 'decided'; ref(r, 'D69'); add(r, 'Resolution', txt)
done(row('cdif:Contributor', 'schema:roleName'), 'D69 (1): DefinedTermOrString as the IG says (as linkRelationship); the schema\'s skos:Concept alternative is a schema correction.')
done(row('cdi:InstanceVariable', 'cdif:uses'), 'D69 (2): 0..1 as the IG says ("the concept"); schema correction.', Max='1', **{'JSON shape': 'scalar'})
done(row('cdi:Statistics', 'cdif:typeOfStatistic'), 'D69 (3): skos:Concept (inline or reference) as the IG says; schema correction.')
done(row('cdi:ValueDomain', 'cdif:displayLabel'), 'D69 (4): String as the DD IG says ("type: string"); D25\'s language tags come from the DS IG for other classes; the class narrows the catalogue type (D63).')
done(row('cdi:DescriptorVariable', 'cdif:hasValuesFrom'), 'D69 (5): key hasValuesFrom kept (IG and 1.1 schema agree); mapped to the DDI-CDI redefinition (Maps to). In Data Structure the inherited takesSubstantiveValuesFrom is excluded on DescriptorVariable.')
done(row('schema:Dataset', 'schema:hasPart'), 'D69 (6): unions:PackagePart. Breaking: a part typed only as another CreativeWork subclass (e.g. schema:SoftwareSourceCode alone) no longer validates; adding schema:CreativeWork to its @type is enough.', **{'Value type': 'unions:PackagePart', 'Embedding': 'n/a'})
done(row('prov:Activity', 'prov:used'), 'D69 (7): unions:EntityOrResourceOrString as the Core schema allows (D01: the IG gives no shape).', **{'Value type': 'unions:EntityOrResourceOrString', 'Embedding': 'n/a'})
done(row('schema:DataDownload', 'cdif:isStructuredBy'), 'D69 (8): optional, with R-DS-01 (at least one distribution item carries it); the field table\'s "Required on conforming DataDownload items" is an IG correction.')
for s in PS:
    if s['Profile'] == 'cdifDataStructure' and s['Class'] == 'schema:DataDownload' and s['Property'] == 'cdif:isStructuredBy' and s['Status'] == 'open':
        s['Status'] = 'decided'; s['Notes'] = 'D69 (8): optional + R-DS-01.'
if not any(s['Profile'] == 'cdifDataStructure' and s['Class'] == 'cdi:DescriptorVariable' and s['Property'] == 'cdif:takesSubstantiveValuesFrom' for s in PS):
    PS.append({c: '' for c in SHEETS['Profile selection'][1]} | {'Profile': 'cdifDataStructure', 'Class': 'cdi:DescriptorVariable', 'Property': 'cdif:takesSubstantiveValuesFrom',
              'Included': 'no', 'Status': 'decided', 'Notes': 'D69 (5): excluded [0..0]; hasValuesFrom carries the descriptor value domain.'})
wr('Classes', C); wr('Properties', P); wr('Unions', U); wr('Profile selection', PS); print('D69 applied')
