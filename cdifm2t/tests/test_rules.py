"""RM-07: rules parsed with the reference grammar, placed on their classes."""
import collections

import pytest

from cdifm2t.resolve import parse_fields


def test_all_rules_parsed(model):
    assert len(model.rules) == 90
    assert collections.Counter(r.severity for r in model.rules.values()) == {'violation': 61, 'warning': 29}
    assert all(r.message for r in model.rules.values())               # D83 (7)


def test_copy_down_from_abstract(model):                            # RT-01, D16
    r = model.rules['cdifDataStructure.RuleInformation.ruleDS11']
    assert r.applies_to == 'cdi.DataStructure'
    assert 'cdi.DataStructure' not in r.places
    assert {'cdi.WideDataStructure', 'cdi.LongDataStructure', 'cdi.DimensionalDataStructure'} <= set(r.places)


def test_composed(model):                                           # RT-04
    assert model.rules['cdifDataDescription.RuleInformation.ruleDD09'].composed == ('cdifDiscovery', 'cdifDataDescription')


def test_groups(model):
    r = model.rules['cdifDiscovery.RuleInformation.ruleDISC03']
    assert r.groups == [['time:intervalStartedBy', 'time:intervalFinishedBy'], ['time:hasBeginning', 'time:hasEnd']]


def test_profile_rules(model):
    assert len(model.profiles['cdifCore'].rules) == 19


@pytest.mark.parametrize('line,key,value', [
    ('appliesTo=a:B; kind=x; severity=warning; then="every value of p:q matches pattern \\"^a;b=c$\\""', 'then',
     'every value of p:q matches pattern "^a;b=c$"'),
    ('profile=p; appliesTo=a:B; kind=x; severity=violation; properties=p:a, p:b', 'properties', 'p:a, p:b'),
    (r'appliesTo=a:B; kind=x; severity=violation; then="every value of p:q matches pattern \"^\s+$\""', 'then',
     r'every value of p:q matches pattern "^\s+$"'),
])
def test_parse_fields_quoting(line, key, value):                    # IS 7.4
    assert parse_fields(line)[key] == value
