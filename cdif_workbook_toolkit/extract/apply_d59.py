"""D59 (5 Dec, review R-013/R-007): catalog record @type; cdif:Identifier as data type; plain-string alternative. Run after apply_d58.py."""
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
C, P, K = rd('Classes'), rd('Properties'), rd('Property catalogue')
for c in C:
    if c['Class'] == 'cdif:CatalogRecord':
        c['Status'] = 'decided'; ref(c, 'D59')
        c['Issue / divergence'] = ('Core IG text (l.129, l.928-936), Core JSON Schema and Core SHACL: @type schema:Dataset plus additionalType dcat:CatalogRecord. '
            'IG examples differ: Data Description and Data Structure use schema:CreativeWork + additionalType; Discovery and Manifest use @type [schema:CreativeWork, dcat:CatalogRecord]; all four fail the Core schema and SHACL.')
        add(c, 'Resolution', 'D59: @type schema:Dataset (CatalogRecord_rdfType_SchemaDataset), additionalType dcat:CatalogRecord (R-CORE-11). IG correction: the four examples. '
            'Generator: the profile root Dataset shape excludes record nodes (1.1 SHACL l.319: not additionalType dcat:CatalogRecord).')
    if c['Class'] == 'cdif:Identifier':
        c['Kind'] = 'datatype'; c['Identity'] = 'forbidden'; ref(c, 'D59')
        add(c, 'Resolution', 'D59: data type as decided in D09 (embedded, no @id, identity forbidden); keeps its @type schema:PropertyValue through the rdfType dependency. '
            'Plain-string alternative per the DS IG / DS schema union-type policy: unions:IdentifierOrString on cdif:identifier; Core keeps unions:IdentifierOrURI (IG: string.uri).')
DS = {'cdi:AttributeComponent', 'cdi:MeasureComponent', 'cdi:VariableDescriptorComponent', 'cdi:RepresentedVariable'}
for r in P:
    if r['Property'] == 'cdif:identifier' and r['Value type'] == 'cdif:Identifier':
        r['Value type'] = 'unions:IdentifierOrString'; r['Embedding'] = 'n/a'; r['Status'] = 'decided'; ref(r, 'D59')
        if r['Class'] in DS:
            add(r, 'Issue / divergence', 'DS IG: "@id reference to a schema:Identifier"; DS schema: inline $ref Identifier; DS IG and schema union-type policy: plain string or PropertyValue object.')
            add(r, 'Resolution', 'D59: embedded data type or plain string (unions:IdentifierOrString); the IG\'s @id reference is an IG correction (an identifier has no @id of its own).')
        else:
            add(r, 'Resolution', 'D59: unions:IdentifierOrString per the DS IG / schema union-type policy.')
for k in K:
    if k['Property'] == 'cdif:identifier': k['Widest type'] = 'unions:IdentifierOrString'; k['Notes'] = 'D59.'
wr('Classes', C); wr('Properties', P); wr('Property catalogue', K); print('D59 applied')
