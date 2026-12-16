"""JS-10, JS-12, SH-10: the generated entry points and unselected reports against the toolkit's reference set (Q-16)."""
import json

import pytest
from jsonschema import Draft202012Validator
from pyshacl import validate
from rdflib import RDFS, Graph, Namespace
from rdflib.compare import to_isomorphic

from cdifm2t.jsonschema.entry import entry_schema, unselected_schema
from cdifm2t.shacl.entry import entry_shacl

from .conftest import REFERENCE, SPEC
from .test_profiles import PROFILES

SH = Namespace('http://www.w3.org/ns/shacl#')


@pytest.mark.parametrize('profile', PROFILES)
def test_json_schema_entry_equals_reference(model, profile):          # JS-10 (JSON-equal apart from the description)
    mine = entry_schema(model, model.profiles[profile], composed_rules=False)
    ref = json.loads((REFERENCE / f'{profile}.entry.schema.json').read_text())
    Draft202012Validator.check_schema(mine)                            # JS-01
    mine.pop('description'), ref.pop('description')
    assert mine == ref


@pytest.mark.parametrize('profile', PROFILES)
def test_unselected_report_equals_reference(model, profile):          # JS-12 (JSON-equal apart from the description)
    mine = unselected_schema(model, model.profiles[profile])
    ref = json.loads((REFERENCE / f'{profile}.unselected.schema.json').read_text())
    Draft202012Validator.check_schema(mine)
    mine.pop('description'), ref.pop('description')
    assert mine == ref


@pytest.mark.parametrize('profile', PROFILES)
def test_shacl_entry_isomorphic_to_reference(model, profile):         # SH-10 (without the Q-27 shape and rdfs:comment)
    mine = Graph().parse(data=entry_shacl(model, model.profiles[profile], at_least_one_root=False, composed_rules=False), format='turtle')
    ref = Graph().parse(REFERENCE / f'{profile}.entry.shacl.ttl')
    for g in (mine, ref):
        g.remove((None, RDFS.comment, None))
    assert to_isomorphic(mine) == to_isomorphic(ref)


def _shacl(model, profile, doc):
    shapes = Graph().parse(data=entry_shacl(model, model.profiles[profile]), format='turtle')
    data = Graph().parse(data=json.dumps(doc), format='json-ld') if doc else Graph()
    conforms, _, _ = validate(data, shacl_graph=shapes, advanced=True)
    return conforms


def _record(name):
    return json.loads((SPEC / 'records' / f'{name}.json').read_text())['document']


def test_unknown_key_open_entry_and_reported(model):                  # JS-10, JS-12, D88
    doc = _record('X-unknown-root')
    pr = model.profiles['cdifDataDescription']
    entry = entry_schema(model, pr)
    assert '$defs' not in entry and all('anyOf' not in x for x in entry['allOf'])    # open world; records: test_artifacts
    errors = list(Draft202012Validator(unselected_schema(model, pr)).iter_errors(doc))
    assert errors and all('schema:colour' in e.message for e in errors)


def test_unknown_key_shacl_info_only(model):                           # SH-10, D88
    shapes = Graph().parse(data=entry_shacl(model, model.profiles['cdifDataDescription']), format='turtle')
    data = Graph().parse(data=json.dumps(_record('X-unknown-nested')), format='json-ld')
    conforms, rg, _ = validate(data, shacl_graph=shapes, advanced=True)
    sev = set(rg.objects(None, SH.resultSeverity))
    assert not conforms and sev == {SH.Info}
    assert any(str(o).endswith('colour') for o in rg.objects(None, SH.resultPath))
    conforms, _, _ = validate(data, shacl_graph=shapes, advanced=True, allow_infos=True)
    assert conforms


def test_at_least_one_root(model):                                     # Q-27, TST-05 (5)
    assert not _shacl(model, 'cdifCore', {})
    assert _shacl(model, 'cdifCore', {'@id': 'https://example.org/d', '@type': 'http://schema.org/Dataset'})


def test_single_root(model):                                           # D83 (8)
    two = {'@graph': [{'@id': f'https://example.org/d{i}', '@type': 'http://schema.org/Dataset'} for i in (1, 2)]}
    assert not _shacl(model, 'cdifCore', two)
