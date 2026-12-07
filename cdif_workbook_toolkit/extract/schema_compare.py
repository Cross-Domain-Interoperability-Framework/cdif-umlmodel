"""Compare the workbook rows of each profile with that profile's 1.1 JSON Schema (D01 review).
Writes Schema text (as found); a cardinality or type divergence opens the row with an Issue. Data Structure is skipped (done earlier)."""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, HERE)
from wb_schema import SHEETS
from schema_index import index
IDX = index(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'review-1.1', 'inputs', 'json_schemas'))
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
D11 = {f'cdif:{n}': f'cdi:{n}' for n in ['DataStructureComponent', 'AttributeComponent', 'DimensionComponent', 'IdentifierComponent', 'MeasureComponent',
       'VariableDescriptorComponent', 'VariableValueComponent', 'RepresentedVariable', 'UnitType', 'DescriptorVariable', 'SentinelValueDomain',
       'SubstantiveValueDomain', 'ValueAndConceptDescription', 'StatisticsCollection', 'Statistics', 'CategoryStatistics', 'InstanceVariable']}
def key(k):
    k = {'time:startedBy': 'time:intervalStartedBy', 'time:finishedBy': 'time:intervalFinishedBy', 'schema:query-input': 'schema:queryInput',
         'cdi:Statistic': 'cdif:statistic'}.get(k, k)
    if ':' in k:
        pre, loc = k.split(':', 1)
        if pre in ('cdi', 'cdif') and loc[:1].islower(): return 'cdif:' + re.sub(r'_([A-Za-z])', lambda m: m.group(1).upper(), loc)
    return k
ROOT = {'cdifCodelist': 'skos:ConceptScheme', 'cdifConceptScheme': 'skos:ConceptScheme'}
def node_class(prof, n):
    keys = [x for x in n['path'] if isinstance(x, str) and ':' in x or (isinstance(x, str) and x[:1].isupper())]
    last = keys[-1] if keys else ''
    ts = [D11.get(t, t) for t in n['types']]
    if 'cdi:TabularTextDataSet' in ts: return None          # D32 parked
    if not n['path'] or n['path'] in (['allOf', 0], ['then']) or (not ts and not keys):
        return ROOT.get(prof, 'schema:Dataset')
    if 'schema:PropertyValue' in ts:
        return 'cdif:VariableMeasured' if last == 'schema:variableMeasured' else 'cdif:Identifier'
    if 'schema:EntryPoint' in ts: return 'cdif:ActionEntryPoint' if 'schema:potentialAction' in keys else 'cdif:LinkEntryPoint'
    if 'schema:Role' in ts: return 'cdif:Contributor'
    if 'schema:CreativeWork' in ts or 'cdif:Reference' in ts or last == 'Reference': return 'cdif:LabeledLink'
    if 'schema:Dataset' in ts and last == 'schema:subjectOf': return 'cdif:CatalogRecord'
    if 'schema:Action' in ts: return 'schema:Action'
    if ts: return ts[0]
    if last == 'schema:variableMeasured': return 'cdi:InstanceVariable' if prof == 'cdifDataDescription' else 'cdif:VariableMeasured'
    if last == 'CdifInstanceVariable': return 'cdi:InstanceVariable'
    if last == 'schema:distribution': return 'schema:DataDownload'
    if last == 'geosparql:hasGeometry': return 'sf:SimpleFeature'
    if last == 'schema:subjectOf': return 'cdif:CatalogRecord'
    return None
FACTS = {}   # (profile, class) -> {prop: dict(req, array, minItems, alts)}
for prof, nodes in IDX.items():
    for n in nodes:
        c = node_class(prof, n)
        if not c: continue
        d = FACTS.setdefault((prof, c), {})
        for k, v in n['props'].items():
            if k in ('@type', '@id', '@context') or ':' not in k: continue
            kk = key(k)
            e = d.setdefault(kk, {'req': False, 'oneof': False, 'array': False, 'minItems': None, 'alts': []})
            e['req'] |= k in n['required']; e['oneof'] |= k in n.get('oneof', []); e['array'] |= v['array']
            e['minItems'] = e['minItems'] or v['minItems']
            e['alts'] = list(dict.fromkeys(e['alts'] + v['alts']))
