GeosparqlProperties
===================

Properties
----------

asWKT
~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDiscovery IG (sf:SimpleFeature); review

geosparql specifies that a well known text (WKT) geometry object has an \@value is a string, and an \@type \"geosparql:wktLiteral\"

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: D50; replaces the dropped field geosparql:crs; review

The value is a JSON-LD value object, ``{"@type": "geosparql:wktLiteral", "@value": "POINT(-76 -18)"}``.
The coordinate reference system is stated inside the literal: an optional absolute IRI, a space, then the WKT
(``<http://www.opengis.net/def/crs/EPSG/0/4326> POINT(-18 -76)``). Without an IRI the CRS is CRS84
(``http://www.opengis.net/def/crs/OGC/1.3/CRS84``, WGS 84 longitude-latitude). GeoSPARQL defines no separate
CRS property, so the ``geosparql:crs`` key used by Ocean InfoHub is not part of CDIF.
