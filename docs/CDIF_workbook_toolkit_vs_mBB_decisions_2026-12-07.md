# CDIF workbook toolkit compared with the mBB 2.0 decisions

7 December 2026 · Stephen Richard, for Joachim Wackerow

This document compares the model defined in `cdif_workbook_toolkit` with the decisions recorded in `CDIF_mBB_impact_review_2026-11-27_registers.xlsx` (same folder) and with the schemas and SHACL now on metadataBuildingBlocks (mBB) `main`. The question it answers is: which changes to the JSON Schemas and SHACL rules does the toolkit propose, and are they consistent with what was decided for 2.0?

**Short answer.** The toolkit is built from the published 1.1 guides, schemas and SHACL. It does not take the 2.0 fixes or the register decisions as input. About 20 of its decisions arrive at the same result as 2.0. About 18 reverse a decision recorded in the registers. It also renames 59 property keys that the registers left on hold. Section 5 lists each schema change, says whether it breaks records valid under 1.1, and gives its status in 2.0.

## What was compared

| Side | Source | State |
|---|---|---|
| Toolkit | `cdif_workbook_toolkit`: `README.md`, `decisions/decisions.csv` (D01 to D81), `workbook_src/rules.csv` (60 rules), `workbook_src/properties.csv` (276 rows), `workbook_src/profiles.csv` | cdif-umlmodel `main` at `d319076` (7 Dec 2026) |
| mBB 2.0 | Registers A (JSON Schemas, 69 rows), B (SHACL, 104), C (guides vs schemas, 132), D (verification, 22); schemas and `rules.shacl` in mBB | mBB `main` at `f17feb45f7` (4 Dec 2026) |

Identifiers in this document: `D..` and `R-...` are toolkit decisions and rules. Row IDs such as `SH-2.1-org`, `IG-1.5-abstractDS`, `F4` and `#178` are register rows and mBB pull requests.

**Limits of the comparison.**

- Sections 1 to 4 were made at the level of decisions and rules. For section 5, every property row that records a divergence from the 1.1 schema was read (203 of 276), and the doubtful cases were checked against the 1.1 schema files and mBB `main`. The property rows were not compared one by one with the 2.0 schemas, so the lists are not a complete diff.
- The toolkit's `out/divergence_report.md` is not committed and was not generated here. It compares the model with the 1.1 artifacts, so it would not show the differences from 2.0 listed below.
- Nothing in the toolkit, the registers or mBB was changed.

## Why the two diverge

1. **Baseline.** The toolkit's inputs are the 1.1 files in `review-1.1/inputs/` (seven guides, seven schemas, seven SHACL files). Its profiles declare version 1.1 and conformance URIs such as `https://w3id.org/cdif/core/1.1`. mBB declares `/2.0`. The toolkit does not refer to mBB or to the registers.
2. **Authority rule (D01).** Where a guide and its schema disagree, the guide is taken as correct and the schema is recorded as a "schema correction". Register C settled many of the same findings in the other direction, by correcting the guide to match the schema. Most of the conflicts in section 2 follow from this one rule.
3. **Scope.** The toolkit models seven profiles: Core, Discovery, DataDescription, DataStructure, Codelist, ConceptScheme and Manifest. Provenance was removed (D08). Access, NIAID and XAS are not modelled. mBB has nine modules and six composites.

## 1. Where the toolkit agrees with the 2.0 decisions

