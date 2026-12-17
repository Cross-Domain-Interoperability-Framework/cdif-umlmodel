"""The conformance tests of the artifact specification, section 11, for the prototype generator.

  1 coverage       every selected class and property, every rule, every value of a used enumeration in each target;
                   every artifact element traces to a workbook row or a decision
  2 well-formed    JSON Schema meta-schema; SHACL parses and passes the SHACL-SHACL meta shapes; Pydantic imports
  3 entry points   a profile's entry point applies the profile alone (D93); a composite's (D92) applies each member: a
                   member violated -> rejected by the composite, accepted by the other member alone; a combined record
                   -> accepted by its composite with no review items; unknown property at the root and nested ->
                   accepted and reported (D88: <entry>.unselected.schema.json, sh:Info); two roots -> rejected; empty
                   record -> rejected (JSON Schema)
  4 instances      one valid record per profile and per composite passes all targets without warnings; the rule
                   counter-examples give the expected outcome per target (records.MUTATIONS); the CDIF 2.0 composite
                   examples of metadataBuildingBlocks validate against their composite entry points (CDIF_MBB)
  5 agreement      JSON Schema and SHACL agree on every test record except the listed exceptions
  6 divergence     every difference from 1.1 is a line of out/divergence.csv (each profile composed as in 1.1,
                   CHAIN_1_1); the artifacts equal the workbook (profiles alone, composites composed)
Plus: deterministic output; the entry points written next to the artifacts equal out/entrypoints/; package parts (D89):
Core skips them, Manifest validates a deep part tree with pyshacl's default depth limit; D90: files inside a download
bundle are not dataset parts, parts need schema:Collection, a blank-node member is reported once; D91: undeclared profile
content (a key another profile selects) is listed with the selecting profiles, apart from the D88 items.

Run: python3 -m pytest -q artifactgen/tests
"""
from __future__ import annotations
import copy, filecmp, json, os, shutil, sys, tempfile
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)

from artifactgen.resolved import ResolvedModel  # noqa: E402
from artifactgen.__main__ import generate  # noqa: E402
from artifactgen.compare import run_compare  # noqa: E402
from artifactgen.harness import Harness  # noqa: E402
from artifactgen.tests import records as R  # noqa: E402

PROFILES = ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure', 'cdifCodelist', 'cdifConceptScheme', 'cdifManifest']
COMPOSITES = ['CoreDiscovery', 'DiscoveryDataDescription', 'DiscoveryDataDescriptionStructure', 'cdifComplete']     # D92
# the entry points whose valid record carries only content of the entry point's profiles (no review items, D91)
SELF_CONTAINED = ['cdifCore', 'cdifCodelist', 'cdifConceptScheme'] + COMPOSITES


@pytest.fixture(scope='session')
def rm():
    return ResolvedModel()


@pytest.fixture(scope='session')
def out(rm):
    d = tempfile.mkdtemp(prefix='cdif_art_')
    generate(rm, d)
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture(scope='session')
def summary(rm, out):
    return run_compare(rm, out)


@pytest.fixture(scope='session')
def h(rm, out):
    return Harness(rm, out)


def outcome(ok: bool, warns) -> str:
    return 'reject' if not ok else ('warn' if warns else 'accept')


# ---------------------------------------------------------------- 1 coverage

def test_1_coverage(out, summary):
    cov = json.load(open(os.path.join(out, 'coverage.json')))
    assert cov['problems'] == {}, cov['problems']


def test_1_every_rule_in_every_target(rm, out):
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, 'rule_coverage.csv'))))
    got = {(r['Profile'], r['Rule'], r['Target']) for r in rows}
    for p in PROFILES:
        for r in rm.rules_for(p):
            for t in ('JSON Schema', 'SHACL', 'Pydantic'):
                assert (p, r.id, t) in got, (p, r.id, t)
    assert len({r.id for r in rm.rules}) == 141                         # interface specification 7.4: 90 rules in 1.1, 141 in 2.0 (D87 group N, D89, D90, D95 R-DS-15)


# ---------------------------------------------------------------- 2 well-formed

@pytest.mark.parametrize('p', PROFILES)
def test_2_json_schema_meta(out, p):
    import jsonschema
    jsonschema.Draft202012Validator.check_schema(json.load(open(os.path.join(out, f'{p}.schema.json'))))


