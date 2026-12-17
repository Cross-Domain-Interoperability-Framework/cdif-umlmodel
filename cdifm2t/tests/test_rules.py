"""RM-07: rules parsed with the reference grammar, placed on their classes."""
import collections

import pytest

from cdifm2t.resolve import parse_fields


def test_all_rules_parsed(model):
    assert len(model.rules) == 141                                    # CDIF 2.0 (D87; group N adds R-CL-06, R-CS-06, R-DS-14, R-MF-03 to R-MF-13; D89 R-MF-14; D90 R-MF-15 to R-MF-24; D95 R-DS-15)
    assert collections.Counter(r.severity for r in model.rules.values()) == {'violation': 97, 'warning': 44}
    assert [r.name for r in model.rules.values() if r.kind == 'scope'] == ['ruleMF15']
    assert all(r.message for r in model.rules.values())               # D83 (7)


def test_copy_down_from_abstract(model):                            # RT-01, D16
    r = model.rules['cdifDataStructure.RuleInformation.ruleDS11']
    assert r.applies_to == 'cdi.DataStructure'
    assert 'cdi.DataStructure' not in r.places
    assert {'cdi.WideDataStructure', 'cdi.LongDataStructure', 'cdi.DimensionalDataStructure'} <= set(r.places)


def test_composed(model):                                           # RT-04
    assert model.rules['cdifDataDescription.RuleInformation.ruleDD09'].composed == ('cdifDiscovery', 'cdifDataDescription')


def test_groups(model):
    # ruleDISC03, the model's only or-group, is dropped in CDIF 2.0 (D87); fixture F22 keeps that construct
    r = model.rules['cdifDiscovery.RuleInformation.ruleDISC04']
    assert r.groups == [['time:intervalStartedBy'], ['time:intervalFinishedBy'], ['time:hasBeginning'], ['time:hasEnd']]


def test_profile_rules(model):
    assert len(model.profiles['cdifCore'].rules) == 24


@pytest.mark.parametrize('line,key,value', [
    ('appliesTo=a:B; kind=x; severity=warning; then="every value of p:q matches pattern \\"^a;b=c$\\""', 'then',
     'every value of p:q matches pattern "^a;b=c$"'),
    ('profile=p; appliesTo=a:B; kind=x; severity=violation; properties=p:a, p:b', 'properties', 'p:a, p:b'),
    (r'appliesTo=a:B; kind=x; severity=violation; then="every value of p:q matches pattern \"^\s+$\""', 'then',
     r'every value of p:q matches pattern "^\s+$"'),
])
def test_parse_fields_quoting(line, key, value):                    # IS 7.4
    assert parse_fields(line)[key] == value
