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
from generator.divergence.entrypoints import schema_entry, shacl_entry  # noqa: E402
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
            self.assertEqual([x['$ref'] for x in js['allOf']], [f'{x}.schema.json' for x in [p] + self.wb.deps(p)])
            g = rdflib.Graph(); g.parse(data=shacl_entry(self.wb, p), format='turtle')
            self.assertEqual(len(list(g.objects(None, rdflib.OWL.imports))), 1 + len(self.wb.deps(p)))
        self.assertEqual(schema_entry(self.wb, 'cdifCore')['allOf'], [{'$ref': 'cdifCore.schema.json'}])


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
