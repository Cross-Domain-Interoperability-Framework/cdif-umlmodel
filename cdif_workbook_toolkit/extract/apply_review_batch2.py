"""Review 2 Dec, batch 2 (5 Dec): R-010 - Maps to (DDI-CDI term, D29/D41) for the cdif: rows of Data Description / Data Structure,
and the new column '1.1 key' (input for the instance converter). Run after apply_d66.py. Writes reports/review_batch2_changes.md."""
import csv, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
from ddicdi_info import DDICDI
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
def add(r, col, text):
    if text not in r.get(col, ''): r[col] = (r[col] + ' ' if r.get(col) else '') + text
D = DDICDI(); P = rd('Properties'); LOG = []
SCHEMAS = os.environ.get('CDIF_SCHEMAS', os.path.join(ROOT, 'review-1.1', 'inputs', 'json_schemas'))
# ---- 1.1 keys from the published schemas: per $def (by def name or title), else a unique cdi:/cdif: key with the same normalized name
defs, allkeys = {}, set()
def walk(o, name=None):
    if isinstance(o, dict):
        t = o.get('title') if isinstance(o.get('title'), str) else None
        if isinstance(o.get('properties'), dict):
            ks = {k for k in o['properties'] if ':' in k}; allkeys.update(ks)
            for x in {t, name} - {None}:
                defs.setdefault(re.sub(r'^cdif', '', x.replace(' ', ''), flags=re.I).lower(), set()).update(ks)
        for k, v in o.items(): walk(v, k if k not in ('properties', 'items', 'anyOf', 'oneOf', 'allOf', '$defs') else (t or name))
    elif isinstance(o, list):
        for x in o: walk(x, name)
for f in glob.glob(os.path.join(SCHEMAS, '*.json')):
    s = json.load(open(f)); walk(s)
norm = lambda k: re.sub(r'[_-]', '', k.split(':', 1)[1]).lower()
MANUAL_KEY = {'cdif:isDefinedByRepresentedVariable': 'cdif:isDefinedBy_Variable'}   # D03: the 1.1 component key
for r in P:
    if not r['Property'].startswith('cdif:') or r.get('1.1 key'): continue
    cl = r['Class'].split(':')[1].lower(); key = ''
    if r['Property'] in MANUAL_KEY and r['Class'].endswith('Component'): key = MANUAL_KEY[r['Property']]
    elif r['Property'] == 'cdif:hasPrimaryKey' and 'cdi:has_PrimaryKey' in allkeys: key = 'cdi:has_PrimaryKey'
    elif cl in defs:
        if r['Property'] not in defs[cl]:
            hit = sorted(k for k in defs[cl] if norm(k) == norm(r['Property']))
            if len(hit) == 1: key = hit[0]
    else:
        hit = sorted(k for k in allkeys if norm(k) == norm(r['Property']) and k.split(':')[0] in ('cdi', 'cdif'))
        if len(hit) == 1 and hit[0] != r['Property']: key = hit[0]
    if key:
        r['1.1 key'] = key; LOG.append(('1.1 key', f"{r['Class']} {r['Property']}", key))
# ---- Maps to
CMAP = {'cdif:PhysicalMapping': 'PhysicalMapping', 'cdif:TextMapping': 'TextMapping', 'cdif:LocatorMapping': 'LocatorMapping',
        'cdif:EnumerationDomain': 'EnumerationDomain', 'schema:DataDownload': 'PhysicalDataSet'}
MANUAL = {('schema:DataDownload', 'cdif:isStructuredBy'): ('cdi:DataSet_isStructuredBy_DataStructure', 'DDI-CDI DataSet (the DataDownload is co-typed as a data set, D18)'),
          ('cdif:PhysicalMapping', 'cdif:index'): ('cdi:PhysicalMappingPosition-value', 'close match: DDI-CDI holds the position on PhysicalMappingPosition'),
          ('cdif:PhysicalMapping', 'cdif:physicalDataType'): ('cdi:InstanceVariable-physicalDataType', 'close match: DDI-CDI has physicalDataType on InstanceVariable'),
          ('cdi:DescriptorVariable', 'cdif:hasValuesFrom'): ('cdi:DescriptorVariable_takesSubstantiveValuesFrom_DescriptorValueDomain', 'key open (hasValuesFrom vs DDI-CDI name)'),
          ('cdi:ValueDomain', 'cdif:takesValuesFrom'): ('cdi:SubstantiveValueDomain_takesValuesFrom_EnumerationDomain, cdi:SentinelValueDomain_takesValuesFrom_EnumerationDomain', 'per concrete class'),
          ('cdi:ValueDomain', 'cdif:isDescribedBy'): ('cdi:SubstantiveValueDomain_isDescribedBy_ValueAndConceptDescription, cdi:SentinelValueDomain_isDescribedBy_ValueAndConceptDescription', 'per concrete class'),
          ('cdi:InstanceVariable', 'cdif:uses'): ('cdi:Concept_uses_Concept', 'InstanceVariable is a Concept in DDI-CDI')}
