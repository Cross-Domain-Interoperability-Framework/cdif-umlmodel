"""RT-11, TST-08: every rule construct fixture, run against the rule forms the writers generate (not the hand-written
expectations): JSON Schema subschema on the focus node, SHACL rule shape on the whole instance."""
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pyshacl import validate
from rdflib import Graph, Namespace

from cdifm2t._vendor import rule_grammar as grammar
from cdifm2t.jsonschema.common import ID_REF
from cdifm2t.model import Rule
from cdifm2t.resolve import parse_fields
from cdifm2t.rules import JsonRules, Untranslatable
from cdifm2t.shacl import turtle as t
from cdifm2t.shacl.profile import rule_shape

SH = Namespace('http://www.w3.org/ns/shacl#')
FIXTURES = sorted((Path(__file__).parent.parent / 'spec' / 'fixtures' / 'rules').glob('*.json'))


def rule_of(model, fx) -> Rule:
    if fx['source'] in model.rules:
        return model.rules[fx['source']]
    f = parse_fields(fx['rule'])                       # synthetic fixture
    cls = model.classifier_by_curie(f['appliesTo'])
    r = Rule('synthetic.' + fx['id'], fx['id'], '', fx['rule'], None, cls.id, f['kind'], f['severity'], message=f'{fx["id"]} message')
    r.condition = grammar.parse_condition(f['if']) if 'if' in f else None
    r.effect = grammar.parse_effect(f['then']) if 'then' in f else None
    r.groups = grammar.parse_group(f['properties']) if 'properties' in f else None
    r.places = sorted(([cls.id] if not cls.abstract else []) + [s for s in model.subclasses(cls.id) if not model.classifiers[s].abstract])
    return r


def focus(doc, ptr):
    node = doc
    for part in [x for x in ptr.split('/') if x]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def place_of(model, r, node):
    types = node.get('@type', []) if isinstance(node, dict) else []
    types = [types] if isinstance(types, str) else types
    for p in r.places:
        if any(tv in types for tv in model.classifiers[p].type_values):
            return p
    return r.places[0]


CASES = [(fx_path.stem, i) for fx_path in FIXTURES for i in range(len(json.loads(fx_path.read_text())['instances']))]


@pytest.mark.parametrize('fid,i', CASES)
def test_json_schema(model, fid, i):                                  # RT-01 to RT-07, RT-10
    fx = json.loads((FIXTURES[0].parent / f'{fid}.json').read_text())
    inst = fx['instances'][i]
    r = rule_of(model, fx)
    node = focus(inst['document'], inst['focus'])
    try:
        sub = JsonRules(model).rule(r, place_of(model, r, node))
    except Untranslatable:
        assert inst['expect']['jsonSchema'] == 'n/a'
        return
    if r.severity == 'warning':
        assert inst['expect']['jsonSchema'] == 'n/a'                   # RT-03: warnings are notes in JSON Schema
        return
    schema = {'$schema': 'https://json-schema.org/draft/2020-12/schema', '$defs': {'idRef': ID_REF}, **sub}
    Draft202012Validator.check_schema(schema)
    got = 'pass' if Draft202012Validator(schema).is_valid(node) else 'fail'
    assert got == inst['expect']['jsonSchema']


@pytest.mark.parametrize('fid,i', CASES)
def test_shacl(model, fid, i):                                        # RT-02, RT-03, RT-08, RT-12
    fx = json.loads((FIXTURES[0].parent / f'{fid}.json').read_text())
    inst = fx['instances'][i]
    r = rule_of(model, fx)
    node = focus(inst['document'], inst['focus'])
    shapes = Graph().parse(data=t.prefixes(model.prefixes) + rule_shape(model, r, place_of(model, r, node), 'https://example.org/s#rule'),
                           format='turtle')
    data = Graph().parse(data=json.dumps(inst['document']), format='json-ld')
    _, rg, _ = validate(data, shacl_graph=shapes, advanced=True, inference='none')
    sev = {str(o).rsplit('#', 1)[1] for o in rg.objects(None, SH.resultSeverity)}
    got = 'conforms' if not sev else ('Violation' if 'Violation' in sev else 'Warning')
    assert got == inst['expect']['shacl']


@pytest.mark.parametrize('fid,i', CASES)
def test_pydantic(model, fid, i):                                     # RT-09, PY-06
    """The rule data the Pydantic modules carry, run by the runtime interpreter on the focus node with the record as
    context (references followed through the record, Q-25)."""
    from cdifm2t.pydantic import _runtime as rt
    from cdifm2t.pydantic.compile import Compiler, GraphOnly
    fx = json.loads((FIXTURES[0].parent / f'{fid}.json').read_text())
    inst = fx['instances'][i]
    r = rule_of(model, fx)
    node = focus(inst['document'], inst['focus'])
    try:
        data, _ = Compiler(model).rule(r, place_of(model, r, node))
    except GraphOnly:
        assert inst['expect']['pydantic'] == 'n/a'
        return
    holds = rt.evaluate(data, node, rt.context(inst['document']))
    got = 'ok' if holds is not False else ('warning' if r.severity == 'warning' else 'error')
    assert got == inst['expect']['pydantic'], (holds, inst['name'])
