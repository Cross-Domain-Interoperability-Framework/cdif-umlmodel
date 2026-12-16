"""Reports (section 8): REP-01, REP-02, REP-04, REP-06 and the run time (NF-04)."""
import csv
import json
import shutil
import time
from collections import Counter
from pathlib import Path

import pytest

from cdifm2t.__main__ import main
from cdifm2t.reader import read
from cdifm2t.reports import UNTRACED, divergence_vs_previous, unmapped

from .conftest import MODEL


@pytest.fixture(scope='session')
def run(tmp_path_factory) -> tuple[Path, float]:
    d = tmp_path_factory.mktemp('rep')
    t = time.time()
    assert main(['--model', str(MODEL), '--out', str(d)]) == 0
    return d, time.time() - t


def rows(p: Path) -> list[dict[str, str]]:
    with open(p, encoding='utf-8') as fh:
        return list(csv.DictReader(fh))


def test_run_time(run):                                               # NF-04, NF-03 (one run, all targets)
    assert run[1] < 60


def test_run_report(run):                                             # REP-01
    text = (run[0] / 'reports' / 'run.md').read_text()
    assert 'model release: 2.0' in text and 'specification version' in text and '## Errors\n\nnone' in text
    assert '- cdifCodelist::Concept::ruleCL02: graph-only' in text      # REP-07: profile::Class::item


def test_unmapped_accounts_for_every_element(model):                  # REP-02, GEN-06
    doc = read(MODEL)
    rs = unmapped(doc, model)
    reasons = Counter(r[6].split(':')[0].split(' (')[0] for r in rs if r[0] == 'unmapped')
    assert not [r for r in rs if r[6] == 'not mapped'], 'every unmapped element has a reason'
    kinds = Counter(r[2] for r in rs if r[0] == 'unmapped')
    assert set(kinds) <= {'uml:Property', 'uml:Comment', 'uml:Dependency'}, kinds
    assert kinds['uml:Property'] == sum(1 for e in doc.by_id.values() if e.tag == 'ownedEnd')
    assert kinds['uml:Dependency'] == sum(1 for e in doc.by_id.values() if e.type == 'uml:Dependency' and '_uses_' in (e.name or ''))
    assert reasons


def test_trace_complete(run):                                         # REP-04, conformance test 2
    rs = rows(run[0] / 'reports' / 'trace.csv')
    assert rs and not [r for r in rs if r['source'] == UNTRACED]
    files = {r['artifact'] for r in rs}
    for p in ('cdifCore.schema.json', 'cdifCore.entry.schema.json', 'cdifCore.unselected.schema.json', 'cdifCore.shacl.ttl',
              'cdifCore.entry.shacl.ttl', 'cdifCore.context.jsonld', 'cdif_models/cdifCore.py'):
        assert p in files
    core = json.loads((run[0] / 'cdifCore.schema.json').read_text())
    traced = {r['element'] for r in rs if r['artifact'] == 'cdifCore.schema.json'}
    assert all(f'#/$defs/{d}' in traced for d in core['$defs'])
    ds = [r for r in rs if r['artifact'] == 'cdifCore.schema.json' and r['element'] == '#/$defs/schema.Dataset/properties/schema:name']
    assert ds and ds[0]['source'] in model_property_ids()


def model_property_ids():
    from cdifm2t.resolve import load
    return set(load(str(MODEL)).properties)


def test_previous_identical(run):                                     # REP-06
    assert 'No differences.' in divergence_vs_previous(run[0], run[0])


def test_previous_grouped_by_requirement(run, tmp_path):              # REP-06
    prev = tmp_path / 'prev'
    shutil.copytree(run[0], prev)
    s = json.loads((prev / 'cdifCore.schema.json').read_text())
    s['$defs']['schema.Dataset']['required'].remove('schema:name')
    (prev / 'cdifCore.schema.json').write_text(json.dumps(s))
    ttl = (prev / 'cdifCore.shacl.ttl').read_text()
    (prev / 'cdifCore.shacl.ttl').write_text(ttl.replace('sh:minCount 1', 'sh:minCount 2', 1))
    (prev / 'cdifCore.context.jsonld').unlink()
    text = divergence_vs_previous(run[0], prev)
    assert '## JS-01 to JS-09' in text and 'changed /$defs/schema.Dataset/required' in text
    assert '## SH-01 to SH-09' in text and 'statements removed' in text
    assert '## CTX-01' in text and 'added `cdifCore.context.jsonld`' in text
    assert '## PY' not in text


def test_cli_previous(run, tmp_path):                                 # REP-06, NF-02
    assert main(['--model', str(MODEL), '--out', str(tmp_path), '--targets', 'scope', '--previous', str(run[0])]) == 0
    text = (tmp_path / 'reports' / 'divergence_vs_previous.md').read_text()
    assert 'removed `cdifCore.schema.json`' in text
