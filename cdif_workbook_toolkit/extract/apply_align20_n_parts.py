"""D87 group N item 7 (align-2.0, 16 Dec 2026): the types a package part (schema:hasPart of a Manifest dataset) may
have. Run after apply_align20_n_records.py. Maintainer, 16 Dec 2026.

2.0 accepts any of about 180 schema.org CreativeWork subtypes. The maintainer chose a short list instead: Dataset,
CreativeWork and six common subtypes. schema:MediaObject is left out (it is the archive part, inside a distribution)
and so is schema:DataDownload (only a value of schema:distribution). Any other type may be added beside one of these.
"""
from align20 import Book

b = Book()

why = ('Group N item 7: a package part is typed schema:Dataset, schema:CreativeWork or one of six common CreativeWork '
       'subtypes; other types may be added beside one of these. schema:MediaObject (an archive part) and '
       'schema:DataDownload (a distribution) are no longer part types. 2.0 accepts any CreativeWork subtype; '
       'maintainer, 16 Dec 2026: this short list.')
NEW = ['ImageObject', 'VideoObject', 'AudioObject', 'DigitalDocument', 'SoftwareSourceCode', 'Map']
for n in NEW:
    b.add_class(f'schema:{n}', why, **{'Type values': f'["schema:{n}"]', 'Identity': 'optional',
                                        'Source IG': 'cdifManifest'})
b.union('unions:PackagePart', 'cdifManifest',
        [('dataset', 'schema:Dataset', 'either'), ('creativeWork', 'schema:CreativeWork', 'either')]
        + [(n[0].lower() + n[1:], f'schema:{n}', 'either') for n in NEW], why)
b.set_prop('schema:Dataset', 'schema:hasPart', why)
b.save()
print('D87 group N item 7 applied')
