MediaObject
===========

Properties
----------

about
~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

For metadata sidecar files, references the data file this metadata describes. type: array of object reference to the @id of the data file described by this sidecar.

description
~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

Description of the file content. Type: string

encodingFormat
~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

Type(s) of the media object. type: array of string. MIME type is expected, other classifiers  may be included

name
~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

(Required) locator for the mediaObject within the package. If Some package components are remote (external to the package) this must be a resolvable locator (e.g. http URI). Type: string

size
~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

File size as a schema:QuantitativeValue value, with a numeric value and unit of measure: type: schema:QuantitativeValue.

checksum
~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifManifest IG; merge into the catalogue definition or keep as a note

checksum object contains string value calculated algorithmically from the mediaObject content to allow determination if the object has been corrupted. type: spdx:Checksum object.
