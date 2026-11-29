# Impact of the CDIF 1.1 review reports on the metadata building blocks

Updated 29 November 2026. This version itemizes every finding in the reports and checks each one twice:

- against the **published 1.1 release**: the `profile-*` release repositories at `origin/main`, tag `v1.1.1`;
- against the **2.0 draft**: metadataBuildingBlocks (mBB) `_sources` at `a43568338e` (identical to `origin/main` `8deb6e6e72`), and for the guides, the release repositories' `updates` branches.

Earlier versions: 27 November (first review, against mBB `5138a2d720`); 28 November (H1 and H2 fixed).

## Scope and method

- **Documents.** The six `.docx` files by Joachim Wackerow in this folder; `CDIF__Some_analyses_of_the_current_stage.zip` holds byte-identical copies. Three are reviews of the 1.1 artifacts and are itemized in full: the JSON Schema review (register A), the SHACL review (register B) and the guide/schema consistency report (register C). The three UML-model documents are covered in section D. `cdif_challenges.pdf` and `ea_relationship_matrix.pdf` were not reviewed.
- **1.1 side.** Each finding was first confirmed against the files he reviewed. The `*StructuredSchema.json`, rule files and implementation guides were read with `git show origin/main:<file>` from the seven release clones.
- **2.0 side.** The `updates` branch StructuredSchema files are JSON-identical to mBB's `resolvedSchema.json` for all seven profiles, so the schema verdicts hold for both. SHACL was tested against bundles emitted with `validate_shacl.py <module> --emit-shapes`. The 2.0 guides were last edited on 15 November, before the reports, and mostly only to change conformance URIs to `/2.0`. The Data Structure, Codelist and Concept Scheme guides were largely rewritten.
- **Probes.** Schema findings: a valid example from each mBB module validates against both versions, so each finding was reproduced as a one-change mutation of it and run against both. SHACL findings: pyshacl on a small graph per finding, with a control wherever "no result" could mean the shape never fired. Guide findings: guide text compared with the schema, and the guides' JSON examples validated against both schema versions.
- **States.** *resolved*; *partly* (what remains is stated); *open*; *intended* (the repository records it as deliberate); *n/a* (the term is gone, or the finding is not a defect). For the guides, *resolved (guide)* or *(schema)* says which side moved, and *new divergence* means a change fixed one mismatch and opened another.
- Probe scripts and full outputs are in the session scratchpad. They are not committed.

## Bottom line

| Register | Findings | Resolved | Partly | Open | Intended | Other |
|---|---|---|---|---|---|---|
| A. JSON Schemas | 69 | 14 | 15 | 39 | 1 | – |
| B. SHACL shapes | 104 | 22 | 21 | 50 | 4 | 7 not a defect or n/a |
| C. Guides vs schemas | 132 | 46 | 23 | 57 | – | 3 new divergence, 3 no defect |

1. **The schema fixes since 1.1 went to the structural holes.** Archive parts, data structure layouts, locator mappings, the structure-attachment rule, keys and the tabular vocabulary are fixed (A1, A3, A4, A7, B9, F6, F7). Most description texts, literal checks and the remaining untyped objects are open.
2. **SHACL moved further than the schemas.** The empty Concept Scheme file, the conformance shapes that never fired, untyped codelist concepts, the dead temporal rule, the broken namespace sniffing, the e-mail and interval regexes, `sh:filterShape` and the missing component-kind rules are all fixed. Still open: the vacuous archive shape, untargeted `PropertyValueSpecification` variables, unchecked key positions, and extension bundles that carry no Core shapes.
3. **Almost all guide fixes are in the Codelist, Concept Scheme and Data Structure guides.** The Core, Discovery, Manifest and Data Description guides are unchanged apart from URIs. Their catalog-record examples still fail the 2.0 schema, which was the report's first finding.
4. **The 2.0 drafts contain new defects the reports could not have seen** (section 3).

## 1. Corrections to the earlier versions of this review

- Section 7 said untyped WebAPI distributions are rejected. **That is true of Data Description only.** The 2.0 Core schema still accepts a WebAPI distribution, and its `potentialAction`, without `@type` (A5).
- The typo list missed `minimima` (A.3 C10).
- H5 said the untyped codelist root "was not tested against SHACL". Tested now: the codelist shapes still select only a scheme typed `skos:ConceptScheme` (SH-2.6-schemeType).
- Alias map for the old IDs: H1 → A1; H2 → A3; H3 → A6; H4, H5 → A5, G2, G3; H6 → B11; H7 → C5; H8 → SH-1.2-archive; H9 → SH-1.7-pvs; H10 → C6; S1 → C5, SH-1.3-datemod; S2 → SH-2.1-grant; S3 → SH-2.1-org; S4 → SH-1.3-numpos; S7 → SH-1.2-catrec; S8 → SH-2.1-placement; S9 → SH-3.2-template; S10 → SH-3.3-dsparts; S11 → SH-1.7-pdt; T1 → A9; T2 → B7; T3 → B11; T4 → C4; T5 → B1; T6 → B2.

## 2. Where the reports are wrong or overstated about 1.1

- **SHACL M5, year-only `dateModified`.** The report has the directions swapped. 1.1 SHACL rejects `"2020"` and the 1.1 JSON Schema accepts it; both still do in 2.0.
- **SHACL 2.1, identifier `{@id}`.** Not a difference: the JSON Schema rejects it too.
- **SHACL 2.4, Statistics.** The 1.1 schema already requires `cdi:statistic`, `cdif:has_Statistics` and `cdi:for`, so SHACL is not stricter.
- **SHACL 2.4, concept values of `cdif:physicalDataType`.** Rejected only when the concept is a blank node; a concept with an `@id` passes.
- **SHACL 2.5, DescriptorVariable `hasValuesFrom` "exactly 1".** Not stricter: the schema requires a single object.
- **SHACL 1.4.** There are 7 anonymous `sh:prefixes` lists in each of the Data Description and Data Structure files, not 8. The `qualityMeasurementNode` sentence swaps which side uses `schema:additionalProperty`; section 2.2 states it correctly.
- **Guides 1.6.** The Concept Scheme example is incomplete but valid against the 1.1 schema, because `subjectOf` is optional there.
- **Guides 1.2, 1.3 and the JSON Schema review B6.** "Not required" for `subjectOf` and "`{}` is valid" are true of the module schemas the release repositories ship. A composite such as `CoreDiscovery` requires `subjectOf` through `cdifCore`.

## 3. New defects in the 2.0 drafts

| Where | Defect |
|---|---|
| Codelist and Concept Scheme guides (`updates`) | Code blocks contain `\[` and `\\\[`, so every JSON example is invalid as written; the files open with `\---` instead of `---` front matter |
| Data Structure guide (`updates`, lines 89, 97, 114) | Lists `cdi:DataStructure` as an allowed structure type; the 2.0 schema rejects it |
| Data Structure guide | Does not say that a Dimensional structure now requires a dimension component; still says the Long layout inherits `has_ForeignKey`, which neither schema version gives it |
| Data Structure guide, DataDownload copy | Omits `contentUrl`, `spdx:checksum` and provider, so it no longer matches Core |
| Core guide (lines 591–595) | Still calls `contentUrl` required; 2.0 makes it conditional (a `schema:Collection` bundle needs `hasPart` instead) |
| Data Description guide (line 109) | Still says `cdif:uses` references the RepresentedVariable; the 2.0 schema says an RV is not a legal value. The real link, `cdif:isDefinedBy_RepresentedVariable`, is undocumented |
| Discovery guide (`updates`, line 295) | DefinedTerm identifier: the new description says "string or PropertyValue" and the unchanged Content line says "string.uri or object reference" |
| `_sources/schemaorgProperties/additionalProperty/rules.shacl:47` | `sh:severity sh:info` (lowercase), not a SHACL term. Results come out with severity "info", so a filter on `sh:Info` misses them |
| SHACL, missing `skos:prefLabel` | Now reported twice in the Codelist and Concept Scheme bundles as well as Data Description and Data Structure |

## 4. Largest open items

Validation holes, where an invalid record passes:

- **JSON Schema:**
  - untyped WebAPI distribution, `potentialAction`, spatial Place and codelist root (A5, G3);
  - `schema:creator: {}` (B11);
  - any string as a date (C5);
  - illegal language-tagged values (C6);
  - TextMapping properties unchecked in Manifest parts (K2).
- **SHACL:**
  - an archive with no parts (SH-1.2-archive);
  - `PropertyValueSpecification` variables (SH-1.7-pvs);
  - key positions (SH-2.4-key);
  - description-only grants and `@id`-only Organizations (SH-2.1-grant, SH-2.1-org);
  - an untyped codelist scheme (SH-2.6-schemeType).
- **Both:** extension bundles carry no Core shapes, so a Data Description bundle alone never checks the dataset's name or licence (SH-3.1-selfcontained).

Rules that reject reasonable records:

- **JSON Schema:**
  - a Long structure given by `@id` (A9);
  - `dcat:Dataset` beside `schema:Dataset` (B7);
  - a plain array of creators (B11);
  - `additionalType` as the string `"dcat:CatalogRecord"` (C4);
  - language-tagged codelist labels (B1);
  - an array `@context` (B2).
- **JSON Schema:** an IRI-only `termsOfService`, which SHACL accepts (SH-2.1-tos).

Text that contradicts the constraints:

- **Schema descriptions:** B3 (`physicalDataType` "required"), B4 (`fileSize`), B6 ("composes cdifCore"), B8 (PropertyValue "must"), B10 (`@context` "must exactly match").
- **Guide examples:** the Core, Discovery, Manifest and Data Description catalog-record examples (IG-1.1-additionalType, IG-1.2/1.3/1.4-conformance).

## 5. Decisions for the CDIF authors

