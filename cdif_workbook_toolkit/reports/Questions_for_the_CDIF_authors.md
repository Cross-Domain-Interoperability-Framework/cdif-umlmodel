# CDIF profile workbook: questions for the CDIF authors

Dec 7, 2026 · @Joachim Wackerow (first version Dec 1, 2026; updated to the workbook and decisions D01–D80)

## How to use this list

The profile workbook holds the CDIF Universe and all seven profiles. It was extracted from the implementation guides (IGs), compared with the 1.1 JSON Schemas and SHACL files, and completed through the decisions D01–D80 of the decision sheet. It builds with 0 problems and **one open row** (TabularTextDataSet). The UML model is generated from it (`python3 -m generator`), and the divergence report `out/divergence_report.md` lists every difference from the draft model and the 1.1 artifacts with the decision behind it.

Of the questions in the first version of this list (Dec 1), most have been decided since, under the D01 rule (the IG decides; where it is silent, the schema; where it contradicts itself, the other sources). They are listed in the last section for information. What remains:

- Section 1: content questions that need an answer.
- Section 2: drafted texts and names to confirm.
- Section 3: IG and schema corrections that follow from decisions: they need agreement rather than an answer.
- Section 4: files and IRIs the model needs.
- Section 5: process.

Each item names the decision (Dnn), rule (R-…) or workbook row it belongs to, so the answer can be entered there.

## 1. Content questions

1. **TabularTextDataSet (D32, the one open decision).** Four definitions differ (DDI-CDI 1.1b, the Data Description schema, the Manifest schema, the old UML model) and no IG describes the class. Proposal: one class following DDI-CDI 1.1b, used by both profiles. Questions: (a) where does the Manifest's CSVW-based definition come from, and what is it for? (b) keep countRows and countColumns as CDIF extensions, or drop them? Until answered, the class has no properties in the model (generator warning) and is only a co-type of DataDownload (D18).
2. **DimensionGroup use case (D06 follow-up).** The model uses DDI-CDI's meaning: a reusable set of dimension components shared by several dimensional structures, referenced through cdif:usesDimensionGroup. Is that the intended use? Without such a use case, DimensionGroup would leave the 1.1 profile (option C′ of D06).
3. **Five Data Structure schema properties the workbook does not record.** The 1.1 Data Structure JSON Schema has them; no IG names them, and no decision covers them (divergence report, schema.extra "not in the workbook"):
   - cdi:UnitType: `cdi:identifier`, `cdif:name`, `cdif:uses_Concept`
   - cdi:VariableValueComponent: `cdi:identifier`
   - cdi:RepresentedVariable: `cdif:isDefinedBy_Concept`

   Add them to the model (with types and cardinalities), or drop them from the schema?

## 2. Drafted texts and names to confirm

1. **Rationales for range and domain extensions (D24, D71).** schema.org's ranges and domains are expectations, so CDIF may go beyond them, but each extension is documented with a reason. These 15 were drafted on 5 Dec from the IGs and schemas and need confirmation or rewording (Property catalogue, Extension rationale, "drafted 5 Dec, to confirm"):

   | Property | Extension |
   | --- | --- |
   | schema:propertyID | a term from a controlled vocabulary or a reference, not only text |
   | schema:url | a LabeledLink as well as a URL |
   | schema:dateModified, schema:creator | used on skos:ConceptScheme |
   | schema:license | a LabeledLink or text |
   | schema:publishingPrinciples, schema:documentation, schema:inDefinedTermSet | a plain string allowed |
   | schema:alternateName | a DefinedTerm (place names) |
   | schema:termsOfService | a LabeledLink |
   | schema:linkRelationship | a DefinedTerm |
   | schema:variableMeasured | cdi:InstanceVariable |
   | schema:measurementTechnique, schema:unitCode | a skos:Concept or DefinedTerm |
   | schema:temporalCoverage | time:ProperInterval (geologic and other non-calendar time) |