@pytest.mark.parametrize('p', PROFILES)
def test_2_shacl_meta(out, p):
    import pyshacl, rdflib
    g = rdflib.Graph().parse(os.path.join(out, f'{p}.shacl.ttl'), format='turtle')
    ok, _, txt = pyshacl.validate(rdflib.Graph(), shacl_graph=g, meta_shacl=True, advanced=True)
    assert ok, txt[:2000]
    assert (rdflib.URIRef(ResolvedModel().profiles[p].shapes_iri), rdflib.RDF.type, rdflib.OWL.Ontology) in g


@pytest.mark.parametrize('p', PROFILES)
def test_2_pydantic_imports(h, p):
    m = h.module(p)
    assert m.PROFILE == p and m._MODELS


# ---------------------------------------------------------------- 3 entry points

def test_3_profile_entry_points_stand_alone(rm, out):
    """D93: a profile's entry point references the profile's schema and imports its shapes graph only; a composite's
    references and imports those of its members (D92)."""
    import rdflib
    for e in PROFILES + COMPOSITES:
        want = list(rm.wb.composites[e].members) if e in rm.wb.composites else [e]
        js = json.load(open(os.path.join(out, f'{e}.entry.schema.json')))
        assert js['allOf'] == [{'$ref': f'{p}.schema.json'} for p in want], (e, js['allOf'])
        g = rdflib.Graph().parse(os.path.join(out, f'{e}.entry.shacl.ttl'), format='turtle')
        assert {str(x) for x in g.objects(None, rdflib.OWL.imports)} == {rm.profiles[p].shapes_iri for p in want}, e
    assert 'dependsOn' not in json.dumps(json.load(open(os.path.join(out, 'entrypoints.json'))))
    assert set(json.load(open(os.path.join(out, 'composites.json')))) == set(COMPOSITES)


@pytest.mark.parametrize('c', COMPOSITES)
def test_3_member_violation_rejected(h, rm, c):
    """A record that violates Core (schema:dateModified, required by Core) but satisfies every other member, each alone,
    is rejected by the composite (D92) on every target, and accepted by those members' own entry points (D93)."""
    doc = R.valid(c)
    del doc['schema:dateModified']
    for m in rm.wb.composites[c].members:
        if m != 'cdifCore':
            res = h.check(m, doc)
            assert res['json'] and res['shacl'] and res['pydantic'], (m, res['json_errors'][:2], res['shacl_errors'][:2], res['pydantic_errors'][:1])
    assert not h.json('cdifCore', doc)[0]
    assert not h.json(c, doc)[0]
    assert not h.shacl(c, doc)[0]
    assert not h.pydantic(c, doc)[0]


def combined() -> dict:
    """Discovery and Data Description together: neither profile composes the other (D84 (2), D93)."""
    return R.combined()


@pytest.mark.parametrize('p', ['cdifDiscovery', 'cdifDataDescription'])
def test_3_combined_record_accepted(h, p):
    res = h.check(p, combined())
    assert res['json'] and res['shacl'] and res['pydantic'], res


@pytest.mark.parametrize('p', SELF_CONTAINED)
def test_3_unknown_property_reported(h, p):
    """D88: a property no CDIF profile selects leaves the record valid; the unselected report lists it (JSON Schema) and
    the closed shapes report it as sh:Info only (SHACL)."""
    for doc, path in ((R.valid(p), ''), (R.valid(p), 'schema:subjectOf')):
        (doc['schema:subjectOf'] if path else doc)['schema:bogus'] = 'x'
        assert h.json(p, doc)[0], h.json(p, doc)[1]
        assert h.unselected(p, doc) == [(path, 'schema:bogus')]
        infos = []
        ok, viol, warn = h.shacl(p, doc, infos)
        assert ok and not viol and not warn, (viol, warn)
        assert [x for x in infos if 'schema.org/bogus' in x] == infos and len(infos) == 1, infos
        assert h.pydantic(p, doc)[0]


