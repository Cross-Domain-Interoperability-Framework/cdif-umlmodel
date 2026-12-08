"""D82 group D (align-2.0): Data Description and Data Structure, as the 2.0 schemas have them. Run after
apply_align20_c_core.py.

Review rows: C2/S9 (key members are cdi:ComponentPosition objects), S13 (refersTo optional), H3 (TabularTextDataSet as in
2.0; settles D32 with its proposal A); the rest are 2.0 changes confirmed by the maintainer on 8 Dec
(align-2.0/align_new_review.csv, groups 5 and 6, and the Data Description selection of the PropertyValue properties).
"""
from align20 import Book

b = Book()
N = 'ALIGN-NEW confirmed by the maintainer, 8 Dec 2026'
DD, DS, DISC = 'cdifDataDescription', 'cdifDataStructure', 'cdifDiscovery'

# ---- Data Description selects the VariableMeasured (schema:PropertyValue) properties itself, no dependency on Discovery
why = f'Data Description selects the PropertyValue properties of a variable itself, as the 2.0 schema does; {N}.'
for s in [s for s in b.s['Profile selection'] if s['Profile'] == DISC and s['Class'] == 'cdif:VariableMeasured' and s['Status'] != 'dropped']:
    if s['Property']:
        b.select(DD, 'cdif:VariableMeasured', s['Property'], why, req=s['Requirement'], lo=s['Min'], hi=s['Max'], vt=s['Value type'])

# ---- describedUnitOfMeasure on DescriptorVariable (group B narrows it on InstanceVariable)
b.select(DS, 'cdi:DescriptorVariable', 'cdif:describedUnitOfMeasure', f'a concept or a term, no free string, as on InstanceVariable (2.0); {N}.',
         vt='unions:ConceptOrTerm')

# ---- enumeration domain
b.set_prop('cdif:EnumerationDomain', 'cdif:references', f'0..1, with schema:description as the alternative (R-DD-11), as in 2.0; {N}.', Min='0')
b.select(DD, 'cdif:EnumerationDomain', 'cdif:references', 'optional; see R-DD-11.')
b.add_prop('cdif:EnumerationDomain', 'schema:description', f'prose stating what the values are when there is no codelist, as in 2.0; {N}.', DD, 'String')
b.select(DD, 'cdif:EnumerationDomain', 'schema:description', 'optional; see R-DD-11.')
b.add_rule('R-DD-11', f'as in the 2.0 SHACL; {N}.', Profile=DD, **{'Applies to': 'cdif:EnumerationDomain'}, Kind='at-least-one-of',
           **{'Properties (group kinds)': 'cdif:references, schema:description'}, Severity='violation',
           Description='An enumeration domain names the codelist that defines its values or describes them in prose.')

# ---- components, unit types
b.add_prop('cdi:DimensionComponent', 'cdif:categoricalAdditivity', f'from DDI-CDI DimensionComponent, as in 2.0; {N}.', DS, 'Boolean',
           **{'Default value': 'false', 'Maps to': 'cdi:DimensionComponent-categoricalAdditivity'})
b.select(DS, 'cdi:DimensionComponent', 'cdif:categoricalAdditivity', 'optional (2.0).')
b.add_prop('cdi:UnitType', 'cdif:name', f'as on the other CDIF variable classes, as in 2.0; {N}.', DS, 'String', hi='*')
b.add_prop('cdi:UnitType', 'cdif:usesConcept', f'as on RepresentedVariable, as in 2.0; {N}.', DS, 'skos:Concept', emb='either', hi='*',
           **{'Maps to': 'cdi:Concept_uses_Concept'})
for p in ('cdif:name', 'cdif:usesConcept'):
    b.select(DS, 'cdi:UnitType', p, 'optional (2.0).', hi='*')
b.set_prop('cdi:VariableDescriptorComponent', 'cdif:refersTo', 'S13 (review REJECT of D11): optional; the 2.0 SHACL checks the target.', Min='0')
b.select(DS, 'cdi:VariableDescriptorComponent', 'cdif:refersTo', 'S13: optional.')

# ---- key members (C2, S9 REJECT of D02, D35)
cp = b.add_class('cdi:ComponentPosition', 'C2, S9 (review REJECT of D02): restored; a key member is a ComponentPosition with the variable '
                 '(cdif:indexes) and its 1-based position (cdif:value), as in 2.0.', Kind='class', Abstract='no',
                 **{'Type values': '["cdi:ComponentPosition"]', 'Identity': 'optional', 'Source IG': DS})
b.add_prop('cdi:ComponentPosition', 'cdif:indexes', 'C2, S9: the variable at this position, an @id reference (2.0). DDI-CDI indexes a '
           'component; CDIF keys index variables (R-DD-10, R-DS-11).', DS, 'unions:RepresentedOrInstanceVariableRef', lo='1')
b.add_prop('cdi:ComponentPosition', 'cdif:value', 'C2, S9: 1-based position in the key (2.0).', DS, 'Integer', lo='1',
           **{'Min value': '1', 'Default value': '1', 'Maps to': 'cdi:ComponentPosition-value'})
