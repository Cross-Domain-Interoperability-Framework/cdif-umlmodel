"""Pydantic package (spec section 6): generated code checks (PY-09), runtime behaviour (PY-03 to PY-15), agreement on
the test records (TST-07) and the round trip (TST-10, PY-08)."""
import importlib
import json
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

from cdifm2t.__main__ import main
from cdifm2t.pydantic.writer import NameCollision, ProfileModule, snake

from .conftest import MODEL, SPEC

RECORDS = sorted((SPEC / 'records').glob('*.json'))


@pytest.fixture(scope='session')
def pkg(tmp_path_factory) -> Path:
    d = tmp_path_factory.mktemp('py')
    assert main(['--model', str(MODEL), '--out', str(d), '--targets', 'pydantic']) == 0
    sys.path.insert(0, str(d))
    for name in [n for n in sys.modules if n == 'cdif_models' or n.startswith('cdif_models.')]:
        del sys.modules[name]
    return d


@pytest.fixture(scope='session')
def cm(pkg):
    return importlib.import_module('cdif_models')


def test_package_layout(pkg, cm):                                     # PY-02, PY-17
    files = sorted(p.name for p in (pkg / 'cdif_models').iterdir() if p.suffix in ('.py', '.typed'))
    assert files == ['CoreDiscovery.py', 'DiscoveryDataDescription.py', 'DiscoveryDataDescriptionStructure.py',
                     '__init__.py', '_runtime.py', 'cdifCodelist.py', 'cdifComplete.py', 'cdifConceptScheme.py', 'cdifCore.py',
                     'cdifDataDescription.py', 'cdifDataStructure.py', 'cdifDiscovery.py', 'cdifManifest.py', 'py.typed']
    assert cm.COMPOSITES == ('CoreDiscovery', 'DiscoveryDataDescription', 'DiscoveryDataDescriptionStructure', 'cdifComplete')
    assert cm.__version__ == '2.0.0'
    assert 'version = "2.0.0"' in (pkg / 'pyproject.toml').read_text()


def test_generated_modules_import_only_runtime_and_pydantic(pkg):    # PY-02, PY-11
    for p in (pkg / 'cdif_models').glob('[!_]*.py'):
        imports = {line.split()[1] for line in p.read_text().splitlines() if line.startswith(('import ', 'from '))}
        assert imports <= {'__future__', 'collections.abc', 'typing', 'pydantic', '.'}, (p.name, imports)


def test_mypy_strict(pkg):                                            # PY-09, Q-11, PY-16 (no model_json_schema)
    assert not any('model_json_schema' in p.read_text() for p in (pkg / 'cdif_models').glob('*.py'))
    r = subprocess.run(check=False, args=[sys.executable, '-m', 'mypy', '--strict', '--config-file', 'pyproject.toml', 'cdif_models'],
                       cwd=pkg, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]


def test_ruff(pkg):                                                   # PY-09, Q-11
    r = subprocess.run(check=False, args=['ruff', 'check', '--no-cache', '--config', 'pyproject.toml', 'cdif_models'], cwd=pkg,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]


@pytest.mark.parametrize('path', RECORDS, ids=lambda p: p.stem)
def test_records(cm, path):                                           # TST-05, TST-06, TST-07 (Pydantic)
    r = json.loads(path.read_text())
    for ep in r['entryPoints']:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', cm.CdifRuleWarning)
            try:
                obj = cm.validate_entry(r['document'], ep)
                got = 'ok'
            except cm.EntryError:
                got = 'error'
        assert got == r['expect'][ep]['pydantic'], ep
        if got == 'ok':                                                # TST-10, PY-08 (round trip)
            assert obj.model_dump(by_alias=True, exclude_unset=True) == r['document']


def record(name):
    return json.loads((SPEC / 'records' / f'{name}.json').read_text())['document']


def test_load_types_and_open(cm):                                     # PY-04, PY-05, PY-14
    core = importlib.import_module('cdif_models.cdifCore')
    doc = record('V-core')
    doc['ex:note'] = 'kept'
    with pytest.warns(cm.CdifRuleWarning):                             # recommendations (D56) warn, PY-06
        ds = core.load(doc)
    assert type(ds).__name__ == 'Dataset' and ds.model_extra['ex:note'] == 'kept'
    assert ds.id == doc['@id'] and ds.name == doc['schema:name']      # field names, aliases (PY-03)
    assert ds.model_dump(by_alias=True, exclude_unset=True) == doc


