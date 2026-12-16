"""D87 group L (align-2.0, 15 Dec 2026): statistics as revised in mBB #203 (cdifDataType/cdifStatistics, 14 Dec 2026).
Run after apply_align20_k_dimension.py. Maintainer, 14-15 Dec 2026: follow the DDI-CDI model.

- A CategoryStatistics is a member of a StatisticsCollection, not a property of a Statistics: cdif:hasCategoryStatistics
  is dropped (2.0 rejects it on both classes) and cdif:hasStatistics takes a Statistics or a CategoryStatistics
  (inline or @id).
- CategoryStatistics has every Statistics property plus cdif:for. Its cdif:statistic is no longer narrowed to one value
  (D52 (3), D84 (1) reversed): 1..* as on Statistics; cdif:appliesTo is selected on it as on Statistics.
"""
from align20 import Book

b = Book()
DD = 'cdifDataDescription'
why = 'mBB #203: a CategoryStatistics is a member of the collection (cdif:hasStatistics), not a property of a Statistics; 2.0 rejects cdif:hasCategoryStatistics.'

b.drop_prop('cdi:Statistics', 'cdif:hasCategoryStatistics', why)

b.union('unions:StatisticsOrCategoryStatistics', DD, [('statistics', 'cdi:Statistics', 'either'),
                                                      ('categoryStatistics', 'cdi:CategoryStatistics', 'either')],
        'mBB #203: the members of a StatisticsCollection, each inline or an @id reference.')
b.set_prop('cdi:StatisticsCollection', 'cdif:hasStatistics', 'mBB #203: Statistics and CategoryStatistics nodes, inline or @id.',
           **{'Value type': 'unions:StatisticsOrCategoryStatistics', 'Embedding': 'n/a'})
b.catalogue('cdif:hasStatistics', 'mBB #203: value is unions:StatisticsOrCategoryStatistics.')

why = 'mBB #203: CategoryStatistics carries every Statistics property; cdif:statistic is 1..* as on Statistics (D52 (3), D84 (1) reversed).'
b.drop_prop('cdi:CategoryStatistics', 'cdif:statistic', why)
b.select(DD, 'cdi:CategoryStatistics', 'cdif:statistic', why, req='required', lo='1', hi='*')
b.select(DD, 'cdi:CategoryStatistics', 'cdif:appliesTo', 'mBB #203: selected as on Statistics (CDIF addition, used inside a '
         'collection that indexes more than one variable).', lo='0', hi='*')

b.save()
print('D87 group L applied')
