"""Comparison with CDIF 1.1 (spec section 6B, CMP-01 to CMP-04; TST-04; REP-05).

    python tools/compare_1_1.py --toolkit <toolkit release> --out <cdifm2t output directory>

Generated side (CMP-02): cdifm2t's own output. Profile membership comes from the scope manifests, multiplicities
from the profile JSON Schemas and the profile shapes graphs, both composed as 1.1 composed the profiles: since D93
the profiles stand alone, so the comparison composes them over the toolkit's 1.1 chain (CHAIN_1_1 in
generator/divergence/common.py: Discovery, Data Description and Manifest on Core; Data Structure on Core, Discovery
and Data Description), as the toolkit's own comparison does.
1.1 side (CMP-03): the toolkit's procedure (generator/divergence: artifacts.py with extract/schema_index.py, and
model_diff.py for the draft profiles), run with the generated side swapped in. GEN-04 binds the tool, not this
script, which is why the comparison is not part of `python -m cdifm2t` (GEN-01: the tool reads only the XMI).

Writes <out>/reports/divergence_vs_1.1.md and divergence_vs_1.1.csv, and returns 0 when the schema, shacl and
profile rows equal those of the toolkit's out/divergence.csv (Area, Kind, Subject, Before, Generated).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

INF = float('inf')
AREAS = ('schema', 'shacl', 'profile')
KNOWN = {   # rows of divergence.csv that the generated output rightly does not reproduce (toolkit findings)
    ('schema', 'schema.key', f'{p} schema:Action schema:queryInput', 'schema:query-input', 'schema:queryInput'):
        'The model keeps the serialized key schema:query-input (IS 5.1, KeyInformation), as 1.1 does; divergence.csv '
        'records a key change because the toolkit compares the UML property name. Toolkit finding, no change in 1.1.'
    for p in ('cdifCore', 'cdifDataDescription', 'cdifDataStructure', 'cdifDiscovery', 'cdifManifest')}
KEY = ('Area', 'Kind', 'Subject', 'Before (draft / 1.1)', 'Generated')


# ---------------------------------------------------------------------------------------------- generated side

class Generated:
    def __init__(self, out: Path, chain: dict[str, list[str]]):
        self.out = out
        self.chain = chain                               # CMP-02: the 1.1 composition (D93: profiles stand alone)
        self.index = json.loads((out / 'entrypoints.json').read_text())
        self.manifests = {p: json.loads((out / 'scope' / f'{p}.scope.json').read_text()) for p in self.index}
        self.curie = {cid: c['curie'] for man in self.manifests.values() for cid, c in man['classes'].items()}
        self.json_tables = {p: self._json(p) for p in self.index}
        self.shacl_tables = {p: self._shacl(p) for p in self.index}

    def deps(self, p: str) -> list[str]:
        return list(self.chain.get(p, []))

    def selected(self, p: str) -> dict[str, list[str]]:
        """(own selection of one profile) class CURIE -> keys, from the scope manifest."""
        out: dict[str, list[str]] = {}
        for c in self.manifests[p]['classes'].values():
            out.setdefault(c['curie'], []).extend(x['key'] for x in c['properties'] if x['max'] != 0)
        return out

    @staticmethod
    def _mult(value: Any, required: bool) -> tuple[int, float]:
        """(min, max) of a JSON Schema value as the profile schema writes it (JS-05)."""
        def arr(s: dict[str, Any]) -> tuple[int, float] | None:
            if s.get('type') == 'array':
                return s.get('minItems', 0), s.get('maxItems', INF)
            if s.get('type') == 'object' and '@list' in s.get('required', []):
                lst = s['properties']['@list']
                return lst.get('minItems', 0), lst.get('maxItems', INF)
            return None
        if value is False:
            return 0, 0
        forms = [value] + list(value.get('anyOf', [])) if isinstance(value, dict) else [value]
        arrays = [a for a in (arr(f) for f in forms if isinstance(f, dict)) if a is not None]
        lo = 1 if required else 0
        if arrays:
            lo = max(lo, arrays[0][0]) if required else 0
            return lo, max(a[1] for a in arrays)
        return lo, 1

    def _json(self, p: str) -> dict[tuple[str, str], tuple[int, float]]:
        doc = json.loads((self.out / f'{p}.schema.json').read_text())
        out = {}
        for cid, c in self.manifests[p]['classes'].items():
            d = doc['$defs'].get(cid)
            for x in c['properties']:
                k = x['key']
                if d is not None and k in d.get('properties', {}):
                    out[(c['curie'], k)] = self._mult(d['properties'][k], k in d.get('required', []))
                else:                                    # abstract class: no $defs entry (copy-down), as the manifest says
                    out[(c['curie'], k)] = (x['min'], INF if x['max'] == '*' else x['max'])
        return out

    def _shacl(self, p: str) -> dict[tuple[str, str], tuple[int, float]]:
        from rdflib import Graph, Namespace, URIRef
        sh = Namespace('http://www.w3.org/ns/shacl#')
        g = Graph().parse(self.out / f'{p}.shacl.ttl', format='turtle')
        base = self.index[p]['shapeGraphs'][0]
        ctx = json.loads((self.out / f'{p}.context.jsonld').read_text())['@context']
        out = {}
        for cid, c in self.manifests[p]['classes'].items():
            shape = URIRef(f'{base}#{cid.replace(".", "_")}')
            counts: dict[str, tuple[int, float]] = {}
            for ps in g.objects(shape, sh.property):
                path = g.value(ps, sh.path)
                if not isinstance(path, URIRef):
                    continue
                key = next((f'{pre}:{str(path)[len(ns):]}' for pre, ns in sorted(ctx.items(), key=lambda x: -len(x[1]))
                            if str(path).startswith(ns)), str(path))
                mn, mx = g.value(ps, sh.minCount), g.value(ps, sh.maxCount)
                counts[key] = (int(mn) if mn is not None else 0, int(mx) if mx is not None else INF)
            for x in c['properties']:
                k = x['key']
                out[(c['curie'], k)] = counts.get(k, (x['min'], INF if x['max'] == '*' else x['max']))
        return out

    def composed(self, p: str, kind: str) -> tuple[dict[tuple[str, str], dict[str, Any]], set[str]]:
        """CMP-02: (class, key) -> {'min', 'max', 'row'} composed over the closure (conjunction: tightest wins)."""
        tables = self.json_tables if kind == 'json' else self.shacl_tables
        out: dict[tuple[str, str], dict[str, Any]] = {}
        classes: set[str] = set()
        for q in [p] + self.deps(p):
            classes |= set(self.selected(q))
            for k, (lo, hi) in tables[q].items():
                e = out.setdefault(k, {'min': lo, 'max': hi, 'row': None})
                e['min'], e['max'] = max(e['min'], lo), min(e['max'], hi)
        return {k: v for k, v in out.items() if v['max'] != 0}, classes


# ---------------------------------------------------------------------------------------------- comparison

def run(toolkit: Path, out: Path) -> tuple[list[dict[str, str]], list[dict[str, str]], dict[str, Any]]:
    sys.path.insert(0, str(toolkit))
    import generator.divergence.artifacts as artifacts_module
    from generator.divergence.artifacts import Artifacts
    from generator.divergence.common import CHAIN_1_1
    from generator.divergence.draft import read
    from generator.divergence.model_diff import ModelDiff
    from generator.divergence.report import DRAFT
    from generator.load import Workbook

    # CMP-03: 1.1 keys are translated by the "1.1 key" column and the D05 OWL-Time renames only. The toolkit's table
    # also renames schema:query-input, which IS 5.1 (KeyInformation) keeps as the serialized key.
    artifacts_module.RENAMES = {k: v for k, v in artifacts_module.RENAMES.items() if k.startswith('time:')}
    gen = Generated(out, CHAIN_1_1)
    wb = Workbook()

    class Wb:
        """The workbook for everything on the 1.1 and draft side; the selection from cdifm2t's output."""
        def __getattr__(self, name: str) -> Any:
            return getattr(wb, name)

        def selected(self, p: str) -> dict[str, list[str]]:
            return gen.selected(p)
    proxy = Wb()

    class Art(Artifacts):
        def compare_schemas(self) -> None:
            self.compose = lambda p: gen.composed(p, 'json')
            super().compare_schemas()

        def compare_shacl(self) -> None:
            self.compose = lambda p: gen.composed(p, 'shacl')
            super().compare_shacl()

    art = Art(proxy)  # type: ignore[arg-type]
    diffs = art.run()
    md = ModelDiff(proxy, read(DRAFT))  # type: ignore[arg-type]
    md.map_classes()
    md.compare_profiles()
    diffs += md.out
    ours = [d.row() for d in diffs if d.area in AREAS]
    with open(toolkit / 'out' / 'divergence.csv', encoding='utf-8') as fh:
        theirs = [r for r in csv.DictReader(fh) if r['Area'] in AREAS]
    return ours, theirs, {'unassigned': art.unassigned}


