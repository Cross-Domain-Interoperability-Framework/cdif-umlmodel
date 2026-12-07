InstanceVariable
================

Properties
----------

describedUnitOfMeasure
~~~~~~~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: D52 moved from the Universe class file (inherited property); class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

The unit in which the data values are measured, expressed as a controlled-vocabulary entry. For a plain-string unit, use cdif:simpleUnitOfMeasure instead. type: cdifConceptOrTerm

simpleUnitOfMeasure
~~~~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: D52 moved from the Universe class file (inherited property); class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system)or needed (as in the case of broad agreement within the community of use [i.e., ISOcountry codes, currencies, etc. in SDMX]). Use cdif:describedUnitOfMeasure if there is a unit of measure definition from a published vocabulary that can be cited.  type: string

takesSentinelValuesFrom
~~~~~~~~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: D52 moved from the Universe class file (inherited property); class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

an enumerated domain that specifies possible sentinel values used by a variable. Sentinel values are special values used to indicate various invalid conditions for a variable, e.g. below detection, missing value.  type: array of SentinelValueDomain or object reference to a SentinelValue Domain

takesSubstantiveValuesFrom
~~~~~~~~~~~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: D52 moved from the Universe class file (inherited property); class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

Specification of the set of valid, meaningful values for a variable. Might be an enumeration/controlled vocabulary, a numeric limit, or constraints on strings - e.g. length, regular expressions. Array of SubstantiveValueDomain or object reference to SubstantiveValueDomain
