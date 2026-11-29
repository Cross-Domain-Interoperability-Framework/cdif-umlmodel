# CDIF `cdi:` / `cdif:` terms vs the DDI-CDI model

Generated 2026-11-29 for Achim Wackerow's review items E1/E6 (one IRI per DDI-CDI attribute; `cdi:` where CDIF keeps DDI-CDI's semantics, `cdif:` where it changes them).

**The rule applied.** A CDIF term stays in, or moves to, `cdi:` when the element exists in DDI-CDI *and* CDIF uses it with a domain and range consistent with DDI-CDI. Consistent means the CDIF class carrying the property is the DDI-CDI domain class or a subclass of it, and the CDIF value fits the DDI-CDI range: the same XSD type, the same class or a subclass, an `@id` reference to a class, or an untyped inline object whose keys are all attributes of a DDI-CDI structured datatype. Otherwise the term goes in `cdif:`. A `cdi:` class is consistent when CDIF uses it with DDI-CDI's meaning; properties CDIF simplifies can then be `cdif:` properties on a `cdi:`-typed node, as `cdif:role` already is on `cdi:InstanceVariable`.

**Sources.** CDIF: every active `_sources/**/resolvedSchema.json` in metadataBuildingBlocks (modules and building blocks; composites add nothing new; `archive/` excluded), on branch `fix/schema-identifier`, which is `origin/main` (`3384979f97`) plus the uncommitted E1 rename of `cdif:identifier` to `schema:identifier`. DDI-CDI: the ontology, SHACL and JSON-LD generated from the EA project `ddi-cdi/source/model/ddi-cdi.feap` (`ddi-cdi/build/encoding/`, built 2026-11-29). Attributes of `InstanceVariable` and `ComponentPosition` were spot-checked in EA and match the ontology.

## The finding that matters most: CDIF's `cdi:` IRIs are not DDI-CDI's IRIs

DDI-CDI never names a property by its bare name. Attributes are `cdi:<Class>-<attribute>` (565 of them) and associations are `cdi:<Class>_<role>_<Class>` (217). Its JSON-LD contexts map short, **unprefixed** keys to those IRIs, e.g. `"arrayBase": {"@id": "cdi:TabularTextDataSet-arrayBase"}`. CDIF writes the prefixed key `cdi:arrayBase`, which expands to `http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/arrayBase`, an IRI DDI-CDI does not define. **This holds for every `cdi:` property in CDIF, including all the ones marked consistent below.** Class IRIs are bare in both, so the classes do match.

A CDIF context cannot fix this by remapping: JSON-LD 1.1 rejects `"cdi:arrayBase": {"@id": "cdi:TabularTextDataSet-arrayBase"}` with `invalid IRI mapping` (tested with pyld), because a term in compact-IRI form must expand to itself. The options are:

1. **Use DDI-CDI's IRIs as the keys**, e.g. `cdi:TabularTextDataSet-arrayBase`. Exact, but verbose, and every record, schema, shape and converter changes.
2. **Use DDI-CDI's unprefixed JSON-LD keys** (the *DDI-CDI JSON-LD key* column) with term definitions in the CDIF context. Several short keys map to different IRIs on different classes (`isDescribedBy`, `value`), so this needs type-scoped contexts as DDI-CDI's own contexts use.
3. **Keep the bare `cdi:` names and publish an alignment graph** (`owl:equivalentProperty` to the DDI-CDI IRI, as E6 suggests). This asserts axioms about IRIs in a namespace CDIF does not own and DDI-CDI does not define, so it needs DDI Alliance agreement. Without that agreement, the honest alternative is to move all of them to `cdif:` and align `cdif:x owl:equivalentProperty cdi:Class-x`.

Whichever option is chosen, the *DDI-CDI IRI* column below is the alignment table E6 asks for.

A second, smaller point: DDI-CDI's own SHACL requires context that CDIF supplies through schema.org instead. Every `cdi:InstanceVariable` must be the object of `DataSet_has_InstanceVariable`, while CDIF uses `schema:variableMeasured`. So a CDIF record will not pass DDI-CDI's shapes even where every term is consistent. That is expected for a profile, but it means "consistent" here is a claim about domains and ranges, not DDI-CDI SHACL conformance. The classes table lists these requirements.

## Summary

31 classes and 108 properties use `cdi:` or `cdif:`.