2. **Bootstrapped documentation (D71 (4)).** Definitions for twelve classes were drafted from the IGs, the schemas and DDI-CDI and are marked `.. bootstrap: D71` in `docs/`: cdi:UnitType, DescriptorVariable, DescriptorValueDomain, ValueDomain, SubstantiveValueDomain, cdif:DescriptorValueEntry, ActionEntryPoint, VariableMeasured, VariableRole, XsdDataType, HttpMethod, common:Resource. The profile documentation files (docs/\<profile>/) were bootstrapped the same way from the IGs. Please review the texts; they become the published definitions.
3. **Texts still missing.** Package definitions for `patterns` and `common` (docs check warnings); and twelve properties have neither a CDIF definition nor one in the source vocabulary (generator report, Stage 5), among them the members of LanguageTaggedValue and DescriptorValueEntry and cdif:isDefinedByRepresentedVariable.
4. **Union names (D14, D54).** Where an IG allows several kinds of value, the model has a union class in the reserved package unions, named after its alternatives. Names never appear in instances (U3), but they appear in the model, the schemas' `$defs` and the generated code. Please confirm or rename, in particular the long ones:
   - unions:PhysicalMappingOrTextMappingOrLocatorMapping, unions:StatisticsOrCategoryStatisticsOrStatisticsCollection, unions:ConcreteDataStructureComponentOrInstanceVariable, unions:DescriptorValueEntryOrEnumerationDomain, unions:ConceptOrTermOrResourceOrString (shorter names such as AnyPhysicalMapping, AnyStatistics?)
   - the others: ActionEntryPointOrLinkEntryPoint, Agent, AgentOrContributor, AnyAction, ConceptOrTerm, ConceptOrTermOrString, ConceptOrTermOrURI, ConceptSchemeOrPrimaryKey, ConcreteDataStructure, ConcreteDataStructureComponent, DateOrDateTime, DefinedTermOrResourceOrString, DefinedTermOrString, Distribution, EntityOrResourceOrString, GeoCoordinatesOrGeoShape, IdentifierOrResourceOrString, IdentifierOrString, IdentifierOrURI, LabeledLinkOrResourceOrString, LabeledLinkOrString, LabeledLinkOrURI, LangStringOrString, PackagePart, RepresentedOrInstanceVariable, RepresentedOrInstanceVariableRef, ResourceOrString, ResourceOrURI, SimpleFeatureGeometry, StringOrDecimal, TemporalCoverageValue, VariableMeasuredOrInstanceVariable.
5. **Rules settled from the IG (D01, D68).** These were decided; please confirm the reading: R-CORE-04 (an organization needs a name or an identifier; SHACL also accepts an @id alone), R-CORE-07 (a grant needs a funder, an identifier or a name; SHACL also accepts a description alone), R-CORE-08 (the Core conformance claim is a violation; SHACL makes it a warning), R-DISC-01 (a place needs a name, identifier, geo location or geometry, as a violation; SHACL calls it recommended); adopted from the 1.1 SHACL: R-CORE-09, R-DD-03, R-DD-04, R-DD-05, R-DD-08, R-CS-03 (also for Codelist as R-CL-05); dropped: R-DS-05; kept as warnings: R-DS-07, R-DS-10.

## 3. IG and schema corrections that follow from decisions

Under D01 the IG is the source, and every deviation from it needs a reason. These follow from decisions already taken; they need the authors' agreement, after which the IG field tables, the JSON Schemas and the SHACL files are regenerated from the model. Each correction is also a line of the divergence report.

