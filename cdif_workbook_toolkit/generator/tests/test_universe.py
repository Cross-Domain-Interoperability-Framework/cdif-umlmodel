"""Stage 2 tests: the Universe model built from the current workbook.
Run: python3 -m unittest discover -s generator/tests -t .
"""
from __future__ import annotations
import os, sys, unittest
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from generator.load import load, card, INF                 # noqa: E402
from generator.build_universe import build_universe          # noqa: E402
from generator.names import Namer                            # noqa: E402
from generator.model import HREF, UML_PRIMITIVES, STAR       # noqa: E402

INFO = ('.PackageInformation', '.PatternInformation', '.KeyInformation', '.LiteralInformation', '.PropertyInformation', '.RuleInformation')


class Universe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))
        cls.m, cls.trace = build_universe(cls.wb)
        cls.E = list(cls.m.elements())

    def kind(self, k):
        return [e for e in self.E if e.kind == k]

    # ---- the build equals the plan Stage 1 checked
    def test_ids_equal_plan(self):
        plan = {e.xmi_id for e in Namer(self.wb).plan() if e.package not in ('CDIFProfiles', 'CDIFComposites') and e.package not in self.wb.profiles and e.package not in self.wb.composites}
        built = {i for i in self.m.index if not i.endswith('.ownedEnd')}
        self.assertEqual(plan, built)

    def test_deterministic(self):
        m2, _ = build_universe(load(os.path.join(ROOT, 'workbook_src')))
        self.assertEqual(list(self.m.index), list(m2.index))

    # ---- counts against the workbook
    def test_counts(self):
        wb = self.wb
        classes = [c for c in wb.classes.values()]
        catalogue_classes = {k.name.split(':')[0] for k in wb.catalogue.values()}
        self.assertEqual(len(self.kind('Class')), sum(1 for c in classes if c.kind in ('class', 'union')) + len(catalogue_classes))
        self.assertEqual(len(self.kind('Enumeration')), sum(1 for c in classes if c.kind == 'enumeration'))
        self.assertEqual(len(self.kind('EnumerationLiteral')), sum(len(v) for v in wb.enums.values()))
        self.assertEqual(len(self.kind('PrimitiveType')), len(wb.patterns) + 10)      # 10 non-UML PRIMITIVES
        props = [e for e in self.kind('Property') if e.name and not any(s in e.id for s in INFO) and e.name != 'id']
        self.assertEqual(len(props), len(wb.properties) + sum(len(v) for v in wb.unions.values()) + len(wb.catalogue))
        ranges = [e for e in self.kind('Property') if '.RuleInformation.range' in e.id]
        self.assertEqual(len(ranges), sum(1 for p in wb.properties.values() if p.min_value or p.max_value))
        self.assertEqual(len(self.kind('Association')), sum(1 for e in props if e.association))

    def test_every_row_traced(self):
        for lst in (self.wb.class_list, self.wb.property_list, self.wb.catalogue_list, self.wb.union_alt_list,
                    self.wb.literal_list, self.wb.pattern_list):
            for r in lst:
                if r.active:
                    self.assertIn(r.where, self.trace)

    def test_every_element_has_one_origin(self):
        for e in self.E:
            if e.kind == 'Model' or e.id.endswith('.ownedEnd') or any(s + '.' in e.id for s in INFO):
                continue
            self.assertEqual(len(set(e.origin)), 1, f'{e.id}: {e.origin}')

    # ---- well-formedness (what Stage 3's validation will also check)
    def test_references_resolve(self):
        for e in self.E:
            refs = []
            if e.kind == 'Property':
                refs.append(e.type)
                refs += e.redefined
                if e.association:
                    refs.append(e.association)
            if hasattr(e, 'generalizations'):
                refs += [g.general for g in e.generalizations]
            if e.kind == 'Dependency':
                refs += [e.client, e.supplier]
            if e.kind == 'Association':
                refs += e.member_ends
            for r in refs:
                if r.startswith(HREF):
                    self.assertIn(r[len(HREF):], UML_PRIMITIVES)
                else:
                    self.assertIn(r, self.m.index, f'{e.id} -> {r}')

    def test_single_generalization(self):
        for e in self.E:
            if hasattr(e, 'generalizations'):
                self.assertLessEqual(len(e.generalizations), 1, e.id)

    def test_members_distinguishable(self):
        """Names unique within a classifier including inherited members, unless the member redefines the inherited one."""
        for e in self.E:
            if not hasattr(e, 'attributes'):
                continue
            chain, cur = [], e
            while cur.generalizations and not cur.generalizations[0].general.startswith(HREF):
                cur = self.m.get(cur.generalizations[0].general); chain.append(cur)
            inherited = {a.name: a.id for c in chain for a in c.attributes}
            for a in e.attributes:
                if a.name in inherited:
                    self.assertIn(inherited[a.name], a.redefined, f'{a.id} hides {inherited[a.name]}')
            self.assertEqual(len({a.name for a in e.attributes}), len(e.attributes), e.id)

    def test_association_ends(self):
        for a in self.kind('Association'):
            nav, owned = a.member_ends
            self.assertEqual(self.m.get(nav).association, a.id)
            self.assertEqual(owned, a.owned_end.id)
            up = 1 if self.m.get(nav).aggregation == 'composite' else STAR          # D77
            self.assertEqual((a.owned_end.lower, a.owned_end.upper, a.owned_end.aggregation, a.owned_end.name), (0, up, 'none', ''))

    # ---- decisions
    def test_aggregation_d19_d47(self):
        wb = self.wb
        for (c, p), r in wb.properties.items():
            e = self.m.get(f'{Namer(wb).pkg(c)}.{c.split(":")[1]}.{p.split(":")[1]}')
            k = wb.type_kind(r.value_type)
            if k == 'union':
                self.assertEqual(e.aggregation, 'composite')
            elif k == 'class':
                self.assertEqual(e.aggregation, {'embedded': 'composite', 'reference': 'none', 'either': 'shared'}[r.embedding])
            else:
                self.assertFalse(e.association)

    def test_multiplicity_and_order(self):
        for (c, p), r in self.wb.properties.items():
            e = self.m.get(f'{Namer(self.wb).pkg(c)}.{c.split(":")[1]}.{p.split(":")[1]}')
            hi = card(r.max, INF)
            self.assertEqual((e.lower, e.upper, e.is_ordered), (card(r.min, 0), STAR if hi == INF else hi, r.ordered))

    def test_identity_d38(self):
        for c in self.wb.classes.values():
            has = any(a.name == 'id' for k in [c.name] + self.wb.parents(c.name)
                      for a in getattr(self.m.index.get(f'{Namer(self.wb).pkg(k)}.{k.split(":")[1]}'), 'attributes', []))
            self.assertEqual(has, c.identity in ('required', 'optional'), c.name)

    def test_rdf_type_dependencies_gq13(self):
        deps = Counter(d.client for d in self.kind('Dependency') if '_rdfType_' in d.name)
        for c in self.wb.classes.values():
            tv = c.type_values or []
            expected = 0 if not tv or tv == [c.name] else len(tv)
            self.assertEqual(deps.get(f'{Namer(self.wb).pkg(c.name)}.{c.name.split(":")[1]}', 0), expected, c.name)

    def test_union_classes(self):
        for u, alts in self.wb.unions.items():
            e = self.m.get(f'unions.{u.split(":")[1]}')
            self.assertFalse(e.is_abstract)                                   # GQ-18
            self.assertEqual([a.name for a in e.attributes], [a.name for a in alts])
            self.assertTrue(all((a.lower, a.upper) == (0, 1) for a in e.attributes))   # U1

    def test_rule_text_gq07(self):
        r = self.m.get('cdif.RuleInformation.rangePhysicalMappingIndex')
        self.assertEqual(r.default.value, 'appliesTo=cdif:PhysicalMapping; kind=consistency; severity=violation; '
                                          'then=every value of cdif:index is at least 0')
        self.assertTrue(r.is_read_only)


