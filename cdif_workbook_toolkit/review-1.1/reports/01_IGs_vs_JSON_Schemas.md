# CDIF 1.1 Implementation Guides vs JSON Schemas – Consistency Report

Nov 21, 2026 · @Joachim Wackerow

## Summary

The implementation guides (IGs) and the JSON Schemas disagree in every profile. The biggest conflicts are three:

- **The catalog record.** No IG's conformance example validates against its schema.
- **Data Structure class IRIs and key structure.** The DS IG uses `cdif:*Component` / `cdif:RepresentedVariable` and wrapper-less keys. The schema uses `cdi:*` and `cdi:ComponentPosition` wrappers.
- **Codelist concepts.** The Codelist IG and its schema contradict each other on `@type`, `skos:notation`, `skos:definition` and label forms.

Across the IGs, the same class is also often defined differently from one guide to the next.

**Scope.** Seven IGs (`CDIF{Core, Discovery, Manifest, DataDescription, DataStructure, ConceptScheme, Codelist}ImplementationGuide.md`, 156 KB) were compared with the seven 1.1 `*StructuredSchema.json` files reviewed in the companion report.

**Method.** Each IG was read in full, and every documented class and property was compared with the schema's IRI, cardinality (required/optional), value type and single-vs-array form. Four IG examples were also validated against the schemas; three fail.

**Most important findings**

1. **The conformance declaration contradicts itself three ways.** Core IG: `@type` Dataset, `additionalType` `dcat:CatalogRecord` given as a plain string. Discovery/Manifest IG examples: `@type [CreativeWork, dcat:CatalogRecord]`. DD/DS IG examples: `@type [CreativeWork]` + `additionalType ["dcat:CatalogRecord"]`. All examples give `conformsTo` as plain strings. The schema requires `@type` containing `schema:Dataset`, `additionalType` containing `{"@id":"dcat:CatalogRecord"}`, and `conformsTo` as `{"@id"}` objects, so none of the IG examples validate. The Core IG also breaks its own rule that URI-shaped `additionalType` values must be `{@id}`.
2. **Data Structure: the IG and the schema describe different models.** The component classes and RepresentedVariable get `cdif:` in the IG but `cdi:` in the schema. The component→variable link is `cdif:isDefinedBy_RepresentedVariable` in the IG but `cdif:isDefinedBy_Variable` in the schema. The IG's PrimaryKey has "no ComponentPosition wrapper"; the schema requires one. The IG has `cdi:references` (required) on ForeignKey; the schema has optional `cdif:references`. `cdi:DimensionGroup` exists only in the IG. `cdi:measures` targets a RepresentedVariable in the IG but `cdi:UnitType` in the schema.
3. **Codelist: the IG's own example fails the schema.** The Codelist IG requires `@type skos:Concept` and `skos:definition`, and makes `skos:notation` optional. The schema has no `@type` on concepts, requires `notation`, and leaves `definition` optional. The IG's hierarchy example fails because `inScheme` is an object, not an array, and `notation` is missing. The DS IG copies the schema's version of the concept, so two IGs disagree with each other.
4. **Concept Scheme: wrongly copied requirements.** The Model section requires `schema:identifier`, `schema:dateModified` and license/access, copied from the Codelist IG. Neither its own conformance section nor the schema has them. Its conformance example has no `subjectOf` and no conformance IRI.
5. **Namespaces and terms drift between IGs.** Value domains are `cdif:` (DD IG, schema) but `cdi:` (DS IG). `ValueAndConceptDescription` is `cdif:` in both IGs but `cdi:` in the schema. The Discovery IG uses `time:startedBy`/`finishedBy`; the schema uses `time:intervalStartedBy`/`intervalFinishedBy`.
6. **Large parts of the schemas are undocumented.** Examples: Core `EntryPoint.urlTemplate`/`httpMethod`/`contentType` and `Reference`'s DCAT role properties; the Discovery `Place` class, `measurementTechnique` and `variableMeasured`; the DD tabular and structured dataset properties, `characterSet` and `fingerprint`; the Manifest's tabular and data-cube archive parts.

## Level 1 – Implementation guides vs JSON Schemas

Each table lists the points where the IG and the schema of the same profile disagree. "Req" means required; *gap* means the schema defines something the IG doesn't document.

### 1.1 Core

