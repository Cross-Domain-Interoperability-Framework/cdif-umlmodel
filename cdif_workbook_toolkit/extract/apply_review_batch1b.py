"""Review 2 Dec, batch 1b (3 Dec): rest of R-035, R-040 data parts, D24/P48 text (R-038), cdi:Statistic content,
and three rows that batch 1 set to agreed although IG/schema differ in value type. Run after apply_review_batch1.py.
Writes reports/review_batch1b_changes.md."""
import csv, os, sys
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
C, P, K, PS, E, PR = rd('Classes'), rd('Properties'), rd('Property catalogue'), rd('Profile selection'), rd('Enumerations'), rd('Profiles')
cix = {c['Class']: c for c in C}
def prop(cls, p): return next(r for r in P if r['Class'] == cls and r['Property'] == p)

# ---- R-035 re-check: value-type divergences schema_compare.py does not detect (it compares cardinality and presence only)
for cls, p, q in [
    ('cdi:Statistics', 'cdif:typeOfStatistic', 'IG: skos:Concept (inline or reference); JSON Schema: cdifConceptOrTermOrString (also plain string and DefinedTerm). Which value type: skos:Concept or unions:ConceptOrTermOrString (as cdif:uses/function, R-018)?'),
    ('schema:Place', 'schema:additionalType', 'JSON Schema also allows an @id reference (string|$DefinedTerm|@id); unions:DefinedTermOrString has no reference alternative. Add one (as R-016: unions:DefinedTermOrResourceOrString)?'),
    ('cdi:ValueDomain', 'cdif:displayLabel', 'D25 types cdif:displayLabel as unions:LangStringOrString (the DS IG allows language tags; IG wins, schema correction); here String, as in the Data Description schema. Align with D25 or keep String for value domains?')]:
    r = prop(cls, p)
    r['Status'] = 'open'; r['Resolution'] = r['Resolution'].replace(' Review R-035: no divergence between IG text and schema; agreed.', '').replace('Review R-035: no divergence between IG text and schema; agreed.', '').strip()
    r['Issue / divergence'] = r['Issue / divergence'].replace('Checked against the JSON Schema (schema_compare.py): no divergence.', 'Value types differ (not found by schema_compare.py, which compares cardinality only).')
    add(r, 'Issue / divergence', q); log('R-035', f'Properties {cls} {p}', 'agreed -> open (value-type divergence): ' + q)

# ---- cdi:Statistic (DD IG l.245-247 names computationBase and typeOfNumericValue; DD schema; DDI-CDI 1.1b Statistic)
if not any(e['Enumeration'] == 'cdi:ComputationBaseList' for e in E):
    C.append({c: '' for c in SHEETS['Classes'][1]} | {'Class': 'cdi:ComputationBaseList', 'Kind': 'enumeration', 'Abstract': 'no', 'Source IG': 'cdifDataDescription',
             'Status': 'from IG', 'Decision refs': 'D23, D11', 'Resolution': 'DDI-CDI 1.1b enumeration ComputationBaseList; literals as in the DD schema enum.'})
    for lit in ('MissingOnly', 'Total', 'ValidOnly'):
        E.append({'Enumeration': 'cdi:ComputationBaseList', 'Literal': lit, 'Value': '', 'Source IG': 'cdifDataDescription', 'Status': 'from IG', 'Notes': ''})
    log('R-035', 'Classes/Enumerations cdi:ComputationBaseList', 'added (DDI-CDI enumeration; MissingOnly, Total, ValidOnly)')
for p, vt, txt, sch, maps in [
        ('cdif:computationBase', 'cdi:ComputationBaseList', 'DD IG l.247: optional computationBase', 'cdifDataDescription: 0..1 string|enum(MissingOnly,Total,ValidOnly)', 'cdi:Statistic-computationBase'),
        ('cdif:content', 'xsd:decimal', 'DD IG l.247: a single computed value (mean, count, median, etc.)', 'cdifDataDescription: 0..1 number', 'cdi:Statistic-content'),
        ('cdif:isWeighted', 'Boolean', '(not in the IG text)', 'cdifDataDescription: 0..1 boolean, default false', 'cdi:Statistic-isWeighted'),
        ('cdif:typeOfNumericValue', 'String', 'DD IG l.247: optional typeOfNumericValue', 'cdifDataDescription: 0..1 string (decimal, float, double)', 'cdi:Statistic-typeOfNumericValue')]:
    if any(r['Class'] == 'cdi:Statistic' and r['Property'] == p for r in P): continue
    P.append({c: '' for c in SHEETS['Properties'][1]} | {'Class': 'cdi:Statistic', 'Property': p, 'Source': 'defined-here', 'Source IG': 'cdifDataDescription',
             'Value type': vt, 'Embedding': 'n/a', 'Min': '0', 'Max': '1', 'JSON shape': 'scalar', 'Ordered': 'no', 'Range check': 'n/a',
             'Default value': 'false' if p == 'cdif:isWeighted' else '', 'Maps to': maps, 'Status': 'from IG', 'Decision refs': 'D29, D46',
             'IG text (as found)': txt, 'Schema text (as found)': sch,
             'Resolution': 'Review R-035: from the DD schema and DDI-CDI 1.1b Statistic (all [0..1]); key cdif: per D29; number as xsd:decimal per D46 (native JSON number).'})
    K.append({'Property': p, 'Serialized key': '', 'Widest type': vt, 'Min': '0', 'Max': '1', 'Extension rationale': '', 'Status': 'from IG', 'Notes': 'Review R-035.'})
    PS.append({c: '' for c in SHEETS['Profile selection'][1]} | {'Profile': 'cdifDataDescription', 'Class': 'cdi:Statistic', 'Property': p, 'Included': 'yes',
              'Requirement': 'optional', 'Min': '0', 'Max': '1', 'Status': 'from IG'})
    log('R-035', f'Properties cdi:Statistic {p}', f'added: {vt} 0..1 (+ catalogue, DD selection)')
