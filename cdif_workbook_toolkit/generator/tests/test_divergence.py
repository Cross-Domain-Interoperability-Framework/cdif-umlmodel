"""Stage 6 tests: divergence against the draft model and the 1.1 artifacts, entry points, the round-trip comparer.
Run: python3 -m unittest discover -s generator/tests -t .
"""
from __future__ import annotations
import contextlib, csv, io, json, os, shutil, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from generator.load import load                                       # noqa: E402
from generator.divergence.common import KIND_RULES, aliases, property_aliases  # noqa: E402
from generator.divergence.draft import read                            # noqa: E402
from generator.divergence.model_diff import ModelDiff                  # noqa: E402
from generator.divergence.report import run_all, DRAFT                 # noqa: E402
from generator.divergence.entrypoints import schema_entry, shacl_entry, unselected_schema  # noqa: E402
from generator.tools import compare_xmi                                # noqa: E402


class Divergence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))
        cls.tmp = tempfile.mkdtemp(prefix='cdif_div_')
        cls.r = run_all(cls.wb, cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_draft_reader(self):
        d = read(DRAFT)
        self.assertEqual(len(d.classes), 75)
        self.assertEqual(len(d.profiles), 8)
        self.assertIn('cdi:typeOfStatistic', [p.curie for p in d.classes['cdi.Statistics'].props])

    def test_every_draft_classifier_matched(self):
        self.assertEqual(self.r['unmatched'], [])

    def test_aliases_resolve(self):
        for k, a in aliases().items():
            self.assertIn(k, read(DRAFT).classes, k)
            if a['Successor']:
                self.assertTrue(a['Successor'] in self.wb.classes or a['Successor'].startswith('xsd:'), a['Successor'])
            self.assertTrue(a['Decision refs'])
        for (c, p), a in property_aliases().items():
            self.assertIn(c, read(DRAFT).classes)
            self.assertTrue(a['Decision refs'])

    def test_every_difference_classified(self):
        for d in self.r['diffs']:
            self.assertIn(d.kind, KIND_RULES)
            self.assertTrue(d.refs, d.subject)
            self.assertIn(d.ref_source, ('alias', 'row', 'rule'))

    def test_samples(self):
        by = {(d.kind, d.subject): d for d in self.r['diffs']}
        self.assertEqual(by[('class.package', 'cdi:InstanceVariable')].draft, 'cdif:InstanceVariable')
        self.assertEqual(by[('class.replaced', 'cdif.CdifConceptOrTerm')].generated, 'unions:ConceptOrTerm')
        self.assertIn(('profile.removed', 'CDIFProvenance'), by)
        self.assertEqual(by[('property.renamed', 'time:ProperInterval time:intervalStartedBy')].refs, 'D05')
        k = by[('schema.key', 'cdifDataStructure cdi:DataStructure cdif:hasDataStructureComponent')]
        self.assertEqual(k.draft, 'cdi:has_DataStructureComponent')

    def test_unmatched_reported_without_alias(self):
        tmp = tempfile.mkdtemp(prefix='cdif_alias_')
        try:
            p = os.path.join(tmp, 'aliases.csv')
            rows = [r for k, r in aliases().items() if k != 'common.ObjectReference']
            with open(p, 'w', encoding='utf-8', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
            md = ModelDiff(self.wb, read(DRAFT), p)
            md.run()
            self.assertEqual(md.unmatched, ['common.ObjectReference'])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_deterministic(self):
        tmp = tempfile.mkdtemp(prefix='cdif_div2_')
        try:
            run_all(load(os.path.join(ROOT, 'workbook_src')), tmp)
            for f in ('divergence.csv', 'divergence_report.md', 'entrypoints/entrypoints.json', 'entrypoints/cdifDataStructure.entry.shacl.ttl'):
                self.assertEqual(open(os.path.join(tmp, f), encoding='utf-8').read(),
                                 open(os.path.join(self.tmp, f), encoding='utf-8').read(), f)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_entrypoints(self):
        import rdflib
        for p in self.wb.profiles:
            js = json.load(open(os.path.join(self.tmp, 'entrypoints', f'{p}.entry.schema.json')))
            self.assertEqual([x['$ref'] for x in js['allOf']], [f'{p}.schema.json'])   # D88: open; D93: standalone
            self.assertTrue(os.path.exists(os.path.join(self.tmp, 'entrypoints', f'{p}.unselected.schema.json')))
            g = rdflib.Graph(); g.parse(data=shacl_entry(self.wb, p), format='turtle')
            self.assertEqual(len(list(g.objects(None, rdflib.OWL.imports))), 1)
        self.assertEqual(schema_entry(self.wb, 'cdifCore')['allOf'][0], {'$ref': 'cdifCore.schema.json'})


class ClosedEntryPoints(unittest.TestCase):
    """D82 (3), D84 (2), amended by D88: open profile schemas and entry points; the closed check is a report of the
    properties no CDIF profile selects (unselected.schema.json errors, SHACL sh:Info results), not a violation."""
    @classmethod
    def setUpClass(cls):
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))

    def validator(self, p):
        import jsonschema
        return jsonschema.Draft202012Validator(unselected_schema(self.wb, p))

    RECORD = {'@context': {}, '@id': 'https://doi.org/x', '@type': 'schema:Dataset', 'schema:name': 'x', 'schema:url': 'https://e.org',
              'schema:variableMeasured': [{'@type': ['cdi:InstanceVariable', 'cdif:VariableMeasured'], 'schema:name': 'v'}],
              'schema:distribution': [{'@type': ['schema:DataDownload', 'cdi:StructuredDataSet'], 'schema:contentUrl': 'https://e.org/d.csv'}],
              'schema:creator': {'@list': [{'@type': 'schema:Person', 'schema:name': 'A'}]},
              'schema:subjectOf': {'@type': 'schema:Dataset', 'schema:additionalType': [{'@id': 'dcat:CatalogRecord'}],
                                   'schema:about': {'@id': '#ds'}, 'dcterms:conformsTo': [{'@id': 'https://w3id.org/cdif/core/1.1'}]}}

    def test_combined_record_passes_and_unknown_keys_fail(self):
        v = self.validator('DiscoveryDataDescriptionStructure')       # D93: a composite
        self.assertTrue(v.is_valid(self.RECORD), [e.message[:120] for e in v.iter_errors(self.RECORD)])
        self.assertFalse(v.is_valid({**self.RECORD, 'schema:bogus': 1}))
        nested = json.loads(json.dumps(self.RECORD)); nested['schema:distribution'][0]['schema:bogus'] = 1
        self.assertFalse(v.is_valid(nested))

    def test_shacl_closed(self):
        import pyshacl, rdflib
        sh = rdflib.Graph().parse(data=shacl_entry(self.wb, 'DiscoveryDataDescriptionStructure'), format='turtle')
        pre = '@prefix schema: <http://schema.org/> . <https://doi.org/x> a schema:Dataset ; schema:name "x"'
        data = rdflib.Graph().parse(data=pre + ' ; schema:bogus 1 .', format='turtle')
        conforms, rg, _ = pyshacl.validate(data, shacl_graph=sh)
        self.assertFalse(conforms)                       # D88: listed as an sh:Info result, never a violation
        SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
        self.assertEqual(set(rg.objects(None, SH.resultSeverity)), {SH.Info})
        self.assertIn(rdflib.URIRef('http://schema.org/bogus'), set(rg.objects(None, SH.resultPath)))
        self.assertTrue(pyshacl.validate(data, shacl_graph=sh, allow_infos=True)[0])
        conforms, _, _ = pyshacl.validate(rdflib.Graph().parse(data=pre + ' .', format='turtle'), shacl_graph=sh)
        self.assertTrue(conforms)

    def shacl_ok(self, data):
        import pyshacl, rdflib
        sh = rdflib.Graph().parse(data=shacl_entry(self.wb, 'DiscoveryDataDescriptionStructure'), format='turtle')
        pre = ('@prefix schema: <http://schema.org/> . @prefix cdi: <http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/> . '
               '@prefix cdif: <https://w3id.org/cdif/> . ')
        return pyshacl.validate(rdflib.Graph().parse(data=pre + data, format='turtle'), shacl_graph=sh)[0]

    def test_shacl_shared_type_per_class(self):
        """D88: a schema:Dataset node is checked against the union of the classes typed schema:Dataset (Dataset,
        CatalogRecord, DatasetPart), so a report names each property; review 2 N1's per-class sh:or is dropped."""
        self.assertTrue(self.shacl_ok('<https://a/r> a schema:Dataset ; schema:about <https://a/x> .'))
        self.assertTrue(self.shacl_ok('<https://a/x> a schema:Dataset ; schema:name "x" .'))
        self.assertTrue(self.shacl_ok('<https://a/x> a schema:Dataset ; schema:name "x" ; schema:sdDatePublished "2026-12-14" .'))
        self.assertFalse(self.shacl_ok('<https://a/x> a schema:Dataset ; schema:name "x" ; schema:bogus "1" .'))

    def test_shacl_datatype_list_members(self):
        """Review 2 F53 and N3: a cdi:Statistic list member is closed (D96: a typed class, no longer an untyped DataType)."""
        cs = '<https://a/c> a cdi:Statistics ; cdif:statistic [ a cdi:Statistic ; cdif:content "1" %s ] .'   # D87: a plain array, as in 2.0
        self.assertTrue(self.shacl_ok(cs % ''))
        self.assertFalse(self.shacl_ok(cs % '; schema:bogus 1'))
        one = '<https://a/c> a cdi:CategoryStatistics ; cdif:statistic [ a cdi:Statistic ; cdif:content "1" %s ] .'   # D84 (1): [0..1]
        self.assertTrue(self.shacl_ok(one % ''))
        self.assertFalse(self.shacl_ok(one % '; schema:bogus 1'))

    def test_combined_profiles_outside_one_chain(self):
        """D84 (2), D91, D93: a record declaring Discovery and Data Description: each standalone entry point's report lists
        only undeclared content (the other profile's keys and Core's); what both list is Core's, which is why such a record
        is checked against a composite (Composites)."""
        rec = {**self.RECORD, 'schema:spatialCoverage': [{'@type': 'schema:Place', 'schema:name': 'Hamburg'}]}
        listed = []
        for p in ('cdifDataDescription', 'cdifDiscovery'):
            errs = list(self.validator(p).iter_errors(rec))
            self.assertTrue(all('D91' in e.schema.get('description', '') for e in errs), (p, [e.message[:120] for e in errs][:3]))
            listed.append({tuple(e.absolute_path) for e in errs})
        self.assertIn(('schema:spatialCoverage',), listed[0])
        both = {e.absolute_path[0]: e.schema['description'] for e in self.validator('cdifDiscovery').iter_errors(rec)
                if tuple(e.absolute_path) in listed[0] & listed[1]}
        self.assertTrue(both and all('cdifCore' in d for d in both.values()), both)

    def test_undeclared_profile_content(self):
        """D91: a key another profile selects is listed, naming the profiles; a key no profile selects stays a D88 error."""
        rec = {**self.RECORD, 'schema:variableMeasured': ['temperature'], 'schema:bogus': 1}
        errs = {tuple(e.absolute_path): e for e in self.validator('cdifCore').iter_errors(rec)}
        d = errs[('schema:variableMeasured',)].schema['description']
        self.assertIn('cdifDataDescription, cdifDiscovery', d)
        self.assertNotIn('D91', errs[()].schema.get('description', ''))       # schema:bogus: additionalProperties