| Item | IG says | Schema says |
| --- | --- | --- |
| CatalogRecord `additionalType` | Required, content **string** `"dcat:CatalogRecord"`; the IG example uses a string too | `contains {"@id":"dcat:CatalogRecord"}`; a string fails. The IG's own "URI-shape values" rule also demands `{@id}` |
| CatalogRecord placement | Embedded in `subjectOf` **or** a free-standing node linked by `about` | Only embedded `schema:subjectOf` (required) |
| CatalogRecord `sdDatePublished` | date or datetime | `format: date` |
| CatalogRecord `description` | Optional property | Not declared (allowed by open world) |
| `@type` (Dataset) | Must include Dataset; other types free | Item `enum` of 12 schema.org types; anything else rejected |
| `additionalType`, `keywords` | string or DefinedTerm | Also `{@id}` and inline `skos:Concept` (`cdifConceptOrTermOrString`) |
| `contributor` | ref, Person or Organization (Role described separately) | Same + `schema:Role` wrapper ✓ |
| `prov:wasGeneratedBy` / `prov:used` | string or object reference | Also inline `prov:Entity` and the `schema:instrument` / `bios:computationalTool` / `prov:reagent` wrappers (*gap*) |
| MonetaryGrant `identifier` | string.uri or PropertyValue | `Identifier` (PropertyValue) only; a string fails |
| WebAPI `termsOfService` | Req, **repeatable** | Single value (`oneOf` string \| Reference) |
| WebAPI `potentialAction` | object reference **or** Action | Action only; `{@id}` fails |
| WebAPI `@type` | Not documented | `contains schema:WebAPI` (not required) |
| Action `target` → EntryPoint | EntryPoint with `url` **required**, `encodingFormat`, `name` | Action target requires **`schema:urlTemplate`**, and has `httpMethod` (enum), `contentType`, `description`; no `url` (*gap*) |
| DataDownload | No `schema:contentSize` | `schema:contentSize` (string) defined (*gap*) |
| LabeledLink (`Reference`) | `@type`, `url`, `name`, `description` | Also `dcat:hadRole` and `dcterms:relation` (*gap*) |
| PropertyValue `propertyID` | string:uri | string or `{@id}` |
| spdx:Checksum | `spdx:algorithm`, `checksumValue` **Req** | Only `@type` required |
| `@context` | Example also binds `xsd`, `ex` | Requires `schema`, `dcterms`, `dcat`, `prov`; `spdx` optional ✓ |

The IG's PropertyValue polymorphism table says `variableMeasured` must contain `schema:PropertyValue`. The schemas accept `schema:PropertyValueSpecification` instead.

### 1.2 Discovery

| Item | IG says | Schema says |
| --- | --- | --- |
| Conformance example | `subjectOf.@type [CreativeWork, dcat:CatalogRecord]`, `conformsTo` strings | Fails Core `subjectOf` (validated): needs `schema:Dataset`, `additionalType {@id}`, `conformsTo {@id}`, `schema:about` |
| `subjectOf` | Required (implied by the conformance text) | Not required in the Discovery schema |
| `dqv:isMeasurementOf` | Spelled `dqv:ismeasurementOf` | `dqv:isMeasurementOf` |
| `dqv:value` | string or DefinedTerm | string, **number** or DefinedTerm |
| QualityMeasurement `@type` | Required | Not required |
| ProperInterval bounds | `time:startedBy` / `time:finishedBy`: string or DefinedTerm | `time:intervalStartedBy` / `time:intervalFinishedBy`: string (uri) only |
| ProperInterval numeric bounds | `time:hasBeginning` → `time:TimePosition` directly | `time:hasBeginning` → `time:Instant` → `time:inTimePosition` → TimePosition; also an inline `@context` with `time` + `schema` |
| `time:hasTRS` | object reference | string (with a default IRI) |
| sf:SimpleFeature | `@type` must be an sf geometry; `geosparql:asWKT` Req, repeatable | Wrapped in `geosparql:hasGeometry`; `@type` unconstrained; `asWKT` optional single object |
| PropertyValueSpecification | Documented as a query-parameter spec (`valueName`, `description` Req) | Discovery uses it as an alternative `@type` of `variableMeasured`; the query-parameter shape lives in Core (`query-input`) |
| DefinedTerm `identifier` | string.uri or object reference | string or Identifier (PropertyValue); no `{@id}` |
| DefinedTerm `inDefinedTermSet` | string | string or `{@id}` |
| *gap* | – | `schema:measurementTechnique`, `schema:variableMeasured`, the `schema:Place` class (`name`, `identifier`, `additionalType`, `alternateName`, `geo`), the ISO 8601 string form of `temporalCoverage` |

