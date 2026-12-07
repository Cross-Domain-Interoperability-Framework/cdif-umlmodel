"""D61 (5 Dec, review R-019 a/b/d, R-020): Codelist and Concept Scheme. Run after apply_d60.py."""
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
P, PS, R = rd('Properties'), rd('Profile selection'), rd('Rules')
rix = {r['ID']: r for r in R}
# (5) R-CS-04 violation; scheme rule
r = rix['R-CS-04']; r['Severity'] = 'violation'; ref(r, 'D61')
add(r, 'Resolution', 'D61: severity violation (1.1 SHACL prefLabelUniqueLangShape has no sh:severity; IGs: enforced by sh:uniqueLang).')
def newrule(rid, base, **kv):
    if rid in rix: return
    n = {c: '' for c in SHEETS['Rules'][1]} | {k: v for k, v in base.items() if k in SHEETS['Rules'][1]} | kv
    n['ID'] = rid; n['Check'] = ''; R.append(n); rix[rid] = n
newrule('R-CS-05', rix['R-CS-04'], **{'Applies to': 'skos:ConceptScheme', 'Status': 'decided', 'Decision refs': 'D25, D22, D61',
        'Description': 'At most one prefLabel per language on the concept scheme (Concept Scheme IG l.96).', 'Resolution': 'D61.'})
# (1) K2: Codelist's own rules
newrule('R-CL-01', rix['R-CS-01'], Profile='cdifCodelist', Status='decided', **{'Decision refs': 'D22, D61',
        'Description': 'A codelist needs a licence or conditions of access (Codelist IG l.92-104; schema anyOf required license | conditionsOfAccess).', 'Resolution': 'D61: Codelist stands alone (K2).'})
newrule('R-CL-02', rix['R-CS-02'], Profile='cdifCodelist', Status='decided', **{'Decision refs': 'D22, D61',
        'Description': 'broader and narrower are both written out and agree (Codelist IG introduction: if hierarchical, both relations must be asserted).', 'Resolution': 'D61.'})
newrule('R-CL-03', rix['R-CS-04'], Profile='cdifCodelist', **{'Applies to': 'skos:Concept', 'Status': 'decided', 'Decision refs': 'D25, D22, D61',
        'Description': 'At most one prefLabel per language on a concept (Codelist IG).', 'Resolution': 'D61.'})
newrule('R-CL-04', rix['R-CS-04'], Profile='cdifCodelist', **{'Applies to': 'skos:ConceptScheme', 'Status': 'decided', 'Decision refs': 'D25, D22, D61',
        'Description': 'At most one prefLabel per language on the codelist (Codelist IG l.72).', 'Resolution': 'D61.'})
rix['R-CS-01']['Description'] = 'A concept scheme needs a licence or conditions of access.'; ref(rix['R-CS-01'], 'D61')
add(rix['R-CS-01'], 'Resolution', 'D61: Codelist has its own rule R-CL-01 (it does not depend on Concept Scheme).')
def sel(prof, cls, p): return next(s for s in PS if s['Profile'] == prof and s['Class'] == cls and s['Property'] == p)
# (2) drop prefLabel narrowing in Codelist
s = sel('cdifCodelist', 'skos:Concept', 'skos:prefLabel'); s['Value type'] = ''; s['Status'] = 'decided'
s['Notes'] = 'D61: no narrowing to plain strings (Codelist IG l.249-253 allows language-tagged labels; the string-only 1.1 schema is a schema correction).'
# (3) Codelist concept notation, definition
s = sel('cdifCodelist', 'skos:Concept', 'skos:notation'); s.update(Requirement='required', Min='1', Max='1', Status='decided')
s['Notes'] = 'D61: required, one code per concept (Codelist IG l.8, l.316; DS IG l.935-945; Codelist schema). IG correction: the field table says Optional.'
s = sel('cdifCodelist', 'skos:Concept', 'skos:definition'); s.update(Requirement='optional', Min='0', Status='decided')
s['Notes'] = 'D61: optional (DS IG, Codelist schema). IG correction: the field table says Required.'
# (4) Concept Scheme: scheme definition required
s = sel('cdifConceptScheme', 'skos:ConceptScheme', 'skos:definition'); s.update(Requirement='required', Min='1', Status='decided')
s['Notes'] = 'D61: required (Concept Scheme IG l.43-49 and the schema). IG correction: the field table says Optional.'
# (6) not real divergences; Properties texts
for r in P:
    if r['Class'] in ('skos:Concept', 'skos:ConceptScheme') and r['Property'] in ('skos:prefLabel', 'skos:definition', 'skos:notation'):
        ref(r, 'D61')
        if r['Class'] == 'skos:Concept' and r['Property'] == 'skos:definition' and r['Min'] != '0':
            r['Min'] = '0'; add(r, 'Resolution', 'D61: Universe min 0 (loosest across profiles); Concept Scheme requires it in Profile selection.')
        if r['Property'] in ('skos:prefLabel', 'skos:definition'):
            r['Issue / divergence'] = ('Comparison noted "schema 1..1, IG 1..*/0..*": the schemas accept a string, a language-tagged value or an array of language-tagged values, i.e. '
                                       'several values (one per language); not a real divergence.')
            r['Status'] = 'agreed'
        else:
            r['Status'] = 'decided'
            r['Issue / divergence'] = 'Universe 0..* (SKOS); Codelist narrows to required 1..1 (D61).'
        add(r, 'Resolution', 'D61: profile requirements in Profile selection (Codelist concept notation 1..1, definition optional; Concept Scheme scheme definition required).')
wr('Properties', P); wr('Profile selection', PS); wr('Rules', R); print('D61 applied')
