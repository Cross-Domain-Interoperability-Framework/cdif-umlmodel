"""D82 group E (align-2.0): Manifest, as the 2.0 schema has it. Run after apply_align20_d_ddds.py.

Review rows: S52, S53, H4 (archive parts, a Dataset part, a distribution's name), S51 (width / height); see
align-2.0/report.md.
"""
from align20 import Book

b = Book()
MF = 'cdifManifest'

b.select(MF, 'schema:DataDownload', 'schema:name', 'S53 (review ACCEPT): optional on a distribution, as in 2.0; an archive part '
         '(schema:MediaObject) keeps it required.')
for p, vt, emb, hi in (('schema:about', 'common:Resource', 'reference', '*'), ('schema:contentUrl', 'xsd:anyURI', 'n/a', '1'),
                       ('schema:encodingFormat', 'String', 'n/a', '*')):
    b.add_prop('schema:Dataset', p, 'H4, S52 (review): a Dataset part of a collection may carry it, as in 2.0 (mBB #189).', MF, vt,
               emb=emb, hi=hi)
    b.select(MF, 'schema:Dataset', p, 'H4, S52: optional (2.0).', hi=hi)
for p, hi in (('schema:additionalType', '*'), ('schema:contentSize', '1'), ('schema:width', '1'), ('schema:height', '1')):
    b.select(MF, 'schema:MediaObject', p, 'S51, S52 (review): on an archive part, as in 2.0.', hi=hi)

b.save()
print('D82 group E applied')