### 1.3 Manifest

| Item | IG says | Schema says |
| --- | --- | --- |
| Conformance example | Same CreativeWork form as Discovery | Fails Core `subjectOf` |
| `schema:subjectOf` | "(required)" | Not required |
| MediaObject `schema:name` | Locator; must be resolvable if the part is remote | "Filename of the component file within the archive"; plain string |
| QuantitativeValue `schema:value` | Required | Optional; `@type` only constrained by `contains` |
| spdx:Checksum | `algorithm`, `checksumValue` Req | Optional |
| Dataset-level parts (`resourcePartItem`) | Type per content; `provider`, `conditionsOfAccess`, `dateModified` per part | Pattern on `@type` (schema.org CreativeWork subtypes, also full `http://schema.org/` IRIs); `name`, `description`, `encodingFormat`, `url`, `about` only |
| *gap* | – | Archive parts typed `cdi:TabularTextDataSet` (csvw + cdi properties, `isDelimited`/`isFixedWidth` switch, required `cdif:hasPhysicalMapping`) or `cdi:StructuredDataSet` (Data Cube, `cdi:locator`); unprefixed `countRows`/`countColumns` |

### 1.4 Data Description

| Item | IG says | Schema says |
| --- | --- | --- |
| Conformance example | `@type [CreativeWork]`, `additionalType ["dcat:CatalogRecord"]` (string), `conformsTo` string | Fails Core `subjectOf` (validated) |
| "must include descriptions of variables" | Mandatory | `schema:variableMeasured` required, but an empty array passes |
| Variable class | Heading `cdif:InstanceVariable`, text `cdi:InstanceVariable` | `cdi:InstanceVariable` |
| Variable `@id`, `schema:name` | Not mentioned | Both required |
| `cdif:uses` | string or cdifConceptOrTerm; "references the RepresentedVariable" under DS | Also an inline RepresentedVariable; the link to an RV is `cdif:isDefinedBy_RepresentedVariable` (undocumented, *gap*) |
| `cdi:qualifies` | Only if role = Attribute | Not enforced |
| `cdi:takesSubstantiveValuesFrom` | **Array** of domains or refs | Single domain or ref |
| Value domain classes | Headings `cdi:SentinelValueDomain` / `cdi:SubstantiveValueDomain`; text `cdif:` | `cdif:SentinelValueDomain` / `cdif:SubstantiveValueDomain`; takesValuesFrom **or** recommendedDataType required (*gap*) |
| ValueAndConceptDescription | `cdif:ValueAndConceptDescription` | `@type cdi:ValueAndConceptDescription` |
| Statistics `cdi:Statistic` | Capitalised property name | `cdi:statistic` |
| `cdi:typeOfStatistic` | A `skos:Concept` | string, DefinedTerm, `{@id}` or concept |
| `cdi:hasWeight` | `@id` reference | Inline InstanceVariable or reference |
| `cdif:appliesTo` | One object reference | Array of inline variables or references |
| CategoryStatistics `cdi:for` | Inline CDIF Concept or reference | Inline **`cdi:Category`** (`cdif:name`, `cdif:definition`, …) or reference |
| CategoryStatistics `cdi:statistic` | Inline Statistic or reference | Inline Statistic objects only |
| StatisticsCollection `cdif:has_Statistics` | "Array of Statistic value objects" | Array of **Statistics bundles** (`cdi:Statistics`) or references |
| cdifConceptOrTerm | ref, DefinedTerm or skos:Concept | `cdifConceptOrTermOrString`: also a plain string |
| TextMapping `cdif:displayLabel` | string | Array of strings |
| File size | `cdif:fileSize` removed, use `schema:contentSize` | Root description still announces `fileSize`/`fileSizeUofM` (stale) |
| *gap* | – | Distribution-level `cdi:TabularTextDataSet` (20 `cdi:` layout properties), `cdi:StructuredDataSet` (`cdif:encoding`), `cdi:characterSet`, `cdi:fingerprint`, mappings on WebAPI `result`; the `cdif:Key`/`cdi:ComponentPosition` structure; `cdi:Category`, `cdi:UnitType`, `Concept` (`cdif:uses_Concept`) |

