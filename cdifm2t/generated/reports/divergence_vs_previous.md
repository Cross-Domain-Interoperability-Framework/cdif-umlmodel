# Divergence from the previous run (REP-06)

Previous output: `generated/` as committed before this run (model release CDIF 2.0, groups A-L, 15 Dec 2026)

## JS-01 to JS-09: JSON Schema profile schemas

- changed `cdifCodelist.schema.json`
  - changed /$defs/skos.ConceptScheme/allOf
  - changed /$defs/skos.ConceptScheme/description
  - added /$defs/skos.ConceptScheme/properties/schema:name
  - changed /$defs/skos.ConceptScheme/properties/schema:subjectOf/description
  - changed /$defs/skos.ConceptScheme/required
- changed `cdifConceptScheme.schema.json`
  - changed /$defs/skos.ConceptScheme/allOf
  - changed /$defs/skos.ConceptScheme/description
  - added /$defs/skos.ConceptScheme/properties/schema:name
  - changed /$defs/skos.ConceptScheme/properties/schema:subjectOf/description
  - changed /$defs/skos.ConceptScheme/required
- changed `cdifCore.schema.json`
  - changed /$defs/cdif.LinkEntryPoint/allOf
  - changed /$defs/cdif.LinkEntryPoint/description
  - changed /$defs/cdif.LinkEntryPoint/required
- changed `cdifDataDescription.schema.json`
  - changed /$defs/cdif.LinkEntryPoint/description
- changed `cdifDataStructure.schema.json`
  - changed /$defs/cdif.LinkEntryPoint/description
- changed `cdifDiscovery.schema.json`
  - changed /$defs/cdif.LinkEntryPoint/description
- changed `cdifManifest.schema.json`
  - changed /$defs/cdif.LinkEntryPoint/description

## JS-10: JSON Schema entry points

- changed `cdifCodelist.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name
- changed `cdifConceptScheme.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name
- changed `cdifCore.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name
- changed `cdifDataDescription.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name
- changed `cdifDataStructure.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name
- changed `cdifDiscovery.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name
- changed `cdifManifest.entry.schema.json`
  - added /$defs/closed-skos.ConceptScheme/properties/schema:name

## PY-01 to PY-19: Pydantic modules

- changed `cdif_models/cdifCodelist.py`
  - 5 lines removed, 42 added
- changed `cdif_models/cdifConceptScheme.py`
  - 5 lines removed, 42 added
- changed `cdif_models/cdifCore.py`
  - 1 lines removed, 11 added
- changed `cdif_models/cdifDataDescription.py`
  - 0 lines removed, 3 added
- changed `cdif_models/cdifDataStructure.py`
  - 0 lines removed, 3 added
- changed `cdif_models/cdifDiscovery.py`
  - 0 lines removed, 3 added
- changed `cdif_models/cdifManifest.py`
  - 0 lines removed, 3 added

## RM-10: scope manifests

- changed `scope/cdifCodelist.scope.json`
  - changed /classes/skos.ConceptScheme/properties
  - removed /profileClasses/skos.ConceptScheme
  - changed /rules
- changed `scope/cdifConceptScheme.scope.json`
  - changed /classes/skos.ConceptScheme/properties
  - changed /rules
- changed `scope/cdifCore.scope.json`
  - changed /classes/cdif.LinkEntryPoint/properties
  - changed /rules

## SH-01 to SH-09: SHACL profile shapes

- changed `cdifCodelist.shacl.ttl`
  - added https://w3id.org/cdif/codelist/2.0/shapes#recCLConceptSchemeDateModified
  - added https://w3id.org/cdif/codelist/2.0/shapes#recCLConceptSchemeIdentifier
  - added https://w3id.org/cdif/codelist/2.0/shapes#recCLConceptSchemeName
  - added https://w3id.org/cdif/codelist/2.0/shapes#recCLConceptSchemeSubjectOf
  - added https://w3id.org/cdif/codelist/2.0/shapes#recCLConceptSchemeUrl
  - changed https://w3id.org/cdif/codelist/2.0/shapes#ruleCL01: 2 statements removed, 2 added
  - changed https://w3id.org/cdif/codelist/2.0/shapes#skos_ConceptScheme: 3 statements removed, 4 added
- changed `cdifConceptScheme.shacl.ttl`
  - added https://w3id.org/cdif/conceptscheme/2.0/shapes#recCSConceptSchemeDateModified
  - added https://w3id.org/cdif/conceptscheme/2.0/shapes#recCSConceptSchemeIdentifier
  - added https://w3id.org/cdif/conceptscheme/2.0/shapes#recCSConceptSchemeName
  - added https://w3id.org/cdif/conceptscheme/2.0/shapes#recCSConceptSchemeSubjectOf
  - added https://w3id.org/cdif/conceptscheme/2.0/shapes#recCSConceptSchemeUrl
  - changed https://w3id.org/cdif/conceptscheme/2.0/shapes#ruleCS01: 2 statements removed, 2 added
  - changed https://w3id.org/cdif/conceptscheme/2.0/shapes#skos_ConceptScheme: 3 statements removed, 4 added
- changed `cdifCore.shacl.ttl`
  - changed https://w3id.org/cdif/core/2.0/shapes#cdif_LinkEntryPoint: 2 statements removed, 2 added
  - added https://w3id.org/cdif/core/2.0/shapes#ruleCORE16
- changed `cdifDataDescription.shacl.ttl`
  - changed https://w3id.org/cdif/data_description/2.0/shapes#cdif_LinkEntryPoint: 1 statements removed, 1 added
- changed `cdifDataStructure.shacl.ttl`
  - changed https://w3id.org/cdif/data_structure/2.0/shapes#cdif_LinkEntryPoint: 1 statements removed, 1 added
- changed `cdifDiscovery.shacl.ttl`
  - changed https://w3id.org/cdif/discovery/2.0/shapes#cdif_LinkEntryPoint: 1 statements removed, 1 added
- changed `cdifManifest.shacl.ttl`
  - changed https://w3id.org/cdif/manifest/2.0/shapes#cdif_LinkEntryPoint: 1 statements removed, 1 added

## SH-10: SHACL entry graphs

- changed `cdifCodelist.entry.shacl.ttl`
  - changed https://w3id.org/cdif/codelist/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
- changed `cdifConceptScheme.entry.shacl.ttl`
  - changed https://w3id.org/cdif/conceptscheme/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
- changed `cdifCore.entry.shacl.ttl`
  - changed https://w3id.org/cdif/core/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
- changed `cdifDataDescription.entry.shacl.ttl`
  - changed https://w3id.org/cdif/data_description/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
- changed `cdifDataStructure.entry.shacl.ttl`
  - changed https://w3id.org/cdif/data_structure/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
- changed `cdifDiscovery.entry.shacl.ttl`
  - changed https://w3id.org/cdif/discovery/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
- changed `cdifManifest.entry.shacl.ttl`
  - changed https://w3id.org/cdif/manifest/2.0/shapes/entry#closed-skos_ConceptScheme: 0 statements removed, 1 added
