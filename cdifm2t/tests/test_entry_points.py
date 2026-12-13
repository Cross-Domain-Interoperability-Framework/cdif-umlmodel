"""JS-10, SH-10: the generated entry points against the toolkit's reference set (Q-16)."""
import json

import pytest
from jsonschema import Draft202012Validator
from pyshacl import validate
from rdflib import RDFS, Graph
from rdflib.compare import to_isomorphic

from cdifm2t.jsonschema.entry import entry_schema
from cdifm2t.shacl.entry import entry_shacl

from .conftest import REFERENCE
from .test_profiles import PROFILES


@pytest.mark.parametrize('profile', PROFILES)
def test_json_schema_entry_equals_reference(model, profile):          # JS-10 (JSON-equal apart from the description)
    mine = entry_schema(model, model.profiles[profile], composed_rules=False)
    ref = json.loads((REFERENCE / f'{profile}.entry.schema.json').read_text())
    Draft202012Validator.check_schema(mine)                            # JS-01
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


def test_at_least_one_root(model):                                     # Q-27, TST-05 (5)
    assert not _shacl(model, 'cdifCore', {})
    assert _shacl(model, 'cdifCore', {'@id': 'https://example.org/d', '@type': 'http://schema.org/Dataset'})


def test_single_root(model):                                           # D83 (8)
    two = {'@graph': [{'@id': f'https://example.org/d{i}', '@type': 'http://schema.org/Dataset'} for i in (1, 2)]}
    assert not _shacl(model, 'cdifCore', two)