for c in ('cdif:PrimaryKey', 'cdif:ForeignKey'):
    b.set_prop(c, 'cdif:isComposedOf', 'C2, S9 (review REJECT of D02, D35): an array of cdi:ComponentPosition objects, each with its position; '
               'no @list.', **{'Value type': 'cdi:ComponentPosition', 'Embedding': 'embedded', 'Ordered': 'no'})
for prof in (DD, DS):
    for p in ('cdif:indexes', 'cdif:value'):
        b.select(prof, 'cdi:ComponentPosition', p, 'C2, S9: required (2.0).', req='required', lo='1')
for rid, old, new in (('R-DD-10', 'cdif:isComposedOf where', 'cdif:isComposedOf/cdif:indexes where'),
                      ('R-DS-11', 'cdif:isComposedOf where', 'cdif:isComposedOf/cdif:indexes where')):
    r = b.rule(rid)
    r['Then'] = r['Then'].replace(old, new)
    b.note(r, 'path through cdi:ComponentPosition (C2, S9); the rule itself is unchanged (review OPEN).')

# ---- TabularTextDataSet (H3; settles D32 with proposal A)
why = 'H3 (review ACCEPT): the 2.0 definition (DDI-CDI 1.1b TabularTextDataSet, keys cdif:), a co-type of schema:DataDownload; settles D32 (proposal A).'
ttd = b.cls('cdi:TabularTextDataSet')
ttd['Issue / divergence'] = ''
b.add_class('cdi:TabularTextDataSet', why)
for name, values in (('cdif:TableDirection', ['Auto', 'Ltr', 'Rtl']), ('cdif:TextDirection', ['Auto', 'Inherit', 'Ltr', 'Rtl']),
                     ('cdif:Trim', ['Both', 'End', 'Neither', 'Start'])):
    b.add_class(name, 'H3: closed value set of the 2.0 Data Description schema (DDI-CDI value list, as CSVW).', Kind='enumeration',
                Abstract='no', **{'Source IG': DD})
    for v in values:
        if not any(l['Enumeration'] == name and l['Literal'] == v for l in b.s['Enumerations']):
            b.s['Enumerations'].append(b.blank('Enumerations', Enumeration=name, Literal=v, Value=v, **{'Source IG': DD}, Status='decided',
                                               Notes='D82 (H3).'))
TTD = [('arrayBase', 'Integer', '1', '1'), ('commentPrefix', 'String', '', '1'), ('delimiter', 'String', '', '1'),
       ('escapeCharacter', 'String', '', '1'), ('hasHeader', 'Boolean', 'true', '1'), ('headerIsCaseSensitive', 'Boolean', 'false', '1'),
       ('headerRowCount', 'Integer', '1', '1'), ('isDelimited', 'Boolean', 'true', '1'), ('isFixedWidth', 'Boolean', 'false', '1'),
       ('lineTerminator', 'String', '', '*'), ('nullSequence', 'String', '', '1'), ('quoteCharacter', 'String', '"', '1'),
       ('skipBlankRows', 'Boolean', 'false', '1'), ('skipDataColumns', 'Integer', '0', '1'), ('skipInitialSpace', 'Boolean', '', '1'),
       ('skipRows', 'Integer', '0', '1'), ('tableDirection', 'cdif:TableDirection', '', '1'), ('textDirection', 'cdif:TextDirection', '', '1'),
       ('treatConsecutiveDelimitersAsOne', 'Boolean', 'false', '1'), ('trim', 'cdif:Trim', '', '1')]
for name, vt, dflt, hi in TTD:
    extra = {'Default value': dflt, 'Maps to': f'cdi:TabularTextDataSet-{name}'}
    if vt == 'Integer':
        extra['Min value'] = '0'
    b.add_prop('cdi:TabularTextDataSet', f'cdif:{name}', why, DD, vt, hi=hi, **extra)
    b.select(DD, 'cdi:TabularTextDataSet', f'cdif:{name}', 'H3: optional; R-DD-13 for isDelimited / isFixedWidth.', hi=hi)
b.add_rule('R-DD-12', why, Profile=DD, **{'Applies to': 'schema:DataDownload'}, Kind='conditional', If='@type contains cdi:TabularTextDataSet',
           Then='cdif:hasPhysicalMapping cardinality 1..*', Severity='violation',
           Description='A tabular text distribution maps its fields (cdif:hasPhysicalMapping).')
b.add_rule('R-DD-13', why, Profile=DD, **{'Applies to': 'cdi:TabularTextDataSet'}, Kind='consistency',
           Then='((cdif:isDelimited has value true and not (cdif:isFixedWidth has value true)) or '
                '(cdif:isFixedWidth has value true and not (cdif:isDelimited has value true)))',
           Severity='violation', Description='A tabular text dataset is either delimited or fixed width.')

b.save()
print('D82 group D applied')
