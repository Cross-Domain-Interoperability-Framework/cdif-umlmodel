"""D56 (3 Dec): "recommended" (D39, review R-006). Profile selection Requirement = recommended for the properties the 1.1 SHACL
checks with minCount 1 at severity Warning. The generator turns each such row into a warning rule in the profile's RuleInformation.
Run after apply_d55.py. Prints what was set, added or not mapped."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..'))
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
PS, P, C = rd('Profile selection'), rd('Properties'), rd('Classes')
spec = {c['Class']: c['Specializes'] for c in C}
props = {(r['Class'], r['Property']) for r in P if r['Status'] != 'dropped'}
def declared(cls, prop):
    while cls:
        if (cls, prop) in props: return cls
        cls = spec.get(cls, '')
    return None
DD_DS = [('cdif:Identifier', 'schema:propertyID', 'identifier shapes'), ('cdi:InstanceVariable', 'cdif:physicalDataType', 'InstanceVariable shape'),
         ('cdi:RepresentedVariable', 'cdif:name', 'RepresentedVariable shape'), ('cdi:UnitType', 'cdif:name', 'UnitType shape'),
         ('cdif:EnumerationDomain', 'schema:name', 'EnumerationDomain shape'), ('cdi:SentinelValueDomain', 'cdif:displayLabel', 'SentinelValueDomain shape'),
         ('cdi:SubstantiveValueDomain', 'cdif:displayLabel', 'SubstantiveValueDomain shape')]
CAND = {
 'cdifCore': [('schema:Dataset', 'schema:creator', 'creator'), ('schema:Dataset', 'schema:description', 'descriptionProperty'),
              ('schema:Dataset', 'schema:keywords', 'keywords'), ('schema:Person', 'schema:contactPoint', 'maintainerOrProviderContactPointShape'),
              ('prov:Activity', 'prov:used', 'generatedByNode'), ('cdif:CatalogRecord', 'dcterms:conformsTo', 'metadataProfileProperty'),
              ('cdif:Identifier', 'schema:propertyID', 'identifier shapes')],
 'cdifDiscovery': [('cdif:VariableMeasured', 'schema:propertyID', 'variableMeasured shape'), ('cdif:Identifier', 'schema:propertyID', 'identifier shapes')],
 'cdifDataDescription': DD_DS + [('cdif:PhysicalMapping', 'cdif:formatsInstanceVariable', 'physicalMappingShape')],
 'cdifDataStructure': DD_DS,
 'cdifManifest': [('schema:Dataset', 'schema:distribution', 'distribution shape'), ('cdif:PhysicalMapping', 'cdif:formatsInstanceVariable', 'physicalMappingShape'),
                  ('schema:DataDownload', 'cdif:hasPhysicalMapping', 'StructuredDataSet shape'), ('cdif:Identifier', 'schema:propertyID', 'identifier shapes')],
}
ix = {(s['Profile'], s['Class'], s['Property']): s for s in PS}
selected = {(s['Profile'], s['Class']) for s in PS if not s['Property'] and s['Included'] == 'yes'}
note = lambda shape: f'D39/D56: recommended (1.1 SHACL warning, {shape}).'
report = []
for prof, cands in CAND.items():
    for cls, prop, shape in cands:
        s = ix.get((prof, cls, prop))
        if s:
            if s['Requirement'] == 'required': report.append(f'{prof} {cls} {prop}: already required, left'); continue
            if s['Included'] != 'yes': report.append(f'{prof} {cls} {prop}: excluded in the profile, left'); continue
            s['Requirement'] = 'recommended'; s['Min'] = '0'
            s['Notes'] = (s['Notes'] + ' ' if s['Notes'] else '') + note(shape); report.append(f'{prof} {cls} {prop}: set'); continue
        if (prof, cls) not in selected: report.append(f'{prof} {cls} {prop}: NOT MAPPED, class not selected in the profile'); continue
        d = declared(cls, prop)
        if not d: report.append(f'{prof} {cls} {prop}: NOT MAPPED, property not in the workbook'); continue
        u = next(r for r in P if r['Class'] == d and r['Property'] == prop)
        PS.append({'Profile': prof, 'Class': cls, 'Property': prop, 'Included': 'yes', 'Requirement': 'recommended', 'Min': '0',
                   'Max': u['Max'], 'Status': 'decided', 'Notes': note(shape) + ' Row added: not in the IG field table.'})
        report.append(f'{prof} {cls} {prop}: added')
wr('Profile selection', PS)
print('\n'.join(report))
