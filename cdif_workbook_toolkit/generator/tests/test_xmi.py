"""Stage 3 tests: the XMI written from the Universe model.
Run: python3 -m unittest discover -s generator/tests -t .
"""
from __future__ import annotations
import contextlib, io, os, re, sys, tempfile, unittest
import xml.etree.ElementTree as ET
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from generator.load import load                       # noqa: E402
from generator.build_universe import build_universe     # noqa: E402
from generator.xmi import write_xmi                     # noqa: E402
from generator.validate_xmi import validate             # noqa: E402
from generator.tools import check_uml                   # noqa: E402

XMI = '{http://www.omg.org/spec/XMI/20131001}'


class Xmi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='cdif_xmi_')
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))
        cls.m, _ = build_universe(cls.wb)
        cls.path = os.path.join(cls.tmp, 'a.xmi')
        cls.text = write_xmi(cls.m, cls.wb, cls.path)

    def test_deterministic(self):
        m2, _ = build_universe(load(os.path.join(ROOT, 'workbook_src')))
        p2 = os.path.join(self.tmp, 'b.xmi')
        self.assertEqual(write_xmi(m2, self.wb, p2), self.text)

    def test_structure(self):
        self.assertEqual(validate(self.path), [])

    def test_uml_constraints(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_uml.main(self.path), [])

    def test_namespaces_d48(self):
        root = ET.parse(self.path).getroot()
        self.assertEqual(root.tag, XMI + 'XMI')
        self.assertIn('xmlns:uml="http://www.omg.org/spec/UML/20131001"', self.text)
        self.assertIn('xmlns:xmi="http://www.omg.org/spec/XMI/20131001"', self.text)
        model = root[0]
        self.assertEqual((model.tag, model.get(XMI + 'id')), ('{http://www.omg.org/spec/UML/20131001}Model', 'CDIFModels'))

    def test_every_model_element_written_once(self):
        root = ET.parse(self.path).getroot()
        ids = Counter(e.get(XMI + 'id') for e in root.iter() if e.get(XMI + 'id'))
        for i in self.m.index:
            self.assertEqual(ids[i], 1, i)

    def test_uuid_d42(self):
        self.assertIn('xmi:id="schema.Dataset" xmi:uuid="https://w3id.org/cdif/schema/xmi/#schema.Dataset"', self.text)
        self.assertIn('xmi:id="CDIFUniverse" xmi:uuid="https://w3id.org/cdif/xmi/#CDIFUniverse"', self.text)
        self.assertIn('xmi:id="CDIFModels.PackageInformation" xmi:uuid="https://w3id.org/cdif/xmi/#CDIFModels.PackageInformation"', self.text)

    def test_order_d48(self):
        """Packaged elements: classes, data types, enumerations, associations, dependencies, each alphabetical."""
        root = ET.parse(self.path).getroot()
        rank = {'uml:Package': 0, 'uml:Class': 1, 'uml:DataType': 2, 'uml:PrimitiveType': 2, 'uml:Enumeration': 3,
                'uml:Association': 4, 'uml:Dependency': 5}
        for pkg in root.iter('packagedElement'):
            if pkg.get(XMI + 'type') != 'uml:Package':
                continue
            items = [(rank[c.get(XMI + 'type')], c.findtext('name')) for c in pkg.findall('packagedElement')]
            non_pkg = [x for x in items if x[0] > 0]
            self.assertEqual(non_pkg, sorted(non_pkg), pkg.get(XMI + 'id'))

    def test_negative_validation(self):
        bad = self.text.replace('<type xmi:idref="xsd.anyURI"/>', '<type xmi:idref="xsd.nothing"/>', 1)
        bad = bad.replace('PrimitiveTypes.xmi#String', 'PrimitiveTypes.xmi#Real', 1)
        bad = re.sub(r'xmi:id="schema.Dataset.name" ', 'xmi:id="schema.Dataset.url" ', bad, count=1)
        p = os.path.join(self.tmp, 'bad.xmi')
        with open(p, 'w') as fh:
            fh.write(bad)
        problems = ' | '.join(validate(p))
        self.assertIn('unresolved xmi:idref xsd.nothing', problems)
        self.assertIn('href outside the UML primitive types', problems)
        self.assertIn('duplicate xmi:id schema.Dataset.url', problems)


if __name__ == '__main__':
    unittest.main()
