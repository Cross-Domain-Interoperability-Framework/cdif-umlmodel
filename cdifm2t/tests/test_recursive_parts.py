"""D89: Core ignores schema:hasPart (SH-07, RT-08); recursive properties are checked by type, so that nested
package parts validate with pyshacl's default max_validation_depth (SH-03, SH-04). D90: files inside a download bundle
are not dataset parts (scope rule R-MF-15, RT-13); a dataset or part with parts is typed schema:Collection (R-MF-16,
R-MF-17); a failing part is reported once, on the part (SH-04)."""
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


def file(i, types, child=None):
    d = {'@id': f'ex:A{i}', '@type': types, 'schema:name': f'file{i}', 'schema:encodingFormat': ['text/csv']}
    if child:
        d['schema:hasPart'] = [child]
    return d


def bundle(parts):
    return {'@id': 'ex:bundle', '@type': [DD, CO], 'schema:name': 'bundle.zip', 'schema:contentUrl': 'https://example.org/bundle.zip',
            'schema:encodingFormat': ['application/zip'], 'schema:hasPart': parts}


@pytest.mark.parametrize('doc', [
    root(**{'schema:distribution': [bundle([file(1, [MO, DS])])]}),                                       # B1
    root(**{'schema:distribution': [bundle([file(1, [MO, DS], file(2, [MO, DS], file(3, [MO, DS])))])]}),  # B5
    root((DS, CO), **{'schema:hasPart': [bundle([file(1, [MO, CO], file(2, [MO, DS]))])]}),               # B7
], ids=['B1', 'B5', 'B7'])
def test_manifest_bundle_files_not_parts(manifest, doc):             # RT-13 (D90): R-MF-15 narrows the DatasetPart targets
    assert not violations(manifest, doc)


def test_manifest_collection_type(manifest):                         # R-MF-16, R-MF-17 (D90)
    got = violations(manifest, root(**{'schema:hasPart': [member(1)]}))
    assert {f for f, _ in got} == {'root'} and all(m.startswith('R-MF-16') for _, m in got)
    l1 = member(1, member(2))
    l1['@type'] = [DS]
    got = violations(manifest, root((DS, CO), **{'schema:hasPart': [l1]}))
    assert {f for f, _ in got} == {'L1'} and all(m.startswith('R-MF-17') for _, m in got)


def test_manifest_part_reported_once(manifest):                     # SH-04 (D90): on the part, not also on its holder
    got = violations(manifest, root((DS, CO), **{'schema:hasPart': [member(1, drop=('@id',))]}))
    assert len({f for f, _ in got}) == 1 and 'root' not in {f for f, _ in got}


def test_scope_narrows_targets(model):                               # RT-13, SH-03 (D90)
    ttl, cov = profile_shapes(model, model.profiles['cdifManifest'])
    filters = ('FILTER NOT EXISTS { ?this ^(<http://schema.org/hasPart>)+/^<http://schema.org/distribution> ?v . } '
               'FILTER NOT EXISTS { ?this ^(<http://schema.org/hasPart>)+ ?v . ?v a <http://schema.org/DataDownload> . }')
    blocks = {b.split(' a sh:NodeShape')[0].rsplit('#', 1)[1].rstrip('>'): b for b in ttl.split('\n\n') if ' a sh:NodeShape' in b}
    assert filters in blocks['cdif_DatasetPart-target'] and filters in blocks['ruleMF05'] and filters in blocks['ruleMF17']
    assert 'ruleMF15' not in blocks and ('ruleMF15', 'cdif.DatasetPart', 'note', 'scope') in cov
    has_part = next(x for x in ttl.split('#schema_Dataset> a sh:NodeShape')[1].splitlines() if 'sh:path schema:hasPart ;' in x)
    assert '[ sh:or ( [ sh:class schema:Dataset ] [ sh:nodeKind sh:IRI ] ) ]' in has_part and 'cdif_DatasetPart>' not in has_part  # SH-04 (D90)
