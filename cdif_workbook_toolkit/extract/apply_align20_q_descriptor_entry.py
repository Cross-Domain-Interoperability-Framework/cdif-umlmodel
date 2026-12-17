"""D95 (align-2.0, 17 Dec 2026, issue cdif-umlmodel#8; mBB PR #221): a descriptor value entry is a typed node that
names its variable by reference only. Run after apply_align20_o_standalone.py (independent of D94's
apply_align20_p_uri_links.py, which touches other rows). Maintainer, 17 Dec 2026.

- cdif:DescriptorValueEntry: Type values cdif:DescriptorValueEntry (@type required), Identity optional (was forbidden,
  D81 (6)).
- cdif:isDefinedBy: an @id reference to a cdi:InstanceVariable or cdi:RepresentedVariable
  (unions:RepresentedOrInstanceVariableRef), never inline: the variable is defined in the dataset's
  schema:variableMeasured.
- R-DS-15 (violation, graph-only, as mBB's cdifDescriptorValueEntryTargetShape): the referenced node is typed
  cdi:InstanceVariable or cdi:RepresentedVariable.
"""
import align20
from align20 import Book

align20.D = 'D95'
b = Book()
why = ('Issue cdif-umlmodel#8 (mBB PR #221): a descriptor value entry is a typed node (@type cdif:DescriptorValueEntry, '
       '@id optional) whose cdif:isDefinedBy references a variable defined in schema:variableMeasured; maintainer, 17 Dec 2026.')

b.add_class('cdif:DescriptorValueEntry', why, **{'Type values': '["cdif:DescriptorValueEntry"]', 'Identity': 'optional'})
b.set_prop('cdif:DescriptorValueEntry', 'cdif:isDefinedBy', why,
           **{'Value type': 'unions:RepresentedOrInstanceVariableRef', 'Embedding': 'n/a'})
b.add_rule('R-DS-15', why, Profile='cdifDataStructure', **{'Applies to': 'cdif:DescriptorValueEntry'}, Kind='consistency',
           Then='( cdif:isDefinedBy has type cdi:InstanceVariable or cdif:isDefinedBy has type cdi:RepresentedVariable )',
           Severity='violation',
           Description='A descriptor value entry references a variable: the node cdif:isDefinedBy names is typed '
                       'cdi:InstanceVariable or cdi:RepresentedVariable.')
b.save()
print('D95 applied')
