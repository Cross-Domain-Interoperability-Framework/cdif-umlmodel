"""D52 (3 Dec): carry out the D17 Universe generalizations (review finding R-001). Run after apply_geo.py.
Shared properties move to the parent (one Universe row, widest across IGs unless the D11 test says otherwise);
profile narrowings go to Profile selection; a subclass keeps its own row only where the Universe narrows (Source = refined)."""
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
    if text and text not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + text
def ref(r, d='D52'):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d
def igs(*vals):
    out = []
    for v in vals:
        for x in (v or '').split(','):
            x = x.strip()
            if x and x not in out: out.append(x)
    return ', '.join(out)
def wider_max(a, b):
    if '*' in (a, b): return '*'
    return str(max(int(a or 1), int(b or 1)))

C, P, PS = rd('Classes'), rd('Properties'), rd('Profile selection')
cix = {c['Class']: c for c in C}
# ---- classes: Specializes (D17 a, d, f, g, h) and the abstract cdi:ValueDomain
SPEC = {'schema:DataDownload': 'schema:MediaObject', 'cdi:InstanceVariable': 'cdi:RepresentedVariable',
        'cdi:SentinelValueDomain': 'cdi:ValueDomain', 'cdi:SubstantiveValueDomain': 'cdi:ValueDomain',
        'cdi:CategoryStatistics': 'cdi:Statistics', 'cdi:DescriptorVariable': 'cdi:InstanceVariable'}
if 'cdi:ValueDomain' not in cix:
    C.append({'Class': 'cdi:ValueDomain', 'Kind': 'class', 'Abstract': 'yes', 'Identity': 'optional', 'Source IG': 'cdifDataDescription',
              'Status': 'decided', 'Decision refs': 'D17, D52',
              'Resolution': 'D17 f / D52: abstract parent of SentinelValueDomain and SubstantiveValueDomain (as in DDI-CDI 1.1b); owns the four shared properties.'})
    cix['cdi:ValueDomain'] = C[-1]
for k, sup in SPEC.items():
    c = cix[k]; c['Specializes'] = sup; ref(c)
    add(c, 'Resolution', f'D52: specializes {sup} (D17); shared properties are inherited.')
# ---- properties: merge duplicates into the parent
key = lambda r: (r['Class'], r['Property'])
pix = {key(r): r for r in P}
drop = set()
def merge(parent, prop, children, **over):
    """One Universe row on parent; child rows are folded in and removed. over: explicit resolution (Min, Max, Value type, ...)."""
    rows = [pix[(c, prop)] for c in children if (c, prop) in pix]
    tgt = pix.get((parent, prop))
    if tgt is None:                     # new parent row: start from the first child row
        first = rows[0]; tgt = dict(first); tgt['Class'] = parent; P.append(tgt); pix[(parent, prop)] = tgt
        drop.add(id(first)); rows = rows[1:]
    notes = []
    for r in rows:
        if r is tgt: continue
        tgt['Source IG'] = igs(tgt['Source IG'], r['Source IG'])
        tgt['Min'] = str(min(int(tgt['Min'] or 0), int(r['Min'] or 0)))
        tgt['Max'] = wider_max(tgt['Max'], r['Max'])
        for col in ('IG text (as found)', 'Schema text (as found)', 'Issue / divergence'):
            if r[col] and r[col] not in tgt[col]: tgt[col] = (tgt[col] + ' | ' if tgt[col] else '') + f'{r["Class"]}: {r[col]}'
        if r['Status'] == 'open': tgt['Status'] = 'open'
        if r['Value type'] != tgt['Value type'] or r['Embedding'] != tgt['Embedding'] or r['Ordered'] != tgt['Ordered']:
            notes.append(f'{r["Class"]} had {r["Value type"]} {r["Embedding"]} ordered={r["Ordered"]} {r["Min"]}..{r["Max"]}')
        drop.add(id(r))
    for k, v in over.items(): tgt[k] = v
    ref(tgt)
    add(tgt, 'Resolution', f'D52: declared on {parent} and inherited by {", ".join(children)} (D17).' + (' Merged: ' + '; '.join(notes) + '.' if notes else ''))
    if tgt['Status'] in ('from IG', 'agreed') and notes: tgt['Status'] = 'decided'
    return tgt
