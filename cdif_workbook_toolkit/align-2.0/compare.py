"""Compare the model in workbook_src/ with the CDIF 2.0 JSON Schemas and SHACL in align-2.0/inputs/ (fetch_inputs.py),
classify each difference with review_map.csv and the review verdicts (review_rows.csv, extract_review.py), and write
align-2.0/out/diffs.csv and align-2.0/report.md.

The comparison is generator/divergence/artifacts.py, the one Stage 6 runs against the 1.1 files, in its 2.0 reading
(schema_index.V2_READING, Artifacts.inherit): an array alternative counts as array, if / not blocks are conditions,
a class's node includes its ancestors' nodes. It compares properties, multiplicities and keys. Stage 2 (values.py)
adds the value types, formats, patterns and enumerations of the properties both sides have.

Usage (from cdif_workbook_toolkit/):  python align-2.0/compare.py
"""
import csv, glob, os, re, sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'extract'))
import schema_index  # noqa: E402
from generator.load import load  # noqa: E402
from generator.divergence.artifacts import Artifacts  # noqa: E402
from values import Values  # noqa: E402

DISPOSITIONS = OrderedDict([
    ('ALIGN', 'Change the toolkit to 2.0: the review rejected the toolkit change, or 2.0 implemented an accepted one differently'),
    ('ALIGN-NEW', 'Change the toolkit to 2.0: a 2.0 change no review row covers, not yet confirmed (once confirmed: ALIGN)'),
    ('KEEP', 'Keep the toolkit: the review row is DISCUSS or open'),
    ('2.0-GAP', 'No toolkit change: the toolkit and the 2.0 JSON Schema agree; the 2.0 SHACL does not check it'),
    ('2.0-FIX', 'No toolkit change: the review accepted the toolkit, or 2.0 is inconsistent; to report to mBB'),
    ('SAME', 'No toolkit change: 2.0 has the same rule (other_map.csv only)'),
    ('TOOLKIT-ONLY', 'No toolkit change: an optional toolkit property 2.0 does not declare (the 2.0 schemas are open)'),
    ('NO-CHANGE-MODEL', 'No toolkit change: the same constraint, modelled differently (inheritance, subclass nodes)'),
    ('NO-CHANGE-TOOL', 'No toolkit change: a reading the comparison gets wrong'),
    ('UNMAPPED', 'Not classified yet'),
])


def diffs():
    schema_index.V2_READING = True
    a = Artifacts(load(None), os.path.join(HERE, 'inputs'))
    a.inherit = True
    return a.run() + Values(a).run(), a.unassigned


def match(rules, kind, cls, prop):
    for r in rules:
        if r['Class'] not in ('*', cls):
            continue
        if r['Property'] != '*' and r['Property'] != prop:
            continue
        k = r['Kind']
        if k not in ('*', kind) and not (k.endswith('*') and kind.startswith(k[:-1])):
            continue
        return r
    return None


def main():
    rules = list(csv.DictReader(open(os.path.join(HERE, 'review_map.csv'), encoding='utf-8')))
    review = {r['ID']: r for r in csv.DictReader(open(os.path.join(HERE, 'review_rows.csv'), encoding='utf-8'))}
    ds, unassigned = diffs()
    rows = []
    for d in ds:
        prof, _, rest = d.subject.partition(' ')
        cls, _, prop = rest.partition(' ')
        r = match(rules, d.kind, cls, prop)
        ids = [i for i in (r['Review'].split(';') if r and r['Review'] else []) if i]
        rows.append({'Profile': prof, 'Kind': d.kind, 'Class': cls, 'Property': prop, '2.0': d.draft, 'Toolkit': d.generated,
                     'Disposition': r['Disposition'] if r else 'UNMAPPED', 'Review': ';'.join(ids),
                     'Verdict': ';'.join(review[i]['Verdict'] if i in review else '?' for i in ids),
                     'Proposed change': r['Proposed change'] if r else '', 'Note': (r['Note'] if r else '') or d.note})
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'diffs.csv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # one line per (kind, class, property), with the profiles it occurs in
    uniq = OrderedDict()
    for x in rows:
        e = uniq.setdefault((x['Kind'], x['Class'], x['Property']), dict(x, Profile=[]))
        e['Profile'].append(x['Profile'].replace('cdif', ''))
    other = others()
    used = {i for x in rows + other for i in x['Review'].split(';') if i}
    write_report(uniq, review, used, unassigned, other)
    c = Counter(x['Disposition'] for x in uniq.values())
    print(f'{len(rows)} differences, {len(uniq)} unique:', ', '.join(f'{k} {c[k]}' for k in DISPOSITIONS if c[k]))
    print(f'{len(other)} other items:', ', '.join(f'{k} {v}' for k, v in Counter(x['Disposition'] for x in other).items()))
    for missing in sorted({i for r in rules + other for i in r['Review'].split(';') if i} - set(review)):
        print('review_map.csv names an unknown review ID:', missing)


