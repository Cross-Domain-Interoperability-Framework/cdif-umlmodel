SkosProperties
==============

Properties
----------

altLabel
~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Alternative labels.

broader
~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Broader (parent) concepts. Any concept that is the target of ``skos:narrower`` on another concept must declare ``skos:broader`` pointing back. See Bidirectional hierarchy below. Each item is ``{"@id": "parent-concept-uri"}``.

changeNote
~~~~~~~~~~

Definition
^^^^^^^^^^

.. review 2 (F14): D25; SKOS Reference, section 7

A note about a modification to a concept.

definition
~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Formal definition of this concept.

editorialNote
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. review 2 (F14): D25; SKOS Reference, section 7

A note for an editor, translator or maintainer of the vocabulary.

hasTopConcept
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:ConceptScheme); review

Top-level concepts that have no ``skos:broader`` within this scheme. The JSON-LD hierarchy is rooted here — all child concepts are reached by traversing ``skos:narrower`` from these top concepts.

historyNote
~~~~~~~~~~~

Definition
^^^^^^^^^^

.. review 2 (F14): D25; SKOS Reference, section 7

A note about the past state, use or meaning of a concept.

inScheme
~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

The concept scheme(s) this concept belongs to. Each must be ``{"@id": "scheme-uri"}``.

narrower
~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Narrower (child) concepts. If present, each inline child concept must have ``skos:broader`` pointing back to this concept. Items can be full inline concept objects (for building the JSON tree) or ``{"@id": "child-uri"}`` references.

notation
~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Classification codes. Should be unique within the scheme.

note
~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

General note.

prefLabel
~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Preferred label. At most one per language (enforced by SHACL ``sh:uniqueLang``).

scopeNote
~~~~~~~~~

Definition
^^^^^^^^^^

.. review 2 (F14): D25; SKOS Reference, section 7

A note that helps to clarify the meaning or the use of a concept.

topConceptOf
~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifCodelist IG (skos:Concept); review

Scheme(s) for which this is a top concept.
