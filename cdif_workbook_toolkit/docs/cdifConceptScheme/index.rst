cdifConceptScheme
=================

Definition
----------

.. bootstrap: from the IG section "Purpose and scope"; review

The \**CDIF Concept Scheme profile \*\* (``cdifConceptScheme``) describes a **SKOS concept scheme** — a controlled vocabulary of concepts used in CDIF metadata. A typical concept scheme is a community glossary or thesaurus that supplies shared definitions and terms: the concepts used to name variables, classify resources, or qualify measurements in other CDIF profiles.

**Related profile.** A *code list* is a concept scheme whose members are controlled values carrying machine notation codes (``skos:notation``). Code lists are published as the separate `profile-codelist <https://github.com/Cross-Domain-Interoperability-Framework/profile-codelist>`__ profile. Use Concept Scheme for a general vocabulary of meanings; use Codelist when each concept must carry a code.

Explanatory notes
-----------------

Conformance
~~~~~~~~~~~

.. bootstrap: from the IG section "2. Conformance"; review

A conforming concept scheme is typed as a ``skos:ConceptScheme`` and declares conformance to the Concept Scheme profile identifier:

.. code-block:: json

   {
     "@context": { "skos": "http://www.w3.org/2004/02/skos/core#" },
     "@id": "https://example.org/vocab/myscheme",
     "@type": ["skos:ConceptScheme"],
     "skos:prefLabel": {"@value": "My Vocabulary", "@language": "en"},
     "skos:definition": {"@value": "...", "@language": "en"},
     "skos:hasTopConcept": [ { "@id": "https://example.org/vocab/myscheme/top" } ]
   }

Required elements for the Concept Scheme:

-  **``@id``** — the scheme's IRI;
-  **``@type``** — must include ``skos:ConceptScheme``;
-  **``skos:prefLabel``** — preferred label (string or language-tagged value; at most one per language);
-  **``skos:definition``** — what the scheme is for;
-  **``skos:hasTopConcept``** — at least one top-level concept, defining the vocabulary's entry points.

The cdifCore properties ``schema:name``, ``schema:identifier``, ``schema:dateModified``, ``schema:url``, ``schema:subjectOf`` (the catalog record) and a licence or conditions of access are recommended: a stand-alone concept scheme should give them, and a missing one is a warning, not an error (mBB #207). A document that is also a CDIF resource composes the Concept Scheme profile with CDIF Core, which requires them. When the catalog record is given, it follows the Core pattern (group N, 16 Dec 2026): an ``@id`` (required), ``schema:additionalType`` holding ``dcat:CatalogRecord`` as an IRI reference, ``schema:about`` and ``dcterms:conformsTo``; optional description, maintainer, sdDatePublished and includedInDataCatalog.

Concepts
~~~~~~~~

.. bootstrap: from the IG section "3. Concepts"; review

Top concepts (and their narrower concepts) are ``skos:Concept`` nodes, given inline or by ``@id`` reference. Each concept carries ``skos:prefLabel`` and ``skos:definition``. Optional properties include ``skos:note``, ``skos:inScheme``, and the hierarchy relations ``skos:broader`` / ``skos:narrower`` (themselves inline concepts or ``@id`` references).

Validation
~~~~~~~~~~

.. bootstrap: from the IG section "4. Validation"; review

The validation artifacts are generated from the model (D75 (1), D80 (5), D82 (3)):

-  **JSON Schema** — ``cdifConceptScheme.schema.json`` (Draft 2020-12) checks the profile's own selection and is open: properties outside it pass. The entry point ``cdifConceptScheme.entry.schema.json`` combines it with the schemas of the profiles it builds on and is closed: a property that none of the composed profiles selects is rejected.
-  **SHACL** — the shapes graph ``<conformsTo>/shapes`` holds the profile's own shapes and rules; the entry point ``<conformsTo>/shapes/entry`` imports the graphs of the profiles it builds on and adds the closed shapes and the single-root check (D83 (8)).

A record is validated against the entry point of the profile it declares. The 1.1 validators (``cdifConceptSchemeStructuredSchema.json``, ``conceptSchemeRules.shacl`` and ``FrameAndValidate.py``) stay in the 1.1 repository; they are open-world.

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

CDIF guidelines require concept hierarchies to be expressed in both directions:

-  **``skos:narrower``** is needed because the JSON-LD tree is rooted at ``skos:hasTopConcept``. Without ``skos:narrower``, child concepts cannot be reached by traversing the JSON document from the root.

-  **``skos:broader``** is needed for upward navigation and for display trees in vocabulary browsers.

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

Unlike other CDIF profiles, the skos profile does **not** require repeatable properties to always be serialized as arrays. This recognizes standard SKOS practice that allows either a single string or an array for literal values. For example, both of these are valid:

.. code-block:: json

   "skos:prefLabel": "Material"

.. code-block:: json

   "skos:prefLabel": [
     {"@value": "Material", "@language": "en"},
     {"@value": "Matériau", "@language": "fr"}
   ]

Consumers of CDIF concept scheme documents should test whether a value is a string or an array before iterating.