| Topic | Toolkit | mBB 2.0 |
|---|---|---|
| Catalogue record is a `schema:Dataset` with `schema:additionalType` `dcat:CatalogRecord` given as an IRI | D59, R-CORE-11 | G1, IG-1.1-additionalType |
| `cdi:DataStructure` and `cdi:DataStructureComponent` are abstract | D30, D53 | IG-1.5-abstractDS |
| A structure needs at least one component; "components or a key" is dropped | D68 (R-DS-05 dropped) | Decision of 27 Nov |
| Component kinds are fixed per layout | R-DS-02 to R-DS-04 | Decision of 27 Nov |
| One key class and one key property across Data Description and Data Structure (the names differ, see C1) | D70 | F6, K3 |
| A foreign key requires `cdif:references` | D04 | In the schema since 25 Sep |
| An interval needs at least one bound, not both | D05 | SH-2.2-temporal |
| A `time:TimePosition` requires `time:hasTRS` and `time:numericPosition` | D05 | SH-1.3-numpos |
| A grant with only a description fails | R-CORE-07 | SH-2.1-grant |
| An Action's target requires `schema:urlTemplate` | D33 | IG-1.1-entryPoint |
| Thirteen Action types | D64 | `action` block |
| `cdi:fingerprint` dropped in favour of `spdx:checksum` | D70 | F2 |
| Codelist `skos:prefLabel` may be language-tagged | D61 | #149 |
| `cdif:takesSubstantiveValuesFrom` is single-valued | properties row 40 | IG-1.4-takesSubstantive |
| `cdif:hasWeight` and `cdif:appliesTo` are references only | properties rows 178, 179 | #178 |
| "Recommended" is a SHACL Warning with no JSON Schema constraint | D39, D56 | SH-3.5-severity |
| Dates stay plain strings with patterns; no context coercion | D46 | E8, C5 |
| Profiles combine as a conjunction; Manifest builds on Core | D57, D75 | Composites as `allOf`; SH-3.1-selfcontained |
| `schema:` is `http://schema.org/`; `cdif:` is `https://w3id.org/cdif/` | D31 | `context/cdif-context-2.0.jsonld` |
| Context classes are reached by `sh:node` from the property that leads to them, not selected by type | D40, D21 | Same lesson as the `schema:Action` and `schema:Dataset` over-reach fixes |

The toolkit also adopts six SHACL-only rules from 1.1 that mBB already ships (D68: R-CORE-09, R-DD-03, R-DD-04, R-DD-05, R-DD-08, R-CS-03).

## 2. Where the toolkit reverses a recorded decision

Each row is a place where records valid under one side would fail under the other, or where the key names differ.

### Keys and variable links

