"""D87 group N (align-2.0, 16 Dec 2026): differences found by validating the 2.0 example and test records against
the 2.0 schemas and the generated ones. Run after apply_align20_m_optional_core.py. Maintainer, 16 Dec 2026.

Item 1:  a schema:identifier object may carry an @id (2.0 Identifier is open).
Item 13: the catalog record of a codelist or concept scheme follows the Core pattern (@id required, the same
         selected properties, schema:additionalType holds dcat:CatalogRecord as an IRI); maintainer, 16 Dec.
Item 10: a data structure's @type does not list the abstract cdi:DataStructure (2.0 rejects it).
Item 11: an archive part may be a tabular text dataset (co-type cdi:TabularTextDataSet), delimited or fixed width.
The ordering change (items 2, 6, 14) is in the generators, not in the workbook; item 7 is decided separately.
"""
from align20 import Book

b = Book()

# ---------------------------------------------------------------- item 1
b.add_class('cdif:Identifier', 'Group N item 1: a schema:identifier object may carry an @id, as in 2.0 (its Identifier '
            'schema is open); maintainer, 16 Dec 2026: follow 2.0.', Identity='optional')

# ---------------------------------------------------------------- item 13
why = ('Group N item 13: the catalog record of a codelist or concept scheme follows the Core pattern: @id required, '
       'the Core selection, schema:additionalType IRI references holding dcat:CatalogRecord (2.0 rejects a string); '
       'maintainer, 16 Dec 2026.')
core = [s for s in b.s['Profile selection'] if s['Profile'] == 'cdifCore' and s['Class'] == 'cdif:CatalogRecord'
        and s['Property'] and s['Status'] != 'dropped']
for prof, code in (('cdifCodelist', 'CL'), ('cdifConceptScheme', 'CS')):
    for s in core:
        b.select(prof, 'cdif:CatalogRecord', s['Property'], why, req=s['Requirement'], lo=s['Min'], hi=s['Max'])
    b.add_rule(f'R-{code}-06', why, Profile=prof, **{'Applies to': 'cdif:CatalogRecord'}, Kind='restrict-values',
               Then='schema:additionalType has value dcat:CatalogRecord', Severity='violation',
               Description='A catalog record declares dcat:CatalogRecord in schema:additionalType (as an IRI), as R-CORE-11.')

# ---------------------------------------------------------------- item 10
b.add_rule('R-DS-14', 'Group N item 10: 2.0 rejects a structure typed with the abstract cdi:DataStructure beside its '
           'layout (mBB test DataStructure-fail); maintainer, 16 Dec 2026: adopt.',
           Profile='cdifDataStructure', **{'Applies to': 'cdi:DataStructure'}, Kind='consistency',
           Then='not (@type contains cdi:DataStructure)', Severity='violation',
           Description='A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure.')

# ---------------------------------------------------------------- item 11
why = ('Group N item 11: in 2.0 an archive part (schema:MediaObject) may be a tabular text dataset with the '
       'cdi:TabularTextDataSet properties, delimited or fixed width (mBB test isDelimited-fail); maintainer, 16 Dec 2026: adopt.')
mo = b.cls('schema:MediaObject')
b.add_class('schema:MediaObject', why, **{'Co-types': ', '.join(x for x in [mo['Co-types'], 'cdi:TabularTextDataSet'] if x)})
dd = [s for s in b.s['Profile selection'] if s['Profile'] == 'cdifDataDescription' and s['Class'] == 'cdi:TabularTextDataSet'
      and s['Property'] and s['Status'] != 'dropped']
for s in dd:
    b.select('cdifManifest', 'cdi:TabularTextDataSet', s['Property'], why, req=s['Requirement'], lo=s['Min'], hi=s['Max'])
b.add_rule('R-MF-03', why, Profile='cdifManifest', **{'Applies to': 'cdi:TabularTextDataSet'}, Kind='consistency',
           Then=b.rule('R-DD-14')['Then'], Severity='violation',
           Description='A tabular text archive part is either delimited or fixed width, as R-DD-14.')
b.save()
print('D87 group N applied')