### 1.5 Data Structure

| Item | IG says | Schema says |
| --- | --- | --- |
| Conformance example | Same as DD form | Fails Core `subjectOf`. The DS IG's own CatalogRecord section copies Core (`@type` Dataset), contradicting its example |
| `cdi:isStructuredBy` | Required on conforming DataDownloads; at least one needed | Optional; not required anywhere |
| `cdi:DataStructure` | Abstract, never instantiated | Accepted as a concrete branch (and lets subtypes bypass their rules) |
| Component classes | `cdif:AttributeComponent`, `cdif:DimensionComponent`, `cdif:IdentifierComponent`, `cdif:MeasureComponent`, `cdif:VariableDescriptorComponent`, `cdif:VariableValueComponent` | All `cdi:…Component` |
| Component → variable | `cdif:isDefinedBy_RepresentedVariable` (RV inline or ref) | `cdif:isDefinedBy_Variable` (RV, **InstanceVariable** or ref) |
| Dimensional components | Dimension, Measure, Attribute | Also IdentifierComponent; no references allowed |
| `cdi:has_DimensionGroup`, `cdi:DimensionGroup` | Defined | Not in the schema |
| Long components | ≥ 1 of Identifier, VariableDescriptor, VariableValue, Attribute | ≥ 3, exactly one each of Identifier, VariableDescriptor, VariableValue; no references |
| `has_DataStructureComponent` items | Subtypes or `@id` refs (all structures) | Refs only in Wide and in the generic DataStructure branch |
| `cdi:has_PrimaryKey` | Inline or `@id` ref | Inline only |
| PrimaryKey | Array order = position; **no ComponentPosition wrapper** | Each item a `cdi:ComponentPosition` with `cdi:indexes` + `cdi:value` (≥ 1), all required |
| ForeignKey target | `cdi:references`, **Required** | `cdif:references`, optional |
| ForeignKey items | References to RepresentedVariables | ComponentPosition with ref, InstanceVariable or RV; `indexes`/`value` optional |
| RepresentedVariable class | `cdif:RepresentedVariable` | `cdi:RepresentedVariable` |
| RV `cdi:measures` | Inline or ref to a RepresentedVariable | Inline `cdi:UnitType` or ref |
| RV `cdif:displayLabel` | Array of strings, may be language-tagged | Array of plain strings |
| RV `cdif:definition` vs `cdi:externalDefinition` | Mutually exclusive | Not enforced |
| `cdi:identifier` (components, RV) | `@id` reference to a `schema:Identifier` | Inline Identifier (PropertyValue) object |
| `schema:Identifier` | `@type` and every property optional | Identifier def requires `@type` and `value` or `url` |
| UnitType | Heading `cdif:UnitType`, `@type cdi:UnitType`; 4 properties | `cdi:UnitType`; also `cdif:name`, `cdi:identifier`, `cdif:uses_Concept` (*gap*) |
| Value domains | `@type cdi:SubstantiveValueDomain` / `cdi:SentinelValueDomain`; `takesValuesFrom` optional | `cdif:…ValueDomain`; `takesValuesFrom` or `recommendedDataType` required |
| ValueAndConceptDescription | `cdif:` | `cdi:` |
| CdifCodelistConcept | No `@type`; `@id`, `inScheme` (array), `prefLabel` (string), `notation` (string) Req | Matches the schema ✓ (but contradicts the Codelist IG, see 1.7) |

### 1.6 Concept Scheme

| Item | IG says | Schema says |
| --- | --- | --- |
| Conformance | "declares conformance to the Concept Scheme profile identifier" | Schema checks `subjectOf.conformsTo …/conceptscheme/1.1` if present; the IG gives neither the IRI nor `subjectOf` in its example |
| Scheme `@id` | Required | Optional |
| Scheme `schema:identifier`, `schema:dateModified`, license/access | Required (Model section only) | Not defined. The IG's own Conformance section omits them too |
| Scheme `schema:url` (default "missing"), `schema:creator` | Optional | Not defined |
| Scheme `skos:notation`, `schema:version` | Not documented | Defined (*gap*) |
| Concept `@id` | Required | Optional |
| Concept `skos:inScheme` | Required (Model) / optional (section 3) | Optional |
| Concept `skos:definition` | Required | Optional |
| Concept `skos:notation` | Repeatable array of strings | Single string |
| Concept `skos:altLabel`, `skos:topConceptOf` | Optional | Not defined on concepts |
| `skos:broader` | Array of **references** only | References or inline concepts |
| Inline `narrower` must carry `broader` | Must | Not enforced in this profile |
| `@language` | Required in LanguageTaggedValue | Optional |
| `@context` | Example object | Object only, although the schema description says object or array |