PRIM = {'String': ['string'], 'URI': ['string:uri', 'string'], 'Decimal': ['number', 'integer'], 'Integer': ['integer'], 'Boolean': ['boolean']}
P, PS, C = rd('Properties'), rd('Profile selection'), rd('Classes')
pix = {(r['Class'], r['Property']): r for r in P}
cix = {r['Class']: r for r in C}
stats = {'compared': 0, 'card': 0, 'type': 0, 'missing': 0, 'schema_only': 0}
def note(r, text):
    r['Issue / divergence'] = (r['Issue / divergence'] + ' ' if r['Issue / divergence'] else '') + text
    if r['Status'] in ('from IG', 'agreed'): r['Status'] = 'open'
seen_classes = {}
for s in PS:
    prof, cls, prop = s['Profile'], s['Class'], s['Property']
    if prof == 'cdifDataStructure' or not prop: continue
    r = pix.get((cls, prop))
    if not r or r['Status'] == 'dropped': continue
    facts = FACTS.get((prof, cls)) or FACTS.get(('cdifCore', cls))
    seen_classes.setdefault((prof, cls), set()).add(prop)
    if facts is None: continue
    f = facts.get(prop)
    stats['compared'] += 1
    if not f:
        stats['missing'] += 1
        r['Schema text (as found)'] = (r['Schema text (as found)'] + ' | ' if r['Schema text (as found)'] else '') + f'{prof}: not in the schema'
        note(r, f'Schema ({prof}): property not in the JSON Schema.'); continue
    smin = 1 if f['req'] else 0
    smax = '*' if f['array'] else 1
    txt = f'{prof}: {smin}..{smax}{" (one of a required group)" if f["oneof"] else ""} {"|".join(f["alts"])[:160]}'
    r['Schema text (as found)'] = (r['Schema text (as found)'] + ' | ' if r['Schema text (as found)'] else '') + txt
    wmin, wmax = int(s['Min'] or 0), (s['Max'] if s['Max'] == '*' else int(s['Max'] or 1))
    if (smin, str(smax)) != (wmin, str(wmax)):
        stats['card'] += 1
        note(r, f'Schema ({prof}) has {smin}..{smax}, the IG {wmin}..{wmax}.')
    vt = r['Value type']
    objs = [a for a in f['alts'] if a.startswith(('$', '{'))]
    strs = [a for a in f['alts'] if a.startswith('string')]
    if vt in PRIM and objs:
        stats['type'] += 1; note(r, f'Schema ({prof}) also allows objects ({", ".join(objs)[:80]}); the IG only {vt}.')
    elif vt and vt not in PRIM and strs and not objs and '@id' not in f['alts'] and not cix.get(vt, {}).get('Kind') in ('union', 'enumeration'):
        stats['type'] += 1; note(r, f'Schema ({prof}) allows only strings; the IG a {vt}.')
for (prof, cls), props in seen_classes.items():
    facts = FACTS.get((prof, cls))
    if not facts or cls not in cix: continue
    extra = sorted(k for k in facts if k not in props and (cls, k) not in pix and not k.startswith('@'))
    if extra:
        stats['schema_only'] += len(extra)
        c = cix[cls]
        c['Schema text (as found)'] = (c['Schema text (as found)'] + ' | ' if c['Schema text (as found)'] else '') + f'{prof}: schema-only properties: {", ".join(extra)}'
        note(c, f'Schema ({prof}) has properties the IG does not list: {", ".join(extra)}. Add to the IG or drop from the schema?')
wr('Properties', P); wr('Classes', C)
print(stats)
