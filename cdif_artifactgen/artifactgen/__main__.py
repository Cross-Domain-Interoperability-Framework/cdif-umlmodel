"""python3 -m artifactgen [--out DIR] [--no-compare]

Writes, per profile, from the resolved workbook model (never from the XMI; D86 option c, prototype):
  <profile>.schema.json        JSON Schema 2020-12 profile artifact
  <profile>.shacl.ttl          SHACL shapes graph <conformsTo>/shapes
  models/<profile>.py          Pydantic v2 module (+ models/cdif_runtime.py)
and, unchanged from generator/divergence/entrypoints.py, the D75 entry points and the unselected-properties reports
(<profile>.unselected.schema.json, D88; undeclared profile content, D91), so that the folder can be validated against as is. Then the comparison with the 1.1 artifacts (compare.py) and the reports:
  artifact_report.md (assumptions, findings, rule and record matrices), artifact_divergence.md / .csv,
  artifact_trace.csv, rule_coverage.csv, coverage.json
Deterministic: sorted keys, no dates.
"""
from __future__ import annotations
import argparse, csv, json, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from artifactgen.resolved import ResolvedModel  # noqa: E402
from artifactgen import jsonschema_writer, shacl_writer, pydantic_writer  # noqa: E402
from generator.divergence.entrypoints import write_entrypoints  # noqa: E402


def generate(rm: ResolvedModel, out: str) -> dict:
    os.makedirs(os.path.join(out, 'models'), exist_ok=True)
    res = {'trace': [], 'rules': [], 'files': []}
    for p in rm.profiles:
        js, jw = jsonschema_writer.write(rm, p)
        with open(os.path.join(out, f'{p}.schema.json'), 'w', encoding='utf-8') as fh:
            json.dump(js, fh, indent=2, ensure_ascii=False); fh.write('\n')
        ttl, sw = shacl_writer.write(rm, p)
        with open(os.path.join(out, f'{p}.shacl.ttl'), 'w', encoding='utf-8') as fh:
            fh.write(ttl)
        py, pw = pydantic_writer.write(rm, p, jw)
        with open(os.path.join(out, 'models', f'{p}.py'), 'w', encoding='utf-8') as fh:
            fh.write(py)
        for target, w, f in (('JSON Schema', jw, f'{p}.schema.json'), ('SHACL', sw, f'{p}.shacl.ttl'), ('Pydantic', pw, f'models/{p}.py')):
            res['trace'] += [{'Profile': p, 'Target': target, 'File': f, 'Element': e, 'Kind': k, 'Origin': o} for e, k, o in w.trace]
            res['rules'] += [{'Profile': p, 'Target': target, 'Rule': r['rule'], 'Class': r['class'], 'How': r['how']} for r in w.rule_report]
        res['files'] += [f'{p}.schema.json', f'{p}.shacl.ttl', f'models/{p}.py']
    shutil.copy(os.path.join(HERE, 'runtime', 'cdif_runtime.py'), os.path.join(out, 'models', 'cdif_runtime.py'))
    open(os.path.join(out, 'models', '__init__.py'), 'w').close()
    res['files'] += write_entrypoints(rm.wb, out)
    for name, rows in (('artifact_trace.csv', res['trace']), ('rule_coverage.csv', res['rules'])):
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'artifacts'))
    ap.add_argument('--no-compare', action='store_true')
    a = ap.parse_args(argv)
    t = time.time()
    rm = ResolvedModel()
    res = generate(rm, a.out)
    print(f'wrote {len(res["files"])} files to {a.out} ({time.time() - t:.1f} s)')
    if not a.no_compare:
        from artifactgen.compare import run_compare
        summary = run_compare(rm, a.out)
        print(summary)
        from artifactgen.report import write as write_report
        write_report(rm, a.out, summary)
        print(f'report: {os.path.join(a.out, "artifact_report.md")}')


if __name__ == '__main__':
    main()