### 1.7 Codelist

| Item | IG says | Schema says |
| --- | --- | --- |
| Scheme `@type` | Required | Optional |
| Scheme `skos:prefLabel` | string, language-tagged or array | string only |
| `skos:hasTopConcept` items | Codelist concept **or** `{@id}` | Inline concepts only |
| Scheme `skos:definition`, `skos:note` | string, language-tagged or array | string only |
| Scheme `skos:altLabel`, `schema:creator` | Optional | Not defined |
| Concept `@type skos:Concept` | Required | No `@type` property at all |
| Concept `skos:notation` | **Optional**, repeatable array | **Required**, single string |
| Concept `skos:definition` | **Required** | Optional |
| Concept `skos:inScheme` | Object or array | Array only |
| Concept `skos:prefLabel` | string, language-tagged or array | string only |
| Concept `skos:altLabel`, `skos:note`, `skos:topConceptOf` | Optional | Not defined |
| Hierarchy example | `inScheme` as an object, no `notation` | Fails (validated) |
| Array convention | Repeatable values need not be arrays | `license`, `conditionsOfAccess`, `inScheme`, `broader`, `narrower`, `hasTopConcept` must be arrays |
| Catalog record / conformance IRI | Not mentioned | `subjectOf` with `conformsTo …/codelist/1.1` defined (optional) |
| IG's own Validation section | Concept needs `@id`, `notation`, `prefLabel` | Matches the schema but contradicts the IG's Model section |

The Codelist IG's section headings are swapped: concept properties sit under "Optional Properties" although most are marked Required, and the concept's required list appears as a second "Required Properties" section without a class heading.

## Level 2 – Classes and properties across the implementation guides

Several classes are described in more than one IG, usually as copies ("reproduced here so this guide stands alone"). The copies have drifted: the catalog record exists in four versions, the SKOS concept in three, and keys, value domains and variable classes differ between Data Description and Data Structure.

### 2.1 Which IG defines which class

● defines it · ○ copies it from another IG · e = only in an example · – absent

| Class | Core | Disc | Man | DD | DS | CS | CL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Catalog record | ● | e | e | e | ○ + e | – | – |
| DataDownload | ● | – | adds hasPart | adds hasPhysicalMapping | ○ + isStructuredBy | – | – |
| DefinedTerm | ● | ○ | – | – | ○ | – | – |
| Object reference | ● | ○ | – | – | – | ● | ● |
| PropertyValue (identifier) | ● | – | – | – | ● `schema:Identifier` | e | e |
| PropertyValueSpecification | ● | ○ | – | – | – | – | – |
| spdx:Checksum | ● | – | ● | – | – | – | – |
| LanguageTaggedValue | – | – | – | – | – | ● | ● |
| skos:ConceptScheme | – | – | – | ○ (summary) | – | ● | ● |
| skos:Concept | – | – | – | – | ○ CdifCodelistConcept | ● cdifConcept | ● CdifCodelistConcept |
| cdifConceptOrTerm | – | – | – | ● | ○ | – | – |
| InstanceVariable | – | – | – | ● | – | – | – |
| RepresentedVariable | – | – | – | – | ● | – | – |
| Value domains, EnumerationDomain, ValueAndConceptDescription | – | – | – | ● | ○ | – | – |
| Key classes | – | – | – | ● `cdif:Key` | ● `cdif:PrimaryKey` / `ForeignKey` | – | – |
| UnitType, DescriptorVariable, DescriptorValueDomain, components, DimensionGroup | – | – | – | – | ● | – | – |
| Statistics family, PhysicalMapping family | – | – | – | ● | – | – | – |
| MediaObject, QuantitativeValue | – | – | ● | – | – | – | – |
| Geo, time, DQV classes | – | ● | – | – | – | – | – |

### 2.2 Catalog record and conformance declaration

