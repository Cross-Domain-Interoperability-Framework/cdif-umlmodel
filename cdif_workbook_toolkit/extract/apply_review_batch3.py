"""Review batch 3 (5 Dec): open Properties rows settled by the D01 rule - the IG text wins over the JSON Schema; where the IG says
nothing on the point, the schema is taken; where the IG contradicts itself, the reading shared by the other sources wins.
Real questions stay open. Run after apply_review_batch2.py. Writes reports/review_batch3_changes.md."""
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
P, PS = rd('Properties'), rd('Profile selection'); LOG = []
IG = 'D01: the IG cardinality stands; the schema is corrected on regeneration.'
NOTSCHEMA = 'D01: the IG lists the property; the schema is corrected on regeneration (property added).'
SILENT = 'D01: the IG gives no cardinality; taken from the schema.'
# (class, property): (status, resolution, {column changes})
FIX = {
 ('schema:Dataset', 'schema:license'): ('decided', IG, {}),
 ('schema:Dataset', 'schema:distribution'): ('decided', 'D01: the IG contradicts itself (field table 0..1, l.549 "multiple distributions from different providers"); l.549 and both schemas: 0..*. IG correction of the field table.', {'Max': '*', 'JSON shape': 'array'}),
 ('schema:Dataset', 'schema:subjectOf'): ('decided', IG + ' (Manifest schema 0..1.)', {}),
 ('schema:WebAPI', 'schema:termsOfService'): ('decided', IG, {}),
 ('cdif:CatalogRecord', 'schema:description'): ('decided', NOTSCHEMA, {}),
 ('schema:LinkRole', 'schema:linkRelationship'): ('decided', IG, {}),
 ('schema:LinkRole', 'schema:target'): ('decided', IG, {}),
 ('spdx:Checksum', 'spdx:algorithm'): ('decided', IG, {}),
 ('spdx:Checksum', 'spdx:checksumValue'): ('decided', IG, {}),
 ('schema:GeoShape', 'schema:box'): ('decided', 'D01: IG "Required if no line": 0..1 with rule R-DISC-02 (box or line); the schema\'s 1..1 is one branch of that choice.', {}),
 ('schema:GeoShape', 'schema:line'): ('decided', 'D01: IG "Required if no box": 0..1 with rule R-DISC-02.', {}),
 ('schema:QuantitativeValue', 'schema:value'): ('decided', IG + ' (Manifest IG: "(required)".)', {}),
 ('schema:MediaObject', 'schema:encodingFormat'): ('decided', IG + ' (Manifest schema 1..*; the IG does not require it.)', {}),
 ('cdif:LocatorMapping', 'cdif:locator'): ('decided', SILENT + ' A locator mapping without a locator says nothing.', {'Min': '1'}),
 ('cdif:TextMapping', 'cdif:displayLabel'): ('decided', SILENT, {'Max': '*', 'JSON shape': 'array'}),
 ('cdi:Statistics', 'cdif:statistic'): ('decided', SILENT + ' A bundle without a statistic says nothing.', {'Min': '1'}),
 ('cdi:CategoryStatistics', 'cdif:for'): ('decided', SILENT + ' Value type stays skos:Concept as the IG says ("inline CDIF Concept"); the schema\'s cdi:Category is a schema correction.', {'Min': '1'}),
 ('cdi:StatisticsCollection', 'cdif:hasStatistics'): ('decided', SILENT, {'Min': '1'}),
 ('cdi:RepresentedVariable', 'cdif:takesSubstantiveValuesFrom'): ('decided', 'D52: 0..1 (DD schema; DDI-CDI); the earlier "IG 0..*" note was read from the description text.', {}),
 ('cdi:RepresentedVariable', 'cdif:measures'): ('decided', 'D01 exception: the IG names RepresentedVariable, but DDI-CDI (ConceptualVariable_measures_UnitType) and the schema have UnitType; IG correction.', {}),
 ('cdif:Identifier', 'schema:propertyID'): ('decided', 'D62: unions:ResourceOrString; the catalogue widest type is derived (D63).', {}),
 ('schema:DefinedTerm', 'schema:identifier'): ('decided', 'Core IG: string.uri or PropertyValue = unions:IdentifierOrURI; the catalogue widest type is derived (D63).', {}),
 ('cdif:VariableMeasured', 'schema:propertyID'): ('agreed', 'Core IG table and schema agree (string | @id | DefinedTerm).', {}),
 ('cdif:VariableMeasured', 'schema:url'): ('agreed', 'Core IG table and schema agree (URI | LabeledLink).', {}),
 ('schema:Place', 'schema:name'): ('decided', 'No IG text for Place; the Discovery schema also allows a DefinedTerm, which would extend schema:name beyond Text (D24) without a reason; the alternative is dropped (schema correction): a gazetteer term goes to additionalType or identifier.', {}),
 ('cdif:Key', 'cdif:isComposedOf'): ('decided', 'D02 follow-up (1): same form as PrimaryKey (ordered @list of references); the DD IG\'s cdi:value positions and the schema\'s ComponentPosition wrapper are corrected.', {}),
}
for r in P:
    k = (r['Class'], r['Property'])
    if r['Status'] != 'open': continue
    if k in FIX:
        st, res, ch = FIX[k]
        for c, v in ch.items():
            LOG.append((f'{k[0]} {k[1]}', f'{c}: {r[c]!r} -> {v!r}')); r[c] = v
            if c in ('Min', 'Max'):
                for s in PS:
                    if s['Class'] == k[0] and s['Property'] == k[1] and s[c] and c == 'Max' and s[c] != '*' and v == '*': pass
        r['Status'] = st; r['Resolution'] = (r['Resolution'] + ' ' if r['Resolution'] else '') + 'Batch 3: ' + res; ref(r, 'D01')
        LOG.append((f'{k[0]} {k[1]}', f'open -> {st}: {res}'))
    elif r['Class'] in ('skos:Concept', 'skos:ConceptScheme'):
        res = NOTSCHEMA if 'not in the JSON Schema' in r['Issue / divergence'] and 'has 0..1' not in r['Issue / divergence'] else IG
        r['Status'] = 'decided'; r['Resolution'] = (r['Resolution'] + ' ' if r['Resolution'] else '') + 'Batch 3: ' + res; ref(r, 'D01')
        LOG.append((f'{k[0]} {k[1]}', f'open -> decided: {res}'))
