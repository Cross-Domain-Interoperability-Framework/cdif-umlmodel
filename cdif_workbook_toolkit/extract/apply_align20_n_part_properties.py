"""D87 group N item 7 (e) (align-2.0, 16 Dec 2026): the part types of a Manifest package (schema:CreativeWork and the
six subtypes of unions:PackagePart) get the properties 2.0 gives a part (resourcePartItem), all optional, and 2.0's
requirement that a part other than a dataset has a schema:url or a schema:distribution. schema:contentUrl is left out:
2.0 allows it only on a part typed schema:DataDownload, which is not a part type here (item 7).
Run after apply_align20_n_nested_parts.py. Maintainer, 16 Dec 2026.
"""
from align20 import Book

b = Book()
P = 'cdifManifest'
why = ("Group N item 7 (e): a part type has the properties 2.0 gives a part (resourcePartItem), all optional; a part "
       "other than a dataset needs a url or a distribution (R-MF-07 to R-MF-13); maintainer, 16 Dec 2026.")
PARTS = ['schema:CreativeWork', 'schema:ImageObject', 'schema:VideoObject', 'schema:AudioObject',
         'schema:DigitalDocument', 'schema:SoftwareSourceCode', 'schema:Map']
SOURCE = {p: 'schema:Dataset' for p in ['schema:name', 'schema:description', 'schema:url', 'schema:identifier',
                                        'schema:license', 'schema:conditionsOfAccess', 'schema:about',
                                        'schema:provider', 'schema:dateModified', 'schema:distribution']}
SOURCE['schema:encodingFormat'] = 'schema:MediaObject'

for n, c in enumerate(PARTS, start=7):
    for p, src in SOURCE.items():
        d = b.prop(src, p)
        b.add_prop(c, p, why, P, d['Value type'], d['Embedding'], '0', d['Max'], **{'JSON shape': d['JSON shape']})
        b.select(P, c, p, why, req='optional', lo='0', hi=d['Max'])
    # cdif:LabeledLink is typed schema:CreativeWork too: the rule holds only for a node that is a package part.
    b.add_rule(f'R-MF-{n:02d}', why, Profile=P, **{'Applies to': c}, Kind='conditional',
               If='(inverse of schema:hasPart) present', Then="(schema:url present or schema:distribution present)",
               Severity='violation',
               Description='A package part that is not a dataset gives a url or a distribution, as in 2.0.')
b.save()
print('D87 group N item 7 (e) applied to', ', '.join(PARTS))
