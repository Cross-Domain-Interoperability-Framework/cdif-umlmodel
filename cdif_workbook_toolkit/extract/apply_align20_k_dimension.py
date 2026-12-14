"""D87 group K (align-2.0, 14 Dec 2026): a dimensional structure without a dimension component is a warning, as in
the 2.0 SHACL since mBB #198 (C17 reversed). Run after apply_align20_j_vocab.py. Maintainer, 14 Dec 2026.
"""
from align20 import Book

b = Book()
b.add_rule('R-DS-13', 'mBB #198 (C17): the 2.0 SHACL warns when a dimensional structure has no dimension component; '
           'the maintainer asked for the same warning (14 Dec 2026).',
           Profile='cdifDataStructure', **{'Applies to': 'cdi:DimensionalDataStructure'}, Kind='consistency',
           Then='some item of cdif:hasDataStructureComponent where (@type contains cdi:DimensionComponent)',
           Severity='warning', Description='A dimensional data structure should have at least one cdi:DimensionComponent.')
b.save()
print('D87 group K applied')
