cdifDataStructure
=================

Definition
----------

.. bootstrap: from the IG introduction; review

The **CDIF Data Structure profile** (``cdifDataStructure``) documents the *organization of values inside a dataset* — how variables play roles in a data structure (dimension, measure, identifier, attribute), how the variables are keyed (primary and foreign keys), and which physical data layout is in use (wide, long, dimensional). It builds on the CDIF Data Description profile (which describes the variables themselves) and adds the structural relationships among them. The intention is to represent a data structure as a reusable object that can be referenced from multiple dataset descriptions.

This profile is combined with core, discovery and data description in this document specification:

-  **doc-discoverydatadescriptionstructure** — core + discovery + data description + data structure.

This guide documents the profile's added constraints; consult that repository for end-to-end examples.

Explanatory notes
-----------------

Purpose and scope
~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "1. Purpose and scope"; review

A CDIF Data Description record (the parent profile) describes *what variables* a dataset measures and *how they map to physical positions in the file*. The Data Structure profile adds another layer: *what roles those variables play in the structure of the dataset and how records are keyed*. A schema:DataDownload distribution gains a ``cdif:isStructuredBy`` link that points to one of three concrete structure types — ``cdi:WideDataStructure``, ``cdi:LongDataStructure``, or ``cdi:DimensionalDataStructure`` — each of which lists data-structure components (identifier, measure, attribute, dimension, variable-descriptor, variable-value). Components are typed by their role and bind to a ``cdi:RepresentedVariable`` (a logical variable, independent of physical layout). Primary and foreign keys reference ordered sets of represented variables.

Conformance
~~~~~~~~~~~

.. bootstrap: from the IG section "2. Conformance"; review

An instance document that includes this profile must declare conformance in its catalog record (a ``schema:Dataset`` node with ``schema:additionalType`` ``dcat:CatalogRecord``, D59 (1)), with the profile as an IRI:

.. code-block:: json

   "schema:subjectOf": {
     "@type": "schema:Dataset",
     "schema:additionalType": [ { "@id": "dcat:CatalogRecord" } ],
     "schema:about": { "@id": "ex:dataset" },
     "dcterms:conformsTo": [
       { "@id": "https://w3id.org/cdif/data_structure/1.1" }
     ]
   }

and must include at least one ``schema:distribution`` of type ``schema:DataDownload`` whose ``cdif:isStructuredBy`` references a concrete ``cdi:DataStructure``. The structure is typed with its layout (``cdi:WideDataStructure``, ``cdi:LongDataStructure`` or ``cdi:DimensionalDataStructure``), not with the abstract ``cdi:DataStructure`` (rule R-DS-14, as CDIF 2.0).

Other properties in this profile are optional; conformance requires that the record satisfies the entry point of the profile (see Validation).

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

The validation artifacts are generated from the model (D75 (1), D80 (5), D82 (3)):

-  **JSON Schema** — ``cdifDataStructure.schema.json`` (Draft 2020-12) checks the profile's own selection and is open: properties outside it pass. The entry point ``cdifDataStructure.entry.schema.json`` combines it with the schemas of the profiles it builds on and is closed: a property that none of the composed profiles selects is rejected.
-  **SHACL** — the shapes graph ``<conformsTo>/shapes`` holds the profile's own shapes and rules; the entry point ``<conformsTo>/shapes/entry`` imports the graphs of the profiles it builds on and adds the closed shapes and the single-root check (D83 (8)).

A record is validated against the entry point of the profile it declares. The 1.1 validators (``cdifDataStructureStructuredSchema.json``, ``dataStructureRules.shacl`` and ``FrameAndValidate.py``) stay in the 1.1 repository; they are open-world.