if __name__ == '__main__':
    unittest.main()


class D81(unittest.TestCase):
    """D81 (3), (6): literal values in LiteralInformation, no literal specification, UCMIS item check passes."""
    @classmethod
    def setUpClass(cls):
        from generator.tools.check_uml import ucmis_problems
        cls.xmi = os.path.join(os.path.dirname(__file__), '..', '..', 'out', 'cdif-model.xmi')
        cls.problems = ucmis_problems(cls.xmi) if os.path.exists(cls.xmi) else None

    def test_ucmis_items(self):
        if self.problems is None: self.skipTest('out/cdif-model.xmi not generated')
        self.assertEqual(self.problems, [])

    def test_literal_information(self):
        if self.problems is None: self.skipTest('out/cdif-model.xmi not generated')
        s = open(self.xmi, encoding='utf-8').read()
        self.assertIn('xmi:id="cdif.LiteralInformation.xsdDataTypeAnyURI"', s)
        self.assertNotIn('<specification', s)


class D82(unittest.TestCase):
    """D82 (1): every foreign property has its CURIE in PropertyInformation; the vocabulary check catches a gap."""
    def test_property_information(self):
        xmi = os.path.join(os.path.dirname(__file__), '..', '..', 'out', 'cdif-model.xmi')
        if not os.path.exists(xmi): self.skipTest('out/cdif-model.xmi not generated')
        from generator.tools.check_uml import vocabulary_problems
        self.assertEqual(vocabulary_problems(xmi), [])
        s = open(xmi, encoding='utf-8').read()
        self.assertIn('<value>schema:description</value>', s[s.find('cdif.PropertyInformation.catalogRecordDescription"'):][:2500])
        import tempfile
        broken = s.replace('xmi:id="schema.PropertyInformation.datasetHasPrimaryKey"', 'xmi:id="schema.PropertyInformation.xDatasetHasPrimaryKey"')
        broken = broken.replace('<name>datasetHasPrimaryKey</name>', '<name>xDatasetHasPrimaryKey</name>')
        with tempfile.NamedTemporaryFile('w', suffix='.xmi', delete=False, encoding='utf-8') as fh:
            fh.write(broken)
        try:
            self.assertTrue(any('schema.Dataset.hasPrimaryKey' in p for p in vocabulary_problems(fh.name)))
        finally:
            os.unlink(fh.name)


