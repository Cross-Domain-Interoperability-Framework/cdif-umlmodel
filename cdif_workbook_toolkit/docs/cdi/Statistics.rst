Statistics
==========

Definition
----------

.. bootstrap: from the cdifDataDescription IG introduction; review; the class also has a Source definition

A named bundle of one or more Statistic value objects for an instance variable, optionally weighted, optionally broken down by Category.

Properties
----------

hasWeight
~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

The InstanceVariable whose values were used as weights when computing the Statistic entries, linked with an object reference (@id-reference).

statistic
~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

Ordered list of Statistic value objects carried by this bundle. Order is significant — consumers MAY rely on array position. The Statistic value object represents a single computed value (mean, count, median, etc.), with optional computationBase and typeOfNumericValue.

typeOfStatistic
~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

Controlled-vocabulary entry naming the kind of statistic — e.g. mean, median, count, sum, stdDev. Value is a skos:Concept
