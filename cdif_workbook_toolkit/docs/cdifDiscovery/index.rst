cdifDiscovery
=============

Definition
----------

.. bootstrap: from the IG section "Purpose and scope"; review

The **CDIF Discovery profile module** (``cdifDiscovery``) defines optional properties measurement technique, spatial and temporal coverage, and quality measurements to extend the core profile with properties useful for describing a subset of resources, but are not generally applicable.

Explanatory notes
-----------------

Conformance
~~~~~~~~~~~

.. bootstrap: from the IG section "Conformance"; review

A resource conforms to the CDIF Discovery profile when its catalog record declares conformance the Discovery profile identifier. The catalog record is carried on ``schema:subjectOf`` as a ``dcat:CatalogRecord``:

.. code-block:: json

   "schema:subjectOf": {
     "@type": ["schema:CreativeWork", "dcat:CatalogRecord"],
     "dcterms:conformsTo": [
       "https://w3id.org/cdif/discovery/1.1"
     ]
   }

Other properties added in the discovery profile are optional; conformance only requires that the constraints on the properties in the JSON schema and SHACL rules are satisfied.

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

Two validators ship with this repository:

-  **JSON Schema** — ``cdifDiscoveryStructuredSchema.json`` (Draft 2020-12), generated from the source register.
-  **SHACL** — ``discoveryRules.shacl``, a self-contained shapes graph merged from every composing building block plus the profile-level shapes, usable standalone.

.. code-block:: bash

   # JSON Schema (frames first, then validates)
   python FrameAndValidate.py examples/exampleCDIFDiscovery.json --validate \
     --schema cdifDiscoveryStructuredSchema.json --frame cdifDiscovery-frame.jsonld

Validation is **open-world**: properties not described by the profile are allowed and do not cause failures. This lets domain extensions and source-specific properties coexist with the CDIF core.

Object reference
~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Object reference"; review

Linked data is implemented in rdf using URIs to reference objects that might be located in other parts of a graph, or remotely and accessed online. In the JSON-LD implementation, simply using a URI string as the value of a property does not create such a link—the value is simply a string, not the object referenced by the URI. An "object ref" is always a string containing the id of the referenced object. Thus

*"schema:funder": "*\ https://ror.org/021nxhr62\ *"*

does not create a link. Object references are implemented in JSON-LD as objects that have a single node identifier as their property.

*"schema:funder": { "@id": "*\ `https://ror.org/021nxhr62" <https://ror.org/021nxhr62">`__ *}*

is the correct syntax to implement an object reference. Throughout this document, if 'object reference' is included as a value type for a property, be aware that instance documents might simply have this kind of object as the property value.
