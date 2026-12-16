# cdifm2t run

- tool version: 0.1.0
- specification version: 0.13
- model: tests/data/cdif-model.xmi
- model release: 2.0 (Cross-Domain Interoperability Framework)
- started: 2026-12-16 10:39:28, duration 7.1 s
- targets: scope, jsonschema, shacl, context, pydantic

## Counts

- classifiers: 241, properties: 724, rules: 119, profiles: 7
- files written: 59

## Errors

none

## Warnings

- cdifCore::DataDownload::ruleCORE15: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
- cdifDataDescription::Dataset::ruleDD05: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifDataStructure::DimensionalDataStructure::ruleDS06: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifDataStructure::VariableDescriptorComponent::ruleDS10: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifCodelist::Concept::ruleCL02: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
- cdifConceptScheme::Concept::ruleCS02: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
