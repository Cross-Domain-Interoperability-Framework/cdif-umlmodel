cdifCore
========

Definition
----------

.. bootstrap: from the IG section "CDIF Core Classes and Properties"; review

This document includes all of the classes and properties for the CDIF Core profile implementation using the schema.org vocabulary. The Core profile provides the mandatory and optional base properties for any CDIF metadata record. The profile consists of 1) a set of classes and properties containing content that is required in every valid CDIF document instance; and 2) a set of classes and properties that are expected to be applicable to a wide variety of resources across knowledge domains. Although classes and properties in the second group are optional, this profile provides recommendations for implementation that will enable interoperability. As used here, classes are named objects with a set of named properties, each of which has an expected data type that specifies its value. Datatypes can be simple literals (number, string, boolean), references to objects that are not serialized inline, or instances of a class. Conformance to the profile entails populating all mandatory content, and using the recommended classes and properties for the optional content. The implementation target is an rdf serialization, which is an open world logical model; users are thus free to add additional properties that they find useful for dataset documentation in their community, but these can be ignored by other users without penalty.

The JSON syntax is defined by the `ECMA JSON specification <https://www.ecma-international.org/publications-and-standards/standards/ecma-404/>`__, and JSON-LD is specified in the `JSON-LD 1.1 recommendation <https://www.w3.org/TR/json-ld11/>`__ from the World Wide Web Consortium (W3C). This serialization is designed for linked data applications that will translate the JSON into a set of {subject, predicate, object} triples that can be loaded into an RDF database for processing. The JSON-LD context binds JSON keys to URIs for more precise semantics, and the use of URIs to identify entities and property values in the metadata will maximize the linkage with resources on the wider web to build an ever-expanding global knowledge graph.

Explanatory notes
-----------------

JSON-LD @type
~~~~~~~~~~~~~

.. bootstrap: from the IG section "JSON-LD @type"; review

JSON-LD every graph node has a @type property that specifies the rdf:type for the node. This type has implications for the properties expected to be found in the content of the node, and should convey the intention of the kind of thing the node is intended to represent. In the CDIF JSON-LD implementation, most of the @types are taken from the schema.org vocabulary, but there are a few exceptions for content items that do not map to the schema.org vocabulary. The @type is always serialized as an array [JSON list] to allow for extensions that add additional typing.

Object reference
~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Object reference"; review

Linked data is implemented in rdf using URIs to reference objects that might be located in other parts of a graph, or remotely and accessed online. In the JSON-LD implementation, simply using a URI string as the value of a property does not create such a link—the value is simply a string, not the object reference by the URI. An "object ref" is always a string containing the id of the referenced object. Thus

*"schema:funder": "*\ https://ror.org/021nxhr62\ *"*

Does not create a link. Object references are implemented in JSON-LD as object that have a single node identifier as it property.

