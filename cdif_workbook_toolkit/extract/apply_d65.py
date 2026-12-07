"""D65 (5 Dec, review R-028/R-029/R-030): PackageInformation columns, type anchors, several profile roots. Run after apply_d64.py."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
C, PR, NS = rd('Classes'), rd('Profiles'), rd('Namespaces')
have = {c['Class'] for c in C}
for cls, users in [('schema:PropertyValue', 'cdif:Identifier, cdif:VariableMeasured'), ('schema:Role', 'cdif:Contributor'), ('schema:EntryPoint', 'cdif:ActionEntryPoint, cdif:LinkEntryPoint')]:
    if cls not in have:
        C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': cls, 'Kind': 'class', 'Abstract': 'no', 'Type values': f'["{cls}"]', 'Type match': 'contains',
                 'Identity': 'optional', 'Source IG': 'cdifCore', 'Status': 'decided', 'Decision refs': 'D40, D65',
                 'Resolution': f'D65: type anchor (D40): supplies the @type of {users}; no properties, no shape, $def or page of its own.'})
for p in PR:
    if p['ID'] == 'cdifDataStructure' and ',' not in p['Profile root']:
        p['Profile root'] = 'schema:Dataset, cdi:WideDataStructure, cdi:LongDataStructure, cdi:DimensionalDataStructure'
wr('Classes', C); wr('Profiles', PR); wr('Namespaces', NS); print('D65 applied')
