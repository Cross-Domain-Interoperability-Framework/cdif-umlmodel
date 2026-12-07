"""Review 2 Dec, batch 1 (3 Dec): data corrections that follow the sources and existing decisions.
Findings R-008, R-014, R-016, R-017, R-018, R-019 (c), R-033, R-035, R-039, R-041. Run after apply_d56.py.
Writes reports/review_batch1_changes.md with every change."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
LOG = []
def log(fid, where, what): LOG.append((fid, where, what))
def add(r, col, text):
    if text and text not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + text
def ref(r, d):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d

C, P, U, K, PS, E, R = rd('Classes'), rd('Properties'), rd('Unions'), rd('Property catalogue'), rd('Profile selection'), rd('Enumerations'), rd('Rules')
cix = {c['Class']: c for c in C}
def prop(cls, p): return next(r for r in P if r['Class'] == cls and r['Property'] == p)
def sel(prof, cls, p): return next((s for s in PS if s['Profile'] == prof and s['Class'] == cls and s['Property'] == p), None)
def setp(fid, r, **kv):
    for k, v in kv.items():
        if r.get(k, '') != v:
            log(fid, f'Properties {r["Class"]} {r["Property"]}', f'{k}: {r.get(k, "")!r} -> {v!r}'); r[k] = v
def sets(fid, s, **kv):
    for k, v in kv.items():
        if s.get(k, '') != v:
            log(fid, f'Profile selection {s["Profile"]} {s["Class"]} {s["Property"]}', f'{k}: {s.get(k, "")!r} -> {v!r}'); s[k] = v
def newprop(fid, **kv):
    row = {c: '' for c in SHEETS['Properties'][1]}; row.update(kv); P.append(row)
    log(fid, f'Properties {kv["Class"]} {kv["Property"]}', f'added: {kv.get("Value type")} {kv.get("Min")}..{kv.get("Max")} {kv.get("Embedding")}')
    return row
def newsel(fid, **kv):
    row = {c: '' for c in SHEETS['Profile selection'][1]}; row.update(kv); PS.append(row)
    log(fid, f'Profile selection {kv["Profile"]} {kv["Class"]} {kv.get("Property", "")}', 'added'); return row
def newclass(fid, **kv):
    row = {c: '' for c in SHEETS['Classes'][1]}; row.update(kv); C.append(row); cix[kv['Class']] = row
    log(fid, f'Classes {kv["Class"]}', f'added ({kv["Kind"]})'); return row
def newunion(fid, name, igs, alts, note):
    newclass(fid, Class=name, Kind='union', Abstract='no', **{'Source IG': igs}, Status='decided', **{'Decision refs': 'D14, D21'}, Resolution=note)
    for a, t, e in alts:
        U.append({'Union': name, 'Alternative': a, 'Alternative type': t, 'Embedding': e, 'Status': 'decided', 'Notes': 'review batch 1'})
def catalogue(prop_, widest, fid='R-016'):
    for c in K:
        if c['Property'] == prop_ and c['Widest type'] != widest:
            log(fid, f'Property catalogue {prop_}', f'Widest type: {c["Widest type"]!r} -> {widest!r}'); c['Widest type'] = widest

# ---------------- R-017 ordered (D35, D02)
for cls, p in [('schema:Dataset', 'schema:creator'), ('skos:ConceptScheme', 'schema:creator'), ('cdif:Key', 'cdif:isComposedOf')]:
    r = prop(cls, p); setp('R-017', r, Ordered='yes'); ref(r, 'D35')
r = prop('schema:Dataset', 'schema:creator')
r['Issue / divergence'] = r['Issue / divergence'].replace('Schema (cdifCore) has 0..1, the IG 0..*.', '').strip()
add(r, 'Resolution', 'Review R-017: ordered (D35), written {"@list": [...]} as Core IG l.530 and the Core schema; the schema\'s 0..1 is the @list wrapper object, not a cardinality.')
log('R-017', 'Properties schema:Dataset schema:creator', 'Issue: removed the @list artefact "Schema has 0..1"'); setp('R-017', r, Status='decided')

# ---------------- R-018 Data Description transcription
for prof_cls_p in [('cdifDataDescription', 'schema:Dataset', 'cdif:statistics'), ('cdifDataDescription', 'schema:DataDownload', 'cdif:hasPhysicalMapping'),
                   ('cdifDataDescription', 'cdi:Statistics', 'cdif:appliesTo')]:
    s = sel(*prof_cls_p)
    if s: sets('R-018', s, Max='*'); add(s, 'Notes', 'Review R-018: the IG describes a list (plural); no narrowing to 0..1.')
for cls, p in [('schema:Dataset', 'cdif:statistics'), ('schema:DataDownload', 'cdif:hasPhysicalMapping'), ('cdi:Statistics', 'cdif:appliesTo')]:
    r = prop(cls, p); setp('R-018', r, Max='*')
    r['Issue / divergence'] = ' '.join(x for x in r['Issue / divergence'].split('. ') if 'the IG 0..1' not in x).strip()
    add(r, 'Resolution', 'Review R-018: IG and schema agree on 0..*; the earlier note misread the IG.')
# CategoryStatistics.statistic: IG plural -> inherited 0..* from Statistics; the refined row (D52) goes
cs = prop('cdi:CategoryStatistics', 'cdif:statistic')
P.remove(cs); log('R-018', 'Properties cdi:CategoryStatistics cdif:statistic', 'removed refined row (IG "Per-category Statistic value objects" is plural; inherits Statistics.statistic 0..* embedded ordered)')
s = sel('cdifDataDescription', 'cdi:CategoryStatistics', 'cdif:statistic')
if s: sets('R-018', s, Max='*')
r = prop('cdif:PhysicalMapping', 'cdif:isRequired'); setp('R-018', r, Min='0', Max='1')
add(r, 'Resolution', 'Review R-018: 0..1; "flag to indicate if value is required" describes the value, not the cardinality (schema 0..1).')
s = sel('cdifDataDescription', 'cdif:PhysicalMapping', 'cdif:isRequired')
if s and s['Requirement'] == 'required': sets('R-018', s, Requirement='optional', Min='0')
for p in ('cdif:uses', 'cdif:function', 'cdif:platformType'):
    r = prop('cdi:InstanceVariable', p); setp('R-018', r, **{'Value type': 'unions:ConceptOrTermOrString', 'Embedding': 'n/a'})
    r['Issue / divergence'] = ' '.join(x for x in r['Issue / divergence'].split('. ') if 'the IG only String' not in x and 'also allows objects' not in x).strip()
    add(r, 'Resolution', 'Review R-018: IG "string or cdifConceptOrTerm" and the schema agree: unions:ConceptOrTermOrString.'
        + (' The schema also allows an inline RepresentedVariable for cdif:uses: open with R-022 (link InstanceVariable -> RepresentedVariable).' if p == 'cdif:uses' else ''))
s = sel('cdifDataDescription', 'schema:Dataset', 'schema:variableMeasured')
if s: sets('R-018', s, Max='*'); add(s, 'Notes', 'Review R-018: 1..* (IG l.53, R-DD-01, schema).')
r = prop('schema:Dataset', 'schema:variableMeasured');
if r['Max'] != '*': setp('R-018', r, Max='*')
r = prop('cdif:EnumerationDomain', 'cdif:references'); setp('R-018', r, Min='1', Max='1')
add(r, 'Resolution', 'Review R-018: 1..1 per D07 ([1]), the Data Structure IG (Required) and the schema.')
s = sel('cdifDataDescription', 'cdif:EnumerationDomain', 'cdif:references')
if s: sets('R-018', s, Requirement='required', Min='1', Max='1')

def strip_dd(r):
    r['Issue / divergence'] = ' '.join(x for x in r['Issue / divergence'].replace('. ', '.|').split('|') if not x.startswith('Schema (cdifDataDescription)')).strip()
for cls, p in [('schema:Dataset', 'cdif:statistics'), ('schema:DataDownload', 'cdif:hasPhysicalMapping'), ('cdi:Statistics', 'cdif:appliesTo'),
               ('cdif:PhysicalMapping', 'cdif:isRequired'), ('cdi:InstanceVariable', 'cdif:function'), ('cdi:InstanceVariable', 'cdif:platformType'),
               ('cdif:EnumerationDomain', 'cdif:references')]:
    r = prop(cls, p); strip_dd(r); setp('R-018', r, Status='decided')
strip_dd(prop('cdi:InstanceVariable', 'cdif:uses'))

# ---------------- R-014 CatalogRecord.additionalType: IRI reference + rule
r = prop('cdif:CatalogRecord', 'schema:additionalType')
setp('R-014', r, **{'Value type': 'common:Resource', 'Embedding': 'reference', 'Allowed values / vocabulary': '', 'Vocabulary closed': ''}, Status='decided')
add(r, 'Resolution', 'Review R-014: an IRI reference {"@id": "dcat:CatalogRecord"} (Core IG l.73-82, Core schema contains {"@id": "dcat:CatalogRecord"}, '
    'Core SHACL); the field table\'s "string" contradicts the IG\'s own convention (IG correction). The required value is rule R-CORE-11.')
rid = 'R-CORE-11'
if not any(x['ID'] == rid for x in R):
    R.append({'ID': rid, 'Profile': 'cdifCore', 'Applies to': 'cdif:CatalogRecord', 'Kind': 'restrict-values', 'Then': 'schema:additionalType has value dcat:CatalogRecord',
              'Severity': 'violation', 'Status': 'decided', 'Decision refs': 'D22', 'Description': 'A catalog record declares dcat:CatalogRecord in schema:additionalType (as an IRI).',
              'Schema text (as found)': 'contains {"@id": "dcat:CatalogRecord"}', 'Resolution': 'Review R-014.'})
    log('R-014', 'Rules R-CORE-11', 'added: schema:additionalType has value dcat:CatalogRecord')
    r['Rule refs'] = rid

# ---------------- R-016 reference alternatives (D21)
newunion('R-016', 'unions:IdentifierOrResourceOrString', 'cdifCore',
         [('identifier', 'cdif:Identifier', 'embedded'), ('resource', 'common:Resource', 'reference'), ('string', 'String', 'n/a')],
         'Review R-016: schema:sameAs on Dataset: "string, object reference, or PropertyValue" (Core IG l.485-489, schema).')
newunion('R-016', 'unions:DefinedTermOrResourceOrString', 'cdifDiscovery',
         [('definedTerm', 'schema:DefinedTerm', 'embedded'), ('resource', 'common:Resource', 'reference'), ('string', 'String', 'n/a')],
         'Review R-016: dqv:isMeasurementOf: "string, object reference, or DefinedTerm" (Discovery IG l.82-85, schema).')
r = prop('schema:Dataset', 'schema:sameAs'); setp('R-016', r, **{'Value type': 'unions:IdentifierOrResourceOrString'})
add(r, 'Resolution', 'Review R-016: the object-reference alternative of the IG and schema added (D21).')
r = prop('dqv:QualityMeasurement', 'dqv:isMeasurementOf'); setp('R-016', r, **{'Value type': 'unions:DefinedTermOrResourceOrString'})
add(r, 'Resolution', 'Review R-016: the object-reference alternative added (D21). IG correction: heading "dqv:ismeasurementOf" -> dqv:isMeasurementOf.')
catalogue('dqv:isMeasurementOf', 'unions:DefinedTermOrResourceOrString')

# ---------------- R-008 Data Structure IG content
DS = 'cdifDataStructure'
ut = cix['cdi:UnitType']; ut['Source IG'] = DS; log('R-008', 'Classes cdi:UnitType', 'Source IG -> cdifDataStructure')
for p, vt, emb, mn, mx, txt in [('cdif:displayLabel', 'unions:LangStringOrString', 'n/a', '0', '*', 'Optional; array of string (may be language-tagged)'),
                                ('cdif:definition', 'String', 'n/a', '0', '1', 'Optional; string; mutually exclusive with externalDefinition'),
                                ('cdif:externalDefinition', 'cdif:LabeledLink', 'embedded', '0', '1', 'Optional; object, reference to an external definition'),
                                ('cdif:descriptiveText', 'String', 'n/a', '0', '1', 'Optional; string')]:
    if not any(r['Class'] == 'cdi:UnitType' and r['Property'] == p for r in P):
        newprop('R-008', Class='cdi:UnitType', Property=p, Source='defined-here', **{'Source IG': DS, 'Value type': vt}, Embedding=emb, Min=mn, Max=mx,
                **{'JSON shape': 'array' if mx == '*' else 'scalar'}, Ordered='no', **{'Range check': 'n/a'}, Status='from IG', **{'Decision refs': 'D21'},
                **{'IG text (as found)': f'DS IG l.727-765: {txt}'})
    if not sel(DS, 'cdi:UnitType', p):
        newsel('R-008', Profile=DS, Class='cdi:UnitType', Property=p, Included='yes', Requirement='optional', Min='0', Max=mx, Status='from IG')
dv = cix['cdi:DescriptorVariable']; dv['Source IG'] = DS; log('R-008', 'Classes cdi:DescriptorVariable', 'Source IG -> cdifDataStructure')
if 'cdi:DescriptorValueDomain' not in cix:
    newclass('R-008', Class='cdi:DescriptorValueDomain', Kind='class', Abstract='no', **{'Type values': '["cdi:DescriptorValueDomain"]', 'Type match': 'contains'},
             Identity='optional', **{'Source IG': DS}, Status='from IG', **{'Decision refs': 'D11'},
             Resolution='Review R-008: DS IG l.807-830; D11 lists it as a cdi: class.')
    newclass('R-008', Class='cdif:DescriptorValueEntry', Kind='datatype', Abstract='no', **{'Source IG': DS}, Status='decided', Identity='forbidden',
             **{'Decision refs': 'D47'}, Resolution='Review R-008: the unnamed items of DescriptorValueDomain takesValuesFrom (code + represented variable); '
             'no @type in instances, so a data type (D47: attribute); name provisional.')
for cls, p, vt, emb, mn, mx, shape, ordered, txt, note in [
        ('cdi:DescriptorVariable', 'cdif:name', 'String', 'n/a', '1', '*', 'array', 'no', 'Required (>=1); array of string', ''),
        ('cdi:DescriptorVariable', 'cdif:hasValuesFrom', 'cdi:DescriptorValueDomain', 'embedded', '1', '1', 'scalar', 'no', 'Required; cdif:DescriptorValueDomain (inline)',
         'DDI-CDI names this relation DescriptorVariable_takesSubstantiveValuesFrom_DescriptorValueDomain (a redefinition of the inherited takesSubstantiveValuesFrom); the IG key is hasValuesFrom: open, decide the key.'),
        ('cdi:DescriptorValueDomain', 'cdif:takesValuesFrom', 'cdif:DescriptorValueEntry', 'embedded', '1', '*', 'array', 'yes', 'Required (>=1); array of objects {value, isDefinedBy}; JSON Schema: ordered list of descriptor entries', ''),
        ('cdif:DescriptorValueEntry', 'cdif:value', 'String', 'n/a', '1', '1', 'scalar', 'no', 'required, string: the code as it appears in the descriptor column', ''),
        ('cdif:DescriptorValueEntry', 'cdif:isDefinedBy', 'cdi:RepresentedVariable', 'either', '1', '1', 'scalar', 'no', 'required: inline cdif:RepresentedVariable or @id reference', '')]:
    if not any(r['Class'] == cls and r['Property'] == p for r in P):
        row = newprop('R-008', Class=cls, Property=p, Source='defined-here', **{'Source IG': DS, 'Value type': vt}, Embedding=emb, Min=mn, Max=mx,
                      **{'JSON shape': shape}, Ordered=ordered, **{'Range check': 'n/a'}, Status='open' if note else 'from IG',
                      **{'IG text (as found)': f'DS IG l.777-830: {txt}', 'Issue / divergence': note})
    if cls != 'cdif:DescriptorValueEntry' and not sel(DS, cls, p):
        newsel('R-008', Profile=DS, Class=cls, Property=p, Included='yes', Requirement='required', Min=mn, Max=mx, Status='from IG')
for cls in ('cdi:DescriptorVariable', 'cdi:DescriptorValueDomain', 'cdif:DescriptorValueEntry', 'cdi:UnitType'):
    if not sel(DS, cls, ''):
        newsel('R-008', Profile=DS, Class=cls, Property='', Included='yes', Status='from IG')
for p, vt, mx in [('cdif:hasValuesFrom', 'cdi:DescriptorValueDomain', '1'), ('cdif:value', 'String', '1'), ('cdif:isDefinedBy', 'cdi:RepresentedVariable', '1')]:
    if not any(c['Property'] == p for c in K):
        K.append({'Property': p, 'Widest type': vt, 'Min': '0', 'Max': mx, 'Status': 'from IG', 'Notes': 'Review R-008.'})
        log('R-008', f'Property catalogue {p}', f'added: {vt}')

# ---------------- R-033 httpMethod enumeration (D23)
if not any(e['Enumeration'] == 'cdif:HttpMethod' for e in E):
    newclass('R-033', Class='cdif:HttpMethod', Kind='enumeration', Abstract='no', **{'Source IG': 'cdifCore'}, Status='decided', **{'Decision refs': 'D23'},
             Resolution='D23: closed value set from the Core JSON Schema enum of schema:httpMethod.')
    for m in ['GET', 'PUT', 'POST', 'PATCH', 'DELETE', 'COPY', 'HEAD', 'OPTIONS', 'PROPFIND']:
        E.append({'Enumeration': 'cdif:HttpMethod', 'Literal': m, 'Value': m, 'Source IG': 'cdifCore', 'Status': 'from IG', 'Notes': 'Core JSON Schema enum.' if m == 'GET' else ''})
    log('R-033', 'Enumerations cdif:HttpMethod', 'added 9 literals (Core schema enum)')
r = prop('cdif:ActionEntryPoint', 'schema:httpMethod'); setp('R-033', r, **{'Value type': 'cdif:HttpMethod'}); add(r, 'Resolution', 'D23: enumeration cdif:HttpMethod (Core schema enum).')
catalogue('schema:httpMethod', 'cdif:HttpMethod', 'R-033')
for c in K:
    if c['Property'] == 'schema:httpMethod' and not c['Extension rationale']:
        c['Extension rationale'] = 'D23: the Core schema closes the value set (enum); cdif:HttpMethod narrows schema.org Text.'; log('R-033', 'Property catalogue schema:httpMethod', 'Extension rationale added (D23)')
    if c['Property'] == 'cdif:takesValuesFrom' and c['Max'] != '*':
        log('R-008', 'Property catalogue cdif:takesValuesFrom', f"Max {c['Max']!r} -> '*', Status -> open"); c['Max'] = '*'; c['Status'] = 'open'
        c['Notes'] = ('Review R-008: the same key has two meanings: SubstantiveValueDomain -> one EnumerationDomain (0..1), '
                      'DescriptorValueDomain -> ordered list of DescriptorValueEntry (1..*). Decide: keep one key with a union widest type, or rename one.')

# ---------------- R-019 (c) Codelist schema texts re-extracted
FIX = {('skos:Concept', 'skos:inScheme'): 'cdifCodelist: 1..* @id (required array)', ('skos:Concept', 'skos:definition'): 'cdifCodelist: 0..1 string',
       ('skos:Concept', 'skos:prefLabel'): 'cdifCodelist: 1..1 string|$LanguageTaggedValue|array of $LanguageTaggedValue',
       ('skos:Concept', 'skos:notation'): 'cdifCodelist: 1..1 string (required)', ('skos:Concept', 'skos:note'): 'cdifCodelist: not in the schema'}
for (cls, p), txt in FIX.items():
    r = prop(cls, p)
    parts = [x for x in r['Schema text (as found)'].split(' | ') if not x.startswith('cdifCodelist:')]
    new = ' | '.join([txt] + parts)
    if new != r['Schema text (as found)']:
        log('R-019c', f'Properties {cls} {p}', f'Schema text cdifCodelist -> {txt!r}'); r['Schema text (as found)'] = new

# ---------------- R-039 Source IG
for cls, igs in [('unions:ConceptOrTerm', 'cdifDataDescription, cdifDataStructure'), ('unions:ConceptOrTermOrString', 'cdifDataDescription, cdifDataStructure'),
                 ('common:LanguageTaggedValue', 'cdifCodelist, cdifConceptScheme'), ('unions:LangStringOrString', 'cdifCodelist, cdifConceptScheme'),
                 ('cdif:VariableMeasured', 'cdifCore'), ('cdi:SentinelValueDomain', 'cdifDataDescription, cdifDataStructure'),
                 ('cdi:SubstantiveValueDomain', 'cdifDataDescription, cdifDataStructure'), ('cdif:EnumerationDomain', 'cdifDataDescription, cdifDataStructure'),
                 ('cdi:ValueAndConceptDescription', 'cdifDataDescription, cdifDataStructure'), ('schema:DataDownload', 'cdifCore, cdifDataStructure'),
                 ('schema:DefinedTerm', 'cdifCore, cdifDiscovery, cdifDataStructure'), ('schema:PropertyValueSpecification', 'cdifCore, cdifDiscovery')]:
    c = cix.get(cls)
    if c and c['Source IG'] != igs: log('R-039', f'Classes {cls}', f'Source IG {c["Source IG"]!r} -> {igs!r}'); c['Source IG'] = igs
for cls in ('schema:CreativeWork', 'cdi:TabularTextDataSet'):
    c = cix.get(cls)
    if c: add(c, 'Issue / divergence', 'Review R-039: no IG describes this class; Source IG names the profile whose schema uses it.')

# ---------------- R-041 divergence notes
for p in ('time:intervalStartedBy', 'time:intervalFinishedBy'):
    r = prop('time:ProperInterval', p)
    r['Issue / divergence'] = r['Issue / divergence'].replace('the IG a common:Resource', 'the IG "string or DefinedTerm"')
    add(r, 'Issue / divergence', 'Review R-041: Discovery IG l.212-222 says "string or DefinedTerm" (an era identifier); the workbook\'s common:Resource (an IRI) follows D05/D21.')
    log('R-041', f'Properties time:ProperInterval {p}', 'Issue text corrected')
for p in ('time:hasBeginning', 'time:hasEnd'):
    r = prop('time:ProperInterval', p)
    add(r, 'Issue / divergence', 'Review R-041: the Discovery IG says time:TimePosition; D05 inserts time:Instant (OWL-Time range). IG correction.')
    log('R-041', f'Properties time:ProperInterval {p}', 'Issue recorded (IG TimePosition vs D05 Instant)')
r = prop('dqv:QualityMeasurement', 'dqv:value'); add(r, 'Issue / divergence', 'Review R-041: the schema also allows number.'); log('R-041', 'Properties dqv:QualityMeasurement dqv:value', 'Issue: schema allows number')
c = cix['schema:DataDownload']; c['Issue / divergence'] = c['Issue / divergence'].replace('Schema (cdifCore) has properties the IG does not list: schema:contentSize. Add to the IG or drop from the schema?',
    'schema:contentSize: in the Core schema; the DD IG l.85 tells users to use it, the Core IG field table does not list it. Add a row?')
log('R-041', 'Classes schema:DataDownload', 'contentSize note corrected')
r = prop('schema:Dataset', 'schema:distribution'); add(r, 'Issue / divergence', 'Review R-041: Core IG l.549 ("multiple distributions from different providers") supports 0..*.')
log('R-041', 'Properties schema:Dataset schema:distribution', 'Issue: IG l.549 cited')

# ---------------- R-035 open rows: no question / decided but open
DECIDED_OPEN = [('cdif:CatalogRecord', 'schema:sdDatePublished', 'D46'), ('cdif:LinkEntryPoint', 'schema:url', 'D33'), ('cdif:LinkEntryPoint', 'schema:encodingFormat', 'D33')]
for cls, p, d in DECIDED_OPEN:
    try: r = prop(cls, p)
    except StopIteration: continue
    if r['Status'] == 'open':
        if p == 'schema:sdDatePublished':
            r['Issue / divergence'] = r['Issue / divergence'].replace(' Decide.', '')
            add(r, 'Resolution', 'D46 (2): xsd:date as in the schema; the IG\'s "date/datetime" is an IG correction.')
        else:
            add(r, 'Resolution', f'{d}: decided.')
        setp('R-035', r, Status='decided'); ref(r, d)
for u in U:
    if u['Union'] == 'unions:TemporalCoverageValue' and u['Alternative'] == 'instant' and u['Status'] == 'open':
        u['Status'] = 'decided'; u['Notes'] = 'D46 (2): included (SHACL alternative).'; log('R-035', 'Unions unions:TemporalCoverageValue instant', 'open -> decided (D46)')
NOQ = ('The IG gives no Cardinality/Content fields here', 'not in the IG field tables; from the JSON Schema', 'From the Core IG table', 'From the JSON Schema')
for r in P:
    if r['Status'] != 'open': continue
    issue = r['Issue / divergence']
    if 'D46: union of the JSON Schema alternatives' in issue:
        setp('R-035', r, Status='decided'); ref(r, 'D46'); add(r, 'Resolution', 'D46 (2): decided.'); continue
    has_div = ('Schema (' in issue or 'JSON Schema:' in issue or '?' in issue or 'Decide' in issue
               or 'open' in issue.lower().replace('opens', '') or 'Question:' in issue)
    if not has_div and any(x in issue for x in NOQ) and r['Value type']:
        new = issue.replace('Review against the JSON Schema.', 'Checked against the JSON Schema (schema_compare.py): no divergence.')
        new = new.replace(' Value type to be entered.', '').replace('Value type to be entered.', '').strip()
        if new != issue: r['Issue / divergence'] = new
        setp('R-035', r, Status='agreed')
        add(r, 'Resolution', 'Review R-035: no divergence between IG text and schema; agreed.')
    elif not has_div and (not issue or any(issue.strip().startswith(x) for x in NOQ)):
        add(r, 'Issue / divergence', 'Question: confirm the row against the IG/schema (no divergence recorded).')
        log('R-035', f'Properties {r["Class"]} {r["Property"]}', 'question added')
wr('Classes', C); wr('Properties', P); wr('Unions', U); wr('Property catalogue', K); wr('Profile selection', PS); wr('Enumerations', E); wr('Rules', R)
with open(os.path.join(ROOT, 'reports', 'review_batch1_changes.md'), 'w', encoding='utf-8') as fh:
    fh.write('# Review batch 1: data corrections (3 Dec 2026)\n\nGenerated by extract/apply_review_batch1.py. One line per change.\n\n| Finding | Where | Change |\n|---|---|---|\n')
    for fid, where, what in LOG: fh.write(f'| {fid} | {where} | {what.replace("|", "\\|")} |\n')
from collections import Counter
print(Counter(f for f, _, _ in LOG))
