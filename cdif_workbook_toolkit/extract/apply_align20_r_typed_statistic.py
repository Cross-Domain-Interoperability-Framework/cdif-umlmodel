"""D96 (align-2.0, 17 Dec 2026, issue cdif-umlmodel#6; mBB PR #221): a statistic is a typed node. Run after
apply_align20_o_standalone.py (independent of D94 and D95, which touch other rows). Maintainer, 17 Dec 2026.

- cdi:Statistic: a class (was a data type, D60) with Type values cdi:Statistic (@type required) and Identity optional
  (was forbidden): every object in a CDIF record is typed, and @id is never forbidden (no "@id": false in the
  generated JSON Schema). It stays embedded in cdif:statistic.
"""
import align20
from align20 import Book

align20.D = 'D96'
b = Book()
why = ('Issue cdif-umlmodel#6 (mBB PR #221): every object is typed, so a statistic is a class with @type cdi:Statistic '
       '(required) and an optional @id, not an untyped data type; maintainer, 17 Dec 2026.')
b.add_class('cdi:Statistic', why, Kind='class', **{'Type values': '["cdi:Statistic"]', 'Identity': 'optional'})
b.save()
print('D96 applied')
