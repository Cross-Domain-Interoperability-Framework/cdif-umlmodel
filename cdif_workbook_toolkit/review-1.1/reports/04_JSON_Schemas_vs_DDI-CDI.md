# CDIF 1.1 JSON Schemas vs DDI-CDI 1.1b UML Model – Consistency Report

Nov 21, 2026 · @Joachim Wackerow

## Summary

Every `cdi:` class the CDIF schemas use exists in DDI-CDI 1.1b, and most `cdi:` attributes match the model by name, owner, type and multiplicity. The tabular layout properties and the ValueAndConceptDescription properties match exactly. The divergences are concentrated in four places:

- **Keys.** CDIF builds keys from `cdi:ComponentPosition`. The model uses PrimaryKeyComponent and ForeignKeyComponent, and its `Key` class means something else.
- **The InstanceVariable–RepresentedVariable relation.** The model makes InstanceVariable a *subclass* of RepresentedVariable; CDIF links the two with an invented property.
- **Where structures attach.** The model attaches `isStructuredBy` to the logical DataSet, not to a physical distribution.
- **The `cdif:` namespace.** It is applied inconsistently: all nine `cdif:` classes duplicate existing DDI-CDI classes, unchanged associations are renamed `cdif:`, while several simplified attributes keep `cdi:`.

**Scope.** The DDI-CDI canonical XMI (`ddi-cdi_canonical-unique-names.xmi`, 2.7 MB) was compared with the seven CDIF 1.1 `*StructuredSchema.json` files. The XMI's identifiers still carry the `DDI-CDI/1.0/XMI` base, matching the `cdi:` prefix (`…/DDI-CDI/1.0/RDF/`) used by CDIF. Only Data Description, Data Structure and Manifest use `cdi:` terms; Core and Discovery use none.

**Method.** The XMI was parsed into 256 types (169 classes, 71 data types, 16 enumerations) with their packages, generalizations, 614 attributes and 240 associations. For each CDIF class carrying a `cdi:`/`cdif:` type, each `cdi:`/`cdif:` property was matched against the DDI-CDI class and its superclasses by attribute name or association role, and type and multiplicity were compared: 133 class–property pairs plus the DD tabular properties. The XMI doesn't define RDF property IRIs. Where CDIF shortens association names, this report therefore states the model's association name and leaves the RDF IRI to be checked against the DDI-CDI RDF/JSON-LD release.

**Most important findings**

