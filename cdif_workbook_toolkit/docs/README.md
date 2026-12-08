# `docs/` – definitions, examples and notes (rST)

The documentation text of the model lives here, not in the workbook (D43). The generator puts it into the
ownedComment of each UML element (D26, Stage 5). Edit these files directly.

## Layout

```
docs/<xmiPrefix>/index.rst      the package (Universe vocabulary, reserved or profile package)
docs/<xmiPrefix>/<Name>.rst     one class (or catalogue class); the file name equals the class's local name
```

`<xmiPrefix>` is the package's XMI prefix (D42): `cdi`, `cdif`, `schema`, `skos`, `time`, `prov`, `dcterms`,
`geosparql`, `spdx`, `common`, `unions`, and one folder per profile (`cdifCore`, `cdifDiscovery`, `cdifManifest`,
`cdifDataDescription`, `cdifDataStructure`, `cdifConceptScheme`, `cdifCodelist`). A profile folder holds its index.rst
and class files only for profile-specific notes. Unions and enumerations get generated definitions and need no file.

## Structure of a class file

```
<Name>                          (=)  title, equals the file name
Definition                      (-)
Examples                        (-)  optional
Explanatory notes               (-)  optional
Properties                      (-)
  <property local name>         (~)  one section per property
    Definition / Examples / Explanatory notes   (^)
```

In `index.rst` the three parts may have subsections (`~`, `^`). `.. literalinclude:: path` is expanded into a code
block. Lines `.. bootstrap: …` mark text taken over automatically by the bootstrap (D43); remove the line once the
text has been reviewed.

## Check

```bash
python3 docs_tools/check_docs.py CDIF_profile_workbook.xlsx docs all          # whole model
python3 docs_tools/check_docs.py CDIF_profile_workbook.xlsx docs cdifCore     # one profile's members
```

It reports missing files, classes without a Definition and structure errors, and prints example comment bodies.
See `../docs_tools/README.md`.
