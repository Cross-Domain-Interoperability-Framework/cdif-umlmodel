"""D58 (5 Dec, review R-011/R-012): co-type supplier and dependency-name prefix rule. Run after apply_d57.py."""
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
C = rd('Classes')
for c in C:
    if c['Class'] == 'cdif:Identifier':
        c['Resolution'] = c['Resolution'].replace('Identifier_rdfType_PropertyValue', 'Identifier_rdfType_SchemaPropertyValue (D58 naming)'); ref(c, 'D58')
    if c['Class'] == 'cdi:InstanceVariable':
        ref(c, 'D58')
        if 'D58' not in c['Resolution']: c['Resolution'] += ' D58: dependency InstanceVariable_coType_CdifVariableMeasured (supplier VariableMeasured, not the type anchor schema:PropertyValue).'
    if c['Class'] == 'cdif:VariableMeasured':
        ref(c, 'D58')
        c['Issue / divergence'] = c['Issue / divergence'].replace('Question: the co-typing supplier and form are open with R-011 (decision round).', '').strip()
        if 'D58' not in c['Resolution']: c['Resolution'] = (c['Resolution'] + ' ' if c['Resolution'] else '') + 'D58: supplier of InstanceVariable_coType_CdifVariableMeasured; carries the Discovery keys and @type schema:PropertyValue (D40).'
        if c['Status'] == 'open' and not c['Issue / divergence'].count('?'): c['Status'] = 'decided'
wr('Classes', C); print('D58 applied')