def test_core_accepts_string_variable_measured(cm):                   # D93: JS-04a removed, Core does not select the key
    core = importlib.import_module('cdif_models.cdifCore')
    assert 'schema:variableMeasured' not in {f.alias for f in core.Dataset.model_fields.values()}
    doc = record('V-core')
    doc['schema:variableMeasured'] = 'sea surface temperature'
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', cm.CdifRuleWarning)
        core.load(doc)
        with pytest.warns(cm.CdifUndeclaredWarning):                   # D91: listed for review only
            cm.validate_entry(doc, 'cdifCore')


def test_stub_class(cm):                                              # JS-13, PY-11 (D93): Type values and identity only
    core = importlib.import_module('cdif_models.cdifCore')
    assert set(core.Concept.model_fields) == {'type_', 'id'}
    assert 'not selected by cdifCore' in (core.Concept.__doc__ or '')


def test_walk_table(cm):                                              # JS-14, PY-14 (D93): the walk in `load`
    disc = importlib.import_module('cdif_models.cdifDiscovery')
    assert [(c.__name__, f) for c, f in disc.WALK] == [
        ('PropertyValueSpecification', (('schema:PropertyValueSpecification', 'http://schema.org/PropertyValueSpecification'),))]
    assert importlib.import_module('cdif_models.cdifCore').WALK == ()


def test_composite_validates_every_member(cm):                        # PY-10, D93
    doc = record('X-discovery-violates-core')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        cm.validate_entry(doc, 'cdifDiscovery')                        # Discovery stands alone
        with pytest.raises(cm.EntryError) as e:
            cm.validate_entry(doc, 'CoreDiscovery')
    assert {p for p, _, _ in e.value.errors} == {'cdifCore'}
    composite = importlib.import_module('cdif_models.CoreDiscovery')
    assert composite.COMPOSITION == ('cdifCore', 'cdifDiscovery') and composite.ROOTS == ('schema.Dataset',)


def test_rule_violation_is_a_validation_error(cm):                    # PY-06
    from pydantic import ValidationError
    core = importlib.import_module('cdif_models.cdifCore')
    doc = json.loads((SPEC / 'records' / 'R-core-02.json').read_text())['document']
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', cm.CdifRuleWarning)
        with pytest.raises(ValidationError, match='ruleCORE02'):
            core.load(doc)


def test_unselected_property_warns(cm):                               # Q-29, PY-18, PY-10, D88
    dd = importlib.import_module('cdif_models.cdifDataDescription')
    doc = json.loads((SPEC / 'records' / 'X-unknown-nested.json').read_text())['document']
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', cm.CdifRuleWarning)
        dd.load(doc)                                                   # the module is open
        with pytest.warns(cm.CdifUnselectedWarning, match='cdif:colour: property not selected by any CDIF profile') as w:
            cm.validate_entry(doc, 'cdifDataDescription')              # a report, not an EntryError
    assert len([x for x in w if issubclass(x.category, cm.CdifUnselectedWarning)]) == 1
    found = cm.unselected_properties(doc, 'cdifDataDescription')
    assert found == [('/schema:variableMeasured/0/cdif:colour', found[0][1])]
    assert 'D88' in found[0][1]
    assert cm.unselected_properties(record('V-datadescription'), 'cdifDataDescription') == []


def test_undeclared_property_warns(cm):                               # PY-18, PY-10, D91
    doc = record('X-undeclared-content')
    doc['ex:typo'] = 1
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        cm.validate_entry(doc, 'cdifCore')                             # a report, not an EntryError
    und = [str(x.message) for x in w if issubclass(x.category, cm.CdifUndeclaredWarning)]
    assert und == [('/schema:variableMeasured: schema:variableMeasured: undeclared profile content (D91): selected by '
                   'cdifDataDescription, cdifDiscovery, which this entry point (cdifCore) does not include. Review: declare '
                   'the profile, or the key is outside CDIF.')]
    assert [loc for loc, _ in cm.undeclared_properties(doc, 'cdifCore')] == ['/schema:variableMeasured']
    assert [loc for loc, _ in cm.unselected_properties(doc, 'cdifCore')] == ['/ex:typo']     # D88 only
    assert cm.undeclared_properties(doc, 'DiscoveryDataDescription') == []         # D93: the composite declares all three
    assert '/schema:name' in [loc for loc, _ in cm.undeclared_properties(doc, 'cdifDataDescription')]   # Core's key, alone


