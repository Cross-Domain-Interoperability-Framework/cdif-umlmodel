"""D46 (2 Dec): primitive types B plus R2. Run after populate.py and schema_compare.py.
URI -> xsd:anyURI, Decimal -> xsd:decimal; date properties -> xsd date types and two new unions; one pattern."""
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
def ref(r, d='D46'):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d
PRIM = {'URI': 'xsd:anyURI', 'Decimal': 'xsd:decimal', 'Date': 'xsd:date', 'DateTime': 'xsd:dateTime'}
DATES = 'cdif:DateOrDateTime'; TEMP = 'cdif:TemporalCoverageValue'; IVL = 'patterns:Iso8601Interval'
# Discovery SHACL interval pattern, with the top-level alternation fixed: ^(bound|..)/(bound|..)$
BOUND = r'[1-2][0-9]{3}(-(0[1-9]|1[0-2])(-([0-2][0-9]|3[0-1]))?)?'
IVL_RE = rf'^({BOUND}|\.\.)/({BOUND}|\.\.)$'
TIME_NOTE = ('D46: the Core SHACL pattern also accepts Thh and Thh:mm, which are not valid xsd:dateTime (seconds required); '
             'gYear (YYYY) is accepted, although the Core pattern requires a month. Values stay plain strings in JSON-LD (R2).')

P, C, K, U, PS, PAT = rd('Properties'), rd('Classes'), rd('Property catalogue'), rd('Unions'), rd('Profile selection'), rd('Patterns')
for r in P:
    if r['Value type'] in PRIM: r['Value type'] = PRIM[r['Value type']]; ref(r)
for r in K:
    if r['Widest type'] in PRIM: r['Widest type'] = PRIM[r['Widest type']]
for r in PS:
    if r['Value type'] in PRIM: r['Value type'] = PRIM[r['Value type']]
for r in U:
    if r['Alternative type'] in PRIM:
        r['Alternative type'] = PRIM[r['Alternative type']]
        r['Alternative'] = r['Alternative type'].split(':')[1]          # uRI -> anyURI, decimal stays
# ---- dates
for r in P:
    k = (r['Class'], r['Property'])
    if r['Property'] in ('schema:dateModified', 'schema:datePublished'):
        r['Value type'] = DATES; r['Pattern / format'] = ''; ref(r); add(r, 'Issue / divergence', TIME_NOTE)
    elif k == ('cdif:CatalogRecord', 'schema:sdDatePublished'):
        r['Value type'] = 'xsd:date'; r['Pattern / format'] = ''; ref(r)
        add(r, 'Issue / divergence', 'D46: typed xsd:date as in the JSON Schema (format: date); the IG says "ISO 8601 formatted date/datetime" '
            '(under D01 the IG would give cdif:DateOrDateTime). Decide.')
        if r['Status'] in ('from IG', 'agreed', 'decided'): r['Status'] = 'open'
    elif k == ('schema:Dataset', 'schema:temporalCoverage'):
        r['Value type'] = TEMP; r['Embedding'] = 'n/a'; ref(r)
        add(r, 'Issue / divergence', 'D46: union of the JSON Schema alternatives (ProperInterval object or ISO 8601 date, dateTime or interval string) '
            'and the SHACL alternative time:Instant (not in the IG or the schema). The IG has no field table for temporalCoverage.')
for r in K:
    if r['Property'] in ('schema:dateModified', 'schema:datePublished'): r['Widest type'] = DATES
    if r['Property'] == 'schema:sdDatePublished': r['Widest type'] = 'xsd:date'
    if r['Property'] == 'schema:temporalCoverage':
        r['Widest type'] = TEMP
        r['Notes'] = ('D24: range extension beyond schema.org (time:ProperInterval, time:Instant); the date and interval strings are schema:Text '
                      '(plain literals, D46 R2). Rationale needed: OWL-Time intervals for geologic and named-era coverage (Discovery IG).')
    if r['Property'] in ('schema:dateModified', 'schema:datePublished', 'schema:sdDatePublished') and r['Notes'].startswith('D24: extension'):
        if r['Property'] == 'schema:dateModified':      # the range extension goes, the domain extension stays
            r['Notes'] = 'D24: domain extension beyond schema.org (skos:ConceptScheme); rationale needed, or align with schema.org.'
        else:
            r['Notes'] = ''; r['Status'] = 'from IG' if r['Status'] == 'open' else r['Status']   # xsd:date/dateTime = schema:Date/DateTime
def union(name, igs, alts, note):
    if not any(c['Class'] == name for c in C):
        C.append({'Class': name, 'Kind': 'union', 'Abstract': 'no', 'Source IG': igs, 'Status': 'decided', 'Decision refs': 'D14, D46', 'Resolution': note})
    for a, t, e, st, n in alts:
        if not any(u['Union'] == name and u['Alternative'] == a for u in U):
            U.append({'Union': name, 'Alternative': a, 'Alternative type': t, 'Embedding': e, 'Status': st, 'Notes': n})
union(DATES, 'cdifCore, cdifCodelist, cdifConceptScheme', [
    ('gYear', 'xsd:gYear', 'n/a', 'decided', 'D46: YYYY.'), ('gYearMonth', 'xsd:gYearMonth', 'n/a', 'decided', 'D46: YYYY-MM.'),
    ('date', 'xsd:date', 'n/a', 'decided', 'D46: YYYY-MM-DD.'), ('dateTime', 'xsd:dateTime', 'n/a', 'decided', 'D46: YYYY-MM-DDThh:mm:ss, optional fraction and timezone.')],
    'D46: ISO 8601 date with optional time; lexically disjoint alternatives (U8).')
union(TEMP, 'cdifDiscovery', [
    ('properInterval', 'time:ProperInterval', 'embedded', 'decided', 'JSON Schema and SHACL.'),
    ('instant', 'time:Instant', 'embedded', 'open', 'SHACL only (sh:class time:Instant); not in the IG or the JSON Schema. Keep?'),
    ('dateOrDateTime', DATES, 'n/a', 'decided', 'JSON Schema string: ISO 8601 calendar date or dateTime (nested union, U7).'),
    ('iso8601Interval', IVL, 'n/a', 'decided', 'JSON Schema string: time interval with calendar date bounds.')],
    'D46: alternatives of schema:temporalCoverage in the Discovery JSON Schema and SHACL.')
if not any(p['Pattern'] == IVL for p in PAT):
    PAT.append({'Pattern': IVL, 'Regex': IVL_RE, 'Source IG': 'cdifDiscovery', 'Status': 'decided',
                'Notes': 'D46: from the Discovery SHACL (cdifd:temporalExtentProperty); its top-level alternation ^A/B|(..)$ is fixed by grouping. '
                         'Bounds YYYY, YYYY-MM or YYYY-MM-DD, or .. for an open bound.'})
wr('Properties', P); wr('Classes', C); wr('Property catalogue', K); wr('Unions', U); wr('Profile selection', PS); wr('Patterns', PAT)
print('D46 applied')
