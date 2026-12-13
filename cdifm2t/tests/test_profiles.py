"""RM-06, RM-10: profile scope, composition and the entry-point reach."""
import json

import pytest

from cdifm2t.scope import manifest, reach

from .conftest import REFERENCE

PROFILES = ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure', 'cdifCodelist', 'cdifConceptScheme', 'cdifManifest']


def test_profiles_in_model_order(model):
    assert list(model.profiles) == PROFILES


def test_composition(model):                                        # IS 7.3
    assert model.profiles['cdifDataStructure'].closure == ['cdifDataStructure', 'cdifCore', 'cdifDiscovery', 'cdifDataDescription']
    assert model.profiles['cdifCodelist'].closure == ['cdifCodelist']


def test_conformance_iris(model):                                   # IS 7.3, OUT-02
    assert model.profiles['cdifCore'].conforms_to == 'https://w3id.org/cdif/core/1.1'      # from ruleCORE08 (D78 (5))
    assert model.profiles['cdifDataStructure'].conforms_to == 'https://w3id.org/cdif/data_structure/1.1'


def test_roots_and_form(model):
    assert model.profiles['cdifDataStructure'].roots == ['schema.Dataset', 'cdi.WideDataStructure', 'cdi.LongDataStructure',
                                                         'cdi.DimensionalDataStructure']
    assert model.profiles['cdifCodelist'].form == 'single-or-array'


def test_narrowing(model):                                          # IS 7.2
    assert model.profiles['cdifCodelist'].narrowed == {'skos.Concept.notation': 'cdifCodelist.Concept.notation'}
    assert model.properties['cdifCodelist.Concept.notation'].lower == 1


def test_selection_resolved(model):                                 # IS 7.1
    sel = model.profiles['cdifCore'].selection['schema.Dataset']
    assert 'schema.Dataset.subjectOf' in sel and 'schema.Dataset.name' in sel


@pytest.mark.parametrize('profile', PROFILES)
def test_reach_equals_reference(model, profile):                    # RM-06 against the toolkit's reference entry points
    ref = json.loads((REFERENCE / f'{profile}.entry.schema.json').read_text())
    expected = sorted(k[len('closed-'):] for k in ref['$defs'] if k.startswith('closed-'))
    assert reach(model, model.profiles[profile]) == expected


def test_manifest(model):                                           # RM-10
    m = manifest(model, model.profiles['cdifDataDescription'])
    vm = next(p for p in m['classes']['schema.Dataset']['properties'] if p['key'] == 'schema:variableMeasured')
    assert vm['min'] == 1 and vm['narrowedBy'] == 'cdifDataDescription.Dataset.variableMeasured'
    assert m['composition'] == ['cdifDataDescription', 'cdifCore']