st = cix['cdi:Statistic']; st['Status'] = 'decided'; st['Issue / divergence'] = 'Statistic value object: properties not in the DD IG field tables (JSON Schema: computationBase, content, isWeighted, typeOfNumericValue).'
add(st, 'Resolution', 'Review R-035: the four properties entered from the DD schema and DDI-CDI 1.1b; no identity (value object).'); log('R-035', 'Classes cdi:Statistic', 'open -> decided (properties entered)')
if not any(s['Profile'] == 'cdifDataDescription' and s['Class'] == 'cdi:Statistic' and not s['Property'] for s in PS):
    PS.append({c: '' for c in SHEETS['Profile selection'][1]} | {'Profile': 'cdifDataDescription', 'Class': 'cdi:Statistic', 'Included': 'yes', 'Status': 'from IG'})

# ---- R-035 classes without a question
for cls, q in [('schema:Place', 'Question: add a schema:Place field table to the Discovery IG (IG correction), or keep the class documented from the JSON Schema only?'),
               ('cdif:VariableMeasured', 'Question: the co-typing supplier and form are open with R-011 (decision round).'),
               ('schema:CreativeWork', 'Question: describe the class in an IG (Manifest), or keep it only as a value type with no IG text (as D32 for TabularTextDataSet)?')]:
    c = cix[cls]; add(c, 'Issue / divergence', q); log('R-035', f'Classes {cls}', 'question stated')
# ---- R-035 open PS rows without a note: point at the Properties row
for s in PS:
    if s['Status'] == 'open' and not s['Notes'] and s['Property']:
        try: r = prop(s['Class'], s['Property'])
        except StopIteration: continue
        s['Notes'] = 'Open with the Properties row: ' + r['Issue / divergence'][:160].rstrip() + ('…' if len(r['Issue / divergence']) > 160 else '')
        log('R-035', f'Profile selection {s["Profile"]} {s["Class"]} {s["Property"]}', 'note added (points at the Properties issue)')
# ---- R-035 Profiles
for p in PR:
    if p['ID'] == 'cdifConceptScheme' and not p['conformsTo']:
        p['conformsTo'] = 'https://w3id.org/cdif/conceptscheme/1.1'; log('R-035', 'Profiles cdifConceptScheme', "conformsTo -> https://w3id.org/cdif/conceptscheme/1.1 (ConceptScheme schema)")
    if p['ID'] in ('cdifCodelist', 'cdifConceptScheme') and p['Status'] == 'open':
        p['Status'] = 'from IG'; log('R-035', f'Profiles {p["ID"]}', 'open -> from IG (conformsTo from the JSON Schema; no question left)')

# ---- R-038 (D24): Identifier url text
r = prop('cdif:Identifier', 'schema:url')
r['Issue / divergence'] = 'IG: string. D36: value type patterns:HttpUrl.'
r['Resolution'] = 'D24 (30 Nov): a URL, as schema.org declares (rangeIncludes schema:URL); the IG\'s string was too loose (IG correction). Typed patterns:HttpUrl (D36, D46 follow-up, 2 Dec), not xsd:anyURI.'
log('R-038', 'Properties cdif:Identifier schema:url', 'Issue/Resolution aligned with patterns:HttpUrl')

# ---- R-040 data parts
c = cix['common:LanguageTaggedValue']
if c['Basis'] == 'rdf:langString':
    c['Basis'] = ''; add(c, 'Resolution', 'Review R-040: serialized as an rdf:langString literal (JSON-LD value object, D25); Basis cleared because rdf is not a workbook namespace.')
    log('R-040', 'Classes common:LanguageTaggedValue', "Basis 'rdf:langString' -> '' (note in Resolution)")
for k in K:
    if k['Notes'].startswith('Types differ across classes. Types:'):
        types = sorted({r['Value type'] for r in P if r['Property'] == k['Property']})
        import re
        m = re.match(r'Types differ across classes\. Types: (\S+(?: \| \S+)*)(.*)$', k['Notes'], re.S)
        new = 'Types differ across classes. Types: ' + ' | '.join(types) + (m.group(2) if m else '')
        if new != k['Notes']: log('R-040', f'Property catalogue {k["Property"]}', f'Notes {k["Notes"]!r} -> {new!r}'); k['Notes'] = new

wr('Classes', C); wr('Properties', P); wr('Property catalogue', K); wr('Profile selection', PS); wr('Enumerations', E); wr('Profiles', PR)
with open(os.path.join(ROOT, 'reports', 'review_batch1b_changes.md'), 'w', encoding='utf-8') as fh:
    fh.write('# Review batch 1b: remaining data corrections (3 Dec 2026)\n\nGenerated by extract/apply_review_batch1b.py. One line per change.\n\n| Finding | Where | Change |\n|---|---|---|\n')
    for fid, where, what in LOG: fh.write(f'| {fid} | {where} | {what.replace("|", "\\|")} |\n')
from collections import Counter; print(Counter(f for f, _, _ in LOG))