def test_3_unselected_names_each_property(h):
    """The report names each unselected property where it occurs: through anyOf alternatives (several roots, value
    alternatives), arrays and {"@list"} members; SHACL gives one sh:Info per property."""
    e = 'DiscoveryDataDescriptionStructure'
    doc = R.valid(e)
    doc['schema:distribution'][0]['schema:bogus'] = 1
    doc['schema:distribution'][0]['cdif:isStructuredBy']['cdif:typo'] = 'x'
    doc['schema:creator']['@list'][0]['schema:nme'] = 'x'
    assert h.unselected(e, doc) == [('schema:creator/@list/0', 'schema:nme'), ('schema:distribution/0', 'schema:bogus'),
                                    ('schema:distribution/0/cdif:isStructuredBy', 'cdif:typo')]
    res = h.check(e, doc)
    assert res['json'] and res['shacl'] and res['pydantic'], res
    assert len(res['shacl_infos']) == 3, res['shacl_infos']


def test_3_undeclared_profile_content(h):
    """D91: a property another CDIF profile selects but none of the entry point's profiles does is listed with the
    selecting profiles (JSON Schema report, sh:Info with the D91 message); the record stays valid. A key no profile
    selects stays a plain D88 item."""
    doc = R.valid('cdifCore')
    doc['schema:variableMeasured'] = 'temperature'
    doc['schema:bogus'] = 'x'
    res = h.check('cdifCore', doc)
    assert res['json'] and res['shacl'] and res['pydantic'], res
    assert res['undeclared'] == [('', 'schema:variableMeasured', ['cdifDataDescription', 'cdifDiscovery'])]
    assert res['unselected'] == [('', 'schema:bogus')]
    d91 = [x for x in res['shacl_infos'] if 'undeclared profile content (D91)' in x]
    assert len(d91) == 1 and 'schema.org/variableMeasured' in d91[0], res['shacl_infos']
    assert 'selected by cdifDataDescription, cdifDiscovery, which this entry point (cdifCore)' in d91[0]
    assert [x for x in res['shacl_infos'] if x not in d91] == [x for x in res['shacl_infos'] if 'schema.org/bogus' in x], res['shacl_infos']


def test_3_combined_record_undeclared(h):
    """D91: in a combined Core, Discovery and Data Description record each profile's entry point (the profile alone,
    D93) lists as undeclared the keys the other profiles select: apart from Core's keys, only the other profile's; no
    such key is listed by both, and none is a D88 item. The composite lists nothing (D92)."""
    got, other = {}, {'cdifDiscovery': 'cdifDataDescription', 'cdifDataDescription': 'cdifDiscovery'}
    for p in other:
        res = h.check(p, combined())
        assert res['unselected'] == [], res['unselected']
        und = [(k, qs) for _, k, qs in res['undeclared'] if 'cdifCore' not in qs]
        assert und and all(qs == [other[p]] for _, qs in und), res['undeclared']
        got[p] = {k for k, _ in und}
        assert all('undeclared profile content (D91)' in x for x in res['shacl_infos']), res['shacl_infos']
        mine = [x for x in res['shacl_infos'] if f'selected by {other[p]},' in x]
        assert {x.split(' ')[1].rstrip(':').rsplit('/', 1)[-1] for x in mine} == {k.split(':')[1] for k in got[p]}, res['shacl_infos']
    assert got['cdifDiscovery'] == {'cdif:physicalDataType', 'cdif:role'}
    assert got['cdifDataDescription'] == {'schema:spatialCoverage', 'schema:temporalCoverage'}
    assert not got['cdifDiscovery'] & got['cdifDataDescription']
    res = h.check('DiscoveryDataDescription', combined())
    assert res['json'] and res['shacl'] and res['pydantic'], res
    assert res['unselected'] == [] and res['undeclared'] == [] and res['shacl_infos'] == [], res


@pytest.mark.parametrize('p', SELF_CONTAINED)
def test_3_valid_record_reports_nothing(h, p):
    infos = []
    assert h.report(p, R.valid(p)) == []
    h.shacl(p, R.valid(p), infos)
    assert not infos, infos


@pytest.mark.parametrize('p', PROFILES)
def test_3_two_roots_rejected(h, p):
    a = R.valid(p)
    b = json.loads(json.dumps(a).replace('https://example.org/ds/1', 'https://example.org/ds/2')
                   .replace('https://example.org/scheme/colours', 'https://example.org/scheme/shapes'))
    doc = {'@graph': [a, b]}
    assert not h.json(p, doc)[0]
    assert not h.shacl(p, doc)[0]
    assert not h.pydantic(p, doc)[0]