class Composites(unittest.TestCase):
    """D92: a composite profile's entry points compose its members; its review report lists only content no member selects."""
    @classmethod
    def setUpClass(cls):
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))

    def test_composite_entry_composes_members(self):
        import rdflib
        self.assertEqual([r['$ref'] for r in schema_entry(self.wb, 'cdifComplete')['allOf']],
                         ['cdifCore.schema.json', 'cdifDiscovery.schema.json', 'cdifDataDescription.schema.json',
                          'cdifDataStructure.schema.json', 'cdifManifest.schema.json'])
        g = rdflib.Graph().parse(data=shacl_entry(self.wb, 'CoreDiscovery'), format='turtle')
        imports = {str(o) for o in g.objects(None, rdflib.OWL.imports)}
        self.assertEqual(imports, {'https://w3id.org/cdif/core/2.0/shapes', 'https://w3id.org/cdif/discovery/2.0/shapes'})

    def test_composite_report_lists_only_other_profiles(self):
        rec = {**ClosedEntryPoints.RECORD, 'schema:spatialCoverage': [{'@type': 'schema:Place', 'schema:name': 'Hamburg'}]}
        import jsonschema
        self.assertEqual(list(jsonschema.Draft202012Validator(unselected_schema(self.wb, 'DiscoveryDataDescription')).iter_errors(rec)), [])
        rec['cdif:hasPrimaryKey'] = {'@id': '#pk'}                         # Data Description's alone: undeclared (D91)
        errs = {tuple(e.absolute_path) for e in jsonschema.Draft202012Validator(unselected_schema(self.wb, 'CoreDiscovery')).iter_errors(rec)}
        self.assertEqual(errs, {('cdif:hasPrimaryKey',)})


