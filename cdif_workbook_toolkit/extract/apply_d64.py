"""D64 (5 Dec, review R-026/R-027): the 13 schema.org action types; Place geo/hasGeometry 0..1. Run after apply_d63.py, before catalogue_widest.py."""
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
C, P, U, PS = rd('Classes'), rd('Properties'), rd('Unions'), rd('Profile selection')
SUBS = {'AssessAction': 'Action', 'ConsumeAction': 'Action', 'ControlAction': 'Action', 'CreateAction': 'Action', 'DeleteAction': 'UpdateAction',
        'FindAction': 'Action', 'InteractAction': 'Action', 'MoveAction': 'Action', 'PlayAction': 'Action', 'SearchAction': 'Action',
        'TransferAction': 'Action', 'UpdateAction': 'Action'}
have = {c['Class'] for c in C}
act = next(c for c in C if c['Class'] == 'schema:Action'); ref(act, 'D64'); act['Status'] = 'decided'
act['Resolution'] = ('D64: the Core IG (l.437), SHACL and schema accept 13 action types; the 12 others are classes specializing their schema.org parent, '
                     'sharing Action\'s properties (D17); potentialAction is typed unions:AnyAction.')
for n, parent in SUBS.items():
    cls = 'schema:' + n
    if cls not in have:
        C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': cls, 'Kind': 'class', 'Abstract': 'no', 'Specializes': 'schema:' + parent, 'Type values': f'["{cls}"]',
                 'Type match': 'contains', 'Identity': act['Identity'], 'Source IG': 'cdifCore', 'Status': 'decided', 'Decision refs': 'D17, D64',
                 'Resolution': 'D64: accepted action type (Core IG l.437); no properties of its own.'})
if not any(c['Class'] == 'unions:AnyAction' for c in C):
    C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': 'unions:AnyAction', 'Kind': 'union', 'Abstract': 'no', 'Source IG': 'cdifCore', 'Status': 'decided',
             'Decision refs': 'D14, D16, D64', 'Resolution': 'D64: the 13 action types accepted at potentialAction (no implicit substitution, D16).'})
    for n in ['Action'] + sorted(SUBS):
        U.append({'Union': 'unions:AnyAction', 'Alternative': n[0].lower() + n[1:], 'Alternative type': 'schema:' + n, 'Embedding': 'either', 'Status': 'decided', 'Notes': 'D64'})
for r in P:
    if r['Property'] == 'schema:potentialAction' and r['Value type'] == 'schema:Action':
        r['Value type'] = 'unions:AnyAction'; r['Embedding'] = 'n/a'; ref(r, 'D64'); r['Status'] = 'decided'
        r['Resolution'] = (r['Resolution'] + ' ' if r['Resolution'] else '') + 'D64: one of the 13 action types (Core IG l.437).'
    if r['Class'] == 'schema:Place' and r['Property'] in ('schema:geo', 'geosparql:hasGeometry'):
        r['Max'] = '1'; r['JSON shape'] = 'scalar'; r['Status'] = 'decided'; ref(r, 'D64')
        r['Issue / divergence'] = 'Not in the IG field tables (no Place table); from the Discovery JSON Schema (a single object). The earlier note "IG 0..*" was wrong.'
        r['Resolution'] = 'D64: 0..1 as in the Discovery schema.'
for s in PS:
    if s['Class'] == 'schema:Place' and s['Property'] in ('schema:geo', 'geosparql:hasGeometry'): s['Max'] = '1'
# D12 flat profiles: each profile class redefines for itself, so the Core rows of Action are repeated for the subclasses
base = [s for s in PS if s['Profile'] == 'cdifCore' and s['Class'] == 'schema:Action']
for n in SUBS:
    cls = 'schema:' + n
    if not any(s['Profile'] == 'cdifCore' and s['Class'] == cls for s in PS):
        for s in base:
            PS.append(dict(s, Class=cls, Status='decided', Notes='D64: as schema:Action (D12: each profile class redefines for itself).'))
wr('Classes', C); wr('Properties', P); wr('Unions', U); wr('Profile selection', PS); print('D64 applied')
