"""RM-02 to RM-05, RM-09: classifiers and properties as the interface specification defines them."""
import collections

import pytest


def test_release(model):                                           # GEN-07
    assert model.release == ('2', '0')


def test_prefixes_from_package_information(model):                  # CTX-01 input
    assert model.prefixes['schema'] == 'http://schema.org/'
    assert model.prefixes['cdi'] == 'http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/'
    assert len(model.prefixes) == 14                                 # D94 adds odrl


def test_kinds(model):                                              # RM-02
    k = collections.Counter(c.kind for c in model.classifiers.values())
    assert k['union'] == 38 and k['profile-union'] == 2 and k['profile-class'] == 14                 # CDIF 2.0 (D87; group L adds unions:StatisticsOrCategoryStatistics; group M drops the Codelist ConceptScheme profile class; group N item 7 adds unions:MediaObjectOrPackagePart; D94 adds unions:LabeledLinkOrOfferOrString)
    assert k['value'] == 1 and k['reference'] == 1 and k['langstring'] == 1 and k['enumeration'] == 8
    assert k['catalogue'] + k['abstract'] == 15
    assert k['info'] > 0


@pytest.mark.parametrize('cid,kind,identity,type_values', [
    ('schema.Dataset', 'ordinary', 'required', ['schema:Dataset']),
    ('cdif.CatalogRecord', 'ordinary', 'required', ['schema:Dataset']),          # context class, rdfType (IS 4.2 (1))
    ('cdif.Identifier', 'ordinary', 'optional', ['schema:PropertyValue']),      # D87 group N: may carry an @id
    ('cdif.DescriptorValueEntry', 'value', 'forbidden', []),                     # untyped value class (IS 4.2 (2))
    ('cdif.VariableMeasured', 'ordinary', 'optional', ['schema:PropertyValue']),
    ('cdi.DataStructure', 'abstract', 'optional', []),
    ('schema.SchemaProperties', 'catalogue', 'forbidden', []),
    ('cdi.Statistic', 'ordinary', 'optional', ['cdi:Statistic']),                 # D96 (issue #6): typed class, was an untyped data type
    ('common.Resource', 'reference', 'forbidden', []),
])
def test_classifier(model, cid, kind, identity, type_values):       # RM-02, RM-04
    c = model.classifiers[cid]
    assert (c.kind, c.identity, c.type_values) == (kind, identity, type_values)


def test_co_types(model):                                           # RM-04, IS 6
    assert model.classifiers['schema.DataDownload'].co_types == ['cdi.StructuredDataSet', 'cdi.TabularTextDataSet', 'schema.Collection']
    assert model.classifiers['cdi.InstanceVariable'].co_types == ['cdif.VariableMeasured']


@pytest.mark.parametrize('cid,name,key', [
    ('schema.Action', 'queryInput', 'schema:query-input'),               # KeyInformation
    ('cdif.CatalogRecord', 'description', 'schema:description'),          # PropertyInformation (D82 (1))
    ('common.LanguageTaggedValue', 'value', '@value'),                    # keyword without prefix
    ('schema.Dataset', 'name', 'schema:name'),
])
def test_keys(model, cid, name, key):                               # RM-05, IS 5.1
    p = next(p for p in model.classifiers[cid].properties if p.name == name)
    assert p.key == key


def test_property_facts(model):                                     # RM-05
    ds = model.classifiers['schema.Dataset']
    sub = ds.prop('schema:subjectOf')
    assert (sub.lower, sub.upper, sub.embedding, sub.type) == (1, 1, 'composite', 'cdif.CatalogRecord')
    assert ds.prop('schema:creator').ordered
    assert [a.type for a in ds.prop('schema:identifier').alternatives] == ['cdif.Identifier', 'prim:String']   # 2.0 (D87)
    assert model.classifiers['cdif.CatalogRecord'].prop('dcterms:conformsTo').embedding == 'none'
    assert model.classifiers['time.TimePosition'].prop('time:hasTRS').default == \
        'http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime'
    assert '@id' not in [p.key for p in ds.properties] and 'id' not in [p.name for p in ds.properties]


def test_inheritance_flattened(model):                              # RM-03, IS 4.1
    wide = model.classifiers['cdi.WideDataStructure']
    assert wide.prop('cdif:hasDataStructureComponent') is not None   # inherited from abstract cdi.DataStructure


def test_enumeration_values(model):                                 # IS 4.5
    e = model.classifiers['cdif.XsdDataType']
    assert ('anyURI', 'xsd:anyURI') in e.literals
    assert sum(len(c.literals) for c in model.classifiers.values()) == 69                 # CDIF 2.0 (D87)


def test_pattern_and_xsd_types(model):                              # IS 4.6
    assert model.classifiers['patterns.HttpUrl'].pattern == r'^https?://[^\s]+$'
    assert model.classifiers['xsd.date'].kind == 'xsd' and model.classifiers['xsd.date'].pattern


def test_profile_union_alternatives(model):                         # IS 4.4, 7.2: [0..0] alternatives dropped
    p = model.properties['cdifDataDescription.Dataset.variableMeasured']
    assert [a.type for a in p.alternatives] == ['cdi.InstanceVariable']
    assert p.key == 'schema:variableMeasured' and (p.lower, p.upper) == (1, None)


def test_every_element_keeps_its_xmi_id(model):                     # RM-09
    assert all(k == c.id for k, c in model.classifiers.items())
    assert all(k == p.id for k, p in model.properties.items())


def test_comments(model):                                           # RM-08
    assert model.classifiers['schema.Dataset'].properties[0].comment.description().startswith('The name of the item.')
