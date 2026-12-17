"""RM-06, RM-10: profile scope, the composite profiles (D93) and the entry-point reach."""
import json

import pytest

from cdifm2t.scope import manifest, narrowing, reach

from .conftest import REFERENCE

PROFILES = ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure', 'cdifCodelist', 'cdifConceptScheme', 'cdifManifest']
COMPOSITES = ['CoreDiscovery', 'DiscoveryDataDescription', 'DiscoveryDataDescriptionStructure', 'cdifComplete']


def test_profiles_in_model_order(model):
    assert list(model.profiles) == PROFILES


def test_profiles_stand_alone(model):                               # IS 7.3, D93: no dependsOn, a profile's entry is itself
    assert all(pr.closure == [pr.id] for pr in model.profiles.values())
    assert model.profiles['cdifDataStructure'].closure == ['cdifDataStructure']


def test_composites_read_from_xmi(model):                          # IS 3, IS 6, IS 7.3, D93: CDIFComposites
    assert list(model.composites) == COMPOSITES
    assert model.packages['CoreDiscovery'].role == 'composite'
    co = model.composites['DiscoveryDataDescriptionStructure']
    assert co.title == 'CDIF Core, Discovery, Data Description and Data Structure'
    assert co.entry_iri == 'https://w3id.org/cdif/composite/DiscoveryDataDescriptionStructure/2.0'
    assert co.members == co.closure == ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure']   # profile order
    assert co.roots == ['schema.Dataset', 'cdi.WideDataStructure', 'cdi.LongDataStructure', 'cdi.DimensionalDataStructure']
    assert model.composites['cdifComplete'].members[-1] == 'cdifManifest'
    assert model.composites['CoreDiscovery'].roots == ['schema.Dataset']


def test_conformance_iris(model):                                   # IS 7.3, OUT-02
    assert model.profiles['cdifCore'].conforms_to == 'https://w3id.org/cdif/core/2.0'      # from ruleCORE08 (D78 (5))
    assert model.profiles['cdifDataStructure'].conforms_to == 'https://w3id.org/cdif/data_structure/2.0'


def test_roots_and_form(model):
    assert model.profiles['cdifDataStructure'].roots == ['schema.Dataset', 'cdi.WideDataStructure', 'cdi.LongDataStructure',
                                                         'cdi.DimensionalDataStructure']
    assert model.profiles['cdifCodelist'].form == 'single-or-array'


def test_narrowing(model):                                          # IS 7.2
    assert model.profiles['cdifCodelist'].narrowed == {'skos.Concept.notation': 'cdifCodelist.Concept.notation'}   # 2.0 (D87; subjectOf optional since group M)
    assert model.properties['cdifCodelist.Concept.notation'].lower == 1


def test_narrowing_per_class(model):                                # IS 7.2: two profile classes narrow one inherited property
    p, link = model.profiles['cdifDataStructure'], 'cdi.DataStructureComponent.isDefinedByRepresentedVariable'
    assert narrowing(model, p, link, 'cdi.IdentifierComponent') == 'cdifDataStructure.IdentifierComponent.isDefinedByRepresentedVariable'
    assert narrowing(model, p, link, 'cdi.DimensionComponent') == 'cdifDataStructure.DimensionComponent.isDefinedByRepresentedVariable'
    assert narrowing(model, p, link, 'cdi.MeasureComponent') is None                   # optional there (CDIF 2.0, D87)
    assert narrowing(model, p, 'cdi.RepresentedVariable.name', 'cdi.RepresentedVariable') is None
    mf = model.profiles['cdifManifest']                               # the subclass selects schema:name itself (D87)
    assert narrowing(model, mf, 'schema.MediaObject.name', 'schema.MediaObject') == 'cdifManifest.MediaObject.name'
    assert narrowing(model, mf, 'schema.MediaObject.name', 'schema.DataDownload') is None


def test_selection_resolved(model):                                 # IS 7.1
    sel = model.profiles['cdifCore'].selection['schema.Dataset']
    assert 'schema.Dataset.subjectOf' in sel and 'schema.Dataset.name' in sel


@pytest.mark.parametrize('profile', PROFILES + COMPOSITES)
def test_reach_equals_reference(model, profile):                    # RM-06 against the toolkit's reference entry points
    ref = json.loads((REFERENCE / f'{profile}.unselected.schema.json').read_text())     # D88: the closed entries
    expected = sorted(k[len('closed-'):] for k in ref['$defs'] if k.startswith('closed-'))
    assert reach(model, model.profiles.get(profile) or model.composites[profile]) == expected


def test_manifest(model):                                           # RM-10
    m = manifest(model, model.profiles['cdifDataDescription'])
    vm = next(p for p in m['classes']['schema.Dataset']['properties'] if p['key'] == 'schema:variableMeasured')
    assert vm['min'] == 1 and vm['narrowedBy'] == 'cdifDataDescription.Dataset.variableMeasured'
    assert 'dependsOn' not in m and 'composition' not in m             # D93: the profile stands alone