| Topic | State on `main` |
|---|---|
| Empty variable list (Schema A6) | Allowed on purpose, without a conformance claim |
| Dimensional structure (D30) | A dimension is now required; should identifier components be excluded? |
| Long structure (D30) | Declares a primary key but no foreign key, while the guide says it inherits one |
| Data cube archive parts (A2) | Nothing required beyond the type; should mappings be? |
| Catalog record (G1; guides 2.2) | Still typed `schema:Dataset`. Three guides now show the schema's form; Core, Discovery, Manifest and Data Description guides show three others |
| Closed `@type` enum and `@list`-only creators (B7, B11) | Intended or not; if intended, the descriptions should say so |
| `cdif:` namespace | Terms are still defined nowhere (`https://w3id.org/cdif/Key` returns 404). `cdif` is now an optional `@context` prefix in Data Description and Data Structure; nothing requires it |
| Terms placed in `cdi:` (E5) | Keys and `qualifies` moved to `cdif:`. Whether `cdi:has_DataStructureComponent` and `cdi:indexes` exist in DDI-CDI 1.0 was **not** checked |
| Component and variable classes in the DS guide (IG-1.5, IG-2.6-namespace) | Guide uses `cdif:`, schema `cdi:`; `cdif:ValueAndConceptDescription` vs `cdi:` likewise |
| Primary key (D02, F6) | One class `cdif:Key`, 1-based everywhere, but still two properties: `cdif:hasPrimaryKey` (dataset) and `cdif:has_PrimaryKey` (structure) |
| `DimensionGroup` (D06) | Defined in `cdifDataStructure/schema.yaml:398` but referenced by nothing, so absent from the resolved schema; still described in the DS guide |
| Duplicate terms (E1–E4, F1–F5, F8) | identifier, name, unit, description, definition, file size, checksum, variable concept, role, display label |
| SKOS concept shapes (K4) | Codelist concepts and concept-scheme concepts require different properties; codelist concepts are untyped |
| Conformance severity (SH-3.2-template) | Five targeting patterns and two severities; the Codelist and Concept Scheme checks default to Violation, the rest are warnings |

The UML-model documents mostly concern the model, not the blocks. Their effect on mBB runs through these decisions: the model can follow only one side where guide and schema disagree (D01).

## 6. Suggested order of work

1. **Quick, no record at risk:**
   - the lowercase `sh:info`;
   - the typos (C10);
   - the escaped JSON and front matter in the Codelist and Concept Scheme guides;
   - `cdi:DataStructure` in the DS guide;
   - the description texts B3, B4, B6, B8, B10 and C9.
2. **Catalog-record examples** in the Core, Discovery, Manifest and Data Description guides: copy the form the DS, Codelist and Concept Scheme guides now use, then validate each guide example in CI (report recommendation 8).
3. **Validation holes** in section 4. Check existing records (mBB, release repositories, geochemistry) before tightening anything.
4. **Section 5**: take to the CDIF authors before the 2.0 release.

These changes reach published artifacts only at the next release. The 1.1 files the reports assessed are unchanged.

## Not checked

- Report findings that concern only the UML model (section D).
- Composite bundles in SHACL; only the seven module bundles were emitted.
- The guides' table 2.1 (which guide defines which class) is a map of the guides, not a list of defects, and was not itemized.
- Whether `cdi:` names the schemas use exist in DDI-CDI 1.0.
- The property spreadsheets, which still describe the earlier schemas.

# Registers

## A. JSON Schema review report

"Probe" = a one-change mutation of a valid example, run against both versions. Old IDs from the first version of this review are in brackets.

### A.1 Constraints that are vacuous or bypassable (report 1.1)

| ID | Finding | 1.1 | 2.0 | Evidence |
|---|---|---|---|---|
| A1 [H1] | Manifest archive parts: the `{}` branch switches off the tabular and data cube rules | confirmed | **resolved** | **1.1** (v1.1.1): `schema:distribution/items/allOf[0]/properties/schema:hasPart/items/allOf[1]` is `anyOf [ Data Cube rules, Tabular rules, {} ]`. The empty schema `{}` matches every value, so every archived file passes and neither set of rules is applied. **2.0** (mBB `ca06b80c11`, `cdifManifest/schema.yaml` ~l.329): the `anyOf` is replaced by type dispatch: `allOf[1]` = if `@type` contains `cdi:StructuredDataSet` then `$ref cdifDataCube`; `allOf[2]` = if `@type` contains `cdi:TabularTextDataSet` then `$ref cdifTabularData`. Parts of other types are unconstrained, as before. **Probe** (numeric delimiter, both switches true): 1.1 valid, 2.0 invalid. A tabular part without mappings now fails too. **Note:** profile-manifest's working copy is on `updates` (2.0); the 1.1 file is `git show v1.1.1:cdifManifestStructuredSchema.json` |
| A2 | Manifest data cube part has no requirements | confirmed | **open** | Probe: a `cdi:StructuredDataSet` part with only name and format passes both. Whether mappings are required is a decision |
| A3 [H2] | A Long structure also typed `cdi:DataStructure` skips its own rules | confirmed | **resolved** | Probe (Long + DataStructure, identifier only): 1.1 valid, 2.0 invalid. `cdi:DataStructure` is now abstract |
| A4 | `cdif:LocatorMapping` without `cdi:locator` passes | confirmed | **resolved** | Probe: 1.1 valid, 2.0 invalid in Data Description and in Manifest parts |
| A5 [H4, H5] | `@type` constrained by `contains` but not required | confirmed | **partly** | Now rejected untyped: temporal intervals, Data Description distributions and variables, Manifest parts. Still accepted untyped: Core WebAPI distribution, `potentialAction`, spatial coverage Place, codelist root. The resolved schemas still hold 68 such sites (64 in 1.1, same count method) |
| A6 [H3] | An empty `schema:variableMeasured` demands no conformance | confirmed | **intended** | Probe: valid in both. Deliberate since `ce49f83baa` (ADA records) |
| A7 | Data Structure record need not attach a structure | confirmed | **resolved** | Probe (DS conformance, no `cdi:isStructuredBy`): 1.1 valid, 2.0 invalid |
| A8 | `cdi:qualifies` rejects a measure component | confirmed | **resolved** | Probe: inline MeasureComponent under `cdif:qualifies` valid in 2.0. Property renamed `cdi:` → `cdif:qualifies` |
| A9 [T1] | A Long structure cannot use `{@id}` components | confirmed | **open** | Probe: invalid in both |

### A.2 Descriptions that contradict the constraint (report 1.2)

| ID | Finding | 1.1 | 2.0 | Evidence |
|---|---|---|---|---|
| B1 [T5] | Codelist `skos:prefLabel` "may be language-tagged"; only strings pass | confirmed | **open** | Probe: tagged value and array of tagged values invalid in both |
| B2 [T6] | `@context` "object or array"; arrays fail | confirmed | **open** | Probe: invalid in both, codelist and concept scheme |
| B3 | Data Description "adds a `cdif:physicalDataType` requirement"; not required | confirmed | **open** | Probe: mappings without it valid in both; description unchanged |
| B4 | Data Description announces `fileSize`, `fileSizeUofM` | confirmed | **open** | Root description unchanged. The module's own example still carries `cdif:fileSize` |
| B5 | Data Structure says `data_structure/1.0` and "`$defs`" for inline variants | confirmed | **resolved** | Description now says 2.0, calls DataStructure abstract; the three layouts are `$defs` |
| B6 | Discovery "composes cdifCore"; `{}` is valid | confirmed | **open** | Probe: `{}` valid for Discovery and Manifest in both. Description unchanged |
| B7 [T2] | Core `@type` enum bans `dcat:Dataset` and other vocabularies | confirmed | **open** | Probe: `["schema:Dataset","dcat:Dataset"]` invalid in both |
| B8 | Instance variable "must include PropertyValue"; PropertyValueSpecification accepted instead | confirmed | **open** | Probe: valid in both |
| B9 | Dimensional structure accepts an identifier-only structure | confirmed | **resolved** | Probe: 1.1 valid, 2.0 invalid. A dimension is now required (author decision D30); measures-only also fails now |
| B10 | Discovery `temporalCoverage` `@context` "must exactly match"; open object | confirmed | **open** | Still `additionalProperties: true` under that description |
| B11 [H6] | `schema:creator: {}` passes | confirmed | **open** | Probe: valid in both |
| B11 [T3] | A plain array of Persons as creator is rejected | confirmed | **open** | Probe: invalid in both; `@list` accepted |

### A.3 Smaller issues (report 1.3)

| ID | Finding | 1.1 | 2.0 | Evidence |
|---|---|---|---|---|
| C1 | String defaults on array-typed `@type` (23) | confirmed (23) | **resolved** | 0 in the 2.0 resolved schemas |
| C2 | `default: "missing"` sentinels (11 copies) | confirmed | **open** | 3 source sites: `cdifCodelist`, `linkRole`, `variableMeasured` schema.yaml |
| C3 | `minItems: 0`; single-branch `anyOf`/`allOf` | confirmed | **open** | Core still 4 × `minItems: 0`, 1 single-branch `anyOf`; single-branch `allOf` 6 copies in 1.1, 13 in 2.0 |
| C4 [T4] | Catalog record `additionalType` as the string `"dcat:CatalogRecord"` fails `contains` | confirmed | **open** | Probe: invalid in both |
| C5 [H7, S1] | No date format: `dateModified: "yesterday"` passes | confirmed | **open** | Probe: `"yesterday"`, `"2020-13-45"`, `datePublished: "yesterday"` valid in both |
| C6 [H10] | No `@language` pattern; `LanguageTaggedValue` allows `@type` + `@language` | confirmed | **open** | Probe: both cases valid in both |
| C7 | `oneOf` used in two places only | confirmed | **open** | Style; core 2 + manifest 1 unchanged |
| C8 | Unprefixed `countRows` / `countColumns` | confirmed | **resolved** | Removed from Manifest; the property description records why |
| C9 | Data Description `@context` description copied from Discovery | confirmed | **partly** | Text unchanged ("for discovery and data description"); `cdif` prefix now declared, `csvw`/`xsd` not |
| C10 | Typos | confirmed | **partly** | `liguistic` fixed. Still present: becasue, defintion, minimima, orginator, prsent, resoruce, servcie, "uset" |

### A.4 Structural hints (report 1.4)

| ID | Finding | 2.0 |
|---|---|---|
| J1 | Ship profiles as `allOf [core, extension]` with bundled `$defs` | **open**. Modules still omit core; composites do the composition (B6) |
| J2 | `$id` and version on every file | **open**. No resolved schema has a root `$id` |
| J3 | One discriminator pattern (`if @type contains X then $ref X`) | **partly**. Used for archive parts, mappings and structure layouts; not for WebAPI or Place (A5) |
| J4 | A negative test suite | **partly**. mBB has `tests/*-fail.json` checked by `test_fail_cases.py --strict`; 13 of 86 blocks have no `tests/` |

