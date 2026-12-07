"""Stage 5 tests: comments from docs/ and generated texts.
Run: python3 -m unittest discover -s generator/tests -t .
"""
from __future__ import annotations
import os, shutil, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from generator.load import load                                    # noqa: E402
from generator.build_profiles import build_model                     # noqa: E402
from generator.comments import add_comments, invalid_comments, CommentBuilder  # noqa: E402
from generator.xmi import write_xmi                                  # noqa: E402
from generator.validate_xmi import validate                          # noqa: E402


class Comments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))
        cls.m, _ = build_model(cls.wb)
        cls.problems = add_comments(cls.wb, cls.m)

    def test_every_docs_entry_placed(self):
        self.assertEqual(self.problems, [])

    def test_valid_rst(self):
        self.assertEqual(invalid_comments(self.m), [])

    def test_no_bootstrap_or_include_left(self):
        for e in self.m.elements():
            self.assertNotIn('.. bootstrap:', e.comment, e.id)
            self.assertNotIn('literalinclude', e.comment, e.id)

    def test_heading_order_d26(self):
        order = ['Definition', 'Source definition', 'Examples', 'Explanatory notes']
        for e in self.m.elements():
            heads = [l for i, l in enumerate(e.comment.split('\n')) if l in order and
                     e.comment.split('\n')[i + 1:i + 2] == ['=' * len(l)]] if e.comment else []
            self.assertEqual(heads, [h for h in order if h in heads], e.id)

    def test_samples(self):
        d = self.m.get('schema.Dataset').comment
        self.assertTrue(d.startswith('Definition\n=========='))
        self.assertIn('[schema.org: https://schema.org/Dataset]', d)
        self.assertIn('Union (U1-U3, D73)', self.m.get('unions.ConceptOrTerm').comment)
        self.assertIn('Excluded in cdifDiscovery [0..0]', self.m.get('cdifDiscovery.VariableMeasuredOrInstanceVariable.instanceVariable').comment)
        sel = self.m.get('cdifCore.SelectionInformation.schemaDataDownload').comment
        self.assertIn('Property notes', sel)
        self.assertIn('encodingFormat', sel)

    def test_unplaced_docs_reported(self):
        tmp = tempfile.mkdtemp(prefix='cdif_docs_')
        try:
            shutil.copytree(os.path.join(ROOT, 'docs'), os.path.join(tmp, 'docs'))
            with open(os.path.join(tmp, 'docs', 'schema', 'NoSuchClass.rst'), 'w') as fh:
                fh.write('NoSuchClass\n===========\n\nDefinition\n----------\n\nText.\n')
            m, _ = build_model(self.wb)
            probs = CommentBuilder(self.wb, m, os.path.join(tmp, 'docs')).build()
            self.assertIn('docs entry schema.NoSuchClass has no element in the model', probs)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_xmi_with_comments(self):
        tmp = tempfile.mkdtemp(prefix='cdif_c_')
        a, b = os.path.join(tmp, 'a.xmi'), os.path.join(tmp, 'b.xmi')
        ta = write_xmi(self.m, self.wb, a)
        m2, _ = build_model(load(os.path.join(ROOT, 'workbook_src'))); add_comments(self.wb, m2)
        self.assertEqual(write_xmi(m2, self.wb, b), ta)                # deterministic
        self.assertEqual(validate(a), [])
        self.assertIn('xmi:id="schema.Dataset.ownedComment"', ta)


if __name__ == '__main__':
    unittest.main()
