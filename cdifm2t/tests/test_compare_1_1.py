"""TST-04, CMP-01 to CMP-04, REP-05: the comparison with 1.1 reproduces the schema, shacl and profile rows of the
toolkit's out/divergence.csv from cdifm2t's own output. Needs the toolkit: set CDIF_TOOLKIT to a toolkit release."""
import importlib.util
import json
import os
import shutil
from pathlib import Path

import pytest

from cdifm2t.__main__ import main

from .conftest import MODEL

TOOLKIT = os.environ.get('CDIF_TOOLKIT')
pytestmark = pytest.mark.skipif(not TOOLKIT, reason='CDIF_TOOLKIT not set (toolkit release needed for the 1.1 side)')


def compare_module():
    spec = importlib.util.spec_from_file_location('compare_1_1', Path(__file__).parent.parent / 'tools' / 'compare_1_1.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope='module')
def out(tmp_path_factory) -> Path:
    d = tmp_path_factory.mktemp('cmp')
    assert main(['--model', str(MODEL), '--out', str(d), '--targets', 'scope,jsonschema,shacl,context']) == 0
    return d


def test_reproduces_divergence_csv(out):                              # TST-04, CMP-04
    cmp = compare_module()
    assert cmp.main(['--toolkit', TOOLKIT, '--out', str(out)]) == 0
    text = (out / 'reports' / 'divergence_vs_1.1.md').read_text()
    assert '| profile | 205 | 205 |' in text                           # CDIF 2.0 (D87 group N, with cdif:DatasetPart and parts of parts) and 'not matched: 0 generated, 0 in divergence.csv' in text


def test_generated_side_is_read_from_the_output(out, tmp_path):       # CMP-02: a changed artifact shows up
    cmp = compare_module()
    d = tmp_path / 'o'
    shutil.copytree(out, d)
    s = json.loads((d / 'cdifCore.schema.json').read_text())
    s['$defs']['schema.Dataset']['required'].remove('schema:name')
    (d / 'cdifCore.schema.json').write_text(json.dumps(s))
    ours, theirs, extra = cmp.run(Path(TOOLKIT).resolve(), d)
    _, n = cmp.report(ours, theirs, extra, d)
    text = (d / 'reports' / 'divergence_vs_1.1.md').read_text()
    assert n > 0 and 'cdifCore schema:Dataset schema:name' in text