### A.5 Namespace and vocabulary drift (report 2.1)

| ID | Finding | 1.1 | 2.0 | Evidence |
|---|---|---|---|---|
| E1 | identifier under `schema:`, `cdi:`, `cdif:` | confirmed | **partly** | `cdi:identifier` gone; `schema:identifier` and `cdif:identifier` remain |
| E2 | name under `schema:` and `cdif:` | confirmed | **open** | `cdif:name` still on RepresentedVariable and MeasureComponent |
| E3 | `simpleUnitOfMeasure` under `cdi:` and `cdif:` | confirmed | **open** | Data Structure 2.0 has both; `cdi:describedUnitOfMeasure` gone |
| E4 | description as `schema:`, `cdi:description`, `cdif:descriptiveText`; definition as `skos:` and `cdif:` | confirmed | **open** | All still present |
| E5 | CDIF-coined terms in `cdi:` (`has_PrimaryKey`, `has_DataStructureComponent`, `indexes`) | confirmed | **partly** | Keys moved to `cdif:has_PrimaryKey` / `cdif:has_ForeignKey`, `qualifies` to `cdif:`. `cdi:has_DataStructureComponent` and `cdi:indexes` remain; whether DDI-CDI 1.0 defines them was **not** checked |
| E6 | Range-suffixed property names (`isDefinedBy_*`, `has_Statistics`, `uses_Concept`, ...) | confirmed | **open** | All still present; `isDefinedBy_RepresentedVariable` survives beside `isDefinedBy_Variable` |
| E7 | `cdif`, `csvw`, `xsd`, `bios`, `time` never declared in `@context` | confirmed | **partly** | Data Description and Data Structure now declare `cdif` (optional). None is required. `bios:` gone |
| E8 | `xsd:*` and other IRI values given as strings become literals | confirmed | **open** | Modelling decision; no context coercion |

### A.6 Duplicate ways to state one fact (report 2.2)

| ID | Fact | 2.0 |
|---|---|---|
| F1 | File size: `schema:contentSize`, `schema:size`, `fileSize` | **open** (B4) |
| F2 | Checksum: `spdx:checksum`, `cdi:fingerprint` | **open** |
| F3 | Unit: `unitText`/`unitCode`, `cdif:`/`cdi:simpleUnitOfMeasure` | **partly**: `describedUnitOfMeasure` gone (E3) |
| F4 | Variable concept: `propertyID`, `cdif:uses`, `cdif:uses_Concept` | **open** |
| F5 | Variable role: `cdif:role` and the component type | **open** |
| F6 [D02] | Primary key: two classes, two properties, two index bases | **partly**: one class `cdif:Key`, 1-based in both (`cdi:value` minimum 1), `cdi:indexes` a reference in both. Still two properties, `cdif:hasPrimaryKey` (dataset) and `cdif:has_PrimaryKey` (structure) |
| F7 | Tabular layout: `cdi:` in Data Description, `csvw:` in Manifest | **resolved**: both use the `cdi:` terms |
| F8 | `cdif:displayLabel` string or array | **open** |

### A.7 Modelling flaws (report 2.3)

| ID | Finding | 2.0 | Evidence |
|---|---|---|---|
| G1 | Catalog record typed `schema:Dataset` | **open** (decision) | Probe: `@type ["dcat:CatalogRecord"]` invalid in both |
| G2 [H5] | Codelist concepts have no `@type` | **open** | `CdifCodelistConcept` still has no `@type` property; untyped concepts pass |
| G3 [H5] | Codelist root does not require `@type` | **open** | Probe: valid in both |
| G4 | Component semantics lost: no common component base | **resolved** | `$defs/DataStructureComponent` (`cdif:identifier`, `cdif:semantic`, `cdif:isDefinedBy_Variable`) is `allOf`'d by every component |
| G5 | `cdi:qualifies` on InstanceVariable overlaps the component's | **partly** | Renamed `cdif:qualifies` on both; the overlap remains |
| G6 | CSVW defaults: `skipInitialSpace` true, `Ltr`/`Rtl` casing, mixed line terminators | **partly** | CSVW terms gone (F7). `cdi:skipInitialSpace` still defaults to true; `cdi:tableDirection` enum Auto/Ltr/Rtl |
| G7 | `dqv:value` may be a DefinedTerm | **open** | Still string, number or DefinedTerm |
| G8 | `prov:reagent`, `bios:computationalTool` | **resolved** | Absent from the 2.0 Core schema |
| G9 [T3] | `schema:creator` only as `@list` | **open** | See B11 |
| G10 [T2] | Root `@type` enum closed | **open** | See B7 |
| G11 | `schema` = `http://schema.org/` not stated | **open** | Still a bare `const`, no description |

### A.8 Cross-profile class shapes (report Level 3)

| ID | Finding | 2.0 |
|---|---|---|
| K1 | `cdi:TabularTextDataSet` uses two vocabularies (3.2) | **resolved** (F7). The shared terms are now the `cdi:` ones in both profiles |
| K2 | Manifest accepts TextMapping/LocatorMapping types but defines neither (3.3) | **partly**: `cdi:locator` is now required on a LocatorMapping in Manifest parts; TextMapping properties are still undefined there (probe: `cdi:length: "ten"` valid) |
| K3 | Keys differ between Data Description and Data Structure (3.4) | **partly** (F6) |
| K4 | Three SKOS concept shapes with different requirements (3.5) | **partly**: the `cdifConcept` def is gone from Data Description and Data Structure, which now carry `Concept` (requires definition and inScheme) and `CdifCodelistConcept` (requires `@id`, inScheme, prefLabel, notation; no `@type`). Codelist and Concept Scheme schemes still require different properties |
| K5 | `subjectOf` required in Core and Data Description only; optional in Discovery, Manifest, Codelist, Concept Scheme (3.6) | **open**. Probe: those four validate without `subjectOf` in both |
| K6 | Variable-level `measurementTechnique` lacks the concept option (3.7) | **open** |
| K7 | `cdi:indexes` range differs between Data Description and Data Structure (UML briefing §5) | **resolved**: an `ObjectReference` in both |

## B. SHACL review report

Notation: `11/core:94` is line 94 of the published `coreRules.shacl`; `20/core:101` is line 101 of the 2.0 bundle emitted from mBB `a43568338e`; "P:" is a pyshacl probe, read 1.1 → 2.0; "JS20" is the 2.0 `resolvedSchema.json`. The report's "most important findings" map to: M1 → SH-1.1-cs; M2 → SH-1.2-conflit, SH-1.2-recexcl, SH-3.2-noconf; M3 → SH-1.2-clconcept, SH-3.1-clskos; M4 → SH-2.1-contentUrl, SH-2.2-temporal, SH-2.1-placement, SH-3.3-dsparts, SH-2.1-creativework, SH-M4-record; M5 → SH-1.7-dsKinds, SH-1.2-archive, SH-M5-date, SH-2.3-tabxor, SH-2.1-subjectOf; M6 → SH-1.2-NS, SH-1.2-temporalDead, SH-1.3-tregex, SH-1.4-filterShape, SH-1.4-prefixes, SH-1.6-fixtures; M7 → SH-3.1-selfcontained, SH-1.7-pdt. "Open (soft)" marks a Warning or Info that the schema has no counterpart for.

