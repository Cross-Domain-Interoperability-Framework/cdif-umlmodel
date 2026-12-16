Dataset
=======

Definition
----------

.. bootstrap: review R-034: the Core profile sentence moved to docs/cdifCore/Dataset.rst (D43 (8)); review

A collection of data described by a CDIF metadata record; the root class of the CDIF profiles (profileRoot, D12). CDIF adopts schema:Dataset; see the Source definition.

Properties
----------

hasPrimaryKey
~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

the value is an object reference to a cdif:PrimaryKey, or an inline cdif:PrimaryKey: an ordered set of cdi:InstanceVariables that uniquely identify a data instance (D70; rule R-DD-10). The key members are an ordered list (``{"@list": [...]}``); a member's position in the list is its position in the key (D02, D35). The cdif:Key object is a profile of the canonical DDI-CDI PrimaryKey structure matching. In the DataStructure profile, key (primary and foreign) are indexed by RepresentedVariable, not InstanceVariable.

additionalType
~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Use to assert semantics for the JSON object using concepts from other vocabularies. Type assertions here are purely for semantic information, and do not imply presence of properties assigned to a class in some other vocabulary.

conditionsOfAccess
~~~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Text statement of conditions for use and access; if an online resource documents the restrictions or a URI is used to identify the conditions, recommend using the LabeledLink option, implemented as schema:CreativeWork, to provide a label (name) and an identifier (URI or URL).

contributor
~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Other parties who played a role in production of dataset

creator
~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Author or orginator of intellectual content of dataset. Use the JSON-LD @list construct to preserve author order; when the order is unknown (a harvested record), a plain array is accepted (D85, group N). Use contributor with the Role property to specify other roles related to creation or stewardship of the resource.

dateModified
~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

ISO8601 formatted date (and optional time if relevant) when Dataset was last updated

datePublished
~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

ISO8601 formatted date (and optional time if relevant) when Dataset was made public.

description
~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Abstract describing the content, format, origin, quality or any other aspects of the resource that might be useful to future users evaluating the resource for usage.

distribution
~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

specifies how to download the data in a specific format or access via a web API. This property describes where to get the data and in what format by using the schema:DataDownload type. If user must access data through a landing page, provide link to landing page in the 'url' property for the dataset, not a distribution contentUrl.

funding
~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Acknowledgement for sources of financial or other material resources important for the creation of the described resource. Allows identification of specific funding instruments (grants, contracts, scholarships…) or institutions providing resources.

hasPart
~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

The resources that make up the package, where each is **independently retrievable at its own address**. This is the networked case the profile exists for: a package is "not so much a physical assembly as a list of needed resources and the addresses which can be used to retrieve them". Type each part for what it is — ``schema:Dataset`` for data (a ``cdif:DatasetPart``: ``@id``, name, identifier, licence or conditions of access, distribution or url, no catalog record), ``schema:CreativeWork`` for a codebook, methods document or quality report, ``schema:ImageObject`` for a browse image; ``schema:VideoObject``, ``schema:AudioObject``, ``schema:DigitalDocument``, ``schema:SoftwareSourceCode`` and ``schema:Map`` are also accepted. A part's ``@type`` must include ``schema:Dataset``, ``schema:CreativeWork`` or one of the six named subtypes; other types (a more specific schema.org type, a domain vocabulary type) may be added beside it (D87 group N item 7). A part that is not a dataset may carry a name, description, encodingFormat, url, identifier, licence, conditions of access, about, provider, dateModified and distribution, and gives a url or a distribution (R-MF-07 to R-MF-13), as in CDIF 2.0. A part may carry its own ``schema:distribution``, and may have parts of its own (``schema:hasPart`` with the same part types, at any depth; such a part is also typed ``schema:Collection``). ``schema:MediaObject`` is for an archive part (``schema:hasPart`` of a distribution) and ``schema:DataDownload`` only for a distribution; neither is a package part type. Where parts are under separ

identifier
~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

