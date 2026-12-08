GeoShape
========

Definition
----------

.. bootstrap: from the cdifDiscovery IG introduction; review; the class also has a Source definition

CDIF limits schema:GeoShape to a box or line (schema.org includes other options). Point locations are tuples of {latitude east-longitude} (y x). (documentation from `Science on Schema.org <https://github.com/ESIPFed/science-on-schema.org/blob/develop/guides/Dataset.md#spatial-coverage>`__ see details there)

Properties
----------

box
~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDiscovery IG; merge into the catalogue definition or keep as a note

A rectangular (in lat-long space) extent specified by two points, the first in the lower left (southwest) corner and the second in the upper right (northeast) corner. The schema.org `GeoShape <https://schema.org/GeoShape>`__ documentation states *Either whitespace or commas can be used to separate latitude and longitude; whitespace should be used when writing a list of several such points*.\" Since the box is a list of points, a space should be used to separate the latitude and longitude values. The two corner coordinate points are separated by a space. \'East longitude\' means positive longitude values are east of the prime (Greenwich) meridian.

line
~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDiscovery IG; merge into the catalogue definition or keep as a note

a series of two or more points. Use for extents like a ship track, flight path, or foot traverse.
