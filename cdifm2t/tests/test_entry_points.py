"""JS-10, JS-12, SH-10: the generated entry points and unselected reports against the toolkit's reference set (Q-16),
for the profiles, which stand alone, and the composite profiles (D93)."""
import json

import pytest
from jsonschema import Draft202012Validator
from pyshacl import validate
from rdflib import OWL, RDFS, Graph, Namespace, URIRef
from rdflib.compare import to_isomorphic

from cdifm2t.jsonschema.entry import entry_schema, unselected_schema
from cdifm2t.shacl.entry import entry_shacl

from .conftest import REFERENCE, SPEC
from .test_profiles import COMPOSITES, PROFILES

SH = Namespace('http://www.w3.org/ns/shacl#')
ENTRIES = PROFILES + COMPOSITES


def _entry(model, name):
    return model.profiles.get(name) or model.composites[name]


@pytest.mark.parametrize('profile', ENTRIES)
def test_json_schema_entry_equals_reference(model, profile):          # JS-10 (JSON-equal apart from the description)
    mine = entry_schema(model, _entry(model, profile), composed_rules=False)
    ref = json.loads((REFERENCE / f'{profile}.entry.schema.json').read_text())
    Draft202012Validator.check_schema(mine)                            # JS-01
    mine.pop('description'), ref.pop('description')
    assert mine == ref


@pytest.mark.parametrize('profile', ENTRIES)
def test_unselected_report_equals_reference(model, profile):          # JS-12 (JSON-equal apart from the description)
    mine = unselected_schema(model, _entry(model, profile))
    ref = json.loads((REFERENCE / f'{profile}.unselected.schema.json').read_text())
    Draft202012Validator.check_schema(mine)
    mine.pop('description'), ref.pop('description')
    assert mine == ref


@pytest.mark.parametrize('profile', ENTRIES)
def test_shacl_entry_isomorphic_to_reference(model, profile):         # SH-10 (without the Q-27 shape and rdfs:comment)
    mine = Graph().parse(data=entry_shacl(model, _entry(model, profile), at_least_one_root=False, composed_rules=False), format='turtle')
    ref = Graph().parse(REFERENCE / f'{profile}.entry.shacl.ttl')
    for g in (mine, ref):
        g.remove((None, RDFS.comment, None))
    assert to_isomorphic(mine) == to_isomorphic(ref)


@pytest.mark.parametrize('profile', PROFILES)
def test_profile_entry_points_stand_alone(model, profile):            # JS-10, SH-10, D93: no dependsOn composition
    pr = model.profiles[profile]
    assert entry_schema(model, pr)['allOf'][:1] == [{'$ref': f'{profile}.schema.json'}]
    assert all('$ref' not in x for x in entry_schema(model, pr)['allOf'][1:])          # only composed rules (RT-04) follow
    g = Graph().parse(data=entry_shacl(model, pr), format='turtle')
    assert set(g.objects(None, OWL.imports)) == {URIRef(f'{pr.conforms_to}/shapes')}


@pytest.mark.parametrize('composite', COMPOSITES)
def test_composite_entry_points_compose_members(model, composite):    # JS-10, SH-10, RT-04, D93
    co = model.composites[composite]
    refs = [x['$ref'] for x in entry_schema(model, co)['allOf'] if '$ref' in x]
    assert refs == [f'{p}.schema.json' for p in co.members]
    g = Graph().parse(data=entry_shacl(model, co), format='turtle')
    assert (URIRef(f'{co.entry_iri}/shapes/entry'), None, None) in g
    assert set(g.objects(None, OWL.imports)) == {URIRef(f'{model.profiles[p].conforms_to}/shapes') for p in co.members}
    composed = [x for x in entry_schema(model, co)['allOf'] if 'if' in x]               # ruleDD09: Discovery and Data Description
    assert bool(composed) == ({'cdifDiscovery', 'cdifDataDescription'} <= set(co.members))


def _shacl(model, profile, doc):
    shapes = Graph().parse(data=entry_shacl(model, _entry(model, profile)), format='turtle')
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
    errors = [e for e in Draft202012Validator(unselected_schema(model, pr)).iter_errors(doc)
              if 'D91' not in e.schema.get('description', '')]           # D93: Core's keys are D91 content for DD alone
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


def test_undeclared_profile_content_reported(model):                  # JS-12, D91
    doc = _record('X-undeclared-content')
    doc['schema:bogus'] = 1
    errors = {tuple(e.absolute_path): e for e in Draft202012Validator(unselected_schema(model, model.profiles['cdifCore'])).iter_errors(doc)}
    d = errors[('schema:variableMeasured',)].schema['description']
    assert 'undeclared profile content (D91): selected by cdifDataDescription, cdifDiscovery' in d and '(cdifCore)' in d
    assert 'D91' not in errors[()].schema.get('description', '') and 'schema:bogus' in errors[()].message    # D88


def test_undeclared_profile_content_shacl_info(model):                # SH-10, D91
    shapes = Graph().parse(data=entry_shacl(model, model.profiles['cdifCore']), format='turtle')
    data = Graph().parse(data=json.dumps(_record('X-undeclared-content')), format='json-ld')
    conforms, rg, _ = validate(data, shacl_graph=shapes, advanced=True)
    assert not conforms and set(rg.objects(None, SH.resultSeverity)) == {SH.Info}
    msgs = [str(o) for o in rg.objects(None, SH.resultMessage)]
    assert msgs == [('schema:variableMeasured: undeclared profile content (D91): selected by cdifDataDescription, cdifDiscovery, '
                    'which this entry point (cdifCore) does not include. Review: declare the profile, or the key is outside CDIF.')]
    assert validate(data, shacl_graph=shapes, advanced=True, allow_infos=True)[0]


def test_combined_profiles_undeclared(model):                         # JS-12, D84 (2), D91, D93
    """A record declaring Core, Discovery and Data Description: each profile's entry point lists the keys of the other
    two profiles, which it does not include (D93: profiles stand alone); the composite of the three lists none."""
    doc = _record('V-combined-disc-dd')
    doc['schema:spatialCoverage'] = [{'@type': 'schema:Place', 'schema:name': 'Hamburg'}]
    listed = []
    for p in ('cdifDataDescription', 'cdifDiscovery'):
        errors = list(Draft202012Validator(unselected_schema(model, model.profiles[p])).iter_errors(doc))
        assert all('D91' in e.schema.get('description', '') for e in errors), p
        listed.append({tuple(e.absolute_path) for e in errors})
    assert ('schema:spatialCoverage',) in listed[0] and ('schema:spatialCoverage',) not in listed[1]
    assert list(Draft202012Validator(unselected_schema(model, model.composites['DiscoveryDataDescription'])).iter_errors(doc)) == []
