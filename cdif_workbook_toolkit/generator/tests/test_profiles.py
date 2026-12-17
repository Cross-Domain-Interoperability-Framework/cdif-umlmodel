"""Stage 4 tests: the profile packages (D75, D78) in the model built from the current workbook.
Run: python3 -m unittest discover -s generator/tests -t .
"""
from __future__ import annotations
import contextlib, io, os, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from generator.load import load, card, INF, local                # noqa: E402
from generator.build_profiles import build_model                  # noqa: E402
from generator.names import Namer, selection_attr, profile_unions  # noqa: E402
from generator.model import STAR                                   # noqa: E402
from generator.xmi import write_xmi                                # noqa: E402
from generator.validate_xmi import validate                        # noqa: E402
from generator.tools import check_uml                              # noqa: E402


class Profiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wb = load(os.path.join(ROOT, 'workbook_src'))
        cls.m, cls.trace = build_model(cls.wb)
        cls.nm = Namer(cls.wb)

    def test_ids_equal_plan(self):
        plan = {e.xmi_id for e in self.nm.plan()}
        self.assertEqual(plan, {i for i in self.m.index if not i.endswith('.ownedEnd')})

    def test_every_row_traced(self):
        for lst in (self.wb.profile_list, self.wb.selection_list, self.wb.rule_list):
            for r in lst:
                if r.active:
                    self.assertIn(r.where, self.trace)

    def test_selection_information_d75(self):
        for p in self.wb.profiles:
            sel = self.wb.selected(p)
            dt = self.m.get(f'{p}.SelectionInformation')
            got = {a.name: (a.type, a.default.value.split() if a.default else []) for a in dt.attributes}
            want = {selection_attr(c): (f'{self.nm.pkg(c)}.{local(c)}', props) for c, props in sel.items()}
            self.assertEqual(got, want, p)
            self.assertTrue(all(a.is_read_only and (a.lower, a.upper) == (1, 1) for a in dt.attributes))

    def test_redefinitions_only_where_narrowed(self):
        """Profile classes and their members exist exactly for the narrowing rows (D75 (3))."""
        for p in self.wb.profiles:
            want = {f'{p}.{local(s.cls)}.{local(s.prop)}' for s in self.wb.expand(p) if self.wb.narrows(s)}
            got = {a.id for e in self.m.get(p).members if e.kind == 'Class' and not e.generalizations[0].general.startswith('unions.')
                   for a in e.attributes}
            self.assertEqual(got, want, p)

    def test_redefined_multiplicity(self):
        for p in self.wb.profiles:
            for s in self.wb.expand(p):
                if not self.wb.narrows(s):
                    continue
                u = self.wb.universe_prop(s.cls, s.prop)
                e = self.m.get(f'{p}.{local(s.cls)}.{local(s.prop)}')
                hi = card(s.max, card(u.max, INF))
                self.assertEqual((e.lower, e.upper), (card(s.min, card(u.min, 0)), STAR if hi == INF else hi))
                self.assertEqual(e.redefined, [f'{self.nm.pkg(u.cls)}.{local(u.cls)}.{local(s.prop)}'])

    def test_profile_unions_d78(self):
        expected = {('cdifDiscovery', 'unions:VariableMeasuredOrInstanceVariable'): ['instanceVariable'],
                    ('cdifDataDescription', 'unions:VariableMeasuredOrInstanceVariable'): ['variableMeasured']}
        got = {}
        for p in self.wb.profiles:
            for un, (kept, dropped) in profile_unions(self.wb, p).items():
                got[(p, un)] = list(dropped)
                e = self.m.get(f'{p}.{local(un)}')
                self.assertEqual(e.generalizations[0].general, f'unions.{local(un)}')
                for a in e.attributes:
                    self.assertEqual((a.lower, a.upper, a.redefined), (0, 0, [f'unions.{local(un)}.{a.name}']))
        self.assertEqual(got, expected)
        self.assertEqual(self.m.get('cdifDiscovery.Dataset.variableMeasured').type, 'cdifDiscovery.VariableMeasuredOrInstanceVariable')

    def test_dependencies_gq04(self):
        """D93: profiles stand alone (no dependencies); a composite package names each member by a dependency."""
        for pr in self.wb.profiles.values():
            self.assertFalse([d for d in self.m.get(pr.id).members if d.kind == 'Dependency'])
        for co in self.wb.composites.values():
            deps = {(d.name, d.client, d.supplier) for d in self.m.get(co.id).members if d.kind == 'Dependency'}
            self.assertEqual(deps, {(f'{co.id}_hasMember_{m}', co.id, m) for m in co.members})
            self.assertEqual(self.m.get(f'{co.id}.PackageInformation.entryIri').default.value, co.iri)

    def test_package_information(self):
        pi = {a.name: a.default.value if a.default else None for a in self.m.get('cdifDataStructure.PackageInformation').attributes}
        self.assertEqual(pi['profileRoot'], 'schema.Dataset cdi.WideDataStructure cdi.LongDataStructure cdi.DimensionalDataStructure')
        self.assertEqual((pi['xmiNamespacePrefix'], pi['xmiNamespaceUri']), ('cdifDataStructure', 'https://w3id.org/cdif/cdifDataStructure/xmi/'))
        self.assertIsNone(pi['rdfNamespaceUri'])
        self.assertEqual(self.m.get('cdifCodelist.PackageInformation.repeatableValueForm').default.value, 'single-or-array')

    def test_rules(self):
        for pr in self.wb.profiles.values():
            ri = self.m.get(f'{pr.id}.RuleInformation')
            texts = {a.name: a.default.value for a in ri.attributes}
            for r in self.wb.rules:
                if r.profile == pr.id:
                    self.assertIn(f'appliesTo={r.applies_to}', texts['rule' + r.id[2:].replace('-', '')])
            recs = [s for s in self.wb.selections if s.profile == pr.id and s.requirement == 'recommended']
            self.assertEqual(sum(1 for n in texts if n.startswith('rec')), len(recs))
            for n, t in texts.items():
                if n.startswith('rec'):
                    self.assertIn('severity=warning', t)
            conf = pr.raw['conformsTo']
            self.assertEqual(sum(1 for t in texts.values() if conf in t and 'conformsTo' in t.split('then=')[-1]) >= 1, True, pr.id)

    def test_composition_from_model_d57(self):
        """The D57 composition, recomputed from the model alone (SelectionInformation + redefinitions + Universe
        multiplicities), equals the workbook composition for every profile: nothing is lost by not materializing it."""
        def model_rows(p):
            out = {}
            for a in self.m.get(f'{p}.SelectionInformation').attributes:
                cls = self.m.get(a.type)
                for curie in (a.default.value.split() if a.default else []):
                    role = local(curie)
                    red = self.m.index.get(f'{p}.{cls.name}.{role}')
                    if red is not None and red.owner.generalizations[0].general == cls.id:
                        lo, hi = red.lower, red.upper
                    else:
                        c = cls
                        while not any(x.name == role for x in c.attributes):
                            c = self.m.get(c.generalizations[0].general)
                        u = next(x for x in c.attributes if x.name == role); lo, hi = u.lower, u.upper
                    out[(cls.id, role)] = (lo, INF if hi == STAR else hi)
            return out
        for members in [[p] for p in self.wb.profiles] + [co.members for co in self.wb.composites.values()]:   # D93
            merged, conflicts = self.wb.compose('', members)
            self.assertEqual(conflicts, [])
            rows = {}
            for p in members:
                for k, (lo, hi) in model_rows(p).items():
                    plo, phi = rows.get(k, (0, INF))
                    rows[k] = (max(plo, lo), min(phi, hi))
            for key, e in merged.items():                             # the composed rows: the members' rows merged
                c, prop = key
                if not prop or c not in self.wb.classes:
                    continue
                k = (f'{self.nm.pkg(c)}.{local(c)}', local(prop))
                self.assertEqual(rows.get(k), (e['min'], e['max']), f'{members} {c} {prop}')

    def test_xmi_valid(self):
        path = os.path.join(tempfile.mkdtemp(prefix='cdif_p_'), 'm.xmi')
        write_xmi(self.m, self.wb, path)
        self.assertEqual(validate(path), [])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_uml.main(path), [])


if __name__ == '__main__':
    unittest.main()