|  | Core IG | Discovery & Manifest IG | DD & DS IG examples | DS IG class section |
| --- | --- | --- | --- | --- |
| `@type` | `Dataset` | `[CreativeWork, dcat:CatalogRecord]` | `[CreativeWork]` | `Dataset` |
| `dcat:CatalogRecord` as | `additionalType`, a string | a type in `@type` | `additionalType`, a string array | `additionalType`, a string |
| `conformsTo` | `{@id}` (example) | plain strings | plain strings | object reference |
| `@id`, `about` | Required | absent | absent | Required |
| Profile IRI given | `core/1.1` | `discovery/1.1`, `manifest/1.1` | `data_description/1.1`, `data_structure/1.1` | `data_structure/1.1` |

The Codelist IG doesn't mention a catalog record. The Concept Scheme IG mentions conformance but gives no IRI. Only the Core IG says that a record conforming to several profiles lists all their IRIs; the DS IG repeats it.

### 2.3 SKOS concept schemes and concepts

The Concept Scheme and Codelist IGs are near-copies of each other: same Model sections, same Bidirectional Hierarchy and Array Convention text, same example. The DS IG copies the *schema's* codelist concept instead.

| Property | Codelist IG concept | Concept Scheme IG `cdifConcept` | DS IG `CdifCodelistConcept` | DD IG summary |
| --- | --- | --- | --- | --- |
| `@type skos:Concept` | Req | Req | not listed | – |
| `@id` | Req | Req | Req | "resolvable @id" |
| `skos:prefLabel` | string / lang / \[lang\] | string / lang / \[lang\] | string | – |
| `skos:notation` | optional, array | optional, array | **Req**, single string | **Req** |
| `skos:definition` | **Req** | **Req** | optional | – |
| `skos:inScheme` | Req, object or array | Req (Model) / optional (section 3) | Req, array | Req |
| `altLabel`, `note`, `topConceptOf` | optional | optional | not listed ("any other SKOS properties may be included") | – |
| `broader` / `narrower` | refs / inline or refs | refs / inline or refs | arrays of objects | both required where hierarchical |

For the *scheme*, the Codelist and Concept Scheme IGs list the same required properties (`@id`, `@type`, `prefLabel`, `hasTopConcept`, `schema:identifier`, `schema:dateModified`, license or access). The only difference is the `hasTopConcept` item type (Codelist concept vs `cdifConcept`). However, the Concept Scheme IG's Conformance section lists a different set: `@id`, `@type`, `prefLabel`, **`definition`**, `hasTopConcept`. On notation, the profile introduction ("use Codelist when each concept must carry a code") contradicts the Codelist IG's own Model, where `notation` is optional.

### 2.4 Variables, keys and value domains (Data Description vs Data Structure)

| Topic | Data Description IG | Data Structure IG |
| --- | --- | --- |
| Variable class prefix | `cdif:InstanceVariable` heading, `cdi:InstanceVariable` text | `cdif:RepresentedVariable` |
| Link variable → RepresentedVariable | via `cdif:uses` | components use `cdif:isDefinedBy_RepresentedVariable`; no IV→RV link described |
| Unit as plain string | `cdif:simpleUnitOfMeasure` (on InstanceVariable) | `cdi:simpleUnitOfMeasure` (on RepresentedVariable) |
| Display label | string (value domains, TextMapping) | array, may be language-tagged (RV, UnitType); string on value domains |
| Primary key | `cdif:hasPrimaryKey` on the Dataset → `cdif:Key`, positions via `cdi:value`, indexes InstanceVariables | `cdi:has_PrimaryKey` on the DataStructure → `cdif:PrimaryKey`, position = array order, no wrapper, indexes RepresentedVariables |
| Key target property | – | `cdi:references` (ForeignKey) |
| Codelist link property | `cdif:references` (EnumerationDomain) | `cdif:references` (EnumerationDomain); `cdi:references` (ForeignKey) |
| Value domain `@type` | `cdif:SentinelValueDomain`, `cdif:SubstantiveValueDomain` | `cdi:SentinelValueDomain`, `cdi:SubstantiveValueDomain` |
| `takesSubstantiveValuesFrom` | array | single (on RV) |
| `takesValuesFrom` on domains | not qualified | Optional |
| ValueAndConceptDescription | `cdif:`; `maximumValueInclusive` text copies the *exclusive* definition | `cdif:`; correct text |
| EnumerationDomain | properties without cardinality | same properties, `cdif:references` Req |
| cdifConceptOrTerm | ref, DefinedTerm, skos:Concept | same (copy) |

