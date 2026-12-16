# Divergence from the previous run (REP-06)

Previous output: `generated/` as committed before this run (model release CDIF 2.0, groups A-N with item 7 (e), 16 Dec 2026)

## JS-01 to JS-09: JSON Schema profile schemas

- changed `cdifManifest.schema.json`
  - changed /$defs/cdif.DatasetPart/description

## PY-01 to PY-19: Pydantic modules

- changed `cdif_models/cdifManifest.py`
  - 0 lines removed, 1 added

## RM-10: scope manifests

- changed `scope/cdifManifest.scope.json`
  - changed /rules

## SH-01 to SH-09: SHACL profile shapes

- changed `cdifCodelist.shacl.ttl`
  - changed https://w3id.org/cdif/codelist/2.0/shapes#skos_Concept: 3 statements removed, 3 added
- changed `cdifConceptScheme.shacl.ttl`
  - changed https://w3id.org/cdif/conceptscheme/2.0/shapes#skos_Concept: 3 statements removed, 3 added
- changed `cdifCore.shacl.ttl`
  - changed https://w3id.org/cdif/core/2.0/shapes#cdif_DatasetPart: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#recCOREDatasetCreator: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#recCOREDatasetDescription: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#recCOREDatasetKeywords: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#ruleCORE01: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#ruleCORE02: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#ruleCORE08: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#ruleCORE09: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#ruleCORE10c: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#ruleCORE14: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_AudioObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_CreativeWork: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_Dataset-target: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_DigitalDocument: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_ImageObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_Map: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_SoftwareSourceCode: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/core/2.0/shapes#schema_VideoObject: 1 statements removed, 0 added
- changed `cdifDataDescription.shacl.ttl`
  - changed https://w3id.org/cdif/data_description/2.0/shapes#cdif_DatasetPart: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#ruleDD01: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#ruleDD05: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#ruleDD08: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#ruleDD10: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#ruleDDConformance: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_AudioObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_CreativeWork: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_Dataset-target: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_DigitalDocument: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_ImageObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_Map: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_SoftwareSourceCode: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes#schema_VideoObject: 1 statements removed, 0 added
- changed `cdifDataStructure.shacl.ttl`
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#cdi_AttributeComponent: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#cdif_DatasetPart: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#ruleDS01: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#ruleDSConformance: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_AudioObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_CreativeWork: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_Dataset-target: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_DigitalDocument: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_ImageObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_Map: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_SoftwareSourceCode: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#schema_VideoObject: 1 statements removed, 0 added
- changed `cdifDiscovery.shacl.ttl`
  - changed https://w3id.org/cdif/discovery/2.0/shapes#cdif_DatasetPart: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#ruleDISCConformance: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_AudioObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_CreativeWork: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_Dataset-target: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_DigitalDocument: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_ImageObject: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_Map: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_SoftwareSourceCode: 1 statements removed, 0 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes#schema_VideoObject: 1 statements removed, 0 added
- changed `cdifManifest.shacl.ttl`
  - changed https://w3id.org/cdif/manifest/2.0/shapes#cdif_DatasetPart: 1 statements removed, 1 added
  - added https://w3id.org/cdif/manifest/2.0/shapes#cdif_DatasetPart-target
  - changed https://w3id.org/cdif/manifest/2.0/shapes#recMFDatasetDistribution: 1 statements removed, 1 added
  - added https://w3id.org/cdif/manifest/2.0/shapes#ruleMF14
  - changed https://w3id.org/cdif/manifest/2.0/shapes#ruleMFConformance: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_AudioObject: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_CreativeWork: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_Dataset-target: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_DigitalDocument: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_ImageObject: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_Map: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_SoftwareSourceCode: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes#schema_VideoObject: 1 statements removed, 1 added

## SH-10: SHACL entry graphs

- changed `cdifDataStructure.entry.shacl.ttl`
  - changed https://w3id.org/cdif/data_structure/2.0/shapes/entry#ruleDD09: 1 statements removed, 1 added