def key(r: dict[str, str]) -> tuple[str, ...]:
    return tuple(r[k] for k in KEY)


def report(ours: list[dict[str, str]], theirs: list[dict[str, str]], extra: dict[str, Any], out: Path) -> tuple[str, int]:
    a, b = Counter(map(key, ours)), Counter(map(key, theirs))
    only_ours, only_theirs = a - b, b - a
    known = Counter({k: v for k, v in only_theirs.items() if k in KNOWN})
    only_theirs -= known
    by_area = Counter(r['Area'] for r in ours)
    lines = ['# Divergence from CDIF 1.1 (REP-05, CMP-01 to CMP-04)', '',
             ('Generated side: this output (scope manifests, profile JSON Schemas, profile shapes). 1.1 side and draft '
              'profiles: the toolkit procedure. Each row is matched against the toolkit\'s `out/divergence.csv` '
              '(Area, Kind, Subject, Before, Generated).'), '',
             '| Area | Rows | Matched |', '| --- | --- | --- |']
    for area in AREAS:
        n = by_area[area]
        miss = sum(v for k, v in only_ours.items() if k[0] == area)
        lines.append(f'| {area} | {n} | {n - miss} |')
    lines += ['', (f'Rows of divergence.csv (these areas): {sum(b.values())}; generated: {sum(a.values())}; '
                   f'not matched: {sum(only_ours.values())} generated, {sum(only_theirs.values())} in divergence.csv; '
                   f'{sum(known.values())} rows of divergence.csv explained as toolkit findings.'), '']
    if only_ours:
        lines += ['## Differences without a row in divergence.csv', '',
                  'Each is a tool error or a missing decision (REP-05).', '',
                  '| Area | Kind | Subject | 1.1 | Generated |', '| --- | --- | --- | --- | --- |']
        lines += [f'| {" | ".join(k)} |' for k in sorted(only_ours.elements())]
        lines.append('')
    if known:
        lines += ['## Rows of divergence.csv explained as toolkit findings', '',
                  '| Area | Kind | Subject | 1.1 | Generated | Explanation |', '| --- | --- | --- | --- | --- | --- |']
        lines += [f'| {" | ".join(k)} | {KNOWN[k]} |' for k in sorted(known.elements())]
        lines.append('')
    if only_theirs:
        lines += ['## Rows of divergence.csv the generated output does not reproduce', '',
                  '| Area | Kind | Subject | 1.1 | Generated |', '| --- | --- | --- | --- | --- |']
        lines += [f'| {" | ".join(k)} |' for k in sorted(only_theirs.elements())]
        lines.append('')
    lines += ['## Below the granularity of divergence.csv (for review, CMP-04)', '',
              ('Value types, rules, targets and SHACL terms are not compared row by row. The rules per target are in '
               '`rule_coverage.csv`. 1.1 nodes and shapes the procedure could not assign to a class:'), '']
    for where, items in sorted(extra['unassigned'].items()):
        lines.append(f'- {where}: {len(items)} ({", ".join(sorted(set(items))[:8])}{", ..." if len(set(items)) > 8 else ""})')
    rep = out / 'reports'
    rep.mkdir(parents=True, exist_ok=True)
    (rep / 'divergence_vs_1.1.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    with open(rep / 'divergence_vs_1.1.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(ours[0]) + ['In divergence.csv'] if ours else list(KEY))
        w.writeheader()
        seen = Counter(map(key, theirs))
        for r in ours:
            k = key(r)
            w.writerow({**r, 'In divergence.csv': 'yes' if seen[k] > 0 else 'NO'})
            seen[k] -= 1
    return '\n'.join(lines), sum(only_ours.values()) + sum(only_theirs.values())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--toolkit', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path, help='cdifm2t output directory')
    a = ap.parse_args(argv)
    ours, theirs, extra = run(a.toolkit.resolve(), a.out)
    _, n = report(ours, theirs, extra, a.out)
    print(f'{len(ours)} generated rows, {len(theirs)} in divergence.csv, {n} not matched; '
          f'report in {a.out / "reports" / "divergence_vs_1.1.md"}')
    return 0 if n == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
