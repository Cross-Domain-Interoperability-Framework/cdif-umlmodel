"""D68 (5 Dec): open rules adopted or dropped. Run after apply_d67.py."""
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
R, P, PS = rd('Rules'), rd('Properties'), rd('Profile selection')
ix = {r['ID']: r for r in R}
for i in ('R-CORE-09', 'R-DD-03', 'R-DD-04', 'R-DD-05', 'R-DD-08', 'R-CS-03'):
    r = ix[i]; r['Status'] = 'decided'; ref(r, 'D68'); add(r, 'Resolution', 'D68: adopted with the 1.1 SHACL severity (a published 1.1 constraint; the regenerated IG documents it).')
if 'R-CL-05' not in ix:
    n = dict(ix['R-CS-03'], ID='R-CL-05', Profile='cdifCodelist', Status='decided', Resolution='D68: as R-CS-03 for Codelist (D61 left it until decided).')
    R.append(n)
r = ix['R-DS-05']; r['Status'] = 'dropped'; ref(r, 'D68'); add(r, 'Resolution', 'D68: dropped; the DS IG requires hasDataStructureComponent 1..* (D01).')
r = ix['R-DS-07']; r['Status'] = 'decided'; r['Severity'] = 'warning'; ref(r, 'D68')
add(r, 'Resolution', 'D68: kept as a warning: the DDI-CDI pattern of long data, not required by a CDIF source.')
r = ix['R-DS-10']; r['Status'] = 'decided'; r['Severity'] = 'warning'; ref(r, 'D68'); add(r, 'Resolution', 'D68: adopted as a warning (follows from D11, refersTo [1]).')
for x in P + PS:
    if x['Class'] == 'cdi:DataStructure' and x['Property'] == 'cdif:hasDataStructureComponent' and x['Status'] == 'open':
        x['Status'] = 'decided'; ref(x, 'D68') if 'Decision refs' in x else None
        if 'Resolution' in x: add(x, 'Resolution', 'D68: 1..* as the DS IG says; R-DS-05 (from the schema) dropped.')
        else: x['Notes'] = 'D68: 1..* (DS IG); R-DS-05 dropped.'
wr('Rules', R); wr('Properties', P); wr('Profile selection', PS); print('D68 applied')