| # | Topic | Toolkit | mBB 2.0 |
|---|---|---|---|
| C1 | Key class and property names | `cdif:PrimaryKey`, `cdif:hasPrimaryKey` (D70, D29) | `cdif:Key`, `cdif:has_PrimaryKey` (F6, #157) |
| C2 | Key members | `cdi:ComponentPosition` dropped; `cdif:isComposedOf` is an `@list` of `@id` references (D02) | Wrapper kept, with `cdi:indexes` and `cdi:value`, and position checks added (#171, SH-2.4-key) |
| C3 | Component to variable | `cdif:isDefinedByRepresentedVariable` (D03) | `cdif:isDefinedBy_Variable`, renamed on purpose because the target may be an InstanceVariable |
| C4 | Concept link on a variable | InstanceVariable keeps `cdif:uses` beside `cdif:usesConcept` inherited from RepresentedVariable (D62, D69) | One name, `cdif:uses_Concept`, on both (F4, #154) |

### Guide taken over schema

| # | Topic | Toolkit | mBB 2.0 |
|---|---|---|---|
| C5 | DimensionGroup | Kept, as `cdif:usesDimensionGroup`, and added to schema and SHACL (D06) | Removed from the guide (IG-1.5-dimensionGroup, #178) |
| C6 | `cdif:typeOfStatistic` | `skos:Concept` only (D69) | String, DefinedTerm, reference or concept (IG-1.4-typeOfStatistic) |
| C7 | `cdif:for` on category statistics | `skos:Concept` (properties sheet: the schema's `cdi:Category` is "a schema correction") | `cdi:Category` or a reference (IG-1.4-catFor) |
| C8 | `cdif:definition` with `cdif:externalDefinition` | Mutually exclusive, Violation (R-DS-09) | May be given together (IG-1.5-rvDefExclusive, #178) |
| C9 | LinkRole target | `schema:target` required, and its `schema:url` required (D33) | LinkRole requires only `@type` and `schema:linkRelationship`; the target is recommended |
| C10 | `cdif:displayLabel` | Single string on value domains (D69); language-tagged on RepresentedVariable (D25) | Array of plain strings (F8, #152, IG-1.5-rvDisplayLabel) |
| C11 | Narrower value types | `schema:roleName` is DefinedTerm or string (D69); a string in `cdif:semantic` or `cdif:hasIntendedDataType` must be a URI (D67); `schema:Place` name loses the DefinedTerm alternative | All three keep the wider union (`cdifConceptOrTermOrString`) |

### Severity and strictness

| # | Topic | Toolkit | mBB 2.0 |
|---|---|---|---|
| C12 | Organization identified by an `@id` alone | Removed from SHACL (R-CORE-04) | Kept, decision of 2 Dec (SH-2.1-org) |
| C13 | Declaring conformance to a profile | SHACL Violation (R-CORE-08) | SHACL Warning on purpose; the JSON Schema `contains` is the hard check (SH-1.5-profileWarn) |
| C14 | Empty `schema:variableMeasured` | At least one variable where Data Description is declared (R-DD-01) | Empty list allowed, for the ADA records (A6, SH-2.4-vm) |
| C15 | `schema:creator` | Must be an `@list` (D35) | `@list` or plain array (B11 [T3], G9) |
| C16 | URL schemes | Identifier and labelled-link URLs must be http(s); labelled-link `schema:url` required (D36, properties rows 45, 144) | Any URI scheme, with a Warning asking for http(s) (SH-2.1-idUrl, SH-2.1-creativework) |
| C17 | Long and Dimensional structures | "Exactly one descriptor and one value" is a Warning (R-DS-07, D68); no rule for exactly one identifier or for a required dimension | Violations (decisions of 27 Nov) |
| C18 | URI-shaped strings | Five SHACL Violations (R-CORE-10a to e, D62) | Guidance only; no such shapes are shipped (V16) |

### Time and geometry

| # | Topic | Toolkit | mBB 2.0 |
|---|---|---|---|
| C19 | Named-era bounds | `@id` references; `time:hasTRS` an IRI reference only (D05) | URI strings; `time:hasTRS` a string or a reference |
| C20 | Mixed bounds | An era bound with a numeric bound is forbidden (R-DISC-03) | Allowed |
| C21 | `schema:temporalCoverage` object | May be a bare `time:Instant` (D46) | Must be a `time:ProperInterval` |
| C22 | Geometry | `@type` must be one of seven `sf:` classes; `geosparql:crs` dropped; `geosparql:asWKT` repeatable (D50) | `@type` optional and not checked; a single required `asWKT`; `crs` kept (IG-1.2-simpleFeature) |

## 3. What the toolkit decides that the registers left on hold

| Topic | Toolkit | mBB 2.0 |
|---|---|---|
| Property names | Every CDIF property taken from DDI-CDI moves to `cdif:` and becomes camelCase: 59 renames, in one switch with a generated converter and no transition release (D29, D41). Examples: `cdi:has_DataStructureComponent` becomes `cdif:hasDataStructureComponent`; `cdi:isStructuredBy` becomes `cdif:isStructuredBy` | E2 to E6, on hold pending the DDI-CDI usage decision |
| `cdi:` namespace | `http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/` (D31) | `.../DDI-CDI/1.0/RDF/` |
| `cdi:TabularTextDataSet` | Open (D32) | Settled 2 Dec: delimited or fixed-width, `cdif:hasPhysicalMapping` required (K1, SH-2.4-ttds) |
| Archive parts | `schema:hasPart` typed by a new union; recorded in the toolkit as a breaking change (D69) | Not checked against the Manifest schema for this comparison |

The rename is the largest single change. It would affect every existing record, the converters and `cdifnexmetadata`.

## 4. Effect of generating the SHACL from the model

- Generated shapes would replace the hand-written ones, including their messages and the target exclusions added during the 2.0 review (for example, the parts of a distribution and workflow steps).
- Toolkit rules have two severities, violation and warning. mBB also uses Info for advisory findings.
- The toolkit's choice to reach context classes through `sh:node` (D40) is compatible with mBB and avoids the over-reach that class-selected shapes caused.

## 5. Toolkit schema changes: effect on 1.1 records and status in 2.0

This table lists the changes the toolkit model makes to the published 1.1 JSON Schemas. For each it says whether a record that is valid under the 1.1 schema would fail, and where the change stands in the mBB 2.0 schemas.

**How to read it.**

- The toolkit has not generated a JSON Schema yet; the generator is a later stage. "Breaking" is judged from the model: cardinality, value type and JSON shape in `properties.csv` and `profile_selection.csv`, with the serialisation rules D35 (ordered values as `@list`) and D66 (a repeatable value is an array, except in Codelist and ConceptScheme).
- The 1.1 schemas were read from `review-1.1/inputs/json_schemas/`. They ignore unknown keys. So a renamed key fails only where the new key is required; elsewhere the old key stops being checked, which is a silent loss and is counted as breaking here.
- The toolkit plans a converter for the renames (D29), with no transition release.
- 2.0 status: **Same** means 2.0 already does this. **Incompatible** means 2.0 decided otherwise, or a record that satisfies one side fails the other. "Not in 2.0" means the toolkit adds a restriction that 2.0 does not have and no register decision opposes. "Wider in 2.0" means 2.0 accepts the toolkit form and another form. "On hold" means the registers defer the question.

### Property keys, class names and namespaces

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S1 | 51 property keys move from `cdi:` to `cdif:` (three also lose the underscore), for example `cdi:has_DataStructureComponent` to `cdif:hasDataStructureComponent`, `cdi:isStructuredBy` to `cdif:isStructuredBy` (D29, D41) | **Yes**: every Data Description and Data Structure record | On hold. E2 to E6. 2.0 keeps the 1.1 keys, apart from the keys it has already renamed. S3 to S5 are particular cases of S1 and S2, listed separately because 2.0 took a decision on them |
| S2 | 8 `cdif:` keys lose the underscore, for example `cdif:has_Statistics` to `cdif:hasStatistics`, `cdif:formats_InstanceVariable` to `cdif:formatsInstanceVariable` (D41) | **Yes**: every record using them | On hold. E6 |
| S3 | Component to variable: `cdif:isDefinedBy_Variable` becomes `cdif:isDefinedByRepresentedVariable` (D03) | **Yes**: every structure with a dimension or identifier component, where the key is required | **Incompatible**. 2.0 keeps `cdif:isDefinedBy_Variable` |
| S4 | Key properties: `cdi:has_PrimaryKey`, `cdi:has_ForeignKey` become `cdif:hasPrimaryKey`, `cdif:hasForeignKey` (D29, D41) | **Yes**: every record with a key | **Incompatible**. 2.0 renamed them to `cdif:has_PrimaryKey`, `cdif:has_ForeignKey` (#157) |
| S5 | Concept link: `cdif:uses_Concept` becomes `cdif:usesConcept` on RepresentedVariable; InstanceVariable keeps `cdif:uses` as a separate property (D41, D62) | **Yes**: every variable using `cdif:uses_Concept` | **Incompatible**. 2.0 has one name, `cdif:uses_Concept`, on both (F4, #154) |
| S6 | Dataset-level key class: `cdif:Key` becomes `cdif:PrimaryKey` (D70) | **Yes**: Data Description records with a dataset key | **Incompatible**. 2.0 went the other way: `cdif:Key` in both profiles (F6, K3) |
| S7 | `cdi:` prefix bound to `.../DDI-CDI/1.1/RDF/` (D31). The 1.1 Data Description and Discovery schemas pin `.../1.0/RDF/` | **Yes**: if the generated schema pins the prefix; in any case every `cdi:` class IRI changes in the RDF | **Incompatible**. 2.0 pins `.../1.0/RDF/` |
| S8 | Conformance URIs stay at `/1.1` | No | **Incompatible**. 2.0 requires the `/2.0` URIs |

### Keys and data structures

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S9 | Key members: `cdi:ComponentPosition` wrapper dropped; `cdif:isComposedOf` is `{"@list": [...]}` of `@id` references (D02, D35) | **Yes**: every record with a key | **Incompatible**. 2.0 keeps the wrapper and requires `cdi:indexes` and `cdi:value` on it (#171) |
| S10 | Bare `cdi:DataStructure` type no longer accepted (D30) | **Yes**: only records typing a structure with the superclass alone; none in the review sources (D30) | **Same**. IG-1.5-abstractDS |
| S11 | A structure needs at least one component; a structure with only keys fails (D68, R-DS-05 dropped) | **Yes**: keys-only structures | **Same**. Decision of 27 Nov |
| S12 | Foreign key: `cdif:references` required (D04) | **Yes**: foreign keys without it | **Same**. Required since 25 Sep |
| S13 | Descriptor component: `cdif:refersTo` required, target a VariableValueComponent (D11) | **Yes**: descriptor components without it | **Incompatible**. 2.0 leaves it optional on purpose; SHACL checks the target type (SH-2.5-refersTo) |
| S14 | `cdif:definition` and `cdif:externalDefinition` mutually exclusive (R-DS-09) | **Yes**: variables that give both | **Incompatible**. 2.0 allows both together (IG-1.5-rvDefExclusive) |
| S15 | `cdif:semantic` and `cdif:hasIntendedDataType`: a string value must be a URI (D67) | **Yes**: plain-text values | **Incompatible**. 2.0 keeps any string (`cdifConceptOrTermOrString`) |
| S16 | DimensionGroup added: `cdif:usesDimensionGroup`, `cdif:hasDimensionComponent` (D06) | No: an addition | **Incompatible**. 2.0 removed DimensionGroup from the guide; it is not in the schema (IG-1.5-dimensionGroup) |
| S17 | `cdif:displayLabel` on RepresentedVariable may be language-tagged (D25) | No: a widening | **Incompatible**. 2.0 accepts plain strings only, so a tagged label fails there (IG-1.5-rvDisplayLabel) |

### Data Description

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S18 | `cdif:uses` on InstanceVariable: single value instead of an array; inline RepresentedVariable alternative dropped (D62, D69) | **Yes**: every variable that uses it (1.1 requires an array) | **Incompatible**. 2.0: `cdif:uses_Concept`, an array (F4) |
| S19 | `cdif:displayLabel` on TextMapping: single string instead of an array (profile selection) | **Yes**: every mapping that uses it | **Incompatible**. 2.0: array of strings (F8, #152) |
| S20 | `cdif:typeOfStatistic`: `skos:Concept` only (D69) | **Yes**: string and DefinedTerm values | **Incompatible**. 2.0 keeps string, DefinedTerm, reference or concept (IG-1.4-typeOfStatistic) |
| S21 | `cdif:for` on category statistics: `skos:Concept` instead of `cdi:Category` | **Yes**: inline `cdi:Category` values | **Incompatible**. 2.0 keeps `cdi:Category` or a reference (IG-1.4-catFor) |
| S22 | A record declaring Data Description must list at least one variable (R-DD-01) | **Yes**: only a record that declares the profile with an empty `schema:variableMeasured` | **Incompatible**. 2.0 allows the empty list on purpose (A6, SH-2.4-vm) |
| S23 | `cdi:fingerprint` no longer modelled (D70) | No: the key is ignored, not rejected | **Same**. F2: `spdx:checksum` is used |

### Core

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S24 | `schema:license`: single value instead of an array (profile selection 0..1) | **Yes**: every record with a licence (1.1 requires an array) | **Incompatible**. 2.0 keeps the array |
| S25 | `schema:distribution`: profile selection still says 0..1 although the properties sheet was corrected to 0..*. Probably an oversight in the workbook | **Yes**: every record with a distribution, if generated as it stands | **Incompatible**. 2.0 keeps the array |
| S26 | `schema:creator` must be `{"@list": [...]}` (D35) | No: 1.1 already requires it | Wider in 2.0. 2.0 accepts `@list` or a plain array (B11 [T3], G9) |
| S27 | LinkRole: `schema:linkRelationship` required | **Yes**: links without a relationship | **Same**. Required in `linkRole` |
| S28 | LinkRole: `schema:target` required, and its `schema:url` required (D33) | **Yes**: links without a target or target URL | **Incompatible**. 2.0 leaves the target optional |
| S29 | LinkRole `schema:linkRelationship` and Contributor `schema:roleName`: DefinedTerm or string; `skos:Concept` dropped (D69) | **Yes**: values given as a `skos:Concept` | **Incompatible**. 2.0 keeps `cdifConceptOrTermOrString` |
| S30 | Checksum: `spdx:algorithm` and `spdx:checksumValue` required | **Yes**: checksums missing either | **Same**. Required in `dataDownload` |
| S31 | Checksum value must be hexadecimal (D71) | **Yes**: other encodings, such as base64 | Not in 2.0. 2.0 accepts any string |
| S32 | URLs must be http(s): `schema:url` on Identifier, LabeledLink, DataCatalog and a link target (D36) | **Yes**: values in another scheme, such as `doi:` or `ftp:` (1.1 has `format: uri`, which is not enforced) | **Incompatible**. 2.0 accepts any URI scheme and warns in SHACL (SH-2.1-idUrl) |
| S33 | Date properties get ISO 8601 patterns (D46) | **Yes**: free-text dates, which 1.1 accepts | **Same**. C5. The patterns were not compared character by character |
| S34 | `schema:email` on a contact point gets a pattern (D36) | **Yes**: strings that are not an e-mail address | Not in 2.0. 2.0 checks the pattern in SHACL only |
| S35 | WebAPI `schema:termsOfService`: an array, 1..* (IG cardinality) | **Yes**: every WebAPI distribution (1.1 has a single value), unless the generator accepts both forms | **Incompatible**. 2.0 keeps a single value: string, reference or LabeledLink (SH-2.1-tos) |
| S36 | Catalogue record `schema:additionalType`: IRI references only (R-CORE-11) | No: 1.1 already requires `{"@id": "dcat:CatalogRecord"}`; only an extra plain-string item would fail | **Same**. G1 |
| S37 | Action: 13 types; target requires `schema:urlTemplate` (D64, D33) | No: as in 1.1 | **Same** |

### Discovery

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S38 | Named-era bounds `time:intervalStartedBy`, `time:intervalFinishedBy`: `{"@id": ...}` instead of a URI string (D05) | **Yes**: every interval bounded by named eras | **Incompatible**. 2.0 keeps URI strings |
| S39 | `time:hasTRS`: `{"@id": ...}` instead of a string (D05) | **Yes**: every numeric interval | Wider in 2.0. 2.0 accepts a string or a reference |
| S40 | `time:Instant` requires `time:inTimePosition` (D05) | **Yes**: instants without a position | **Incompatible**. 2.0 has a calendar instant that carries `time:inXSDDate` and no position |
| S41 | An interval may not mix an era bound and a numeric bound (R-DISC-03) | **Yes**: mixed intervals | **Incompatible**. 2.0 allows the mix |
| S42 | An interval needs at least one bound (R-DISC-04) | No: as in 1.1 | **Same**. SH-2.2-temporal |
| S43 | `schema:temporalCoverage` also accepts a bare `time:Instant` (D46) | No: a widening | **Incompatible**. In 2.0 an object value must be a `time:ProperInterval` |
| S44 | Geometry `@type` must be one of seven `sf:` classes (D50) | **Yes**: any other type value (1.1 does not check it) | Not in 2.0. 2.0 leaves the type unchecked: optional, should be an `sf:` type (IG-1.2-simpleFeature) |
| S45 | `geosparql:asWKT` required on a geometry (D50) | **Yes**: geometries without WKT | **Same**. Required when a geometry is given |
| S46 | `geosparql:asWKT` repeatable, written as an array (D50) | **Yes**: the single-object form, unless the generator accepts both | **Incompatible**. 2.0 has a single value object |
| S47 | `geosparql:crs` no longer modelled (D50) | No: the key is ignored, not rejected | **Incompatible**. 2.0 keeps it |
| S48 | Place `schema:name`: string only; DefinedTerm alternative dropped | **Yes**: names given as a DefinedTerm | **Incompatible**. 2.0 keeps the DefinedTerm alternative |
| S49 | `dqv:value`: DefinedTerm or string. The workbook notes that 1.1 also allows a number but records no resolution | **Yes**: numeric values, if generated as it stands | **Incompatible**. 2.0 accepts a string or a number and removed DefinedTerm (G7) |

### Manifest

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S50 | `schema:subjectOf` (catalogue record) required | **Yes**: manifest records without one | **Same**. K5 |
| S51 | QuantitativeValue `schema:value` required | **Yes**: size objects without a value | Not in 2.0. Optional in 2.0 |
| S52 | `schema:hasPart` typed by a four-member union (D69); the toolkit records this as breaking | **Yes**: parts typed only as another CreativeWork subclass, such as `schema:SoftwareSourceCode` | Not in 2.0. 2.0 keeps the 1.1 list of accepted types |
| S53 | `schema:encodingFormat` on a part no longer required | No: a relaxation | Not in 2.0. Not compared |

### Codelist and ConceptScheme

| # | Toolkit change | Breaking for 1.1 records? | mBB 2.0 |
|---|---|---|---|
| S54 | ConceptScheme: `schema:identifier` and `schema:dateModified` added and required; the 1.1 schema has neither | **Yes**: concept schemes without them | Not in 2.0. 2.0 does not require them |
| S55 | ConceptScheme: `skos:inScheme` and `skos:definition` required on each concept | **Yes**: concepts without them | Not in 2.0. 2.0 requires only `skos:prefLabel` on a concept |
| S56 | Labels, definitions and notes may be language-tagged and repeated; properties from the guide added (`skos:altLabel`, `skos:topConceptOf`, `schema:creator` and others) (D25, D61) | No: widenings and additions; both profiles accept a single value or an array (D66) | **Same**. Language-tagged `skos:prefLabel` in Codelist is in 2.0 (#149). The added properties were not compared |

**Totals.** 56 changes are listed. 44 are breaking for records valid under 1.1 and 12 are not.

| 2.0 status | Changes | Of which breaking for 1.1 |
|---|---|---|
| Same in 2.0 | 13 | 8 |
| Incompatible with 2.0 | 31 | 26 |
| Not in 2.0 | 8 | 7 |
| Wider in 2.0 | 2 | 1 |
| On hold in 2.0 | 2 | 2 |

### SHACL-only changes

These toolkit rules cannot be expressed in JSON Schema. They do not change whether a record passes the schema, but they change the validation report.

| Toolkit rule | Change from the 1.1 SHACL | mBB 2.0 |
|---|---|---|
| R-CORE-04: an organisation needs a name or an identifier | An `@id` alone no longer suffices | **Incompatible**. Kept, decision of 2 Dec (SH-2.1-org) |
| R-CORE-08: the catalogue record declares the profile | Warning raised to Violation | **Incompatible**. Warning on purpose (SH-1.5-profileWarn) |
| R-CORE-10a to e: a URI-like string must be written `{"@id": ...}` | New Violations | **Incompatible**. Guidance only (V16) |
| R-DS-07: a long structure has one descriptor and one value component | Warning | **Incompatible**. Violation, with exactly one identifier component also required |
| R-DS-02 to R-DS-04: component kinds per layout | New | **Same**. Decision of 27 Nov; 2.0 also requires a dimension in a Dimensional structure |
| R-CS-04, R-CS-05, R-CL-03, R-CL-04: one `skos:prefLabel` per language | Violation stated explicitly | Not compared |
| R-DISC-05 to R-DISC-11: WKT keyword matches the geometry type | New Warnings | Not in 2.0 |
| R-DS-06, R-DS-08, R-DS-10: dimension groups, foreign-key length, descriptor target in the same structure | New Warnings | Not in 2.0 |
| R-DD-10, R-DS-11: key members are instance variables (dataset key) or represented variables (structure key) | New Violations | Not in 2.0; 2.0 keys reference variables through `cdi:indexes` |
| D40: context classes reached by `sh:node`, no `sh:targetClass` | Changes which nodes each shape selects | Compatible in principle; 2.0 shapes are hand-written with their own targets and exclusions |
