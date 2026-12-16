"""End-to-end on the files the CLI writes (TST-03, TST-05, TST-06, TST-07, NF-03; JS-01, SH-01, CTX-01)."""
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pyshacl import validate
from rdflib import Graph, Namespace
from referencing import Registry, Resource

from cdifm2t.__main__ import main

from .conftest import MODEL, REFERENCE, SPEC

SH = Namespace('http://www.w3.org/ns/shacl#')
RECORDS = sorted((SPEC / 'records').glob('*.json'))


@pytest.fixture(scope='session')
def out(tmp_path_factory) -> Path:
    d = tmp_path_factory.mktemp('out')
    assert main(['--model', str(MODEL), '--out', str(d)]) == 0
    return d


@pytest.fixture(scope='session')
def registry(out):
    return Registry().with_resources([(p.name, Resource.from_contents(json.loads(p.read_text()))) for p in out.glob('*.schema.json')])


def test_json_schemas_valid(out):                                     # JS-01, JS-12, TST-03
    files = list(out.glob('*.schema.json'))
    assert len(files) == 21
    for p in files:
        Draft202012Validator.check_schema(json.loads(p.read_text()))


def test_shapes_parse_and_are_valid_shacl(out):                       # SH-01, TST-03
    for p in out.glob('*.ttl'):
        g = Graph().parse(p, format='turtle')
        # meta_shacl raises on an invalid shapes graph; on the empty data graph only atLeastOneRoot may report (Q-27)
        _, rg, _ = validate(Graph(), shacl_graph=g, meta_shacl=True, advanced=True)
        sources = {str(o).rsplit('#', 1)[-1] for o in rg.objects(None, SH.sourceShape)}
        assert sources <= {'atLeastOneRoot'}, f'{p.name}: {sources}'


def test_entrypoints_index_equals_reference(out):
    assert json.loads((out / 'entrypoints.json').read_text()) == json.loads((REFERENCE / 'entrypoints.json').read_text())


def test_context(out):                                                # CTX-01
    ctx = json.loads((out / 'cdifCore.context.jsonld').read_text())['@context']
    assert ctx['schema'] == 'http://schema.org/' and ctx['dcat'] == 'http://www.w3.org/ns/dcat#'
    assert all(isinstance(v, str) for v in ctx.values())               # prefixes only


def test_rule_coverage_report(out):                                   # REP-03
    rows = (out / 'reports' / 'rule_coverage.csv').read_text().splitlines()
    assert rows[0] == 'profile,target,rule,class,outcome,reason' and len(rows) > 300


@pytest.mark.parametrize('path', RECORDS, ids=lambda p: p.stem)
def test_records_json_schema(out, registry, path):                    # TST-05, TST-06 (JSON Schema)
    r = json.loads(path.read_text())
    for ep in r['entryPoints']:
        v = Draft202012Validator(json.loads((out / f'{ep}.entry.schema.json').read_text()), registry=registry)
        got = 'pass' if v.is_valid(r['document']) else 'fail'
        assert got == r['expect'][ep]['jsonSchema'], ep


@pytest.mark.parametrize('path', RECORDS, ids=lambda p: p.stem)
def test_records_shacl(out, path):                                    # TST-05, TST-06, TST-07 (SHACL)
    r = json.loads(path.read_text())
    data = Graph().parse(data=json.dumps(r['document']), format='json-ld') if r['document'] else Graph()
    for ep in r['entryPoints']:
        shapes = Graph().parse(out / f'{ep}.entry.shacl.ttl', format='turtle')
        for p in json.loads((out / 'entrypoints.json').read_text())[ep]['jsonSchemas']:
            shapes.parse(out / p.replace('.schema.json', '.shacl.ttl'), format='turtle')
        _, rg, _ = validate(data, shacl_graph=shapes, advanced=True, inference='none', allow_infos=True)
        sev = {str(o).rsplit('#', 1)[1] for o in rg.objects(None, SH.resultSeverity)} - {'Info'}     # D88: a report
        got = 'conforms' if not sev or sev == {'Warning'} and r['expect'][ep]['shacl'] == 'conforms' else \
            ('Violation' if 'Violation' in sev else 'Warning')
        assert got == r['expect'][ep]['shacl'], ep


def test_deterministic(out, tmp_path):                                # NF-03
    assert main(['--model', str(MODEL), '--out', str(tmp_path)]) == 0
    for p in out.rglob('*'):
        if p.is_file() and p.name != 'run.md':
            assert (tmp_path / p.relative_to(out)).read_bytes() == p.read_bytes(), p.name