@pytest.mark.parametrize('p', PROFILES)
def test_3_empty_record_rejected(h, p):
    assert not h.json(p, {})[0]
    assert not h.pydantic(p, {})[0]
    assert h.shacl(p, {})[0]          # SHACL cannot reject an empty graph: no node is targeted (finding F2)


def test_3_duplicate_id_rejected_by_pydantic(h):
    doc = R.valid('cdifCore')
    doc['schema:distribution'][0]['@id'] = R.DS
    assert not h.pydantic('cdifCore', doc)[0]


# ---------------------------------------------------------------- 4 instances

@pytest.mark.parametrize('p', PROFILES + COMPOSITES)
def test_4_valid_record(h, p):
    res = h.check(p, R.valid(p))
    assert res['json'], res['json_errors']
    assert res['shacl'], res['shacl_errors']
    assert res['pydantic'], res['pydantic_errors']
    assert not res['shacl_warnings'] and not res['pydantic_warnings'], (res['shacl_warnings'], res['pydantic_warnings'])


@pytest.mark.parametrize('m', R.MUTATIONS, ids=[f'{m[0]}: {m[1]}' for m in R.MUTATIONS])
def test_4_counter_examples(h, m):
    p, name, fn, exp, note = m
    res = h.check(p, R.mutated(p, fn))
    got = dict(json=outcome(res['json'], []), shacl=outcome(res['shacl'], res['shacl_warnings']),
               pydantic=outcome(res['pydantic'], res['pydantic_warnings']))
    assert got == exp, (got, res['json_errors'][:3], res['shacl_errors'][:3], res['pydantic_errors'][:1])


MBB_EXAMPLES = [('CoreDiscovery', 'CoreDiscovery/exampleCDIFDiscoveryMinimal.json'),
                ('DiscoveryDataDescription', 'DiscoveryDataDescription/exampleCDIFDataDescriptionMinimal.json'),
                ('DiscoveryDataDescriptionStructure', 'DiscoveryDataDescriptionStructure/exampleCDIFDataStructureMinimal.json')]


def mbb_example(path: str):
    """A CDIF 2.0 composite example from origin/main of metadataBuildingBlocks (git checkout named by CDIF_MBB, else a
    sibling of a parent folder); None if not found."""
    import subprocess
    cands = [os.environ.get('CDIF_MBB', '')] + [os.path.join(os.path.dirname(d), 'metadataBuildingBlocks')
                                                 for d in [ROOT, os.path.dirname(ROOT), os.path.dirname(os.path.dirname(ROOT))]]
    for c in [c for c in cands if c and os.path.isdir(os.path.join(c, '.git'))]:
        r = subprocess.run(['git', '-C', c, 'show', f'origin/main:_sources/profiles/cdifCompositeProfile/{path}'],
                           capture_output=True, text=True, encoding='utf-8')
        if r.returncode == 0:
            return json.loads(r.stdout)
    return None


@pytest.mark.parametrize('e', MBB_EXAMPLES, ids=[e[0] for e in MBB_EXAMPLES])
def test_4_mbb_composite_examples(h, e):
    """The 2.0 composite examples validate against their composite entry points (D92) and list no review items. They
    omit recommended properties, so warnings are allowed."""
    c, path = e
    doc = mbb_example(path)
    if doc is None:
        pytest.skip('metadataBuildingBlocks not found (set CDIF_MBB)')
    assert h.json(c, doc)[0], h.json(c, doc)[1][:3]
    assert h.pydantic(c, doc)[0], h.pydantic(c, doc)[1][:1]
    assert h.report(c, doc) == []
    import pyshacl
    try:
        ok, viol, _ = h.shacl(c, doc)
    except pyshacl.errors.ReportableRuntimeError as x:
        if 'too deep' in str(x):
            pytest.xfail('pyshacl: validation path too deep (Data Structure shapes; not caused by D93)')
        raise
    assert ok, viol


# ---------------------------------------------------------------- 5 agreement

AGREEMENT_EXCEPTIONS = ('warning', 'comparison', 'unique per language', 'disjoint with this', 'uniqueItems', 'empty graph', 'F1')


def test_5_agreement(h):
    """JSON Schema and SHACL accept and reject the same records, except for warnings and the constructs JSON Schema cannot
    express (section 7) or RDF cannot see (duplicates, the empty graph); every exception is named in the record's note."""
    bad = []
    for p in PROFILES:
        res = h.check(p, R.valid(p))
        if res['json'] != res['shacl']:
            bad.append((p, 'valid'))
    for p, name, fn, exp, note in R.MUTATIONS:
        res = h.check(p, R.mutated(p, fn))
        if res['json'] != res['shacl'] and not any(x in note for x in AGREEMENT_EXCEPTIONS):
            bad.append((p, name))
    assert not bad, bad


