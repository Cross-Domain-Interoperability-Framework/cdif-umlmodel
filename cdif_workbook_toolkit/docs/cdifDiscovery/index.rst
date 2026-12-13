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

A resource conforms to the CDIF Discovery profile when its catalog record declares conformance to the Discovery profile identifier. The catalog record is carried on ``schema:subjectOf``: a ``schema:Dataset`` node with ``schema:additionalType`` ``dcat:CatalogRecord`` (D59 (1)) whose ``dcterms:conformsTo`` names the profile as an IRI:

.. code-block:: json

   "schema:subjectOf": {
     "@type": "schema:Dataset",
     "schema:additionalType": [ { "@id": "dcat:CatalogRecord" } ],
     "schema:about": { "@id": "ex:dataset" },
     "dcterms:conformsTo": [
       { "@id": "https://w3id.org/cdif/discovery/1.1" }
     ]
   }

Other properties added in the discovery profile are optional; conformance only requires that the constraints on the properties in the JSON schema and SHACL rules are satisfied.

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

The validation artifacts are generated from the model (D75 (1), D80 (5), D82 (3)):

-  **JSON Schema** — ``cdifDiscovery.schema.json`` (Draft 2020-12) checks the profile's own selection and is open: properties outside it pass. The entry point ``cdifDiscovery.entry.schema.json`` combines it with the schemas of the profiles it builds on and is closed: a property that none of the composed profiles selects is rejected.
-  **SHACL** — the shapes graph ``<conformsTo>/shapes`` holds the profile's own shapes and rules; the entry point ``<conformsTo>/shapes/entry`` imports the graphs of the profiles it builds on and adds the closed shapes and the single-root check (D83 (8)).

A record is validated against the entry point of the profile it declares. The 1.1 validators (``cdifDiscoveryStructuredSchema.json``, ``discoveryRules.shacl`` and ``FrameAndValidate.py``) stay in the 1.1 repository; they are open-world.

Object reference
~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Object reference"; review

Linked data is implemented in rdf using URIs to reference objects that might be located in other parts of a graph, or remotely and accessed online. In the JSON-LD implementation, simply using a URI string as the value of a property does not create such a link—the value is simply a string, not the object referenced by the URI. An "object ref" is always a string containing the id of the referenced object. Thus

*"schema:funder": "*\ https://ror.org/021nxhr62\ *"*

does not create a link. Object references are implemented in JSON-LD as objects that have a single node identifier as their property.

*"schema:funder": { "@id": "*\ `https://ror.org/021nxhr62" <https://ror.org/021nxhr62">`__ *}*

is the correct syntax to implement an object reference. Throughout this document, if 'object reference' is included as a value type for a property, be aware that instance documents might simply have this kind of object as the property value.
