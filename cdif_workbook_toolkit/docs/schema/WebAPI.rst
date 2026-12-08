WebAPI
======

Definition
----------

.. bootstrap: from the cdifCore IG introduction; review; the class also has a Source definition

Provides information to request data through a web accessible service endpoint. This implementation uses the schema.org Action to document url or url template and parameters. At this point, schema is set up for one action-- an HTTP Get that requests data. The url template parameters (in curly brackets '{}') specify query parameters to filter the source data, request particular output formats or other options offered by the interface.

Properties
----------

documentation
~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

A machine-actionable description of a service instance. Examples include OpenAPI documents, OGC Capabilities documents. Software designed to utilise a particular service type will typically include functionality to parse such a description document and engage with the service endpoint. If such a document is available for the service instance providing the resource distribution, it should be included in the distribution metadata.

potentialAction
~~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Description of the operations offered by the interface.

serviceType
~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Specify the kind of service. Ideally this should be a resolvable identifier. Currently there is no widely adopted registry for serviceType identifiers. Services might be defined at different levels of granularity, and classifications might focus on function, data formats, thematic content, security, or other aspects of the service definition. For interoperability, there must be an external arrangement between data providers and consumers on the strings that will be used to specify service types.

termsOfService
~~~~~~~~~~~~~~

Explanatory notes
^^^^^^^^^^^^^^^^^

.. bootstrap: class-specific text from the cdifCore IG; merge into the catalogue definition or keep as a note

Description of access privileges required to use the API, e.g. registration, licensing, payments. Note that access constraints applying to all distributions of the resource should be specified in the access constraints for the resource description as a whole.