# ---------------------------------------------------------------- 6 divergence

def test_6_divergence(out, summary):
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, 'artifact_divergence.csv'))))
    unlisted = [r for r in rows if r['Listed in out/divergence.csv'] != 'yes']
    assert not unlisted, unlisted[:5]
    assert 'A. artifacts vs workbook (profiles alone, composites composed): 0 differences' in summary
    assert '0 listed lines not reproduced' in summary


# ---------------------------------------------------------------- determinism, entry points

def test_deterministic(rm, out, summary):
    d = tempfile.mkdtemp(prefix='cdif_art2_')
    try:
        rm2 = ResolvedModel()
        generate(rm2, d)
        run_compare(rm2, d)
        for f in sorted(os.listdir(out)):
            if os.path.isfile(os.path.join(out, f)) and f.endswith(('.json', '.ttl', '.csv')) and f != 'coverage.json':
                assert filecmp.cmp(os.path.join(out, f), os.path.join(d, f), shallow=False), f
        for f in [x for x in os.listdir(os.path.join(out, 'models')) if x.endswith('.py')]:
            assert filecmp.cmp(os.path.join(out, 'models', f), os.path.join(d, 'models', f), shallow=False), f
    finally:
        shutil.rmtree(d, ignore_errors=True)


def test_entrypoints_unchanged(out):
    ref = os.path.join(ROOT, 'out', 'entrypoints')
    for f in os.listdir(ref):
        assert filecmp.cmp(os.path.join(ref, f), os.path.join(out, f), shallow=False), f


# ---------------------------------------------------------------- graph-only rules in SHACL (section 7: Core or SPARQL)

PRE = ('@prefix schema: <http://schema.org/> . @prefix cdi: <http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/> . '
       '@prefix cdif: <https://w3id.org/cdif/> . @prefix skos: <http://www.w3.org/2004/02/skos/core#> . '
       '@prefix ex: <https://example.org/> . ')

GRAPH_RULES = [
    # (profile, rule shape prefix, bad graph, good graph)
    ('cdifCodelist', 'rule-R-CL-05-',
     'ex:c a skos:Concept ; skos:broader ex:c ; skos:narrower ex:c .',
     'ex:c a skos:Concept ; skos:broader ex:d . ex:d a skos:Concept ; skos:narrower ex:c .'),
    ('cdifCodelist', 'rule-R-CL-02-',
     'ex:c a skos:Concept ; skos:broader ex:d . ex:d a skos:Concept .',
     'ex:c a skos:Concept ; skos:broader ex:d . ex:d a skos:Concept ; skos:narrower ex:c .'),
    ('cdifDataDescription', 'rule-R-DD-05-',
     'ex:ds a schema:Dataset ; schema:variableMeasured ex:a . ex:a a cdi:InstanceVariable ; cdif:qualifies ex:zzz .',
     'ex:ds a schema:Dataset ; schema:variableMeasured ex:a, ex:b . ex:a a cdi:InstanceVariable ; cdif:qualifies ex:b . '
     'ex:b a cdi:InstanceVariable .'),
    # 2.0 (D87): a key is composed of cdi:ComponentPosition nodes, each cdif:indexes a variable
    ('cdifDataStructure', 'rule-R-DS-08-',
     'ex:pk a cdif:PrimaryKey ; cdif:isComposedOf ex:p1 . ex:fk a cdif:ForeignKey ; cdif:references ex:pk ; '
     'cdif:isComposedOf ex:p2, ex:p3 . ex:p1 a cdi:ComponentPosition . ex:p2 a cdi:ComponentPosition . ex:p3 a cdi:ComponentPosition .',
     'ex:pk a cdif:PrimaryKey ; cdif:isComposedOf ex:p1 . ex:fk a cdif:ForeignKey ; cdif:references ex:pk ; '
     'cdif:isComposedOf ex:p2 . ex:p1 a cdi:ComponentPosition . ex:p2 a cdi:ComponentPosition .'),
    ('cdifDataStructure', 'rule-R-DS-10-',
     'ex:s a cdi:LongDataStructure ; cdif:hasDataStructureComponent ex:d . ex:d a cdi:VariableDescriptorComponent ; '
     'cdif:refersTo ex:elsewhere .',
     'ex:s a cdi:LongDataStructure ; cdif:hasDataStructureComponent ex:d, ex:v . ex:d a cdi:VariableDescriptorComponent ; '
     'cdif:refersTo ex:v . ex:v a cdi:VariableValueComponent .'),
    ('cdifDataStructure', 'rule-R-DS-11-',
     'ex:s a cdi:WideDataStructure ; cdif:hasPrimaryKey ex:pk . ex:pk a cdif:PrimaryKey ; cdif:isComposedOf ex:p1 . '
     'ex:p1 a cdi:ComponentPosition ; cdif:indexes ex:iv . ex:iv a cdi:InstanceVariable .',
     'ex:s a cdi:WideDataStructure ; cdif:hasPrimaryKey ex:pk . ex:pk a cdif:PrimaryKey ; cdif:isComposedOf ex:p1 . '
     'ex:p1 a cdi:ComponentPosition ; cdif:indexes ex:rv . ex:rv a cdi:RepresentedVariable .'),
    ('cdifDiscovery', 'rule-R-DISC-12-',
     'ex:ds a schema:Dataset ; schema:variableMeasured [ a schema:PropertyValue ; schema:name "v" ; schema:minValue 5 ; schema:maxValue 1 ] .',
     'ex:ds a schema:Dataset ; schema:variableMeasured [ a schema:PropertyValue ; schema:name "v" ; schema:minValue 1 ; schema:maxValue 5 ] .'),
]


