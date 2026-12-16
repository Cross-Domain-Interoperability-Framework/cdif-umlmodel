# Divergence from the previous run (REP-06)

Previous output: `generated/` as committed before this run (model release CDIF 2.0, groups A-N with D89, 16 Dec 2026)

## JS-01 to JS-09: JSON Schema profile schemas

- changed `cdifManifest.schema.json`
  - changed /$defs/cdif.DatasetPart/allOf
  - changed /$defs/cdif.DatasetPart/description
  - changed /$defs/schema.AudioObject/allOf
  - changed /$defs/schema.CreativeWork/allOf
  - changed /$defs/schema.Dataset/allOf
  - changed /$defs/schema.DigitalDocument/allOf
  - changed /$defs/schema.ImageObject/allOf
  - changed /$defs/schema.Map/allOf
  - changed /$defs/schema.SoftwareSourceCode/allOf
  - changed /$defs/schema.VideoObject/allOf

## PY-01 to PY-19: Pydantic modules

- changed `cdif_models/cdifManifest.py`
  - 0 lines removed, 67 added

## RM-10: scope manifests

- changed `scope/cdifManifest.scope.json`
  - changed /rules

## SH-01 to SH-09: SHACL profile shapes

- changed `cdifManifest.shacl.ttl`
  - changed https://w3id.org/cdif/manifest/2.0/shapes#cdif_DatasetPart-target: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#ruleMF04: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#ruleMF05: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#ruleMF06: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#ruleMF14: 1 statements removed, 1 added
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF16
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF17
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF18
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF19
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF20
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF21
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF22
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF23
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF24
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_Dataset: 1 statements removed, 1 added
