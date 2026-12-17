"""Write all artifacts of phase 1 into the output directory (OUT-01) and the reports (section 8)."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from .context import context
from .jsonschema.common import dump
from .jsonschema.entry import entry_schema, unselected_schema
from .jsonschema.profile import profile_schema
from .model import Model
from .pydantic.writer import write_package
from .scope import write_manifests
from .shacl.entry import entry_shacl
from .shacl.profile import profile_shapes

TARGETS = ('scope', 'jsonschema', 'shacl', 'context', 'pydantic')


def entrypoints_index(m: Model) -> dict[str, Any]:
    """`entrypoints.json`, the structure of the reference set (OUT catalogue); each profile stands alone (D93)."""
    out = {}
    for pr in m.profiles.values():
        out[pr.id] = {'conformsTo': pr.conforms_to,
                      'jsonSchemaEntry': f'{pr.id}.entry.schema.json', 'jsonSchemas': [f'{p}.schema.json' for p in pr.closure],
                      'roots': [m.classifiers[r].curie for r in pr.roots], 'shaclEntry': f'{pr.id}.entry.shacl.ttl',
                      'shapeGraphs': [f'{m.profiles[p].conforms_to}/shapes' for p in pr.closure],
                      'title': pr.title, 'unselectedReport': f'{pr.id}.unselected.schema.json',
                      'version': '.'.join(m.release)}
    return dict(sorted(out.items()))


def composites_index(m: Model) -> dict[str, Any]:
    """`composites.json`, the composite profiles of the reference set (OUT catalogue, D92, D93), model order."""
    out = {}
    for co in m.composites.values():
        out[co.id] = {'conformsTo': [m.profiles[p].conforms_to for p in co.members], 'entryIri': co.entry_iri,
                      'jsonSchemaEntry': f'{co.id}.entry.schema.json', 'jsonSchemas': [f'{p}.schema.json' for p in co.members],
                      'members': co.members, 'profiles': co.closure, 'roots': [m.classifiers[r].curie for r in co.roots],
                      'shaclEntry': f'{co.id}.entry.shacl.ttl',
                      'shapeGraphs': [f'{m.profiles[p].conforms_to}/shapes' for p in co.members],
                      'title': co.title, 'unselectedReport': f'{co.id}.unselected.schema.json', 'version': '.'.join(m.release)}
    return out


def write_all(m: Model, out: Path, targets: list[str]) -> tuple[list[Path], list[str]]:
    """The artifacts of the targets; returns the files and the warnings (REP-07: profile::Class::item)."""
    written: list[Path] = []
    warnings: list[str] = []
    coverage: list[list[str]] = []      # profile, target, rule, class, outcome, reason
    if 'scope' in targets:
        written += write_manifests(m, out)
    for pr in m.profiles.values():
        if 'jsonschema' in targets:
            s, cov = profile_schema(m, pr)
            dump(s, out / f'{pr.id}.schema.json')
            dump(entry_schema(m, pr), out / f'{pr.id}.entry.schema.json')
            dump(unselected_schema(m, pr), out / f'{pr.id}.unselected.schema.json')      # JS-12, D88
            written += [out / f'{pr.id}.schema.json', out / f'{pr.id}.entry.schema.json', out / f'{pr.id}.unselected.schema.json']
            coverage += [[pr.id, 'jsonschema', *c] for c in cov]
        if 'shacl' in targets:
            ttl, cov = profile_shapes(m, pr)
            (out / f'{pr.id}.shacl.ttl').write_text(ttl, encoding='utf-8')
            (out / f'{pr.id}.entry.shacl.ttl').write_text(entry_shacl(m, pr), encoding='utf-8')
            written += [out / f'{pr.id}.shacl.ttl', out / f'{pr.id}.entry.shacl.ttl']
            coverage += [[pr.id, 'shacl', *c] for c in cov]
        if 'context' in targets:
            dump(context(m, pr), out / f'{pr.id}.context.jsonld')
            written.append(out / f'{pr.id}.context.jsonld')
    for co in m.composites.values():                  # D93: the entry points of the composite profiles
        if 'jsonschema' in targets:
            dump(entry_schema(m, co), out / f'{co.id}.entry.schema.json')
            dump(unselected_schema(m, co), out / f'{co.id}.unselected.schema.json')
            written += [out / f'{co.id}.entry.schema.json', out / f'{co.id}.unselected.schema.json']
        if 'shacl' in targets:
            (out / f'{co.id}.entry.shacl.ttl').write_text(entry_shacl(m, co), encoding='utf-8')
            written.append(out / f'{co.id}.entry.shacl.ttl')
    if 'pydantic' in targets:
        files, py_cov, notes, py_warnings = write_package(m, out)
        warnings += py_warnings
        written += files
        coverage += py_cov
        rep = out / 'reports'
        rep.mkdir(parents=True, exist_ok=True)
        lines = ['# Pydantic notes (PY-04, RT-09)', '']
        for pid, ns in sorted(notes.items()):
            lines += [f'## {pid}', ''] + ([f'- {n}' for n in ns] or ['- none']) + ['']
        (rep / 'pydantic_notes.md').write_text('\n'.join(lines), encoding='utf-8')
        written.append(rep / 'pydantic_notes.md')
    if 'jsonschema' in targets or 'shacl' in targets:
        dump(entrypoints_index(m), out / 'entrypoints.json')
        dump(composites_index(m), out / 'composites.json')
        written += [out / 'entrypoints.json', out / 'composites.json']
    if coverage:
        rep = out / 'reports'
        rep.mkdir(parents=True, exist_ok=True)
        with open(rep / 'rule_coverage.csv', 'w', newline='', encoding='utf-8') as fh:     # REP-03
            w = csv.writer(fh)
            w.writerow(['profile', 'target', 'rule', 'class', 'outcome', 'reason'])
            for row in sorted(coverage):
                w.writerow(row)
        written.append(rep / 'rule_coverage.csv')
    return written, warnings

