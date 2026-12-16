"""D90 (align-2.0, 16 Dec 2026): two Manifest checks on package parts, after D89.
(1) R-MF-15 (kind scope): a dataset part is not a file inside a download bundle: a node below a schema:distribution
or a schema:DataDownload through schema:hasPart, at any depth, is a file, never a part, as 2.0's
CDIFCollectionMemberShape. A scope rule says which nodes belong to the class; the generators narrow the
cdif:DatasetPart target to them. It uses the D90 grammar additions `( one or more of PATH )` and `PATH has type X`.
(2) R-MF-16 to R-MF-24: a dataset or part with schema:hasPart is also typed schema:Collection, as 2.0's
CDIFCollectionTypeShape.
Run after apply_align20_n_part_discriminator.py. Maintainer, 16 Dec 2026.
"""
import align20
from align20 import Book

align20.D = 'D90'
b = Book()
P = 'cdifManifest'
why1 = ("A node below a distribution or a DataDownload through hasPart, at any depth, is a file inside a download "
        "bundle, never a package part, as 2.0 (CDIFCollectionMemberShape); maintainer, 16 Dec 2026.")
b.add_rule('R-MF-15', why1, Profile=P, **{'Applies to': 'cdif:DatasetPart'}, Kind='scope',
           Then='not ((inverse of (one or more of schema:hasPart)) / (inverse of schema:distribution) present) and '
                'not ((inverse of (one or more of schema:hasPart)) has type schema:DataDownload)',
           Severity='violation',
           Description='A dataset part is not a file inside a download bundle: a node below a distribution or a '
                       'DataDownload through schema:hasPart, at any depth, is a file.')
why2 = "A dataset or part with schema:hasPart is also typed schema:Collection, as 2.0 (CDIFCollectionTypeShape); maintainer, 16 Dec 2026."
CLASSES = ['schema:Dataset', 'cdif:DatasetPart', 'schema:CreativeWork', 'schema:ImageObject', 'schema:VideoObject',
           'schema:AudioObject', 'schema:DigitalDocument', 'schema:SoftwareSourceCode', 'schema:Map']
for n, c in enumerate(CLASSES, start=16):
    b.add_rule(f'R-MF-{n:02d}', why2, Profile=P, **{'Applies to': c}, Kind='conditional', If='schema:hasPart present',
               Then='@type contains schema:Collection', Severity='violation',
               Description='A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
b.save()
print('D90 applied: R-MF-15 to R-MF-24')
