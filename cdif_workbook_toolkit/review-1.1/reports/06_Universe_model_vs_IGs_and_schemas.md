# CDIF Universe UML Model (draft) vs Implementation Guides and JSON Schemas

Nov 22, 2026 · @Joachim Wackerow

## Summary

The draft model (`cdif-universe.xmi`) is a good basis for a single-source approach: it has one pool of 75 classifiers in 11 namespace packages, eight profiles that reuse the pool through 118 Dependencies, and RST-ready documentation on almost every class. As it stands, though, it cannot yet generate artifacts that match either the implementation guides (IGs) or the JSON Schemas. Three kinds of problems stand out.

**1. Structural gaps that block generation.**

- **Profile restriction is lost.** Only 4 of 118 dependencies carry `@selected-attributes`. Every other dependency imports the whole universe class, so a generated Core schema for `cdif.Dataset` would also contain `cdif:statistics`, `cdif:hasPrimaryKey` and the provenance properties.
- **Property names are wrong.** Association ends have no role names; the property name is encoded in the association name (e.g. `Dataset_schema:variableMeasured_InstanceVariable`). Only 37 of 134 association names carry a prefix. Attributes without a prefix inherit the namespace of their package, so 22 schema.org properties of `cdif.Dataset` would serialize as `cdif:name`, `cdif:identifier` and so on instead of `schema:name`.
- **Choices are split into parallel associations.** Union ranges (Person or Organization, DataDownload or WebAPI, EnumerationDomain or ConceptScheme) are modelled as separate associations with the same property name, each with its own multiplicity. The combined cardinality is therefore wrong; for example, `distribution` allows at most one DataDownload and one WebAPI.

**2. Content mismatches.** Section 2.1 lists 21 mismatches with the IGs; section 3.2 lists property-level differences with the schemas for 29 classes or class groups. The largest clusters:

- **InstanceVariable** lacks the ten schema.org properties the schemas give a variable (`schema:name`, `propertyID`, `description`, `alternateName`, `unitText`, `unitCode`, `minValue`, `maxValue`, `measurementTechnique`, `url`).
- **TabularTextDataSet** types all 18 attributes as String and uses `cdif:` instead of `csvw:`/`cdi:`.
- **Statistics** is modelled as a String.
- **Keys** omit `ComponentPosition`.
- **Typing bugs:** TextMapping, Organization `name` and DefinedTerm `name` point to the wrong types. RepresentedVariable `cdi:measures` points to RepresentedVariable; it follows a DataStructure IG entry that contradicts the IG's own UnitType section, the schemas and DDI-CDI, which all say UnitType.

**3. Content the model has but the artifacts don't, and the reverse.**

- The model has a whole profile, **CDIFProvenance**, with no IG or schema among the files provided; the CDIF book lists the Provenance profile as under development. The model also has classes that no property points to: Contributor and AgentInRole (two copies of the `schema:Role` pattern, which the Core schema allows for `contributor`), AdditionalProperty and StructuredDataSet.
- The model lacks Discovery's `spatialCoverage`, `temporalCoverage`, `measurementTechnique` and `dqv:hasQualityMeasurement` on Dataset, Manifest's `hasPart`, and CatalogRecord's `schema:` typing.

The IGs are often closer to the model than the schemas are, because many model names are IG-derived (`isDefinedBy_RepresentedVariable`, `cdi:references`, `startedBy`/`finishedBy`, `DimensionGroup`, PrimaryKey without ComponentPosition). Before the model is fixed, a decision is needed on which artifact is normative where the IG and the schema disagree. The model should then become that normative source.

**Top recommendations:**

- Use named, navigable association ends as the property name.
- Put the namespace on packages, or on a «rdfProperty» tagged value, instead of in names.
- Express profile restriction with a UML profile (a «cdifProfile» Dependency with tagged values, or a redefining subclass per profile).
- Use one association with a union target (abstract supertype or «choice» stereotype) instead of parallel associations.
- Replace String placeholders with real datatypes and enumerations.
- Move `:choiceConstraints:` and conditional rules into OCL constraints.

## 1. Model structure and the two workarounds

### 1.1 Packages and namespaces

CDIFUniverse holds 11 packages, one per vocabulary. Each package carries a `PackageInformation` DataType whose attribute defaults record the RDF prefix and namespace IRI. This is a sound idea that a generator can read for the JSON-LD `@context`. The defaults have gaps:

| Package | rdfNamespacePrefix | rdfNamespaceUri | Issue |
| --- | --- | --- | --- |
| XMLSchemaDataTypes | `XMLSchemaDataTypes` | – | Prefix should be `xsd`, IRI `http://www.w3.org/2001/XMLSchema#`. |
| Common | – | – | Holds LanguageTaggedValue and ObjectReference, which are JSON-LD constructs (`@value`/`@language`, `@id`), not RDF classes. Mark it «nonRdf» so generators don't emit a type for it. |
| DDICDI | `cdi` | `http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/` | The schemas use 1.0 too. Note it explicitly, because the reference model checked earlier was 1.1b. |
| all |  |  | `fieldLevelDocumentationUri` is empty everywhere, so RST cross-links can't be generated yet. `rdfPrefix`/`rdfNamespace` duplicate `rdfNamespacePrefix`/`rdfNamespaceUri`; keep one pair. |

Namespaces used by the schemas but with no package: **prov**, **dcterms**, **csvw** and **geosparql**. The model writes `prov:wasGeneratedBy` as a prefixed attribute on Dataset, `dcterms:conformsTo` on DataDownload and `geosparql:asWKT`/`geosparql:crs` on SimpleFeature, with no package that declares their IRIs.

**Package placement does not follow the RDF type.** Every class's package decides its default prefix, so misplacement turns directly into wrong IRIs:

