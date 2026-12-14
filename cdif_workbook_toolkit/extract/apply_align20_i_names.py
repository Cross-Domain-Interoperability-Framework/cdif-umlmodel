"""D87 group I (align-2.0, second pass, 14 Dec 2026): names and labels, as mBB #201 has them. Run after
apply_align20_h_rollback.py.

- cdif:name (a string or an array) becomes schema:name, one plain string, on cdi:RepresentedVariable (inherited by
  InstanceVariable and DescriptorVariable), cdi:UnitType, cdi:MeasureComponent and cdi:DimensionGroup; required on a
  DescriptorVariable.
- An InstanceVariable keeps a required schema:name in Data Structure (from its VariableMeasured co-type).
- cdif:displayLabel is selected on an InstanceVariable in Data Description (2.0 declares it there since #201).
"""
from align20 import Book

b = Book()
DS, DD = 'cdifDataStructure', 'cdifDataDescription'
why = 'mBB #201: cdif:name becomes schema:name, one plain string; cdif:displayLabel carries further or language-tagged labels.'

for c in ('cdi:RepresentedVariable', 'cdi:UnitType', 'cdi:MeasureComponent', 'cdi:DimensionGroup', 'cdi:DescriptorVariable'):
    old = b.prop(c, 'cdif:name')
    req = (b.sel(DS, c, 'cdif:name') or {}).get('Requirement', 'optional')
    b.drop_prop(c, 'cdif:name', 'replaced by schema:name, one plain string (mBB #201).')
    if c == 'cdi:DescriptorVariable':      # inherits schema:name from cdi:RepresentedVariable; 2.0 requires it here
        b.select(DS, c, 'schema:name', 'required, one plain string (mBB #201).', req='required', lo='1', hi='1')
        b.select(DD, c, 'schema:name', 'required, one plain string (mBB #201); replaces the cdif:name selection of review 2 '
                 '(F52), which lets the closed entry point admit it.', req='required', lo='1', hi='1')
        continue
    b.add_prop(c, 'schema:name', why, DS, 'String', **{'Maps to': old.get('Maps to', ''), '1.1 key': 'cdif:name'})
    b.select(DS, c, 'schema:name', f'{req}, one plain string (mBB #201).', req=req)

b.select(DS, 'cdi:InstanceVariable', 'schema:name', 'required, as its cdif:VariableMeasured co-type has it (2.0); the new '
         'schema:name 0..1 on cdi:RepresentedVariable would otherwise make it optional.', req='required', lo='1', hi='1')
b.select(DD, 'cdi:InstanceVariable', 'cdif:displayLabel', 'declared on an InstanceVariable in 2.0 (mBB #201), an array of '
         'plain or language-tagged strings; inherited from cdi:RepresentedVariable.', hi='*')

b.save()
print('D87 group I applied')
