"""D82 group J (align-2.0, second pass, 14 Dec 2026): vocabulary values and arrays, as mBB #201 and #202 have them.
Run after apply_align20_i_names.py.

- unions:ConceptOrTermOrString (a string, an @id reference, a schema:DefinedTerm or a skos:Concept) for
  schema:serviceType, dqv:isMeasurementOf (both now arrays, at least one item), dqv:value, spdx:algorithm,
  schema:Place schema:name, and cdif:describedUnitOfMeasure on an InstanceVariable as on a RepresentedVariable.
- schema:unitCode is a string or a schema:DefinedTerm (no @id reference, no skos:Concept).
- Arrays of plain strings: schema:alternateName on a Place; schema:encodingFormat on a link entry point.
- schema:Place gets schema:sameAs (string or @id) for alternate identifiers.
- A concept scheme's schema:license and schema:conditionsOfAccess are a string, an @id or a labeled link, as on a Dataset.
"""
from align20 import Book

b = Book()
CT, ARR = 'unions:ConceptOrTermOrString', {'JSON shape': 'array'}
v = 'mBB #202: one value, a string, @id, schema:DefinedTerm or skos:Concept (cdifConceptOrTermOrString).'
a = 'mBB #202: an array of cdifConceptOrTermOrString, at least one item.'

b.set_prop('schema:WebAPI', 'schema:serviceType', a, **{'Value type': CT, 'Max': '*'}, **ARR)
b.select('cdifCore', 'schema:WebAPI', 'schema:serviceType', a, req='required', lo='1', hi='*')
b.set_prop('dqv:QualityMeasurement', 'dqv:isMeasurementOf', a, **{'Value type': CT, 'Max': '*'}, **ARR)
b.select('cdifDiscovery', 'dqv:QualityMeasurement', 'dqv:isMeasurementOf', a, req='required', lo='1', hi='*')
b.set_prop('dqv:QualityMeasurement', 'dqv:value', v, **{'Value type': CT})
b.set_prop('spdx:Checksum', 'spdx:algorithm', v, **{'Value type': CT})
b.set_prop('schema:Place', 'schema:name', v, **{'Value type': CT})
for prof, c in (('cdifDataDescription', 'cdi:InstanceVariable'), ('cdifDataStructure', 'cdi:InstanceVariable'),
                ('cdifDataStructure', 'cdi:DescriptorVariable')):
    b.select(prof, c, 'cdif:describedUnitOfMeasure', 'mBB #202: cdifConceptOrTermOrString, as on a RepresentedVariable '
             '(the selection no longer narrows it).')

b.set_prop('cdif:VariableMeasured', 'schema:unitCode', 'mBB #202: a string or a schema:DefinedTerm.',
           **{'Value type': 'unions:DefinedTermOrString'})

b.set_prop('schema:Place', 'schema:alternateName', 'mBB #202: an array of plain strings.', **{'Value type': 'String'})
b.set_prop('cdif:LinkEntryPoint', 'schema:encodingFormat', 'mBB #202: an array of plain strings, as on a file.', Max='*', **ARR)
b.select('cdifCore', 'cdif:LinkEntryPoint', 'schema:encodingFormat', 'mBB #202: an array of plain strings.', hi='*')
b.add_prop('schema:Place', 'schema:sameAs', 'mBB #202: alternate identifiers of a place (string or @id).', 'cdifDiscovery',
           'unions:ResourceOrString', hi='*')
b.select('cdifDiscovery', 'schema:Place', 'schema:sameAs', 'mBB #202: alternate identifiers, 0..*.', hi='*')

for p in ('schema:license', 'schema:conditionsOfAccess'):
    b.set_prop('skos:ConceptScheme', p, 'mBB #202: a string, an @id or a labeled link, as on a Dataset.',
               **{'Value type': 'unions:LabeledLinkOrString'})

b.save()
print('D82 group J applied')