1. **Keys don't follow DDI-CDI.** In DDI-CDI, `PrimaryKey isComposedOf PrimaryKeyComponent` and `ForeignKey isComposedOf ForeignKeyComponent`. Both components point to a **DataStructureComponent** (`correspondsTo`), and ForeignKeyComponent references a PrimaryKeyComponent. CDIF instead uses `cdi:ComponentPosition` (which DDI-CDI uses only to *order components inside a DataStructure*) with `cdi:indexes` pointing at **variables**, and a key-level `cdif:references`. DD's `cdif:Key` reuses the name of DDI-CDI `Key`, which is a *data-instance* key (it identifies DataPoints through KeyMember values). CDIF's meaning matches DDI-CDI **KeyDefinition** or PrimaryKey instead.
2. **InstanceVariable is a RepresentedVariable in DDI-CDI.** The model makes `InstanceVariable` a subclass of `RepresentedVariable` (← ConceptualVariable ← Concept). CDIF's `cdif:isDefinedBy_RepresentedVariable` link from IV to RV, and the rule forbidding RV properties on an IV when that link is set, have no counterpart: in DDI-CDI those properties are inherited. Components point to variables through `DataStructureComponent.isDefinedBy_RepresentedVariable` (0..1). CDIF renames this to `cdif:isDefinedBy_Variable` and makes it mandatory on Identifier and Dimension components.
3. **`isStructuredBy` sits on the wrong class.** DDI-CDI defines `DataSet_isStructuredBy_DataStructure` on the logical **DataSet**. CDIF puts `cdi:isStructuredBy` on `schema:DataDownload`, which corresponds to the physical **PhysicalDataSet** (the class CDIF uses for TabularTextDataSet/StructuredDataSet).
4. **`cdif:` classes duplicate DDI-CDI classes.** All nine `cdif:` classes used in the schemas (PhysicalMapping, TextMapping, LocatorMapping, Key, PrimaryKey, ForeignKey, SentinelValueDomain, SubstantiveValueDomain, EnumerationDomain) exist in DDI-CDI under the same name. Typing a range object `cdif:SubstantiveValueDomain` under the DDI-CDI property `cdi:takesSubstantiveValuesFrom` (range `cdi:SubstantiveValueDomain`) breaks the property's range.
5. **The CDIF namespace policy is applied inconsistently.** Simplified attributes keep `cdi:` (`cdi:identifier` → schema:PropertyValue instead of DDI-CDI `Identifier`; `cdi:description`, `cdi:formatPattern`, `cdi:logicalExpression`, `cdi:regularExpression` → plain strings). Unchanged DDI-CDI associations get `cdif:` (`formats_InstanceVariable`, `isDescribedBy_StatisticsCollection`, `isDefinedBy_DescriptorVariable`, `uses_Concept`, value-domain `takesValuesFrom`). `simpleUnitOfMeasure` is `cdi:` on RepresentedVariable but `cdif:` on InstanceVariable, although it is the same inherited String attribute.
6. **Names and multiplicities deviate.** Examples: `cdif:index` should be PhysicalMapping.`position`; TextMapping uses `cdif:displayLabel` where the model has `mappingLabel`; `cdif:role` is single where the model has `role` 0..\*; VariableDescriptorComponent `refersTo` is 1..1 in the model but optional in CDIF, and `isDefinedBy_DescriptorVariable` is 0..1 in the model but required in CDIF. Model classes CDIF omits include `ReferenceVariable`, `DimensionGroup` (via `uses_DimensionGroup`), `PrimaryKeyComponent` and `ForeignKeyComponent`.

## 1 – Classes

All 24 `cdi:` classes the schemas use exist in the model. The issues are how CDIF attaches them, how it reads the generalization hierarchy, and nine `cdif:` classes that shadow model classes of the same name.

### 1.1 `cdi:` classes used by CDIF

| CDIF class | DDI-CDI package | Superclass in DDI-CDI | Used on (CDIF) | Note |
| --- | --- | --- | --- | --- |
| `InstanceVariable` | Conceptual | **RepresentedVariable** | `schema:PropertyValue` in `variableMeasured` | CDIF treats IV and RV as separate, linked nodes |
| `RepresentedVariable` | Conceptual | ConceptualVariable ← Concept | Component → variable | ✓ |
| `UnitType`, `Category` | Conceptual | Concept | `cdi:measures`, `cdi:for` | ✓ |
| `DataStructure` | DataDescription | **DataStructureComponent** (as modelled) | Value of `cdi:isStructuredBy` on DataDownload | Attached to the physical distribution; the model attaches it to `DataSet` |
| `WideDataStructure`, `LongDataStructure`, `DimensionalDataStructure` | …/Wide, /Long, /Dimensional | DataStructure | same | ✓. Dimensional lacks `uses_DimensionGroup` in CDIF |
| `DataStructureComponent` | …/Components | – | Abstract use (`cdi:qualifies` target) | Concrete (not abstract) in the model |
| `IdentifierComponent`, `MeasureComponent`, `AttributeComponent`, `DimensionComponent`, `VariableDescriptorComponent`, `VariableValueComponent` | …/Components | DataStructureComponent | Structure components | ✓. DimensionComponent lacks `categoricalAdditivity`, `isStructuredBy_ValueDomain` in CDIF |
| `ComponentPosition` | …/Components | – | Key members (`cdif:isComposedOf`) | **Misused**: in the model it orders components within a DataStructure (`DataStructure_has_ComponentPosition`) |
| `DescriptorVariable` | …/Long | **InstanceVariable** | `cdif:isDefinedBy_DescriptorVariable` | CDIF gives it only `cdif:name` + `cdif:hasValuesFrom`; the model lets it inherit all IV properties |
| `DescriptorValueDomain` | …/Long | SubstantiveValueDomain | `cdif:hasValuesFrom` | CDIF replaces the inherited `takesValuesFrom_EnumerationDomain` with a code → RV list |
| `TabularTextDataSet`, `StructuredDataSet` | FormatDescription | PhysicalDataSet | Extra `@type` on `schema:DataDownload` | ✓ (DataDownload ≈ PhysicalDataSet) |
| `Statistics`, `CategoryStatistics` | DataDescription | – / Statistics | `cdif:statistics`, `cdif:has_CategoryStatistics` | ✓ classes; links invented (§3) |
| `StatisticsCollection` | **FormatDescription** | – | `cdif:isDescribedBy_StatisticsCollection` | ✓ |
| `ValueAndConceptDescription` | Representations | – | `cdi:isDescribedBy` on value domains | ✓ (the IGs wrongly call it `cdif:`) |

