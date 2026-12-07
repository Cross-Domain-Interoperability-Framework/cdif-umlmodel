"""D57 (5 Dec, review R-023): profile composition by intersection. Run after apply_review_batch1b.py."""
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
PS, PR, P, R = rd('Profile selection'), rd('Profiles'), rd('Properties'), rd('Rules')
for s in PS:
    if s['Profile'] == 'cdifDiscovery' and s['Class'] == 'schema:Dataset' and s['Property'] == 'schema:variableMeasured':
        s['Value type'] = 'cdif:VariableMeasured'; s['Status'] = 'decided'
        s['Notes'] = 'D57 (b): Discovery narrows to the PropertyValue shape (Discovery schema: items typed schema:PropertyValue).'
for p in PR:
    if p['ID'] == 'cdifManifest' and not p['Depends on']:
        p['Depends on'] = 'cdifCore'
for r in P:
    if r['Class'] == 'schema:Dataset' and r['Property'] == 'schema:variableMeasured':
        r['Issue / divergence'] = ('Universe: Discovery\'s PropertyValue shape or Data Description\'s InstanceVariable. The IG gives no Cardinality/Content fields here; '
                                   'cardinality and type from the description text and the JSON Schemas.')
        r['Resolution'] = ('D57: Discovery narrows to cdif:VariableMeasured, Data Description to cdi:InstanceVariable (1..*); composed (Data Structure) the '
                           'intersection is cdi:InstanceVariable with co-type cdif:VariableMeasured, as stated by R-DD-09 (D18).')
        r['Status'] = 'decided'; ref(r, 'D57')
for r in R:
    if r['ID'] == 'R-DD-09':
        ref(r, 'D57')
        if 'D57' not in r['Resolution']: r['Resolution'] += ' D57: follows from the composition by intersection (co-types count); kept as the readable statement.'
wr('Profile selection', PS); wr('Profiles', PR); wr('Properties', P); wr('Rules', R)
print('D57 applied')
