"""D66 (5 Dec, review R-031/R-032): numeric bounds; repeatable value form per profile. Run after apply_d65.py."""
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
P, PR = rd('Properties'), rd('Profiles')
B = {('schema:GeoCoordinates', 'schema:latitude'): ('-90', '90', 'Discovery IG l.106, Discovery schema, SHACL'),
     ('schema:GeoCoordinates', 'schema:longitude'): ('-180', '180', 'Discovery IG l.112, Discovery schema, SHACL'),
     ('cdif:PhysicalMapping', 'cdif:index'): ('0', '', 'DD IG l.315-316 (minimum: 0)')}
for r in P:
    k = (r['Class'], r['Property'])
    if k in B:
        r['Min value'], r['Max value'], src = B[k]; ref(r, 'D66')
        r['Resolution'] = (r['Resolution'] + ' ' if r['Resolution'] else '') + f'D66: bounds {r["Min value"]}..{r["Max value"] or "*"} ({src}).'
for p in PR:
    p['Repeatable value form'] = 'single-or-array' if p['ID'] in ('cdifCodelist', 'cdifConceptScheme') else (p.get('Repeatable value form') or 'array')
wr('Properties', P); wr('Profiles', PR); print('D66 applied')
