"""Divergence report: IG-based workbook rows vs the 1.1 JSON Schemas (non-Data Structure profiles)."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
P = list(csv.DictReader(open(os.path.join(SRC, 'properties.csv'))))
C = list(csv.DictReader(open(os.path.join(SRC, 'classes.csv'))))
S = list(csv.DictReader(open(os.path.join(SRC, 'profile_selection.csv'))))
def items(text):
    return re.findall(r'Schema \((\w+)\)(?: has| also| allows|:)[^.]*\.', text)
rows = {}
for r in P:
    for m in re.finditer(r'Schema \((\w+)\):? ([^.;]*(?:;[^.]*)?)\.', r['Issue / divergence']):
        prof, t = m.group(1), m.group(2)
        kind = 'missing' if 'not in the JSON Schema' in t else 'type' if ('objects' in t or 'only strings' in t) else 'card'
        st = next((s for s in S if s['Profile'] == prof and s['Class'] == r['Class'] and s['Property'] == r['Property']), {})
        found = next((x for x in r['Schema text (as found)'].split(' | ') if x.startswith(prof + ':')), '')
        rows.setdefault(prof, []).append((kind, r['Class'], r['Property'], f"{st.get('Min','')}..{st.get('Max','')}", r['Value type'], found.split(': ', 1)[-1], t))
out = ['# Schema comparison: populated rows vs the CDIF 1.1 JSON Schemas', '',
       'Scope: every Profile selection row outside cdifDataStructure (Data Structure was compared earlier). '
       'Source of truth is the IG (D01); the schema finding is written to *Schema text (as found)*, a divergence to *Issue / divergence*, and the row is set to `open`.', '',
       'Notation: `min..max` from the schema = 1 if in `required` (incl. `allOf` required lists), `*` if `type: array`. '
       '"one of a required group" = the property is in an `anyOf` of required lists (e.g. license | conditionsOfAccess); that is a rule, not a cardinality, so it is not flagged. '
       'Alternatives: `$Name` = `$defs` reference, `{type}` = inline object with that @type, `@id` = reference object.', '']
kinds = {'card': 'Cardinality', 'type': 'Value type', 'missing': 'In the IG, not in the schema'}
for prof in ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifManifest', 'cdifCodelist', 'cdifConceptScheme']:
    rr = rows.get(prof, [])
    out += [f'## {prof} ({len(rr)} divergences)', '']
    for k, title in kinds.items():
        sub = [x for x in rr if x[0] == k]
        if not sub: continue
        out += [f'### {title} ({len(sub)})', '', '| Class | Property | IG | IG value type | Schema (as found) |', '|---|---|---|---|---|']
        out += [f'| `{c}` | `{p}` | {ig} | `{vt}` | {fd.replace("|", " \\| ")} |' for _, c, p, ig, vt, fd, _ in sorted(sub, key=lambda x: (x[1], x[2]))]
        out += ['']
    so = [(c['Class'], x.split(': schema-only properties: ')[1]) for c in C for x in c['Schema text (as found)'].split(' | ') if x.startswith(prof + ': schema-only')]
    if so:
        out += ['### In the schema, not in the IG', '', '| Class | Schema-only properties |', '|---|---|'] + [f'| `{c}` | {p} |' for c, p in so] + ['']
open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports', 'schema_comparison.md'), 'w').write('\n'.join(out))
print(sum(len(v) for v in rows.values()))
