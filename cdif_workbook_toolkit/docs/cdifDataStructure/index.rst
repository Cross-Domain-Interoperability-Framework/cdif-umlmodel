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

An instance document that includes this profile must declare conformance:

.. code-block:: json

   "schema:subjectOf": {
     "@type": ["schema:CreativeWork"], "schema:additionalType": ["dcat:CatalogRecord"],
     "dcterms:conformsTo": [
       "https://w3id.org/cdif/data_structure/1.1"
     ]
   }

and must include at least one ``schema:distribution`` of type ``schema:DataDownload`` whose ``cdif:isStructuredBy`` references a concrete ``cdi:DataStructure``.

Other properties in this profile are optional; conformance requires only that the constraints expressed in ``cdifDataStructureStructuredSchema.json`` and ``dataStructureRules.shacl`` are satisfied. The schema is open-world: properties not described by the profile are allowed.

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

Two validators ship with this repository:

-  **JSON Schema** — ``cdifDataStructureStructuredSchema.json`` (Draft 2020-12), generated from the source register.
-  **SHACL** — ``dataStructureRules.shacl``, a self-contained shapes graph merged from every composing building block plus the profile-level shapes.

.. code:: bash

   python FrameAndValidate.py examples/<file>.json --validate \
     --schema cdifDataStructureStructuredSchema.json \
     --frame CDIFDataStructure-frame.jsonld

Validation is **open-world**: properties not described by the profile are allowed.
