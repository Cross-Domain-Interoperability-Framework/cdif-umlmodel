# Do the toolkit's `cdi:` classes validate against the DDI-CDI 1.1 beta SHACL?

7 December 2026. Workbook sources at commit `84782aa`.

## Answer

**Only in a weak sense.** With the closed-shape restriction removed, 18 of the 26 concrete `cdi:` classes and datatypes pass and 8 fail. The DDI shapes inspect none of the toolkit's `cdif:` properties, so a pass only means that DDI-CDI requires nothing of that class which a single node lacks.

| Run | `cdi:` namespace | Pass | Fail |
|---|---|---|---|
| Closed restriction removed | `…/DDI-CDI/1.0/RDF/` | 18 | 8 |
| Shapes as published | `…/DDI-CDI/1.0/RDF/` | 1 | 25 |
| Closed restriction removed | `…/DDI-CDI/1.1/RDF/` (toolkit, D31) | 26 (nothing is checked) | 0 |

- **Namespace (D31).** The workbook binds `cdi:` to `http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/`, provisionally. The published 1.1 beta shapes still target `…/1.0/RDF/`, so against the toolkit's namespace no shape applies to anything.
- **As published.** The shapes are closed (204 of 220), so all 131 `cdif:` properties on the test nodes are rejected. The one pass is `StructuredDataSet`, which has no properties.

## Method

