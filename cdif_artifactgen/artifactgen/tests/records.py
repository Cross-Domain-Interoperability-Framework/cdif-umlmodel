"""Test records (conformance tests 3 to 5). The implementation guides hold no complete CDIF records in the compacted form
with CURIE keys (README section 4), so these are written for the tests: one valid record per profile, built up from Core,
one per composite profile (D92), and named mutations that each break one rule or constraint. Every valid record satisfies
its profile (which stands alone, D93) and every profile it declares, and triggers no warning; a composite's record
satisfies each member and reports no undeclared profile content (D91).
"""
from __future__ import annotations
import copy

DS = 'https://example.org/ds/1'
CONF = {'cdifCore': 'https://w3id.org/cdif/core/2.0', 'cdifDiscovery': 'https://w3id.org/cdif/discovery/2.0',
        'cdifDataDescription': 'https://w3id.org/cdif/data_description/2.0', 'cdifDataStructure': 'https://w3id.org/cdif/data_structure/2.0',
        'cdifCodelist': 'https://w3id.org/cdif/codelist/2.0', 'cdifConceptScheme': 'https://w3id.org/cdif/conceptscheme/2.0',
        'cdifManifest': 'https://w3id.org/cdif/manifest/2.0'}                 # CDIF 2.0 (D87)


def record_node(about: str, profiles: list[str]) -> dict:
    return {'@id': about + '#record', '@type': 'schema:Dataset',
            'schema:additionalType': [{'@id': 'dcat:CatalogRecord'}],
            'schema:about': {'@id': about},
            'dcterms:conformsTo': [{'@id': CONF[p]} for p in profiles],
            'schema:sdDatePublished': '2026-12-01'}


def core(profiles=('cdifCore',)) -> dict:
    return {
        '@id': DS, '@type': ['schema:Dataset'],
        'schema:name': 'Sea surface temperature, North Atlantic 2025',
        'schema:identifier': 'https://doi.org/10.1234/sst-2025',
        'schema:dateModified': '2026-11-30',
        'schema:description': 'Daily gridded sea surface temperature.',
        'schema:url': 'https://example.org/ds/1.html',
        'schema:license': ['https://creativecommons.org/licenses/by/4.0/'],          # an array in 2.0 (D87)
        'schema:keywords': ['ocean', {'@type': ['schema:DefinedTerm'], 'schema:name': 'sea surface temperature'}],
        'schema:creator': {'@list': [{'@id': 'https://orcid.org/0000-0002-1825-0097', '@type': ['schema:Person'],
                                      'schema:name': 'Ada Example',
                                      'schema:contactPoint': {'@type': ['schema:ContactPoint'], 'schema:email': 'ada@example.org'}}]},
        'schema:distribution': [{'@type': ['schema:DataDownload'], 'schema:contentUrl': 'https://example.org/ds/1.csv',
                                 'schema:encodingFormat': ['text/csv']}],
        'schema:subjectOf': record_node(DS, list(profiles)),
    }


def discovery() -> dict:
    r = core(['cdifCore', 'cdifDiscovery'])
    r['schema:spatialCoverage'] = [{'@type': ['schema:Place'], 'schema:name': 'North Atlantic',
                                    'schema:geo': {'@type': ['schema:GeoCoordinates'], 'schema:latitude': 52.5, 'schema:longitude': -30}}]
    r['schema:temporalCoverage'] = ['2025-01-01/2025-12-31']
    r['schema:variableMeasured'] = [{'@type': ['schema:PropertyValue'], 'schema:name': 'sst',
                                     'schema:propertyID': [{'@id': 'http://vocab.nerc.ac.uk/collection/P07/current/CFSN0381/'}],
                                     'schema:unitText': 'degC', 'schema:minValue': -2, 'schema:maxValue': 35}]
    return r


def iv(name: str, vid: str, co: bool) -> dict:
    v = {'@id': vid, '@type': ['cdi:InstanceVariable'] + (['schema:PropertyValue'] if co else []),
         'schema:name': name, 'cdif:physicalDataType': 'xsd:decimal', 'cdif:role': 'Measure'}   # schema:name, not cdif:name (D87)
    if co:
        v.update({'schema:propertyID': ['sea_surface_temperature']})
    return v


def data_description() -> dict:
    r = core(['cdifCore', 'cdifDataDescription'])
    r['schema:variableMeasured'] = [iv('sst', DS + '#sst', False)]
    return r


