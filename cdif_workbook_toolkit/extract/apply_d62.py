"""D62 (5 Dec, review R-022/R-021): InstanceVariable -> RepresentedVariable link; R-CORE-10 split, IRI-reference alternatives. Run after apply_d61.py."""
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
def add(r, col, text):
    if text not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + text
C, P, K, PS, R = rd('Classes'), rd('Properties'), rd('Property catalogue'), rd('Profile selection'), rd('Rules')
def prop(c, p): return next(r for r in P if r['Class'] == c and r['Property'] == p)
# ---- R-022, V1
if not any(r['Class'] == 'cdi:InstanceVariable' and r['Property'] == 'cdif:isDefinedByRepresentedVariable' for r in P):
    P.append({c: '' for c in SHEETS['Properties'][1]} | {'Class': 'cdi:InstanceVariable', 'Property': 'cdif:isDefinedByRepresentedVariable', 'Source': 'defined-here',
             'Source IG': 'cdifDataDescription', 'Value type': 'cdi:RepresentedVariable', 'Embedding': 'either', 'Min': '0', 'Max': '1', 'JSON shape': 'scalar',
             'Ordered': 'no', 'Range check': 'n/a', 'Rule refs': 'R-DD-02', 'Status': 'decided', 'Decision refs': 'D03, D62',
             'IG text (as found)': 'DD IG l.109 (under cdif:uses): references the RepresentedVariable that supplies the represented-variable-level properties, which are then NOT duplicated',
             'Schema text (as found)': 'cdifDataDescription: schema-only property cdif:isDefinedBy_RepresentedVariable (1.1 key)',
             'Issue / divergence': 'DD IG puts this link on cdif:uses; the DD schema has a separate key. No DDI-CDI association (InstanceVariable specializes RepresentedVariable there): CDIF extension, no Maps to.',
             'Resolution': 'D62 (V1): one property per meaning; same key as on the structure components (D03, D41); IG correction of l.109.'})
    PS.append({c: '' for c in SHEETS['Profile selection'][1]} | {'Profile': 'cdifDataDescription', 'Class': 'cdi:InstanceVariable', 'Property': 'cdif:isDefinedByRepresentedVariable',
              'Included': 'yes', 'Requirement': 'optional', 'Min': '0', 'Max': '1', 'Status': 'decided'})
r = prop('cdi:InstanceVariable', 'cdif:uses'); ref(r, 'D62')
r['Issue / divergence'] = 'IG l.109: also the link to the RepresentedVariable (moved to cdif:isDefinedByRepresentedVariable, D62). Max: IG "the concept" (0..1), schema 0..*. Which maximum?'
r['Resolution'] = 'Review R-018: unions:ConceptOrTermOrString (IG and schema agree). D62: concept link only; the schema\'s inline RepresentedVariable alternative is dropped (schema correction).'
for k in K:
    if k['Property'] == 'cdif:uses' and k['Widest type'] == 'String': k['Widest type'] = 'unions:ConceptOrTermOrString'; k['Notes'] = 'D62.'
for c in C:
    if c['Class'] == 'cdi:InstanceVariable':
        c['Resolution'] = c['Resolution'].replace(' Open here: cdif:isDefinedByRepresentedVariable beside cdif:uses (D03).', ' D62: cdif:isDefinedByRepresentedVariable entered (link to the RepresentedVariable); cdif:uses is the concept link.')
        ref(c, 'D62')
for x in R:
    if x['ID'] == 'R-DD-02':
        x['Status'] = 'decided'; ref(x, 'D62'); add(x, 'Resolution', 'D62: triggers on cdif:isDefinedByRepresentedVariable, now a row on InstanceVariable.')
# ---- R-021 (1) types allow an IRI reference
r = prop('cdif:Identifier', 'schema:propertyID'); r['Value type'] = 'unions:ResourceOrString'; r['Embedding'] = 'n/a'; ref(r, 'D62')
add(r, 'Resolution', 'D62: a URI/CURIE value is written {"@id": ...} (Core IG l.73-82, R-CORE-10a), so the reference alternative is needed.')
for cls in ('schema:Dataset', 'schema:Organization', 'schema:Place'):
    r = prop(cls, 'schema:additionalType'); r['Value type'] = 'unions:DefinedTermOrResourceOrString'; ref(r, 'D62')
    if r['Status'] == 'open' and cls == 'schema:Place': r['Status'] = 'decided'
    add(r, 'Resolution', 'D62: reference alternative added (Core IG l.73-82: URI/CURIE values as {"@id"}; the schema allows @id), R-CORE-10.')
for k in K:
    if k['Property'] == 'schema:additionalType':
        k['Widest type'] = 'unions:DefinedTermOrResourceOrString'; k['Notes'] = 'D62: covers common:Resource (CatalogRecord) and the DefinedTerm/string forms.'
# ---- R-021 (2) split R-CORE-10
base = next((x for x in R if x['ID'] == 'R-CORE-10'), None)
if base:
    R.remove(base)
    pat = '^[A-Za-z][A-Za-z0-9+.-]*:\\S+$'
    for suf, cls, p in [('a', 'cdif:Identifier', 'schema:propertyID'), ('b', 'cdif:VariableMeasured', 'schema:propertyID'), ('c', 'schema:Dataset', 'schema:additionalType'),
                        ('d', 'schema:Organization', 'schema:additionalType'), ('e', 'schema:Place', 'schema:additionalType')]:
        R.append({c: '' for c in SHEETS['Rules'][1]} | {'ID': f'R-CORE-10{suf}', 'Profile': 'cdifDiscovery' if cls in ('cdif:VariableMeasured', 'schema:Place') else 'cdifCore',
                 'Applies to': cls, 'Kind': 'consistency', 'Then': f'every value of {p} where (is a literal) not (matches pattern "{pat}")',
                 'Severity': 'violation', 'Status': 'decided', 'Decision refs': 'D22, D62',
                 'Description': f'A URI- or CURIE-like value of {p} is written as {{"@id": ...}}, not as a string (Core IG l.73-82).',
                 'Issue / divergence': 'The Core IG names two SHACL shapes (PropertyIDUriShouldBeIRIShape, AdditionalTypeUriShouldBeIRIShape) at sh:Violation; neither is in the 1.1 SHACL files.',
                 'Resolution': 'D62: R-CORE-10 split per owning class and property; severity violation as the IG states; new grammar construct "is a literal".'})
for r in P:
    if r['Rule refs'] and 'R-CORE-10' in r['Rule refs'] and not any(f'R-CORE-10{s}' in r['Rule refs'] for s in 'abcde'):
        r['Rule refs'] = r['Rule refs'].replace('R-CORE-10', '')
wr('Classes', C); wr('Properties', P); wr('Property catalogue', K); wr('Profile selection', PS); wr('Rules', R); print('D62 applied')