| ID | Finding (≤15 words) | 1.1 confirmed? | mBB 2.0 state | Evidence (probe result or file:line, ≤25 words) |
|---|---|---|---|---|
| SH-M4-record | Every CreativeWork incl. IG-style catalog record must have schema:url | Only if record typed CreativeWork | partly resolved | P: record typed Dataset only → not selected; +CreativeWork → Violation → Warning (20/core:313) |
| SH-M5-date | "Shapes accept" year-only dateModified that JS rejects | **No — inverted** | n/a | P: "2020" Violation in 1.1 and 2.0; JS 1.1/2.0 accept "2020" and "yesterday". See SH-1.3-datemod |
| SH-1.1-valid | Six files parse and pass SHACL-SHACL | yes | holds | meta_shacl conforms: 6 v11 files, all 7 v20 bundles; lines and named-shape counts match (40/16/10/39/43/3) |
| SH-1.1-cs (M1, 2.6 CS row, 3.2 CS row) | conceptSchemeRules.shacl is empty | yes (1 byte, 0 triples) | **resolved** | 20/cs: 211 triples, 11 shapes; P: concept w/o prefLabel, scheme w/o definition, record w/o URI → 0 → 4 Violations |
| SH-1.2-NS (M6) | DatasetNS1/NS3 target malformed IRIs (trailing slash) | yes | **resolved** | P: `http://schema.orgDataset`, `https://schema.orgDataset` → 0 → Violation each; 20/core:15,27 no slash |
| SH-1.2-conflit (M2; 2.3/2.4/3.2 conformance rows; 3.5 literal-vs-IRI) | Manifest/DD ConformsTo match additionalType as literal; never fire | yes (P IRI record → 0; literal → Violation) | **resolved** | 20/manifest:176, 20/dd:58-72 FILTER IRI∥literal; P: IRI record w/o manifest/DD URI → Warning |
| SH-1.2-recexcl (M2; 2.3 distribution row "bug"; 3.3 Manifest row) | Literal in MINUS: catalog record gets "needs distribution" warning | yes (P rec warned) | **resolved** | 20/manifest:191-195; P: only ds1 warned, record no longer |
| SH-1.2-archive (M5; 2.3 Collection row; H8) | CDIFArchiveHasPartShape target requires hasPart: vacuous | yes (P 0) | **open** | 20/manifest:41-54 unchanged; P Collection w/o hasPart → 0 both; JS20 rejects (hasPart required) |
| SH-1.2-catrec (2.1 catalog-record row; S7) | CatalogRecordShape target needs about; aboutless record judged as Dataset | yes (P 8 dataset findings) | **open** | 20/core:80-90 unchanged; P identical 8 findings, none on about; JS20 requires about |
| SH-1.2-clconcept (M3; 2.6 concept row) | Codelist concept shape targets skos:Concept; untyped concepts unchecked | yes (P no concept finding) | **resolved** | 20/codelist:9-29 targetObjectsOf hasTopConcept, narrower; P untyped concept → notation+inScheme Violations |
| SH-1.2-temporalDead (M6) | temporalExtentProperty has no target, never runs | yes (P "garbage" → 0) | **resolved** | 20/discovery:284-287 temporalCoverageNode; P "garbage" → Warning |
| SH-1.2-infoNoConstraint | Info shapes without constraint (identifier, purpose, has_Concept, isDefinedBy_Concept) | yes 11/dd:494-499,510-512,520-522 | partly resolved | isDefinedBy_Concept replaced by uses_Concept minCount 1 (20/ds:668-677); identifier, purpose, has_Concept (20/ds:662) still constraint-less |
| SH-1.2-minCount0 | sh:minCount 0 ×27 | yes (3/8/2/7/7 exactly) | **open** | v20 bundles 32 (core 3, disc 8, man 3, dd 7, ds 7, cl 2, cs 2); _sources 17 in 6 rules.shacl |
| SH-1.3-tregex (M6) | Interval regex unanchored; "anything..", "2020/2021junk" match | yes (regex test: both match) | **resolved** | 20/discovery:401 regrouped: both no match; P both → Warning |
| SH-1.3-tmsg | Message says YYYY-DD-MM | yes 11/discovery:184 | **resolved** | 20/discovery:398 "YYYY, YYYY-MM or YYYY-MM-DD" |
| SH-1.3-email (2.1 email pattern) | E-mail pattern lowercase-only, unanchored | yes (P Example.org → Info; "junk a@b.co" → 0) | **resolved** | 20/core:98-101 `^…$`, flags "i"; P reversed: Example.org → 0, "junk a@b.co" → Info |
| SH-1.3-datemod (2.1 dateModified row) | dateModified needs ≥YYYY-MM, no fractions, xsd:string only | yes (P all three Violation) | partly resolved | 20/core:577 fractions OK (P ".5Z" → clean); "2020" and xsd:date literal still Violation; JS accepts any string |
| SH-1.3-numpos (S4) | numericPosition int/double only, no minCount; hasTRS no minCount | yes (P decimal → V; missing → clean) | **open** | 20/discovery:310-317 unchanged; P identical; JS20 numericInstant requires both |
| SH-1.3-minlen (2.1 name row) | Undocumented length floors: names ≥3, propertyID/pdt 5 vs 3, description ≥10 | yes | partly resolved | names ≥1 (P "AB","Li","BP" V → clean); pdt both ≥1; propertyID string ≥5 at 20 sites (e.g. 20/core:262); description ≥10 Info (20/discovery:180) |
| SH-1.4-filterShape (M6) | sh:filterShape is non-standard | yes 11/core:333 | **resolved** | 0 sh:filterShape in all v20 bundles (20/core:421-429) |
| SH-1.4-prefixes (M6) | sh:prefixes as anonymous lists or bare cdifd: without sh:declare | yes (but 7 lists in DD/DS, not 8) | **open** | v20 DD/DS 11 lists each; bare cdifd: in disc, ds, cl, cs; 0 sh:declare anywhere; 19 lists in _sources |
| SH-1.4-nodeSeverity | Node-shape severity doesn't propagate to nested property shapes | yes 11/dd:375,542,569 | **open** | 20/dd:368-410 Exclusivity still node-level Violation over severity-less properties; value-domain shapes same |
| SH-1.4-multiMsg | Several untagged sh:message on one shape | yes (CodelistShape, IdentifierShape) | **open** | still both (20/core:250-251, 20/codelist:47-49); new: CDIFadditionalPropertyShape (20/manifest:200-201) |
| SH-1.4-qmTarget | qualityMeasurementNode: targetClass plus redundant additionalProperty SPARQL target | yes (JS 1.1 uses dqv:hasQualityMeasurement) | **open** | 20/discovery:253-269 unchanged |
| SH-1.5-nameMsg (3.4 names message) | nameProperty "dataset" message reused for Person/Organization | yes (P Org "BP" → Org node message) | **resolved** | 20/core:619-638 personNameProperty, organizationNameProperty; P "Li"/"BP" clean |
| SH-1.5-orcid | Organization shape recommends ORCID | yes 11/core:261 | **open** | 20/core:331 same text |
| SH-1.5-idTypeMsg | IdentifierTypeTerm message says "name or identifier", checks identifier only | yes 11/core:226 | **open** | 20/core:282-293 unchanged |
| SH-1.5-spatial | spatialExtentProperty: NodeShape, "Recommended" at Violation, mentions polygons | yes (P empty Place → V) | partly resolved | 20/discovery:281 sh:Warning (P → Warning); still a NodeShape named …Property; message still says polygon |
| SH-1.5-relation | RelationShape message names cdif:Relation, targets dcat:Relationship | yes 11/core:278 | **resolved** | 20/core:348 message names dcat:Relationship |
| SH-1.5-profileWarn (2.1 conformsTo row) | metadataProfileProperty (core conformsTo) only Warning | yes 11/core:501 | intended | 20/core:611 Warning; CLAUDE.md trap "SHACL severity is not uniform"; JS `contains` is the hard check. Message now says "must" |
| SH-1.5-catrecMsg | CatalogRecordShape message describes nothing checked | yes 11/core:71 | **open** | 20/core:74; _sources/profiles/cdifProfile/cdifCore/rules.shacl:243 |
| SH-1.5-namespaces (3.5 shape IRIs) | Shape IRIs in OGC, SOSO, skos#, cdifd 0.1 namespaces | yes | **open** | v20 bundles: soso 1.2.3, ogc template#, cdif.org/validation/0.1/{shacl,skos}#; skos# now in every bundle |
| SH-1.6-fixtures (M6; 3.5 targeting) | "example …" test-fixture UNION branches in production targets | yes (5 shapes) | intended | Still present (+CDIFadditionalPropertyShape); CLAUDE.md: only coverage for 4 blocks' examples, "do not delete" |
| SH-1.7-definedTerm | CDIFDefinedTermShape misses DefinedTerms under additionalType etc. | yes (P 0; keywords control fires) | partly resolved | P core/disc: now Violation via targetClass shapes (20/core:406-419); manifest, DD, DS bundles still 0 |
| SH-1.7-pvs (2.2 typing row; H9) | PropertyValueSpecification variables not targeted | yes (P 0; PV control 3) | **open** | 20/discovery:227-241 PropertyValue only; P 0 both |
| SH-1.7-pdt (M7; 3.4 pdt row; 2.4 "rival rules") | Two physicalDataType shapes (≥3 vs ≥5) disagree | yes (P "int" → 1 Warning) | partly resolved | P "int" clean; still 2 shapes: 42 or "" → 2 Warnings (S11); name-only DefinedTerm passes 20/dd:671, warns 20/dd:344 |
| SH-1.7-dsKinds (M5; 2.5 components; 3.4 subtypes) | Four identical DataStructure shapes, no component-kind rules | yes (P Long+Identifier only → 0) | **resolved** | 20/ds:507-581; P Long → 2 V, Dimensional measure-only → V, Wide+Dimension → V, +DataStructure → abstract V |
| SH-2.1-subjectOf (M5) | Dataset subjectOf required by JS, not SHACL | yes (P clean) | **open** | P no subjectOf → clean both; JS20 requires subjectOf |
| SH-2.1-type | Dataset @type unchecked except namespace sniffing | yes | **open** | No @type shape in 20/core; JS20 enum rejects dcat:Dataset (probe) |
| SH-2.1-idRef | identifier {@id} disallowed by SHACL ("= except {@id}") | SHACL yes; **JS also rejects** | no gap | P {@id} → resourceIdentifier Violation both; JS 1.1 and 2.0 reject it too |
| SH-2.1-idUrl | Identifier url ^https?:// stricter than format:uri | yes (P doi: url → V) | **open** | 20/core:259 same pattern; P Violation |
| SH-2.1-propertyID | Identifier propertyID Warning though optional | yes | open (soft) | P Warning both |
| SH-2.1-recommended | creator/description/keywords Warning when absent | yes | open (soft) | P 3 Warnings both |
| SH-2.1-creatorList | creator @list structure unchecked | yes (P plain array → 0) | **open** | P 0 both; JS20 rejects plain array |
| SH-2.1-contentUrl (M4) | contentUrl required on every DataDownload incl. Action result | yes (P result → V) | **resolved** | 20/core:117-124 excludes `?action schema:result`; P result clean, bare distribution control still V |
| SH-2.1-ddConformsTo | conformsTo on DataDownload: Info | yes | open (soft) | 20/core:534-539 unchanged |
| SH-2.1-tos | termsOfService: SHACL accepts IRI, JS rejects {@id} | yes | **open** | P clean both; JS20 still rejects {@id} termsOfService |
| SH-2.1-actionName | Action name not checked | yes (P 0) | **open** | P 0 both; JS20 requires schema:name |
| SH-2.1-documentation | WebAPI documentation Info | yes | open (soft) | P Info both |
| SH-2.1-creativework (M4) | url required on every CreativeWork, not only labeled links | yes (P license CW → V) | partly resolved | 20/core:307-314 now Warning (P), still targetClass schema:CreativeWork |
| SH-2.1-hadRole | dcat:hadRole sh:class skos:Concept vs JS string/DefinedTerm/@id | yes (P string, DefinedTerm → Warning) | **resolved** | 20/core:364-368 or(Role, Concept, DefinedTerm, IRI, string); P 0 |
| SH-2.1-org (S3) | Organization: IRI @id alone suffices | yes (P 0) | **open** | P 0 both; JS20 rejects (needs name or identifier) |
| SH-2.1-contactPoint | Person contactPoint Info; maintainer/provider Warning | yes | open (soft) | P identical both |
| SH-2.1-email | ContactPoint email Info only; JS requires it | yes | partly resolved | Pattern fixed; JS20 now email OR url, SHACL Info if neither (20/core:92-109): Info vs required remains |
| SH-2.1-grant (S2) | Description-only MonetaryGrant passes | yes (P 0; empty control V) | **open** | P 0 both; JS20 rejects |
| SH-2.1-provUsed | prov:used looser than JS (string ≥3, Warning) | yes | partly resolved | 20/core:450-455 IRI or string ≥1, no minCount; P blank Entity → Warning, JS20 rejects it (needs @id) |
| SH-2.1-placement (3.2 collision; S8) | subjectOf placement SHACL-only; forbids subjectOf on skos:ConceptScheme | yes (P V) | **open** | 20/core:384-397 unchanged; P V in core bundle; absent from cl/cs/dd/ds bundles, so bites only with Core or composite rules |
| SH-2.2-varName | Variable name <3 characters: Warning | yes | intended | CLAUDE.md: name3/name2Property "deliberate exceptions… advisory by design" |
| SH-2.2-varPropertyID | Variable propertyID absent: Warning | yes | open (soft) | P Warning both; message corrected (20/discovery:173) |
| SH-2.2-varDesc | Description <10 chars Info; JS default "missing" triggers it | yes (P) | **open** | P Info both; JS20 variableMeasured description `default: "missing"` |
| SH-2.2-temporal (M4) | ProperInterval needs hasBeginning AND hasEnd; ISO-string shape dead | yes (P named-era → 2 V; JS accepts) | **resolved** | 20/discovery:295-308 any one of four bounds; P named-era, begin-only clean; no-bound control V |
| SH-2.2-place | Place with only geosparql:hasGeometry fails | yes (P V) | partly resolved | P → Warning, still flagged; 20/discovery:271-282 has no geosparql branch |
| SH-2.2-geosparql | No geosparql:hasGeometry/asWKT shape | yes | **open** | none in 20/discovery |
| SH-2.2-mt | measurementTechnique checked only inside variables | yes | **open** | 20/discovery:183-187 variable-level only (static) |
| SH-2.3-tabxor (M5) | No isDelimited/isFixedWidth exclusivity | yes (P both true → 0) | **resolved** | 20/manifest:264-269 sh:xone; P Violation |
| SH-2.3-tabmap | Tabular mappings: SHACL enforces, JS vacuous | yes | resolved (aligned) | JS20 hasPart then-branch requires cdif:hasPhysicalMapping; P SHACL Violation both |
| SH-2.3-sdsmap | StructuredDataSet mappings: Warning, JS optional | yes | open (soft) | 20/manifest:240-246 unchanged |
| SH-2.3-mapvar | Mapping without formats_InstanceVariable: Warning | yes (P) | open (soft) | P Warning both |
| SH-2.3-csvw | csvw, MediaObject, QuantitativeValue, Checksum: no shapes | yes | open (csvw part n/a) | No such shapes in 20/manifest; JS20 manifest has 0 csvw: terms, spdx:checksum present |
| SH-2.3-distWarn | Dataset-needs-distribution Warning, no JS rule | yes | partly resolved | Record bug fixed (SH-1.2-recexcl); still SHACL-only, unscoped (SH-3.3-scope) |
| SH-2.4-vm | variableMeasured ≥1 only when DD declared; JS accepts [] | yes (P) | intended | CLAUDE.md: [] deliberate (ce49f83baa); P identical both |
| SH-2.4-ivType | InstanceVariable @id/@type not checked | yes (P blank IV → 0) | **open** | P 0 both; JS20 requires @id |
| SH-2.4-pdtConcept | skos:Concept physicalDataType rejected though JS allows | partly: only blank-node concepts | **open** | P concept with @id → 0 both; blank concept → 2 Warnings both; JS20 accepts it |
| SH-2.4-qualifies | qualifies/role-Attribute rules exist only in SHACL | yes | **open** | 20/dd:411-493 (now cdif:qualifies); JS20 DD has role enum only, no conditional |
| SH-2.4-vdLabel | Value domain: Warning if no displayLabel | yes | open (soft) | 20/dd:538-577 unchanged |
| SH-2.4-enumName | EnumerationDomain: references required, name Warning | yes | changed (aligned) | 20/dd:505-530 references Warning + (references OR description) V; P → both; JS20 requires description without references |
| SH-2.4-stats | Statistics rules stricter than JS ("structure only") | **No**: JS 1.1 already requires them | no gap | JS 1.1 Statistics/CategoryStatistics require cdi:statistic (minItems 1), cdi:for; collection has_Statistics minItems 1 |
| SH-2.4-locator | StructuredDataSet mappings need cdi:locator; JS doesn't enforce | yes | resolved (aligned) | JS20 rejects ValueMapping without cdi:locator on StructuredDataSet (probe); SHACL V both |
| SH-2.4-key (3.4 keys; 2.5 PK row) | Key: isComposedOf ≥1, ComponentPositions unchecked | yes (P 0) | **open** | P empty position → 0 in DD/DS; JS20 positions require @type, cdi:indexes, cdi:value |
| SH-2.4-ttds (3.4 mappings) | No TabularTextDataSet shape in DD; merged sets conflict | yes (P DD 0) | partly resolved | 20/dd:723-729 mappings V (P); other cdi: tabular properties still unshaped |
| SH-2.4-vocab | ConceptSystem/has_Concept/isDefinedBy_Concept not schema vocabulary | yes | partly resolved | isDefinedBy_Concept → uses_Concept; cdi:ConceptSystem/cdif:has_Concept shape remains 20/ds:662, 0 hits in JS20 DS |
| SH-2.5-inline | SPARQL rule for unresolved isStructuredBy (key exemption) | yes | changed | 20/ds:582-593 exemption dropped with abstract DataStructure; P unresolved ref → V both |
| SH-2.5-fk | No ForeignKey shape | yes | **resolved** | 20/ds:524-534; P FK w/o references_PrimaryKey → V |
| SH-2.5-refersTo | refersTo must be typed VariableValueComponent; JS {@id} | yes | **open** | 20/ds:796-807 sh:class; JS20 ObjectReference |
| SH-2.5-dvHVF | DescriptorVariable hasValuesFrom exactly 1 "stricter" | **No real gap** | n/a | JS 1.1/2.0 require hasValuesFrom as one object |
| SH-3.2-noconf (M2; 2.2/2.5 conformance rows; 3.2 Disc/DS rows) | Discovery and Data Structure have no conformance shape | yes (P 0) | **resolved** | 20/discovery:60-79, 20/ds:58-77 (Warning); P record w/o URI → Warning |
| SH-2.6-schemeType | Codelist shapes need @type skos:ConceptScheme; JS optional | yes (P untyped → no scheme finding) | **open** | P same both; JS20 accepts untyped scheme (H5) |
| SH-2.6-topClass | hasTopConcept sh:class skos:Concept rejects untyped concepts | yes (P V) | **open** | 20/codelist:47-71 unchanged; P V both; JS20 accepts untyped concept |
| SH-2.6-inScheme | inScheme maxCount 1 vs JS array | yes (P V) | **open** | P V both; JS20 accepts two inScheme values |
| SH-3.1-clskos (M3; 2.6 narrower row; 3.1 codelist bullet) | Codelist lacks uniqueLang, broader class, narrower⇒broader | yes (P dup lang → 0) | partly resolved | 20/codelist:179-201 SKOS shapes (P dup lang → V); no broader-class or narrower⇒broader shape (P 0; JS20 requires broader) |
| SH-3.1-selfcontained (M7) | Extension profile files omit Core shapes | yes | **open** | No CDIFDatasetMandatoryShape in v20 disc/man/dd/ds bundles nor release repos' `updates` files; Core only via composites |
| SH-3.1-dsLacksDD | DS lacks DD conformance, variable, Key, mapping, locator shapes | yes | partly resolved | Key now in DS (20/ds:649); dataDescriptionVariableShape, physicalMapping, locator, tabular-mapping absent (P tabular w/o mappings: DS 0) |
| SH-3.1-manLabeledLink | Manifest lacks LabeledLink | yes | **open** | No CDIFLabeledLinkShape in 20/manifest |
| SH-3.2-template | Four targeting patterns and three severities for one rule | yes | partly resolved | v20: 5 patterns, 2 severities: Warning ×5, codelist/cs default Violation (S9; P V) |
| SH-3.3-dsparts (M4; S10) | CDIFDatasetMandatoryShape holds Manifest parts typed Dataset to Core rules | yes (P V) | resolved (distribution parts); intended (collection members) | 20/core:182-185; P distribution part clean; dataset-level hasPart member still V, deliberate per SPARQL comment |
| SH-3.3-scope | Only DD scopes dataset rules by declared conformance | yes (P) | **open** | 20/manifest:180-197 unscoped; P dataset without manifest claim → Warning |
| SH-3.4-names | 7 name shapes for 2 rules | yes | partly resolved | Messages per class now; 10 shapes (adds person/organization/additionalPropertyName); name2=name3, name2Required≈nameRequired still duplicates |
| SH-3.4-varDup | VariableMeasured and InstanceVariable shapes double-report in DD/DS | yes (P ×2) | **open** | P raw counts v20 DD/DS: description Info ×2, propertyID Warning ×2 |
| SH-3.4-prefLabelDup | Missing prefLabel reported twice | yes (P DD ×2) | **open** (worse) | P v20 ×2 in codelist, DD, DS, CS (1.1 codelist ×1) |
| SH-3.4-keys | Key class split, no FK shape, no position checks | yes | partly resolved | One cdif:Key shape in DD+DS, FK shape added; positions unchecked (SH-2.4-key) |
| SH-3.5-severity | Inconsistent severity for "recommended" | yes | partly resolved | Spatial now Warning; creator Warning, contactPoint/conformsTo/description Info, displayLabel Warning unchanged |
| SH-3.5-targeting | Mixed targetClass/SPARQL/prefix-list targeting conventions | yes | **open** | Descriptive; unchanged in v20 bundles |
| SH-3.5-cdifNS | Only shapes pin the cdif namespace; JS never declares it | yes (1.1 JS has no cdif prefix) | partly resolved | JS20 DD/DS @context declare cdif const https://w3id.org/cdif/ (not required); Core/Discovery/Manifest JS don't |
| SH-3.5-conformsIRI | Only Core requires conformsTo nodeKind IRI | yes | open (harmless) | Unchanged; sh:hasValue already demands the IRI term |