- `cdif.Dataset` sits in CDIF, but the root of every Dataset profile is a `schema:Dataset` (Core requires its `@type` to contain `schema:Dataset`; the other Dataset profiles build on Core).
- `dcat.CatalogRecord` sits in DCAT, and all its unprefixed properties would become `dcat:about`, `dcat:maintainer`, `dcat:sdDatePublished`. The schemas use `schema:about` etc., and type the record as `schema:Dataset`, with `dcat:CatalogRecord` only in `additionalType`.
- InstanceVariable, RepresentedVariable, UnitType, ValueAndConceptDescription, TabularTextDataSet, StructuredDataSet and the six component classes sit in CDIF, but are `cdi:` types in the schemas.
- SentinelValueDomain and SubstantiveValueDomain sit in DDICDI, but are `cdif:` types in the schemas.
- `schema.Identifier` is not a schema.org class; it is CDIF's name for `schema:PropertyValue` used as an identifier.
- `cdif.LinkRole` should be `schema:LinkRole`.

The model mixes two meanings of “package”: the vocabulary that owns the term, and CDIF's profile of that term. Separate them. Keep the package as the vocabulary of the **class IRI**. Where CDIF narrows a foreign class (e.g. “InstanceVariable = cdi:InstanceVariable + schema:PropertyValue”), model a CDIF class that *specializes or co-types* the foreign classes and carries an explicit `rdfTypes` tagged value.

### 1.2 Abstract supertypes

The abstract classes AbstractDataSet, AbstractDistribution, AbstractGeometry, AbstractMapping, Agent and CdifConceptOrTerm are CDIF additions (AbstractDataSet mirrors the abstract `cdi:PhysicalDataSet`; Agent is named after `cdi:Agent`). DataStructureComponent and DataStructure come from DDI-CDI, where both are concrete. Used as *union* types, they are what a generator needs for `anyOf`/`oneOf` and `sh:or`. They are underused, though: most union-valued properties are still modelled as parallel associations (sections 3.1 and 4.2). Their union role is documented only in prose: CdifConceptOrTerm “can be an object reference, a schema:DefinedTerm, or a skos:Concept”, and DataStructureComponent instances “are always typed as one of the concrete subtypes”. A stereotype such as «union» would make that machine-readable, so generators know not to emit `@type` for them.

### 1.3 Profiles and Dependencies