*"schema:funder": { "@id": "*\ `https://ror.org/021nxhr62" <https://ror.org/021nxhr62">`__ *}*

Is the correct syntax to implemenat an object reference. Throughout this document, if 'object reference' is included as a value type for a property, be aware that instance documents might simply have this kind of object as the property value.

URI-shape values in propertyID and additionalType
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "URI-shape values in `propertyID` and `additionalType`"; review

Building on the object-reference convention above, CDIF profiles enforce a JSON-LD semantic-clarity rule for two schema.org properties whose values often name external concepts: ``schema:propertyID`` and ``schema:additionalType``. If the value's lexical form matches a URI or CURIE (``scheme:localname``, e.g. ``wd:Q3099911``, ``dcat:CatalogRecord``, ``https://orcid.org/0000-...``), it MUST be serialized as an IRI reference — ``{"@id": "..."}`` — not as a bare string literal. A URI-shape string serialized as a literal does not participate in RDF entailment as a resource reference, which defeats the interoperability the URI was intended to provide.

Free-label strings (``"temperature"``, ``"MaterialSample"``) remain valid as string values. ``schema:DefinedTerm`` objects (with or without an explicit ``@type: schema:DefinedTerm``) also satisfy the rule.

The rule is enforced by two SHACL shapes in the aggregated ``*Rules.shacl``:

-  ``cdifd:PropertyIDUriShouldBeIRIShape`` — targets objects of ``schema:propertyID``.
-  ``cdifd:AdditionalTypeUriShouldBeIRIShape`` — targets objects of ``schema:additionalType``.

Both fire at ``sh:Violation`` severity when a URI-shape string literal appears; documents that fail either shape are not conformant.

Correct:

.. code-block:: json

   "schema:additionalType": [
       { "@id": "dcat:CatalogRecord" },
       "material-sample"
   ],
   "schema:propertyID": [
       { "@id": "https://qudt.org/vocab/quantitykind/Temperature" }
   ]

Incorrect (SHACL will flag):

.. code-block:: json

   "schema:additionalType": ["dcat:CatalogRecord"],
   "schema:propertyID": ["https://qudt.org/vocab/quantitykind/Temperature"]

Repeating values
~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Repeating values"; review

Any property with a 1..\* or 0..\* cardinality has values that are always implemented as arrays. This makes client processing easier because tests for single or array values are not necessary. If a property is ‘repeatable’, then assume the implementation is an array (JSON list).

Namespace prefixes and JSON validation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Namespace prefixes and JSON validation."; review

Namespace prefixes are explicitly used in the example documents so that the JSON schema can validate instance documents. JSON Schema validates the literal JSON structure -- property names, nesting, value types. Several features of JSON-LD can cause a semantically correct document to fail JSON Schema checks. The same property can appear as "schema:name", "name", or "`http://schema.org/name" <http://schema.org/name">`__ depending on the @context. A JSON Schema that checks for "schema:name" will reject a document that uses "name", even though both mean the same thing. See `Validating CDIF Profile Metadata <https://github.com/Cross-Domain-Interoperability-Framework/validation/blob/main/docs/CDIF-profiles-metadata-validation.md>`__ for a detailed discussion of validation processes for CDIF metadata, and the use of framing to validate JSON-LD instances using different `JSON-LD forms <https://www.w3.org/TR/json-ld11/#forms-of-json-ld>`__ or custom context documents.

The JSON Schema validates **one metadata record at a time**: the document root must be a single ``schema:Dataset`` node with the mandatory properties at the top level. A multi-record bundle packaged as ``{ "@graph": [ ... ] }`` -- the natural output of many harvesters and federated catalogs -- will fail JSON Schema validation immediately, because ``@graph`` is not in the schema's property list. This is purely a packaging mismatch: the bundled records may be perfectly valid individually, and SHACL (which operates on the RDF graph rather than the JSON tree) will still pass them. Before JSON-Schema validation, extract each ``schema:Dataset`` record from the graph using JSON-LD framing. The ``FrameAndValidate.py`` script and ``cdifCore-frame.jsonld`` frame in this repository do exactly this -- framing a document against the CDIF frame and extracting the dataset node out of ``@graph`` -- and can be run with ``--validate`` to frame and JSON-Schema-validate in one step.

Use of dcat:CatalogRecord
~~~~~~~~~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Use of dcat:CatalogRecord"; review

In a harvesting/federated catalog system some metadata about the metadata is useful to keep track of where metadata came from, what format/profile it uses (harvesters need this to process), and update dates. Unambiguous expression of this information requires making statements about a metadata record distinct from the thing in the world that the metadata describes. In an RDF framework, this requires a distinct identifier for the metadata record object that will serve as the subject for these triples.

In the RDF serialization, `Schema.org <http://schema.org/>`__ metadata records are `JSON-LD node objects <https://www.w3.org/TR/json-ld/#node-objects>`__, and include an "@id" keyword with a value that identifies the node, analogous to a primary key in a relational database. This identifier can be interpreted to represent a thing in the world that the metadata record (the 'node') is about, or to represent the metadata record (a JSON object) itself.

To avoid this ambiguity, CDIF adopts the convention that the `schema.org <http://schema.org/>`__ identifier property is used to identify a thing in the world that is the subject of the JSON-LD node. The identified thing might be physical, imaginary, abstract, or a digital object. The JSON-LD @id property identifies a node in a graph, which is an abstract object. As a URI the @id URI is expected to dereference to produce a JSON-LD object containing the properties that are attached to the graph node.

Given this convention, when the metadata record is processed, the processor should use the schema:identifier as subject of triples about the subject of the metadata record to avoid ambiguity. In addition, this convention would suggest that if a schema:identifier property is present, the @id property should be interpreted to identify the JSON object that is the representation of the node in the knowledge graph. In practice JSON-LD processors use the @id as the subject of triples generated from a JSON-LD object. A 'purist' approach would require a level of indirection to assert that the @id is about the thing identified by the schema:identifier. JSON-LD processors don't do this, so standard practice is to make the @id the identifier for the described resource, requiring understanding that it identifies two things—the rdf object at that graph node, and the thing in the world described by the content of that node. This has worked for the most part because metadata providers have been quite lax in providing information about the provenance of the metadata node, and in particular the conformance criteria that were followed in generating the content of that node.

To address this issue, CDIF recommends that statements about the metadata record (the JSON object) as a distinct entity should be made using a separate identified node object. This node object is typed as a schema:Dataset, with additionalType `dcat:CatalogRecord <https://www.w3.org/TR/vocab-dcat-3/#Class:Catalog_Record>`__ recognizing that the DCAT v3 specification uses that element to address this precise issue. This node can be embedded in the Dataset metadata using the subjectOf property, and approach used in the accompanying JSON schema and examples, or implemented as a separate free standing graph node linked to the dataset object via the 'about' object reference.

.. code-block:: json

   {
     "@context": [
       "https://schema.org",
       {
         "dcterms": "http://purl.org/dc/terms/",
         "ex": "https://example.com/99152/"
       }
     ],
     "@id": "ex:URIforNode1",
     "@type": "appropriate schema.org type",
     "identifier": "ex:URIforDescribedResource",
     "name": "unique title for the resource",
     "description": "Description of the resource",
     "subjectOf": {
       "@id": "ex:URIforNode2",
       "@type": "Dataset",
       "additionalType": "dcat:CatalogRecord",
       "sdDatePublished": "2017-05-23",
       "about": { "@id": "ex:URIforNode1" },
       "description": "metadata about documentation for ex:URIforDescribedResource",
       "dcterms:conformsTo": { "@id": "https://w3id.org/cdif/core/1.1" }
     }
   }

*Example: Instance with dcat CatalogRecord content (mapped to schema.org properties)*

identifier and version identify different things
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "identifier and version identify different things"; review

``schema:identifier`` and ``schema:version`` are not two granularities of the same name. They answer different questions, and a record needs both because a consumer has both.

**``schema:identifier`` is stable across versions.** It names the *intellectual intention* of the dataset — what it is for: its subject, its content type, its data model, its format. It is what a reader cites when they mean "the Indian Ocean radiocarbon dataset", and it should keep resolving as the data is corrected, reprocessed and reissued, because none of that changes what the dataset is *for*. A citation using it stays current without being rewritten.

**``schema:version`` designates a particular version, used in a particular context.** It names the exact content that went into some analysis, and therefore bears on that analysis's conclusions. Where ``schema:identifier`` resolves to whatever is current, a version designation must stay attached to one immutable state — if the content it names can change, a result cited against it is not reproducible.

Conflating the two costs one of them:

-  Record only the stable identifier, and the work is not reproducible: the content moved underneath the citation, and a later reader cannot recover what was actually used.
-  Record only the version, and the reference rots: it points at a superseded snapshot when the reader wanted the dataset.

So a record describing a specific revision should carry **both** — ``schema:identifier`` for the thing that persists, ``schema:version`` for the state in hand — and a consumer resolving one should not assume it has the other.

Where a version needs its own *resolvable* identifier rather than a version string, give that version its own metadata record with its own ``schema:identifier``, and relate the two records with ``prov:wasDerivedFrom`` (see the Provenance profile).

CDIF does not currently define a property that marks one identifier as stable and another as version-specific, so **the distinction is carried by which property is used**, and should be stated in prose wherever a consumer might mistake one for the other.

For comparison, DataONE makes the same distinction structural: every object has an immutable per-version PID, plus a ``seriesId`` that resolves to the current head. The DOI — the identifier humans cite — is attached to the series, not to the snapshot.

Polymorphism of PropertyValue
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. bootstrap: from the IG section "Polymorphism of PropertyValue"; review

The schema.org PropertyValue type is used in several different contexts in the implementation of CDIF metadata. This is a result of how the expected values for some important properties are defined in schema.org. In the Discovery profile, PropertyValue is an allowed value type for variableMeasured and for identifier. In some more advanced profiles, PropertyValue is also an allowed value for additionalProperty.

The following table compared the properties and requirements for this schema.org type in these different contexts.

.. raw:: html

   <table>
   <colgroup>
   <col style="width: 28%" />
   <col style="width: 25%" />
   <col style="width: 12%" />
   <col style="width: 17%" />
   <col style="width: 17%" />
   </colgroup>
   <thead>
   <tr>
   <th><strong>Property</strong></th>
   <th><strong>Description</strong></th>
   <th><strong>identifier</strong></th>
   <th><strong>variableMeasured</strong></th>
   <th><strong>additionalProperty</strong></th>
   </tr>
   </thead>
   <tbody>
   <tr>
   <td><strong>@type</strong></td>
   <td>Type declaration (must contain schema:PropertyValue)</td>
   <td><strong>1..*<br />
   required</strong><br />
   contains: PropertyValue</td>
   <td><strong>1..*<br />
   required</strong><br />
   contains: PropertyValue</td>
   <td><strong>1..*<br />
   required</strong><br />
   contains: PropertyValue</td>
   </tr>
   <tr>
   <td><strong>@id</strong></td>
   <td>URI identifier for this node</td>
   <td>-</td>
   <td>0..1<br />
   string</td>
   <td>-</td>
   </tr>
   <tr>
   <td><strong>schema:name</strong></td>
   <td>Human-readable label</td>
   <td>-</td>
   <td><strong>1<br />
   required</strong><br />
   string</td>
   <td><strong>1<br />
   required</strong><br />
   string</td>
   </tr>
   <tr>
   <td><strong>schema:description</strong></td>
   <td>Textual description</td>
   <td>-</td>
   <td>0..1<br />
   string, default: "missing"</td>
   <td>-</td>
   </tr>
   <tr>
   <td><strong>schema:alternateName</strong></td>
   <td>Alternative names</td>
   <td>-</td>
   <td>0..*<br />
   array of strings</td>
   <td>-</td>
   </tr>
   <tr>
   <td><strong>schema:propertyID</strong></td>
   <td>Identifier for the property concept</td>
   <td>0..1<br />
   string<br />
   (identifier scheme name)</td>
   <td>0..*<br />
   array of: string | {@id} | DefinedTerm</td>
   <td><strong>1..*<br />
   required</strong><br />
   array of: string | {@id} | DefinedTerm;<br />
   minItems: 1</td>
   </tr>
   <tr>
   <td><strong>schema:value</strong></td>
   <td>The property value</td>
   <td>0..1<br />
   (conditional)<br />
   string;<br />
   required if no schema:url</td>
   <td>-</td>
   <td><strong>1<br />
   required</strong><br />
   string | number | boolean | object</td>
   </tr>
   <tr>
   <td><strong>schema:url</strong></td>
   <td>Web-resolvable URL</td>
   <td>0..1<br />
   (conditional)<br />
   string (uri format);<br />
   required if no schema:value</td>
   <td>0..1<br />
   string (uri) | LabeledLink</td>
   <td>-</td>
   </tr>
   <tr>
   <td><strong>schema:unitText</strong></td>
   <td>Unit of measurement as text</td>
   <td>-</td>
   <td>0..1<br />
   string</td>
   <td>0..1<br />
   string</td>
   </tr>
   <tr>
   <td><strong>schema:unitCode</strong></td>
   <td>URI or code for unit of measure</td>
   <td>-</td>
   <td>0..1<br />
   string | {@id} | DefinedTerm</td>
   <td>0..1<br />
   string | DefinedTerm</td>
   </tr>
   <tr>
   <td><strong>schema:measurementTechnique</strong></td>
   <td>How values were obtained</td>
   <td>-</td>
   <td>0..1<br />
   string | {@id} | DefinedTerm</td>
   <td>-</td>
   </tr>
   <tr>
   <td><strong>schema:minValue</strong></td>
   <td>Minimum numeric value</td>
   <td>-</td>
   <td>0..1<br />
   number</td>
   <td>-</td>
   </tr>
   <tr>
   <td><strong>schema:maxValue</strong></td>
   <td>Maximum numeric value</td>
   <td>-</td>
   <td>0..1<br />
   number</td>
   <td>-</td>
   </tr>
   </tbody>
   </table>
