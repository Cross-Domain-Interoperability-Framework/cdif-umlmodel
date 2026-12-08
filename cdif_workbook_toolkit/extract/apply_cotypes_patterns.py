"""Co-types (D18) and pattern types (D36), 2 Dec. Run after apply_d46.py."""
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
    if text not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + text
def ref(r, d):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d
C, P, K, PAT = rd('Classes'), rd('Properties'), rd('Property catalogue'), rd('Patterns')
# ---- co-types (D18)
for c in C:
    if c['Class'] == 'schema:DataDownload':
        ref(c, 'D18')
        add(c, 'Resolution', 'D18: co-types cdi:StructuredDataSet and cdi:TabularTextDataSet (Data Description schema, if/then on @type), '
            'schema:Collection (Manifest bundle marker, R-MF-01). cdi:TabularTextDataSet depends on D32 (parked).')
    if c['Class'] == 'cdi:InstanceVariable':
        c['Co-types'] = 'cdif:VariableMeasured'; ref(c, 'D18')
        add(c, 'Resolution', 'D18: co-type cdif:VariableMeasured (RDF type schema:PropertyValue, D40), so an instance typed both carries the '
            'Discovery PropertyValue keys: this answers the schema-only properties schema:name … schema:url listed in Issue. '
            'Required on variableMeasured when Discovery and Data Description are composed: R-DD-09. '
            'Open here: cdif:isDefinedByRepresentedVariable beside cdif:uses (D03).')
# ---- patterns (D36)
NEW = [
  ('patterns:HttpUrl', r'^https?://[^\s]+$', 'cdifCore', 'decided',
   'From the SHACL shapes for schema:url (CDIFIdentifierShape, CDIFLabeledLinkShape, …). Used where the IG says "string.url" '
   '(a locator to GET), as opposed to "string.uri" (xsd:anyURI).'),
  ('patterns:Email', r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', 'cdifCore', 'decided',
   'From the Core SHACL (schema:email on ContactPoint, severity Info), anchored with ^ and extended to upper case '
   '(the SHACL regex has no ^ and matches only lower case).'),
  ('patterns:MediaType', r'^[A-Za-z0-9][A-Za-z0-9!#$&^_.+-]{0,126}/[A-Za-z0-9][A-Za-z0-9!#$&^_.+-]{0,126}(\s*;\s*[A-Za-z0-9!#$&^_.+-]+=("[^"]*"|[^\s;]+))*$',
   'cdifCore', 'dropped',
   'Dropped 2 Dec: encodingFormat stays String. New, not in any CDIF source: type/subtype with optional parameters (RFC 6838, RFC 2045). The IG says "MIME type" for '
   'schema:encodingFormat; the schemas and SHACL only check string. Adopt, or keep encodingFormat as String?'),
]
for name, rx, ig, st, note in NEW:
    if not any(p['Pattern'] == name for p in PAT):
        PAT.append({'Pattern': name, 'Regex': rx, 'Source IG': ig, 'Status': st, 'Notes': note})
USE = {('schema:DataCatalog', 'schema:url'): 'patterns:HttpUrl', ('cdif:LinkEntryPoint', 'schema:url'): 'patterns:HttpUrl',
       ('cdif:Identifier', 'schema:url'): 'patterns:HttpUrl', ('schema:ContactPoint', 'schema:email'): 'patterns:Email',
       }   # encodingFormat stays String (2 Dec); patterns:MediaType dropped
for r in P:
    k = (r['Class'], r['Property'])
    if k in USE:
        old = r['Value type']; r['Value type'] = USE[k]; r['Pattern / format'] = ''; ref(r, 'D36')
        add(r, 'Issue / divergence', f'D36: value type {USE[k]} (was {old}).' + (' Pattern open, see Patterns.' if 'MediaType' in USE[k] else ''))
    if k == ('cdif:LabeledLink', 'schema:url'):      # decided 2 Dec: option B
        r['Value type'] = 'patterns:HttpUrl'; ref(r, 'D36'); r['Status'] = 'decided'
        add(r, 'Issue / divergence', 'IG content "string:uri" against its own description "URL for web location to GET the resource"; '
            'JSON Schema format: uri (any scheme); SHACL CDIFLabeledLinkShape ^https?://.')
        r['Resolution'] = ('Decided 2 Dec: patterns:HttpUrl (IG description, field name, SHACL; like the other locator urls). '
                           'IG correction: Content "string.url". Non-http identifiers (doi:, urn:) remain possible as the String '
                           'alternative of cdif:LabeledLinkOrString.')
    if k == ('sf:SimpleFeature', 'geosparql:asWKT'):
        add(r, 'Issue / divergence', 'geosparql:wktLiteral is an RDF datatype, not a pattern: the JSON Schema expects a typed value object '
            '{"@type": "geosparql:wktLiteral", "@value": …}, unlike D46 R2 (plain strings). Model it as PrimitiveType wktLiteral in '
            'package geosparql and decide serialization (value object as in the schema, or @context coercion).')
        if r['Status'] in ('from IG', 'agreed'): r['Status'] = 'open'
for c in K:      # widest types: a pattern narrows xsd:anyURI / String; keep the widest
    pass
wr('Classes', C); wr('Properties', P); wr('Patterns', PAT)
print('co-types and patterns applied')