### 1.2 Generalizations CDIF doesn't follow

- **InstanceVariable ⊆ RepresentedVariable ⊆ ConceptualVariable ⊆ Concept.** In DDI-CDI an InstanceVariable *is* a RepresentedVariable and inherits `describedUnitOfMeasure`, `hasIntendedDataType`, `simpleUnitOfMeasure`, `takesSubstantiveValuesFrom`, `takesSentinelValuesFrom`, `measures`, `unitOfMeasureKind`, `name`, `definition`, `displayLabel`, `externalDefinition` and `uses_Concept`. CDIF's exclusivity rule ("when `cdif:isDefinedBy_RepresentedVariable` is set these must not appear on the IV") inverts the model: it forbids properties that are native to the class. A separate shared RV for several IVs is a CDIF design choice. If kept, it should be a `cdif:` link explained as a profile extension, not presented as DDI-CDI.
- **DescriptorVariable ⊆ InstanceVariable.** CDIF's DescriptorVariable has only `cdif:name` and `cdif:hasValuesFrom` and is not typed as an InstanceVariable, so the descriptor column can't carry `physicalDataType`, physical mappings or statistics.
- **DescriptorValueDomain ⊆ SubstantiveValueDomain.** The model expresses the descriptor codes through the inherited `takesValuesFrom_EnumerationDomain`, with `ReferenceVariable` / `ReferenceValueDomain` for the value column. CDIF replaces this with a `cdif:takesValuesFrom` list of `{cdif:value, cdif:isDefinedBy → RV}` pairs and has no `ReferenceVariable`, although `cdif:role` lists "ReferenceVariable".
- **DataStructure ⊆ DataStructureComponent.** In this XMI, `DataStructure` has a generalization to `DataStructureComponent`. CDIF doesn't reflect this, rightly in our view: it looks like a defect in the 1.1b model and is worth raising with the DDI-CDI team.

### 1.3 `cdif:` classes that shadow DDI-CDI classes

