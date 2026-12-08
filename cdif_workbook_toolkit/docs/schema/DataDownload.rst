DataDownload
============

Definition
----------

.. bootstrap: from the cdifCore IG introduction; review; the class also has a Source definition

file-based access to a resource via URL; the DataDownload object provides a link to get the resource content, along with information about the serialization format and conventions used.

Properties
----------

conformsTo
~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

An identifier for a specification that the distribution conforms to. Recommended to enable machine-actionable data access. The target download might conform to more that one profile specification.

contentUrl
~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Expected to be an http uri that will directly GET the content of the resource described by this metadata record, in the format specified by the encodingFormat property, and conforming to any specifications identified in the dcterms:conformsTo property. Equivalent to dcat:accessURL.  A landing page url (dcat:landingPage) should be placed in the Dataset/schema:url property.

provider
~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

The agent responsible for acces to the described resource. Use contact for this agent to report access problems.
