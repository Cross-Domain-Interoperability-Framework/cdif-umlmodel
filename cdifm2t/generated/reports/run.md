# cdifm2t run

- tool version: 0.1.0
- specification version: 0.14
- model: tests/data/cdif-model.xmi
- model release: 2.0 (Cross-Domain Interoperability Framework)
- started: 2026-12-16 11:39:21, duration 10.5 s
- targets: scope, jsonschema, shacl, context, pydantic

## Counts

- classifiers: 242, properties: 743, rules: 122, profiles: 7
- files written: 66

## Errors

none

## Warnings

- cdifCore::DataDownload::ruleCORE15: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
- cdifDataDescription::Dataset::ruleDD05: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifDataStructure::DimensionalDataStructure::ruleDS06: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifDataStructure::VariableDescriptorComponent::ruleDS10: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifCodelist::Concept::ruleCL02: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
- cdifConceptScheme::Concept::ruleCS02: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