The primary identifier for the described resource; other identifiers should be listed in the sameAs field. CDIF recommends that if the identifier is a resolvable URI, use the string option; if the identifier is a string that is not a resolvable URI, use the schema:PropertyValue class to provide context for interpreting the identifier. Schema.org property, in namespace 'http://schema.org/'. **This identifier is stable across versions** — it names the dataset's intellectual intention, not the particular revision in hand; see identifier and version identify different things.

inLanguage
~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

The language of the dataset content. Use `ISO 639 code <https://www.loc.gov/standards/iso639-2/php/code_list.php>`__ for language or language:locale

keywords
~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Keywords are an array of strings, an array of schema:DefinedTerms, or some combination of these. If you have information about a controlled vocabulary from which keywords come from, use schema:DefinedTerm to descibe that keyword. This allowed variability complicates parsing the metadata record; recommend using DefinedTerm for all keywords if any of them are from a known vocabulary, otherwise an array of strings.

license
~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Legal statement of conditions for use and access; recommend using the LabeledLink option, implemented by schema:CreativeWork to provide a label (name) for the license, and an identifier. Sources of license identifiers: https://opensource.org/licenses/, https://creativecommons.org/about/cclicenses/, https://spdx.org/licenses/, http://cor.esipfed.org/ont/earthcube/swl. If only a string is provided, it should be recognizable name for the license. If resolvable URI is available, use the object reference.

name
~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

A descriptive name of a dataset (e.g., 'Snow depth in Northern Hemisphere'). The name should uniquely identify the described resource for human use, in the scope of the metadata catalog containing this metadata record. Schema.org property, in namespace 'http://schema.org/'.

provider
~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Party who maintains the distribution options for the dataset (i.e. the hosting web server). If there are multiple distributions from different providers, use the provider property on distribution/DataDownload. Contact information for the provider is important if there are malfunctions in the data access workflow.

publisher
~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Identify Party who made the dataset publicly available

publishingPrinciples
~~~~~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Policies related to maintenance, update, expected time to live, e.g. FDOF digitalObjectMutability, RDA digitalObjectPolicy, FDOF PersistencyPolicy. If an online resource documents the policies or a URI is used to identify the conditions, recommend using LabeledLink, implemented as schema:CreativeWork to provide a label (name) and an identifier (URI or URL).

relatedLink
~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

links to related resources; linkRelationship specifies how the resource is related. Use schema.org LinkRole type for values, with a linkRelationship and target that documents the url and encoding format of the linked content.

sameAs
~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Other identifiers for the dataset, as IRI references, literal strings, or structured identifiers using schema:PropertyValue.

subjectOf
~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

This property contains information about the metadata record itself, as opposed to the resource the record describes. See Uses of dcat:CatalogRecord and https://github.com/Cross-Domain-Interoperability-Framework/Discovery/issues/13 for discussion on how to make assertion about the metadata record distinct from statements about the described resource. Use the dcat:CatalogRecord as additionalType to distinguish this schema:Dataset from the schema:Dataset about a described external resource. see <https://cross-domain-interoperability-framework.github.io/cdifbook/metadata/contentmodel.html#properties-for-metadata-management>. Introduction of this is novel for schema.org implementations.

url
~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Web Location of a page describing the dataset (landing page), typically providing links or instructions to get the actual resource content; analogous to dcat:landingPage. If a direct link is available to get the data, put in distribution/DataDownload/contentUrl, that is equivalent to dcat:accessURL

variableMeasured
~~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifDataDescription IG; merge into the catalogue definition or keep as a note

The DataDescription profile add **cdi:InstanceVariable** as a type for the schema:variableMeasured property. If the DataDescription profile is composed with the Discovery profile, the schema @type will include both schema:PropertyValue and cdi:InstanceVariable.

version
~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

The version number or identifier for this dataset (text or numeric). The values should sort from oldest to newest using an alphanumeric sort on version strings. **Unlike schema:identifier, this designates one particular version** — the state that was actually used in some context, and therefore the one a reproducible result must cite; see identifier and version identify different things.
