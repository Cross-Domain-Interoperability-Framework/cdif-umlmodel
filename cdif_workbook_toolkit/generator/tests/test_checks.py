"""Stage 1 tests: the current workbook, and one negative fixture per check (a copy of workbook_src with one defect).
Run: python3 -m unittest discover -s generator/tests -t .
"""
from __future__ import annotations
import csv, os, shutil, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from wb_schema import SHEETS                      # noqa: E402
from generator.load import load                   # noqa: E402
from generator.checks import run                  # noqa: E402

# Errors the current workbook still reports, each waiting for a recorded decision. Empty this list when they are decided.
KNOWN_PENDING: set = set()   # D74 settled the four Stage 1 errors of 5 Dec


class Fixture:
    """A temporary copy of workbook_src that a test edits through the sheet names of wb_schema."""

    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix='cdif_wb_')
        for f, _ in SHEETS.values():
            shutil.copy(os.path.join(ROOT, 'workbook_src', f), self.dir)

    def rows(self, sheet):
        with open(os.path.join(self.dir, SHEETS[sheet][0]), encoding='utf-8', newline='') as fh:
            return list(csv.DictReader(fh))

    def write(self, sheet, rows):
        f, cols = SHEETS[sheet]
        with open(os.path.join(self.dir, f), 'w', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, '') for c in cols})

    def edit(self, sheet, match, **changes):
        rows, hit = self.rows(sheet), 0
        for r in rows:
            if all(r.get(k) == v for k, v in match.items()):
                r.update({k.replace('_', ' '): v for k, v in changes.items()}); hit += 1
        assert hit, f'no row in {sheet} matches {match}'
        self.write(sheet, rows)

    def add(self, sheet, **values):
        rows = self.rows(sheet); rows.append({k.replace('_', ' '): v for k, v in values.items()}); self.write(sheet, rows)

    def errors(self):
        findings, _ = run(load(self.dir))
        return [f for f in findings if f.severity == 'error']

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class CurrentWorkbook(unittest.TestCase):
    def test_no_unexpected_errors(self):
        findings, _ = run(load(os.path.join(ROOT, 'workbook_src')))
        errs = {(f.code, f.where) for f in findings if f.severity == 'error'}
        self.assertEqual(errs - KNOWN_PENDING, set(), 'new errors on the current workbook')
        self.assertEqual(KNOWN_PENDING - errs, set(), 'a pending error is gone: remove it from KNOWN_PENDING')


