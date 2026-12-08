"""D60 (5 Dec, review R-015/R-009): Contributor reachable; LanguageTaggedValue attributes; Statistic embedded only. Run after apply_d59.py."""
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
C, P, U, K, PS = rd('Classes'), rd('Properties'), rd('Unions'), rd('Property catalogue'), rd('Profile selection')
# (1) R-015
if not any(c['Class'] == 'unions:AgentOrContributor' for c in C):
    C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': 'unions:AgentOrContributor', 'Kind': 'union', 'Abstract': 'no', 'Source IG': 'cdifCore', 'Status': 'decided',
             'Decision refs': 'D14, D60', 'Resolution': 'D60: values of schema:contributor on Dataset: a person or organization, or a schema:Role (cdif:Contributor) wrapping one (Core IG l.531, l.893-897; Core schema).'})
    U += [{'Union': 'unions:AgentOrContributor', 'Alternative': 'person', 'Alternative type': 'schema:Person', 'Embedding': 'either', 'Status': 'decided', 'Notes': 'D60'},
          {'Union': 'unions:AgentOrContributor', 'Alternative': 'organization', 'Alternative type': 'schema:Organization', 'Embedding': 'either', 'Status': 'decided', 'Notes': 'D60'},
          {'Union': 'unions:AgentOrContributor', 'Alternative': 'contributor', 'Alternative type': 'cdif:Contributor', 'Embedding': 'embedded', 'Status': 'decided', 'Notes': 'D60: a Role node has no @id of its own.'}]
for r in P:
    if r['Class'] == 'schema:Dataset' and r['Property'] == 'schema:contributor':
        r['Value type'] = 'unions:AgentOrContributor'; r['Status'] = 'decided'; ref(r, 'D60')
        add(r, 'Resolution', 'D60: the Role form (cdif:Contributor) added as in the IG and the Core schema; cdif:Contributor was unreachable (review R-015).')
    if r['Class'] == 'cdif:Contributor' and r['Property'] == 'schema:roleName':
        r['Status'] = 'open'
        add(r, 'Issue / divergence', 'IG: string or DefinedTerm (unions:DefinedTermOrString); Core schema: cdifConceptOrTermOrString (also skos:Concept). Which value type?')
for k in K:
    if k['Property'] == 'schema:contributor':
        k['Widest type'] = 'unions:AgentOrContributor'; k['Status'] = 'decided'
        k['Extension rationale'] = ('D60: schema.org Role pattern (http://blog.schema.org/2014/06/introducing-role.html, cited by the Core IG l.897): a Role node between '
                                    'the dataset and the agent carries roleName; also on cdif:Contributor (schema:Role) itself.')
        k['Notes'] = 'D60.'
# (2) R-009 (a) LanguageTaggedValue attributes, keys @value / @language via KeyInformation (D41 (4))
for p, vt, key, txt in [('common:value', 'String', '@value', 'Codelist IG l.110-129, ConceptScheme IG l.134-153: @value Required, string'),
                        ('common:language', 'xsd:language', '@language', 'Codelist IG l.110-129, ConceptScheme IG l.134-153: @language Required, BCP 47 language tag')]:
    if not any(r['Class'] == 'common:LanguageTaggedValue' and r['Property'] == p for r in P):
        P.append({c: '' for c in SHEETS['Properties'][1]} | {'Class': 'common:LanguageTaggedValue', 'Property': p, 'Source': 'defined-here',
                 'Source IG': 'cdifCodelist, cdifConceptScheme', 'Value type': vt, 'Embedding': 'n/a', 'Min': '1', 'Max': '1', 'JSON shape': 'scalar',
                 'Ordered': 'no', 'Range check': 'n/a', 'Status': 'decided', 'Decision refs': 'D25, D41, D46, D60', 'IG text (as found)': txt,
                 'Resolution': f'D60: JSON-LD value object key {key} (KeyInformation in package common, D41 (4)); no RDF property of its own (the pair is the rdf:langString literal, D25).'})
    if not any(k['Property'] == p for k in K):
        K.append({'Property': p, 'Serialized key': key, 'Widest type': vt, 'Min': '1', 'Max': '1', 'Extension rationale': '', 'Status': 'decided', 'Notes': 'D60: JSON-LD keyword.'})
for prof in ('cdifCodelist', 'cdifConceptScheme'):
    for p in ('common:value', 'common:language'):
        if any(s['Profile'] == prof and s['Class'] == 'common:LanguageTaggedValue' for s in PS) and not any(s['Profile'] == prof and s['Class'] == 'common:LanguageTaggedValue' and s['Property'] == p for s in PS):
            PS.append({c: '' for c in SHEETS['Profile selection'][1]} | {'Profile': prof, 'Class': 'common:LanguageTaggedValue', 'Property': p, 'Included': 'yes',
                      'Requirement': 'required', 'Min': '1', 'Max': '1', 'Status': 'decided'})
for c in C:
    if c['Class'] == 'common:LanguageTaggedValue': ref(c, 'D60'); add(c, 'Resolution', 'D60: attributes value and language entered (keys @value, @language).')
    if c['Class'] == 'cdi:Statistic':
        ref(c, 'D60'); c['Identity'] = 'forbidden'
        add(c, 'Resolution', 'D60: data type, embedded only; the DD IG\'s "or object reference" (l.277) is an IG correction (no identity: DD schema value object, DDI-CDI structured data type).')
for r in P:
    if r['Class'] == 'cdi:Statistics' and r['Property'] == 'cdif:statistic':
        ref(r, 'D60'); add(r, 'Resolution', 'D60: embedded only (Statistic is a data type).')
wr('Classes', C); wr('Properties', P); wr('Unions', U); wr('Property catalogue', K); wr('Profile selection', PS); print('D60 applied')