def others():
    """other_map.csv: what is not one class property (conformance URIs, the cdi: namespace, rules), with the toolkit
    and 2.0 values filled in from workbook_src/ and the inputs."""
    src = os.path.join(ROOT, 'workbook_src')
    text = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(HERE, 'inputs', '*', '*.*')))
    profiles = list(csv.DictReader(open(os.path.join(src, 'profiles.csv'), encoding='utf-8')))
    ns = {r['Prefix']: r['Namespace IRI'] for r in csv.DictReader(open(os.path.join(src, 'namespaces.csv'), encoding='utf-8'))}
    rules = {r['ID']: r for r in csv.DictReader(open(os.path.join(src, 'rules.csv'), encoding='utf-8'))}
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, 'other_map.csv'), encoding='utf-8')):
        it = r['Item']
        if it == 'conformsTo':
            tk = ', '.join(sorted({p['conformsTo'].rsplit('/', 1)[-1] for p in profiles}))
            v2 = ', '.join(sorted(set(re.findall(r'w3id\.org/cdif/(?:core|discovery|data_description|data_structure|codelist|'
                                                 r'conceptscheme|manifest)/([0-9.]+)', text))))
        elif it == 'cdi namespace':
            tk = ns['cdi']
            v2 = ', '.join(sorted(set(re.findall(r'https?://ddialliance\.org/Specification/DDI-CDI/[0-9.]+/RDF/', text))))
        elif it in rules:
            tk, v2 = f"{rules[it]['Severity']}, {rules[it]['Status']}: {rules[it]['Description']}", ''
        else:
            tk, v2 = 'not in rules.csv', ''
        out.append(dict(r, Toolkit=tk, **{'2.0': v2}))
    return out


def esc(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')


def write_report(uniq, review, used, unassigned, other):
    src = open(os.path.join(HERE, 'inputs', 'SOURCES.md'), encoding='utf-8').read().split('\n', 2)[2].strip()
    by = OrderedDict((k, []) for k in DISPOSITIONS)
    for x in uniq.values():
        by[x['Disposition']].append(x)
    L = ['# Toolkit model vs CDIF 2.0: differences and dispositions', '',
         'Generated by `python align-2.0/compare.py`; every difference, per profile, is in `out/diffs.csv`. '
         'Edit `review_map.csv` to change a disposition, then run it again.', '',
         '## Inputs', '', src, '',
         'Review verdicts: `review_rows.csv`, from `docs/CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx` '
         '(`extract_review.py`).', '',
         '## Summary', '', '| Disposition | Meaning | Lines |', '|---|---|---|']
    for k, meaning in DISPOSITIONS.items():
        if by[k]:
            L.append(f'| {k} | {meaning} | {len(by[k])} |')
    L += ['', 'A line is one (kind, class, property); Profiles lists where it occurs. Kinds: schema.missing (the toolkit '
          'has it, 2.0 does not), schema.extra (2.0 has it, the toolkit does not), schema.multiplicity, schema.key, '
          'schema.class (a selected class with no node of its own in 2.0), shacl.*, and from stage 2 value.reference, '
          'value.object, value.literal, value.format, value.enum (see values.py; 2.0 and Toolkit list the value atoms, '
          'object @type values in brackets).', '']
    for k, meaning in DISPOSITIONS.items():
        if not by[k]:
            continue
        L += [f'## {k} ({len(by[k])})', '', meaning + '.', '',
              '| Class | Property | Kind | 2.0 | Toolkit | Profiles | Review | Proposed change / note |', '|---|---|---|---|---|---|---|---|']
        for x in sorted(by[k], key=lambda x: (x['Class'], x['Property'], x['Kind'])):
            rv = ', '.join(f'{i} {review[i]["Verdict"]}' if i in review else i for i in x['Review'].split(';') if i)
            text = x['Proposed change'] + (' — ' if x['Proposed change'] and x['Note'] else '') + x['Note']
            L.append('| ' + ' | '.join(esc(v) for v in (x['Class'], x['Property'], x['Kind'], x['2.0'], x['Toolkit'],
                                                         ','.join(x['Profile']), rv, text)) + ' |')
        L.append('')
    L += ['## Conformance URIs, namespaces and rules', '',
          'From `other_map.csv` (edited by hand); Toolkit and 2.0 are filled in from `workbook_src/` and the inputs.', '',
          '| Item | Disposition | Toolkit | 2.0 | Review | Proposed change / note |', '|---|---|---|---|---|---|']
    for x in other:
        rv = ', '.join(f'{i} {review[i]["Verdict"]}' if i in review else i for i in x['Review'].split(';') if i)
        text = x['Proposed change'] + (' — ' if x['Proposed change'] and x['Note'] else '') + x['Note']
        L.append('| ' + ' | '.join(esc(v) for v in (x['Item'], x['Disposition'], x['Toolkit'], x['2.0'], rv, text)) + ' |')
    L += ['']
    L += ['## Review rows with no difference', '',
          'No difference and no item in other_map.csv cites these rows: the toolkit and 2.0 agree on them (most were '
          'accepted and are in both), or the difference is one the comparison cannot see (see README.md).', '',
          '| ID | Verdict | Topic |', '|---|---|---|']
    for i, r in review.items():
        if i not in used and not i.startswith('A'):
            L.append(f'| {i} | {r["Verdict"]} | {esc(r["Topic"][:120])} |')
    L += ['', '## 2.0 nodes the comparison could not assign to a class', '']
    for k, v in sorted(unassigned.items()):
        L.append(f'- {k} ({len(v)}): ' + ', '.join(f'`{x}`' for x in v))
    with open(os.path.join(HERE, 'report.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