class Negative(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()

    def tearDown(self):
        self.fx.close()

    def expect(self, code, contains=''):
        errs = [e for e in self.fx.errors() if e.code == code and contains in e.message]
        self.assertTrue(errs, f'{code} not reported (containing {contains!r})')

    def test_c01_identifier(self):
        self.fx.edit('Enumerations', {'Enumeration': 'cdif:VariableRole', 'Literal': 'Measure'}, Literal='Meas-ure')
        self.expect('C01', 'Meas-ure')

    def test_c02_prefix(self):
        self.fx.edit('Properties', {'Class': 'schema:Dataset', 'Property': 'schema:name'}, Value_type='foo:Bar')
        self.expect('C02', "prefix 'foo'")

    def test_c03_value_type(self):
        self.fx.edit('Properties', {'Class': 'schema:Dataset', 'Property': 'schema:name'}, Value_type='schema:NoSuchClass')
        self.expect('C03', 'schema:NoSuchClass')

    def test_c03_dropped_class(self):
        self.fx.edit('Properties', {'Class': 'schema:Dataset', 'Property': 'schema:name'}, Value_type='prov:Entity')
        self.expect('C03', 'dropped')

    def test_c04_duplicate(self):
        row = next(r for r in self.fx.rows('Properties') if r['Class'] == 'schema:Dataset' and r['Property'] == 'schema:name')
        self.fx.add('Properties', **{k.replace(' ', '_'): v for k, v in row.items()})
        self.expect('C04', 'duplicate property row')

    def test_c04_cardinality(self):
        self.fx.edit('Properties', {'Class': 'schema:Dataset', 'Property': 'schema:name'}, Min='2', Max='1')
        self.expect('C04', 'Min 2 > Max 1')

    def test_c05_specializes(self):
        self.fx.edit('Classes', {'Class': 'schema:Person'}, Specializes='schema:Nobody')
        self.expect('C05', 'schema:Nobody')

    def test_c05_cycle(self):
        self.fx.edit('Classes', {'Class': 'schema:Action'}, Specializes='schema:UpdateAction')
        self.expect('C05', 'cycle')

    def test_c05_value_class_typed_by_own_name(self):                      # D82 (2)
        self.fx.edit('Classes', {'Class': 'cdif:DescriptorValueEntry'}, Type_values='["cdif:DescriptorValueEntry"]')
        self.expect('C05', 'D82 (2)')

    def test_c06_alternative_name(self):
        self.fx.edit('Unions', {'Union': 'unions:ConceptOrTerm', 'Alternative': 'concept'}, Alternative='definedTerm')
        self.expect('C06', 'definedTerm')

    def test_c07_union_inheritance(self):
        self.fx.edit('Classes', {'Class': 'unions:ConceptOrTerm'}, Specializes='unions:ConceptOrTermOrString')
        self.expect('C07')

    def test_c08_nesting_cycle(self):
        self.fx.add('Unions', Union='unions:ConceptOrTerm', Alternative='loop', Alternative_type='unions:ConceptOrTerm', Embedding='n/a', Status='decided')
        self.expect('C08', 'cycle')

    def test_c09_string_twice(self):
        self.fx.add('Unions', Union='unions:ConceptOrTermOrString', Alternative='uri', Alternative_type='xsd:anyURI', Embedding='n/a', Status='decided')
        self.expect('C09', 'String together')

    def test_c09_shared_type(self):
        self.fx.add('Unions', Union='unions:ConceptOrTerm', Alternative='propertyValue', Alternative_type='cdif:Identifier', Embedding='embedded', Status='decided')
        self.fx.add('Unions', Union='unions:ConceptOrTerm', Alternative='pv', Alternative_type='schema:PropertyValue', Embedding='embedded', Status='decided')
        self.expect('C09', 'share @type schema:PropertyValue')

    def test_c10_catalogue_missing(self):
        rows = [r for r in self.fx.rows('Property catalogue') if r['Property'] != 'schema:name']
        self.fx.write('Property catalogue', rows)
        self.expect('C10', 'no Property catalogue entry')

    def test_c10_catalogue_conformance(self):
        self.fx.edit('Property catalogue', {'Property': 'schema:name'}, Widest_type='Integer')
        self.expect('C10', 'does not conform')

    def test_c11_composition(self):
        self.fx.edit('Profile selection', {'Profile': 'cdifCore', 'Class': 'schema:Dataset', 'Property': 'schema:name'}, Min='1', Max='1', Requirement='required')
        self.fx.add('Profile selection', Profile='cdifDiscovery', Class='schema:Dataset', Property='schema:name', Included='yes', Min='0', Max='1', Status='decided')
        self.expect('C11', 'widens')

    def test_c04_included_no(self):
        self.fx.edit('Profile selection', {'Profile': 'cdifCore', 'Class': 'cdif:LinkEntryPoint', 'Property': 'schema:name'}, Included='no')
        self.expect('C04', 'D75')

    def test_c09_catalogue_only_union_exempt_until_used(self):
        self.assertFalse([e for e in self.fx.errors() if e.code == 'C09'])
        self.fx.edit('Properties', {'Class': 'schema:LinkRole', 'Property': 'schema:target'}, Value_type='unions:ActionEntryPointOrLinkEntryPoint')
        self.expect('C09', 'share @type schema:EntryPoint')

    def test_c12_widening(self):
        self.fx.edit('Profile selection', {'Profile': 'cdifCore', 'Class': 'cdif:LinkEntryPoint', 'Property': 'schema:name'}, Max='*')
        self.expect('C12', 'widens the Universe')

    def test_c12_unknown_property(self):
        self.fx.add('Profile selection', Profile='cdifCore', Class='schema:Dataset', Property='schema:nothing', Included='yes', Status='decided')
        self.expect('C12', 'no Universe property')

    def test_c13_forbidden_reference(self):
        self.fx.edit('Unions', {'Union': 'unions:ConceptOrTerm', 'Alternative': 'definedTerm'}, Alternative_type='cdi:Statistic', Embedding='either')
        self.expect('C13', 'Identity forbidden')

    def test_c14_parse(self):
        self.fx.edit('Rules', {'ID': 'R-DD-03'}, Then='cdif:qualifies requirement mandatory')
        self.expect('C14', 'does not parse')

    def test_c14_unknown_property(self):
        self.fx.edit('Rules', {'ID': 'R-DD-03'}, Then='cdif:qualifiesX requirement required')
        self.expect('C14', 'cdif:qualifiesX')

    def test_c14_regex(self):
        self.fx.edit('Rules', {'ID': 'R-DISC-05'}, Then='every value of geosparql:asWKT matches pattern "^(POINT"')
        self.expect('C14', 'does not compile')

    def test_c15_members(self):
        self.fx.add('Properties', Class='schema:Dataset', Property='cdif:name', Source='defined-here', Value_type='String', Embedding='n/a',
                    Min='0', Max='1', JSON_shape='scalar', Ordered='no', Status='decided')
        self.fx.add('Property catalogue', Property='cdif:name', Widest_type='String', Min='0', Max='1', Status='decided') \
            if not any(r['Property'] == 'cdif:name' for r in self.fx.rows('Property catalogue')) else None
        self.expect('C15', "share the name 'name'")

    def test_c16_association_name(self):
        # two properties whose associations get the same name: same role and target on classes with the same local name
        self.fx.add('Classes', Class='cdif:Person', Kind='class', Abstract='no', Type_values='["schema:Person"]', Identity='optional', Status='decided')
        self.fx.add('Properties', Class='cdif:Person', Property='schema:affiliation', Source='defined-here', Value_type='schema:Organization',
                    Embedding='either', Min='0', Max='*', JSON_shape='array', Ordered='no', Status='decided')
        self.fx.add('Properties', Class='cdif:Person', Property='cdif:affiliation', Source='defined-here', Value_type='schema:Organization',
                    Embedding='either', Min='0', Max='*', JSON_shape='array', Ordered='no', Status='decided')
        self.expect('C16')

    def test_c17_suffix(self):
        self.fx.edit('Unions', {'Union': 'unions:ConceptOrTerm', 'Alternative': 'concept'}, Alternative='ownedComment')
        self.expect('C17', 'ownedComment')

    def test_c18_range(self):
        self.fx.edit('Properties', {'Class': 'schema:GeoCoordinates', 'Property': 'schema:latitude'}, Min_value='90', Max_value='-90')
        self.expect('C18', 'Min value')

    def test_c19_root(self):
        self.fx.edit('Profiles', {'ID': 'cdifCore'}, Profile_root='schema:Nothing')
        self.expect('C19', 'schema:Nothing')

    def test_c19_dependency_cycle(self):
        self.fx.edit('Profiles', {'ID': 'cdifCore'}, Depends_on='cdifDiscovery')
        self.expect('C11', 'cycle')


    def test_c20_required_not_selected(self):
        rows = [r for r in self.fx.rows('Profile selection')
                if not (r['Profile'] == 'cdifDataStructure' and r['Class'] == 'cdif:DescriptorValueEntry' and r['Property'] == 'cdif:value')]
        self.fx.write('Profile selection', rows)
        self.expect('C20', 'cdif:value')

    def test_c21_composite_members(self):                                   # D92
        self.fx.edit('Composites', {'ID': 'CoreDiscovery'}, Members='cdifDiscovery, cdifNothing')
        self.expect('C21', 'cdifNothing is not a profile')
        self.expect('C21', 'depends on cdifCore, which is not a member')

if __name__ == '__main__':
    unittest.main()
