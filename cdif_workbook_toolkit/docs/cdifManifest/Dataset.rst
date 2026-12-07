Dataset
=======

Explanatory notes
-----------------

.. bootstrap: from the cdifManifest IG introduction; profile-specific; review

Profile module for packages: the resources that make up a dataset and where to retrieve each of them. Marks the catalog record as conformant to the CDIF manifest spec (https://w3id.org/cdif/manifest/1.1) and declares ``schema:hasPart`` in the two places a package needs it — on the ``schema:Dataset``, for parts that are independently accessible at their own addresses, and on a ``schema:distribution`` item, for component files inside an archive (ZIP, etc.) that have no address of their own. The base schema:distribution anyOf [DataDownload, WebAPI] contributed by cdifCore is preserved — this BB only adds property constraints, no new anyOf branch. (Merged from the previous cdifProfile/cdifArchive BB, which held only the $defs for ArchivePart; everything now lives here.)

Properties
----------

distribution
~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: profile-specific text from the cdifManifest IG; review

A bundle distribution is marked **positively**, by including ``schema:Collection`` in its ``@type`` alongside ``schema:DataDownload``. When that marker is present the distribution MUST carry ``schema:hasPart`` enumerating the member files, each a ``schema:MediaObject``. The archive's media type goes in ``schema:encodingFormat`` and is *not* the trigger — an earlier version keyed off ``application/zip``, which meant the rule silently failed to apply to tar, 7z, or any other bundle format.

subjectOf
~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: profile-specific text from the cdifManifest IG; review

(required) conformance statement in the subjectOf/dcat:catalogRecord must include "dcterms:conformsTo" includes    "https://w3id.org/cdif/manifest/1.1"
