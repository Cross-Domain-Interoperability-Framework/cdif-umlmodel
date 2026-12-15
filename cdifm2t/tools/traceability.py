"""Generate spec/traceability.csv (CHG-05): requirement -> decisions, fixtures, records, code, tests, status.

Usage: python tools/traceability.py [repo root]
A requirement counts as implemented when a module of cdifm2t/ cites its ID, and as tested when a test cites it.
"""
import csv
import glob
import json
import os
import pathlib
import re
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec_dir = os.path.join(root, 'spec')
md = pathlib.Path(spec_dir, 'SPECIFICATION.md').read_text(encoding='utf-8')
section = None; reqs = []
for line in md.splitlines():
    if line.startswith('## '):
        section = line[3:].strip()
    m = re.match(r'\| ((?:GEN|OUT|RM|JS|SH|PY|RT|CTX|TXT|CMP|DOC|REP|NF|TST|CHG)-\d+) \| (.*) \|$', line)
    if m:
        text = m.group(2)
        reqs.append((m.group(1), section, text))
# decisions register: Q -> affects
qaff = {}
for line in md.splitlines():
    m = re.match(r'\| (Q-\d+) \| .* \| ([^|]*) \| (Agreed|Open|Changed) \|$', line)
    if m:
        qaff[m.group(1)] = m.group(2)
files = {}
for kind in ('fixtures/rules', 'records'):
    for p in sorted(glob.glob(os.path.join(spec_dir, kind, '*.json'))):
        files[pathlib.Path(os.path.relpath(p, spec_dir)).as_posix()] = pathlib.Path(p).read_text(encoding='utf-8')
def cites(folder):
    out = {}
    for p in sorted(glob.glob(os.path.join(root, folder, '**', '*.py'), recursive=True)):
        if '_vendor' in p:
            continue
        for i, line in enumerate(pathlib.Path(p).read_text(encoding='utf-8').splitlines(), 1):
            for rid in set(re.findall(r'\b(?:GEN|OUT|RM|JS|SH|PY|RT|CTX|TXT|CMP|DOC|REP|NF|TST|CHG)-\d+\b', line)):
                out.setdefault(rid, []).append(f'{pathlib.Path(os.path.relpath(p, root)).as_posix()}:{i}')
    return out
code_cites, test_cites = cites('cdifm2t'), cites('tests')
for rid, locs in cites('tools').items():
    if not os.path.basename(locs[0]).startswith('traceability'):
        code_cites.setdefault(rid, []).extend(locs)
blanket = {'RT-11': [f for f in files if f.startswith('fixtures')], 'TST-08': [f for f in files if f.startswith('fixtures')]}
for f, t in files.items():
    if f.startswith('records'):
        d = json.loads(t)
        for c in d['covers']:
            m = re.match(r'(TST-\d+)', c)
            if m:
                blanket.setdefault(m.group(1), []).append(f)
with open(os.path.join(spec_dir, 'traceability.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['requirement', 'section', 'statement', 'decisions', 'questions', 'fixtures', 'records', 'code', 'tests', 'status'])
    for rid, sec, text in reqs:
        plain = re.sub(r'[*`]', '', text)
        dec = sorted(set(re.findall(r'\bD\d{2}\b', text)), key=lambda x: int(x[1:]))
        qs = set(re.findall(r'\bQ-\d+\b', text)) | {q for q, a in qaff.items() if rid in a}
        hits = [f for f, t in files.items() if re.search(r'\b' + re.escape(rid) + r'\b', t)] + blanket.get(rid, [])
        fx = sorted({os.path.basename(f)[:-5] for f in hits if f.startswith('fixtures')})
        rc = sorted({os.path.basename(f)[:-5] for f in hits if f.startswith('records')})
        code = code_cites.get(rid, [])
        tests = test_cites.get(rid, [])
        status = 'tested' if code and tests else 'implemented' if code else 'test data' if fx or rc else 'specified'
        w.writerow([rid, sec, plain[:160] + ('…' if len(plain) > 160 else ''), ' '.join(dec), ' '.join(sorted(qs, key=lambda x: int(x[2:]))),
                    ' '.join(fx), ' '.join(rc), ' '.join(sorted(set(code))[:6]), ' '.join(sorted(set(tests))[:6]), status])
print(len(reqs), 'requirements written to', os.path.join(spec_dir, 'traceability.csv'))
