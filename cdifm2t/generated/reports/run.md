# cdifm2t run

- tool version: 0.1.0
- specification version: 0.12
- model: tests/data/cdif-model.xmi
- model release: 1.1 (Cross-Domain Interoperability Framework)
- started: 2026-12-13 16:56:32, duration 2.8 s
- targets: scope, jsonschema, shacl, context, pydantic

## Counts

- classifiers: 226, properties: 639, rules: 90, profiles: 7
- files written: 59

## Errors

none

## Warnings

- cdifDataDescription::Dataset::ruleDD05: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifDataStructure::DimensionalDataStructure::ruleDS06: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifDataStructure::VariableDescriptorComponent::ruleDS10: graph-only (is a value of); the Pydantic models leave it to SHACL (RT-09)
- cdifCodelist::Concept::ruleCL02: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
- cdifConceptScheme::Concept::ruleCS02: graph-only (inverse path); the Pydantic models leave it to SHACL (RT-09)