def data_structure() -> dict:
    r = core(['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure'])
    r['schema:variableMeasured'] = [iv('station', DS + '#station', True), iv('sst', DS + '#sst', True)]
    r['schema:distribution'][0]['cdif:isStructuredBy'] = {
        '@id': DS + '#structure', '@type': ['cdi:WideDataStructure'],
        'cdif:hasDataStructureComponent': [
            {'@type': ['cdi:IdentifierComponent'], 'cdif:isDefinedByRepresentedVariable': {'@id': DS + '#station'}},
            {'@type': ['cdi:MeasureComponent'], 'cdif:isDefinedByRepresentedVariable': {'@id': DS + '#sst'}}]}
    return r


def scheme(profile: str) -> dict:
    s = 'https://example.org/scheme/colours'
    c = {'@id': s + '/red', '@type': ['skos:Concept'], 'skos:prefLabel': [{'@value': 'red', '@language': 'en'}],
         'skos:inScheme': [{'@id': s}], 'skos:topConceptOf': [{'@id': s}], 'skos:notation': 'R',
         'skos:definition': ['The colour red.']}                                 # recommended in cdifCodelist too (2.0)
    r = {'@id': s, '@type': ['skos:ConceptScheme'],
         'skos:prefLabel': [{'@value': 'Colours', '@language': 'en'}],
         'skos:hasTopConcept': [c],
         'schema:name': 'Colours',                                         # recommended since mBB #207 (D87 group M)
         'schema:url': 'https://example.org/scheme/colours.html',
         'schema:identifier': 'colours',
         'schema:dateModified': '2026-11-30',
         'schema:license': ['https://creativecommons.org/licenses/by/4.0/'],
         'schema:subjectOf': record_node(s, [profile])}
    if profile == 'cdifConceptScheme':
        r['skos:definition'] = ['A small colour scheme.']
        del c['skos:notation']
    return r


def manifest() -> dict:
    r = core(['cdifCore', 'cdifManifest'])
    r['schema:distribution'] = [{'@type': ['schema:DataDownload', 'schema:Collection'], 'schema:name': 'bundle.zip',
                                 'schema:contentUrl': 'https://example.org/ds/1.zip',
                                 'cdif:hasPhysicalMapping': [{'@type': ['cdif:PhysicalMapping'], 'cdif:index': 0}],
                                 'schema:hasPart': [{'@type': ['schema:MediaObject'], 'schema:name': 'data.csv'}]}]
    return r


def combined() -> dict:
    """Core, Discovery and Data Description together (composite DiscoveryDataDescription): the variables are co-typed."""
    r = discovery()
    r['schema:subjectOf'] = record_node(DS, ['cdifCore', 'cdifDiscovery', 'cdifDataDescription'])
    r['schema:variableMeasured'] = [iv('sst', DS + '#sst', True)]
    return r