# a: MediaObject <- DataDownload
for p in ('schema:name', 'schema:description', 'schema:encodingFormat', 'spdx:checksum'):
    t = merge('schema:MediaObject', p, ['schema:DataDownload'])
    if p == 'schema:name':
        t['Min'] = '0'; t['Max'] = '1'
        add(t, 'Resolution', 'Universe 0..1 (Core IG optional); the Manifest IG\'s 1..1 is the cdifManifest Profile selection.')
# d: RepresentedVariable <- InstanceVariable
merge('cdi:RepresentedVariable', 'cdif:simpleUnitOfMeasure', ['cdi:InstanceVariable'])
merge('cdi:RepresentedVariable', 'cdif:takesSentinelValuesFrom', ['cdi:InstanceVariable'])
t = merge('cdi:RepresentedVariable', 'cdif:takesSubstantiveValuesFrom', ['cdi:InstanceVariable'], Min='0', Max='1')
add(t, 'Resolution', '0..1 as DDI-CDI 1.1b (RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain [0..1]), the Data Structure IG '
                     'and the Data Description schema; the Data Description IG\'s 0..* would fail the D11 test: IG correction.')
t = merge('cdi:RepresentedVariable', 'cdif:describedUnitOfMeasure', ['cdi:InstanceVariable'], **{'Value type': 'cdif:ConceptOrTermOrString'})
add(t, 'Resolution', 'Universe type cdif:ConceptOrTermOrString (the wider one); cdifDataDescription narrows to cdif:ConceptOrTerm in Profile selection, as its IG says.')
# f: ValueDomain <- Sentinel, Substantive
for p in ('cdif:takesValuesFrom', 'cdif:displayLabel', 'cdif:recommendedDataType', 'cdif:isDescribedBy'):
    merge('cdi:ValueDomain', p, ['cdi:SentinelValueDomain', 'cdi:SubstantiveValueDomain'])
# g: Statistics <- CategoryStatistics
merge('cdi:Statistics', 'cdif:typeOfStatistic', ['cdi:CategoryStatistics'])
merge('cdi:Statistics', 'cdif:hasWeight', ['cdi:CategoryStatistics'])
cs = pix[('cdi:CategoryStatistics', 'cdif:statistic')]
cs['Source'] = 'refined'; cs['Embedding'] = 'embedded'; cs['Ordered'] = 'no'; ref(cs)
if cs['Status'] in ('from IG', 'agreed'): cs['Status'] = 'decided'
add(cs, 'Resolution', 'D52: refines the inherited cdi:Statistics statistic [0..*] to [0..1] (Data Description IG); embedding as on '
                      'the parent (embedded: a statistic value has no identity); ordering is moot at max 1.')
P = [r for r in P if id(r) not in drop]
# ---- profile selection: Data Description narrowings on InstanceVariable
for s in PS:
    if s['Profile'] == 'cdifDataDescription' and s['Class'] == 'cdi:InstanceVariable':
        if s['Property'] == 'cdif:takesSubstantiveValuesFrom' and s['Max'] == '*':
            s['Max'] = '1'; s['Notes'] = (s['Notes'] + ' ' if s['Notes'] else '') + 'D52: 0..1 (DDI-CDI); IG correction.'
        if s['Property'] == 'cdif:describedUnitOfMeasure':
            s['Value type'] = 'cdif:ConceptOrTerm'; s['Notes'] = (s['Notes'] + ' ' if s['Notes'] else '') + 'D52: narrowed (IG).'
wr('Classes', C); wr('Properties', P); wr('Profile selection', PS)
print('D52 applied:', len(drop), 'duplicate rows folded into parents')