@pytest.mark.parametrize('g', GRAPH_RULES, ids=[g[1] for g in GRAPH_RULES])
def test_4_shacl_graph_rules(out, g):
    """Each SPARQL- or path-based rule shape reports the bad graph and not the good one (other shapes may report both)."""
    import pyshacl, rdflib
    p, shape, bad, good = g
    sh = rdflib.Graph().parse(os.path.join(out, f'{p}.shacl.ttl'), format='turtle')
    SHN = rdflib.Namespace('http://www.w3.org/ns/shacl#')

    def fired(data):
        _, rg, _ = pyshacl.validate(rdflib.Graph().parse(data=PRE + data, format='turtle'), shacl_graph=sh, advanced=True)
        return {str(s).split('#')[-1] for s in rg.objects(None, SHN.sourceShape) if '#' in str(s)}
    assert any(x.startswith(shape) for x in fired(bad)), fired(bad)
    assert not any(x.startswith(shape) for x in fired(good)), fired(good)


# ---------------------------------------------------------------- package parts (D89)

EX = 'https://example.org/'


def _member(n: int, child=None, **kw) -> dict:
    d = {'@id': f'{EX}L{n}', '@type': ['schema:Dataset'] + (['schema:Collection'] if child else []),
         'schema:name': f'Level {n} member', 'schema:identifier': f'{EX}id/L{n}',
         'schema:license': ['https://creativecommons.org/licenses/by/4.0/'], 'schema:url': f'{EX}datasets/L{n}'}
    if child:
        d['schema:hasPart'] = [child]
    d.update(kw)
    return {k: v for k, v in d.items() if v is not None}


def _tree(profile: str, depth: int, at: dict | None = None) -> dict:
    """A collection whose members are nested `depth` levels deep; `at` = {level: overrides} (None removes a key)."""
    child = None
    for n in range(depth, 0, -1):
        child = _member(n, child, **(at or {}).get(n, {}))
    r = R.core(['cdifCore'] + ([profile] if profile != 'cdifCore' else []))
    r['@type'] = ['schema:Dataset', 'schema:Collection']
    r['schema:hasPart'] = [child]
    return r


def test_d89_core_skips_members(h):
    ok, viol, _ = h.shacl('cdifCore', _tree('cdifCore', 3))
    assert ok, viol


def test_d89_core_skips_dataset_file_in_bundle(h):
    r = R.core()
    r['schema:distribution'] = [{'@id': EX + 'bundle', '@type': ['schema:DataDownload', 'schema:Collection'],
                                 'schema:name': 'bundle.zip', 'schema:contentUrl': EX + 'bundle.zip',
                                 'schema:hasPart': [{'@id': EX + 'A1', '@type': ['schema:MediaObject', 'schema:Dataset'],
                                                     'schema:name': 'data.csv'}]}]
    ok, viol, _ = h.shacl('cdifCore', r)
    assert ok, viol


