"""D89: Core ignores schema:hasPart (SH-07, RT-08); recursive properties are checked by type, so that nested
package parts validate with pyshacl's default max_validation_depth (SH-03, SH-04)."""
import json

import pytest
from pyshacl import validate
from rdflib import Graph, Namespace

from cdifm2t.shacl.entry import entry_shacl
from cdifm2t.shacl.profile import ProfileShapes, profile_shapes

SH = Namespace('http://www.w3.org/ns/shacl#')
EX = 'https://example.org/'
DS, CO, MO, DD = 'schema:Dataset', 'schema:Collection', 'schema:MediaObject', 'schema:DataDownload'
CTX = {'schema': 'http://schema.org/', 'ex': EX, 'dcterms': 'http://purl.org/dc/terms/', 'dcat': 'http://www.w3.org/ns/dcat#'}


def root(types=(DS,), **extra):
    d = {'@context': CTX, '@id': 'ex:root', '@type': list(types), 'schema:name': 'Root',
         'schema:identifier': 'https://example.org/id/root', 'schema:url': 'https://example.org/datasets/root',
         'schema:dateModified': '2026-12-16', 'schema:license': ['https://creativecommons.org/publicdomain/zero/1.0/'],
         'schema:subjectOf': {'@type': [DS], '@id': 'ex:meta/root', 'schema:additionalType': [{'@id': 'dcat:CatalogRecord'}],
                              'schema:about': {'@id': 'ex:root'},
                              'dcterms:conformsTo': [{'@id': 'https://w3id.org/cdif/core/2.0'},
                                                     {'@id': 'https://w3id.org/cdif/manifest/2.0'}]}}
    d.update(extra)
    return d


def member(n, child=None, drop=(), **extra):
    """A complete package part ex:L<n>, optionally with one part of its own."""
    d = {'@id': f'ex:L{n}', '@type': [DS] + ([CO] if child else []), 'schema:name': f'Level {n} member',
         'schema:identifier': f'https://example.org/id/L{n}', 'schema:license': ['https://creativecommons.org/licenses/by/4.0/'],
         'schema:url': f'https://example.org/datasets/L{n}'}
    if child:
        d['schema:hasPart'] = [child]
    d.update(extra)
    for k in drop:
        d.pop(k)
    return d


def tree(depth, at=None, **change):
    """A part tree `depth` levels deep; level `at` gets `change` (drop=... or property values)."""
    node = None
    for n in range(depth, 0, -1):
        node = member(n, node, **(change if n == at else {}))
    return root((DS, CO), **{'schema:hasPart': [node]})


def shapes(model, profile):
    """The entry point's composition, as in test_records_shacl: the entry graph and the closure's profile graphs."""
    pr = model.profiles[profile]
    g = Graph().parse(data=entry_shacl(model, pr), format='turtle')
    for p in pr.closure:
        g.parse(data=profile_shapes(model, model.profiles[p])[0], format='turtle')
    return g


@pytest.fixture(scope='module')
def core(model):
    return shapes(model, 'cdifCore')


@pytest.fixture(scope='module')
def manifest(model):
    return shapes(model, 'cdifManifest')


def violations(shacl_graph, doc):
    """(focus node, message) of the violations, pyshacl's defaults (no max_validation_depth override)."""
    data = Graph().parse(data=json.dumps(doc), format='json-ld')
    _, rg, _ = validate(data, shacl_graph=shacl_graph, advanced=True, inference='none', allow_infos=True, allow_warnings=True)
    return {(str(rg.value(r, SH.focusNode)).replace(EX, ''), str(rg.value(r, SH.resultMessage)))
            for r in rg.subjects(SH.resultSeverity, SH.Violation)}


def test_recursive_properties(model):                                # SH-04 (D89)
    def pairs(profile):
        rec = ProfileShapes(model, model.profiles[profile]).recursive
        return {(model.classifiers[c].curie, k) for c, k in rec.pairs}
    parts = {'cdif:DatasetPart', 'schema:CreativeWork', 'schema:ImageObject', 'schema:VideoObject', 'schema:AudioObject',
             'schema:DigitalDocument', 'schema:SoftwareSourceCode', 'schema:Map'}
    skos = {('skos:Concept', k) for k in ('skos:broader', 'skos:narrower', 'skos:related')}
    assert pairs('cdifManifest') == {(c, 'schema:hasPart') for c in parts} | skos | {('cdi:AttributeComponent', 'cdif:qualifies')}
    assert pairs('cdifCodelist') == skos


def test_core_ignores_parts(core):                                   # SH-07, RT-08 (D59 (1), D89)
    assert not {f for f, _ in violations(core, tree(3))}
    files = root(**{'schema:distribution': [{
        '@id': 'ex:bundle', '@type': [DD, CO], 'schema:name': 'bundle.zip', 'schema:contentUrl': 'https://example.org/bundle.zip',
        'schema:encodingFormat': ['application/zip'],
        'schema:hasPart': [{'@id': 'ex:A1', '@type': [MO, CO], 'schema:name': 'inner',
                            'schema:hasPart': [{'@id': 'ex:A2', '@type': [MO, DS], 'schema:name': 'file.csv',
                                                'schema:encodingFormat': ['text/csv']}]}]}]})
    assert not violations(core, files)


def test_manifest_deep_parts(manifest):                              # SH-03, SH-04 (D89): no 'Validation path too deep' at depth 4
    assert not violations(manifest, tree(4))
    got = violations(manifest, tree(4, at=3, drop=('schema:license',)))
    assert {f for f, _ in got} == {'L3'} and any(m.startswith('R-MF-05') for _, m in got)
    got = violations(manifest, tree(4, at=1, **{'schema:name': ''}))
    assert {f for f, _ in got} == {'L1'}
