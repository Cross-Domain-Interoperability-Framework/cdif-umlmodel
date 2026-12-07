SentinelValueDomain
===================

Definition
----------

.. bootstrap: from the cdifDataDescription IG introduction; review; the class also has a Source definition

The value domain of a variable's sentinel values: codes that stand for missing, not applicable or otherwise special values rather than for substantive data. It has the same shape as ``cdi:SubstantiveValueDomain`` (both specialize the abstract ``cdi:ValueDomain``, D17); the two are distinguished by their ``@type``, ``cdi:SentinelValueDomain`` or ``cdi:SubstantiveValueDomain`` (D11).
