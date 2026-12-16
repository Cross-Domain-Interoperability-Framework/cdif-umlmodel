"""D89 (align-2.0, 16 Dec 2026): Core ignores package parts. A cdif:DatasetPart is typed schema:Dataset, like a
documented dataset and a catalog record; what tells it apart is that it is the value of a schema:hasPart, as in
2.0 (metadataBuildingBlocks #209). R-MF-14 states this, and the generators use it as they use R-CORE-11 for the
catalog record (D59 (1)): the schema:Dataset shapes, and the rules on schema:Dataset, skip such nodes in every profile.
Run after apply_align20_n_part_properties.py. Maintainer, 16 Dec 2026.
"""
import align20
from align20 import Book

align20.D = 'D89'

b = Book()
why = ("A dataset part is the value of a schema:hasPart, as in 2.0 (mBB #209); the schema:Dataset shapes and "
       "rules skip such nodes in every profile, as they skip catalog records (D59 (1)); maintainer, 16 Dec 2026.")
b.add_rule('R-MF-14', why, Profile='cdifManifest', **{'Applies to': 'cdif:DatasetPart'}, Kind='consistency',
           Then='(inverse of schema:hasPart) present', Severity='violation',
           Description='A dataset part is the value of a schema:hasPart, not a documented dataset.')
b.save()
print('D89 applied: R-MF-14')