def complete() -> dict:
    """Every profile on schema:Dataset (composite cdifComplete): the Data Structure record whose distribution is also a
    Manifest bundle."""
    r = data_structure()
    r['schema:subjectOf'] = record_node(DS, ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure', 'cdifManifest'])
    d = r['schema:distribution'][0]
    d['@type'] = ['schema:DataDownload', 'schema:Collection']
    d['schema:name'] = 'bundle.zip'
    d['cdif:hasPhysicalMapping'] = [{'@type': ['cdif:PhysicalMapping'], 'cdif:index': 0, 'cdif:formatsInstanceVariable': {'@id': DS + '#sst'}}]
    d['schema:hasPart'] = [{'@type': ['schema:MediaObject'], 'schema:name': 'data.csv'}]
    return r


COMPOSITE_VALID = {'CoreDiscovery': discovery, 'DiscoveryDataDescription': combined,
                   'DiscoveryDataDescriptionStructure': data_structure, 'cdifComplete': complete}     # D92

VALID = {'cdifCore': core, 'cdifDiscovery': discovery, 'cdifDataDescription': data_description,
         'cdifDataStructure': data_structure, 'cdifCodelist': lambda: scheme('cdifCodelist'),
         'cdifConceptScheme': lambda: scheme('cdifConceptScheme'), 'cdifManifest': manifest}


def valid(profile: str) -> dict:
    """The valid record of a profile or of a composite profile (an entry point)."""
    return copy.deepcopy({**VALID, **COMPOSITE_VALID}[profile]())


# ---------------------------------------------------------------- mutations: (profile, name, function, expectation)
# The first item is the entry point: a profile (it stands alone, D93), or a composite profile (D92) where the mutation
# breaks a member the profile does not compose with (composition belongs to the composites).
# expectation per target: 'reject', 'accept', 'warn' (accepted with a warning). A target that cannot see the construct
# (graph only, warning) is marked with its expected outcome and the reason.

def _set(path, value):
    def f(r):
        x = r
        for k in path[:-1]:
            x = x[k]
        if value is DELETE:
            del x[path[-1]]
        else:
            x[path[-1]] = value
        return r
    return f


DELETE = object()

def _tabular(r, delimited: bool, fixed: bool):
    """The distribution as a cdi:TabularTextDataSet (co-type, D87): R-DD-13 asks for a physical mapping, R-DD-14 for
    exactly one of isDelimited and isFixedWidth to be true."""
    d = r['schema:distribution'][0]
    d['@type'] = ['schema:DataDownload', 'cdi:TabularTextDataSet']
    d['cdif:hasPhysicalMapping'] = [{'@type': ['cdif:PhysicalMapping'], 'cdif:index': 0, 'cdif:formatsInstanceVariable': {'@id': DS + '#sst'}}]
    d['cdif:isDelimited'], d['cdif:isFixedWidth'] = delimited, fixed
    return r

MUTATIONS = [
    # (profile, name, mutate, {'json':..., 'shacl':..., 'pydantic':...}, note)
    ('cdifCore', 'R-CORE-01 no url, no distribution', lambda r: (r.pop('schema:url'), r.pop('schema:distribution'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'at-least-one-of'),
    ('cdifCore', 'R-CORE-02 no license', _set(['schema:license'], DELETE),
     dict(json='reject', shacl='reject', pydantic='reject'), 'at-least-one-of'),
    ('cdifCore', 'R-CORE-08 wrong conformsTo', _set(['schema:subjectOf', 'dcterms:conformsTo'], [{'@id': 'https://example.org/other'}]),
     dict(json='reject', shacl='reject', pydantic='reject'), 'consistency, path through the catalog record'),
    ('cdifCore', 'R-CORE-10c CURIE as string in additionalType', _set(['schema:additionalType'], ['dcat:Dataset']),
     dict(json='reject', shacl='reject', pydantic='reject'), 'every value where (is a literal) not matches'),
    ('cdifCore', 'R-CORE-11 record without dcat:CatalogRecord', _set(['schema:subjectOf', 'schema:additionalType'], [{'@id': 'https://example.org/x'}]),
     dict(json='reject', shacl='reject', pydantic='reject'), 'restrict-values on a context class'),
    ('cdifCore', 'R-CORE-03 person without name or identifier',
     lambda r: (r['schema:creator']['@list'][0].pop('schema:name'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'at-least-one-of on a nested class'),
    ('cdifCore', 'required schema:name missing', _set(['schema:name'], DELETE),
     dict(json='reject', shacl='reject', pydantic='reject'), 'multiplicity'),
    ('cdifCore', 'empty string', _set(['schema:name'], ''),
     dict(json='reject', shacl='reject', pydantic='reject'), 'D83 (3)'),
    ('cdifCore', 'dateModified not in the xsd lexical space', _set(['schema:dateModified'], '30.11.2026'),
     dict(json='reject', shacl='reject', pydantic='reject'), 'D46 R2'),
    ('cdifCore', 'creator without @list', lambda r: (r.__setitem__('schema:creator', r['schema:creator']['@list']), r)[-1],
     dict(json='accept', shacl='accept', pydantic='accept'), 'D85 (B): an ordered property accepts a plain array'),
    ('cdifCore', 'creator: empty @list', lambda r: (r.__setitem__('schema:creator', {'@list': []}), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'D85 (B): at least one value'),
    ('cdifCore', 'duplicate keyword', _set(['schema:keywords'], ['ocean', 'ocean']),
     dict(json='reject', shacl='accept', pydantic='reject'), 'D83 (4) uniqueItems: RDF has no duplicate triples'),
    ('cdifCore', 'recommended description missing', _set(['schema:description'], DELETE),
     dict(json='accept', shacl='warn', pydantic='warn'), 'D56 warning'),
    ('cdifCore', 'recommended contactPoint missing on a person', lambda r: (r['schema:creator']['@list'][0].pop('schema:contactPoint'), r)[-1],
     dict(json='accept', shacl='warn', pydantic='warn'), 'D56 warning on a targeted class without guard: severity kept (F8)'),
    ('cdifCore', 'recommended propertyID missing on an identifier', _set(['schema:identifier'], {'@type': 'schema:PropertyValue', 'schema:value': '10.1234/sst-2025'}),
     dict(json='accept', shacl='warn', pydantic='warn'), 'D56 warning on a context class (A5)'),
    ('cdifCore', 'enumeration value outside the list',
     lambda r: (r.__setitem__('schema:potentialAction', None), r.pop('schema:potentialAction'),
                r['schema:distribution'].append({'@type': ['schema:WebAPI'], 'schema:serviceType': 'x', 'schema:termsOfService': ['t'],
                                                 'schema:potentialAction': [{'@type': ['schema:SearchAction'], 'schema:name': 'search',
                                                                             'schema:target': {'@type': ['schema:EntryPoint'], 'schema:urlTemplate': 'https://e.org/{q}',
                                                                                               'schema:httpMethod': ['FETCH']}}]}), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'enum / sh:in on a context class reached by sh:node'),
    ('cdifCore', 'blank node label as @id', _set(['@id'], '_:b0'),
     dict(json='reject', shacl='reject', pydantic='reject'), 'identity required'),
    ('cdifCore', 'unknown property at the root', _set(['schema:bogus'], 1),
     dict(json='accept', shacl='accept', pydantic='accept'), 'open world (D88): reported by the unselected report and sh:Info'),
    ('cdifCore', 'unknown nested property', lambda r: (r['schema:distribution'][0].__setitem__('schema:bogus', 1), r)[-1],
     dict(json='accept', shacl='accept', pydantic='accept'), 'open world (D88): reported, not rejected'),
    ('cdifCore', 'two root nodes', lambda r: {'@graph': [r, {**core(), '@id': 'https://example.org/ds/2',
                                                             'schema:subjectOf': record_node('https://example.org/ds/2', ['cdifCore'])}]},
     dict(json='reject', shacl='reject', pydantic='reject'), 'D83 (8) root check'),
    ('cdifCore', 'empty record', lambda r: {},
     dict(json='reject', shacl='accept', pydantic='reject'), 'empty graph: no target in SHACL'),
    ('CoreDiscovery', 'violates Core (no dateModified)', _set(['schema:dateModified'], DELETE),
     dict(json='reject', shacl='reject', pydantic='reject'), 'member violated (D92)'),
    ('cdifDiscovery', 'R-DISC-12 minValue above maxValue', lambda r: (r['schema:variableMeasured'][0].__setitem__('schema:minValue', 50), r)[-1],
     dict(json='accept', shacl='reject', pydantic='reject'), 'comparison: no JSON Schema form'),
    ('cdifDiscovery', 'latitude out of range', lambda r: (r['schema:spatialCoverage'][0]['schema:geo'].__setitem__('schema:latitude', 95), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'D66 range rule'),
    ('cdifDiscovery', 'R-DISC-01 place without name', lambda r: (r['schema:spatialCoverage'][0].pop('schema:name'), r['schema:spatialCoverage'][0].pop('schema:geo'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'at-least-one-of'),
    ('cdifDiscovery', 'R-CORE-10b propertyID CURIE as string', lambda r: (r['schema:variableMeasured'][0].__setitem__('schema:propertyID', ['qudt:Temperature']), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'rule on a context class (targetObjectsOf, A5)'),
    ('cdifDiscovery', 'iso8601 interval malformed', _set(['schema:temporalCoverage'], ['2025-13-01/2025']),
     dict(json='reject', shacl='reject', pydantic='reject'), 'pattern type in a union'),
    ('cdifDataDescription', 'R-DD-01 no variableMeasured', _set(['schema:variableMeasured'], DELETE),
     dict(json='reject', shacl='reject', pydantic='reject'), 'conditional + narrowed 1..*'),
    ('cdifDataDescription', 'R-DD-03 attribute without qualifies', lambda r: (r['schema:variableMeasured'][0].__setitem__('cdif:role', 'Attribute'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'conditional requirement'),
    ('cdifDataDescription', 'R-DD-04 qualifies on a measure (warning)', lambda r: (r['schema:variableMeasured'][0].__setitem__('cdif:qualifies', {'@id': DS + '#x'}), r)[-1],
     dict(json='accept', shacl='warn', pydantic='warn'), 'warning rule'),
    ('cdifDataDescription', 'variable typed as PropertyValue only', lambda r: (r['schema:variableMeasured'][0].__setitem__('@type', ['schema:PropertyValue']), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'narrowed type'),
    ('cdifDataDescription', 'R-DD-02 forbidden properties next to isDefinedByRepresentedVariable',
     lambda r: (r['schema:variableMeasured'][0].update({'cdif:isDefinedByRepresentedVariable': {'@id': DS + '#rv'}, 'cdif:definition': 'x'}), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'conditional requirement forbidden'),
    ('cdifDataDescription', 'R-DD-14 tabular text, delimited', lambda r: _tabular(r, True, False),
     dict(json='accept', shacl='accept', pydantic='accept'), 'boolean literal in a rule (D87)'),
    ('cdifDataDescription', 'R-DD-14 tabular text, delimited and fixed width', lambda r: _tabular(r, True, True),
     dict(json='reject', shacl='reject', pydantic='reject'), 'boolean literal in a rule (D87)'),
    ('cdifDataDescription', 'R-DD-14 tabular text, neither', lambda r: _tabular(r, False, False),
     dict(json='reject', shacl='reject', pydantic='reject'), 'boolean literal in a rule (D87)'),
    ('cdifDataStructure', 'R-DS-04 dimension component in a wide structure',
     lambda r: (r['schema:distribution'][0]['cdif:isStructuredBy']['cdif:hasDataStructureComponent'].append(
         {'@type': ['cdi:DimensionComponent'], 'cdif:isDefinedByRepresentedVariable': {'@id': DS + '#station'}}), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'restrict-values'),
    ('cdifDataStructure', 'R-DS-01 no structure on the distribution', lambda r: (r['schema:distribution'][0].pop('cdif:isStructuredBy'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'some item of ... where'),
    ('DiscoveryDataDescriptionStructure', 'R-DD-09 variable not co-typed', lambda r: (r['schema:variableMeasured'][1].__setitem__('@type', ['cdi:InstanceVariable']), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'composition (Discovery narrows to PropertyValue); R-DD-09 itself needs the entry point'),
    ('cdifCodelist', 'R-CL-01 no license', _set(['schema:license'], DELETE),
     dict(json='accept', shacl='warn', pydantic='warn'), 'at-least-one-of, a warning since mBB #207 (D87 group M)'),
    ('cdifCodelist', 'R-CL-03 two prefLabels in one language',
     lambda r: (r['skos:hasTopConcept'][0]['skos:prefLabel'].append({'@value': 'rot', '@language': 'en'}), r)[-1],
     dict(json='accept', shacl='reject', pydantic='reject'), 'unique per language: no JSON Schema form'),
    ('cdifCodelist', 'R-CL-05 concept broader than itself',
     lambda r: (r['skos:hasTopConcept'][0].__setitem__('skos:broader', [{'@id': 'https://example.org/scheme/colours/red'}]), r)[-1],
     dict(json='accept', shacl='reject', pydantic='reject'), 'disjoint with this: graph only in JSON Schema (also breaks R-CL-02 in SHACL)'),
    ('cdifCodelist', 'notation missing (narrowed 1..1)', lambda r: (r['skos:hasTopConcept'][0].pop('skos:notation'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'profile narrowing'),
    ('cdifCodelist', 'single-or-array: single prefLabel accepted', _set(['skos:prefLabel'], {'@value': 'Colours', '@language': 'en'}),
     dict(json='accept', shacl='accept', pydantic='accept'), 'D66 single-or-array'),
    ('cdifConceptScheme', 'definition missing on a concept (narrowed 1..*)', lambda r: (r['skos:hasTopConcept'][0].pop('skos:definition'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'profile narrowing'),
    ('cdifManifest', 'R-MF-01 collection without parts', lambda r: (r['schema:distribution'][0].pop('schema:hasPart'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'conditional on @type contains'),
    ('cdifManifest', 'R-MF-02 part typed DataDownload', lambda r: (r['schema:distribution'][0]['schema:hasPart'][0].__setitem__('@type', ['schema:MediaObject', 'schema:DataDownload']), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'every item where'),
    ('cdifManifest', 'part without name (narrowed 1..1)', lambda r: (r['schema:distribution'][0]['schema:hasPart'][0].pop('schema:name'), r)[-1],
     dict(json='reject', shacl='reject', pydantic='reject'), 'profile narrowing'),
]


def mutated(profile: str, fn) -> dict:
    return fn(valid(profile))
