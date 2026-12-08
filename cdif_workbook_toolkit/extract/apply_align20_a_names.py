"""D82 group A (align-2.0): property names and where a property is declared. Run after apply_d75.py, before
apply_align20_b_values.py.

- cdif:identifier becomes schema:identifier, declared once on the abstract component and on the classes 2.0 gives it
  (ALIGN-NEW confirmed 8 Dec; group 1 of align_new_review.csv). Every schema:identifier is an Identifier or any string:
  unions:IdentifierOrURI is replaced by unions:IdentifierOrString (maintainer, 8 Dec).
- The component-to-variable property is cdif:isDefinedByVariable, declared on cdi:DataStructureComponent (C3, S3 REJECT);
  cdi:InstanceVariable keeps cdif:isDefinedByRepresentedVariable.
- cdif:uses is dropped; InstanceVariable uses cdif:usesConcept, selected in Data Description (C4, S5, S18).
"""
from align20 import Book

b = Book()
DS, DD = 'cdifDataStructure', 'cdifDataDescription'

# ---- identifier
why = 'key schema:identifier, as 2.0 names it (Identifier or any string); ALIGN-NEW confirmed by the maintainer, 8 Dec 2026.'
for c in ('cdi:AttributeComponent', 'cdi:MeasureComponent', 'cdi:VariableDescriptorComponent', 'cdi:RepresentedVariable',
          'cdif:EnumerationDomain'):
    b.drop_prop(c, 'cdif:identifier', 'replaced by schema:identifier (' + ('declared on cdi:DataStructureComponent' if 'Component' in c
                                                                           else 'same class') + '), as 2.0 names it.')
for c, ig, key in (('cdi:DataStructureComponent', DS, 'cdi:identifier'), ('cdi:RepresentedVariable', DS, 'cdi:identifier'),
                   ('cdi:UnitType', DS, ''), ('cdi:DimensionGroup', DS, ''), ('cdif:EnumerationDomain', DD, '')):
    b.add_prop(c, 'schema:identifier', why, ig, 'unions:IdentifierOrString', **{'1.1 key': key})
for c in ('cdi:DataStructureComponent', 'cdi:RepresentedVariable', 'cdi:UnitType', 'cdi:DimensionGroup'):
    b.select(DS, c, 'schema:identifier', 'schema:identifier 0..1 as in 2.0.')
b.select(DD, 'cdif:EnumerationDomain', 'schema:identifier', 'schema:identifier 0..1 as in 2.0.')
for c in ('schema:Dataset', 'schema:DataCatalog', 'schema:MonetaryGrant', 'schema:Organization', 'schema:Person',
          'schema:DefinedTerm', 'schema:Place'):
    b.set_prop(c, 'schema:identifier', 'an Identifier or any string, not xsd:anyURI (maintainer, 8 Dec 2026; 2.0 on every class '
               'but DataCatalog, where 2.0 allows a PropertyValue only).', **{'Value type': 'unions:IdentifierOrString'})
u = b.cls('unions:IdentifierOrURI')
u['Status'] = 'dropped'
b.note(u, 'no longer used: schema:identifier is unions:IdentifierOrString everywhere.')
for x in b.s['Unions']:
    if x['Union'] == 'unions:IdentifierOrURI':
        x['Status'] = 'dropped'

# ---- component to variable (C3, S3 REJECT)
why = 'C3 and S3 (review REJECT): key cdif:isDefinedByVariable as in 2.0, declared on the abstract component.'
req = {}
for c in ('cdi:AttributeComponent', 'cdi:DimensionComponent', 'cdi:IdentifierComponent', 'cdi:MeasureComponent',
          'cdi:VariableValueComponent'):
    req[c] = b.prop(c, 'cdif:isDefinedByRepresentedVariable')['Min']
    b.drop_prop(c, 'cdif:isDefinedByRepresentedVariable', 'replaced by cdif:isDefinedByVariable on cdi:DataStructureComponent (C3, S3).')
b.add_prop('cdi:DataStructureComponent', 'cdif:isDefinedByVariable', why, DS, 'unions:RepresentedOrInstanceVariable',
           **{'Maps to': 'cdi:DataStructureComponent_isDefinedBy_RepresentedVariable', '1.1 key': 'cdif:isDefinedBy_Variable'})
b.select(DS, 'cdi:DataStructureComponent', 'cdif:isDefinedByVariable', 'optional on every component (2.0).')
for c, lo in req.items():
    if lo == '1':
        b.select(DS, c, 'cdif:isDefinedByVariable', 'required on this component, as before and as the 2.0 SHACL has it.',
                 req='required', lo='1', hi='1')

# ---- uses / usesConcept (C4, S5, S18)
b.drop_prop('cdi:InstanceVariable', 'cdif:uses', 'C4, S5, S18 (review): cdif:uses dropped; InstanceVariable uses the inherited '
            'cdif:usesConcept (array).')
b.select(DD, 'cdi:InstanceVariable', 'cdif:usesConcept', 'C4, S5, S18: inherited from RepresentedVariable, 0..* (2.0).', hi='*')

b.save()
print('D82 group A applied')
