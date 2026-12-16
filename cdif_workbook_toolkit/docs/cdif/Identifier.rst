Identifier
==========

Definition
----------

.. bootstrap: from the workbook Description; review

Identifier of a component or variable in a global context.

The identifier node may carry an ``@id`` (Identity optional, as in CDIF 2.0; group N, 16 Dec 2026).

Properties
----------

propertyID
~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

In this context for the schema:PropertyValue, this field is an identifier for the identifier schema, e.g. DOI, ARK. Get values from https://registry.identifiers.org/registry/ for interoperability

url
~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

web-resolveable string for the identifier; host name part is location of a resolver that will return some representation for the given identifier value. E.g. https://doi.org/10.5066/F7VX0DMQ

value
~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

the identifier string. E.g. 10.5066/F7VX0DMQ