## C. Implementation guides vs JSON Schemas

"main L" and "upd L" are line numbers in the guide on `origin/main` (1.1) and `origin/updates` (2.0 draft). Schema evidence is a JSON pointer into the resolved schema. The report's three summary conflicts are IG-1.1-additionalType and the IG-1.x-conformance rows (catalog record), the IG-1.5 rows (Data Structure) and IG-1.7 (Codelist).

| ID | Finding (≤15 words) | 1.1 confirmed? | 2.0 state | Evidence (≤25 words) |
|---|---|---|---|---|
| IG-1.1-additionalType (aliases: Summary#1, IG-2.2-catrecAs[Core]) | CatalogRecord additionalType given as string; schema needs {@id}; IG breaks own URI-shape rule | Yes | open | main/upd core L148 `"additionalType": "dcat:CatalogRecord"`, L935-936 / upd L943-945 Content string; L73 rule; subjectOf/additionalType contains {@id} both; derived test FAIL |
| IG-1.1-placement | IG allows free-standing record via about; schema only embedded subjectOf | Yes | open | main/upd core L129; root allOf/1 requires schema:subjectOf (1.1 and mBB) |
| IG-1.1-sdDatePublished | IG date or datetime; schema format date | Yes | open | main L965 / upd L973; subjectOf/sdDatePublished format:date in both |
| IG-1.1-crDescription | CatalogRecord description documented; schema doesn't declare it | Yes | open (benign, open-world) | main L950-954; mBB subjectOf props: @type, additionalType, @id, about, conformsTo, maintainer, sdDatePublished, includedInDataCatalog |
| IG-1.1-datasetType | IG: other types free; schema enum of 12 types | Yes | open | main L373-375; /properties/@type/items enum (12) unchanged in mBB |
| IG-1.1-addTypeKeywords | IG string or DefinedTerm; schema also {@id} and skos:Concept | Yes | open | main L482, L524; items $ref cdifConceptOrTermOrString in both |
| IG-1.1-contributor | contributor incl. Role wrapper — agreement (✓ row) | Yes (no defect) | n/a — still agrees | main L533-537, L893-914; contributor/items/anyOf/3 schema:Role in both |
| IG-1.1-provUsed | IG string/ref; schema adds inline prov:Entity and three role wrappers | Yes | resolved (schema) | main L560; mBB prov:used items = string, or object requiring @id; prov:Entity/instrument/bios/reagent branches gone |
| IG-1.1-grantIdentifier | MonetaryGrant identifier: IG string.uri or PV; schema PV only | Yes | open | main L682; funding/items/properties/schema:identifier $ref Identifier (type object) in both |
| IG-1.1-termsOfService | IG repeatable; schema single oneOf string/Reference | Yes | open | main L856 / upd L863; WebAPI termsOfService oneOf, no array, both |
| IG-1.1-potentialAction | IG ref or Action; schema Action only | Yes | open | main L869; potentialAction/items object required [name,target], no {@id} branch, both |
| IG-1.1-webapiType | WebAPI @type undocumented; schema contains schema:WebAPI, not required | Yes | open | main L842-870 no @type; WebAPI required [serviceType, potentialAction, termsOfService] both |
| IG-1.1-entryPoint | IG EntryPoint url required; schema requires urlTemplate, has httpMethod/contentType | Yes | open | main L1029-1033 / upd unchanged; target required [schema:urlTemplate], no schema:url, both |
| IG-1.1-contentSize | DataDownload schema:contentSize undocumented (gap) | Yes | open | core guide DataDownload L573-631 (both) no contentSize; distribution/anyOf/0 schema:contentSize string |
| IG-1.1-labeledLink | dcat:hadRole, dcterms:relation undocumented (gap) | Yes | open | main/upd Labeled Link section has none; $defs/Reference dcat:hadRole, dcterms:relation in both |
| IG-1.1-propertyID | PropertyValue propertyID IG string:uri; schema string or {@id} | Yes | open | main L1109; $defs/Identifier/schema:propertyID anyOf string\|{@id} both |
| IG-1.1-checksum (aliases IG-1.3-checksum, IG-2.5-checksum) | IG algorithm, checksumValue required; schema only @type | Yes | resolved (schema) | main L1116-1126; 1.1 required [@type]; mBB DataDownload and Manifest part checksum required [@type, spdx:algorithm, spdx:checksumValue] |
| IG-1.1-context | @context prefixes — agreement (✓ row) | Yes (no defect) | n/a — still agrees | @context required [schema,dcterms,dcat,prov] both |
| IG-1.1-pvTable (paragraph) | Core PV table: variableMeasured must contain PV; schemas accept PVS | Yes | partly | Core main/upd L210-216 unchanged; Discovery upd L141-147 now documents PVS alternative; schema contains PV or PVS |
| IG-1.2-conformance (Summary#1) | Discovery example (CreativeWork, string conformsTo) fails Core subjectOf | Yes (validated FAIL) | open | upd L33-39 same form; FAIL vs mBB core subjectOf (5 errors) and Discovery conformsTo contains |
| IG-1.2-subjectOfReq | Conformance text implies subjectOf required; Discovery schema doesn't require it | Yes | open | main/upd L31; cdifDiscovery has no `required` (module; composite requires via Core) |
| IG-1.2-isMeasurementOf | Spelled dqv:ismeasurementOf in IG | Yes | resolved (guide) | main L82 `dqv:ismeasurementOf` → upd L82 `dqv:isMeasurementOf` |
| IG-1.2-dqvValue | IG string or DefinedTerm; schema also number | Yes | open | main L90 / upd L92; dqv:value anyOf string\|number\|DefinedTerm both |
| IG-1.2-qmType | QualityMeasurement @type required in IG, not schema | Yes | open | main/upd L80; items required [dqv:isMeasurementOf, dqv:value] both |
| IG-1.2-intervalBounds (Summary#5) | IG time:startedBy/finishedBy string/DT; schema intervalStartedBy/FinishedBy string uri | Yes | partly | names fixed upd L207-219; Content still "string or DefinedTerm"; mBB format uri strings |
| IG-1.2-numericBounds | IG hasBeginning→TimePosition; schema →Instant→inTimePosition | Yes | open (+gap) | upd L224, L230 still TimePosition; mBB numericInstant_type; also new calendarInstant_type (time:inXSDDate) undocumented |
| IG-1.2-hasTRS | IG object reference; schema string | Yes | open | main L250 / upd L242-245; inTimePosition time:hasTRS type string both |
| IG-1.2-simpleFeature | IG sf @type, asWKT required/repeatable; schema hasGeometry wrapper, optional single | Yes | partly | guide unchanged (upd L170-185); mBB hasGeometry now required [geosparql:asWKT]; still wrapper, single object, @type unconstrained |
| IG-1.2-pvs (alias IG-2.5-pvs) | PVS documented as query-parameter spec; schema uses it as variableMeasured type | Yes | resolved (guide) | main L137-169 → upd L139-165 rewritten as variableMeasured alternative, query use deferred to Core |
| IG-1.2-dtIdentifier (alias IG-2.5-definedTerm) | DefinedTerm identifier: IG string.uri or ref; schema string or PV | Yes | partly (new internal conflict) | upd L294 Content still "string.uri or object reference"; new L295 Description says "string or PropertyValue" |
| IG-1.2-inDefinedTermSet | IG string; schema string or {@id} | Yes | open | main L310; DefinedTerm/schema:inDefinedTermSet anyOf string\|ref both |
| IG-1.2-gap | measurementTechnique, variableMeasured, Place, ISO-string temporalCoverage undocumented | Yes | open | upd guide has no sections for them (variableMeasured only mentioned L144-147) |
| IG-1.3-conformance | Manifest example fails Core subjectOf | Yes (validated FAIL) | open | main/upd L11-16 CreativeWork + string; FAIL vs core and manifest subjectOf both versions |
| IG-1.3-subjectOfReq | IG "(required)"; Manifest schema doesn't require | Yes | open | main/upd L42; cdifManifest has no `required` |
| IG-1.3-mediaObjectName | IG name is resolvable locator; schema "filename within archive" | Yes | open | main/upd L81; archive part schema:name description "Filename of the component file within the archive." both |
| IG-1.3-qvValue | QuantitativeValue value required in IG, optional in schema | Yes | open | main/upd L97; schema:size no `required` both |
| IG-1.3-resourceParts | IG per-part provider/conditionsOfAccess/dateModified; schema declares few props | Yes | open | main/upd L64-66; mBB hasPart items props @id,@type,name,description,encodingFormat,url,about only |
| IG-1.3-gap | Tabular/data-cube archive parts and unprefixed countRows undocumented | Yes | partly | mBB: countRows/countColumns gone; parts now if/then on cdi:TabularTextDataSet / cdi:StructuredDataSet; 0 mentions in upd guide |
| IG-1.4-conformance (Summary#1) | DD example (CreativeWork, string additionalType/conformsTo) fails Core subjectOf | Yes (validated FAIL) | open | main/upd L46-51 unchanged; FAIL both (about, @id, @type, additionalType, conformsTo) |
| IG-1.4-emptyVM | "Must describe variables" but empty variableMeasured passes | Yes | open (deliberate) | main L53; variableMeasured type array no minItems both; CLAUDE.md records `[]` as intentional (ce49f83baa) |
| IG-1.4-ivClass (alias IG-2.4-varPrefix[DD]) | Heading cdif:InstanceVariable, text and schema cdi:InstanceVariable | Yes | open | main/upd L91 vs L77; CdifInstanceVariable @type contains cdi:InstanceVariable |
| IG-1.4-ivIdName | Variable @id and schema:name required but undocumented | Yes | open | variableMeasured/items/allOf/0 req @id, allOf/1 req @type,schema:name both; no guide section |
| IG-1.4-uses (alias IG-2.4-ivRvLink) | cdif:uses said to reference RV; schema adds inline RV; isDefinedBy_RepresentedVariable undocumented | Yes | new divergence | mBB uses = array cdifConceptOrTermOrString, description "RepresentedVariable is NOT a legal value"; upd L109 still says uses references RV; link still undocumented |
| IG-1.4-qualifies | Only for role Attribute; not enforced | Yes | open | renamed cdif:qualifies in upd L131 and mBB; no if/then on cdif:role |
| IG-1.4-takesSubstantive (alias IG-2.4-takesSubstantive) | IG array; schema single domain or ref | Yes | open | main/upd L141 "Array of"; allOf/3 cdi:takesSubstantiveValuesFrom anyOf (no array) both |
| IG-1.4-valueDomains (alias IG-2.4-vdType[DD]) | Headings cdi:, text cdif:; takesValuesFrom-or-recommendedDataType choice undocumented | Yes | open | upd L143 heading cdi:; schema @type cdif:…ValueDomain, anyOf required takesValuesFrom\|recommendedDataType both |
| IG-1.4-vacd (aliases IG-1.5-vacd, IG-2.4-vacd, Summary#5) | IG cdif:ValueAndConceptDescription; schema @type cdi: | Yes | open | main/upd L193; isDescribedBy @type contains cdi:ValueAndConceptDescription both |
| IG-1.4-statisticCase | IG cdi:Statistic; schema cdi:statistic | Yes | open | main/upd L245; Statistics props cdi:statistic both |
| IG-1.4-typeOfStatistic | IG skos:Concept only; schema string/DT/{@id}/concept | Yes | partly | renamed cdif:typeOfStatistic in upd L241 and mBB; still "Value is a skos:Concept" vs cdifConceptOrTermOrString |
| IG-1.4-hasWeight | IG @id ref; schema inline IV or ref | Yes | open | main/upd L251; hasWeight anyOf CdifInstanceVariable\|ObjectReference both |
| IG-1.4-appliesTo | IG one ref; schema array of inline IV or refs | Yes | open | main/upd L255; appliesTo array minItems 1 both |
| IG-1.4-catFor | IG CDIF Concept or ref; schema inline cdi:Category or ref | Yes | open | main/upd L269; CategoryStatistics cdi:for anyOf/0 @type cdi:Category both |
| IG-1.4-catStatistic | IG inline or ref; schema inline only | Yes | open | main/upd L277; cdi:statistic array of inline objects both |
| IG-1.4-hasStatistics | IG Statistic value objects; schema Statistics bundles or refs | Yes | open | main/upd L291; has_Statistics items Statistics\|ObjectReference both |
| IG-1.4-conceptOrTerm (alias IG-2.4-conceptOrTerm) | IG ref/DT/Concept; schema also plain string | Yes | open | main/upd L305; all uses $ref cdifConceptOrTermOrString (anyOf/0 string) |
| IG-1.4-textMappingLabel (alias IG-2.4-displayLabel[DD]) | TextMapping displayLabel IG string; schema array | Yes | open | main/upd L382-384; hasPhysicalMapping TextMapping cdif:displayLabel array of string both |
| IG-1.4-fileSize | Root description still announces fileSize/fileSizeUofM | Yes | open | main L85 says removed; mBB cdifDataDescription root `description` still contains "fileSize" |
| IG-1.4-gap | TabularTextDataSet, StructuredDataSet, characterSet, fingerprint, Key, Category, UnitType undocumented | Yes | partly | upd L69 now documents cdif:Key/ComponentPosition; mBB DD no longer has inline RV/cdi:UnitType; tabular/structured/characterSet/fingerprint still 0 mentions |
| IG-1.5-conformance (Summary#1, IG-2.2-type[DS]) | DS example fails Core subjectOf; DS class section (Dataset) contradicts it | Yes (validated FAIL) | partly | upd L78-85 now Dataset + {@id}: PASS DS module, FAIL core subjectOf (no @id, schema:about); class section additionalType still "string" upd L639-641 |
| IG-1.5-isStructuredBy | IG required; schema optional | Yes | resolved (schema) | 1.1 else: no contains; mBB else requires schema:distribution contains DataDownload/WebAPI-result/hasPart with cdi:isStructuredBy |
| IG-1.5-abstractDS | IG abstract; schema accepts generic cdi:DataStructure branch | Yes | new divergence | mBB layouts `not contains cdi:DataStructure` (resolved schema); upd L89, L97, L114 now list cdi:DataStructure as an allowed type |
| IG-1.5-componentClasses (Summary#2, IG-2.6-namespace) | IG cdif:*Component; schema cdi:*Component | Yes | open | upd L223-413 cdif:…Component; mBB components @type contains cdi:…Component |
| IG-1.5-componentVariable (Summary#2) | IG isDefinedBy_RepresentedVariable (RV); schema isDefinedBy_Variable (RV, IV, ref) | Yes | partly | name aligned upd L239-305; Content still "RepresentedVariable inline or @id", omits InstanceVariable; L326 garbled "RV or RV" |
| IG-1.5-dimComponents | IG Dimension/Measure/Attribute; schema also Identifier, no refs | Yes | partly | mBB Dimensional adds ObjectReference and requires ≥1 DimensionComponent (contains); still admits IdentifierComponent; upd L170 unchanged, no dimension requirement |
| IG-1.5-dimensionGroup (Summary#2) | cdi:has_DimensionGroup/DimensionGroup only in IG | Yes | partly | upd removed has_DimensionGroup; cdi:DimensionGroup section remains upd L415-430; no def in mBB |
| IG-1.5-longComponents | IG ≥1 of four kinds; schema exactly one each of three, no refs | Yes | partly | mBB Long items now allow ObjectReference; minContains/maxContains 1 unchanged; upd L189 still "each item is one of" |
| IG-1.5-componentRefs | Refs only in Wide and generic branch | Yes | resolved (schema) | mBB Dimensional, Long, Wide has_DataStructureComponent items include ObjectReference |
| IG-1.5-pkRef | IG has_PrimaryKey inline or @id; schema inline only | Yes | open | main L118 / upd L145 "or @id reference"; has_PrimaryKey $ref PrimaryKey (no ref branch) both |
| IG-1.5-pkWrapper (aliases IG-2.4-primaryKey, Summary#2) | IG no ComponentPosition wrapper; schema requires wrapper | Yes | resolved (guide) | main L397 → upd L431-452 cdif:Key with cdi:ComponentPosition, cdi:indexes {@id}, cdi:value; matches mBB $defs/PrimaryKey |
| IG-1.5-fkTarget (aliases IG-2.4-keyTarget, IG-2.4-codelistLink) | IG cdi:references required; schema cdif:references optional | Yes | resolved (both) | upd L476-480 cdif:references_PrimaryKey Required; mBB ForeignKey required [@type, cdif:isComposedOf, cdif:references_PrimaryKey] |
| IG-1.5-fkItems | IG refs to RVs; schema ComponentPosition, indexes/value optional | Yes | resolved (both) | upd L470-474; mBB FK items required [@type, cdi:indexes, cdi:value], indexes ObjectReference |
| IG-1.5-rvClass (aliases IG-2.4-varPrefix[DS], Summary#2) | IG cdif:RepresentedVariable; schema cdi:RepresentedVariable | Yes | open | upd L482-491 @type cdif:RepresentedVariable; mBB isDefinedBy_Variable/anyOf/0 @type contains cdi:RepresentedVariable |
| IG-1.5-rvMeasures (Summary#2) | IG measures→RV; schema →cdi:UnitType | Yes | open | upd L561-563 Content still "reference to a cdif:RepresentedVariable"; mBB cdi:measures anyOf cdi:UnitType\|ref |
| IG-1.5-rvDisplayLabel (alias IG-2.4-displayLabel[DS]) | IG may be language-tagged; schema plain strings | Yes | open | main L464 / upd L507; RV cdif:displayLabel array of string both |
| IG-1.5-rvDefExclusive | definition vs externalDefinition exclusive not enforced | Yes | open | upd L514; mBB RV has no not/oneOf |
| IG-1.5-identifierProp | IG cdi:identifier @id ref; schema inline Identifier | Yes | partly | renamed cdif:identifier (upd L251, mBB DataStructureComponent); guide still "@id reference", schema $ref Identifier |
| IG-1.5-schemaIdentifier (alias IG-2.5-propertyValue) | IG all optional, plain string allowed; schema requires @type and value/url | Yes | open | upd L583-610 unchanged; $defs/Identifier allOf required @type + anyOf value\|url both |
| IG-1.5-unitType | Heading cdif:UnitType, 4 props; schema cdi:UnitType adds name, identifier, uses_Concept | Yes | open | upd L751-791 unchanged 4 props; mBB UnitType props include cdif:name, cdif:identifier, cdif:uses_Concept |
| IG-1.5-valueDomains (alias IG-2.4-vdType[DS], IG-2.4-takesValuesFrom) | IG cdi:…ValueDomain, takesValuesFrom optional; schema cdif:, choice required | Yes | partly | choice now upd L885-889; @type still cdi:SubstantiveValueDomain upd L868-870; schema cdif: |
| IG-1.5-codelistConcept | CdifCodelistConcept matches schema (✓ row) | Yes (no defect) | n/a — still agrees | upd L937-985 = mBB CdifCodelistConcept; minor: prefLabel Description (main L933, upd L959) claims lang-tagged/array while Content string |
| IG-1.6-conformance (Summary#4, IG-2.2-profileIRI[CS]) | No conformance IRI or subjectOf in CS example | Yes (example PASSES 1.1 schema) | resolved (guide) | upd L55-69 adds subjectOf with conceptscheme/2.0; PASS mBB after unescaping; not valid JSON as written |
| IG-1.6-schemeId | Scheme @id required in IG, optional in schema | Yes | resolved (guide) | main L45, L82 → upd L100, L113-117 Optional + SHACL note |
| IG-1.6-copiedReqs (aliases Summary#4, IG-2.3-schemeReqs) | Model section requires identifier, dateModified, license copied from Codelist | Yes | resolved (guide) | main L104-128 → upd L388 says these do not apply |
| IG-1.6-urlCreator | Scheme url, creator documented; not in schema | Yes | resolved (guide) | upd L387-388 lists them as outside the profile |
| IG-1.6-notationVersion | Scheme notation, version undocumented (gap) | Yes | resolved (guide) | upd L102-104, L149-165 |
| IG-1.6-conceptId | Concept @id required in IG, optional in schema | Yes | resolved (guide) | main L265-269 → upd L184, L200-204 |
| IG-1.6-inScheme | inScheme required (Model)/optional (§3); schema optional | Yes | resolved (guide) | main L221 vs L55 → upd L188, L236-240 Optional |
| IG-1.6-definition | Concept definition required in IG, optional in schema | Yes | resolved (guide) | main L283-287 → upd L186, L224-228 |
| IG-1.6-notation | IG repeatable array; schema single string | Yes | resolved (guide) | main L225-229 → upd L185, L218-222 string |
| IG-1.6-altLabelTop | Concept altLabel/topConceptOf documented, not in schema | Yes | resolved (guide) | upd concept table L179-190 omits them; L386 topConceptOf "not in this profile" |
| IG-1.6-broader | IG refs only; schema refs or inline | Yes | resolved (guide) | main L234 → upd L242-246 |
| IG-1.6-narrowerBroader | Inline narrower must carry broader; not enforced | Yes | resolved (guide) | upd L246, L337 state it is not enforced |
| IG-1.6-language | @language required in IG, optional in schema | Yes | resolved (guide) | main L148 → upd L310-314 Optional |
| IG-1.6-context | @context object only though description says object or array | Yes | partly | upd L107-111 object (matches constraint); mBB @context description still "single object or an array" |
| IG-1.7-schemeType | Scheme @type required in IG, optional in schema | Yes | resolved (guide) | main L62-66 → upd L96-100 |
| IG-1.7-schemePrefLabel (Summary#3) | IG string/lang/array; schema string only | Yes | resolved (guide) | upd L102-106, L299-301 (string; flags schema description inconsistency) |
| IG-1.7-hasTopConcept | IG concept or {@id}; schema inline only | Yes | resolved (guide) | main L77 → upd L120-124 inline only |
| IG-1.7-schemeDefNote | IG string/lang/array; schema string | Yes | resolved (guide) | upd L144-154 |
| IG-1.7-altLabelCreator | Scheme altLabel, creator documented; not defined | Yes | resolved (guide) | upd L352-354 "not constrained by this profile" |
| IG-1.7-conceptType (Summary#3, IG-2.3-type) | IG requires @type skos:Concept; schema has none | Yes | resolved (guide) | main L243-247 → upd L178 "no @type property" |
| IG-1.7-notation (Summary#3, IG-2.3-notation) | IG optional array; schema required string | Yes | resolved (guide) | main L255-259 → upd L198-202 |
| IG-1.7-definition (Summary#3, IG-2.3-definition) | IG required; schema optional | Yes | resolved (guide) | main L197-201 → upd L204-208 |
| IG-1.7-inScheme (IG-2.3-inScheme) | IG object or array; schema array only | Yes | resolved (guide) | main L194 → upd L186-190 |
| IG-1.7-conceptPrefLabel (IG-2.3-prefLabel) | IG string/lang/array; schema string | Yes | resolved (guide) | upd L192-196 |
| IG-1.7-conceptAltNoteTop (IG-2.3-otherSkos) | altLabel, note, topConceptOf documented; not defined | Yes | resolved (guide) | upd L346-356 (skos:note on concepts not mentioned) |
| IG-1.7-hierarchyExample | Hierarchy example: inScheme object, no notation; fails | Yes (validated FAIL) | resolved (guide) | upd L314-334 adds notation, array inScheme: PASS mBB after unescaping; as written `\[` makes it invalid JSON |
| IG-1.7-arrayConvention | "Need not be arrays" vs six array-only properties | Yes | resolved (guide) | upd L340-344 lists array properties |
| IG-1.7-catalogRecord (IG-2.2-profileIRI[CL]) | Catalog record / codelist IRI not mentioned | Yes | resolved (guide) | upd L222-264 adds record with codelist/2.0; example PASS core + CL subjectOf (after unescaping) |
| IG-1.7-validationSection | Validation section contradicts Model section | Yes | resolved (guide) | main L316 vs Model → upd L362 consistent with tables |
| IG-1.7-headings (paragraph) | Concept properties under swapped/duplicated headings | Yes | resolved (guide) | main L153, L187, L233 → upd reorganized by class L48-264 |
| IG-2.2-type | Record @type: Dataset / [CreativeWork,CatalogRecord] / [CreativeWork] across IGs | Yes | partly | DS upd L79, CL L230, CS L264 now Dataset; Discovery, Manifest, DD unchanged |
| IG-2.2-catrecAs | dcat:CatalogRecord as string additionalType / in @type / string array | Yes | partly | DS/CL/CS upd use {@id}; Core L148, Disc/Man @type, DD L47 unchanged |
| IG-2.2-conformsTo | conformsTo {@id} vs plain strings vs object reference | Yes | partly | DS/CL/CS upd examples {@id}; Discovery, Manifest, DD examples still strings |
| IG-2.2-idAbout | @id, about required (Core, DS class) but absent from examples | Yes | open | Disc/Man/DD/DS/CS upd examples still lack @id and schema:about (core subjectOf requires both) |
| IG-2.2-profileIRI | CL gives no record, CS no IRI | Yes | resolved (guide) | see IG-1.6-conformance, IG-1.7-catalogRecord |
| IG-2.2-multiProfile (paragraph) | Only Core and DS say multi-profile records list all IRIs | Yes (observation) | open (observation) | core L948/upd L957; DS main L599, upd L649-653; other IGs silent |
| IG-2.3-id | Concept @id req in CL/CS/DS; CS schema optional | Yes | resolved (guide) | CS upd L184 Optional; CL/DS Required — each now matches its schema |
| IG-2.3-broaderNarrower | broader/narrower forms differ across CL/CS/DS/DD | Yes | resolved (guide) | CL upd L210-220, CS L242-252 now match their schemas |
| IG-2.3-nearCopies (paragraph) | CS and CL near-copies; DS copies schema version | Yes | resolved (guide) | upd CL/CS rewritten separately with cross-references (CL L208, CS L192, L240) |
| IG-2.3-notationIntro (paragraph) | CS intro "codelist must carry code" vs CL notation optional | Yes | resolved (guide) | CL notation now Required (upd L198); CS intro reworded L11 (adds "English-language label", not a schema rule) |
| IG-2.4-simpleUnit | cdif:simpleUnitOfMeasure (IV) vs cdi:simpleUnitOfMeasure (RV) | Yes | open (schema-side) | schema itself: CdifInstanceVariable cdif:, RV cdi:simpleUnitOfMeasure in both versions; guides follow it |
| IG-2.4-primaryKey | DD cdif:Key/positions vs DS cdif:PrimaryKey/array order | Yes | resolved (both) | one cdif:Key + ComponentPosition (DD upd L69, DS upd L431-452, mBB); two property names hasPrimaryKey/has_PrimaryKey remain |
| IG-2.4-enumDomain | DD no cardinality; DS cdif:references Req | Yes | partly | mBB: references required unless schema:description (if/then); DS upd L925-929 matches; DD upd L179-181 still unqualified |
| IG-2.4-vacdText | DD maximumValueInclusive text copies exclusive definition | Yes | open | DD main/upd L219-221 still quotes "maxExclusive" |
| IG-2.4-twoKeys (paragraph) | DD and DS keys use two mechanisms on two nodes | Yes | resolved (both) | mBB one cdif:Key referenceable from Dataset and structure; DD upd L69 says so |
| IG-2.5-objectRef | CS/CL drop object-reference explanation | Yes | resolved (guide) | CL upd L270-278, CS L316-324 explain sealed {@id} |
| IG-2.5-languageTagged | LTV only in CS/CL, @language Req; Core/DD/DS use without defining | Yes | partly | CS upd L310-314 @language Optional; CL drops LTV; DS RV/UnitType "may be language-tagged" still undefined |
| IG-2.5-dataDownload | DS copy equals Core; DD adds contentSize; Manifest uses schema:size | Yes | new divergence | DS upd L667-712 copy drops contentUrl, checksum, provider; Core guide still lacks contentSize |
| IG-2.6-arrays | Core always-arrays vs CL/CS "not required" | Yes | partly | CL upd L340-344, CS L363-376 now state per-property array rules matching schemas; conventions still differ |
| IG-2.6-naming | Unprefixed headings in Core/Discovery; stray quotes in DD headings | Yes | partly | DD stray `'` removed (upd L103-139); Core `### **name**`, Discovery `### latitude` still unprefixed |
| IG-2.6-namespace | DS moves unchanged DDI-CDI classes to cdif: | Yes | open | DS upd components, RepresentedVariable, UnitType still cdif:; schema cdi: |
| IG-2.6-structure | Inconsistent guide layouts; CS/CL duplicated headings | Yes | partly | CL/CS upd reorganized by class with tables; others unchanged |

Guide examples validated (each guide version against its own schema version):

| Example | 1.1 | 2.0 |
|---|---|---|
| Core catalog record (unprefixed keys as written; and re-keyed with prefixes) | fail | fail: `additionalType` is a string, `about` missing |
| Discovery, Manifest, Data Description `subjectOf` | fail (5 Core errors + conformsTo) | fail, unchanged |
| Data Structure `subjectOf` | fail | passes the DS module; fails Core (no `@id`, no `schema:about`) |
| Codelist hierarchy | fail (no notation; `inScheme` not an array) | passes once the `\[` escapes are removed; invalid JSON as written |
| Codelist catalog record | absent | passes once unescaped |
| Concept Scheme conformance and hierarchy examples | pass | pass once unescaped |


## D. UML-model documents

*CDIF Universe UML Model (draft) vs Implementation Guides and JSON Schemas*, *CDIF UML model maintenance method and open issues* and *CDIF_UMLModel_Requirements_v3* assess the Enterprise Architect model and the method for maintaining it, not the release artifacts. Their decision references (D01–D32) are carried in section 5. Where the maintenance briefing restates schema conflicts, they map onto the registers. Its section 6 (guide vs schema) matches register C, and its section 5 (conflicts between schemas) is:

| Row | 2.0 state |
|---|---|
| `schema:additionalType` on Dataset, Core vs other profiles | Not reproduced: in both versions only Core declares a root `schema:additionalType` among the seven module schemas |
| `cdi:indexes`, Data Description vs Data Structure | **resolved** (K7) |
| SKOS Concept / ConceptScheme, Codelist vs Concept Scheme | **partly** (K4) |
| `schema:measurementTechnique`, dataset vs variable | **open** (K6) |
| `cdi:describedUnitOfMeasure` narrowing | **n/a**: the property is gone in 2.0 (E3) |
| Union shape of `schema:license`, `sameAs`, `propertyID` across classes | not checked |