| `cdif:` class | DDI-CDI class of the same name | Difference in CDIF | Assessment |
| --- | --- | --- | --- |
| `PhysicalMapping`, `TextMapping`, `LocatorMapping` | FormatDescription (TextMapping/LocatorMapping ⊆ PhysicalMapping) | `cdif:index` for `position`, `cdif:format` string for CVE, adds `cdif:physicalDataType`, TextMapping `cdif:displayLabel` for `mappingLabel` | Mostly the model's own structure. Use `cdi:` types and `cdif:` only for the simplified attributes |
| `SubstantiveValueDomain`, `SentinelValueDomain` | Representations, ⊆ ValueDomain | `displayLabel` simplified to one string; `recommendedDataType` as xsd strings; drops `identifier`, `platformType`, `takesConceptsFrom_*` | Same class. Typing it `cdif:` breaks the range of `cdi:takesSubstantiveValuesFrom` / `takesSentinelValuesFrom` |
| `EnumerationDomain` | Representations | `cdif:references` to a SKOS ConceptScheme instead of `references_CategorySet`; `schema:name` instead of `name` (ObjectName) | Substituted range justifies a `cdif:` *property*, not a new class |
| `PrimaryKey`, `ForeignKey` | DataDescription/Components | Members are ComponentPositions over variables instead of PrimaryKeyComponent / ForeignKeyComponent over components | Structurally different. Either adopt the DDI-CDI pattern or rename them so they don't shadow it |
| `Key` (DD) | DataDescription: **data-instance key** (`identifies_DataPoint` 1..\*, `has_KeyMember`) | Used as a key *definition* (list of variables) attached to the Dataset | Semantic clash with the same local name. The closest model match is `KeyDefinition` or PrimaryKey |

## 2 – `cdi:` properties: existence, owner, type and multiplicity

Of the `cdi:` properties checked, most exist on the right class (directly or inherited). The table in 2.2 lists every deviation.

### 2.1 Exact or acceptable matches

