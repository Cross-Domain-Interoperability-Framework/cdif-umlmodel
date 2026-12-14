"""D87 group C (align-2.0): Core properties and multiplicities, as the 2.0 schemas have them. Run after
apply_align20_b_values.py.

Review rows: C16/S32 (LabeledLink url optional), S24 (license an array), S25 (distribution an array), S34 (email pattern),
S51 (width / height); the rest are 2.0 changes confirmed by the maintainer on 8 Dec (align-2.0/align_new_review.csv,
groups 2 to 4).
"""
from align20 import Book

b = Book()
N = 'ALIGN-NEW confirmed by the maintainer, 8 Dec 2026'
CORE, MF = 'cdifCore', 'cdifManifest'

# ---- the Role names its agent with one of three properties
b.set_prop('cdif:Contributor', 'schema:contributor', f'0..1: the Role names its agent with schema:contributor, schema:agent or '
           f'schema:participant (R-CORE-12), as in 2.0; {N}.', Min='0')
b.select(CORE, 'cdif:Contributor', 'schema:contributor', 'optional; R-CORE-12 requires one of the three agent properties.')
for p in ('schema:agent', 'schema:participant'):
    b.add_prop('cdif:Contributor', p, f'the agent of an activity or participant Role (schema.org Role pattern), as in 2.0; {N}.', CORE, 'unions:Agent')
    b.select(CORE, 'cdif:Contributor', p, 'optional; see R-CORE-12.')
b.add_rule('R-CORE-12', f'schema.org Role pattern, as in 2.0; {N}.', Profile=CORE, **{'Applies to': 'cdif:Contributor'}, Kind='at-least-one-of',
           **{'Properties (group kinds)': 'schema:contributor, schema:agent, schema:participant'}, Severity='violation',
           Description='A Role names its agent with schema:contributor, schema:agent or schema:participant.')

# ---- labelled link
b.set_prop('cdif:LabeledLink', 'schema:url', 'C16, S32 (review REJECT): optional, any URI scheme, as in 2.0.', Min='0')
b.select(CORE, 'cdif:LabeledLink', 'schema:url', 'C16, S32: optional.')
b.add_class('dcat:Role', f'the embedded value of dcat:hadRole in 2.0; no properties of its own (open world); {N}.',
            **{'Type values': '["dcat:Role"]', 'Identity': 'optional', 'Source IG': CORE})
b.union('unions:RoleOrConceptOrTermOrString', CORE, [('role', 'dcat:Role', 'embedded'),
                                                      ('conceptOrTermOrString', 'unions:ConceptOrTermOrString', 'n/a')],
        f'dcat:hadRole of the dcat:Relationship form of a labelled link, as in 2.0; {N}.')
b.add_prop('cdif:LabeledLink', 'dcat:hadRole', f'dcat:Relationship form of a labelled link, as in 2.0; {N}.', CORE, 'unions:RoleOrConceptOrTermOrString')
b.add_prop('cdif:LabeledLink', 'dcterms:relation', f'dcat:Relationship form of a labelled link: the related resource, as in 2.0; {N}.',
           CORE, 'unions:ResourceOrURI')
for p in ('dcat:hadRole', 'dcterms:relation'):
    b.select(CORE, 'cdif:LabeledLink', p, 'optional (2.0).')
b.note(next(r for r in b.s['Namespaces'] if r['Prefix'] == 'dcat'),
       'dcat:Role and dcat:hadRole are used (labelled link, CDIF 2.0); their definitions are in docs/dcat.', col='Notes')

