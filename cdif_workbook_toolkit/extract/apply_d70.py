"""D70 (5 Dec): the seven open classes; cdif:Key merged into cdif:PrimaryKey (K1). Run after apply_d69.py, before catalogue_widest.py."""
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
C, P, U, K, PS, R = rd('Classes'), rd('Properties'), rd('Unions'), rd('Property catalogue'), rd('Profile selection'), rd('Rules')
cix = {c['Class']: c for c in C}
def cls_done(c, txt):
    x = cix[c]; x['Status'] = 'decided'; ref(x, 'D70'); add(x, 'Resolution', txt)
def newprop(**kv):
    if not any(r['Class'] == kv['Class'] and r['Property'] == kv['Property'] for r in P):
        P.append({c: '' for c in SHEETS['Properties'][1]} | {'Source': 'defined-here', 'Ordered': 'no', 'Range check': 'n/a', 'Status': 'decided', 'Decision refs': 'D70',
                 'JSON shape': 'array' if kv.get('Max') == '*' else 'scalar', 'Embedding': kv.pop('Embedding', 'n/a')} | kv)
    if not any(k['Property'] == kv['Property'] for k in K):
        K.append({'Property': kv['Property'], 'Widest type': kv['Value type'], 'Min': '0', 'Max': kv['Max'], 'Status': 'decided', 'Notes': 'D70.'})
def newsel(prof, c, p, req='optional', mn='0', mx='1'):
    if not any(s['Profile'] == prof and s['Class'] == c and s['Property'] == p for s in PS):
        PS.append({x: '' for x in SHEETS['Profile selection'][1]} | {'Profile': prof, 'Class': c, 'Property': p, 'Included': 'yes', 'Requirement': req, 'Min': mn, 'Max': mx, 'Status': 'decided', 'Notes': 'D70.'})
# (1) DataDownload
newprop(Class='schema:DataDownload', Property='schema:contentSize', **{'Source IG': 'cdifCore', 'Value type': 'String'}, Min='0', Max='1',
        **{'IG text (as found)': 'DD IG l.85: use schema:contentSize (a string) on the distribution', 'Schema text (as found)': 'cdifCore: 0..1 string',
           'Resolution': 'D70: in the Core schema and recommended by the DD IG; added to the Core profile.'})
newsel('cdifCore', 'schema:DataDownload', 'schema:contentSize')
newprop(Class='schema:DataDownload', Property='cdif:characterSet', **{'Source IG': 'cdifDataDescription', 'Value type': 'String', 'Maps to': 'cdi:PhysicalDataSet-characterSet', '1.1 key': 'cdi:characterSet'},
        Min='0', Max='1', **{'IG text (as found)': 'DD IG l.85: distribution-level characterization (e.g. character set)', 'Schema text (as found)': 'cdifDataDescription: 0..1 string (cdi:characterSet)',
           'Resolution': 'D70: from the DD schema; key cdif: per D29, mapped to DDI-CDI PhysicalDataSet characterSet.'})
newsel('cdifDataDescription', 'schema:DataDownload', 'cdif:characterSet')
cls_done('schema:DataDownload', 'D70 (1): schema:contentSize (Core) and cdif:characterSet (DD) added; cdi:fingerprint of the DD schema dropped (spdx:checksum covers it; schema correction).')
# (2), (3), (7)
cls_done('cdi:InstanceVariable', 'D70 (2): the schema-only properties come with the co-type cdif:VariableMeasured (D58); isDefinedByRepresentedVariable added by D62; nothing to add.')
cls_done('schema:Place', 'D70 (3): documented from the schema; the regenerated Discovery IG gets a Place table from the model (D43 (12)).')
cls_done('schema:CreativeWork', 'D70 (7): an alternative of unions:PackagePart (D69) and the @type of LabeledLink; no IG text needed, docs from the schema.org Source definition.')
# (4) K1: merge cdif:Key into cdif:PrimaryKey
C = [c for c in C if c['Class'] != 'cdif:Key']
P = [r for r in P if r['Class'] != 'cdif:Key']
for r in P:
    if r['Class'] == 'schema:Dataset' and r['Property'] == 'cdif:hasPrimaryKey':
        r['Value type'] = 'cdif:PrimaryKey'; ref(r, 'D70'); add(r, 'Resolution', 'D70 (4): cdif:Key merged into cdif:PrimaryKey; members InstanceVariables by rule R-DD-10. Converter: @type cdif:Key -> cdif:PrimaryKey.')
    if r['Class'] in ('cdif:PrimaryKey', 'cdif:ForeignKey') and r['Property'] == 'cdif:isComposedOf':
        r['Value type'] = 'unions:RepresentedOrInstanceVariableRef'; r['Embedding'] = 'n/a'; ref(r, 'D70')
        add(r, 'Resolution', 'D70 (4): unions:RepresentedOrInstanceVariableRef (both alternatives @id references only, D02; same variables as D03); the member type per owner is a path rule (R-DD-10 dataset keys: InstanceVariable; R-DS-11 structure keys: RepresentedVariable), since a per-profile narrowing would give an empty intersection in Data Structure (D57).')