def test_unselected_shared_type_value(cm):                            # PY-18, D88: as the SHACL entry graph
    doc = record('V-core')
    doc['schema:subjectOf']['schema:distribution'] = []                # selected on schema:Dataset, not on CatalogRecord
    doc['schema:subjectOf']['ex:typo'] = 1
    assert [loc for loc, _ in cm.unselected_properties(doc, 'cdifCore')] == ['/schema:subjectOf/ex:typo']


def test_duplicate_id(cm):                                            # PY-15
    doc = record('V-datadescription')
    var = doc['schema:variableMeasured'][0]
    doc['schema:variableMeasured'].append(dict(var))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', cm.CdifRuleWarning)
        with pytest.raises(cm.EntryError, match='second node with @id'):
            cm.validate_entry(doc, 'cdifDataDescription')


def test_as_list_and_resolve(cm):                                     # PY-12, PY-13
    rt = importlib.import_module('cdif_models._runtime')
    assert cm.as_list(None) == [] and cm.as_list('a') == ['a'] and cm.as_list(['a']) == ['a']
    assert cm.as_list(rt.ListValue[int].model_validate({'@list': [1, 2]})) == [1, 2]
    doc = record('V-datastructure')
    var = doc['schema:variableMeasured'][0]
    assert cm.resolve(doc, rt.IdRef.model_validate({'@id': var['@id']})) == var
    assert cm.resolve(doc, 'https://example.org/none') is None


def test_null_rejected(cm):
    core = importlib.import_module('cdif_models.cdifCore')
    doc = record('V-core')
    doc['schema:description'] = None
    with pytest.raises(ValueError, match='null'):
        core.load(doc)


def test_descriptions(pkg):                                           # PY-07, PY-01
    core = importlib.import_module('cdif_models.cdifCore')
    assert core.Dataset.__doc__ and 'schema:Dataset' in core.Dataset.__doc__
    assert any(f.description for f in core.Dataset.model_fields.values())
    assert 'requires-python = ">=3.11"' in (pkg / 'pyproject.toml').read_text()


def test_three_valued_references(cm):                                 # PY-19, RT-07, RT-09
    rt = importlib.import_module('cdif_models._runtime')
    rule = ('rule', 'r', 'violation', 'm', None,
            ('holds', ('hasValue', ('path', False, (('ex:p', False), ('ex:q', False))), ('lit', 'x'))))
    node = {'ex:p': {'@id': 'urn:a'}}
    assert rt.evaluate(rule, node, None) is None                       # no record: unknown, not a violation
    assert rt.evaluate(rule, node, rt.context(node)) is False         # record without urn:a: a node without properties
    rec = {'ex:p': {'@id': 'urn:a'}, 'ex:r': {'@id': 'urn:a', 'ex:q': 'x'}}
    assert rt.evaluate(rule, rec, rt.context(rec)) is True            # followed through the record (Q-25)


def test_name_rules(model):                                           # PY-03
    assert snake('isDefinedByRepresentedVariable') == 'is_defined_by_represented_variable'
    assert snake('class') == 'class_' and snake('id') == 'id_' and snake('schema') == 'schema_'
    pm = ProfileModule(model, model.profiles['cdifCore'])
    pm.claim('Dataset', 'schema.Dataset')
    with pytest.raises(NameCollision):
        pm.claim('Dataset', 'other.Dataset')


def test_type_is_a_list(cm):                                           # PY-04, JS-15 (D97, cdif-umlmodel#5)
    from pydantic import ValidationError
    core = importlib.import_module('cdif_models.cdifCore')
    doc = json.loads((SPEC / 'records' / 'V-core.json').read_text())['document']
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', cm.CdifRuleWarning)
        core.load(doc)
        doc['@type'] = 'schema:Dataset'
        with pytest.raises(ValidationError, match='@type'):
            core.load(doc)