| Recommendation | Classes | Properties |
|---|---:|---:|
| Currently cdi:, inconsistent with DDI-CDI: move to cdif: | 0 | 2 |
| Currently cdif:, consistent with DDI-CDI: move to cdi: | 5 | 5 |
| Currently cdif:, consistent once the CDIF class is moved to cdi: | 0 | 2 |
| Currently cdi:, consistent only once the CDIF class is moved to cdi: | 0 | 13 |
| One name, two uses: split | 0 | 1 |
| Decision needed (enum values encoded as literals; EnumerationDomain's defining property differs) | 1 | 5 |
| Currently cdi:, consistent: keep | 23 | 39 |
| Currently cdif:, divergent or not in DDI-CDI: keep | 2 | 41 |

## Classes

| CDIF class | DDI-CDI class | DDI-CDI superclasses | DDI-CDI SHACL requires (^ = must be the object of) | Consistent? | Recommendation | Note |
|---|---|---|---|---|---|---|
| `cdif:LocatorMapping` | cdi:LocatorMapping | PhysicalMapping | LocatorMapping-locator | consistent | **cdif: -> cdi:** | Subclass of PhysicalMapping in both; cdi:locator is required by both. |
| `cdif:PhysicalMapping` | cdi:PhysicalMapping | — | — | consistent | **cdif: -> cdi:** | Same meaning; formats InstanceVariable as in DDI-CDI; no required properties in DDI-CDI's shape. Its attributes are already cdi:. Moves with has_PhysicalMapping and formats_InstanceVariable. |
| `cdif:SentinelValueDomain` | cdi:SentinelValueDomain | ValueDomain | — | consistent | **cdif: -> cdi:** | Same meaning; uses DDI-CDI's associations (takesValuesFrom, isDescribedBy); no required properties in DDI-CDI's shape. Its sibling DescriptorValueDomain is already cdi:. |
| `cdif:SubstantiveValueDomain` | cdi:SubstantiveValueDomain | ValueDomain | — | consistent | **cdif: -> cdi:** | As SentinelValueDomain. It is the superclass of the already-cdi: DescriptorValueDomain, so today a cdi: class sits under a cdif: one. |
| `cdif:TextMapping` | cdi:TextMapping | PhysicalMapping | — | consistent | **cdif: -> cdi:** | Subclass of PhysicalMapping in both; its attributes are already cdi: (cdif:displayLabel aside). |
| `cdif:EnumerationDomain` | cdi:EnumerationDomain | — | — | same meaning, defining property differs | **decide** | Same extension-point meaning and no required properties in DDI-CDI's shape. But CDIF's cdif:references points at a skos:ConceptScheme, not a CategorySet. As cdi:EnumerationDomain it would carry cdif:references (as cdi:InstanceVariable already carries cdif:role). |
| `cdi:AttributeComponent` | cdi:AttributeComponent | DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdi:Category` | cdi:Category | Concept | ^Notation_represents_Category | consistent | **keep cdi:** |  |
| `cdi:CategoryStatistics` | cdi:CategoryStatistics | Statistics | — | consistent | **keep cdi:** |  |
| `cdi:ComponentPosition` | cdi:ComponentPosition | — | ComponentPosition-value, ^DataStructure_has_ComponentPosition | consistent | **keep cdi:** |  |
| `cdi:DescriptorValueDomain` | cdi:DescriptorValueDomain | SubstantiveValueDomain, ValueDomain | — | consistent | **keep cdi:** |  |
| `cdi:DescriptorVariable` | cdi:DescriptorVariable | Concept, ConceptualVariable, InstanceVariable, RepresentedVariable | ^DataSet_has_InstanceVariable | consistent | **keep cdi:** |  |
| `cdi:DimensionComponent` | cdi:DimensionComponent | DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdi:DimensionalDataStructure` | cdi:DimensionalDataStructure | DataStructure, DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdi:IdentifierComponent` | cdi:IdentifierComponent | DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdi:InstanceVariable` | cdi:InstanceVariable | Concept, ConceptualVariable, RepresentedVariable | ^DataSet_has_InstanceVariable | consistent | **keep cdi:** |  |
| `cdi:LongDataStructure` | cdi:LongDataStructure | DataStructure, DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdi:MeasureComponent` | cdi:MeasureComponent | DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdi:PhysicalDataSet` | cdi:PhysicalDataSet | — | — | consistent | **keep cdi:** |  |
| `cdi:RepresentedVariable` | cdi:RepresentedVariable | Concept, ConceptualVariable | — | consistent | **keep cdi:** |  |
| `cdi:Statistics` | cdi:Statistics | — | — | consistent | **keep cdi:** |  |
| `cdi:StatisticsCollection` | cdi:StatisticsCollection | — | — | consistent | **keep cdi:** |  |
| `cdi:StructuredDataSet` | cdi:StructuredDataSet | PhysicalDataSet | — | consistent | **keep cdi:** |  |
| `cdi:TabularTextDataSet` | cdi:TabularTextDataSet | PhysicalDataSet | TabularTextDataSet-isDelimited, TabularTextDataSet-isFixedWidth | consistent | **keep cdi:** |  |
| `cdi:UnitType` | cdi:UnitType | Concept | — | consistent | **keep cdi:** |  |
| `cdi:ValueAndConceptDescription` | cdi:ValueAndConceptDescription | — | — | consistent | **keep cdi:** |  |
| `cdi:VariableDescriptorComponent` | cdi:VariableDescriptorComponent | DataStructureComponent | VariableDescriptorComponent_refersTo_VariableValueComponent | consistent | **keep cdi:** |  |
| `cdi:VariableValueComponent` | cdi:VariableValueComponent | DataStructureComponent | ^VariableDescriptorComponent_refersTo_VariableValueComponent | consistent | **keep cdi:** |  |
| `cdi:WideDataStructure` | cdi:WideDataStructure | DataStructure, DataStructureComponent | — | consistent | **keep cdi:** |  |
| `cdif:ForeignKey` | cdi:ForeignKey | — | ForeignKey_isComposedOf_ForeignKeyComponent, ^DataStructure_has_ForeignKey | structure differs | **keep cdif:** | Same meaning, but DDI-CDI's shape requires ForeignKey_isComposedOf_ForeignKeyComponent; CDIF composes it of ComponentPosition and adds cdif:references_PrimaryKey. |
| `cdif:Key` | cdi:Key | — | Key_identifies_DataPoint, ^DataSet_has_Key | different concept | **keep cdif:** | DDI-CDI Key is the key-value package's key ('collection of data instances that uniquely identify a collection of data points'); its shape requires Key_identifies_DataPoint. CDIF's Key is a primary key, closer to DDI-CDI PrimaryKey, but composed of ComponentPosition rather than PrimaryKeyComponent, which PrimaryKey requires. |

## Properties

### Currently cdi:, inconsistent with DDI-CDI: move to cdif: (2)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdi:description` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-description | ValueAndConceptDescription -> InternationalString | description | range differs | CDIF: plain string. DDI-CDI: InternationalString. |
| `cdi:isStructuredBy` | via schema:distribution, via schema:hasPart, via schema:result | cdi:DimensionalDataStructure, cdi:DimensionalDataStructure[], cdi:LongDataStructure, cdi:LongDataStructure[], cdi:WideDataStructure, cdi:WideDataStructure[], ref, ref[] | cdi:DataSet_isStructuredBy_DataStructure | DataSet -> DataStructure | isStructuredBy | domain differs | CDIF puts it on the distribution (a PhysicalDataSet); DDI-CDI defines it only on DataSet (DataSet_isStructuredBy_DataStructure), and PhysicalDataSet is not a DataSet subclass (DDI-CDI links them by correspondsTo). Highest-impact rename in this table: every data-structure record, both converters, cdifnexmetadata and the release repos use it. |

### Currently cdif:, consistent with DDI-CDI: move to cdi: (5)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdif:categoricalAdditivity` | cdi:DimensionComponent | boolean | cdi:DimensionComponent-categoricalAdditivity | DimensionComponent -> xsd:boolean | categoricalAdditivity | consistent |  |
| `cdif:hasValuesFrom` | cdi:DescriptorVariable | cdi:DescriptorValueDomain | cdi:DescriptorVariable_takesSubstantiveValuesFrom_DescriptorValueDomain | DescriptorVariable -> DescriptorValueDomain | takesSubstantiveValuesFrom_DescriptorValueDomain | consistent, different name | DescriptorVariable -> DescriptorValueDomain is exactly DDI-CDI's DescriptorVariable_takesSubstantiveValuesFrom_DescriptorValueDomain, so this means renaming to that relation, not just changing the prefix. |
| `cdif:isDefinedBy_DescriptorVariable` | cdi:VariableDescriptorComponent | cdi:DescriptorVariable | cdi:VariableDescriptorComponent_isDefinedBy_DescriptorVariable | VariableDescriptorComponent -> DescriptorVariable | isDefinedBy_DescriptorVariable | consistent |  |
| `cdif:isDescribedBy_StatisticsCollection` | cdi:InstanceVariable | cdi:StatisticsCollection, ref | cdi:InstanceVariable_isDescribedBy_StatisticsCollection | InstanceVariable -> StatisticsCollection | isDescribedBy | consistent |  |
| `cdif:simpleUnitOfMeasure` | cdi:InstanceVariable | string | cdi:RepresentedVariable-simpleUnitOfMeasure | RepresentedVariable -> xsd:string | simpleUnitOfMeasure | consistent |  |

### Currently cdif:, consistent once the CDIF class is moved to cdi: (2)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdif:formats_InstanceVariable` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | ref | cdi:PhysicalMapping_formats_InstanceVariable | PhysicalMapping -> InstanceVariable | formats | consistent once the mapping classes are cdi: | The domain is currently cdif:PhysicalMapping and its subclasses. |
| `cdif:hasPhysicalMapping` | cdi:StructuredDataSet, cdi:TabularTextDataSet, via schema:distribution, via schema:result | cdif:LocatorMapping[], cdif:PhysicalMapping[], cdif:TextMapping[], object:inline[] | cdi:PhysicalDataSet_has_PhysicalMapping | PhysicalDataSet -> PhysicalMapping | has_PhysicalMapping | consistent once the mapping classes are cdi:, different name | DDI-CDI: PhysicalDataSet_has_PhysicalMapping (JSON-LD key has_PhysicalMapping). The range is currently cdif:PhysicalMapping/TextMapping/LocatorMapping. |

### Currently cdi:, consistent only once the CDIF class is moved to cdi: (13)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdi:decimalPositions` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | integer | cdi:PhysicalMapping-decimalPositions | PhysicalMapping -> xsd:integer | decimalPositions | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:defaultDecimalSeparator` | cdif:TextMapping | string | cdi:TextMapping-defaultDecimalSeparator | TextMapping -> xsd:string | defaultDecimalSeparator | consistent once cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:TextMapping. |
| `cdi:defaultDigitGroupSeparator` | cdif:TextMapping | string | cdi:TextMapping-defaultDigitGroupSeparator | TextMapping -> xsd:string | defaultDigitGroupSeparator | consistent once cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:TextMapping. |
| `cdi:defaultValue` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | string | cdi:PhysicalMapping-defaultValue | PhysicalMapping -> xsd:string | defaultValue | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:isDescribedBy` | cdif:SentinelValueDomain, cdif:SubstantiveValueDomain | cdi:ValueAndConceptDescription, ref | cdi:SentinelValueDomain_isDescribedBy_ValueAndConceptDescription; cdi:SubstantiveValueDomain_isDescribedBy_ValueAndConceptDescription | SentinelValueDomain -> ValueAndConceptDescription; SubstantiveValueDomain -> ValueAndConceptDescription | isDescribedBy | consistent once cdif:SentinelValueDomain, cdif:SubstantiveValueDomain is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:SentinelValueDomain, cdif:SubstantiveValueDomain. |
| `cdi:isRequired` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | boolean | cdi:PhysicalMapping-isRequired | PhysicalMapping -> xsd:boolean | isRequired | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:length` | cdif:TextMapping | integer | cdi:TextMapping-length | TextMapping -> xsd:integer | length | consistent once cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:TextMapping. |
| `cdi:locator` | cdif:LocatorMapping, via cdif:hasPhysicalMapping | string | cdi:LocatorMapping-locator | LocatorMapping -> xsd:string | locator | consistent once cdif:LocatorMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping. |
| `cdi:maximumLength` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | integer | cdi:PhysicalMapping-maximumLength | PhysicalMapping -> xsd:integer | maximumLength | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:minimumLength` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | integer | cdi:PhysicalMapping-minimumLength | PhysicalMapping -> xsd:integer | minimumLength | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:nullSequence` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping, via schema:distribution | string | cdi:PhysicalMapping-nullSequence | PhysicalMapping -> xsd:string | nullSequence | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:numberPattern` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | string | cdi:PhysicalMapping-numberPattern | PhysicalMapping -> xsd:string | numberPattern | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |
| `cdi:scale` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | integer | cdi:PhysicalMapping-scale | PhysicalMapping -> xsd:integer | scale | consistent once cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping is cdi: | The DDI-CDI attribute or association matches, but the CDIF node or value is typed cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping. |

### One name, two uses: split (1)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdif:takesValuesFrom` | cdi:DescriptorValueDomain, cdif:SentinelValueDomain, cdif:SubstantiveValueDomain | cdif:EnumerationDomain, object:inline[], ref | cdi:SentinelValueDomain_takesValuesFrom_EnumerationDomain; cdi:SubstantiveValueDomain_takesValuesFrom_EnumerationDomain | SentinelValueDomain -> EnumerationDomain; SubstantiveValueDomain -> EnumerationDomain | takesValuesFrom | partly consistent | On SentinelValueDomain/SubstantiveValueDomain it is DDI-CDI's takesValuesFrom -> EnumerationDomain, consistent once those classes and EnumerationDomain are cdi:. On cdi:DescriptorValueDomain the value is an inline (value, variable) list, not an EnumerationDomain, so that use has to stay cdif: under its own name. |

### Decision needed (enum values encoded as literals; EnumerationDomain's defining property differs) (5)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdi:classificationLevel` | cdi:ValueAndConceptDescription | string(enum) | cdi:ValueAndConceptDescription-classificationLevel | ValueAndConceptDescription -> CategoryRelationCode | classificationLevel | enum values match, but as literals | values match CategoryRelationCode members, but as literals. DDI-CDI's JSON-LD uses "@type": "@vocab" so 'Ltr' expands to cdi:Ltr; CDIF writes the string 'Ltr'. Keeping cdi: needs that mapping; otherwise move to cdif:. |
| `cdi:computationBase` | via cdi:statistic | string(enum) | cdi:Statistic-computationBase | Statistic -> ComputationBaseList | computationBase | enum values match, but as literals | values match ComputationBaseList members, but as literals. DDI-CDI's JSON-LD uses "@type": "@vocab" so 'Ltr' expands to cdi:Ltr; CDIF writes the string 'Ltr'. Keeping cdi: needs that mapping; otherwise move to cdif:. |
| `cdi:tableDirection` | cdi:TabularTextDataSet, via schema:distribution | string(enum) | cdi:TabularTextDataSet-tableDirection | TabularTextDataSet -> TableDirectionValues | tableDirection | enum values match, but as literals | values match TableDirectionValues members, but as literals. DDI-CDI's JSON-LD uses "@type": "@vocab" so 'Ltr' expands to cdi:Ltr; CDIF writes the string 'Ltr'. Keeping cdi: needs that mapping; otherwise move to cdif:. |
| `cdi:textDirection` | cdi:TabularTextDataSet, via schema:distribution | string(enum) | cdi:TabularTextDataSet-textDirection | TabularTextDataSet -> TextDirectionValues | textDirection | enum values match, but as literals | values match TextDirectionValues members, but as literals. DDI-CDI's JSON-LD uses "@type": "@vocab" so 'Ltr' expands to cdi:Ltr; CDIF writes the string 'Ltr'. Keeping cdi: needs that mapping; otherwise move to cdif:. |
| `cdi:trim` | cdi:TabularTextDataSet, via schema:distribution | string(enum) | cdi:TabularTextDataSet-trim | TabularTextDataSet -> TrimValues | trim | enum values match, but as literals | values match TrimValues members, but as literals. DDI-CDI's JSON-LD uses "@type": "@vocab" so 'Ltr' expands to cdi:Ltr; CDIF writes the string 'Ltr'. Keeping cdi: needs that mapping; otherwise move to cdif:. |

### Currently cdi:, consistent: keep (39)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdi:algorithmSpecification` | via cdi:fingerprint | string | cdi:DataFingerprint-algorithmSpecification | DataFingerprint -> xsd:string | algorithmSpecification | consistent |  |
| `cdi:algorithmVersion` | via cdi:fingerprint | string | cdi:DataFingerprint-algorithmVersion | DataFingerprint -> xsd:string | algorithmVersion | consistent |  |
| `cdi:arrayBase` | cdi:TabularTextDataSet, via schema:distribution | integer | cdi:TabularTextDataSet-arrayBase | TabularTextDataSet -> xsd:integer | arrayBase | consistent |  |
| `cdi:characterSet` | via schema:distribution, via schema:result | string | cdi:LogicalRecordRepository-characterSet; cdi:PhysicalDataSet-characterSet | LogicalRecordRepository -> xsd:string; PhysicalDataSet -> xsd:string | characterSet | consistent | Carried by the distribution, which cdifDataDescription says SHOULD be typed cdi:PhysicalDataSet or a subclass. |
| `cdi:commentPrefix` | cdi:TabularTextDataSet, via schema:distribution | string | cdi:TabularTextDataSet-commentPrefix | TabularTextDataSet -> xsd:string | commentPrefix | consistent |  |
| `cdi:content` | via cdi:statistic | number | cdi:Statistic-content | Statistic -> xsd:double | content | consistent |  |
| `cdi:delimiter` | cdi:TabularTextDataSet, via schema:distribution | string | cdi:TabularTextDataSet-delimiter | TabularTextDataSet -> xsd:string | delimiter | consistent |  |
| `cdi:escapeCharacter` | cdi:TabularTextDataSet, via schema:distribution | string | cdi:TabularTextDataSet-escapeCharacter | TabularTextDataSet -> xsd:string | escapeCharacter | consistent |  |
| `cdi:fingerprint` | via schema:distribution | object:inline | cdi:DataSet-fingerprint; cdi:PhysicalDataSet-fingerprint | DataSet -> DataFingerprint; PhysicalDataSet -> DataFingerprint | fingerprint | consistent | Distribution = PhysicalDataSet (as above); the inline object carries only DataFingerprint attributes, and DataFingerprint is a structured datatype, so no @type is expected. |
| `cdi:for` | cdi:CategoryStatistics | cdi:Category, ref | cdi:CategoryStatistics_for_Category | CategoryStatistics -> Category | for | consistent |  |
| `cdi:hasHeader` | cdi:TabularTextDataSet, via schema:distribution | boolean | cdi:TabularTextDataSet-hasHeader | TabularTextDataSet -> xsd:boolean | hasHeader | consistent |  |
| `cdi:hasWeight` | cdi:CategoryStatistics, cdi:Statistics, cdi:StatisticsCollection | object:inline, ref | cdi:Statistics_hasWeight_InstanceVariable; cdi:StatisticsCollection_hasWeight_InstanceVariable | Statistics -> InstanceVariable; StatisticsCollection -> InstanceVariable | hasWeight | consistent | Value is a cdifInstanceVariable node or a reference to one. |
| `cdi:has_DataStructureComponent` | cdi:DimensionalDataStructure, cdi:LongDataStructure, cdi:WideDataStructure | cdi:AttributeComponent[], cdi:DimensionComponent[], cdi:IdentifierComponent[], cdi:MeasureComponent[], cdi:VariableDescriptorComponent[], cdi:VariableValueComponent[], object:DataStructureComponent[], ref[] | cdi:DataStructure_has_DataStructureComponent | DataStructure -> DataStructureComponent | has_DataStructureComponent | consistent | Every item is a DDI-CDI DataStructureComponent subclass or a reference (the earlier 'partly' came from the shared-members allOf mixin). |
| `cdi:headerIsCaseSensitive` | cdi:TabularTextDataSet, via schema:distribution | boolean | cdi:TabularTextDataSet-headerIsCaseSensitive | TabularTextDataSet -> xsd:boolean | headerIsCaseSensitive | consistent |  |
| `cdi:headerRowCount` | cdi:TabularTextDataSet, via schema:distribution | integer | cdi:TabularTextDataSet-headerRowCount | TabularTextDataSet -> xsd:integer | headerRowCount | consistent |  |
| `cdi:indexes` | cdi:ComponentPosition | ref | cdi:ComponentPosition_indexes_DataStructureComponent | ComponentPosition -> DataStructureComponent | indexes | consistent |  |
| `cdi:isDelimited` | cdi:TabularTextDataSet, via schema:distribution | boolean, boolean(const) | cdi:TabularTextDataSet-isDelimited | TabularTextDataSet -> xsd:boolean | isDelimited | consistent |  |
| `cdi:isFixedWidth` | cdi:TabularTextDataSet, via schema:distribution | boolean, boolean(const) | cdi:TabularTextDataSet-isFixedWidth | TabularTextDataSet -> xsd:boolean | isFixedWidth | consistent |  |
| `cdi:isWeighted` | via cdi:statistic | boolean | cdi:Statistic-isWeighted | Statistic -> xsd:boolean | isWeighted | consistent |  |
| `cdi:lineTerminator` | cdi:TabularTextDataSet, via schema:distribution | string[] | cdi:TabularTextDataSet-lineTerminator | TabularTextDataSet -> xsd:string | lineTerminator | consistent |  |
| `cdi:maximumValueExclusive` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-maximumValueExclusive | ValueAndConceptDescription -> xsd:string | maximumValueExclusive | consistent |  |
| `cdi:maximumValueInclusive` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-maximumValueInclusive | ValueAndConceptDescription -> xsd:string | maximumValueInclusive | consistent |  |
| `cdi:measures` | cdi:InstanceVariable, cdi:RepresentedVariable | cdi:UnitType, ref | cdi:ConceptualVariable_measures_UnitType | ConceptualVariable -> UnitType | measures | consistent |  |
| `cdi:minimumValueExclusive` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-minimumValueExclusive | ValueAndConceptDescription -> xsd:string | minimumValueExclusive | consistent |  |
| `cdi:minimumValueInclusive` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-minimumValueInclusive | ValueAndConceptDescription -> xsd:string | minimumValueInclusive | consistent |  |
| `cdi:quoteCharacter` | cdi:TabularTextDataSet, via schema:distribution | string | cdi:TabularTextDataSet-quoteCharacter | TabularTextDataSet -> xsd:string | quoteCharacter | consistent |  |
| `cdi:refersTo` | cdi:VariableDescriptorComponent | ref | cdi:VariableDescriptorComponent_refersTo_VariableValueComponent | VariableDescriptorComponent -> VariableValueComponent | refersTo | consistent |  |
| `cdi:simpleUnitOfMeasure` | cdi:RepresentedVariable | string | cdi:RepresentedVariable-simpleUnitOfMeasure | RepresentedVariable -> xsd:string | simpleUnitOfMeasure | consistent |  |
| `cdi:skipBlankRows` | cdi:TabularTextDataSet, via schema:distribution | boolean | cdi:TabularTextDataSet-skipBlankRows | TabularTextDataSet -> xsd:boolean | skipBlankRows | consistent |  |
| `cdi:skipDataColumns` | cdi:TabularTextDataSet, via schema:distribution | integer | cdi:TabularTextDataSet-skipDataColumns | TabularTextDataSet -> xsd:integer | skipDataColumns | consistent |  |
| `cdi:skipInitialSpace` | cdi:TabularTextDataSet, via schema:distribution | boolean | cdi:TabularTextDataSet-skipInitialSpace | TabularTextDataSet -> xsd:boolean | skipInitialSpace | consistent |  |
| `cdi:skipRows` | cdi:TabularTextDataSet, via schema:distribution | integer | cdi:TabularTextDataSet-skipRows | TabularTextDataSet -> xsd:integer | skipRows | consistent |  |
| `cdi:statistic` | cdi:CategoryStatistics, cdi:Statistics | object:inline[] | cdi:Statistics-statistic | Statistics -> Statistic | statistic | consistent |  |
| `cdi:takesSentinelValuesFrom` | cdi:InstanceVariable, cdi:RepresentedVariable, via schema:variableMeasured | ?[], ref[] | cdi:RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain | RepresentedVariable -> SentinelValueDomain | takesSentinelValuesFrom | consistent |  |
| `cdi:takesSubstantiveValuesFrom` | cdi:InstanceVariable, cdi:RepresentedVariable, via schema:variableMeasured | ref | cdi:RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain | RepresentedVariable -> SubstantiveValueDomain | takesSubstantiveValuesFrom_SubstantiveValueDomain | consistent |  |
| `cdi:treatConsecutiveDelimitersAsOne` | cdi:TabularTextDataSet, via schema:distribution | boolean | cdi:TabularTextDataSet-treatConsecutiveDelimitersAsOne | TabularTextDataSet -> xsd:boolean | treatConsecutiveDelimitersAsOne | consistent |  |
| `cdi:typeOfFingerprint` | via cdi:fingerprint | string | cdi:DataFingerprint-typeOfFingerprint | DataFingerprint -> xsd:string | typeOfFingerprint | consistent |  |
| `cdi:typeOfNumericValue` | via cdi:statistic | string | cdi:Statistic-typeOfNumericValue | Statistic -> xsd:string | typeOfNumericValue | consistent |  |
| `cdi:value` | cdi:ComponentPosition, via cdi:fingerprint | integer, string | cdi:ComponentPosition-value; cdi:DataFingerprint-value | ComponentPosition -> xsd:integer; DataFingerprint -> xsd:string | value | consistent | Two uses, each consistent with its own DDI-CDI attribute: integer on ComponentPosition, string inside a DataFingerprint. |

### Currently cdif:, divergent or not in DDI-CDI: keep (41)

| CDIF property | CDIF domain | CDIF range | DDI-CDI IRI | DDI-CDI domain -> range | DDI-CDI JSON-LD key | Consistent? | Note |
|---|---|---|---|---|---|---|---|
| `cdif:appliesTo` | cdi:Statistics | object:inline[], ref[] | — | — | — | not in DDI-CDI |  |
| `cdif:definition` | cdi:Category, cdi:InstanceVariable, cdi:RepresentedVariable, cdi:UnitType | string | cdi:Concept-definition | Concept -> InternationalString | definition | range differs |  |
| `cdif:describedUnitOfMeasure` | cdi:InstanceVariable, cdi:RepresentedVariable | ConceptOrTerm\|string, object:Concept, object:DefinedTerm, ref | cdi:RepresentedVariable-describedUnitOfMeasure | RepresentedVariable -> ControlledVocabularyEntry | describedUnitOfMeasure | range differs | inline keys [] are not all attributes of ControlledVocabularyEntry; inline keys [] are not all attributes of ControlledVocabularyEntry |
| `cdif:descriptiveText` | cdi:Category, cdi:RepresentedVariable, cdi:UnitType | string | cdi:Category-descriptiveText; cdi:ConceptualVariable-descriptiveText; cdi:UnitType-descriptiveText | Category -> InternationalString; ConceptualVariable -> InternationalString; UnitType -> InternationalString | descriptiveText | range differs |  |
| `cdif:displayLabel` | cdi:Category, cdi:RepresentedVariable, cdi:UnitType, cdif:SentinelValueDomain, cdif:SubstantiveValueDomain, cdif:TextMapping | string, string[] | cdi:Concept-displayLabel; cdi:ValueDomain-displayLabel | Concept -> LabelForDisplay; ValueDomain -> LabelForDisplay | displayLabel | range differs |  |
| `cdif:encoding` | via schema:distribution | string | cdi:PhysicalDataSet-encoding | PhysicalDataSet -> ControlledVocabularyEntry | encoding | range differs | On the distribution (a PhysicalDataSet), as cdi:characterSet is. CDIF: string. DDI-CDI: ControlledVocabularyEntry. |
| `cdif:externalDefinition` | cdi:InstanceVariable, cdi:RepresentedVariable, cdi:UnitType | object:Reference, object:inline | cdi:Concept-externalDefinition | Concept -> Reference | externalDefinition | range differs | inline keys [] are not all attributes of Reference; inline keys [] are not all attributes of Reference |
| `cdif:format` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | string | cdi:PhysicalMapping-format | PhysicalMapping -> ControlledVocabularyEntry | format | range differs |  |
| `cdif:formatPattern` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-formatPattern | ValueAndConceptDescription -> ControlledVocabularyEntry | formatPattern | range differs |  |
| `cdif:function` | cdi:InstanceVariable | ConceptOrTerm\|string[] | cdi:InstanceVariable-function | InstanceVariable -> ControlledVocabularyEntry | function | range differs |  |
| `cdif:hasIntendedDataType` | cdi:InstanceVariable, cdi:RepresentedVariable | ConceptOrTerm\|string | cdi:RepresentedVariable-hasIntendedDataType | RepresentedVariable -> ControlledVocabularyEntry | hasIntendedDataType | range differs |  |
| `cdif:hasPrimaryKey` | (untyped object) | cdif:Key, ref | — | — | — | not in DDI-CDI | Dataset-level key. DDI-CDI's DataSet_has_Key points at the key-value 'Key', a different concept. Note the CDIF-internal spelling split: hasPrimaryKey (dataset) vs has_PrimaryKey (structure). |
| `cdif:has_CategoryStatistics` | cdi:Statistics | cdi:CategoryStatistics[] | — | — | — | not in DDI-CDI |  |
| `cdif:has_ForeignKey` | cdi:DimensionalDataStructure, cdi:LongDataStructure, cdi:WideDataStructure | cdif:ForeignKey[], ref[] | cdi:DataStructure_has_ForeignKey | DataStructure -> ForeignKey | has_ForeignKey | range partly consistent | cdif:ForeignKey is not cdi:ForeignKey |
| `cdif:has_PrimaryKey` | cdi:DimensionalDataStructure, cdi:LongDataStructure, cdi:WideDataStructure | cdif:Key | cdi:DataStructure_has_PrimaryKey | DataStructure -> PrimaryKey | has_PrimaryKey | range differs | cdif:Key is not cdi:PrimaryKey |
| `cdif:has_Statistics` | cdi:StatisticsCollection | cdi:Statistics[], ref[] | — | — | — | not in DDI-CDI |  |
| `cdif:index` | cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | integer | — | — | — | not in DDI-CDI | DDI-CDI orders mappings with PhysicalMapping-position / PhysicalMappingPosition. CDIF simplifies that to an integer. |
| `cdif:indexedBy` | cdi:StatisticsCollection | object:inline[], ref[] | — | — | — | not in DDI-CDI |  |
| `cdif:isComposedOf` | cdif:ForeignKey, cdif:Key | cdi:ComponentPosition[] | cdi:ForeignKey_isComposedOf_ForeignKeyComponent | ForeignKey -> ForeignKeyComponent | isComposedOf | range differs |  |
| `cdif:isDefinedBy` | via cdif:takesValuesFrom | cdi:RepresentedVariable, ref | cdi:EnumerationDomain_isDefinedBy_Concept | EnumerationDomain -> Concept | isDefinedBy_Concept | domain differs | Sits on CDIF's inline descriptor entries (cdif:value + cdif:isDefinedBy) under DescriptorValueDomain's cdif:takesValuesFrom. Those entries have no DDI-CDI class, so the inferred EnumerationDomain domain does not apply. |
| `cdif:isDefinedBy_RepresentedVariable` | cdi:InstanceVariable | ref | cdi:DataStructureComponent_isDefinedBy_RepresentedVariable | DataStructureComponent -> RepresentedVariable | isDefinedBy_RepresentedVariable | name exists in DDI-CDI on other classes |  |
| `cdif:isDefinedBy_Variable` | cdi:VariableDescriptorComponent, via cdi:has_DataStructureComponent, via cdif:qualifies | cdi:RepresentedVariable, object:inline, ref | cdi:DataStructureComponent_isDefinedBy_RepresentedVariable | DataStructureComponent -> RepresentedVariable | isDefinedBy_RepresentedVariable | range differs | DDI-CDI: DataStructureComponent_isDefinedBy_RepresentedVariable. The CDIF range also admits an InstanceVariable, which is broader. |
| `cdif:logicalExpression` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-logicalExpression | ValueAndConceptDescription -> ControlledVocabularyEntry | logicalExpression | range differs |  |
| `cdif:name` | cdi:Category, cdi:DescriptorVariable, cdi:MeasureComponent, cdi:RepresentedVariable, cdi:UnitType | string, string[] | cdi:MeasureComponent-name; cdi:Concept-name | MeasureComponent -> ObjectName; Concept -> ObjectName | name | range differs |  |
| `cdif:physicalDataType` | cdi:InstanceVariable, cdif:LocatorMapping, cdif:PhysicalMapping, cdif:TextMapping | ConceptOrTerm\|string, object:Concept, object:DefinedTerm, object:inline, ref, string | cdi:InstanceVariable-physicalDataType | InstanceVariable -> ControlledVocabularyEntry | physicalDataType | range differs | inline keys [] are not all attributes of ControlledVocabularyEntry; inline keys [] are not all attributes of ControlledVocabularyEntry; inline keys [] are not all attributes of ControlledVocabularyEntry |
| `cdif:platformType` | cdi:InstanceVariable | ConceptOrTerm\|string | cdi:InstanceVariable-platformType | InstanceVariable -> ControlledVocabularyEntry | platformType | range differs |  |
| `cdif:purpose` | cdif:EnumerationDomain | string | cdi:EnumerationDomain-purpose | EnumerationDomain -> InternationalString | purpose | range differs |  |
| `cdif:qualifies` | cdi:AttributeComponent, cdi:InstanceVariable | cdi:DimensionComponent[], cdi:IdentifierComponent[], cdi:MeasureComponent[], cdi:VariableDescriptorComponent[], cdi:VariableValueComponent[], object:DataStructureComponent[], ref, ref[] | cdi:AttributeComponent_qualifies_DataStructureComponent | AttributeComponent -> DataStructureComponent | qualifies | range partly consistent |  |
| `cdif:recommendedDataType` | cdif:SentinelValueDomain, cdif:SubstantiveValueDomain | string(enum)[] | cdi:ValueDomain-recommendedDataType | ValueDomain -> ControlledVocabularyEntry | recommendedDataType | range differs |  |
| `cdif:references` | cdif:EnumerationDomain | ref | cdi:EnumerationDomain_references_CategorySet | EnumerationDomain -> CategorySet | references | range differs | CDIF: a cdifCodelist (skos:ConceptScheme). DDI-CDI: CategorySet. The name is also used on cdif:ForeignKey with an unrelated meaning (agents.md). |
| `cdif:references_PrimaryKey` | cdif:ForeignKey | ref | — | — | — | not in DDI-CDI |  |
| `cdif:regularExpression` | cdi:ValueAndConceptDescription | string | cdi:ValueAndConceptDescription-regularExpression | ValueAndConceptDescription -> TypedString | regularExpression | range differs |  |
| `cdif:role` | cdi:InstanceVariable | string(enum) | cdi:InstanceVariable-role | InstanceVariable -> ControlledVocabularyEntry | role | range differs |  |
| `cdif:semantic` | via cdi:has_DataStructureComponent, via cdif:qualifies | ConceptOrTerm\|string[] | cdi:DataStructureComponent-semantic | DataStructureComponent -> PairedControlledVocabularyEntry | semantic | range differs |  |
| `cdif:source` | cdi:InstanceVariable | ref, string | cdi:InstanceVariable-source | InstanceVariable -> Reference | source | range differs |  |
| `cdif:statistics` | (untyped object) | cdi:CategoryStatistics[], cdi:StatisticsCollection[], cdi:Statistics[], ref[] | — | — | — | not in DDI-CDI |  |
| `cdif:typeOfStatistic` | cdi:CategoryStatistics, cdi:Statistics | ConceptOrTerm\|string | cdi:Statistics-typeOfStatistic | Statistics -> ControlledVocabularyEntry | typeOfStatistic | range differs |  |
| `cdif:unitOfMeasureKind` | cdi:InstanceVariable, cdi:RepresentedVariable | ConceptOrTerm\|string | cdi:ConceptualVariable-unitOfMeasureKind | ConceptualVariable -> ControlledVocabularyEntry | unitOfMeasureKind | range differs |  |
| `cdif:uses` | cdi:InstanceVariable | ConceptOrTerm\|string[] | cdi:Concept_uses_Concept | Concept -> Concept | uses_Concept | range differs |  |
| `cdif:uses_Concept` | cdi:InstanceVariable, cdi:RepresentedVariable, cdi:UnitType | object:Concept[], ref[] | cdi:Concept_uses_Concept | Concept -> Concept | uses_Concept | range partly consistent |  |
| `cdif:value` | via cdif:takesValuesFrom | string | cdi:ComponentPosition-value; cdi:CategoryPosition-value; cdi:VariablePosition-value; cdi:DataPointPosition-value | ComponentPosition -> xsd:integer; CategoryPosition -> xsd:integer; VariablePosition -> xsd:integer; DataPointPosition -> xsd:integer | value | domain differs | Same inline descriptor entry as cdif:isDefinedBy; DDI-CDI's 'value' attributes are integers on position classes. |

## How to read the ranges

`ref` = an `@id` reference; `X[]` = array of X; `object:inline` = an untyped inline object; `ConceptOrTerm|string` = CDIF's `cdifConceptOrTermOrString` union (a skos:Concept, a schema:DefinedTerm or a string), which never matches DDI-CDI's `ControlledVocabularyEntry`; `via P` = an untyped object reached through property P, whose DDI-CDI domain was inferred from P's DDI-CDI range.

Generated by `ddi_align2.py` and `ddi_table.py` (session scratchpad), comparing local names, then domain (class or DDI-CDI superclass) and range. Every row whose verdict was not a plain match was checked by hand against the schema source; those notes are in the Note column.
