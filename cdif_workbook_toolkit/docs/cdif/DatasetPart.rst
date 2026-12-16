DatasetPart
===========

Definition
----------

A dataset that is one part of a package (``schema:hasPart`` of a Manifest dataset), independently retrievable at its
own address. It is typed ``schema:Dataset`` and needs an ``@id``, a name, an identifier, a licence or conditions of
access (R-MF-05), and a distribution or a landing page url (R-MF-04, R-MF-06). Unlike the dataset a CDIF document
describes, it carries no catalog record (``schema:subjectOf``). The description of a part inside another
dataset may be lighter: the package's own description and catalog record supply the context. A part
may have parts of its own (``schema:hasPart``, at any depth; it is then also typed ``schema:Collection``). A part
described in a document of its own is given as a reference (``@id`` only). As in CDIF 2.0 (D87 group N item 7).
