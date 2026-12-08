PropertyValueSpecification
==========================

Definition
----------

.. bootstrap: from the cdifCore IG introduction; review; the class also has a Source definition

Description of the kind of value expected for a parameter value.

Properties
----------

description
~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Explanation of the purpose of the parameter, its range of values, datatype, etc.

valueName
~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

This will be used to match the specification to parameters in a template string used to construct a query.

valuePattern
~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

regular expression to validate values for template parameters.

valueRequired
~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Default is true. False if the specified parameter is not required to fill the template.