OWN = {('cdif:PrimaryKey', 'cdif:isComposedOf'): 'members are variables, not DDI-CDI key components (D02)',
       ('cdif:ForeignKey', 'cdif:isComposedOf'): 'members are variables, not DDI-CDI key components (D02)',
       ('cdif:ForeignKey', 'cdif:references'): 'no ForeignKey -> PrimaryKey association in DDI-CDI (D04)',
       ('cdif:Key', 'cdif:isComposedOf'): 'CDIF key (D02)', ('schema:Dataset', 'cdif:hasPrimaryKey'): 'key on the dataset, CDIF addition',
       ('schema:Dataset', 'cdif:statistics'): 'CDIF addition', ('cdi:Statistics', 'cdif:appliesTo'): 'CDIF addition (DD IG l.255)',
       ('cdi:Statistics', 'cdif:hasCategoryStatistics'): 'not in DDI-CDI', ('cdi:StatisticsCollection', 'cdif:hasStatistics'): 'DDI-CDI has the inverse Statistics_has_StatisticsCollection',
       ('cdi:StatisticsCollection', 'cdif:indexedBy'): 'not in DDI-CDI', ('cdi:InstanceVariable', 'cdif:qualifies'): 'not in DDI-CDI for InstanceVariable',
       ('cdi:InstanceVariable', 'cdif:isDefinedByRepresentedVariable'): 'D62: no DDI-CDI association', ('cdif:TextMapping', 'cdif:displayLabel'): 'not in DDI-CDI for TextMapping',
       ('cdi:DescriptorValueDomain', 'cdif:takesValuesFrom'): 'CDIF descriptor entries, not DDI-CDI takesValuesFrom (EnumerationDomain)',
       ('cdif:DescriptorValueEntry', 'cdif:value'): 'CDIF data type', ('cdif:DescriptorValueEntry', 'cdif:isDefinedBy'): 'CDIF data type'}
def camel(s):
    p = s.split('_'); return p[0] + ''.join(x[:1].upper() + x[1:] for x in p[1:])
def cand(cls, key):
    c = CMAP.get(cls, cls.split(':')[1])
    if c not in D.cls: return []
    out = []
    for cc in D.parents(c):
        for a in D.cls[cc].findall('ownedAttribute'):
            if a.find('association') is None and a.findtext('name') == key: out.append(f'cdi:{cc}-{key}')
        for n in D.assoc:
            if n.startswith(cc + '_') and (camel(n[len(cc) + 1:]) == key or camel(n[len(cc) + 1:].split('_')[0]) == key): out.append('cdi:' + n)
    return out
for r in P:
    if r['Maps to'] or not r['Property'].startswith('cdif:'): continue
    if not any(x in r['Source IG'] for x in ('cdifDataDescription', 'cdifDataStructure', 'cdifManifest')): continue
    k = (r['Class'], r['Property'])
    if k in MANUAL:
        r['Maps to'], why = MANUAL[k]; add(r, 'Resolution', f'R-010: Maps to {r["Maps to"]} ({why}).')
    elif k in OWN:
        add(r, 'Resolution', f'R-010: no DDI-CDI counterpart (CDIF\'s own: {OWN[k]}); Maps to empty.'); LOG.append(('Maps to', f'{k[0]} {k[1]}', 'none: ' + OWN[k])); continue
    else:
        c = cand(k[0], k[1].split(':', 1)[1])
        if len(c) != 1:
            LOG.append(('Maps to', f'{k[0]} {k[1]}', f'NOT SET ({len(c)} candidates: {c})')); continue
        r['Maps to'] = c[0]
    LOG.append(('Maps to', f'{k[0]} {k[1]}', r['Maps to']))
wr('Properties', P)
with open(os.path.join(ROOT, 'reports', 'review_batch2_changes.md'), 'w', encoding='utf-8') as fh:
    fh.write('# Review batch 2 (R-010): Maps to and 1.1 key (5 Dec 2026)\n\nGenerated by extract/apply_review_batch2.py.\n\n| Column | Row | Value |\n|---|---|---|\n')
    for a, b, c in LOG: fh.write(f'| {a} | {b} | {c} |\n')
from collections import Counter
print(Counter(a for a, _, _ in LOG), sum('NOT SET' in c for _, _, c in LOG))
