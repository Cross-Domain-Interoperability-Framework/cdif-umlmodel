DataStructure
=============

Definition
----------

.. bootstrap: from the IG; review

Abstract base for ``cdi:DimensionalDataStructure``, ``cdi:LongDataStructure``, and ``cdi:WideDataStructure``. Instances are always typed as one of those subtypes; this class is never instantiated directly. It carries the common properties listed below; the subtypes constrain which ``DataStructureComponent`` kinds may appear in ``cdif:hasDataStructureComponent``.
