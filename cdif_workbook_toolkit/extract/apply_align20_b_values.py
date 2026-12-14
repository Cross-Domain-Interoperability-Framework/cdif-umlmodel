"""D87 group B (align-2.0): value types and embeddings, as the 2.0 schemas have them. Run after apply_align20_a_names.py.

Review rows: S15 (semantic, hasIntendedDataType: any string), C7/S21 (cdif:for), S20/C6 (typeOfStatistic), S29 (roleName,
linkRelationship), C16/S32 (schema:url: any URI scheme), S48 (Place name), C19/S39 (time:hasTRS); the rest are 2.0
changes confirmed by the maintainer on 8 Dec (align-2.0/align_new_review.csv, groups 3 to 7).
"""
from align20 import Book

b = Book()
N = 'ALIGN-NEW confirmed by the maintainer, 8 Dec 2026'
COTS = 'unions:ConceptOrTermOrString'

for c in ('cdi:AttributeComponent', 'cdi:MeasureComponent', 'cdi:VariableDescriptorComponent', 'cdi:VariableValueComponent'):
    b.set_prop(c, 'cdif:semantic', 'S15 (review REJECT of D67): a concept, a term or any string, as in 2.0.', **{'Value type': COTS})
b.set_prop('cdi:RepresentedVariable', 'cdif:hasIntendedDataType', 'S15 (review REJECT of D67): a concept, a term or any string, as in 2.0.',
           **{'Value type': COTS})
b.set_prop('cdi:CategoryStatistics', 'cdif:for', 'C7, S21 (review): a concept, a term or a string (cdifConceptOrTermOrString), as in 2.0.',
           **{'Value type': COTS, 'Embedding': 'n/a'})
b.set_prop('cdi:Statistics', 'cdif:typeOfStatistic', 'S20 (review REJECT of D69 (3)), C6: a concept, a term or a string, as in 2.0.',
           **{'Value type': COTS, 'Embedding': 'n/a'})
why = (f'narrowed on InstanceVariable (and DescriptorVariable) to a concept or a term, inline or @id, no free string, as in 2.0 '
       f'(RepresentedVariable keeps the string); {N}.')
b.select('cdifDataDescription', 'cdi:InstanceVariable', 'cdif:describedUnitOfMeasure', why, vt='unions:ConceptOrTerm')
b.select('cdifDataStructure', 'cdi:InstanceVariable', 'cdif:describedUnitOfMeasure', why, vt='unions:ConceptOrTerm')
b.set_prop('cdi:InstanceVariable', 'cdif:isDefinedByRepresentedVariable', f'an @id reference only, as in 2.0; {N}.', Embedding='reference')
for c, p, why in (('cdif:Contributor', 'schema:roleName', 'S29 (review REJECT of D69 (1))'),
                  ('schema:LinkRole', 'schema:linkRelationship', 'S29 (review REJECT)'),
                  ('schema:Dataset', 'schema:keywords', N + ' (the S29 pattern)')):
    b.set_prop(c, p, f'{why}: a concept, a term (inline or @id) or a string, as in 2.0.', **{'Value type': COTS})
for c in ('cdif:Identifier', 'schema:DataCatalog', 'cdif:LinkEntryPoint', 'cdif:LabeledLink'):
    b.set_prop(c, 'schema:url', 'C16, S32 (review REJECT of D36): any URI scheme, no http(s) pattern, as in 2.0.', **{'Value type': 'xsd:anyURI'})
b.set_prop('prov:Activity', 'prov:used', f'an @id reference or a string, no inline prov:Entity, as in 2.0; {N}.',
           **{'Value type': 'unions:ResourceOrString'})
for k, why in (('prov:Entity', 'prov:used is an @id reference or a string (2.0)'),
               ('unions:EntityOrResourceOrString', 'prov:used is an @id reference or a string (2.0)'),
               ('unions:ConceptOrTermOrURI', 'semantic and hasIntendedDataType are unions:ConceptOrTermOrString (S15)')):
    r = b.cls(k)
    r['Status'] = 'dropped'
    b.note(r, 'no longer used: ' + why + '.')
    for u in b.s['Unions']:
        if u['Union'] == k:
            u['Status'] = 'dropped'
b.add_class('schema:Thing', f'the embedded value of schema:Action schema:object in 2.0; no properties of its own (open world); {N}.',
            **{'Type values': '["schema:Thing"]', 'Identity': 'optional', 'Source IG': 'cdifCore'})
b.set_prop('schema:Action', 'schema:object', f'an embedded schema:Thing, not an @id reference, as in 2.0; {N}.',
           **{'Value type': 'schema:Thing', 'Embedding': 'embedded'})
for u in b.s['Unions']:
    if u['Union'] == 'unions:AnyAction':
        u['Embedding'] = 'embedded'
        u['Notes'] = (u['Notes'] + ' ' if u['Notes'] else '') + f'D87: embedded only, as in 2.0 ({N}).'
b.note(b.cls('unions:AnyAction'), f'every alternative embedded (no bare @id), as in 2.0; {N}.')
b.set_prop('schema:DefinedTerm', 'schema:inDefinedTermSet', f'a string or an @id reference, as in 2.0; {N}.',
           **{'Value type': 'unions:ResourceOrString'})
b.set_prop('schema:Place', 'schema:name', 'S48 (review REJECT): a string or a DefinedTerm (gazetteer entry), as in 2.0.',
           **{'Value type': 'unions:DefinedTermOrString'})
u = b.cls('unions:ResourceOrURI')        # dropped on main by review 2 (F46) because nothing used it; 2.0 needs it again
u['Status'] = 'decided'
b.note(u, 'used again: time:hasTRS and dcterms:relation are an @id reference or a URI string, as in 2.0.')
for x in b.s['Unions']:
    if x['Union'] == 'unions:ResourceOrURI':
        x['Status'] = 'decided'
b.set_prop('time:TimePosition', 'time:hasTRS', 'C19, S39 (review): an @id reference or a URI string, as in 2.0.',
           **{'Value type': 'unions:ResourceOrURI', 'Embedding': 'n/a'})
b.set_prop('skos:Concept', 'skos:broader', f'an @id reference or an embedded Concept, as in 2.0; {N}.', Embedding='either')
b.set_prop('cdi:Statistics', 'cdif:statistic', f'not ordered: a plain array, no @list, as in 2.0; {N}.', Ordered='no')
for c in ('schema:Dataset', 'skos:ConceptScheme'):
    b.set_prop(c, 'schema:creator', 'C15, S26 (review REJECT): stays ordered (author order), but a plain array is also accepted, as in '
               '2.0; an exception to the D35 serialization (@list) for harvested records.')

b.save()
print('D87 group B applied')
