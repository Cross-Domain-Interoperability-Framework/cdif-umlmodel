"""D82 group H (align-2.0, second pass, 14 Dec 2026): 2.0 changes after 8 Dec that reverse or settle earlier choices.
Run after apply_align20_g_profiles.py.

- mBB #198 rolls back cdif:isDefinedByVariable: a component's link to its variable is cdif:isDefinedByRepresentedVariable
  again, the name an InstanceVariable uses (review C3, S3). Still declared once on the abstract component; required on
  dimension and identifier components, as the 2.0 SHACL has it.
- mBB #198 (review C17): R-DS-07 is a warning again; the 2.0 JSON Schema no longer requires the counts.
- Point 4 (mBB #197): skos:ConceptScheme schema:subjectOf is required and embedded in Codelist and Concept Scheme.
- Point 6 (mBB #196): skos:hasTopConcept is embedded only.
  Both reverse the maintainer's 8 Dec "keep the toolkit"; the maintainer chose to follow 2.0 on 14 Dec.
- R-CORE-15: a DataDownload that is neither a collection nor the result of an action has schema:contentUrl (2.0 Core
  JSON Schema and SHACL; the toolkit lacked it since group C made schema:contentUrl 0..1).
"""
from align20 import Book

b = Book()
DS, CORE = 'cdifDataStructure', 'cdifCore'

# ---- component to variable (mBB #198)
why = 'mBB #198 rolls back cdif:isDefinedByVariable: key cdif:isDefinedByRepresentedVariable again (C3, S3), declared on the abstract component.'
old = b.prop('cdi:DataStructureComponent', 'cdif:isDefinedByVariable')
keep = {k: old[k] for k in ('Value type', 'Embedding', 'Maps to', '1.1 key')}
b.drop_prop('cdi:DataStructureComponent', 'cdif:isDefinedByVariable', 'renamed back to cdif:isDefinedByRepresentedVariable (mBB #198).')
b.add_prop('cdi:DataStructureComponent', 'cdif:isDefinedByRepresentedVariable', why, DS, keep['Value type'], emb=keep['Embedding'],
           **{'Maps to': keep['Maps to'], '1.1 key': keep['1.1 key']})
b.catalogue('cdif:isDefinedByRepresentedVariable', why)
b.select(DS, 'cdi:DataStructureComponent', 'cdif:isDefinedByRepresentedVariable', 'optional on every component (2.0, mBB #198).')
for c in ('cdi:DimensionComponent', 'cdi:IdentifierComponent'):
    b.unselect(DS, c, 'cdif:isDefinedByVariable', 'renamed back to cdif:isDefinedByRepresentedVariable (mBB #198).')
    b.select(DS, c, 'cdif:isDefinedByRepresentedVariable', 'required on this component, as the 2.0 SHACL has it.',
             req='required', lo='1', hi='1')

# ---- R-DS-07 (mBB #198, C17)
r = b.rule('R-DS-07')
r['Severity'] = 'warning'
b.note(r, 'mBB #198 (review C17): a warning again; the 2.0 JSON Schema no longer requires the counts and the SHACL reports them as Warnings.')

# ---- points 4 and 6 (mBB #196, #197; maintainer 14 Dec: follow 2.0)
b.set_prop('skos:ConceptScheme', 'schema:subjectOf', 'point 4 settled in 2.0 (mBB #197): required and embedded in Codelist and '
           'Concept Scheme; the maintainer follows 2.0 (14 Dec 2026).', Embedding='embedded')
for prof in ('cdifCodelist', 'cdifConceptScheme'):
    b.select(prof, 'skos:ConceptScheme', 'schema:subjectOf', 'required: the catalog record, embedded (2.0, mBB #197).',
             req='required', lo='1', hi='1')
b.set_prop('skos:ConceptScheme', 'skos:hasTopConcept', 'point 6 settled in 2.0 (mBB #196): top concepts are embedded only, in '
           'Codelist and Concept Scheme; the maintainer follows 2.0 (14 Dec 2026).', Embedding='embedded')

# ---- contentUrl on a DataDownload (2.0 Core)
b.add_rule('R-CORE-15', 'a DataDownload that is not a collection and not the result of an action needs schema:contentUrl, as the '
           '2.0 Core JSON Schema and SHACL require; group C made schema:contentUrl 0..1 without this rule.',
           Profile=CORE, **{'Applies to': 'schema:DataDownload'}, Kind='conditional',
           If='not (@type contains schema:Collection) and (inverse of schema:result) absent', Then='schema:contentUrl present',
           Severity='violation', Description='A download that is not a collection, and not the result of an action, gives its schema:contentUrl.')

b.save()
print('D82 group H applied')
