# CDIF 1.1 SHACL Shapes – Validity, Schema Alignment and Cross-Profile Report

Nov 21, 2026 · @Joachim Wackerow

## Summary

Six of the seven SHACL files parse and pass the SHACL-SHACL meta-check. The seventh, `conceptSchemeRules.shacl`, is empty: a single newline character. Several shapes in the six valid files never fire on data that passes the JSON Schemas: their targets assume a different serialization (a literal instead of an IRI, an `@type` the schema doesn't require, or a misspelled class IRI).

**Scope.** `core`, `discovery`, `manifest`, `dataDescription`, `dataStructure`, `codelist` and `conceptScheme` `Rules.shacl` (2,555 lines, 3,232 triples), compared with the seven 1.1 JSON Schemas reviewed in the companion reports.

**Method.** Each file was parsed with rdflib 7.6 and checked against SHACL-SHACL with pyshacl 0.40 (`meta_shacl=True`). Every named shape was read, and shapes with the same IRI in different files were compared for graph isomorphism. Twelve JSON-LD probe documents were then validated with pyshacl to confirm behaviour; results are cited below as "probe".

**Most important findings**

1. **The Concept Scheme profile has no shapes.** `conceptSchemeRules.shacl` is 1 byte. Its IG claims it checks the scheme IRI, `prefLabel` with `sh:uniqueLang`, and `hasTopConcept`.
2. **Conformance checks that never fire.** The Manifest and Data Description `ConformsTo` shapes (and the record exclusions in `CDIFManifestShape` / `dataDescriptionDatasetShape`) match `schema:additionalType "dcat:CatalogRecord"` as a *literal*. Core and the JSON Schema use the IRI `dcat:CatalogRecord`. Probe: a schema-valid record with no Manifest or DD conformance IRI passes both shapes, and the catalog record itself gets the Manifest "should have a distribution" warning. Discovery and Data Structure have no conformance shape at all.
3. **Codelist concept shape never applies.** It targets `skos:Concept`, but codelist concepts have no `@type` in the JSON Schema, so `notation`/`inScheme`/`prefLabel` are never checked (probe). The IG's promised `sh:uniqueLang`, `broader` class check and `narrowerImpliesBroaderShape` aren't in the codelist file. Two of them exist only in the DD/DS files.
4. **Shapes reject data the JSON Schemas accept.** A `DataDownload` used as a WebAPI action `result` must have `contentUrl` (probe: Violation). A named-era `time:ProperInterval` must have `hasBeginning` and `hasEnd` (probe: Violation). A `skos:ConceptScheme` carrying `schema:subjectOf` (allowed by both SKOS profiles) fails `CDIFSubjectOfPlacementShape` (probe). Manifest resource parts typed `schema:Dataset` are held to every Core-mandatory property (probe). Every `schema:CreativeWork`, including the IG-style catalog record, must have a `schema:url`.
5. **Shapes accept data the JSON Schemas reject.** A Long structure with only an identifier component (probe: conforms). A `Collection` archive without `hasPart`: the Manifest shape's target already requires `hasPart`, so the check is vacuous (probe). Also `dateModified` given as a year only, the `isDelimited`/`isFixedWidth` exclusivity, and `subjectOf` on the Dataset.
6. **Defects inside shapes.** Two of the three namespace-sniffing shapes target malformed IRIs (`<http://schema.orgDataset/>`, `<https://schema.orgDataset/>`), so `http://schema.org`-without-slash data is never caught (probe). `temporalExtentProperty` is unreferenced and has no target, so it never runs; its interval regex also accepts anything that ends in `..`. `sh:filterShape` is not a SHACL term. `sh:prefixes` is given as anonymous lists instead of `sh:declare`. Test-fixture triggers (`schema:name "example defined term"`) appear in production targets.
7. **Cross-profile copies are consistent, but the profile files are not self-contained.** All 33 shapes that occur in more than one file are isomorphic copies. However, the DD and DS files include Codelist and Discovery shapes yet omit every Core shape, although their IGs call them self-contained "merged from every composing building block". Within DD/DS, two shapes check `cdif:physicalDataType` with contradictory rules (probe: `"int"` passes one and warns on the other).

## Level 1 – Validity and internal consistency

All files are syntactically valid Turtle and pass SHACL-SHACL. The problems are shapes that can't fire, shapes whose message, severity or name contradicts what they check, and non-standard SHACL constructs.

### 1.1 Syntax and meta-validation

| File | Lines | Triples | Named shapes | Parses | SHACL-SHACL |
| --- | --- | --- | --- | --- | --- |
| `coreRules.shacl` | 554 | 759 | 40 | yes | conforms |
| `discoveryRules.shacl` | 305 | 479 | 16 | yes | conforms |
| `manifestRules.shacl` | 205 | 216 | 10 | yes | conforms |
| `dataDescriptionRules.shacl` | 708 | 853 | 39 | yes | conforms |
| `dataStructureRules.shacl` | 711 | 858 | 43 | yes | conforms |
| `codelistRules.shacl` | 71 | 67 | 3 | yes | conforms |
| `conceptSchemeRules.shacl` | 1 | **0** | **0** | yes (empty) | trivially |

### 1.2 Shapes that never fire, or always pass

| Shape (file) | Problem | Fix |
| --- | --- | --- |
| `DatasetNS1Shape`, `DatasetNS3Shape` (core) | `sh:targetClass <http://schema.orgDataset/>` and `<https://schema.orgDataset/>`. Malformed: they should be `<http://schema.orgDataset>` and `<https://schema.orgDataset>`. Only NS2 works (probe) | Correct the IRIs |
| `CDIFManifestConformsToShape` (manifest), `CDIFDataDescriptionConformsToShape` (DD) | The target matches `schema:additionalType "dcat:CatalogRecord"` (a literal); conformant records use the IRI. Never targets schema-valid data (probe) | Match `schema:additionalType dcat:CatalogRecord` as in Core |
| `CDIFManifestShape` (manifest), `dataDescriptionDatasetShape` (DD) | Same literal in `MINUS`, so catalog records are *not* excluded. Manifest warns the record about a missing distribution (probe) | Same fix |
| `CDIFArchiveHasPartShape` (manifest) | The SPARQL target already requires `?this schema:hasPart ?part`, so `minCount 1` on `hasPart` can't fail (probe) | Target `?this a schema:Collection` |
| `CDIFCatalogRecordShape` (core) | The target requires `schema:about`, so `metadataSubjectProperty` (about required) can't fail. A record without `about` is not seen as a record at all; it falls into `CDIFDatasetMandatoryShape` instead | Target on `additionalType dcat:CatalogRecord` only |
| `CDIFCodelistConceptShape` (codelist) | `sh:targetClass skos:Concept`, but codelist concepts have no `@type` in the schema (probe) | Also target `skos:hasTopConcept` / `skos:narrower` objects, or require `@type` in the schema |
| `temporalExtentProperty` (discovery) | A `sh:PropertyShape` with no target, referenced by no shape: dead | Attach it to the Dataset shape (`sh:property`) |
| Info shapes with no constraint: `cdif:identifier`, `cdif:purpose` (EnumerationDomain), `cdif:has_Concept` (ConceptSystem), `cdif:isDefinedBy_Concept` (RepresentedVariable) | Without `minCount` or another constraint they can never produce a result | Drop them, or add `minCount 1` with Info severity |
| `sh:minCount 0` (27× across core 3, discovery 8, manifest 2, DD 7, DS 7, partly the same shared copies) | No-op | Remove |

### 1.3 Regexes and datatypes

- **Temporal interval regex (discovery).** `^(...|(\.\.))\/(...)|(\.\.)$`: the alternation binds loosely, so it reads as "starts with an interval" **or** "ends in `..`". `"anything.."` matches, and `"2020/2021junk"` matches because the first branch isn't anchored at the end. Wrap the whole expression in `^(?: … )$`. The message's "YYYY-DD-MM" should read YYYY-MM-DD.
- **E-mail pattern (core ContactPoint).** Lowercase only (`[a-z0-9._%+-]+@…`) and no `^`, so `John.Doe@Example.org` fails. Add `sh:flags "i"` and anchor it.
- **`dateModified` pattern (core).** Requires at least `YYYY-MM`; a year alone fails. It also allows only up to seconds without fractions, and `sh:datatype xsd:string` rejects an `xsd:date`-typed literal produced by a JSON-LD context with type coercion.
- **`time:numericPosition` (discovery).** `xsd:integer` or `xsd:double`, so `xsd:decimal` is rejected. It has no `minCount` although its message says "MUST have a numeric value". `time:hasTRS` has no `minCount` either, although the IG makes it required.
- **Minimum lengths differ.** Names need ≥ 3 characters (Dataset, Person, Organization, grant, DefinedTerm: Violation), so a term label like `pH` fails. `propertyID` and `physicalDataType` strings need ≥ 5 in one shape and ≥ 3 in another. `description` needs ≥ 10 (Info). These thresholds are undocumented in the IGs.

### 1.4 Non-standard or misused SHACL

- **`sh:filterShape`** (core `derivedFromProperty`) comes from a SHACL draft and isn't in the Recommendation. Processors ignore it, so the shape applies to every object of `prov:wasDerivedFrom`.
- **`sh:prefixes`** is used as an RDF list of anonymous `[sh:namespace; sh:prefix]` nodes (8× each in DD and DS; once in core, Discovery and Manifest via the shared CDIFIdentifierTypeTermShape) and as a bare `cdifd:` IRI without `sh:declare` (codelist). Neither is what SHACL-SPARQL specifies; it works only because each query also inlines its `PREFIX` lines.
- **Severity on a node shape** (`InstanceVariableRepresentedVariableExclusivityShape`, value-domain shapes) doesn't propagate to the nested property shapes, which default to Violation. The effect is the same here, but the intent is unclear.
- **Multiple `sh:message` values** without language tags on one shape (`CDIFCodelistShape`, `CDIFIdentifierShape`). SHACL allows one per language; processors pick an arbitrary one.
- **`sh:targetClass` plus a SPARQL target** on `qualityMeasurementNode`. The SPARQL target (via `schema:additionalProperty`) is redundant and refers to a property the schema doesn't use (`dqv:hasQualityMeasurement`).

### 1.5 Messages, names and severities that don't match the check

- `cdifd:nameProperty` says "a name for the **dataset**" but is reused for Person and Organization. `CDIFOrganizationShape` recommends ORCID (a person identifier) for organizations.
- `CDIFIdentifierTypeTermShape`: the message says "name **or** identifier"; the shape checks only the identifier.
- `spatialExtentProperty` is a NodeShape, says "Recommended" but runs at Violation, and mentions polygons, which `geoShapeNode` doesn't accept.
- `CDIFRelationShape` calls the class "cdif:Relation" but targets `dcat:Relationship`.
- `metadataProfileProperty` (`conformsTo core/1.1`) is only a **Warning**, although Core conformance depends on it.
- `CDIFCatalogRecordShape` message: "The target of the metadata record (about)." This describes nothing that is checked.
- `ConformsToInfo` lives in an OGC namespace (`https://www.ogc.org/rules/template/#`), the NS shapes in the science-on-schema.org namespace, and the SKOS shapes in `https://cdif.org/validation/0.1/skos#`. Everything else uses `cdifd:` (`https://cdif.org/validation/0.1/shacl#`, version 0.1 for a 1.1 release).

### 1.6 Test fixtures in production targets

`CDIFDefinedTermShape`, `CDIFIdentifierShape`, `CDIFVariableMeasuredShape`, `generatedByNode` and `qualityMeasurementNode` have a `UNION` branch matching nodes whose `schema:name` or `schema:propertyID` equals literals such as `"example defined term"` or `"example variable measured"`. These exist to make unit tests fire on stand-alone snippets; they should live in a test-only shapes graph.

### 1.7 Coverage gaps inside the shapes

- `CDIFDefinedTermShape` only targets DefinedTerms used with `linkRelationship`, `measurementTechnique`, `keywords` or `schema:name` (sic). DefinedTerms in `additionalType`, `serviceType`, `roleName`, `unitCode`, `physicalDataType`, `dqv:isMeasurementOf`, etc. are never checked.
- `CDIFVariableMeasuredShape` targets only `schema:PropertyValue`, so variables typed `schema:PropertyValueSpecification` (allowed by the schema) escape.
- The DD file has two shapes for `cdif:physicalDataType` on `cdi:InstanceVariable` with different rules (`dataDescriptionVariableShape`: string ≥ 3; `CDIFxasInstanceVariableShape`: string ≥ 5 and a different DefinedTerm identifier rule). Probe: `"int"` passes one and warns on the other.
- The four DataStructure shapes (generic, Dimensional, Long, Wide) are identical apart from the class: each checks ≥ 1 component. None checks which component kinds are allowed.

## Level 2 – SHACL vs JSON Schemas

The two validators are meant to be complementary: JSON Schema for the framed tree, SHACL for the RDF graph. In practice they overlap on most mandatory rules but disagree on many details, in both directions. Below, "JS" is the JSON Schema; ↑ means SHACL is stricter, ↓ that SHACL is looser, ≠ that the two contradict, and ∅ that a rule exists in only one of them.

### 2.1 Core

| Rule | JS | SHACL |  |
| --- | --- | --- | --- |
| Dataset `@id`, `name`, `identifier`, `dateModified`, license/access, url/distribution | Required | Required (Violation) | = |
| Dataset `subjectOf` (catalog record) | Required | Not required; records are only checked if present | ↓ |
| Dataset `@type` | Item enum of 12 schema.org types, must contain Dataset | Only the namespace sniffing (2 of 3 broken) | ↓ |
| `name` | string | string ≥ 3 characters | ↑ |
| `dateModified` | string, no format | pattern, ≥ `YYYY-MM` | ↑ |
| `identifier` | string or Identifier (`@type`, `value` or `url`) | string or PropertyValue (`url` or `value`); `{@id}` not allowed | = (except `{@id}`) |
| Identifier `url` | `format: uri` | `^https?://` pattern | ↑ |
| Identifier `propertyID` | optional | `minCount 1`, Warning | ↑ (soft) |
| `creator`, `description`, `keywords` | optional | Warning if absent | ↑ (soft) |
| `creator` structure | Must be an `@list` object | No check of list or members | ↓ |
| Catalog record `@id` / `about` / `additionalType` | Required | `@id` IRI ✓; `about` effectively unchecked (1.2); `additionalType` used only for targeting | ↓ |
| Catalog record `conformsTo core/1.1` | Required (`contains`) | **Warning** | ↓ |
| DataDownload `contentUrl` | Required on distributions only | Required on **every** `schema:DataDownload`, including Action `result` and DD/DS distributions (probe) | ≠ |
| `conformsTo` on DataDownload | optional | Info if absent | ↑ (soft) |
| WebAPI `termsOfService` | string or Reference; `{@id}` not allowed | string, IRI or CreativeWork | ↓ |
| WebAPI `potentialAction` | Action (`name`, `target.urlTemplate` required) | Typed Action class required; `urlTemplate` required; Action `name` not checked | ↓ (name) |
| WebAPI `documentation` | optional | Info if absent | ↑ (soft) |
| `query-input` | `valueName` and `description` required | Same, plus `valueRequired` must be boolean | = |
| `schema:CreativeWork` | `url` required only in the Reference (labeled link) def | `url` required on **every** CreativeWork node | ≠ |
| `dcat:hadRole` | string, DefinedTerm, `{@id}` or concept | `sh:class skos:Concept` (Warning) | ≠ |
| `dcterms:relation` | string `format: uri` | string with a URI pattern, max 1 (Warning) | = |
| Person / Organization | `@type` + (`name` or `identifier`) | Person: `name` ≥ 3 or `identifier`; Organization: **IRI `@id` alone suffices** | ↓ (Org) |
| Person `contactPoint` | optional | Info; Warning for a maintainer/provider Person | ↑ (soft) |
| ContactPoint `email` | `email` required when a `contactPoint` is given | Info only, with a case-sensitive pattern | ↓ |
| MonetaryGrant | `funder`, `identifier` or `name` | `funder`, `identifier`, `name` (≥ 3) or `description` alone | ↓ (description-only grant passes) |
| `prov:used` | string, ref, Entity or role wrappers | IRI, blank node or string ≥ 3 (Warning) | ↓ |
| `prov:wasDerivedFrom` | string, ref or Reference | IRI, string, or CreativeWork with `url` | = |
| `subjectOf` placement | No rule | Only on nodes typed with one of the 12 enum types, and not on a catalog record | ∅ (SHACL) |
| `schema:Role` | `roleName`, `contributor` | Same, `contributor` Person/Organization/IRI | = |

### 2.2 Discovery

| Rule | JS | SHACL |  |
| --- | --- | --- | --- |
| `variableMeasured` typing | PropertyValue **or** PropertyValueSpecification | Only PropertyValue targeted | ↓ |
| Variable `name` | Required | Required; Warning if < 3 characters | ↑ (soft) |
| Variable `propertyID` | optional | Warning if absent | ↑ (soft) |
| Variable `description` | optional, default `"missing"` | Info if < 10 characters (the default `"missing"` triggers it) | ≠ |
| `temporalCoverage` | ISO string or ProperInterval (named-era bounds **or** Instant bounds) | Interval must have `time:hasBeginning` **and** `time:hasEnd` Instants; the ISO-string shape is dead (1.2) | ≠ |
| `time:hasTRS` | string | IRI or literal, optional | = |
| Place | `name`, `identifier`, `geo` or `geosparql:hasGeometry` | `geo`, `name` or `identifier` (Violation); a Place with only `geosparql:hasGeometry` fails | ≠ |
| GeoShape | `box` or `line`, strings | Same | = |
| `geosparql:hasGeometry` / `asWKT` | Defined | No shape | ∅ (JS) |
| Quality measurement | `dqv:hasQualityMeasurement` → `isMeasurementOf`, `value` required | Same requirements; the SPARQL target expects `schema:additionalProperty` (redundant) | = |
| `measurementTechnique` | Dataset-level array | Checked only inside variables (Info) | ∅ |
| Discovery conformance IRI | `subjectOf.conformsTo` contains `discovery/1.1` (if present) | No shape | ∅ (JS) |

### 2.3 Manifest

| Rule | JS | SHACL |  |
| --- | --- | --- | --- |
| Conformance IRI `manifest/1.1` | Checked if `subjectOf` present | Shape never fires (literal target) | ↓ |
| `Collection` distribution ⇒ `hasPart` | `if/then` (enforced) | Vacuous (target requires `hasPart`) | ↓ |
| Tabular part: `isDelimited` xor `isFixedWidth` | `oneOf` (but inside a vacuous `anyOf`) | At least one `true`; no exclusivity | ≠ |
| Tabular part: `cdif:hasPhysicalMapping` | Required (but vacuous `anyOf`) | Required (Violation) | SHACL actually enforces it |
| StructuredDataSet mappings | Not required | Warning if absent | ↑ (soft) |
| Mapping → variable | optional | Warning if no `cdif:formats_InstanceVariable` | ↑ (soft) |
| csvw properties, MediaObject `name`, QuantitativeValue, Checksum | Typed and partly required | No shapes | ∅ (JS) |
| Dataset must have a distribution | No rule | Warning, also on the catalog record (bug) | ∅ |

### 2.4 Data Description

| Rule | JS | SHACL |  |
| --- | --- | --- | --- |
| Conformance IRI `data_description/1.1` | Required if `variableMeasured` is non-empty | Shape never fires (literal target) | ↓ |
| `variableMeasured` ≥ 1 | `required`, but `[]` passes | `minCount 1` when the record claims DD conformance | ↑ |
| InstanceVariable `@id`, `@type` | Required | No `nodeKind` or type check | ↓ |
| `cdif:physicalDataType` | optional (the description says required) | Warning, two rival rules; `skos:Concept` values rejected, though JS allows them | ≠ |
| `cdi:qualifies` only with role Attribute | No rule (IG only) | Warning if present without Attribute; **Violation** if absent with Attribute; must point to a variable of the same dataset | ∅ (SHACL) |
| IV vs RV exclusivity | `if isDefinedBy_RepresentedVariable then not` the RV properties | Same rule, 9 properties | = |
| Value domain | `takesValuesFrom` or `recommendedDataType` | Same + Warning if no `displayLabel` | = (+) |
| EnumerationDomain | `cdif:references` required | Required; Warning if no `schema:name` | = (+) |
| Statistics, CategoryStatistics, StatisticsCollection | Structure only | ≥ 1 `cdi:statistic`, `cdi:for` required, `has_Statistics` ≥ 1; no `appliesTo`/`indexedBy` at dataset scope | ↑ |
| StructuredDataSet mappings carry `cdi:locator` | Not enforced (A4) | Violation | ↑ |
| `cdif:Key` | `isComposedOf` of ComponentPositions | `isComposedOf` ≥ 1 only | ↓ |
| TabularTextDataSet (20 `cdi:` properties) | Typed | No shape in DD (the Manifest shape requires mappings for every tabular dataset) | ∅ |
| RV / ConceptSystem: `cdif:isDefinedBy_Concept`, `cdif:has_Concept`, `cdi:ConceptSystem` | Not in the schema (JS uses `cdif:uses_Concept`) | Info shapes on these names | ≠ vocabulary |

### 2.5 Data Structure

| Rule | JS | SHACL |  |
| --- | --- | --- | --- |
| Classes and properties | `cdi:*Component`, `cdi:RepresentedVariable`, `cdif:isDefinedBy_Variable` | Same names (the IG uses `cdif:` names, see the IG report) | = |
| Components per structure | Dimensional/Long/Wide component-kind lists; Long needs exactly one Identifier, Descriptor and Value | ≥ 1 component of any kind (probe: Long with only an Identifier conforms) | ↓ |
| Unresolved `isStructuredBy` reference | Not checkable | SPARQL rule: the structure must have components unless it is a plain DataStructure with keys | ↑ |
| `isDefinedBy_Variable` on Identifier/Dimension | Required | Required | = |
| PrimaryKey | ComponentPositions with `indexes` + `value` ≥ 1 | `isComposedOf` ≥ 1; position structure unchecked | ↓ |
| ForeignKey | Defined | No shape | ∅ (JS) |
| VariableDescriptor `refersTo` | `{@id}` | Must be typed `cdi:VariableValueComponent`, max 1 | ↑ |
| DescriptorVariable `hasValuesFrom` | Required | Exactly 1 | ↑ |
| Data Structure conformance IRI | Required (`else` branch) | No shape | ∅ (JS) |

### 2.6 Codelist and Concept Scheme

| Rule | JS | SHACL |  |
| --- | --- | --- | --- |
| Scheme `@id`, `identifier`, `dateModified`, license/access, `hasTopConcept` | Required | Required; `dateModified` a string, max 1 | = |
| Scheme `@type skos:ConceptScheme` | Optional (codelist) | Needed for the shape to apply at all | ≠ |
| `hasTopConcept` items | Inline concepts | `sh:class skos:Concept`, so the untyped concepts the JS requires fail | ≠ |
| Concept `notation`, `inScheme`, `prefLabel` | Required | Required, but the shape never targets untyped concepts | ↓ |
| Concept `inScheme` cardinality | Array (many) | `maxCount 1`, `sh:class skos:ConceptScheme` | ↑ |
| Codelist conformance IRI | Checked if `subjectOf` present | `hasValue codelist/1.1` on records of `skos:ConceptScheme` nodes | = |
| Concept Scheme profile | Full schema | No shapes (empty file) | ∅ (JS) |
| Inline `narrower` ⇒ `broader` | Enforced (codelist) | No shape (the IG claims one) | ∅ (JS) |

## Level 3 – Shapes across the profiles

Shapes shared between files are exact copies: all 33 shape IRIs that occur in more than one file are graph-isomorphic in every file. The problems are which shapes each file includes, how each profile checks its own conformance, and overlapping shapes that report the same issue twice.

### 3.1 Which file carries which shapes

● present (identical everywhere it appears) · – absent

| Shape group | Core | Disc | Man | DD | DS | CL | CS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Core record rules: DatasetMandatory, CatalogRecord, Action, WebAPI, Person, Organization, Role, ContactPoint, funding, provenance, SubjectOfPlacement, NS sniffing (35 Core-only named shapes) | ● | – | – | – | – | – | – |
| DefinedTerm, Identifier, IdentifierTypeTerm, `termLabelProperty` | ● | ● | ● | ● | ● | – | – |
| LabeledLink (every CreativeWork needs `url`) | ● | ● | – | ● | ● | – | – |
| VariableMeasured + `name3Property` / `nameRequiredProperty` | – | ● | – | ● | ● | – | – |
| Place, GeoCoordinates, GeoShape, time, DQV | – | ● | – | – | – | – | – |
| Archive `hasPart`, tabular, data cube, Manifest dataset | – | – | ● | – | – | – | – |
| `physicalMappingShape` | – | – | ● | ● | – | – | – |
| InstanceVariable, `xasInstanceVariable`, IV/RV exclusivity, three `qualifies` shapes, value domains, EnumerationDomain, Statistics × 3, RepresentedVariable, UnitType, ConceptSystem | – | – | – | ● | ● | – | – |
| Generic SKOS: Concept `prefLabel`, `uniqueLang`, broader-not-self | – | – | – | ● | ● | – | – |
| Codelist: scheme, concept, conformsTo | – | – | – | ● | ● | ● | – |
| DD only: conformsTo, dataset needs variables, `physicalDataType`, Key, dataset-scope statistics, StructuredDataSet locator | – | – | – | ● | – | – | – |
| DS only: 4 DataStructure shapes, PrimaryKey, inline-structure rule, Identifier/Dimension/VariableDescriptor components, DescriptorVariable, DescriptorValueDomain | – | – | – | – | ● | – | – |

Consequences:

- **No profile file is self-contained.** Every IG calls its file "a self-contained shapes graph merged from every composing building block". None of the extension files contains the Core record rules, so validating with `dataDescriptionRules.shacl` alone never checks the Dataset's name, identifier, license or catalog record.
- **Data Structure lacks parts of Data Description** although the IG says it "builds on" it: no DD conformance shape, no `dataDescriptionVariableShape`, no Key shape, no `physicalMappingShape`, no StructuredDataSet locator rule.
- **The Codelist file lacks the generic SKOS shapes** that DD and DS carry (`prefLabel` `uniqueLang`, broader-not-self). Those are exactly the checks its IG promises.
- **Manifest lacks LabeledLink**, although Manifest resource parts are CreativeWorks.

### 3.2 How each profile checks its own conformance IRI

| Profile | Shape | How the record is found | Check | Severity | Works on schema-valid data |
| --- | --- | --- | --- | --- | --- |
| Core | `CDIFCatalogRecordShape` / `metadataProfileProperty` | `a schema:Dataset; schema:about ?x; schema:additionalType dcat:CatalogRecord` (IRI) | `hasValue core/1.1` | Warning | yes |
| Discovery | – | – | – | – | no check |
| Manifest | `CDIFManifestConformsToShape` | same pattern, but `additionalType "dcat:CatalogRecord"` (**literal**) | `hasValue manifest/1.1` | Violation | **no** |
| Data Description | `CDIFDataDescriptionConformsToShape` | literal, as Manifest | `hasValue data_description/1.1` | Violation | **no** |
| Data Structure | – | – | – | – | no check |
| Codelist | `CDIFCodelistConformsToShape` | objects of `schema:subjectOf` on a `skos:ConceptScheme` | `hasValue codelist/1.1` | Violation | yes, if the scheme is typed |
| Concept Scheme | – (empty file) | – | – | – | no check |

Four targeting patterns and three severities exist for one rule. The Codelist pattern also collides with Core: Core's `CDIFSubjectOfPlacementShape` forbids `schema:subjectOf` on a `skos:ConceptScheme`, which is exactly where the Codelist shape expects the record (probe).

### 3.3 Which Datasets each profile checks

| Shape | Targets | Scoped by declared conformance? |
| --- | --- | --- |
| Core `CDIFDatasetMandatoryShape` | Every `schema:Dataset` except catalog records and provenance sources (also Manifest parts typed Dataset, probe) | no |
| Manifest `CDIFManifestShape` | Every `schema:Dataset` (catalog records included, because of the literal bug) | no |
| DD `dataDescriptionDatasetShape` | Datasets whose record declares `data_description/*` | **yes** |
| DS `inlineStructureShape` | Every `schema:Dataset` with an `isStructuredBy` distribution | no (implicitly scoped by data) |

Only DD scopes its dataset rule by declared conformance. If the rule sets are merged for a combined document specification (the IGs name *doc-discoverydatadescriptionstructure*), the Manifest warning applies to every dataset, including those that don't claim Manifest conformance.

### 3.4 Overlapping and duplicate shapes

| Concern | Shapes | Effect |
| --- | --- | --- |
| Name rules | `nameProperty` (core, ≥ 3, Violation, "dataset" message, reused for Person/Org), `name2Property` = `name3Property` (≥ 3 Warning; identical apart from IRI), `name2RequiredProperty` = `nameRequiredProperty` (≥ 1, different messages), `termLabelProperty`, `grantNameProperty` | 7 shapes for 2 rules |
| Variable checks | `CDIFVariableMeasuredShape` (Discovery copy) and `CDIFInstanceVariableShape` both target PropertyValue variables in DD/DS, with the same `description` Info and `propertyID` Warning | Each finding is reported twice in DD/DS |
| `cdif:physicalDataType` | `dataDescriptionVariableShape` (string ≥ 3) and `CDIFxasInstanceVariableShape` (string ≥ 5) in DD; only the latter in DS | Contradictory results in DD (probe); different behaviour between DD and DS |
| SKOS concept `prefLabel` | `CDIFCodelistConceptShape` and `skos#ConceptShape` (DD/DS) | Duplicate Violation for a concept without a label |
| Physical mappings | Manifest: tabular requires mappings (Violation), data cube Warning. DD: StructuredDataSet mappings need `cdi:locator` (Violation), tabular datasets unchecked | A `cdi:TabularTextDataSet` distribution valid under DD fails Manifest rules if the sets are merged |
| Key classes | DD `cdifKeyShape` (`cdif:Key`); DS `PrimaryKeyShape` (`cdif:PrimaryKey`); no ForeignKey shape | Mirrors the schema split; neither checks positions |
| DataStructure subtypes | 4 identical shapes, one per class | No subtype-specific rule; without RDFS inference, Long + DataStructure typing is checked twice |

### 3.5 Conventions that differ between files

- **Severity for "recommended".** Warning in Core (creator, keywords, description), Info in Core (`conformsTo` on DataDownload, contactPoint), Info for the variable description, Warning for value-domain `displayLabel`, and Violation for the "Recommended" spatial coverage.
- **Targeting.** `sh:targetClass` (most DD/DS shapes), SPARQL targets with test-fixture branches (Core building blocks, Discovery), SPARQL targets with `sh:prefixes` lists (DD/DS), and SPARQL constraints (DS inline structure, DD/DS `qualifies`).
- **Shape IRIs.** `cdifd:CDIF…Shape`, `cdifd:cdif…Shape`, `cdifd:cdifDataStructure_…Shape`, `cdifd:…Node`, `cdifd:…Property` (some of them NodeShapes), `skos#…`, plus OGC and science-on-schema.org IRIs.
- **Property IRIs.** Shapes write `cdif:` terms as full IRIs (`<https://w3id.org/cdif/…>`). This is the only artefact that pins the `cdif` namespace, which the JSON Schemas never declare.
- **Literal vs IRI.** Core treats `additionalType dcat:CatalogRecord` as an IRI; Manifest and DD treat it as a literal. Core requires `dcterms:conformsTo` to be an IRI (`nodeKind sh:IRI`); Codelist, Manifest and DD only use `hasValue`.

## Recommendations

| Priority | Action | Resolves |
| --- | --- | --- |
| 1 | Ship real Concept Scheme shapes (the IG's IRI / `prefLabel` + `uniqueLang` / `hasTopConcept` rules), and add the missing Codelist SKOS shapes (`uniqueLang`, `broader` class, narrower⇒broader) | empty file, 3.1 |
| 2 | Use one conformance-shape template for all seven profiles: find the record by IRI `additionalType dcat:CatalogRecord` (not requiring `about`), check `hasValue <profile IRI>` at Violation, and add the missing Discovery, DS and CS shapes | 1.2, 3.2 |
| 3 | Remove or relax the shapes that contradict the schemas: `contentUrl` only on `schema:distribution` items; ProperInterval with named-era bounds **or** Instant bounds; LabeledLink `url` only on Reference positions, not every CreativeWork; allow `subjectOf` on `skos:ConceptScheme`; scope `CDIFDatasetMandatoryShape` so it skips Manifest parts | Level 2 ≠ rows |
| 4 | Let codelist concepts be targeted: require `@type skos:Concept` in the schema, or target the objects of `hasTopConcept`/`narrower` | 1.2, 2.6 |
| 5 | Fix the defects: NS1/NS3 IRIs, the temporal regex grouping, the e-mail regex flags, dead `temporalExtentProperty`, `sh:filterShape`, `sh:prefixes` lists, constraint-less Info shapes, `minCount 0` | 1.2–1.4 |
| 6 | Merge the duplicate shapes: one name rule (with a correct message per class), one variable shape, one `physicalDataType` rule | 3.4 |
| 7 | Build each profile file as a real closure: Core shapes in every file, DD shapes in DS, SKOS shapes in Codelist. Or publish them as `owl:imports` of separate building-block graphs | 3.1 |
| 8 | Move test-fixture target branches into a test-only graph; use one namespace and naming scheme for shape IRIs and a version matching the release (not `0.1`) | 1.5, 1.6, 3.5 |
| 9 | Add the structural rules SHACL is better at than JSON Schema: component kinds per DataStructure subtype, PK/FK position integrity, FK arity = PK arity, mapping → variable resolution, IV/RV coherence | 2.5 |
| 10 | Run the IG examples and each schema's positive and negative test instances through both validators in CI, and treat any disagreement between JSON Schema and SHACL as a build failure | all |

This report complements the *CDIF 1.1 Profile JSON Schemas – Review Report* and the *Implementation Guides vs JSON Schemas – Consistency Report*.
