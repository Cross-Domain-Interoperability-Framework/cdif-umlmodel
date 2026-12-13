"""Command line (NF-02): python -m cdifm2t --model cdif-model.xmi --out <dir> [--targets ...]

Phase 1 targets: scope manifests (RM-10), JSON Schema (section 4), SHACL (section 5), JSON-LD context (CTX),
Pydantic (section 6, `cdif_models/`). Reports go to reports/: run (REP-01), unmapped (REP-02), rule coverage (REP-03),
trace (REP-04) and, with --previous, the divergence from the previous run (REP-06). The comparison with 1.1 (REP-05)
needs the toolkit and runs as `tools/compare_1_1.py` (TST-04, CMP-03; GEN-01 keeps the tool to the XMI).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from . import SPEC_VERSION, __version__
from .reader import InputError, read
from .reports import divergence_vs_previous, write_trace, write_unmapped
from .resolve import ModelError, Resolver
from .write import TARGETS, write_all


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog='cdifm2t', description='CDIF artifacts from the CDIF UML model')
    ap.add_argument('--model', required=True, help='cdif-model.xmi')
    ap.add_argument('--out', required=True, help='output directory (OUT-01)')
    ap.add_argument('--targets', default=','.join(TARGETS), help='comma-separated: ' + ', '.join(TARGETS))
    ap.add_argument('--previous', help='output directory of the previous run, for reports/divergence_vs_previous.md (REP-06)')
    args = ap.parse_args(argv)
    targets = [t.strip() for t in args.targets.split(',') if t.strip()]
    unknown = [t for t in targets if t not in TARGETS]
    if unknown:
        ap.error(f'unknown target(s): {", ".join(unknown)}')
    out = Path(args.out)
    t0 = time.time()
    try:
        doc = read(args.model)
        m = Resolver(doc).resolve()
    except InputError as e:
        print(f'invalid input: {e}', file=sys.stderr)
        return 2
    except ModelError as e:
        print(f'error: {e}', file=sys.stderr)
        return 1
    written: list[Path] = []
    files, warnings = write_all(m, out, targets)
    written += files
    rep = out / 'reports'
    rep.mkdir(parents=True, exist_ok=True)
    written.append(write_unmapped(doc, m, out))
    trace, untraced = write_trace(m, out, targets)
    written.append(trace)
    if args.previous:
        (rep / 'divergence_vs_previous.md').write_text(divergence_vs_previous(out, Path(args.previous)), encoding='utf-8')
        written.append(rep / 'divergence_vs_previous.md')
    errors = [f'trace: {untraced} artifact element(s) not traced to an xmi:id or decision (REP-04)'] if untraced else []
    lines = ['# cdifm2t run', '', f'- tool version: {__version__}', f'- specification version: {SPEC_VERSION}',
             f'- model: {args.model}', f'- model release: {".".join(m.release)} ({m.title})',
             f'- started: {time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0))}, duration {time.time() - t0:.1f} s',
             f'- targets: {", ".join(targets)}', '', '## Counts', '',
             f'- classifiers: {len(m.classifiers)}, properties: {len(m.properties)}, rules: {len(m.rules)}, profiles: {len(m.profiles)}',
             f'- files written: {len(written)}', '', '## Errors', ''] + ([f'- {x}' for x in errors] or ['none']) + \
        ['', '## Warnings', ''] + ([f'- {w}' for w in m.warnings + warnings] or ['none'])
    (rep / 'run.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'{len(written)} files written to {out}')
    for x in errors:
        print(f'error: {x}', file=sys.stderr)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
