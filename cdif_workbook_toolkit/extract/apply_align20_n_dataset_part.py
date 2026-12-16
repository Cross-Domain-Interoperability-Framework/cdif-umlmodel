"""D87 group N item 7 (c) (align-2.0, 16 Dec 2026): a dataset inside a package (schema:hasPart of a Manifest dataset)
is a cdif:DatasetPart, typed schema:Dataset, with the requirements 2.0 gives a Dataset part (resourcePartItem): @id,
schema:name, schema:identifier, a licence or conditions of access, a distribution or a url; no catalog record.
Run after apply_align20_n_parts.py. Maintainer, 16 Dec 2026: follow 2.0.
"""
from align20 import Book

b = Book()
C, P = 'cdif:DatasetPart', 'cdifManifest'
why = ('Group N item 7 (c): a dataset inside a package is a cdif:DatasetPart (typed schema:Dataset) with the 2.0 '
       'requirements of a Dataset part: @id, name, identifier, licence or conditions of access, distribution or url; '
       'no catalog record; maintainer, 16 Dec 2026: follow 2.0.')

b.add_class(C, why, **{'Type values': '["schema:Dataset"]', 'Identity': 'required', 'Source IG': P})
REQ = {'schema:name', 'schema:identifier'}
for p in ['schema:name', 'schema:description', 'schema:identifier', 'schema:license', 'schema:conditionsOfAccess',
          'schema:url', 'schema:distribution', 'schema:about', 'schema:provider', 'schema:dateModified']:
    d = b.prop('schema:Dataset', p)
    lo = '1' if p in REQ else '0'
    hi = d['Max']
    b.add_prop(C, p, why, P, d['Value type'], d['Embedding'], lo, hi, **{'JSON shape': d['JSON shape']})
    b.select(P, C, p, why, req='required' if p in REQ else 'optional', lo=lo, hi=hi)

for rid, core in (('R-MF-04', 'R-CORE-01'), ('R-MF-05', 'R-CORE-02'), ('R-MF-06', 'R-CORE-14')):
    r = b.rule(core)
    b.add_rule(rid, why, Profile=P, **{'Applies to': C}, Kind=r['Kind'], If=r['If'], Then=r['Then'],
               **{'Properties (group kinds)': r['Properties (group kinds)']}, Severity=r['Severity'],
               Description=r['Description'].replace('A dataset', 'A dataset part').replace('a dataset landing page',
                                                                                          'a landing page'))

u = next(x for x in b.s['Unions'] if x['Union'] == 'unions:PackagePart' and x['Alternative'] == 'dataset')
u['Alternative type'] = C
b.add_class('unions:PackagePart', why)
b.save()
print('D87 group N item 7 (c) applied')
