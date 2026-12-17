DescriptorValueEntry
====================

Definition
----------

.. bootstrap: D71 (review R-045), from the cdifDataStructure IG text; review

One entry of a descriptor value domain: a code as it appears in the descriptor column (``cdif:value``) and a reference to the variable it stands for (``cdif:isDefinedBy``), a ``cdi:InstanceVariable`` or ``cdi:RepresentedVariable`` defined in the dataset's ``schema:variableMeasured``, never inline. A typed node (``@type`` ``cdif:DescriptorValueEntry``, ``@id`` optional), written in the ordered list ``cdif:takesValuesFrom`` (D95, issue cdif-umlmodel#8).