# ---- contact point
b.set_prop('schema:ContactPoint', 'schema:email', f'S34 (pattern); 0..1 with schema:url as the alternative (R-CORE-13), as in 2.0; {N}.', Min='0')
b.select(CORE, 'schema:ContactPoint', 'schema:email', 'optional; see R-CORE-13.')
b.add_prop('schema:ContactPoint', 'schema:url', f'a contact web page (form, issue tracker), as in 2.0; {N}.', CORE, 'xsd:anyURI')
b.select(CORE, 'schema:ContactPoint', 'schema:url', 'optional; see R-CORE-13.')
b.add_rule('R-CORE-13', f'as in 2.0 (anyOf email, url); {N}.', Profile=CORE, **{'Applies to': 'schema:ContactPoint'}, Kind='at-least-one-of',
           **{'Properties (group kinds)': 'schema:email, schema:url'}, Severity='violation',
           Description='A contact point gives an email address or a contact web page, or both.')

# ---- distributions
b.set_prop('schema:DataDownload', 'schema:contentUrl', f'0..1: a bundle (also typed schema:Collection) may omit it, and the dataset then '
           f'needs schema:url (R-CORE-14), as in 2.0 (mBB #19); {N}.', Min='0')
b.select(CORE, 'schema:DataDownload', 'schema:contentUrl', 'optional; see R-CORE-14.')
b.add_rule('R-CORE-14', f'as in 2.0 (mBB #19); {N}.', Profile=CORE, **{'Applies to': 'schema:Dataset'}, Kind='conditional',
           If='schema:url absent',
           Then='every item of schema:distribution where (not (@type contains schema:Collection) or schema:contentUrl present)',
           Severity='violation', Description='A bundle distribution without schema:contentUrl needs a dataset landing page (schema:url).')
cs = b.prop('schema:DataDownload', 'schema:contentSize')
b.add_prop('schema:MediaObject', 'schema:contentSize', 'declared on schema:MediaObject, so an archive part has it too (S52, as in 2.0); '
           'schema:DataDownload inherits it.', MF, 'String', **{'Maps to': cs['Maps to'], 'IG text (as found)': cs['IG text (as found)']})
b.drop_prop('schema:DataDownload', 'schema:contentSize', 'moved to schema:MediaObject (S52); inherited.')
b.select(CORE, 'schema:DataDownload', 'schema:contentSize', 'inherited from schema:MediaObject (S52).')
b.add_prop('schema:MediaObject', 'schema:additionalType', f'IRI references or terms, on every distribution and archive part, as in 2.0; {N}.',
           CORE, 'unions:DefinedTermOrResourceOrString', hi='*')
for p in ('schema:width', 'schema:height'):
    b.add_prop('schema:MediaObject', p, 'S51 (review ACCEPT): a QuantitativeValue (schema:value required), as in 2.0.', MF,
               'schema:QuantitativeValue', emb='embedded')
for p, hi in (('schema:additionalType', '*'), ('schema:width', '1'), ('schema:height', '1')):
    b.select(CORE, 'schema:DataDownload', p, 'as in 2.0 (S51, ALIGN-NEW 8 Dec).', hi=hi)
b.select(CORE, 'schema:Dataset', 'schema:distribution', 'S25 (review REJECT): an array, 0..*; R-CORE-01 stays.', hi='*')
s = b.sel(MF, 'schema:Dataset', 'schema:distribution')
b.select(MF, 'schema:Dataset', 'schema:distribution', 'S25 (review REJECT): an array, 0..*.', req=s['Requirement'] if s else 'optional', hi='*')

# ---- datasets, agents, terms
b.set_prop('schema:Dataset', 'schema:license', 'S24 (review REJECT): an array, 0..*.', Max='*', **{'JSON shape': 'array'})
b.select(CORE, 'schema:Dataset', 'schema:license', 'S24: 0..*.', hi='*')
for c in ('schema:Person', 'schema:Organization'):
    b.set_prop(c, 'schema:alternateName', f'a string or an array, as in 2.0; {N}.', Max='*', **{'JSON shape': 'array'})
    b.select(CORE, c, 'schema:alternateName', '0..*.', hi='*')
b.add_prop('schema:DefinedTerm', 'schema:about', f'a string or a reference, as in 2.0; {N}.', CORE, 'unions:ResourceOrString')
b.select(CORE, 'schema:DefinedTerm', 'schema:about', 'optional (2.0).')

b.save()
print('D87 group C applied')
