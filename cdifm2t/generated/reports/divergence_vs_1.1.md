# Divergence from CDIF 1.1 (REP-05, CMP-01 to CMP-04)

Generated side: this output (scope manifests, profile JSON Schemas, profile shapes). 1.1 side and draft profiles: the toolkit procedure. Each row is matched against the toolkit's `out/divergence.csv` (Area, Kind, Subject, Before, Generated).

| Area | Rows | Matched |
| --- | --- | --- |
| schema | 416 | 416 |
| shacl | 37 | 37 |
| profile | 189 | 189 |

Rows of divergence.csv (these areas): 647; generated: 642; not matched: 0 generated, 0 in divergence.csv; 5 rows of divergence.csv explained as toolkit findings.

## Rows of divergence.csv explained as toolkit findings

| Area | Kind | Subject | 1.1 | Generated | Explanation |
| --- | --- | --- | --- | --- | --- |
| schema | schema.key | cdifCore schema:Action schema:queryInput | schema:query-input | schema:queryInput | The model keeps the serialized key schema:query-input (IS 5.1, KeyInformation), as 1.1 does; divergence.csv records a key change because the toolkit compares the UML property name. Toolkit finding, no change in 1.1. |
| schema | schema.key | cdifDataDescription schema:Action schema:queryInput | schema:query-input | schema:queryInput | The model keeps the serialized key schema:query-input (IS 5.1, KeyInformation), as 1.1 does; divergence.csv records a key change because the toolkit compares the UML property name. Toolkit finding, no change in 1.1. |
| schema | schema.key | cdifDataStructure schema:Action schema:queryInput | schema:query-input | schema:queryInput | The model keeps the serialized key schema:query-input (IS 5.1, KeyInformation), as 1.1 does; divergence.csv records a key change because the toolkit compares the UML property name. Toolkit finding, no change in 1.1. |
| schema | schema.key | cdifDiscovery schema:Action schema:queryInput | schema:query-input | schema:queryInput | The model keeps the serialized key schema:query-input (IS 5.1, KeyInformation), as 1.1 does; divergence.csv records a key change because the toolkit compares the UML property name. Toolkit finding, no change in 1.1. |
| schema | schema.key | cdifManifest schema:Action schema:queryInput | schema:query-input | schema:queryInput | The model keeps the serialized key schema:query-input (IS 5.1, KeyInformation), as 1.1 does; divergence.csv records a key change because the toolkit compares the UML property name. Toolkit finding, no change in 1.1. |

## Below the granularity of divergence.csv (for review, CMP-04)

Value types, rules, targets and SHACL terms are not compared row by row. The rules per target are in `rule_coverage.csv`. 1.1 nodes and shapes the procedure could not assign to a class:

- JSON Schema cdifCodelist: 1 ($defs/CdifCodelistConcept)
- JSON Schema cdifConceptScheme: 1 ($defs/LanguageTaggedValue)
- JSON Schema cdifCore: 3 ($defs/LanguageTaggedValue, properties/schema:creator, schema:potentialAction/items/properties/schema:object)
- JSON Schema cdifDataDescription: 10 ($defs/CdifCodelistConcept, $defs/LanguageTaggedValue, $defs/SkosConcept_LanguageTaggedValue, 0/properties/cdif:isComposedOf/items, 0/then/properties/cdi:fingerprint, CategoryStatistics/properties/cdi:statistic/items, Statistics/properties/cdi:statistic/items, properties/cdif:hasPrimaryKey/anyOf/0, ...)
- JSON Schema cdifDataStructure: 8 ($defs/CdifCodelistConcept, $defs/LanguageTaggedValue, $defs/SkosConcept_LanguageTaggedValue, CategoryStatistics/properties/cdi:statistic/items, ForeignKey/properties/cdif:isComposedOf/items, PrimaryKey/properties/cdif:isComposedOf/items, Statistics/properties/cdi:statistic/items, cdif:hasValuesFrom/properties/cdif:takesValuesFrom/items)
- JSON Schema cdifDiscovery: 2 ($defs/LanguageTaggedValue, properties/geosparql:hasGeometry/properties/geosparql:asWKT)
- JSON Schema cdifManifest: 5 ($defs/LanguageTaggedValue, anyOf/1/oneOf/0, anyOf/1/oneOf/1, cdif:hasPhysicalMapping/items/allOf/1, properties/schema:hasPart/items)
- SHACL cdifCodelist: 1 (https://cdif.org/validation/0.1/shacl#CDIFCodelistConformsToShape)
- SHACL cdifCore: 6 (http://www.w3.org/ns/dcat#Relationship, https://cdif.org/validation/0.1/shacl#CDIFIdentifierTypeTermShape, https://cdif.org/validation/0.1/shacl#CDIFSubjectOfPlacementShape, https://cdif.org/validation/0.1/shacl#derivedFromProperty, https://cdif.org/validation/0.1/shacl#generatedByNode, https://cdif.org/validation/0.1/shacl#maintainerOrProviderContactPointShape)
- SHACL cdifDataDescription: 12 (http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/ConceptSystem, https://cdif.org/validation/0.1/shacl#CDIFCodelistConformsToShape, https://cdif.org/validation/0.1/shacl#CDIFDataDescriptionConformsToShape, https://cdif.org/validation/0.1/shacl#CDIFIdentifierTypeTermShape, https://cdif.org/validation/0.1/shacl#InstanceVariableRepresentedVariableExclusivityShape, https://cdif.org/validation/0.1/shacl#QualifiesCoherenceShape, https://cdif.org/validation/0.1/shacl#QualifiesNotAllowedWithoutAttributeShape, https://cdif.org/validation/0.1/shacl#QualifiesRequiredForAttributeShape, ...)
- SHACL cdifDataStructure: 7 (http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/ConceptSystem, https://cdif.org/validation/0.1/shacl#CDIFCodelistConformsToShape, https://cdif.org/validation/0.1/shacl#CDIFIdentifierTypeTermShape, https://cdif.org/validation/0.1/shacl#InstanceVariableRepresentedVariableExclusivityShape, https://cdif.org/validation/0.1/shacl#QualifiesCoherenceShape, https://cdif.org/validation/0.1/shacl#QualifiesNotAllowedWithoutAttributeShape, https://cdif.org/validation/0.1/shacl#QualifiesRequiredForAttributeShape)
- SHACL cdifDiscovery: 1 (https://cdif.org/validation/0.1/shacl#CDIFIdentifierTypeTermShape)
- SHACL cdifManifest: 5 (https://cdif.org/validation/0.1/shacl#CDIFArchiveHasPartShape, https://cdif.org/validation/0.1/shacl#CDIFIdentifierTypeTermShape, https://cdif.org/validation/0.1/shacl#CDIFManifestConformsToShape, https://cdif.org/validation/0.1/shacl#CDIFManifestShape, https://cdif.org/validation/0.1/shacl#physicalMappingShape)