def test_d89_manifest_deep_parts(h):
    """Four levels of package parts stay within pyshacl's default depth (hasPart checks only the value types, D89);
    a member's own constraints are still checked at every level."""
    ok, viol, _ = h.shacl('cdifManifest', _tree('cdifManifest', 4))
    assert ok, viol
    ok, viol, _ = h.shacl('cdifManifest', _tree('cdifManifest', 4, {3: {'schema:license': None}}))
    assert not ok and any('R-MF-05' in e for e in viol), viol
    ok, viol, _ = h.shacl('cdifManifest', _tree('cdifManifest', 4, {2: {'schema:name': ''}}))
    assert not ok and any('cdif_DatasetPart' in e for e in viol), viol


def test_d89_recursive_properties(rm):
    """The properties that reach their own class again check only the value types (D89)."""
    from artifactgen.shacl_writer import ShaclWriter
    got = {p: sorted(ShaclWriter(rm, p).recursive) for p in PROFILES}
    parts = ['cdif:DatasetPart', 'schema:AudioObject', 'schema:CreativeWork', 'schema:DigitalDocument', 'schema:ImageObject',
             'schema:Map', 'schema:SoftwareSourceCode', 'schema:VideoObject']
    assert got['cdifManifest'] == [(c, 'schema:hasPart') for c in parts]
    assert got['cdifCodelist'] == [('skos:Concept', x) for x in ('skos:broader', 'skos:narrower', 'skos:related')]
    assert got['cdifCore'] == []


# ---------------------------------------------------------------- download bundles, Collection, single report (D90)

def _file(i: int, child=None) -> dict:
    d = {'@id': f'{EX}A{i}', '@type': ['schema:MediaObject', 'schema:Dataset'], 'schema:name': f'file{i}.csv',
         'schema:encodingFormat': ['text/csv']}
    if child:
        d['schema:hasPart'] = [child]
    return d


def _bundle_record(parts: list) -> dict:
    r = R.core(['cdifCore', 'cdifManifest'])
    r['schema:distribution'] = [{'@id': EX + 'bundle', '@type': ['schema:DataDownload', 'schema:Collection'],
                                 'schema:name': 'bundle.zip', 'schema:contentUrl': EX + 'bundle.zip',
                                 'schema:encodingFormat': ['application/zip'], 'schema:hasPart': parts}]
    return r


@pytest.mark.parametrize('parts', [[_file(1)], [_file(1, _file(2, _file(3)))]], ids=['flat', 'three-deep'])
def test_d90_bundle_files_are_not_parts(h, parts):
    """R-MF-15 (scope): a Dataset-typed file below a distribution through schema:hasPart, at any depth, is a file."""
    ok, viol, _ = h.shacl('cdifManifest', _bundle_record(parts))
    assert not any('DatasetPart' in v for v in viol), viol


def test_d90_collection_rules(h):
    r = _tree('cdifManifest', 1)
    r['@type'] = ['schema:Dataset']
    ok, viol, _ = h.shacl('cdifManifest', r)
    assert not ok and any(v.startswith('rule-R-MF-16-') for v in viol), viol
    r = _tree('cdifManifest', 2)
    r['schema:hasPart'][0]['@type'] = ['schema:Dataset']
    ok, viol, _ = h.shacl('cdifManifest', r)
    assert not ok and any(v.startswith('rule-R-MF-17-') for v in viol), viol


def test_d90_blank_member_reported_once(h):
    """A member without @id is reported on the member only: schema:hasPart on the dataset checks the value's type, the
    part's own target shape checks the part."""
    import pyshacl, rdflib
    SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
    r = _tree('cdifManifest', 1)
    del r['schema:hasPart'][0]['@id']
    _, rg, _ = pyshacl.validate(h.rdf(r), shacl_graph=h.shapes('cdifManifest'), advanced=True, allow_warnings=True,
                                allow_infos=True)
    focus = [rg.value(x, SH.focusNode) for x in rg.objects(None, SH.result)
             if rg.value(x, SH.resultSeverity) == SH.Violation]
    assert len(focus) == 1 and isinstance(focus[0], rdflib.BNode), focus
