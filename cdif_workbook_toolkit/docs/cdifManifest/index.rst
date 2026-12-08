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

A resource conforms to the CDIF Manifest profile when its catalog record declares conformance to the profile identifier. The catalog record is carried on ``schema:subjectOf`` as a ``dcat:CatalogRecord``:

.. code-block:: json

   "schema:subjectOf": {
     "@type": ["schema:CreativeWork", "dcat:CatalogRecord"],
     "dcterms:conformsTo": [
       "https://w3id.org/cdif/manifest/1.1"
     ]
   }

Other properties added in this profile are optional; conformance requires only that the constraints in the JSON Schema and SHACL rules are satisfied.

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

Two validators ship with this repository:

-  **JSON Schema** — ``cdifManifestStructuredSchema.json`` (Draft 2020-12), generated from the source register.
-  **SHACL** — ``manifestRules.shacl``, a self-contained shapes graph merged from every composing building block plus the profile-level shapes.

.. code-block:: bash

   python FrameAndValidate.py examples/<file>.json --validate \
     --schema cdifManifestStructuredSchema.json --frame <frame.jsonld>

Validation is **open-world**: properties not described by the profile are allowed.
