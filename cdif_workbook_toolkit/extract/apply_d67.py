"""D67 (5 Dec): cdif:semantic and hasIntendedDataType string alternative = URI; concept/term inline or reference kept. Run after apply_review_batch3.py."""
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
if not any(c['Class'] == 'unions:ConceptOrTermOrURI' for c in C):
    C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': 'unions:ConceptOrTermOrURI', 'Kind': 'union', 'Abstract': 'no', 'Source IG': 'cdifDataStructure',
             'Status': 'decided', 'Decision refs': 'D14, D67', 'Resolution': 'D67: DS IG "string IRI or cdifConceptOrTerm".'})
    U += [{'Union': 'unions:ConceptOrTermOrURI', 'Alternative': 'conceptOrTerm', 'Alternative type': 'unions:ConceptOrTerm', 'Embedding': 'n/a', 'Status': 'decided', 'Notes': 'D67; nested union (U7).'},
          {'Union': 'unions:ConceptOrTermOrURI', 'Alternative': 'uri', 'Alternative type': 'xsd:anyURI', 'Embedding': 'n/a', 'Status': 'decided', 'Notes': 'D67'}]
INL = 'D67 (2): a concept or term may be inline or a reference (the DS IG\'s "@id reference" only is an IG correction): the row is shared with InstanceVariable in Data Description, whose IG and schema allow inline, and a profile cannot narrow inline vs reference.'
for r in P:
    k = (r['Class'], r['Property'])
    if r['Property'] == 'cdif:semantic':
        r['Value type'] = 'unions:ConceptOrTermOrURI'; r['Status'] = 'decided'; ref(r, 'D67')
        add(r, 'Resolution', 'D67 (1): the string alternative is a URI as the DS IG says ("string IRI"); the schema\'s any-string is a schema correction.')
    elif k == ('cdi:RepresentedVariable', 'cdif:hasIntendedDataType'):
        r['Value type'] = 'unions:ConceptOrTermOrURI'; r['Status'] = 'decided'; ref(r, 'D67'); add(r, 'Resolution', 'D67 (1): string alternative a URI (DS IG "string IRI"). ' + INL)
    elif k in (('cdi:RepresentedVariable', 'cdif:describedUnitOfMeasure'), ('cdi:RepresentedVariable', 'cdif:unitOfMeasureKind')):
        r['Status'] = 'decided'; ref(r, 'D67'); add(r, 'Resolution', 'D67: free string kept (DS IG "string"). ' + INL)
for s in PS:
    if s['Profile'] == 'cdifDataStructure' and s['Status'] == 'open' and s['Property'] in ('cdif:semantic', 'cdif:hasIntendedDataType', 'cdif:describedUnitOfMeasure', 'cdif:unitOfMeasureKind', 'cdif:measures'):
        s['Status'] = 'decided'; s['Notes'] = 'D67.' if s['Property'] != 'cdif:measures' else 'Batch 3: UnitType (DDI-CDI, schema); IG correction.'
for u in U:
    if u['Union'] == 'unions:ConceptOrTermOrString' and u['Alternative'] == 'string' and u['Status'] == 'open':
        u['Status'] = 'decided'; u['Notes'] = 'D67: a free string (Data Description); where an IG asks for an IRI string, unions:ConceptOrTermOrURI is used.'
wr('Classes', C); wr('Properties', P); wr('Unions', U); wr('Profile selection', PS); print('D67 applied')
