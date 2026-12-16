cdifCodelist
============

Definition
----------

.. bootstrap: from the IG section "Introduction"; review

This document describes all classes and properties for the CDIF Codelist profile, which defines how classification schemes used to populate data values are represented as SKOS ConceptSchemes in JSON-LD. The profile composes the base SKOS ConceptScheme and Concept building blocks with CDIF-specific constraints: CDIF core metadata properties for the schema, notation (code) values and labels for all concepts. If the terme in the codelist are hierarchical, both broader and narrower relations must be asserted.

The implementation uses the `SKOS (Simple Knowledge Organization System) <https://www.w3.org/TR/skos-reference/>`__ vocabulary with JSON-LD serialization. This profile aligns with the approach described in `'Modelling of Eurostat's Statistical Classifications in ShowVoc' <https://cros.ec.europa.eu/book-page/modeling-eurostats-statistical-classifications-showvoc>`__.

Explanatory notes
-----------------

Object Reference
~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Object Reference"; review

-  A reference to another node by its ``@id``, used for linking to concepts or schemes defined elsewhere in the graph or externally.

.. code-block:: json

   {"@id": "https://w3id.org/isample/vocabulary/sampledfeature/anysampledfeature"}

PropertyValue (for schema:identifier)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

-  When the identifier is not a simple resolvable URI, use ``schema:PropertyValue``:

.. code-block:: json

   {
     "@type": ["schema:PropertyValue"],
     "schema:propertyID": "https://registry.identifiers.org/registry/doi",
     "schema:value": "10.5683/SP2/TTJNIU",
     "schema:url": "https://doi.org/10.5683/SP2/TTJNIU"
   }

Bidirectional Hierarchy
~~~~~~~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Bidirectional Hierarchy"; review

CDIF codelists require concept hierarchies to be expressed in both directions:

-  **``skos:narrower``** is needed because the JSON-LD tree is rooted at ``skos:hasTopConcept``. Without ``skos:narrower``, child concepts cannot be reached by traversing the JSON document from the root.

-  **``skos:broader``** is needed for upward navigation and for display trees in vocabulary browsers and classification tools.

Any concept that appears as a value of ``skos:narrower`` **must** also declare ``skos:broader`` pointing back to its parent. Top concepts (those in ``skos:hasTopConcept``) should **not** have ``skos:broader`` within the scheme.

.. code-block:: json

   {
     "@id": "sf:anysampledfeature",
     "@type": ["skos:Concept"],
     "skos:prefLabel": "Any sampled feature",
     "skos:definition": "Top concept",
     "skos:inScheme": {"@id": "sf:sampledfeaturevocabulary"},
     "skos:narrower": [
       {
         "@id": "sf:earthmaterial",
         "@type": ["skos:Concept"],
         "skos:prefLabel": "Natural Solid Material",
         "skos:definition": "A naturally occurring solid material.",
         "skos:inScheme": {"@id": "sf:sampledfeaturevocabulary"},
         "skos:broader": [{"@id": "sf:anysampledfeature"}]
       }
     ]
   }

Array Convention
~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Array Convention"; review

Unlike other CDIF profiles, the Codelist profile does **not** require repeatable properties to always be serialized as arrays. This recognizes standard SKOS practice that allows either a single string or an array for literal values. For example, both of these are valid:

.. code-block:: json

   "skos:prefLabel": "Material"

.. code-block:: json

   "skos:prefLabel": [
     {"@value": "Material", "@language": "en"},
     {"@value": "Matériau", "@language": "fr"}
   ]

Consumers of CDIF codelist documents should test whether a value is a string or an array before iterating.

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "Validation"; review

-  **JSON Schema** validates structure: codelist required properties (``@id``, ``skos:prefLabel``, ``skos:hasTopConcept``; since mBB #207 the cdifCore properties ``schema:name``, ``schema:identifier``, ``schema:dateModified``, ``schema:url``, ``schema:subjectOf`` and a licence or conditions of access are recommended, with a warning when absent; a catalog record, when given, follows the Core pattern: ``@id``, ``schema:additionalType`` ``dcat:CatalogRecord``, ``schema:about``, ``dcterms:conformsTo``), concept requirements (``@id``, ``skos:notation``, ``skos:prefLabel``), and bidirectional hierarchy (inline narrower concepts must have ``skos:broader``)
-  **SHACL** validates RDF constraints: ``sh:uniqueLang`` on ``skos:prefLabel``, ``sh:class skos:ConceptScheme`` on ``skos:inScheme``, ``sh:class skos:Concept`` on ``skos:broader``, and the ``narrowerImpliesBroaderShape`` SPARQL-targeted rule
