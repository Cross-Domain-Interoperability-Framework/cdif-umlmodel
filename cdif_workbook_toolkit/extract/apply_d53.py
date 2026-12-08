"""D53 (3 Dec): ranges typed by the abstract DataStructure / DataStructureComponent become explicit unions (review R-002).
Run after apply_d52.py."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..'))
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
def add(r, col, text):
    if text and text not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + text
def ref(r, d='D53'):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d
C, P, U, K, PS = rd('Classes'), rd('Properties'), rd('Unions'), rd('Property catalogue'), rd('Profile selection')
DS, DSC = 'cdif:ConcreteDataStructure', 'cdif:ConcreteDataStructureComponent'
UNIONS = {DS: ['cdi:DimensionalDataStructure', 'cdi:LongDataStructure', 'cdi:WideDataStructure'],
          DSC: ['cdi:AttributeComponent', 'cdi:DimensionComponent', 'cdi:IdentifierComponent', 'cdi:MeasureComponent',
                'cdi:VariableDescriptorComponent', 'cdi:VariableValueComponent']}
for u, alts in UNIONS.items():
    if not any(c['Class'] == u for c in C):
        C.append({'Class': u, 'Kind': 'union', 'Abstract': 'no', 'Source IG': 'cdifDataStructure', 'Status': 'decided',
                  'Decision refs': 'D14, D16, D30, D53',
                  'Resolution': f'D53: the concrete subclasses of the abstract {"cdi:DataStructure" if u == DS else "cdi:DataStructureComponent"} as an explicit union (D16: no implicit substitution).'})
        for a in alts:
            loc = a.split(':')[1]
            U.append({'Union': u, 'Alternative': loc[0].lower() + loc[1:], 'Alternative type': a, 'Embedding': 'either', 'Status': 'decided', 'Notes': 'D53'})
pix = {(r['Class'], r['Property']): r for r in P}
for k, u in [(('cdi:DataStructure', 'cdif:hasDataStructureComponent'), DSC), (('cdi:AttributeComponent', 'cdif:qualifies'), DSC),
             (('schema:DataDownload', 'cdif:isStructuredBy'), DS)]:
    r = pix[k]; r['Value type'] = u; r['Embedding'] = 'n/a'; ref(r)
    r['Resolution'] = r['Resolution'].replace('range is the abstract cdi:DataStructureComponent, expanded to the six concrete components when generated (D16).',
                                              'superseded by D53.')
    add(r, 'Resolution', f'D53 (3 Dec): range {u} (explicit union of the concrete subclasses; embedding per alternative: either).')
    if r['Status'] in ('from IG', 'agreed'): r['Status'] = 'decided'
parent = pix[('cdi:DataStructure', 'cdif:hasDataStructureComponent')]
drop = []
for cls in ('cdi:DimensionalDataStructure', 'cdi:LongDataStructure', 'cdi:WideDataStructure'):
    r = pix[(cls, 'cdif:hasDataStructureComponent')]
    add(parent, 'IG text (as found)', f'| {cls}: {r["IG text (as found)"]}')
    drop.append(id(r))
add(parent, 'Resolution', 'The identical refined rows on Dimensional, Long and Wide are folded in (D52 pattern); the per-structure component kinds '
                          'remain the rules R-DS-02, R-DS-03, R-DS-04.')
P = [r for r in P if id(r) not in drop]
for c in K:
    if c['Property'] == 'cdif:hasDataStructureComponent': c['Widest type'] = DSC
    if c['Property'] == 'cdif:isStructuredBy': c['Widest type'] = DS
    if c['Property'] == 'cdif:qualifies':
        c['Widest type'] = DSC
        c['Notes'] = 'Types differ across classes: cdif:ConcreteDataStructureComponent (AttributeComponent, D53) | cdi:InstanceVariable (InstanceVariable). Open: one catalogue entry for two different relations?'
for s in PS:
    if s['Profile'] == 'cdifDataStructure' and s['Class'] == 'cdi:DataStructure' and s['Property'] == 'cdif:hasDataStructureComponent':
        s['Notes'] = 'D53: range cdif:ConcreteDataStructureComponent; per-structure kinds in R-DS-02..04. Open for R-DS-05.'
wr('Classes', C); wr('Unions', U); wr('Properties', P); wr('Property catalogue', K); wr('Profile selection', PS)
print('D53 applied')