| Decision | Change |
| --- | --- |
| D29, D41 | Property keys taken from DDI-CDI become cdif: and camelCase (cdi:has\_DataStructureComponent → cdif:hasDataStructureComponent); a generated converter renames them in existing records (the Properties column 1.1 key records the 72 renamed keys) |
| D11 | Classes that are DDI-CDI classes keep cdi: (cdi:InstanceVariable, cdi:AttributeComponent); CDIF's own keep cdif: |
| D31 | Namespaces: cdif: = https://w3id.org/cdif/; cdi: = http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ (provisional); schema: = http://schema.org/ |
| D02, D70 | Key members are an ordered list (@list) of variable references, without a position wrapper; cdif:Key is merged into cdif:PrimaryKey (converter: @type cdif:Key → cdif:PrimaryKey) |
| D03 | A component may point straight at an instance variable; the variable descriptor component points to a DescriptorVariable |
| D04 | A foreign key points to its primary key with cdif:references (not cdi:references); a referenced primary key carries an @id (D71 (2)) |
| D05 | Time intervals use the OWL-Time terms intervalStartedBy / intervalFinishedBy and hasBeginning / hasEnd → time:Instant → inTimePosition |
| D06 | DimensionGroup has DDI-CDI's meaning; cdi:has\_DimensionGroup → cdif:usesDimensionGroup |
| D22, D68 | Choice and conditional statements ("required if no …") become rules R-… with fixed wording |
| D25, D61 | displayLabel and prefLabel may be language-tagged (Codelist included) |
| D30 | DataStructure and DataStructureComponent are abstract; a record names the concrete type |
| D33 | An Action's target needs urlTemplate (not url); the link target needs url |
| D44 | "Labeled Link" is the class cdif:LabeledLink (the schema's cdif:Reference) |
| D50 | geosparql:crs is removed; its text moves to asWKT |
| D52 | Inherited RepresentedVariable properties are not repeated on InstanceVariable; cardinalities read from descriptions are corrected (takesSubstantiveValuesFrom 0..1) |
| D59 | The catalog record is @type schema:Dataset with additionalType dcat:CatalogRecord; the examples in the Data Description, Data Structure, Discovery and Manifest IGs are corrected. cdif:Identifier is always embedded (the DS IG's "@id reference to a schema:Identifier" goes) |
| D60 | cdi:Statistic is a value object (the DD IG's "or object reference" goes) |
| D61 | Codelist concept notation is required, definition optional; the Concept Scheme's definition is required (field tables) |
| D64 | The 13 schema.org action types are listed as classes |
| D67 | Concepts and terms on hasIntendedDataType, describedUnitOfMeasure and unitOfMeasureKind may be inline or a reference (DS IG: reference only) |
| D69 | roleName as DefinedTerm or string; InstanceVariable uses 0..1; Manifest parts typed by the union PackagePart (a part typed only as another CreativeWork subclass must add schema:CreativeWork); isStructuredBy is optional with rule R-DS-01 |
| D70 | DataDownload gets contentSize and characterSet; cdi:fingerprint of the DD schema goes (spdx:checksum covers it) |
| Review batch 3 | schema:distribution 0..\* (the Core IG field table says 0..1); RepresentedVariable measures UnitType; the Concept Scheme schema gains the properties its IG lists |

## 4. Files and IRIs the model needs

1. **Concept Scheme SHACL file (D71 (3)).** The published 1.1 file is empty (1 byte), so Concept Scheme can be compared only with its JSON Schema. Is there a SHACL file?
2. **Entry-point IRIs (D75 (1), D80 (5)).** Each profile gets generated entry points that combine it with the profiles it depends on: a JSON Schema `<profile>.entry.schema.json` (allOf of the profile schemas) and a SHACL graph `<conformsTo>/shapes/entry` importing `<conformsTo>/shapes` of each profile. These IRIs under w3id.org/cdif need the authors' agreement and redirects.
3. **w3id redirects (D31).** https://w3id.org/cdif/ for term IRIs, and the XMI namespace https://w3id.org/cdif/xmi/ (D42, D76 (3)).
4. **The DDI-CDI namespace.** Follow the issue on the DDI-CDI namespace (www or not, 1.0 vs 1.1) in the DDI-CDI GitHub repository; cdi: stays provisional until DDI publishes 1.1.

## 5. Process

1. **The IG becomes a generated view.** Profile texts are in rST (docs/, D43); field tables, rules and class pages are generated from the model. Do the authors agree to stop editing the IG Markdown by hand once the first model-generated release is accepted?
2. **Where to edit.** Structure in the workbook (its CSV files in git), text in the rST files, decisions in the decision sheet. Who maintains which, and how are changes reviewed?
3. **Clean switch (D29).** The first generated release renames keys and applies the corrections of section 3 at once; existing records are converted by a generated converter, with no transition release. Agreed?
4. **UCMIS.** The generated UML uses UCMIS extended by four items (Dependency, redefinedProperty, integer and boolean default values, a default value on a class attribute; D81, decided 9 Dec). The extension is a proposal for the UCMIS maintainers rather than a question for the CDIF authors; it is listed so the authors know the model's dependence on it. Two D81 model changes do touch CDIF: cdif:Identifier and cdif:DescriptorValueEntry are classes whose instances have no @id, and DescriptorValueEntry instances need no @type.
5. **Closed records (D82 (3)).** The 1.1 JSON Schemas are closed per profile (`additionalProperties: false`), so a record that combines profiles fails all but one of them. The model keeps the profile schemas and shapes open and makes the per-profile entry points closed: a record that declares a profile may carry the properties of that profile and the profiles it depends on, and no others, at any depth. Is this the strictness intended for CDIF 1.1 records?

## Decided since the first version (for information)

| Question of Dec 1 | Decided |
| --- | --- |
| Key and PrimaryKey: one concept or two? | One: cdif:Key merged into cdif:PrimaryKey (D70) |
| A primary key in another dataset | It carries an @id; a referencing foreign key needs one (D71 (2), closes the D04 follow-up) |
| The catalog record's RDF type | schema:Dataset + additionalType dcat:CatalogRecord, as the Core IG, schema and SHACL agree (D59) |
| Parts of a Manifest package | Union unions:PackagePart of CreativeWork, DataDownload, Dataset, MediaObject (D69 (6)) |
| variableMeasured in Discovery and Data Description | Each profile alone uses its own shape; composed, InstanceVariable is co-typed with cdif:VariableMeasured and both apply (D58, R-DD-09); in the model each profile narrows the union through a profile union (D78) |
| Cardinalities that look wrong | Settled row by row under D01 in review batches 2 and 3 (e.g. distribution 0..\*) |
| The nine open rules | Adopted, dropped or kept as warnings (D68; section 2, item 5) |
| Data Description IG without Cardinality / Content | The rows were read from the descriptions and the schema and decided in the review batches |
| Discovery IG: properties only in the schema | Taken from the schema (D01: the IG is silent); Place documented from the schema, its IG table generated (D70 (3)) |
| cdi:Statistic properties | A value object with its four attributes from the schema and DDI-CDI (review batch 1b, D60) |
| prov:Activity / prov:used | prov:used typed by unions:EntityOrResourceOrString, with prov:Entity (D69 (7)) |
| Concept Scheme conformance IRI | https://w3id.org/cdif/conceptscheme/1.1, from the Concept Scheme schema (review batch 1b) |
| Texts to write | Bootstrapped (D71 (4)) and now to review (section 2, item 2) |
| Properties typed differently on different classes | The catalogue's widest type is derived from the class rows; classes narrow it (D63) |
| Extensions beyond schema.org without a rationale | Rationales written; 15 drafted ones to confirm (section 2, item 1) |
| Generated union names | Moved to the reserved package unions (D54); names to confirm (section 2, item 4) |
