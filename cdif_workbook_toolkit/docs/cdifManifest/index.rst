cdifManifest
============

Definition
----------

.. bootstrap: from the IG section "CDIF Manifest Profile — Implementation Guide"; review

The **CDIF Manifest profile** (``cdifManifest``) — a simple profile to describe distributions that contain multiple files bundled in a single data download media object for distribution.

Explanatory notes
-----------------

Conformance
~~~~~~~~~~~

.. bootstrap: from the IG section "Conformance"; review

A resource conforms to the CDIF Manifest profile when its catalog record declares conformance to the profile identifier. The catalog record is carried on ``schema:subjectOf``: a ``schema:Dataset`` node with ``schema:additionalType`` ``dcat:CatalogRecord`` (D59 (1)) whose ``dcterms:conformsTo`` names the profile as an IRI:

.. code-block:: json

   "schema:subjectOf": {
     "@type": "schema:Dataset",
     "schema:additionalType": [ { "@id": "dcat:CatalogRecord" } ],
     "schema:about": { "@id": "ex:dataset" },
     "dcterms:conformsTo": [
       { "@id": "https://w3id.org/cdif/manifest/1.1" }
     ]
   }

Other properties added in this profile are optional; conformance requires only that the constraints in the JSON Schema and SHACL rules are satisfied.

An archive part (``schema:MediaObject``) that is a delimited or fixed-width text file may also be typed ``cdi:TabularTextDataSet`` and carry its layout properties (delimiter, header, quoting, skips and so on); it is then either delimited or fixed width, not both (rule R-MF-03, as R-DD-14). Per-field physical mappings on an archive part are not selected (group N, 16 Dec 2026).

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

The validation artifacts are generated from the model (D75 (1), D80 (5), D82 (3)):

-  **JSON Schema** — ``cdifManifest.schema.json`` (Draft 2020-12) checks the profile's own selection and is open: properties outside it pass. The entry point ``cdifManifest.entry.schema.json`` combines it with the schemas of the profiles it builds on and is closed: a property that none of the composed profiles selects is rejected.
-  **SHACL** — the shapes graph ``<conformsTo>/shapes`` holds the profile's own shapes and rules; the entry point ``<conformsTo>/shapes/entry`` imports the graphs of the profiles it builds on and adds the closed shapes and the single-root check (D83 (8)).

A record is validated against the entry point of the profile it declares. The 1.1 validators (``cdifManifestStructuredSchema.json``, ``manifestRules.shacl`` and ``FrameAndValidate.py``) stay in the 1.1 repository; they are open-world.