- Shapes: [ddi-cdi.shacl.ttl, tag v1.1beta](https://raw.githubusercontent.com/ddi-cdi/ddi-cdi/v1.1beta/build/encoding/shacl/ddi-cdi.shacl.ttl) (commit `d91fc44195`). The canonical XMI of that tag is byte-identical to the toolkit's `sources/ddi-cdi-1.1b.xmi`.
- One test node for each concrete `cdi:` class or datatype in `workbook_src/classes.csv`, with its type, its co-types and every property the workbook gives it, own and inherited, each with a dummy string value.
- "Closed restriction removed" means `sh:closed` and `sh:ignoredProperties` were deleted from the shapes. Nothing else was changed.
- Validation with pyshacl, no inference.

## The 8 failures (closed restriction removed)

| Class | DDI-CDI requires | In the workbook |
|---|---|---|
| `VariableDescriptorComponent` | `refersTo` a `VariableValueComponent` | present as `cdif:refersTo` |
| `DimensionGroup` | `has` a `DimensionComponent` | present as `cdif:hasDimensionComponent` |
| `VariableValueComponent` | a `VariableDescriptorComponent` that refers to it | `cdif:refersTo` on the descriptor component |
| `ComponentPosition` | `value`, and a `DataStructure` that has it | `cdif:value`; no property maps to `DataStructure_has_ComponentPosition` |
| `InstanceVariable` | a `DataSet` that has it; only DDI-CDI types | no property maps to `DataSet_has_InstanceVariable`; the co-type `cdif:VariableMeasured` is rejected |
| `DescriptorVariable` | a `DataSet` that has it | no property maps to `DataSet_has_InstanceVariable` |
| `Category` | a `Notation` that represents it | no property maps to `Notation_represents_Category` |
| `TabularTextDataSet` | `isDelimited` and `isFixedWidth` | neither is defined; the workbook has no properties for this class (D32, parked) |

The other 18 pass: `DimensionalDataStructure`, `LongDataStructure`, `WideDataStructure`, `AttributeComponent`, `DimensionComponent`, `IdentifierComponent`, `MeasureComponent`, `RepresentedVariable`, `UnitType`, `SubstantiveValueDomain`, `SentinelValueDomain`, `DescriptorValueDomain`, `Statistics`, `CategoryStatistics`, `StatisticsCollection`, `Statistic`, `ValueAndConceptDescription`, `StructuredDataSet`.

## If the properties carried their DDI-CDI names

This part compares the definitions (the workbook's `Maps to` column against the DDI property shapes). It is not a SHACL run.

**Maximum cardinality agrees.** Counting own and inherited property rows over the 26 classes gives 132; 121 stay within the DDI maximum and none exceeds it. The other 11 involve 7 properties with no DDI-CDI mapping: `cdif:appliesTo`, `cdif:hasCategoryStatistics`, `cdif:hasStatistics`, `cdif:indexedBy`, `cdif:isDefinedByRepresentedVariable`, `cdif:qualifies`, `cdif:takesValuesFrom` (on `DescriptorValueDomain`).

**Value types mostly do not.** The workbook has 80 property rows on `cdi:` classes. Of the 73 with a DDI-CDI mapping:

- 28 allow only values DDI-CDI accepts
- 43 allow no value type DDI-CDI accepts
- 2 are code lists (`cdif:classificationLevel`, `cdif:computationBase`), not compared

The 43 by cause:

| Rows | Workbook value | DDI-CDI expects |
|---|---|---|
| 11 | concept, term, URI, string or code (units, data types, role, function, format pattern and others) | `ControlledVocabularyEntry` |
| 6 | a `cdif:`, `skos:` or `schema:` class, or a string (`hasPrimaryKey`, `hasForeignKey`, `takesValuesFrom`, `uses`, `usesConcept`, `for`) | its own `PrimaryKey`, `ForeignKey`, `EnumerationDomain`, `Concept`, `Category` |
| 5 | string for `definition`, `descriptiveText`, `description` | `InternationalString` |
| 4 | string for `name` | `ObjectName` |
| 4 | `cdif:identifier` or string for `identifier` | `Identifier` |
| 4 | concept, term or URI for `semantic` | `PairedControlledVocabularyEntry` |
| 3 | string or language-tagged value for `displayLabel` | `LabelForDisplay` |
| 3 | resource, string or link for `source`, `externalDefinition` | `Reference` |
| 3 | `indexes`, `regularExpression`, `content` | see below |

The last three:

- **`ComponentPosition` `cdif:indexes`** points at a `RepresentedVariable`; DDI-CDI requires a `DataStructureComponent`. This is a difference in the model, not in how a value is written.
- **`cdif:regularExpression`** is a string; DDI-CDI expects a `TypedString`.
- **`cdif:content`** is `xsd:decimal`; DDI-CDI expects `xsd:double`. JSON-LD reads a JSON number with a fraction as `xsd:double`, so instance data may pass anyway.

## Limits

- One synthetic node per class. A requirement on an incoming link (a `DataSet` that has the variable, for example) cannot be met by one node. A full record could meet it only if it used the DDI-CDI property for the link.
- No real instance records were validated.
- Value types and cardinality under DDI-CDI names were compared from the definitions. Only maximum cardinality was compared there; minimums were tested only through the failures above.
- DDI-CDI checks a referenced value by its `rdf:type`, so a bare `{"@id": …}` passes only if the typed target is in the same graph.

## To reproduce

From this folder, with `ddi-cdi.shacl.ttl` downloaded from the link above:

```
pip install rdflib pyshacl
python ddi_shacl_check.py path/to/ddi-cdi.shacl.ttl
```

## Appendix: the 43 value types DDI-CDI does not accept

"DDI-CDI accepts" lists up to three of the allowed classes.

| Class | Property | Workbook value type | DDI-CDI accepts |
|---|---|---|---|
| DataStructure | `cdif:hasPrimaryKey` | `cdif:PrimaryKey` | PrimaryKey |
| DataStructure | `cdif:hasForeignKey` | `cdif:ForeignKey` | ForeignKey |
| AttributeComponent | `cdif:identifier` | `unions:IdentifierOrString` | Identifier |
| AttributeComponent | `cdif:semantic` | `unions:ConceptOrTermOrURI` | PairedControlledVocabularyEntry |
| MeasureComponent | `cdif:name` | `String` | ObjectName, OrganizationName |
| MeasureComponent | `cdif:identifier` | `unions:IdentifierOrString` | Identifier |
| MeasureComponent | `cdif:semantic` | `unions:ConceptOrTermOrURI` | PairedControlledVocabularyEntry |
| VariableDescriptorComponent | `cdif:identifier` | `unions:IdentifierOrString` | Identifier |
| VariableDescriptorComponent | `cdif:semantic` | `unions:ConceptOrTermOrURI` | PairedControlledVocabularyEntry |
| VariableValueComponent | `cdif:semantic` | `unions:ConceptOrTermOrURI` | PairedControlledVocabularyEntry |
| DimensionGroup | `cdif:name` | `String` | ObjectName, OrganizationName |
| ComponentPosition | `cdif:indexes` | `cdi:RepresentedVariable` | DataStructureComponent, AttributeComponent, ContextualComponent, … |
| RepresentedVariable | `cdif:name` | `String` | ObjectName, OrganizationName |
| RepresentedVariable | `cdif:displayLabel` | `unions:LangStringOrString` | LabelForDisplay |
| RepresentedVariable | `cdif:definition` | `String` | InternationalString, BibliographicName, LabelForDisplay |
| RepresentedVariable | `cdif:externalDefinition` | `cdif:LabeledLink` | Reference |
| RepresentedVariable | `cdif:descriptiveText` | `String` | InternationalString, BibliographicName, LabelForDisplay |
| RepresentedVariable | `cdif:identifier` | `unions:IdentifierOrString` | Identifier |
| RepresentedVariable | `cdif:hasIntendedDataType` | `unions:ConceptOrTermOrURI` | ControlledVocabularyEntry |
| RepresentedVariable | `cdif:describedUnitOfMeasure` | `unions:ConceptOrTermOrString` | ControlledVocabularyEntry |
| RepresentedVariable | `cdif:unitOfMeasureKind` | `unions:ConceptOrTermOrString` | ControlledVocabularyEntry |
| RepresentedVariable | `cdif:usesConcept` | `skos:Concept` | Concept, Category, ConceptualValue, … |
| InstanceVariable | `cdif:physicalDataType` | `unions:ConceptOrTermOrString` | ControlledVocabularyEntry |
| InstanceVariable | `cdif:role` | `cdif:VariableRole` | ControlledVocabularyEntry |
| InstanceVariable | `cdif:uses` | `unions:ConceptOrTermOrString` | Concept, Category, ConceptualValue, … |
| InstanceVariable | `cdif:function` | `unions:ConceptOrTermOrString` | ControlledVocabularyEntry |
| InstanceVariable | `cdif:platformType` | `unions:ConceptOrTermOrString` | ControlledVocabularyEntry |
| InstanceVariable | `cdif:source` | `unions:ResourceOrString` | Reference |
| ValueAndConceptDescription | `cdif:description` | `String` | InternationalString, BibliographicName, LabelForDisplay |
| ValueAndConceptDescription | `cdif:formatPattern` | `String` | ControlledVocabularyEntry |
| ValueAndConceptDescription | `cdif:logicalExpression` | `String` | ControlledVocabularyEntry |
| ValueAndConceptDescription | `cdif:regularExpression` | `String` | TypedString |
| Statistics | `cdif:typeOfStatistic` | `skos:Concept` | ControlledVocabularyEntry |
| CategoryStatistics | `cdif:for` | `skos:Concept` | Category |
| ValueDomain | `cdif:takesValuesFrom` | `cdif:EnumerationDomain` | EnumerationDomain, CodeList, StatisticalClassification |
| ValueDomain | `cdif:displayLabel` | `String` | LabelForDisplay |
| ValueDomain | `cdif:recommendedDataType` | `cdif:XsdDataType` | ControlledVocabularyEntry |
| UnitType | `cdif:displayLabel` | `unions:LangStringOrString` | LabelForDisplay |
| UnitType | `cdif:definition` | `String` | InternationalString, BibliographicName, LabelForDisplay |
| UnitType | `cdif:externalDefinition` | `cdif:LabeledLink` | Reference |
| UnitType | `cdif:descriptiveText` | `String` | InternationalString, BibliographicName, LabelForDisplay |
| DescriptorVariable | `cdif:name` | `String` | ObjectName, OrganizationName |
| Statistic | `cdif:content` | `xsd:decimal` | double |
