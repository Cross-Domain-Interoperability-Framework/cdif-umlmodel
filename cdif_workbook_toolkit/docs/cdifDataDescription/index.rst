cdifDataDescription
===================

Definition
----------

.. bootstrap: from the IG section "1. Purpose and scope"; review

The **CDIF Data Description profile** (``cdifDataDescription``) documents the *internal structure of a dataset's values* so that the data can be understood and integrated, not merely discovered. It builds on the CDIF discovery foundation and adds constraints that describe the variables a dataset measures, how those variables map to the physical file, the dataset's keys, and summary statistics.

This profile is combined with core, discovery and data description profiles in these document specifications:

-  **doc-discoverydatadescription** — core + discovery + data description.
-  **doc-discoverydatadescriptionstructure** — core + discovery + data description + data-structure (keys, components, foreign keys).

This guide documents the profiles's added constraints; consult those repositories for end-to-end examples.

Explanatory notes
-----------------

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
       { "@id": "https://w3id.org/cdif/data_description/1.1" }
     ]
   }

and must include descriptions of variables using cdif:InstanceVariable.

See also `graphical presentation of Data Description Profile <https://cross-domain-interoperability-framework.github.io/metadataBuildingBlocks/cdif-uml-model/CDIFDataDescription/index.html>`__

cdif:Codelist
~~~~~~~~~~~~~

.. bootstrap: from the IG section "cdif:Codelist"; review

See `cdifCodelistProfile <https://github.com/Cross-Domain-Interoperability-Framework/profile-codelist/blob/main/CDIFCodelistImplementationGuide.md>`__. A controlled-vocabulary codelist implemented as a skos:ConceptScheme constrained for CDIF use. The scheme must have a resolvable @id and identify its top concepts via skos:hasTopConcept; each concept (CdifCodelistConcept) must have a resolvable @id, skos:inScheme, skos:prefLabel, and skos:notation. Hierarchical concepts must declare both skos:narrower (for JSON tree traversal) and skos:broader (for upward navigation) where hierarchy exists.

cdifConceptOrTerm
~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "cdifConceptOrTerm"; review

a data type that can be an object reference, a schema:DefinedTerm, or a skos:Concept as defined in the cdif ConceptScheme profile.

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

The validation artifacts are generated from the model (D75 (1), D80 (5), D82 (3)):

-  **JSON Schema** — ``cdifDataDescription.schema.json`` (Draft 2020-12) checks the profile's own selection and is open: properties outside it pass. The entry point ``cdifDataDescription.entry.schema.json`` combines it with the schemas of the profiles it builds on and is closed: a property that none of the composed profiles selects is rejected.
-  **SHACL** — the shapes graph ``<conformsTo>/shapes`` holds the profile's own shapes and rules; the entry point ``<conformsTo>/shapes/entry`` imports the graphs of the profiles it builds on and adds the closed shapes and the single-root check (D83 (8)).

A record is validated against the entry point of the profile it declares. The 1.1 validators (``cdifDataDescriptionStructuredSchema.json``, ``dataDescriptionRules.shacl`` and ``FrameAndValidate.py``) stay in the 1.1 repository; they are open-world.
