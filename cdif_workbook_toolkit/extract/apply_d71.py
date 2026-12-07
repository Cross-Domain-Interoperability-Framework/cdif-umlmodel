"""D71 (5 Dec, review notes R-042..R-045). Run after apply_d70.py, before catalogue_widest.py."""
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
P, K, PAT = rd('Properties'), rd('Property catalogue'), rd('Patterns')
# R-042: hex digest pattern; rationales for the extensions beyond the pinned vocabularies
if not any(p['Pattern'] == 'patterns:HexBinary' for p in PAT):
    PAT.append({'Pattern': 'patterns:HexBinary', 'Base type': 'String', 'Regex': '^([0-9A-Fa-f]{2})*$', 'Source IG': 'cdifCore', 'Status': 'decided',
                'Notes': 'D71: lexical space of xsd:hexBinary (range of spdx:checksumValue), written as a plain string (D46 R2).'})
for r in P:
    if r['Property'] == 'spdx:checksumValue':
        r['Value type'] = 'patterns:HexBinary'; ref(r, 'D71'); add(r, 'Resolution', 'D71: patterns:HexBinary (SPDX range xsd:hexBinary).')
RAT = {
 'prov:wasGeneratedBy': 'The described dataset is a prov:Entity in the PROV sense; CDIF types it schema:Dataset only.',
 'prov:wasDerivedFrom': 'The described dataset is a prov:Entity in the PROV sense; the source may be named by a string or a labelled link (Core IG).',
 'spdx:checksum': 'A distribution or media object is a file in SPDX\'s sense.',
 'spdx:algorithm': '1.1 instances name the algorithm by a string (e.g. SHA256), not by SPDX\'s checksumAlgorithm individuals.',
 'spdx:checksumValue': 'The digest is written as a plain string constrained to xsd:hexBinary\'s lexical space by patterns:HexBinary (D46 R2).',
 'dqv:isMeasurementOf': 'The metric may be named by a DefinedTerm or a string (Discovery IG) as well as an IRI.',
 'dqv:value': 'Categorical quality results as DefinedTerm (Discovery IG).',
 'prov:used': 'The Core schema allows a string naming the input.',
 'geosparql:hasGeometry': 'schema:Place plays GeoSPARQL\'s Feature role (a place that has a geometry).',
}
for k in K:
    if k['Property'] in RAT:
        k['Extension rationale'] = 'D71: ' + RAT[k['Property']]
        if k['Status'] == 'open': k['Status'] = 'decided'
# R-043: D04 follow-up on ForeignKey references closed
for r in P:
    if r['Class'] == 'cdif:ForeignKey' and r['Property'] == 'cdif:references':
        ref(r, 'D71'); add(r, 'Resolution', 'D71: D04 follow-up closed: PrimaryKey keeps an optional @id; a key referenced by a foreign key must carry one (a reference needs a target IRI).')
wr('Properties', P); wr('Property catalogue', K); wr('Patterns', PAT)
# R-045: bootstrap docs for CDIF/cdi classes that need their own text
DOCS = {
 ('cdi', 'UnitType'): ('cdifDataStructure', 'A type or class of objects of interest (units). Used as the structured value of ``cdif:measures`` on a represented variable\'s unit description.'),
 ('cdi', 'DescriptorVariable'): ('cdifDataStructure', 'A presentational variable found only in long-format datasets. Its values reference the variables whose values populate the row: a descriptor variable answers "which represented variable\'s value is in this row\'s value column?". Referenced from ``cdif:isDefinedByDescriptorVariable`` on a variable descriptor component.'),
 ('cdi', 'DescriptorValueDomain'): ('cdifDataStructure', 'The set of permissible values for a variable playing the role of a variable descriptor component. Each entry pairs a code (``cdif:value``) with the represented variable that the code identifies (``cdif:isDefinedBy``).'),
 ('cdif', 'DescriptorValueEntry'): ('cdifDataStructure', 'One entry of a descriptor value domain: a code as it appears in the descriptor column (``cdif:value``) and the represented variable it stands for (``cdif:isDefinedBy``). A value without identity, written inline in the ordered list ``cdif:takesValuesFrom``.'),
 ('cdi', 'ValueDomain'): ('cdifDataDescription', 'Abstract parent of ``cdi:SubstantiveValueDomain`` and ``cdi:SentinelValueDomain`` (D17): the specification of the values a variable may take, as an enumeration (``cdif:takesValuesFrom``) or described by ``cdi:ValueAndConceptDescription``. Never used as ``@type``.'),
 ('cdi', 'SubstantiveValueDomain'): ('cdifDataStructure', 'The substantive (meaningful-value) domain of a represented variable. It has the same shape as ``cdi:SentinelValueDomain``; the two are distinguished by their ``@type`` (D11). May be an enumerated codelist or a value space described by ``cdi:ValueAndConceptDescription``.'),
 ('cdif', 'ActionEntryPoint'): ('cdifCore', 'The target of a ``schema:Action``: the URL template for invoking the action, with HTTP method and content type (D33). Serialized as ``schema:EntryPoint``.'),
 ('cdif', 'VariableMeasured'): ('cdifCore', 'A variable described with the schema.org PropertyValue shape at ``schema:variableMeasured`` (Core IG, "Polymorphism of PropertyValue"). Serialized as ``schema:PropertyValue``; a ``cdi:InstanceVariable`` may carry it as a co-type when Discovery and Data Description are composed (D58).'),
 ('cdif', 'VariableRole'): ('cdifDataDescription', 'The role a variable plays in a data structure: UnitIdentifier names the unit a row describes; Measure holds observed or derived values; Attribute qualifies an observation; Dimension addresses a cell in a multi-dimensional cube; Descriptor names the variable that a reference column records values for (long format); ReferenceVariable holds those recorded values.'),
 ('cdif', 'XsdDataType'): ('cdifDataDescription', 'The XML Schema datatype names a value domain may recommend for its values (``cdif:recommendedDataType``).'),
 ('cdif', 'HttpMethod'): ('cdifCore', 'The HTTP methods an action target accepts (``schema:httpMethod``), as listed in the Core JSON Schema (D23).'),
 ('common', 'Resource'): ('cdifCore', 'Any resource identified by an IRI, written as ``{"@id": ...}`` (D21). Used for open ranges and for reference alternatives in unions; never inline, no ``@type``.'),
}
made = []
for (pre, name), (ig, text) in DOCS.items():
    path = os.path.join(ROOT, 'docs', pre, name + '.rst')
    if os.path.exists(path): continue
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(f'{name}\n{"=" * len(name)}\n\nDefinition\n----------\n\n.. bootstrap: D71 (review R-045), from the {ig} IG text; review\n\n{text}\n')
    made.append(path)
print('D71 applied; docs files:', len(made))