The DD IG itself notes the key difference: "in the DataStructure profile, keys are indexed by RepresentedVariable, not InstanceVariable". A record that combines both profiles therefore has two key mechanisms on two different nodes.

### 2.5 Shared data types

| Type | Where | Differences |
| --- | --- | --- |
| PropertyValue (identifier) | Core vs DS `schema:Identifier` | Core: `@type` Req, `value` or `url` Req, `propertyID` string:uri. DS: everything optional, `propertyID` string, plain-string form allowed. DS calls the class `schema:Identifier`, which doesn't exist in schema.org |
| DefinedTerm | Core vs Discovery vs DS | `identifier`: Core and DS say string.uri or PropertyValue; Discovery says string.uri or object reference |
| PropertyValueSpecification | Core vs Discovery | Identical text; in Discovery it sits among "Dataset properties" with no property that uses it |
| `spdx:Checksum` | Core vs Manifest | Identical (both Req) |
| Object reference | Core vs Discovery vs CS/CL | Same meaning; CS/CL drop the explanation |
| LanguageTaggedValue | CS and CL only | Identical; `@language` Req. Core and DD/DS use language-tagged values without defining them |
| DataDownload | Core vs DS copy | DS copy identical to Core. DD adds `schema:contentSize` advice (string) that Core doesn't list; Manifest uses `schema:size` (QuantitativeValue) for archive parts |

### 2.6 Conventions

- **Arrays.** Core: "any repeatable property is always an array". Codelist and Concept Scheme: "does **not** require arrays". DS and Discovery follow Core silently.
- **Property naming.** Core and Discovery use unprefixed headings (`name`, `latitude`, `box`); Manifest, DD, DS, CS and CL use prefixed ones (`schema:name`). Several DD headings contain stray quote characters (`cdif:uses'`, `cdi:function'`).
- **Namespace policy.** The DD IG states that a DDI-CDI property simplified to a plain string moves to `cdif:`. The DS IG also moves unchanged DDI-CDI classes (all six components, RepresentedVariable) to `cdif:`, which the policy doesn't cover.
- **Structure.** Core has "Required/Optional/Other classes/Data types". DD and DS have "Properties added / Classes added / Classes referenced". CS and CL reuse a generated layout with duplicated "Optional Properties" headings. Discovery and Manifest list classes without the properties that use them.

## Recommendations

| Priority | Action | Resolves |
| --- | --- | --- |
| 1 | Fix one catalog-record shape (`@type` Dataset + `additionalType {@id: dcat:CatalogRecord}` + `conformsTo [{@id}]` + `about`), and replace every IG conformance example with it. Add the missing IRIs to the CS and CL IGs | 1.1–1.7, 2.2 |
| 2 | Data Structure: decide `cdi:` vs `cdif:` for components and RepresentedVariable, one component→variable property, and whether keys use ComponentPosition. Then align the IG, the schema and the DD key model | 1.5, 2.4 |
| 3 | Make one authoritative SKOS concept definition (Codelist concept = `cdifConcept` + required `notation`), and generate the CL, CS, DD and DS text and schemas from it | 1.6, 1.7, 2.3 |
| 4 | Generate the IG class tables from the same source as the schemas (the guides already credit `resolve_schema.py` for the schemas), so cardinality, value type and array form can't drift. Copies in other guides should link, not duplicate | all |
| 5 | Document the undocumented schema parts (EntryPoint for actions, Place, TabularTextDataSet / StructuredDataSet, archive-part datasets, `cdif:Key` structure), or remove them from the schemas | gaps in 1.1–1.5 |
| 6 | Correct the term errors: `time:intervalStartedBy` vs `startedBy`, `dqv:isMeasurementOf`, `cdi:statistic`, `cdi:measures` range, `cdi:references` vs `cdif:references`, `cdi:ValueAndConceptDescription` | 1.2, 1.4, 1.5 |
| 7 | Publish one array convention (Core's "always arrays" or SKOS-style flexibility) and apply it in both IGs and schemas | 2.6 |
| 8 | Validate every JSON example in the IGs as part of the build | 1.2–1.7 |

This report should be read together with the earlier *CDIF 1.1 Profile JSON Schemas – Review Report*. Several schema-side defects listed there (e.g. vacuous `anyOf`s, untyped codelist concepts) also explain why IG rules aren't enforced.
