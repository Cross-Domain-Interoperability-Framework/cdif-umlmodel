"""D87 group M (align-2.0, 15 Dec 2026): follow mBB #205 and #207. Run after apply_align20_l_statistics.py.
Maintainer, 15 Dec 2026: follow 2.0 for both.

#205: a link role's target (cdif:LinkEntryPoint) gives a schema:url, a schema:name, or both.
#207: on a codelist or concept scheme the cdifCore properties are optional; the 2.0 SHACL gives an Info advisory when
one is missing. The toolkit has no Info severity, so each advisory becomes a recommended row or a rule with severity
warning (D56).
"""
from align20 import Book

b = Book()

# ---------------------------------------------------------------- #205 link target
why = 'mBB #205: a link target gives a schema:url, a schema:name, or both; url is no longer required.'
b.set_prop('cdif:LinkEntryPoint', 'schema:url', why, Min='0')
b.select('cdifCore', 'cdif:LinkEntryPoint', 'schema:url', why, req='optional', lo='0', hi='1')
b.add_rule('R-CORE-16', why, Profile='cdifCore', **{'Applies to': 'cdif:LinkEntryPoint'}, Kind='at-least-one-of',
           **{'Properties (group kinds)': 'schema:url, schema:name'}, Severity='violation',
           Description='A link target needs a url or a name.', **{'Schema text (as found)': 'anyOf required url | name'})

# ---------------------------------------------------------------- #207 codelist and concept scheme
why = ('mBB #207: the cdifCore properties of a codelist or concept scheme are optional; 2.0 gives an Info advisory '
       'when one is missing, the toolkit a warning (recommended, D56). S54 superseded.')
for p in ('schema:identifier', 'schema:dateModified'):
    b.set_prop('skos:ConceptScheme', p, why, Min='0')
b.add_prop('skos:ConceptScheme', 'schema:name', why, 'cdifCodelist, cdifConceptScheme', 'String')
for prof in ('cdifCodelist', 'cdifConceptScheme'):
    for p in ('schema:identifier', 'schema:dateModified', 'schema:subjectOf', 'schema:name', 'schema:url'):
        b.select(prof, 'skos:ConceptScheme', p, why, req='recommended', lo='0', hi='1')
# 2.0 advises schema:url or schema:distribution; the toolkit has no distribution on a concept scheme, so url is recommended.
for rid, what in (('R-CL-01', 'A codelist'), ('R-CS-01', 'A concept scheme')):
    b.add_rule(rid, 'mBB #207: licence or conditions of access is no longer required; 2.0 gives an Info advisory, '
               'the toolkit a warning.', Severity='warning', Description=f'{what} should have a licence or conditions of access.')
b.save()
print('D87 group M applied')