pk = cix['cdif:PrimaryKey']; ref(pk, 'D70'); pk['Source IG'] = 'cdifDataStructure, cdifDataDescription'
add(pk, 'Resolution', 'D70 (4): also the dataset-level key of Data Description (formerly cdif:Key; DD IG l.69: "a profile of the canonical DDI-CDI PrimaryKey"). Converter: @type cdif:Key -> cdif:PrimaryKey.')
for s in PS:
    if s['Class'] == 'cdif:Key':
        s['Class'] = 'cdif:PrimaryKey'; s['Status'] = 'decided'; s['Notes'] = 'D70 (4): was cdif:Key.'
if not any(u['Union'] == 'unions:RepresentedOrInstanceVariableRef' for u in U):
    C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': 'unions:RepresentedOrInstanceVariableRef', 'Kind': 'union', 'Abstract': 'no', 'Source IG': 'cdifDataStructure, cdifDataDescription',
             'Status': 'decided', 'Decision refs': 'D14, D02, D70', 'Resolution': 'D70 (4): key members, references only (D02).'})
    U += [{'Union': 'unions:RepresentedOrInstanceVariableRef', 'Alternative': 'representedVariable', 'Alternative type': 'cdi:RepresentedVariable', 'Embedding': 'reference', 'Status': 'decided', 'Notes': 'D70'},
          {'Union': 'unions:RepresentedOrInstanceVariableRef', 'Alternative': 'instanceVariable', 'Alternative type': 'cdi:InstanceVariable', 'Embedding': 'reference', 'Status': 'decided', 'Notes': 'D70'}]
U = [u for u in U if u['Union'] != 'unions:KeyOrPrimaryKey']; C = [c for c in C if c['Class'] != 'unions:KeyOrPrimaryKey']
def newrule(rid, prof, applies, then, desc):
    if not any(x['ID'] == rid for x in R):
        R.append({c: '' for c in SHEETS['Rules'][1]} | {'ID': rid, 'Profile': prof, 'Applies to': applies, 'Kind': 'consistency', 'Then': then, 'Severity': 'violation',
                 'Status': 'decided', 'Decision refs': 'D22, D70', 'Description': desc, 'Resolution': 'D70 (4).'})
newrule('R-DD-10', 'cdifDataDescription', 'schema:Dataset', 'every value of cdif:hasPrimaryKey/cdif:isComposedOf where (@type contains cdi:InstanceVariable)',
        'The members of a dataset-level primary key are instance variables (DD IG l.69).')
newrule('R-DS-11', 'cdifDataStructure', 'cdi:DataStructure', 'every value of cdif:hasPrimaryKey/cdif:isComposedOf where (@type contains cdi:RepresentedVariable) and every value of cdif:hasForeignKey/cdif:isComposedOf where (@type contains cdi:RepresentedVariable)',
        'The members of a structure\'s primary and foreign keys are represented variables (DS IG).')
# (5) TabularTextDataSet stays open (D32)
x = cix['cdi:TabularTextDataSet']; add(x, 'Issue / divergence', 'D70: stays open until D32 is settled with the CDIF authors.')
# (6) ConceptScheme
newprop(Class='skos:ConceptScheme', Property='schema:subjectOf', **{'Source IG': 'cdifConceptScheme, cdifCodelist', 'Value type': 'cdif:CatalogRecord', 'Embedding': 'either'}, Min='0', Max='1',
        **{'Schema text (as found)': 'cdifConceptScheme, cdifCodelist: catalog record declaring conformance', 'Resolution': 'D70 (6): from the schemas (D01: the IG says nothing); carries the profile conformance (conformsTo).'})
newprop(Class='skos:ConceptScheme', Property='schema:version', **{'Source IG': 'cdifConceptScheme', 'Value type': 'unions:StringOrDecimal'}, Min='0', Max='1',
        **{'Schema text (as found)': 'cdifConceptScheme: 0..1 string|number', 'Resolution': 'D70 (6): from the schema (string or number).'})
newprop(Class='skos:ConceptScheme', Property='skos:notation', **{'Source IG': 'cdifConceptScheme', 'Value type': 'String'}, Min='0', Max='*',
        **{'Schema text (as found)': 'cdifConceptScheme: 0..* string', 'Resolution': 'D70 (6): from the schema; SKOS allows a notation on a scheme.'})
for prof in ('cdifConceptScheme', 'cdifCodelist'): newsel(prof, 'skos:ConceptScheme', 'schema:subjectOf')
newsel('cdifConceptScheme', 'skos:ConceptScheme', 'schema:version'); newsel('cdifConceptScheme', 'skos:ConceptScheme', 'skos:notation', mx='*')
for k in K:
    if k['Property'] == 'schema:version' and not k['Extension rationale']:
        k['Extension rationale'] = 'D70: schema.org range Number or Text; xsd:decimal is the Number form (D46).'
cls_done('skos:ConceptScheme', 'D70 (6): subjectOf, version and notation added from the schemas.')
wr('Classes', C); wr('Properties', P); wr('Unions', U); wr('Property catalogue', K); wr('Profile selection', PS); wr('Rules', R); print('D70 applied')