class D83(unittest.TestCase):
    """D83 (1), (2), (5), (7): xsd lexical patterns in the XMI, the new grammar predicates, rule texts."""
    def test_grammar(self):
        from generator.rule_grammar import parse_effect
        self.assertEqual(parse_effect('schema:minValue at most schema:maxValue')[1][0][0], 'atMostPath')
        self.assertEqual(parse_effect('time:a less than time:b')[1][0][0], 'lessThan')
        e = parse_effect('every value of schema:license is an IRI in namespace <http://spdx.org/licenses/>')
        self.assertEqual(e[1][0][3], ('inNamespace', '<http://spdx.org/licenses/>'))

    def test_xmi(self):
        import re
        xmi = os.path.join(os.path.dirname(__file__), '..', '..', 'out', 'cdif-model.xmi')
        if not os.path.exists(xmi): self.skipTest('out/cdif-model.xmi not generated')
        s = open(xmi, encoding='utf-8').read()
        for t in ('anyURI', 'date', 'dateTime', 'gYear', 'gYearMonth', 'language'):
            self.assertIn(f'xmi:id="xsd.PatternInformation.{t}"', s)
        self.assertIn('ruleDISC12', s); self.assertIn('rangeTextMappingLength', s)
        self.assertIn('is recommended on schema:Dataset in cdifCore', s)
        self.assertNotIn('Numeric bounds of the property (D66).', s)
        from wb_schema import LEXICAL_PATTERNS as L
        self.assertTrue(re.match(L['xsd:dateTime'], '2024-01-31T10:00:00Z')); self.assertFalse(re.match(L['xsd:dateTime'], '2024-01-31T10:00'))
        self.assertTrue(re.match(L['xsd:gYearMonth'], '2024-02')); self.assertFalse(re.match(L['xsd:gYearMonth'], '2024-13'))