- **TabularTextDataSet (DD), 20/20 attributes:** `arrayBase`, `commentPrefix`, `delimiter`, `escapeCharacter`, `hasHeader`, `headerIsCaseSensitive`, `headerRowCount`, `isDelimited`, `isFixedWidth`, `lineTerminator` (0..\* → array), `nullSequence`, `quoteCharacter`, `skipBlankRows`, `skipDataColumns`, `skipInitialSpace`, `skipRows`, `tableDirection`, `textDirection`, `treatConsecutiveDelimitersAsOne`, `trim`. The three enumerations match the model literally: TrimValues {Both, End, Neither, Start}, TableDirectionValues {Auto, Ltr, Rtl}, TextDirectionValues {Auto, Inherit, Ltr, Rtl}. Only DD declares these; the Manifest's `csvw:` equivalents (see the schema report) have no DDI-CDI basis.
- **PhysicalDataSet (DD distribution):** `characterSet` ✓, `fingerprint` → DataFingerprint {`value`, `algorithmSpecification`, `algorithmVersion`, `typeOfFingerprint`} ✓.
- **PhysicalMapping:** `decimalPositions`, `defaultValue`, `isRequired`, `maximumLength`, `minimumLength`, `nullSequence`, `numberPattern`, `scale` ✓. **TextMapping:** `length`, `defaultDecimalSeparator`, `defaultDigitGroupSeparator` ✓. **LocatorMapping:** `locator` (1..1, required in CDIF too) ✓.
- **ValueAndConceptDescription:** all 10 attributes exist. `classificationLevel` uses exactly the CategoryRelationCode literals {Continuous, Interval, Nominal, Ordinal, Ratio}. Type simplifications are listed in §3.
- **RepresentedVariable / ConceptualVariable / Concept:** `describedUnitOfMeasure`, `hasIntendedDataType`, `simpleUnitOfMeasure`, `unitOfMeasureKind`, `externalDefinition`, `measures` (→ UnitType ✓), `takesSentinelValuesFrom` (0..\* → array ✓), `takesSubstantiveValuesFrom` (0..1 → single ✓; the DD IG's "array" is wrong).
- **InstanceVariable:** `function` (0..\* array ✓), `platformType`, `source` (Reference), `isDescribedBy_StatisticsCollection` ✓.
- **Statistics family:** `statistic` → Statistic {`content`, `computationBase`, `isWeighted`, `typeOfNumericValue`} ✓, `typeOfStatistic`, `hasWeight` (Statistics and StatisticsCollection) ✓, CategoryStatistics `for` → Category ✓.
- **DataStructure:** `has_DataStructureComponent`, `has_PrimaryKey` (0..1), `has_ForeignKey` (0..*) ✓ as association roles. **AttributeComponent** `qualifies` → DataStructureComponent ✓. **DataStructureComponent** `semantic` (0..*), `identifier` exist (type: §2.2). **VariableDescriptorComponent** `refersTo` → VariableValueComponent ✓ (multiplicity: §2.2). **ComponentPosition** `value` (Integer 1..1) and `indexes` exist (use: §2.2).

### 2.2 Deviations

| CDIF property (class) | DDI-CDI model | CDIF schema | Kind |
| --- | --- | --- | --- |
| `cdi:isStructuredBy` (on `schema:DataDownload`) | `DataSet_isStructuredBy_DataStructure` on the logical **DataSet** (0..\*) | On the physical distribution, single value | Wrong owner |
| `cdi:has_PrimaryKey` / `cdi:has_ForeignKey` range | `cdi:PrimaryKey` / `cdi:ForeignKey` | `cdif:PrimaryKey` / `cdif:ForeignKey` | Range retyped |
| `cdif:isComposedOf` (PrimaryKey, ForeignKey) | `isComposedOf_PrimaryKeyComponent` / `_ForeignKeyComponent` (1..\*); components `correspondsTo` a DataStructureComponent | Items are `cdi:ComponentPosition` | Different structure |
| `cdi:indexes` (ComponentPosition in keys) | `indexes_DataStructureComponent` (0..1) | Points to InstanceVariable / RepresentedVariable; required in PK | Wrong range |
| `cdif:references` (ForeignKey) | `ForeignKeyComponent.references_PrimaryKeyComponent` (per member, 1..1) | One reference from the whole key to a PrimaryKey | Different level |
| `cdif:isComposedOf` (DD `cdif:Key`) | `Key` has `has_KeyMember` (values) and `identifies_DataPoint`; no `isComposedOf` | List of ComponentPositions over InstanceVariables | Name clash, other semantics |
| `cdif:hasPrimaryKey` (on `schema:Dataset`) | `DataSet_has_Key` (data-instance keys); key definitions hang off DataStructure | Dataset-level key definition | No counterpart |
| `cdif:isDefinedBy_Variable` (all components) | `DataStructureComponent_isDefinedBy_RepresentedVariable` (0..1) | Renamed; also allows InstanceVariable; required on Identifier and Dimension | Renamed, widened, tightened |
| `cdif:isDefinedBy_RepresentedVariable` (InstanceVariable) | None: IV *is* an RV | Link IV → RV | Not in model |
| `cdi:qualifies` (InstanceVariable) | Only `AttributeComponent_qualifies_DataStructureComponent` | On the variable, pointing to a variable | Wrong owner, `cdi:` term not in model |
| `cdif:isDefinedBy_DescriptorVariable` (VariableDescriptorComponent) | 0..1 | Required | Multiplicity |
| `cdi:refersTo` (VariableDescriptorComponent) | **1..1** | Optional | Multiplicity |
| `cdif:hasValuesFrom` (DescriptorVariable) | `takesSubstantiveValuesFrom_DescriptorValueDomain` (inherited role name) | New name | Renamed |
| `cdif:takesValuesFrom` (DescriptorValueDomain) | Inherited `takesValuesFrom_EnumerationDomain` | List of `{cdif:value, cdif:isDefinedBy → RV}` | Different structure |
| `cdif:index` (PhysicalMapping) | `position` (Integer 0..1) | `cdif:index` | Renamed |
| `cdif:physicalDataType` (PhysicalMapping) | Only on InstanceVariable | Also on the mapping | Not in model for this class |
| `cdif:displayLabel` (TextMapping) | `mappingLabel` (LabelForDisplay 0..\*) | Array of strings | Renamed |
| `cdif:hasPhysicalMapping` (DataDownload) | `PhysicalDataSet_has_PhysicalMapping` (0..\*) | camelCase `hasPhysicalMapping`, `cdif:` | Renamed |
| `cdif:role` (InstanceVariable) | `role`: ControlledVocabularyEntry **0..**\* | One enum value | Multiplicity, type |
| `cdi:identifier` (components, RV, UnitType) | `Identifier` data type (`uri`, `ddiIdentifier`, `nonDdiIdentifier`, …) | `schema:PropertyValue` object | Type substituted under `cdi:` |
| `cdi:semantic` (components) | PairedControlledVocabularyEntry (`term` 1..1, `extent`) | DefinedTerm / concept / string | Type substituted under `cdi:` |
| `cdi:typeOfStatistic`, `cdi:function`, `cdi:platformType`, `cdi:describedUnitOfMeasure`, `cdi:hasIntendedDataType`, `cdi:unitOfMeasureKind` | ControlledVocabularyEntry | DefinedTerm / concept / `{@id}` / string | Type substituted under `cdi:` (systematic) |
| `cdi:externalDefinition` | Reference data type | `cdif:Reference` object | ✓ equivalent, but typed with a `cdif:` name |
| `cdi:isDescribedBy` (value domains) | `isDescribedBy_ValueAndConceptDescription` | ✓ | Short role form (see 2.3) |
| Required in CDIF, optional in the model | `ComponentPosition.indexes` 0..1, `CategoryStatistics.for` 0..1, `Statistics.statistic` 0..\*, `EnumerationDomain.references_CategorySet` 0..1 | Required | Tightened (acceptable in a profile) |
| Optional in CDIF, required in the model | `TabularTextDataSet.isDelimited` / `isFixedWidth` **1..1** | Optional with defaults (DD) | Loosened |

### 2.3 Association naming

The XMI names associations `Owner_role_Target` (e.g. `RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain`). CDIF uses three different short forms:

| Form | Examples |
| --- | --- |
| role only | `cdi:takesSentinelValuesFrom`, `cdi:takesSubstantiveValuesFrom`, `cdi:qualifies`, `cdi:for`, `cdi:hasWeight`, `cdi:isDescribedBy`, `cdi:measures`, `cdi:refersTo`, `cdi:indexes`, `cdi:isStructuredBy` |
| role\_Target | `cdi:has_DataStructureComponent`, `cdi:has_PrimaryKey`, `cdi:has_ForeignKey`, `cdif:isDescribedBy_StatisticsCollection`, `cdif:formats_InstanceVariable`, `cdif:isDefinedBy_DescriptorVariable`, `cdif:uses_Concept` |
| camelCase / renamed | `cdif:hasPhysicalMapping`, `cdif:hasValuesFrom`, `cdif:isComposedOf`, `cdif:isDefinedBy_Variable` |

Only one of these can match the RDF property IRIs of the DDI-CDI release. The XMI doesn't fix them, so check them against the DDI-CDI RDF/JSON-LD artefacts and apply one rule throughout.

## 3 – `cdif:` terms that replace or extend DDI-CDI

The schemas state a policy (in DD's `cdif:encoding` description and the DD IG): a DDI-CDI attribute whose structured type is simplified to a plain string moves to `cdif:`. Measured against the model, about half of the `cdif:` terms follow this policy, a quarter rename unchanged DDI-CDI terms, and a quarter are genuine CDIF extensions. Meanwhile, several simplified terms stay in `cdi:`.

### 3.1 Consistent with the policy (type simplified)

| `cdif:` term | DDI-CDI original | Simplification |
| --- | --- | --- |
| `cdif:name` (RV, UnitType, Category, MeasureComponent, DescriptorVariable) | `name`: ObjectName 0..\* | string array |
| `cdif:definition`, `cdif:descriptiveText`, `cdif:purpose` | InternationalString | string |
| `cdif:displayLabel` (RV, UnitType, Category) | `displayLabel`: LabelForDisplay 0..\* | string array |
| `cdif:displayLabel` (value domains) | `displayLabel`: LabelForDisplay **0..**\* | **single** string (multiplicity also reduced) |
| `cdif:recommendedDataType` | ControlledVocabularyEntry 0..\* | array of xsd type strings |
| `cdif:physicalDataType` (InstanceVariable), `cdif:role`, `cdif:format`, `cdif:encoding` | ControlledVocabularyEntry | string / enum |
| `cdif:identifier` (EnumerationDomain) | Identifier | schema:PropertyValue |
| `cdif:references` (EnumerationDomain) | `references_CategorySet` | SKOS ConceptScheme (CDIF codelist) |

### 3.2 Unchanged DDI-CDI terms renamed into `cdif:` (not covered by the policy)

| `cdif:` term | Identical DDI-CDI term |
| --- | --- |
| `cdif:formats_InstanceVariable` | `PhysicalMapping_formats_InstanceVariable` |
| `cdif:isDescribedBy_StatisticsCollection` | `InstanceVariable_isDescribedBy_StatisticsCollection` |
| `cdif:isDefinedBy_DescriptorVariable` | `VariableDescriptorComponent_isDefinedBy_DescriptorVariable` |
| `cdif:uses_Concept` (RV, UnitType) and `cdif:uses` (IV) | `Concept_uses_Concept`: one DDI-CDI association, two CDIF IRIs |
| `cdif:takesValuesFrom` (value domains) | `SubstantiveValueDomain_` / `SentinelValueDomain_takesValuesFrom_EnumerationDomain` |
| `cdif:simpleUnitOfMeasure` (IV) | `RepresentedVariable.simpleUnitOfMeasure` (String), which CDIF writes as `cdi:simpleUnitOfMeasure` on RV |
| `cdif:hasPhysicalMapping` | `PhysicalDataSet_has_PhysicalMapping` |
| `cdif:index` | `PhysicalMapping.position` (Integer) |
| `cdif:displayLabel` (TextMapping) | `TextMapping.mappingLabel` |
| Nine `cdif:` classes | Same-named DDI-CDI classes (§1.3) |

### 3.3 Simplified, but kept in `cdi:` (contrary to the policy)

| `cdi:` term | DDI-CDI type | CDIF value |
| --- | --- | --- |
| `cdi:identifier` (components, RV, UnitType) | Identifier | schema:PropertyValue |
| `cdi:description` (ValueAndConceptDescription) | InternationalString | string |
| `cdi:formatPattern`, `cdi:logicalExpression` | ControlledVocabularyEntry | string |
| `cdi:regularExpression` | TypedString | string |
| `cdi:semantic` | PairedControlledVocabularyEntry | DefinedTerm / concept / string |
| `cdi:typeOfStatistic`, `cdi:function`, `cdi:platformType`, `cdi:describedUnitOfMeasure`, `cdi:hasIntendedDataType`, `cdi:unitOfMeasureKind` | ControlledVocabularyEntry | DefinedTerm / concept / `{@id}` / string |

The last row is a consistent and sensible mapping (a DefinedTerm or SKOS concept carries what a ControlledVocabularyEntry carries). It should be documented once as a CDIF rule for CVE-typed attributes, rather than left to contradict the policy term by term.

### 3.4 Genuine CDIF extensions (no DDI-CDI counterpart)

| `cdif:` term | Purpose in CDIF | Relation to the model |
| --- | --- | --- |
| `cdif:statistics` (Dataset) | Dataset-level statistics | No DataSet → Statistics association |
| `cdif:has_Statistics` (StatisticsCollection) | Collection → its Statistics | The model has the **inverse**, `Statistics_has_StatisticsCollection` (0..1). Use the model direction or declare `owl:inverseOf` |
| `cdif:has_CategoryStatistics` (Statistics) | Bundle → per-category statistics | CategoryStatistics ⊆ Statistics in the model; no containment association |
| `cdif:appliesTo`, `cdif:indexedBy` | Which variable(s) statistics describe / index | Not in the model (labelled "CDIF addition" in the schema; good) |
| `cdif:isDefinedBy_RepresentedVariable` (IV) | Share one RV across IVs | Contradicts IV ⊆ RV (§1.2) |
| `cdif:isDefinedBy_Variable` | Component → RV or IV | Widened rename of `isDefinedBy_RepresentedVariable` |
| `cdif:hasPrimaryKey`, `cdif:Key`, `cdif:isComposedOf`, `cdif:references` (FK) | Key definitions | Parallel to the model's key pattern (§2.2) |
| `cdif:hasValuesFrom`, DescriptorValueDomain `cdif:value` / `cdif:isDefinedBy` | Long-format descriptor codes | Replaces the model's Descriptor/Reference variable pattern |
| `cdif:physicalDataType` on PhysicalMapping | Per-column physical type | Model has it only on InstanceVariable |

## Recommendations

| Priority | Action | Resolves |
| --- | --- | --- |
| 1 | Adopt the DDI-CDI key pattern: `cdi:PrimaryKey isComposedOf cdi:PrimaryKeyComponent correspondsTo` a DataStructureComponent; ForeignKeyComponent `references` a PrimaryKeyComponent. Keep ComponentPosition for ordering components only. Rename DD's `cdif:Key` (e.g. to a profile of `KeyDefinition` / PrimaryKey) so it no longer collides with DDI-CDI `Key` | §1.3, §2.2 |
| 2 | Model InstanceVariable as a subclass of RepresentedVariable: allow the inherited RV properties on the IV. If shared RVs are needed, keep the IV→RV link as an explicitly documented CDIF extension, and drop or relax the exclusivity rule | §1.2 |
| 3 | Attach `cdi:isStructuredBy` to the dataset (the DDI-CDI DataSet), or introduce a `cdif:` property for distribution → structure and document how it maps to `DataSet_isStructuredBy_DataStructure` | §2.2 |
| 4 | Use `cdi:` class IRIs for the nine shadowed classes (PhysicalMapping family, value domains, EnumerationDomain, PrimaryKey, ForeignKey). Express CDIF restrictions as profile constraints, not new classes. This also restores the ranges of `cdi:takes…ValuesFrom` and `cdi:has_PrimaryKey` | §1.3 |
| 5 | Apply the namespace policy mechanically: `cdif:` exactly where the type or semantics change; `cdi:` for everything identical (`formats_InstanceVariable`, `isDescribedBy_StatisticsCollection`, `isDefinedBy_DescriptorVariable`, `uses_Concept`, value-domain `takesValuesFrom`, `simpleUnitOfMeasure`, `position`, `mappingLabel`). Write down the CVE → DefinedTerm/concept and Identifier → PropertyValue rules as general CDIF mappings | §3 |
| 6 | Pick one association-naming rule that matches the DDI-CDI RDF/JSON-LD property IRIs, and apply it to all `cdi:` association properties | §2.3 |
| 7 | Fix the multiplicities: `refersTo` required and `isDefinedBy_DescriptorVariable` optional on VariableDescriptorComponent; `role` repeatable; `isDelimited`/`isFixedWidth` required on TabularTextDataSet; value-domain `displayLabel` repeatable | §2.2 |
| 8 | Use the DDI-CDI long-format pattern (DescriptorVariable ⊆ InstanceVariable, DescriptorValueDomain via `takesValuesFrom_EnumerationDomain`, ReferenceVariable / ReferenceValueDomain), or document the CDIF alternative as an extension. Add `uses_DimensionGroup` and the DimensionComponent attributes if dimensional data is in scope | §1.2, §2.2 |
| 9 | Reverse `cdif:has_Statistics` to the model's `Statistics_has_StatisticsCollection`, or declare it as its inverse | §3.4 |
| 10 | Raise with the DDI-CDI maintainers: the `DataStructure → DataStructureComponent` generalization in this XMI | §1.2 |

The Manifest's `csvw:` tabular properties should be replaced by the DD's `cdi:` properties, which match the model exactly (§2.1). This also resolves the cross-profile divergence noted in the schema review.