class SingleRoot(unittest.TestCase):
    """D83 (8): the SHACL entry point rejects a record with two root nodes."""
    def test_two_roots_rejected(self):
        import pyshacl, rdflib
        wb = load(os.path.join(ROOT, 'workbook_src'))
        sh = rdflib.Graph().parse(data=shacl_entry(wb, 'cdifCore'), format='turtle')
        one = '@prefix schema: <http://schema.org/> . <https://a/x> a schema:Dataset ; schema:name "x" .'
        nested = one.replace('"x" .', '"x" ; schema:subjectOf [ a schema:Dataset ] .')
        two = one + ' <https://a/y> a schema:Dataset ; schema:name "y" .'
        ok = lambda d: pyshacl.validate(rdflib.Graph().parse(data=d, format='turtle'), shacl_graph=sh)[0]
        self.assertTrue(ok(one)); self.assertTrue(ok(nested)); self.assertFalse(ok(two))
        # D84 (5): roots are objects of schema:about (the catalog record's back-link); two such records still fail
        rec = lambda x: (f'<https://a/{x}> a schema:Dataset ; schema:name "{x}" ; schema:subjectOf <https://a/{x}r> . '
                         f'<https://a/{x}r> a schema:Dataset ; schema:about <https://a/{x}> . ')
        pre = '@prefix schema: <http://schema.org/> . '
        self.assertTrue(ok(pre + rec('x'))); self.assertFalse(ok(pre + rec('x') + rec('y')))


class RoundTripComparer(unittest.TestCase):
    def test_identical_and_changed(self):
        from generator.build_profiles import build_model
        from generator.comments import add_comments
        from generator.xmi import write_xmi
        wb = load(os.path.join(ROOT, 'workbook_src'))
        m, _ = build_model(wb); add_comments(wb, m)
        tmp = tempfile.mkdtemp(prefix='cdif_rt_')
        try:
            a, b = os.path.join(tmp, 'a.xmi'), os.path.join(tmp, 'b.xmi')
            text = write_xmi(m, wb, a)
            with open(b, 'w', encoding='utf-8') as fh:
                fh.write(text.replace('<aggregation>composite</aggregation>', '<aggregation>shared</aggregation>', 1)
                             .replace('<isOrdered>true</isOrdered>', '', 1))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(compare_xmi.main(a, a))
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    self.assertFalse(compare_xmi.main(a, b, os.path.join(tmp, 'r.md')))
            out = buf.getvalue()
            self.assertIn("aggregation: 'composite' -> 'shared'", out)
            self.assertIn("ordered: 'true' -> 'false'", out)
            self.assertTrue(os.path.exists(os.path.join(tmp, 'r.md')))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
