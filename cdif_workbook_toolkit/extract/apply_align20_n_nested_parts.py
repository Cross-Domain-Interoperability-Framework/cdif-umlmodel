"""D87 group N item 7 (d) (align-2.0, 16 Dec 2026): a package part may have parts of its own, at any depth, as in
CDIF 2.0 (resourcePartItem; metadataBuildingBlocks #209 checks members at every depth). Every part class gets
schema:hasPart with the part types (unions:PackagePart). Run after apply_align20_n_dataset_part.py. Maintainer, 16 Dec 2026.
"""
from align20 import Book

b = Book()
P = 'cdifManifest'
why = ('Group N item 7 (d): a package part may have parts of its own, at any depth, as in 2.0 (a part with parts is '
       'also typed schema:Collection); every part type gets schema:hasPart with the part types; maintainer, 16 Dec 2026.')
parts = [u['Alternative type'] for u in b.s['Unions'] if u['Union'] == 'unions:PackagePart' and u['Status'] != 'dropped']
for c in parts:
    b.add_prop(c, 'schema:hasPart', why, P, 'unions:PackagePart', 'n/a', '0', '*')
    b.select(P, c, 'schema:hasPart', why, req='optional', lo='0', hi='*')
b.save()
print('D87 group N item 7 (d) applied to', ', '.join(parts))