| Profile | Deps | IG | Schema | Note |
| --- | --- | --- | --- | --- |
| Core | 21 | yes | yes | Includes Contributor (the IG's `schema:Role` type for contributors), but no property points to it. |
| Discovery | 13 | yes | yes | The only `variableMeasured` end (Dataset → InstanceVariable) targets a class Discovery doesn't depend on; Discovery's schema types `variableMeasured` as `schema:PropertyValue` or `schema:PropertyValueSpecification`. |
| DataDescription | 23 | yes | yes |  |
| DataStructure | 33 | yes | yes | Includes DimensionGroup (IG only) and CatalogRecord. |
| Manifest | 7 | yes | yes | No Dependency on TabularTextDataSet or StructuredDataSet, although the Manifest schema uses both. |
| ConceptScheme | 5 | yes | yes |  |
| Codelist | 5 | yes | yes | Identical dependency set to ConceptScheme; they differ only by the one `@selected-attributes` note. |
| **Provenance** | 11 | **no** | **no** | Uses AdditionalProperty, AgentInRole and `prov:wasGeneratedBy`. The CDIF book lists the Provenance profile as under development; mark it «draft». |

Universe classes that no profile depends on: **TabularTextDataSet, StructuredDataSet, AbstractDataSet** and the four XSD datatypes. Classes that nothing references (no incoming association, not a superclass): Contributor, AdditionalProperty, AgentInRole, UnitType, QualityMeasurement, GeoCoordinates, GeoShape, SimpleFeature, ProperInterval, MediaObject, TabularTextDataSet and StructuredDataSet. Some of these are reachable in the schemas, for example `spatialCoverage` to GeoShape, `temporalCoverage` to ProperInterval, `hasPart` to MediaObject, `cdi:measures` to UnitType and `dqv:hasQualityMeasurement`. The missing associations are therefore model gaps, not dead classes.

A Dependency says only *that* a profile uses a class, not *which* properties, with what cardinality, or which class is the profile's **root**. A generator needs all three.

### 1.4 Workaround 1: prefixes in attribute names

- **Half consistent.** Every prefix that appears differs from the owning class's package, on attributes and association names alike (37 of 134 association names carry one). The converse fails: many foreign-namespace properties carry no prefix, e.g. the 22 schema.org properties of `cdif.Dataset`, all 7 properties of `dcat.CatalogRecord`, the csvw/cdi attributes of TabularTextDataSet, and `description` on `time.ProperInterval`. These are the classes whose package doesn't match the namespace of their properties (section 1.1).
- **Fragile.** A colon in a UML name is not a valid identifier in pydantic, Java (Acceleo/QVTo), or OCL. Every generator must split and re-map names, and OCL constraints can't reference those properties without quoting.
- **Ambiguous.** Nothing prevents two properties with the same local name in different namespaces on one class (e.g. `cdi:identifier` and `schema:identifier`); they would become two UML attributes whose names differ only in the prefix. No class has such a pair today.

*Suggestion:* use a small UML profile with a stereotype «rdfProperty» on Property, with tagged values `namespace` (a reference to a package or its PackageInformation) and `localName`. The UML name stays a clean identifier, e.g. `variableMeasured`. If a stereotype is not wanted, keep the prefix but make it mandatory on **every** property, so the rule is mechanical.

### 1.5 Workaround 2: `@selected-attributes` in Dependency comments

- **Coverage.** Only 4 of 118 dependencies use it: ConceptScheme→ConceptScheme, Core→Person, Core→Organization, and Provenance→Dataset (`prov:wasGeneratedBy` only). All other dependencies implicitly select **every** attribute, so profiles that share a class can't differ. For example, Core, Discovery, DataDescription and Manifest all depend on the full `cdif.Dataset`.
- **Insufficient expressiveness.** It can't express a cardinality change (e.g. `variableMeasured` optional in Discovery, required in DataDescription), a narrowed range (DataDescription types `variableMeasured` as InstanceVariable, Discovery as PropertyValue), or additional `@type`s. These are exactly the per-profile differences found in the schema comparisons.
- **Not checkable.** Names are free text. `schema:identifier` is written with a prefix, `prefLabel` without, and nothing validates them against the class.
- **Inheritance is unclear.** Person and Organization select `alternateName, description, sameAs`. Does that exclude `name` and `identifier`, or are inherited/required attributes implied?

*Suggestion:* replace the comment with modelling that a tool can check. Two options:

1. **Stereotyped Dependency** «cdifUses» with tagged values `selected: Property[*]` (real references, not text), `root: Boolean`, and an optional `overrides` list of (property, lower, upper, type).
2. **Profile subclass per profile.** For example, `CoreDataset` in package CDIFCore specializes `cdif.Dataset`, using `{redefines}` to tighten multiplicities and types and `{subsets}`/omission to select. This is standard UML, works in Papyrus and EA, and maps directly to `allOf` + `$ref` in JSON Schema, `sh:node` in SHACL, and subclassing in pydantic.

Option 2 is the more robust single-source design: each generated artifact (schema, frame, SHACL shape, pydantic model, RST page) is the transitive closure from one profile root class.

### 1.6 Documentation

- The class comments are already RST (headings, `**CDIF** Definition`, `**Original (...)**`), which suits Sphinx.
- Generation-pipeline notes leak into the docs, e.g. `config: ddi-cdi2cdifCore_mapping.json`, `[Confirmed: DataType ...]`, “PROPOSED, not a confirmed addition - see cdif-authors-questions.md” on AbstractDataSet, and “NOTE: this class has NO heading of its own anywhere in the Codelist IG” on skos.Concept. Move these to a separate tagged value (e.g. `sourceNote`) so they don't end up in published docs.
- Four classes have empty comments: **InstanceVariable** (the central class of DataDescription), LabeledLink, Action and SimpleFeature.
- `:choiceConstraints:` in MonetaryGrant and Person comments are rules hidden in prose. They should be OCL `ownedRule`s (section 4).
- Profile package comments say “IG-derived; from \<IG guide: …>”, with an unresolved placeholder.

## 2. Level 1: model vs implementation guides

The profile packages state they are “IG-derived”, and many model choices do follow the IG text exactly, including where the IG differs from the schema. The table below lists the places where the model **departs from the IG**. Where the model follows the IG but the IG itself is questionable, it is marked “IG issue”.

### 2.1 Mismatches

| # | Profile / class | Property | IG says | Model has | Kind |
| --- | --- | --- | --- | --- | --- |
| 1 | Core / Dataset | `identifier` | Required; string.uri **or** PropertyValue | `XsdAnyUri [1]` | type: PropertyValue option missing |
| 2 | Core / Dataset | `distribution` | Required if no `url`; DataDownload or WebAPI (the IG doesn't say repeatable; the schema makes it an array) | two associations, DataDownload \[0..1\] and WebAPI \[0..1\] | union split; conditional rule missing |
| 3 | Core / Dataset | `version` | string or number | `Real` | type |
| 4 | Core / Dataset | `prov:wasGeneratedBy` | `prov:Activity` with `prov:used` (string or object reference) | `ObjectReference [0..*]` | structure: no Activity class |
| 5 | Core / Dataset | `subjectOf` | one CatalogRecord (the metadata record) | **two** required associations, to Dataset \[1\] and to CatalogRecord \[1\] | duplicate; Dataset→Dataset is spurious |
| 6 | Core / WebAPI | `termsOfService` | Required, repeatable; string or LabeledLink | `LabeledLink [1..*]` | string option missing |
| 7 | Core / Organization | `name` | string | association to Organization | bug |
| 8 | Core / DefinedTerm | `name` | string | type `Identifier` | bug |
| 9 | Core / CatalogRecord | `additionalType` | IRIs incl. `dcat:CatalogRecord` | `DefinedTerm [1..*]` | type |
| 10 | Core / CatalogRecord | `conformsTo` | object references to profile IRIs | `String [1..*]` | type; namespace should be dcterms |
| 11 | Codelist / skos:Concept | `skos:broader` | **conditional**: required only if the concept is the target of `skos:narrower`; top concepts must **not** have it | `[1..*]` (always required) | cardinality; needs OCL |
| 12 | ConceptScheme / ConceptScheme | `schema:identifier` | string or PropertyValue | `String [1]` | type |
| 13 | DataDescription / Dataset | `variableMeasured` | co-typed `schema:PropertyValue` **and** `cdi:InstanceVariable` | InstanceVariable \[0..1\]; the class has no PropertyValue facet | cardinality; type |
| 14 | Core / Dataset | `creator` | an ordered “List of” object reference, Person or Organization (the schema uses `@list`) | two unordered ends, Person `[0..*]` and Organization `[0..*]` | order lost; union split |
| 15 | DataDescription / CategoryStatistics | `cdi:statistic` | Statistic value objects, inline or reference, repeatable | `ObjectReference [0..1]` | structure; cardinality |
| 16 | DataDescription / Statistics | `cdi:Statistic` | `cdi:Statistic` (capitalized; the schema says `cdi:statistic`): an ordered list of Statistic value objects | attribute `Statistic : String [0..1]` | type; cardinality; order (the capitalized name follows the IG: IG issue) |
| 17 | DataDescription / Dataset | `cdif:statistics` | Statistics, CategoryStatistics or StatisticsCollection, inline or `@id` | three parallel associations | union modelling (section 4.2) |
| 18 | DataDescription / TextMapping | `cdi:length`, `defaultDecimalSeparator`, `defaultDigitGroupSeparator` | integer / string | associations to TextMapping | bug |
| 19 | DataDescription / Dataset | `cdif:hasPrimaryKey` | a `cdif:Key`: an ordered set of InstanceVariables, each with a `cdi:value` position | association to PrimaryKey (`isComposedOf` → RepresentedVariable `[1..*]`); no Key class | type |
| 20 | DataStructure / DataStructure subtypes | `has` components | Wide/Long/Dimensional each have a characteristic set of components | each subtype **requires ≥1** of every component kind, e.g. Dimensional requires an AttributeComponent | over-constrained |
| 21 | Discovery / QualityMeasurement | `dqv:value` | string or DefinedTerm (the schema adds number) | `DefinedTerm [1]` | type; DQV defines `dqv:value` as an owl:DatatypeProperty, so a DefinedTerm object is itself a CDIF extension |

### 2.2 Places where the model follows the IG, but the IG is questionable

- **`dqv:ismeasurementOf`** (Discovery IG and model): the DQV term is `dqv:isMeasurementOf`, and the schema uses that spelling. The typo propagated into the model.
- **`time:startedBy` / `time:finishedBy`** (Discovery IG and model): OWL-Time defines no such properties. Its corresponding terms are the Allen relations `time:intervalStartedBy` / `time:intervalFinishedBy` between two proper intervals (here the dataset's interval and a named era), and the schema uses those. `time:hasBeginning` targets a `time:Instant` in the schema and in OWL-Time; the model points it directly at TimePosition, skipping the Instant node.
- **Keys without ComponentPosition** (DataStructure IG: “no intermediate ComponentPosition wrapper is used”): the model follows the IG, but both schemas use `cdi:ComponentPosition` wrappers with a `cdi:value` position, and so does the DataDescription IG for its `cdif:Key`. None of these is DDI-CDI's pattern: in DDI-CDI 1.1b a PrimaryKey `isComposedOf` PrimaryKeyComponents, each of which `correspondsTo` a DataStructureComponent, without positions; ComponentPosition there orders the components of a DataStructure. This is the clearest case where IGs and schemas must be reconciled first.
- **`cdif:isDefinedBy_RepresentedVariable`** and **`cdi:references`** (DataStructure IG and model) vs `cdif:isDefinedBy_Variable` and `cdif:references` in the schema. DDI-CDI has `DataStructureComponent_isDefinedBy_RepresentedVariable`, but no ForeignKey → PrimaryKey `references`: its `references` links a ForeignKeyComponent to a PrimaryKeyComponent.
- **DimensionGroup** is described in the DataStructure IG (5 mentions) and modelled, but no schema has it. DDI-CDI names the link `DimensionalDataStructure_uses_DimensionGroup`; the IG and model call it `has_DimensionGroup`.
- **`cdi:measures`** (DataStructure IG and model): the IG's RepresentedVariable entry says “inline object or `@id` reference to a `cdif:RepresentedVariable`”, while the IG's own UnitType section, the schemas and DDI-CDI (`ConceptualVariable_measures_UnitType`) say UnitType.
- **Structure variants** (DataStructure IG and model): the IG lets LongDataStructure inherit `cdi:has_ForeignKey`, which the Long schema omits; the Dimensional schema also admits IdentifierComponent, which the IG and model don't.

### 2.3 What the IGs cover that the model doesn't

- **Discovery**: the IG documents the value classes (QualityMeasurement, GeoCoordinates/GeoShape/SimpleFeature, ProperInterval/TimePosition), and the profile depends on all of them. The Dataset properties that carry them (`spatialCoverage` with `schema:Place`, `temporalCoverage`, `measurementTechnique`, `dqv:hasQualityMeasurement`) appear only in the schema, not as IG headings. The model has no association from Dataset to any of these classes, so they are unreachable; `schema:Place` has no class at all.
- **Manifest**: `hasPart` (MediaObject), and the `schema:Collection` marker type for bundle distributions. MediaObject exists but is unreachable; Collection has no class.
- **Core**: `includedInDataCatalog` and `maintainer` exist on CatalogRecord, but CatalogRecord is in the wrong package (section 1.1) and its `subjectOf` typing (`schema:Dataset` + `additionalType dcat:CatalogRecord`) isn't modelled. The IG's `creator` list is ordered; the model's isn't.
- **Choice rules** in the IG (“Required if no url” for distribution, the CHOICE blocks such as “at least one of identifier, name, or funder” for MonetaryGrant, the bidirectional broader/narrower rule) appear in the model as comment text at best.

### 2.4 What the model has that the IGs don't

- The **CDIFProvenance** profile, with AdditionalProperty and AgentInRole (the CDIF book lists the Provenance profile as under development).
- **TabularTextDataSet** with 18 attributes and **StructuredDataSet**. No IG describes them; the Manifest schema uses them with `csvw:`/`cdi:` names.

## 3. Level 2: model vs JSON Schemas

**Method.** Each model class was compared with every schema definition carrying the same `@type`, across all seven structured schemas: 58 class pairs in all. For the root, `cdif.Dataset` was compared with the union of root properties of the five Dataset profiles. Model property names were computed the way a generator would have to compute them today:

- an explicit prefix if the name has one;
- otherwise the prefix of the owning class's package;
- for associations, the association name minus the owning class. The schemas use `role_Target` for most `cdi:`/`cdif:` properties (e.g. `cdif:formats_InstanceVariable`, `cdi:has_DataStructureComponent`) and the bare role for schema.org ones; differences that are only this suffix were not counted.

### 3.1 Systemic differences

1. **Namespace of the property IRI.** Because unprefixed names take the package prefix, the model produces wrong IRIs in bulk:
   - `cdif.Dataset`: 22 properties become `cdif:name`, `cdif:identifier`, … (schema: `schema:`).
   - `dcat.CatalogRecord`: 7 become `dcat:about`, `dcat:maintainer`, … (schema: `schema:`/`dcterms:`).
   - `cdif.TabularTextDataSet`: 18 become `cdif:delimiter`, … (schema: `csvw:delimiter`, `csvw:header`, `cdi:isDelimited`, …).
   - `time.ProperInterval`: `time:description` (schema: `schema:description`).
   - DataDownload, WebAPI, Person, Organization, GeoShape and GeoCoordinates each carry an extra `cdif:identifier`/`cdif:name`/`cdif:description`, inherited from the CDIF abstract supertypes. These sit beside the `schema:` versions or replace them; the schema has only the `schema:` ones.
2. **Unions as parallel associations.** Wherever a property allows several types, the model has one association per type, each with its own multiplicity. This affects `distribution`, `creator`/`contributor`/`provider`/`publisher`/`maintainer`/`funder`, `statistics`, `takesValuesFrom`, `isStructuredBy`, `hasPhysicalMapping` and the per-kind `has_DataStructureComponent_*` ends of the three DataStructure subclasses. Two effects follow:
   - The cardinality of the union can't be read off. For example, `isStructuredBy` is three associations, each **`[1..1]`**, which literally requires three data structures; Contributor and AgentInRole each require both a Person **and** an Organization.
   - Where the model has an abstract supertype for the alternatives (AbstractDistribution, Agent, AbstractMapping, DataStructure), it isn't used as the association target.
3. **Literal-or-object alternatives are missing.** The schema very often allows “string **or** object”, “object **or** `@id` reference”, or “one **or** many”. The model has one type and one multiplicity. For two types the schemas document a convention: their “union-type policy” reads a single UML attribute typed `schema:Identifier`/`schema:PropertyValue` or `schema:DefinedTerm` as “a plain string or that object”. That covers some cases (e.g. Person `identifier`), but not URL-typed ones such as Dataset `identifier`, nor LabeledLink, Concept or Agent alternatives, and the convention lives in the schemas' descriptions, not in the model. See section 4.2 for how to model this once instead of per property.
4. **Required-ness.** `required` in the schemas is profile-specific (e.g. `variableMeasured` is required in DataDescription only). The model has one global multiplicity, which then is right for at most one profile.
5. **`@id`/`@context`/`@type`.** The model doesn't record which classes are identified nodes (`@id` required, e.g. CatalogRecord in Core, ConceptScheme in Codelist), which may be blank nodes, or which `@type` values (often several) the generated object must carry.

### 3.2 Class-level differences

| Class | Model | JSON Schema | Suggestion |
| --- | --- | --- | --- |
| Dataset (root) | One class with the properties of all profiles: `cdif:statistics`, `cdif:hasPrimaryKey`, `prov:*`. `identifier: XsdAnyUri [1]`, `version: Real`, `license` \[0..1\], `sameAs: String`, `distribution` 0..1 per type, `variableMeasured: InstanceVariable [0..1]`, `subjectOf` to Dataset \[1\] **and** CatalogRecord \[1\]. | Profile-specific roots; `identifier` string or PropertyValue; `version` string or number; `license` array; `sameAs` array of string/@id/PropertyValue; `variableMeasured` array (required in DataDescription); `subjectOf` one CatalogRecord; `creator` an ordered `@list`. **Missing in model:** `spatialCoverage`, `temporalCoverage`, `measurementTechnique`, `dqv:hasQualityMeasurement`, `hasPart`. `cdif:hasPrimaryKey` (DataDescription) is typed `cdif:Key`, an ordered set of InstanceVariables, not PrimaryKey. | One profile root class per profile (section 1.5). Fix types; add the missing associations. |
| CatalogRecord | Package DCAT; `additionalType: DefinedTerm [1..*]`; `conformsTo: String`. | `schema:Dataset` + `additionalType` (IRI, required); `dcterms:conformsTo` array of `@id`, required; `schema:about` required; also `prov:*`, `sdDatePublished`, `maintainer`, `includedInDataCatalog`. | Move to CDIF, with «rdfTypes» `schema:Dataset, dcat:CatalogRecord`. |
| InstanceVariable | Only `cdi:` and `cdif:` properties; `cdi:function` and `cdif:uses` are single-valued; `takesSubstantiveValuesFrom` is `[0..*]`. | Co-typed `schema:PropertyValue` + `cdi:InstanceVariable`. **Missing in model:** `schema:name` (required), `propertyID`, `description`, `alternateName`, `unitText`, `unitCode`, `minValue`, `maxValue`, `measurementTechnique`, `url`, `cdif:isDefinedBy_RepresentedVariable`. In DataDescription each `variableMeasured` item also carries `cdi:takesSentinelValuesFrom` (array) and `cdi:takesSubstantiveValuesFrom` (single). | Make InstanceVariable specialize a `schema.PropertyValue` class, or co-type it via «rdfTypes» and an inherited PropertyValue facet. |
| RepresentedVariable | `cdi:measures` points to RepresentedVariable; `cdi:hasIntendedDataType: String`. | `cdi:measures` to UnitType; `hasIntendedDataType` is DefinedTerm or Concept. | Fix the target types. |
| PhysicalMapping, TextMapping | `index`, `decimalPositions`, `scale`, `minimumLength`, `maximumLength` String; `isRequired` String; TextMapping `cdi:length` and the two separators are associations to TextMapping. | integer / boolean / string. | Use `Integer`, `Boolean`, `String`. |
| LocatorMapping | `cdi:locator [0..1]` | required | `[1]` |
| TabularTextDataSet | 18 `cdif:` attributes, all `String [0..1]`; `lineTerminator` single. | `csvw:` (13) + `cdi:` (6) + `countRows`/`countColumns` (no prefix); booleans, integers, enums for `lineTerminators`, `tableDirection`, `textDirection` and `trim`; `cdif:hasPhysicalMapping` required. | Retype; add a `csvw` package; add enumerations. |
| Sentinel/SubstantiveValueDomain | In package DDICDI; `takesValuesFrom` to EnumerationDomain **or ConceptScheme**; `recommendedDataType` String \[0..1\] on Sentinel. | `cdif:` types; `takesValuesFrom` EnumerationDomain only; `recommendedDataType` array of a 35-value XSD enum on both. | Move to CDIF; drop the ConceptScheme branch (or add it to the schema); add an `XsdDataTypeName` enumeration. |
| ValueAndConceptDescription | `classificationLevel: String` | enum(5) | Enumeration |
| UnitType | No `cdi:identifier`, no `cdif:name`, no `cdif:uses_Concept`. | has them | Add. |
| Statistics | Attribute `cdi:Statistic : String` | `cdi:statistic` required array of objects {`computationBase`, `content`, `isWeighted`, `typeOfNumericValue`, …} | Add a `cdi.Statistic` DataType. |
| CategoryStatistics | `cdi:for: Concept [0..1]`; `cdi:statistic: ObjectReference [0..1]` | `cdi:for` required, `cdi:Category`; `cdi:statistic` required array | Fix. |
| StatisticsCollection | `cdif:has: Statistics [0..1]` | `has_Statistics` required array | `[1..*]` |
| PrimaryKey, ForeignKey | `isComposedOf: RepresentedVariable [1..*]`; ForeignKey `cdi:references` | `isComposedOf` array of `cdi:ComponentPosition`; ForeignKey `cdif:references` | Decide IG vs schema (section 2.2), then align. |
| DataStructure family | On DataStructure: `has_DataStructureComponent` `[1..*]`, `has_PrimaryKey` `[0..1]`, `has_ForeignKey` `[0..*]`. Each subclass adds per-kind ends (`has_DataStructureComponent_<Kind>`, each `[1..*]`), and Dimensional adds `has_DimensionGroup`; so each subtype requires ≥1 of every one of its component kinds. | `cdi:has_DataStructureComponent` required array of a component union (Long: at least 3 items); `has_PrimaryKey`, `has_ForeignKey`; no DimensionGroup. LongDataStructure has no `has_ForeignKey` (the IG says it inherits one); Dimensional also admits IdentifierComponent; plain `cdi:DataStructure` is a fourth variant (the IG calls it abstract). | Keep the three DataStructure properties and drop the per-kind subclass ends. Express the allowed component kinds and “at least one identifier/measure component” as OCL, not as multiplicities on parallel associations. |
| Components | `cdif:isDefinedBy: RepresentedVariable` (Identifier/Dimension \[1\]) | `cdif:isDefinedBy_Variable`: InstanceVariable **or** RepresentedVariable. VariableValueComponent has `cdi:identifier`. | Retarget to an abstract variable supertype. |
| DataDownload | `cdi:isStructuredBy` (3 × \[1..1\]); `cdif:coTypedAs` AbstractDataSet; `encodingFormat: Identifier` | `isStructuredBy` only in the DataStructure profile, on distribution items: a single value, either one of 4 DataStructure variants inline or an @id; `encodingFormat` array of strings; `contentSize` string | One `isStructuredBy [0..1]` to the abstract DataStructure, selected only by the DataStructure profile; `encodingFormat: String [0..*]`; add `contentSize`. |
| WebAPI, Action, EntryPoint | `termsOfService [1..*]`; `Action.object: String`; EntryPoint has `url [1]`, `encodingFormat`. | `termsOfService` single, required; `object` is an object {`@type`, `description`}; EntryPoint has `urlTemplate` (required), `httpMethod` (enum, array), `contentType` (array), `description`; `url` optional. | Align EntryPoint with schema.org; add an `HttpMethod` enumeration. |
| Person / Organization | Organization `name` is an association to Organization; Person/Organization `sameAs: ObjectReference`. | `name` string; `sameAs` array of string or `@id`. | Fix the bug. |
| MonetaryGrant | `identifier: XsdAnyUri` | PropertyValue | Fix. |
| DefinedTerm | `name: Identifier`; `inDefinedTermSet: String` | `name` string; `inDefinedTermSet` string or `@id` | Fix. |
| Identifier (PropertyValue) | `propertyID: XsdAnyUri` | string or `@id` | Fix. |
| MediaObject | `encodingFormat [0..1]`, `name [0..1]` | both required; `encodingFormat` array | Fix. |
| QuantitativeValue | `value: String` | number | Fix. |
| GeoShape | `box`, `line` optional | each required in its own `anyOf` branch of `schema:geo` (point, box or line) | OCL: box or line. |
| ProperInterval | `startedBy`/`finishedBy`: DefinedTerm; `hasBeginning`/`hasEnd` to TimePosition. | `intervalStartedBy`/`intervalFinishedBy` (uri); `hasBeginning`/`hasEnd` to `time:Instant` (with `inTimePosition`). | Add `time.Instant`; rename. |
| QualityMeasurement | `dqv:ismeasurementOf` | `dqv:isMeasurementOf` | Fix the typo. |
| skos.ConceptScheme | `identifier: String [1]`; `prefLabel` `[1..*]` and `definition`/`altLabel`/`note` `[0..*]`, all LanguageTaggedValue; no `version`, `notation`, `subjectOf`. | Codelist: `@id`, `identifier` (string or PropertyValue) and `dateModified` required; `definition` and `note` plain strings; license or conditionsOfAccess required. ConceptScheme profile: `definition` required; labels LangString **or** string **or** arrays; `version` and `notation` added; no `identifier`, `dateModified` or license properties. Both: `subjectOf`. | Add a `LangStringOrString` union type. |
| skos.Concept | `broader [1..*]`, `inScheme [1..*]`, `definition [1..*]`; no `scopeNote`, `changeNote`, `editorialNote`, `historyNote`. | `broader` optional (conditional in Codelist); `inScheme` required in Codelist (array), one or many in ConceptScheme; `definition` optional in both; `notation` required (single string) in Codelist; SKOS documentation notes present in DataDescription/DataStructure. | Fix multiplicities; add notes. |

### 3.3 Classes on only one side

- **Schema only:** `cdi:ComponentPosition`, `cdi:Category`, `cdif:Key`, `cdif:Reference` (`cdi:externalDefinition`), `schema:Place`, `schema:Collection`, `prov:Activity`, `prov:Entity`, `time:Instant` and `geosparql:wktLiteral`. The Core schema's `schema:Role` for `contributor` corresponds to the model's Contributor (and AgentInRole), but no model property reaches either.
- **Model only:** DimensionGroup, AbstractDataSet, DescriptorMapping (an inline object in the schema), the abstract supertypes, and the Provenance classes AdditionalProperty and AgentInRole as named classes (their RDF types, `schema:PropertyValue` and `schema:Role`, do occur in the schemas). StructuredDataSet exists in the Manifest schema as `cdi:StructuredDataSet` with only `hasPhysicalMapping`, while the model gives it `encoding`.

## 4. Fitness for generation, and suggestions

### 4.1 What each target needs from the model

| Target | Needs | Available today? |
| --- | --- | --- |
| JSON Schema | property IRI; per-profile required set and min/max items; union branches (`anyOf`); literal-or-object and one-or-many alternatives; enums; `@type` values (often two); `@id` rules | IRI only via the prefix workaround; profile cardinality **no**; unions only as parallel associations; enums: 1 (`InstanceVariableRole`) |
| JSON-LD context | prefix→IRI per namespace; `@type: @id` for IRI-valued properties; `@container` for language maps | prefixes in PackageInformation (9 of 11 complete); IRI-valued vs literal not marked |
| JSON-LD frame | the profile root `@type`; which nodes are **embedded** vs referenced (`@embed`: `@always` / `@never`); which properties are always arrays | no root marker; no embed/aggregation semantics (all associations are plain, with ownership on the source) |
| SHACL | `sh:path` IRI, `sh:datatype`/`sh:class`/`sh:node`, `sh:or`, min/max count, `sh:pattern`, `sh:in`; profile-specific shapes; SPARQL/OCL-derived rules | as for JSON Schema; no constraints (`ownedRule`) at all |
| pydantic | a valid Python identifier per field plus an alias (the IRI/CURIE); `Literal`/`Enum`; discriminated unions on `@type` | names contain `:` and `@`; unions unmodelled |
| RST + PlantUML | class/property docs, per-profile views, cross-links | class docs good (4 empty); property docs sparse; pipeline notes mixed into docs; no `fieldLevelDocumentationUri` |

### 4.2 Suggested modelling conventions (a small UML profile «cdif»)

1. **«rdfClass»** on Class: `iri` (default: package namespace + name) and `additionalTypes[*]` (for co-typed classes like InstanceVariable = `cdi:InstanceVariable` + `schema:PropertyValue`, or CatalogRecord = `schema:Dataset` + `dcat:CatalogRecord`). Add `identified: required | optional | blank` to drive `@id` handling.
2. **«rdfProperty»** on Property: `iri` (or `namespace` + `localName`), so the UML name is a clean identifier (`variableMeasured`) and pydantic aliases fall out directly. This replaces workaround 1.
3. **Named association ends.** The navigable end carries the property name, multiplicity and «rdfProperty»; the association name becomes irrelevant. Set aggregation **composite** where the schema embeds (e.g. Dataset→DataDownload) and **none** where it references by `@id` (e.g. Component→RepresentedVariable). The frame's `@embed` and the schema's “inline or `@id`” both come from this one flag; add a third value «embedOrRef» for the many “inline or `@id`” properties.
4. **One association per property.** Its target is an abstract union class («union»: no `@type` emitted, generalized by the alternatives). Agent already exists for Person/Organization but isn't used as a target yet; add `DataStructureVariant`, `StatisticsEntry`, `ValueDomainSource`, `Variable` and `ConceptOrTerm` (already present). Generates `anyOf`, `sh:or`, and `Union[...]` discriminated on `@type`.
5. **Literal-or-object** (“string **or** PropertyValue”, “string **or** DefinedTerm”, “LangString **or** string”): use reusable «union» DataTypes such as `IdentifierValue`, `TermValue` and `LangStringOrString`, not ad-hoc per property. This puts the union-type policy that the schemas already state for Identifier and DefinedTerm into the model, where generators can read it. “One or many” needs no modelling: by convention, upper > 1 generates `oneOf: [item, array]`, or let the frame normalize it.
6. **Profiles as subclasses.** For each profile, a package with one «profileRoot» class (e.g. `CoreDataset`, `DiscoveryDataset`) that specializes `cdif.Dataset`, plus profile-specific subclasses where cardinality or range is narrowed. Use `{redefines}` for narrowing and «profileUses» Dependencies (tagged `select: Property[*]`) for selection. Composition of profiles (“DataDescription + Discovery”) then becomes multiple specialization, which is how the schemas compose (`allOf`). This replaces workaround 2.
7. **Datatypes and enums.** Model `xsd:` primitives as a proper package of PrimitiveTypes with «rdfDatatype» IRI. Add enumerations for `csvw` `trim`/`textDirection`/`tableDirection`/`lineTerminators`, `httpMethod`, `classificationLevel`, the 35-value `recommendedDataType`, and `InstanceVariableRole` (exists).
8. **Constraints as OCL `ownedRule`s**, with a «validation» stereotype carrying the severity and message. Rules found in the IGs or schemas:
   - Dataset: `distribution->notEmpty() or url->notEmpty()`
   - MonetaryGrant: at least one of `identifier`, `name`, `funder`
   - GeoShape: `box` or `line` (the schema's `anyOf` branches)
   - Dataset (Core) and ConceptScheme (Codelist): `license` or `conditionsOfAccess`
   - Concept: `broader` required iff the concept is in some `narrower`; top concepts have no `broader`
   - DataStructure subtypes: component-kind composition
   - URI-shaped `additionalType`/`propertyID` must be IRIs

   OCL translates mechanically to SHACL-SPARQL and to pydantic validators. JSON Schema covers the simple ones (`anyOf` of `required`).
9. **Documentation hygiene.** Keep the RST in `ownedComment` (definition) and add a separate stereotype property for `example` (JSON snippet) and `sourceNote` (pipeline/config provenance, not published). Fill the four empty comments.

### 4.3 JSON-LD frames

The IGs already reference generated frames (e.g. `cdifDiscovery-frame.jsonld`, used by `FrameAndValidate.py` before schema validation), so the frame is part of the validation contract and should come from the same source. With conventions 1–3 and 6 in place, a frame for a profile is the transitive closure from its «profileRoot»:

- `@type` = root `iri` plus `additionalTypes`.
- Each composite end → nested object with `@embed: @always`.
- Each reference end → `{}` with `@embed: @never`.
- `@explicit: false` (the profiles are open-world).
- The `@context` comes from PackageInformation.

Illustration for Core, as the corrected model would produce it (abbreviated):

```json
{
  "@context": {"schema": "https://schema.org/", "dcat": "http://www.w3.org/ns/dcat#",
               "dcterms": "http://purl.org/dc/terms/", "prov": "http://www.w3.org/ns/prov#",
               "spdx": "http://spdx.org/rdf/terms#"},
  "@type": "schema:Dataset",
  "@explicit": false,
  "schema:subjectOf": {
    "@type": "schema:Dataset", "@embed": "@always",
    "schema:about": {"@embed": "@never"},
    "schema:maintainer": {"@embed": "@always"}
  },
  "schema:creator":      {"@embed": "@always"},
  "schema:distribution": {
    "@embed": "@always",
    "spdx:checksum": {"@embed": "@always"},
    "schema:potentialAction": {"@embed": "@always", "schema:target": {"@embed": "@always"}}
  },
  "schema:funding":   {"@embed": "@always", "schema:funder": {"@embed": "@always"}},
  "schema:keywords":  {"@embed": "@always"},
  "prov:wasGeneratedBy": {"@embed": "@always"}
}
```

The current model cannot produce this. It has no root marker, `subjectOf` points to two classes, distribution has the wrong cardinality, the namespaces of Dataset properties come out as `cdif:`, and there is no embed/reference distinction. Frames for DataDescription and DataStructure especially need the embed-vs-reference flag: variables are embedded under `variableMeasured` but referenced from components, keys and mappings.

### 4.4 Bugs to fix regardless of design decisions

- Organization `name` → String (it is an association to Organization).
- DefinedTerm `name: Identifier` → String.
- TextMapping `cdi:length`, `defaultDecimalSeparator`, `defaultDigitGroupSeparator` → attributes (Integer, String, String).
- RepresentedVariable `cdi:measures` → UnitType (and correct the DataStructure IG entry that says RepresentedVariable).
- Dataset `subjectOf` → Dataset: remove.
- `dqv:ismeasurementOf` → `isMeasurementOf`; `cdi:Statistic` attribute → `cdi:statistic` with a Statistic DataType.
- `skos:broader [1..*]` → `[0..*]` + OCL.
- `variableMeasured [0..1]` and `distribution` `[0..1]` → `[0..*]`.
- PhysicalMapping/TextMapping/TabularTextDataSet numeric and boolean attributes typed as String.
- XMLSchemaDataTypes prefix → `xsd` with IRI; add the prov, dcterms, csvw and geosparql packages.

### 4.5 Decisions needed before the next model revision

1. **Normative source where IG and schema disagree**: keys with or without ComponentPosition (and `cdif:Key` over InstanceVariables vs PrimaryKey over RepresentedVariables); `isDefinedBy_RepresentedVariable` vs `isDefinedBy_Variable`; `cdi:references` vs `cdif:references`; `startedBy` vs `intervalStartedBy`; the target of `cdi:measures`; DimensionGroup; ForeignKey on LongDataStructure; `takesValuesFrom` ConceptScheme. Recommendation: settle each, then let the model be the only place it is decided, and regenerate both IG field tables and schemas from it.
2. **Profile mechanism**: stereotyped Dependency vs profile subclasses (section 4.2, item 6). Subclasses are recommended.
3. **Namespace mechanism**: «rdfProperty» tagged values vs mandatory prefixes.
4. **Status of CDIFProvenance**: draft profile in the model only, or due in the next release with IG and schema.
5. **Package placement rule**: package = namespace of the class IRI, with co-typing through tagged values (recommended), or package = CDIF's conceptual grouping with explicit IRIs everywhere.