# Profile selection rows must stay within the Universe after the changes (min raised): keep their own values, report
for s in PS:
    for (c, p), (st, res, ch) in FIX.items():
        if s['Class'] == c and s['Property'] == p and 'Min' in ch and s['Min'] and int(s['Min']) < int(ch['Min']):
            LOG.append((f'PS {s["Profile"]} {c} {p}', f'Min {s["Min"]!r} -> {ch["Min"]!r}')); s['Min'] = ch['Min']
            if s['Requirement'] in ('optional', ''): s['Requirement'] = 'required'
for s in PS:   # inherited: CategoryStatistics.statistic comes from Statistics.statistic (D17)
    if s['Class'] == 'cdi:CategoryStatistics' and s['Property'] == 'cdif:statistic' and s['Min'] == '0':
        LOG.append((f'PS {s["Profile"]} cdi:CategoryStatistics cdif:statistic', "Min '0' -> '1' (inherits Statistics.statistic 1..*)")); s['Min'] = '1'; s['Requirement'] = 'required'
wr('Properties', P); wr('Profile selection', PS)
with open(os.path.join(ROOT, 'reports', 'review_batch3_changes.md'), 'w', encoding='utf-8') as fh:
    fh.write('# Review batch 3: open rows settled by D01 (5 Dec 2026)\n\nGenerated by extract/apply_review_batch3.py.\n\n| Row | Change |\n|---|---|\n')
    for a, b in LOG: fh.write(f'| {a} | {b.replace("|", "\\|")} |\n')
print(len(LOG), 'changes;', sum(1 for r in P if r['Status'] == 'open'), 'Properties rows still open')

# ---- Property catalogue: entries kept open only for 'types differ' (settled by D63) or a missing D24 rationale (drafted here)
K = rd('Property catalogue'); LOG2 = []
RAT = {
 'schema:dateModified': 'Concept schemes are described with the same schema.org metadata as datasets (Codelist and Concept Scheme IGs; D24 lists schema.org properties on skos:ConceptScheme).',
 'schema:creator': 'Concept schemes are described with the same schema.org metadata as datasets (Codelist and Concept Scheme IGs; D24).',
 'schema:license': 'A licence may be given as text (name or SPDX identifier), an IRI or a labelled link (Core IG); concept schemes carry licences like datasets (D24).',
 'schema:publishingPrinciples': 'Core IG: a free-text statement is allowed besides a link.',
 'schema:documentation': 'Core IG: a free-text statement is allowed besides a link.',
 'schema:termsOfService': 'Core IG: LabeledLink gives a label together with the URL.',
 'schema:inDefinedTermSet': 'Core IG: the term set may be named by a string.',
 'schema:linkRelationship': 'Controlled relation types (e.g. IANA link relations) as DefinedTerm (D24).',
 'schema:variableMeasured': 'Data Description describes variables as DDI-CDI InstanceVariables, co-typed with the PropertyValue shape when composed with Discovery (D18, D57, D58).',
 'schema:measurementTechnique': 'Controlled-vocabulary entries as DefinedTerm or SKOS concept (cdifConceptOrTerm, used throughout the IGs).',
 'schema:unitCode': 'Controlled-vocabulary entries as DefinedTerm or SKOS concept (cdifConceptOrTerm, used throughout the IGs).',
 'schema:propertyID': 'Controlled-vocabulary entries as DefinedTerm or SKOS concept (cdifConceptOrTerm); URI values as IRI references (D62).',
 'schema:temporalCoverage': 'Geologic and other non-calendar time as OWL-Time intervals and instants (D05, D46).',
 'schema:url': 'Core IG table: a URL or a labelled link (LabeledLink) for VariableMeasured.',
 'schema:alternateName': 'Discovery schema: place names may be gazetteer terms (DefinedTerm).',
}
for k in K:
    if k['Status'] != 'open': continue
    if k['Property'] in RAT and not k['Extension rationale']:
        k['Extension rationale'] = 'D24 (drafted 5 Dec, to confirm): ' + RAT[k['Property']]; LOG2.append((k['Property'], 'rationale drafted: ' + RAT[k['Property']]))
    if k['Notes'].startswith('Types differ across classes') or 'same key has two meanings' in k['Notes'] or k['Property'] in RAT or k['Extension rationale']:
        k['Status'] = 'decided'
        if k['Notes'].startswith('Types differ') or 'two meanings' in k['Notes']: k['Notes'] = 'D63: widest type derived from the class rows; one key with different targets per class is allowed.'
        LOG2.append((k['Property'], 'open -> decided'))
wr('Property catalogue', K)
with open(os.path.join(ROOT, 'reports', 'review_batch3_changes.md'), 'a', encoding='utf-8') as fh:
    fh.write('\n## Property catalogue\n\nExtension rationales marked "drafted 5 Dec, to confirm" are my wording of the reason the IGs give; please check them.\n\n| Property | Change |\n|---|---|\n')
    for a, b in LOG2: fh.write(f'| {a} | {b} |\n')
print(len(LOG2), 'catalogue changes')
