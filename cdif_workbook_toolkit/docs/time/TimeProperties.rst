TimeProperties
==============

Properties
----------

hasBeginning
~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (time:ProperInterval); review

Temporal position for the beginning (older bound) of the interval, located by a numeric value in a temporal reference system

hasEnd
~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (time:ProperInterval); review

Temporal position for the end (younger bound) of the interval, located by a numeric value in a temporal reference system

hasTRS
~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (time:TimePosition); review

identifier for a temporal reference system; default is million years before prsent as a decimal number. Default is http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime

intervalFinishedBy
~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (time:ProperInterval); review

identifier for a named time ordinal era that is younger bound of time interval, e.g. \'isc:LowerDevonian\'

intervalStartedBy
~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (time:ProperInterval); review

identifier for a named time ordinal era that is older bound of time interval, e.g. \'isc:LowerDevonian\'

numericPosition
~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (time:TimePosition); review

Number that locates a temporal position in the reference frame defined by the hasTRS property.
