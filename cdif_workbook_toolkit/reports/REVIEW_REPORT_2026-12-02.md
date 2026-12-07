# Independent review: CDIF decision sheet (D01–D51) and profile workbook

Review date 2 Dec 2026. Inputs: `decisions.csv`, `workbook_src/*.csv`, `CDIF_profile_workbook.xlsx` (computed columns, README sheet, column-header comments, Checks), `README.md`, `wb_schema.py`, `docs/`, `sources/` (IGs, 1.1 JSON Schemas, 1.1 SHACL, pinned vocabularies). No input file was modified; this report is the only file written.

Row references: **P*n*** = `properties.csv` row *n* (spreadsheet numbering, header = row 1); likewise **C** (classes), **PS** (profile_selection), **U** (unions), **CAT** (property_catalogue). IG line numbers refer to the files in `sources/implementation_guides/`.

---

## 1. Summary

**Method.** All workbook checks were scripted (Python `csv`, `openpyxl`, `rdflib`; scripts kept outside the input folder): D41 name regex on every UML name; resolution of every Value type, union alternative, Specializes, Co-type and Type value; Embedding against the kind of the value type (D47); catalogue conformance (D15); profile narrowing and composition conflicts (D12/D49); U8 under both stated readings; `Maps to` coverage against the `cdi:` keys of the 1.1 schemas (D29); docs join keys (D42/D43); Source IG against the IG headings (D45); open rows by question type. I read all 51 decisions in full, all seven IGs, and the relevant parts of the JSON Schemas, SHACL and vocabularies. I spot-checked 74 workbook entries against the sources (section 5).

**In good shape.** All UML names in the workbook pass `^[A-Za-z][A-Za-z0-9]*$`, keys are camelCase, and no two classes share a local name. All references resolve. No profile row widens the Universe. Namespaces, XMI prefixes and XMI namespace IRIs are unique and follow D31/D42/D48. Every pinned vocabulary file in Namespaces exists in `sources/vocab/`. The docs match the workbook join keys structurally. D05, D06, D33 and D50 are transcribed faithfully. Rule IDs, rule kinds and profile ownership match D22.

| Severity | Count |
|---|---|
| critical (blocks or misleads the generator) | 6 |
| major (wrong data or contradictory decision text) | 29 |
| minor (wording, stale reference) | 6 |
| note | 4 |
| **total** | **45** |

**Verdict: not ready for generator implementation.** Six critical items leave the generator author with two readings, or none, for parts of the core structure:

- the class hierarchy that D17 decided is missing from the workbook;
- the semantics of ranges typed by abstract classes (D16 versus D30);
- the package of union classes;
- the kind of `common:Resource`;
- the JSON serialization of `xsd:decimal`;
- how "recommended" reaches the model.

Data gaps come on top of these:

- Data Structure IG content was not entered (UnitType, DescriptorVariable, DescriptorValueDomain).
- Data Description rows have transcription errors.
- 42 DDI-CDI mappings are missing.
- 27 class properties fail the D15 catalogue check.

The frame of a generator could be started now: the package tree, xmi:ids, and the attribute and association naming of unambiguous rows. A full run needs R-001 to R-006 resolved and the questions in section 4 answered.

---

## 2. Findings index

| ID | Sev. | Title |
|---|---|---|
| R-001 | critical | D17 generalizations (a, d, f, g, h) missing; features duplicated with conflicting typings |
| R-002 | critical | D30 "range expanded to concrete subclasses (D16)" contradicts D16 (no implicit substitution) |
| R-003 | critical | Union classes: reserved `unions` package (D14) vs `cdif:` CURIEs in workbook and later decisions |
| R-004 | critical | `common:Resource` is a datatype in the workbook but a class (association) in D21/D47 |
| R-005 | critical | D46 R2 makes `xsd:decimal` a plain string; contradicts IG/1.1 artifacts; SHACL template cannot match JSON numbers |
| R-006 | critical | D39 "recommended": letter contradicts text, no rows set, no carrier in the model |
| R-007 | major | `cdif:Identifier`: DataType without identity (D09) vs class with optional identity and @id references |
| R-008 | major | Data Structure IG content not entered: UnitType, DescriptorVariable, DescriptorValueDomain |
| R-009 | major | Data types without attributes (LanguageTaggedValue, Statistic); Statistic used as referenceable |
| R-010 | major | `Maps to` empty on 42 rows; no input for the D29 converter |
| R-011 | major | Co-typing of InstanceVariable stated three different ways (D18, D40, workbook) |
| R-012 | major | Vocabulary-prefix rule in dependency names ambiguous (D40 vs D41/D42) |
| R-013 | major | D44 "known cases" disagree with workbook and IG (PropertyIdDefinedTerm, CatalogRecord type, VariableMeasured) |
| R-014 | major | `CatalogRecord.additionalType` typed as plain-string `xsd:anyURI`; IG/schema/SHACL require an IRI |
| R-015 | major | `cdif:Contributor` is unreachable (Dataset.contributor lacks the Role form) |
| R-016 | major | Object-reference alternatives dropped (Dataset.sameAs, dqv:isMeasurementOf) |
| R-017 | major | Ordered not set for creator (D35) and `cdif:Key.isComposedOf` (D02) |
| R-018 | major | Data Description transcription errors (cardinality, value type, profile narrowing) |
| R-019 | major | Codelist / Concept Scheme: prefLabel narrowing, unrecorded IG conflicts, wrong schema texts |
| R-020 | major | Rule coverage: Codelist has no licence rule; R-CS-04 scope and severity |
| R-021 | major | R-CORE-10: severity, scope and grammar |
| R-022 | major | R-DD-02: trigger property, status "agreed", undeclared properties |
| R-023 | major | Profile composition: precedence undefined, DS conflict unresolved, Discovery/Manifest gaps |
| R-024 | major | 27 class properties do not conform to their catalogue entry (D15) |
| R-025 | major | U8 stated differently in D20 and D46 |
| R-026 | major | `schema:Action` @type alternatives (13 action types) not modelled |
| R-027 | major | Place `geo` / `hasGeometry` cardinality has no source |
| R-028 | major | PackageInformation (D48) attributes without source; profileRoot format undefined |
| R-029 | major | D40 type-anchor classes (`schema:PropertyValue`, `Role`, `EntryPoint`) have no rows |
| R-030 | major | Alternative profile roots (stand-alone DataStructure) not representable |
| R-031 | major | Numeric range facets (latitude/longitude bounds, index ≥ 0) have no home |
| R-032 | major | SKOS scalar-or-array convention (Codelist/ConceptScheme IGs) not captured |
| R-033 | major | D23 enumerations not applied (`httpMethod`) |
| R-034 | major | Documentation files carry text that decisions overrule |
| R-035 | major | 73 open Properties rows without a question; decided rows still open |
| R-036 | minor | Decision letters contradict decision text (D03, D33, D31) |
| R-037 | minor | Dangling "(see E9/E13/E17/E19/E28)" references |
| R-038 | minor | Older decision texts not carried along |
| R-039 | minor | Source IG (D45) inaccurate on several classes |
| R-040 | minor | Workbook README sheet, header comments and notes stale |
| R-041 | minor | Divergence notes that misstate the sources |
| R-042 | note | Range/domain deviations from non-schema.org vocabularies are not checked |
| R-043 | note | Reference-only ends to classes whose identity is optional (D04 follow-up open) |
| R-044 | note | `conceptSchemeRules.shacl` is empty |
| R-045 | note | Documentation and Source-definition coverage gaps |

---

## 3. Findings

### Critical

#### R-001 · critical · D17 generalizations (a, d, f, g, h) are not in the workbook
- **Location:** D17 "Your decision"; C `schema:DataDownload`, `cdi:InstanceVariable`, `cdi:SentinelValueDomain`, `cdi:SubstantiveValueDomain`, `cdi:CategoryStatistics`, `cdi:DescriptorVariable` (Specializes empty); no row `cdi:ValueDomain`.
- **What is wrong:** D17 keeps "a (MediaObject → DataDownload …), d (RepresentedVariable → InstanceVariable), … f (abstract cdi:ValueDomain → Sentinel/SubstantiveValueDomain, new in the model; all 4 features shared), g (Statistics → CategoryStatistics), h (InstanceVariable → DescriptorVariable …)". Specializes holds only the structure and component hierarchies, e (PhysicalMapping) and the D50 sf hierarchy. Instead of shared features, the workbook duplicates them, and some of the duplicates would become invalid once the generalizations are added:
  - f: no `cdi:ValueDomain`. Its four features are declared twice (P174–P181).
  - d: InstanceVariable re-declares RepresentedVariable features. P173 `takesSubstantiveValuesFrom` is [0..*] against P43 [0..1], which is a widening and cannot be a redefinition. P170 `describedUnitOfMeasure` is ConceptOrTerm against P39 ConceptOrTermOrString. P164 and P172 are plain duplicates.
  - g: P202 `statistic` is [0..1] *either* against P196 [0..*] *embedded, ordered*. P201/P195 and P203/P197 are duplicates.
  - a: P240 `MediaObject.name` is [1..1] (Manifest) against P100 `DataDownload.name` [0..1] (Core IG l.597-601 Optional). Once DataDownload inherits, the Universe row must be [0..1] with the Manifest narrowing in Profile selection. description, encodingFormat and checksum are duplicated (P101/P241, P102/P242, P103/P245).
  - h: DescriptorVariable has no rows at all (see R-008).
  - Rule R-DD-02 forbids on `cdi:InstanceVariable` RV properties (`hasIntendedDataType`, `unitOfMeasureKind`, `measures`, `externalDefinition`, `usesConcept`, `definition`, …) that the class has only through d.
- **Evidence:** script check of Specializes and of property overlaps between the pairs named in D17.
- **Suggested fix:** Add Specializes for a, d, f, g and h, plus a `cdi:ValueDomain` row (Abstract yes). Move shared features to the parent. Keep subclass rows only where they narrow (Source = refined). Resolve the widening on P173: loosen RV to 0..* and record the deviation from DDI-CDI, or narrow IV. If flattening was intended, amend D17 instead.

#### R-002 · critical · D30's range expansion contradicts D16
- **Location:** D16 "Your decision" and options; D30 "Your decision"; P2, P5, P7, P8 (`hasDataStructureComponent` → `cdi:DataStructureComponent`), P10 (`qualifies` → `cdi:DataStructureComponent`), P49 (`isStructuredBy` → `cdi:DataStructure`); Resolution texts of P10 and P49.
- **What is wrong:**
  - D16 decided D2, "without implicit substitution … An end typed by a class accepts exactly that class; alternatives are always explicit unions". Its option D1, "an end typed by a classifier with descendants gives anyOf over its concrete members", was rejected.
  - D30 then says "a range on the base class is expanded to its concrete subclasses (D16)". Both base classes are abstract (D30), so under D16 these six ends accept no valid instance, while under D30 they expand.
  - The three concrete structure classes and four of the six component classes are reachable only through this expansion: no Value type or union names them (script: unreferenced classes).
  - D16 (2) still names "DataStructure per D30" as a concrete parent usable as its own type.
  - D16 (1) says "only Universe classes count as descendants – profile classes … never widen a range". So inside cdifDataStructure the expansion would reach `cdi:LongDataStructure` and its siblings, not the profile classes, which defeats D49's self-contained profiles.
  - The workbook handles the analogous abstract `sf:Geometry` with an explicit union (`cdif:SimpleFeatureGeometry`, D50), so the same situation is modelled two different ways.
- **Suggested fix:** Either add explicit unions, as for sf (e.g. DataStructureKind = Dimensional/Long/Wide; DataStructureComponentKind = the six components), or amend D16 with a scoped exception for abstract classes. The exception must say whether expansion reaches profile classes, and D16 (2) must be corrected.

#### R-003 · critical · Union classes: package `unions` (D14) vs `cdif:` CURIEs
- **Location:** D14, D11, D42 (4), D48 (3); all 21 Kind = union rows in C/U use `cdif:`; D46 (2), D49 (2), D50 (3) texts; `docs/cdif/RepresentedOrInstanceVariable.rst`.
- **What is wrong:**
  - D14 says "Union classes are ordinary classes in the reserved unions package … membership of the package marks them". D11 places unions in "packages without a namespace", and D48 names the package `unions`.
  - Every union in the workbook is written `cdif:<Name>`. The Classes header says "Prefix must be in Namespaces", and D11 places a class by its prefix, which puts the unions in `cdif`.
  - D46, D49 and D50 write `cdif:DateOrDateTime`, `cdif:Distribution` / `cdifCore::Distribution` and `cdif:SimpleFeatureGeometry`.
  - The xmi:id is `unions.Distribution` in one reading and `cdif.Distribution` in the other (D42), and the D43 doc join key follows the same split: the one union doc sits in `docs/cdif/`.
  - Package membership is the only union marker (no stereotypes). Unions in `cdif` would be indistinguishable from context classes for every downstream generator.
- **Suggested fix:** Rename the 21 CURIEs to `unions:<Name>`, move their docs to `docs/unions/`, and correct D46/D49/D50. Alternatively, state that Kind = union overrides the prefix.

#### R-004 · critical · `common:Resource`: datatype in the workbook, class in D21/D47
- **Location:** C `common:Resource` (Kind datatype, Identity empty); P81, P104, P138, P139, P233, P234, P237, P244 (P231 dropped); U16, U26; D21; D47 (1)/(2).
- **What is wrong:** The two parts of D47 classify `common:Resource` differently:
  - D47 (2): "Class (incl. common:Resource and context classes) → Association … aggregation from Embedding".
  - D47 (1): "data type (common:LanguageTaggedValue, the *Information types) → ownedAttribute".
  - D21 calls it "a reserved class Common::Resource (… always aggregation none, {"@id"} only)".
  The workbook says Kind = datatype, yet gives every row Embedding = reference, which is association semantics. Following Kind, the generator writes ownedAttributes (D47-1); following D47-2, it writes associations. A Resource value *is* an @id, so Identity should be required, not empty.
- **Suggested fix:** Set Kind = class and Identity = required (aggregation none per D21), or amend D21/D47.

#### R-005 · critical · D46 R2 and `xsd:decimal`
- **Location:** D46 (1)/(3); README.md l.22; P226, P227, P238, P246, P271, P272; union `cdif:StringOrDecimal` (P86 `schema:version`); xlsx Unions Check formula.
- **What is wrong:**
  - D46 (3) reads: "the xsd types fix the lexical form; JSON-LD instances keep plain strings (no @type in the context, no value objects) … SHACL sh:or (sh:datatype xsd:X) (sh:datatype xsd:string + lexical pattern of xsd:X)". README.md agrees: "Instances carry them as plain JSON-LD strings (R2)". For xsd:decimal this means `"45.5"` written as a string.
  - The sources say number:
    - Discovery IG l.104-106, l.110-112, l.253-257: "Content: number"; Manifest IG l.97 "type: number"; Core IG l.494 "string or number".
    - Discovery JSON Schema l.396-404: `"type": "number"` with minimum/maximum.
    - Discovery SHACL l.269/l.274: `sh:or ( [ sh:datatype xsd:double ] [ sh:datatype xsd:integer ] )`.
  - In JSON-LD 1.1 a JSON number becomes `xsd:double` or `xsd:integer`, never `xsd:decimal` without context coercion, which R2 excludes. A number therefore fails both branches of the D46 SHACL template. A string, on the other hand, breaks every 1.1 instance and contradicts the IG (D01). No breaking change is listed.
  - The workbook's U8 check counts String, anyURI, date, dateTime, gYear, gYearMonth, language and patterns, but not decimal. It therefore assumes JSON numbers, while README.md treats all xsd types as plain strings. Under the README rule, `cdif:StringOrDecimal` (String + xsd:decimal) violates U8.
- **Suggested fix:** Amend D46: numeric xsd types are JSON numbers, and SHACL accepts `xsd:decimal`, `xsd:double` or `xsd:integer` (or coerce in the @context). Keep R2 for the lexical types (dates, anyURI, language), and restate U8 to match.

#### R-006 · critical · D39 "recommended"
- **Location:** D39 "Your decision" and "Options"; PS Requirement column.
- **What is wrong:**
  - The options define "B) drop; express each as a warning-severity rule". The decision reads "B. 'Recommended' is the Requirement value recommended in Profile selection, not a rule", which describes option A.
  - D39 says it "Covers creator, description, keywords, contactPoint, conformsTo, displayLabel, name, physicalDataType, propertyID, formats_InstanceVariable, …; the rows are set when the profiles are populated (D27)". All profiles are populated, yet 0 of 310 property rows use `recommended` (optional 237, required 72, conditional 1).
  - A redefinition carries only multiplicity [0..1]. Without stereotypes or tagged values, "recommended" has no representation in the normative XMI (D01). A SHACL generator working from the model (UCMIS) therefore cannot emit the `sh:severity sh:Warning` shapes that D39 requires.
- **Suggested fix:** Decide the carrier. One option is a generated warning rule in RuleInformation per recommended row; then the letter B is right and the text must change. Another is a dedicated information data type. Then set the rows.

### Major

#### R-007 · major · `cdif:Identifier`: DataType without identity vs class with @id references
- **Location:** D09 (2); C `cdif:Identifier` (Kind class, Identity optional); P11, P17, P21, P37 (Embedding reference), P182 (embedded); U14, U18 (embedded).
- **What is wrong:**
  - D09 says "Identifier stays a DataType in the cdif package (embedded, no @id: identity forbidden under D38)". The workbook has Kind = class, Identity = optional, and four rows with Embedding = reference.
  - The DS IG says "@id reference to a schema:Identifier" (l.220-223, l.300-303, l.336-339, l.482-485), but the DS JSON Schema uses an inline `$ref Identifier`. DS IG l.536 (union-type policy) allows "EITHER a plain string … OR a full schema:PropertyValue object".
  - None of these differences is recorded on P11/P17/P21/P37, which are marked decided for D29 only.
  - D44/D47 treat context classes as classes (association), which also contradicts D09.
- **Suggested fix:** Choose one. (a) DataType, Identity forbidden, rows embedded, with the IG correction recorded. (b) Class, with D09 amended. In both cases decide the plain-string alternative (IdentifierOrString per the DS IG policy) and record the IG/schema divergence.

#### R-008 · major · Data Structure IG content not entered
- **Location:** C `cdi:UnitType`, `cdi:DescriptorVariable` (no P rows); no class for DescriptorValueDomain; D11, D21.
- **Evidence:**
  - DS IG l.727-765 gives UnitType: `displayLabel` (array, may be language-tagged), `definition`, `externalDefinition`, `descriptiveText`. D21 itself says "cdif:Reference (externalDefinition on RepresentedVariable and UnitType)".
  - DS IG l.777-805 gives DescriptorVariable: `name` (Required ≥1) and `hasValuesFrom` (Required) → DescriptorValueDomain.
  - DS IG l.807-830 gives DescriptorValueDomain: `takesValuesFrom` (Required ≥1), whose entries hold `cdif:value` (string, required) and `cdif:isDefinedBy` (RepresentedVariable, inline or @id).
  - The DS JSON Schema (`VariableDescriptorComponent` → `isDefinedBy_DescriptorVariable`) requires `hasValuesFrom` and describes an "Ordered list of descriptor entries".
  - D11 lists DescriptorValueDomain as a `cdi:` class.
  - The workbook's Source IG for both classes is `cdifDataDescription`, but only the DS IG describes them.
- **Suggested fix:** Enter the rows, including a class for the descriptor entry (ordered), with Source IG `cdifDataStructure` and Maps to per D29. With R-001 h, DescriptorVariable still needs its own two required properties.

#### R-009 · major · Data types without attributes; Statistic referenced
- **Location:** C `common:LanguageTaggedValue`, `cdi:Statistic`; P196, P202; D25.
- **What is wrong:**
  - D25 says "LanguageTaggedValue is a DataType in Common (value : String, language : String, BCP 47)". The workbook has no attribute rows for it, although the Codelist IG (l.110-129) and the ConceptScheme IG (l.134-153) give @value and @language as Required.
  - `cdi:Statistic` (datatype, open, "Enter.") has no attributes either; DD IG l.247 names `computationBase` and `typeOfNumericValue`.
  - P202 gives it Embedding *either*, and DD IG l.277 says "In line Statistic instance or object reference". A DataType has no identity and cannot be referenced (D38, D47-1).
- **Suggested fix:** Add `value`/`language` rows, or state that the generator hard-codes them. Decide whether Statistic is a class (if references stay) or a datatype (embedded only, with an IG correction), then enter its attributes.

#### R-010 · major · D29/D41 mapping and converter input missing
- **Location:** `Maps to` is empty on P49, 158, 164, 166–168, 170–173, 180–182, 186–197, 200–203, 205, 210–217, 219–221, 223 (42 rows whose 1.1 key was `cdi:` in the DD/DS/Manifest schemas); D29, D41, D03.
- **What is wrong:**
  - D29/D41 say "the D29 mapping comes from the DDI-CDI IRI recorded per row" and promise "a converter for existing instances, generated from the workbook (prefix rename per key)".
  - Only 24 rows, all in Data Structure, have `Maps to`; every Data Description row is empty. Their Source definition is therefore empty, and neither the SSSOM set nor the SPARQL CONSTRUCT can be generated for them.
  - No column records the old 1.1 key (`cdi:has_PrimaryKey`, `cdi:isDescribedBy`, `cdif:isDefinedBy_Variable`, …). The converter's rename table exists only as Resolution prose on the DS rows.
- **Suggested fix:** Fill `Maps to` for the 42 rows. The DDI-CDI declaring class often differs from the CDIF class here (e.g. ValueMapping attributes on `cdif:PhysicalMapping`), so it cannot be derived from the name. Add a "1.1 key" input column, or generate the rename table from the 1.1 schemas.

#### R-011 · major · Co-typing of InstanceVariable
- **Location:** D18; D40; C `cdi:InstanceVariable` (Co-types `cdif:VariableMeasured`) and its Resolution; R-DD-09.
- **What is wrong:** The same co-typing is described three ways:
  - D18: optional co-typing "InstanceVariable_coType_PropertyValue", with "Always-both co-typing via D40 rdfType dependencies on the class itself".
  - D40: "Co-typed classes include themselves by a self-dependency (InstanceVariable_rdfType_InstanceVariable + InstanceVariable_rdfType_PropertyValue, D18)". By D18's own definition that is always-both co-typing, which contradicts D18 and R-DD-09 (both types only when composed).
  - The workbook uses a third variant: supplier `cdif:VariableMeasured`, a context class, i.e. `InstanceVariable_coType_VariableMeasured`.
- **Suggested fix:** Correct D40's example (use a real always-both case or none), and align D18's case list with the workbook's supplier, or change the workbook.

#### R-012 · major · Vocabulary prefix in dependency names
- **Location:** D40, D41 (2), D42 (1), D33, D09; C `cdif:Identifier` Resolution; README sheet "Naming (D41)".
- **What is wrong:**
  - D40 says "prefix added if a supplier name repeats across vocabularies".
  - D41, D42 and the README sheet use `Identifier_rdfType_SchemaPropertyValue`. PropertyValue repeats in no other vocabulary, so by D40 the name would be `Identifier_rdfType_PropertyValue`, which is how D09 and the Classes Resolution write it.
  - D33 writes `<X>_rdfType_EntryPoint`.
  - These names are xmi:ids (D42) and must be deterministic, and "repeats across vocabularies" is itself undefined: in the model, or in any vocabulary?
- **Suggested fix:** One rule, e.g. "the supplier is always written `<Prefix><Name>` when it lies outside the client's package". Update the D09, D33 and D40 examples and the Classes text.

#### R-013 · major · D44 known cases vs workbook and IG
- **Location:** D44 (2)/(5); C `cdif:CatalogRecord` (Type values `["schema:Dataset"]`, open), C `cdif:VariableMeasured`; P267.
- **What is wrong:**
  - (a) D44 lists "PropertyIdDefinedTerm (DefinedTerm at propertyID; identifier required per SHACL)". No such class exists; `VariableMeasured.propertyID` is `cdif:ConceptOrTermOrString` (P267).
  - (b) D44 lists "CatalogRecord (CreativeWork + additionalType dcat:CatalogRecord at subjectOf)". The sources say schema:Dataset instead: Core IG l.129 and l.928-931, DS IG l.581-584, the Core JSON Schema (subjectOf `@type` contains `schema:Dataset`) and the Core SHACL (l.77-88, `?this a schema:Dataset` at l.83). The workbook follows the IG and keeps the row open ("Which RDF type?"), so D44 answers an open question with a type that contradicts the source. (The Discovery, Data Description, Data Structure and Manifest IG *examples* do use CreativeWork.)
  - (c) `cdif:VariableMeasured` cites D44 but is not in D44's list.
- **Suggested fix:** Correct D44's list and decide the CatalogRecord row explicitly.

#### R-014 · major · `CatalogRecord.additionalType` as a plain string
- **Location:** P137 (Value type `xsd:anyURI`, Allowed values `dcat:CatalogRecord`, Vocabulary closed *no*, status from IG); D21; D46.
- **What is wrong:**
  - Under D46 R2, `xsd:anyURI` is a plain string, so the value becomes the literal "dcat:CatalogRecord". The sources require an IRI:
    - Core IG l.73-82: URI/CURIE-shaped values "MUST be serialized as an IRI reference — {"@id": "..."}", and l.96-100 marks `"schema:additionalType": ["dcat:CatalogRecord"]` as Incorrect.
    - Core JSON Schema l.1130-1140 requires `contains {"@id": "dcat:CatalogRecord"}`.
    - Core SHACL l.85 and l.130 identify record nodes by the IRI `dcat:CatalogRecord`, so a literal is not recognised as a record.
    - D21: "A plain URI primitive is not used for links".
  - No divergence is recorded. The IG field table (l.933-936, "string") contradicts the IG's own l.73.
  - No decision says what Allowed values with *closed = no* generates, so the 1.1 constraint "must contain dcat:CatalogRecord" has no carrier.
- **Suggested fix:** Type the property as a reference (`common:Resource`, or the union used on `Dataset.additionalType` plus a reference alternative), and express "contains dcat:CatalogRecord" as a rule ("has value").

#### R-015 · major · `cdif:Contributor` is unreachable
- **Location:** C `cdif:Contributor`; P93 (`Dataset.contributor` → `cdif:Agent`); P135–P136.
- **What is wrong:** No Value type or union alternative references `cdif:Contributor` (script: unreferenced class). The sources make Role a value of `Dataset.contributor`: Core IG l.531 ("Use contributor with the Role property"), l.893-897, and the Core JSON Schema l.777-812 (contributor anyOf … `{schema:Role}`). D09 decided the class. The catalogue already reports `schema:Role` as a domain extension.
- **Suggested fix:** Type `Dataset.contributor` as a union Agent | Contributor, or record a decision to drop the Role form.

#### R-016 · major · Object-reference alternatives dropped
- **Location:** P85 (`Dataset.sameAs` → `cdif:IdentifierOrString`); P224 (`dqv:isMeasurementOf` → `cdif:DefinedTermOrString`); D21.
- **What is wrong:** Neither union has a reference alternative (the DefinedTerm alternative is embedded only), and the divergence is unrecorded:
  - Core IG l.485-489: sameAs is "string, object reference, or PropertyValue"; the schema allows string, {@id} or Identifier. D21: "where literals or PropertyValue are also allowed (sameAs, D24) the end is typed by a union", meaning a union that includes Common::Resource.
  - Discovery IG l.82-85: isMeasurementOf is "string, object reference, or DefinedTerm"; the schema allows string, @id or DefinedTerm.
- **Suggested fix:** Add a `common:Resource` alternative (new unions), or use ConceptOrTermOrString for isMeasurementOf.

#### R-017 · major · Ordered not set where order is required
- **Location:** P92 (`schema:Dataset` creator), P57 (`skos:ConceptScheme` creator), P274 (`cdif:Key` isComposedOf): Ordered = no.
- **Evidence:**
  - D35 (Why): "Only use today: schema:creator in Core, in the inline form; Codelist and ConceptScheme IGs mention @list for creator". Core IG l.530-531: "Use the JSON-LD @list construct to preserve author order". Core JSON Schema l.749: creator is `{"@list": [...]}`. Codelist IG l.166 and ConceptScheme IG l.190: "Person, Organization, or @list".
  - P92's recorded divergence "Schema (cdifCore) has 0..1, the IG 0..*" is an artefact of the @list wrapper object, not a cardinality difference.
  - P274: D02 follow-up (1) requires the PrimaryKey form ({ordered}, @list), and DD IG l.69 says "an ordered set". The row's own Issue says so, yet Ordered = no.
- **Suggested fix:** Set Ordered = yes on P92, P57 and P274, and correct P92's Issue text.

#### R-018 · major · Data Description transcription errors
Each item gives the row, the source, and what is wrong. In several rows the recorded Issue misstates the IG ("the IG 0..1", "the IG only String").

| Row | Workbook | Source | Problem |
|---|---|---|---|
| P159 / PS223 `cdif:statistics` | 0..* / DD profile 0..1 | DD IG l.71-73 "each entry is a cdi:Statistics bundle…"; schema array | IG implies 0..*; Issue "IG 0..1"; profile narrowing wrong |
| P161 / PS226 `hasPhysicalMapping` | 0..* / DD 0..1 | l.83-85 "Each item is a cdifPhysicalMapping…"; schema array | same |
| P198 / PS269 `appliesTo` | 0..* / DD 0..1 | l.253-255 "the InstanceVariable(s)"; schema array | DD narrowing wrong |
| P202 `CategoryStatistics.statistic` | 0..1 | l.275-277 "Per-category Statistic value objects"; schema 1..* | plural → 0..* |
| P217 `isRequired` | Boolean 1..1 | l.356-358 "flag to indicate if value is required. type: boolean" (no cardinality); schema 0..1 | "required" in the description misread as cardinality |
| P165 `uses`, P166 `function`, P167 `platformType` | String | l.107-117 "type: string or cdifConceptOrTerm" (uses also references a RepresentedVariable); schema `$cdifConceptOrTermOrString` (uses: also RepresentedVariable) | should be ConceptOrTermOrString (+RV for uses); IG and schema agree |
| PS224 `variableMeasured` | DD required 1..1 | l.53 "must include descriptions of variables"; R-DD-01 "cardinality 1..*"; schema 1..* | max must be * |
| P184 `EnumerationDomain.references` | 0..1 | D07 "via cdif:references [1]"; DS IG l.897-901 Required; schema 1..1 | must be 1..1 |

- **Suggested fix:** Correct the values and the Issue texts, then record any remaining IG/schema differences.

#### R-019 · major · Codelist and Concept Scheme
- **Location:** PS88 (cdifCodelist `skos:Concept.prefLabel` Value type String); D25; P58, P61, P62, P66, P68, P69.
- **What is wrong:**
  - (a) D25's "Codelist narrows prefLabel to plain strings" follows the schema. The Codelist IG allows LanguageTaggedValue for both the scheme (l.68-72) and the concepts (l.249-253). Under D01 that needs a recorded reason, and there is none. Moreover, the workbook narrows only `skos:Concept`, while the 1.1 Codelist schema is string-only for *both* prefLabels.
  - (b) Concept `notation` and `definition`. The Codelist IG field table says definition Required (l.197-201) and notation Optional (l.255-259). That contradicts Codelist IG l.8 and l.316 (notation for all concepts), DS IG l.915 and l.935-945 (notation Required, definition Optional), and the Codelist schema (`CdifCodelistConcept` requires @id, inScheme, prefLabel, notation). The workbook follows the field table and records none of this.
  - (c) The `Schema text (as found)` for `cdifCodelist` on P61, P62, P66, P68 and P69 does not match `CDIFCodelistProfileStructuredSchema.json`. The actual schema has inScheme as a required array, definition and prefLabel as type `string` only, notation required, and no `skos:note` on concepts. The texts repeat the Concept Scheme schema.
  - (d) ConceptScheme `definition`: ConceptScheme IG l.43-49 lists `skos:definition` among the required elements, the field table l.193-197 says Optional, and the schema requires it. P58 records only the schema difference.
- **Suggested fix:** Decide prefLabel narrowing per class, with a reason, or drop it. Record and decide the IG conflicts. Re-extract the Codelist schema texts.

#### R-020 · major · Rule coverage: Codelist licence rule; R-CS-04
- **Location:** R-CS-01, R-CS-04; Profiles `cdifCodelist` (Depends on empty); D22 (Why), D25.
- **What is wrong:**
  - R-CS-01 says "(Codelist inherits it)", but cdifCodelist depends on nothing, so the Codelist profile has no license-or-conditionsOfAccess rule. The Codelist IG (l.92-104) and the 1.1 schema (`anyOf required license | conditionsOfAccess`) require one, and D22 lists it for Codelist.
  - R-CS-04 (prefLabel unique per language) applies to `skos:Concept` only, although the IGs state the same constraint for the scheme (Codelist l.72, ConceptScheme l.96).
  - R-CS-04's severity is *warning*. The 1.1 shape `prefLabelUniqueLangShape` (`dataDescriptionRules.shacl` l.663-667, `dataStructureRules.shacl` l.666-670) has no `sh:severity`, which means Violation, and the IGs say "enforced by SHACL sh:uniqueLang". This difference is unrecorded.
- **Suggested fix:** Add Codelist rules, or make Codelist depend on cdifConceptScheme if that is intended. Extend R-CS-04 to `skos:ConceptScheme` and record the severity choice.

#### R-021 · major · R-CORE-10
- **Location:** Rules R-CORE-10.
- **What is wrong:**
  - The severity is *warning*, but Core IG l.82 says "Both fire at sh:Violation severity … documents that fail either shape are not conformant".
  - It applies to `schema:Dataset`, but `schema:propertyID` is not a Dataset property (it sits on `cdif:Identifier` P46 and `cdif:VariableMeasured` P267). The IG targets the objects of these properties wherever they occur (l.79-80).
  - The Then expression "every value of schema:propertyID, schema:additionalType where (it is a string) does not match pattern …" uses "it is a string", "does not match pattern" and a two-path list. None of these is in the D22 grammar (README sheet, "Extended by D22"). The workbook Rules check does not parse expressions.
- **Suggested fix:** Set severity to violation or record the divergence. Split the rule per property and owning class, or add a "targets objects of P" form. Rewrite the expression with grammar constructs.

#### R-022 · major · R-DD-02
- **Location:** R-DD-02 (status agreed); D03; C `cdi:InstanceVariable` Resolution.
- **What is wrong:** The rule triggers on `cdif:isDefinedByRepresentedVariable`, the schema's property. The DD IG (l.109) instead uses `cdif:uses` to reference the RepresentedVariable whose properties "are then NOT duplicated". IG and schema disagree, yet the status is "agreed". InstanceVariable has no `isDefinedByRepresentedVariable` row, although D03 says "the same key is used for InstanceVariable -> RepresentedVariable in Data Description". Seven of the nine forbidden properties exist on InstanceVariable only through the missing D17-d generalization (R-001).
- **Suggested fix:** Decide the InstanceVariable → RepresentedVariable link property (add the row and its Maps to), then set the rule's status accordingly.

#### R-023 · major · Profile composition (D12 (6))
- **Location:** D12 (6); Profiles Depends on; PS224 (DD variableMeasured), PS366 (Discovery variableMeasured).
- **What is wrong:**
  - (a) D12 defines "own rows override" but not the order among several depended-on profiles. cdifDataStructure depends on cdifDiscovery (variableMeasured 0..*, Universe union) and cdifDataDescription (1..1, `cdi:InstanceVariable`) and has no overriding row. This is the only composition conflict the script found, and D12 names it itself.
  - (b) Discovery's row has no Value type, so Discovery alone accepts bare `cdi:InstanceVariable` items, although the Classes Issue says "each profile narrows to one".
  - (c) Manifest's Depends on is empty. Manifest IG l.39 says "The base schema:distribution anyOf [DataDownload, WebAPI] contributed by cdifCore is preserved — this BB only adds property constraints", and `docs/cdifManifest/Dataset.rst` repeats it. Manifest is a delta on Core, like Discovery and DD, which do depend on cdifCore.
- **Suggested fix:** Define precedence, e.g. "conflicts must be overridden, otherwise the generator reports an error". Add the DS override row (InstanceVariable with the co-type per R-DD-09) and Discovery's narrowing. Set Manifest to depend on cdifCore, or record why not.

#### R-024 · major · 27 class properties do not conform to their catalogue entry
- **Location:** P48, 71, 73, 74, 107, 108, 109, 114, 118, 120, 125, 134, 137, 145, 150, 151, 155, 158, 171, 184, 246, 259, 260, 267, 273, 274, 275 vs CAT.
- **What is wrong:**
  - D15: "Class properties only narrow their catalogue entry (type conforms …); the generator checks this and reports an error".
  - Most of the affected catalogue rows are open. Catalogue `schema:email` is not: it is *from IG*, with Widest type String, while P134 uses `patterns:Email`.
  - Structural blockers:
    - (a) No decision says whether pattern types or xsd types conform to String / xsd:anyURI (`HttpUrl` vs `anyURI` on four rows; `Email` vs String).
    - (b) `schema:identifier` needs the widest union {Identifier, String, xsd:anyURI}, which U8 forbids (String together with another string-typed alternative).
    - (c) The `schema:target` widest type is ActionEntryPoint, although D33 decided two classes.
    - (d) "Conforms" between a member type and a union (String vs LangStringOrString), or between two different unions (IdentifierOrURI vs IdentifierOrString), is undefined.
  - Catalogue notes on CAT30, CAT31 and CAT55 still list pre-D46 types ("URI", "Decimal").
- **Suggested fix:** Define conformance, including PrimitiveType generalizations (e.g. HttpUrl → anyURI, Email → String). Define how the catalogue handles U8-conflicting widest types. Then close the 27 rows.

#### R-025 · major · U8 stated differently in D20 and D46
- **Location:** D20; D46 (4); README.md l.22.
- **What is wrong:**
  - D20 (binding text): "Distinguishability rule U8: at most one string-typed alternative per union."
  - D46 (4): "U8 holds as written ('unless a format distinguishes them') … at most one String, and String never together with another string-typed alternative." The quoted clause is not in D20.
  - U1–U11 are defined only in "the requirements document", which is not among the inputs.
  - Under D20's wording, `cdif:DateOrDateTime` (four string-typed alternatives) and `cdif:TemporalCoverageValue` (nested DateOrDateTime plus `patterns:Iso8601Interval`) violate U8 (script check under both readings).
- **Suggested fix:** Amend D20 to the D46 wording, and put U1–U11 into the decision sheet or the README.

#### R-026 · major · `schema:Action` @type alternatives not modelled
- **Location:** C `schema:Action` (Type values `["schema:Action"]`, Type match *contains*, status from IG).
- **What is wrong:** Core IG l.433-437: "any of these schema.org actions will validate: {Action, AssessAction, …, UpdateAction}" (13 types). The Core SHACL target (l.54-66) and the Core JSON Schema (potentialAction items) accept all 13. "contains schema:Action" rejects a node typed only `schema:SearchAction`. D50 rejected a "one of" Type match for sf, and no decision covers Action. This is an unrecorded breaking change.
- **Suggested fix:** Decide, e.g. Universe subclasses plus a union for potentialAction, or a "one of" Type match, and record the decision.

#### R-027 · major · Place `geo` / `hasGeometry` cardinality has no source
- **Location:** P262, P263 (0..*), their Issue texts.
- **What is wrong:** The Issue says "not in the IG field tables; from the JSON Schema. Schema (cdifDiscovery) has 0..1, the IG 0..*". There is no IG table, and the Discovery JSON Schema has single objects for both (spatialCoverage items). The 0..* comes from neither source.
- **Suggested fix:** Use 0..1 (schema), or record a decision for 0..*. Correct the Issue text.

#### R-028 · major · PackageInformation sources; profileRoot format
- **Location:** D48 (4), D12 (1); Namespaces and Profiles columns.
- **What is wrong:**
  - D48 lists `acronym`, `documentationUri`, `fieldLevelDocumentationUri` and `subtitle`, but no column holds them; D48's "Sources" names only Namespaces Title and Profiles Title / Profile root.
  - Whether the container packages CDIFModels, CDIFUniverse and CDIFProfiles get a PackageInformation is unspecified.
  - D12 gives the example `profileRoot : String = 'Dataset'`, while Profiles holds CURIEs (`schema:Dataset`, `skos:ConceptScheme`).
- **Suggested fix:** Add the columns or state constant/empty values, decide the container packages, and fix the profileRoot format (e.g. the profile-class qualified name `cdifCore::Dataset`).

#### R-029 · major · D40 type anchors have no rows
- **Location:** Type values of C `cdif:Identifier` and `cdif:VariableMeasured` (→ `schema:PropertyValue`), `cdif:Contributor` (→ `schema:Role`), `cdif:LinkEntryPoint` and `cdif:ActionEntryPoint` (→ `schema:EntryPoint`).
- **What is wrong:** D40 needs supplier classes ("Supplier classes in the vocabulary packages without own features are type anchors"). `schema:PropertyValue`, `schema:Role` and `schema:EntryPoint` are not in Classes; only `schema:Dataset` and `schema:CreativeWork` exist as rows. The generator therefore has no row for package, Abstract, docs or Source definition.
- **Suggested fix:** Add the three rows (Kind class, no properties), or state that the generator synthesizes anchors from Type values.

#### R-030 · major · Alternative profile roots not representable
- **Location:** Profiles Profile root (one per profile); D12 (Why); D30.
- **What is wrong:** D12 notes "Profiles also have alternative roots (a stand-alone DataStructure; ConceptScheme roots)". The 1.1 DS JSON Schema accepts a stand-alone structure document: at the top level, `if` @type ∈ {DataStructure, Dimensional, Long, Wide} `then` structure, `else` Dataset. D30 drops only the bare `cdi:DataStructure` type. Dropping the stand-alone root is a further breaking change that no decision explains.
- **Suggested fix:** Allow several roots per profile (multi-valued profileRoot), or record the drop.

#### R-031 · major · Numeric range facets have no home
- **Location:** P226, P227 (latitude/longitude), P207 (index); no column, no decision.
- **What is wrong:** The sources carry bounds that the workbook cannot hold: Discovery IG l.106 (−90…90) and l.112 (−180…180); DD IG l.315-316 "minimum: 0"; Discovery JSON Schema minimum/maximum (l.396-404); SHACL `sh:minValue`/`sh:maxValue` (l.266-273). The workbook and the decisions have no facet mechanism, so these 1.1 constraints are lost, and D28 will report them as unexplained differences.
- **Suggested fix:** Add min/max columns and a model carrier (e.g. a range rule in RuleInformation), or record the drop.

#### R-032 · major · SKOS scalar-or-array convention not captured
- **Location:** JSON shape (P50–P69); Profile selection (no shape column).
- **What is wrong:** Codelist IG l.293-310 and ConceptScheme IG l.321-338 allow single values or arrays for repeatable SKOS properties ("Unlike other CDIF profiles…"). In the workbook, JSON shape equals "scalar if Max = 1, else array" in all 274 rows; `scalar-or-array` is never used and cannot vary per profile. Generated schemas would require arrays where the IGs accept single values; the 1.1 Codelist schema even has a scalar prefLabel. No decision covers JSON shape, and it has no XMI carrier.
- **Suggested fix:** Decide (`scalar-or-array` on the SKOS rows, or a per-profile column plus carrier) and record the divergence.

#### R-033 · major · D23 enumerations not applied (`httpMethod`)
- **Location:** D23 (option A list); P249 (`schema:httpMethod` String, Resolution "D33.").
- **What is wrong:** D23 decided "A, UML Enumerations", and option A lists "csvw trim/textDirection/tableDirection/lineTerminators, httpMethod, XSD type names, classificationLevel". The 1.1 Core schema has an enum (GET, PUT, POST, PATCH, DELETE, COPY, HEAD, OPTIONS, PROPFIND). The workbook types httpMethod as String and records no divergence. The csvw enumerations that D23 keeps are absent too; that is understandable while D32 is parked, but csvw becomes an empty package.
- **Suggested fix:** Add an enumeration (e.g. `cdif:HttpMethod`) or record a decision to drop it.

#### R-034 · major · Docs carry text that decisions overrule
- **Location:** `docs/cdi/DimensionGroup.rst` l.9; `docs/cdi/SentinelValueDomain.rst` l.9; `docs/schema/Dataset.rst` l.9 and l.22.
- **What is wrong:** Several bootstrapped texts contradict decisions:
  - D06 (1): "the IG's year/month/day sentence goes". DimensionGroup.rst still says "share a notional axis (e.g., a time group containing year/month/day)".
  - SentinelValueDomain.rst: "@type values cdif:SentinelValueDomain and cdif:SubstantiveValueDomain", against D11 (`cdi:`).
  - Dataset.rst, hasPrimaryKey note: "Each variable's position in the key has a cdif:value integer", against D02 follow-up (1).
  - Dataset.rst's Definition is Core profile text ("This profile applies to …"), which D43 (8) assigns to `docs/cdifCore/`.
  D43 (6) drops only the ".. bootstrap:" comment; the text itself becomes the ownedComment. `check_docs` checks structure only.
- **Suggested fix:** Edit these files, and review the bootstrap text against each class's Decision refs.

#### R-035 · major · Open rows without a question; decided rows still open
- **Location:** Properties (140 open), Classes (10), Profile selection (10), Profiles (2), U45.
- **What is wrong:**
  - 73 of the 140 open Properties rows state no question:
    - 56 carry only "The IG gives no Cardinality/Content fields here; … Review against the JSON Schema." with no divergence, e.g. P176, P183, P187, where IG and schema agree.
    - 7 say "not in the IG field tables; from the JSON Schema" (P254–P257, P259–P261).
    - 10 VariableMeasured rows say "From the Core IG table / JSON Schema" (P264–P273).
  - Classes `schema:Place`, `cdif:VariableMeasured`, `cdi:Statistic` ("Enter.") and `schema:CreativeWork` have no question.
  - 9 of the 10 open PS rows have no note.
  - The Profiles rows cdifCodelist and cdifConceptScheme are open with no question, because the sheet has no notes column. The 1.1 ConceptScheme schema l.232 gives `https://w3id.org/cdif/conceptscheme/1.1`.
  - Open although decided:
    - P142: D46 decided `xsd:date`, yet the Issue still asks "Decide."
    - P150 and P155: decided by D33.
    - U45: `time:Instant` "Keep?", although D46 (2) includes it.
- **Suggested fix:** Set rows without divergence to *from IG* or *agreed*. State the question on the rest, and set decided rows to *decided* with their D-ref.

### Minor

#### R-036 · minor · Decision letters contradict decision text
D03 "B": the key `cdif:isDefinedBy_RepresentedVariable` is option A's, and the range is a union (option C's construct); option B's key `cdif:isDefinedBy_Variable` is explicitly converted away. D33 "B": the text implements option A (two classes). D39: see R-006. D31 "(3) cdi: = … (B)" refers to no option, since A/B concern `cdif:` only. **Fix:** correct the letters.

#### R-037 · minor · Dangling cross-references
D08, D12, D16, D18 and D27 ("Recommended") say "(see E9)", "(see E13)", "(see E17)", "(see E19)", "(see E28)". No E-rows exist; the numbers correspond to D08/D12/D16/D18/D27 shifted by one. **Fix:** replace them with the D-IDs or delete them.

#### R-038 · minor · Older decision texts not carried along
- D10: "for properties still open (CDIF's short cdi: names, D29)" — settled by D15, D29 and D41.
- D11: "unions, patterns, Common and XSD types in packages without a namespace" — xsd has a namespace (D31; D46 "datatype IRI = xsd prefix + name").
- D16 (2): "DataStructure per D30" as a concrete parent — see R-002.
- D21: "source → the variable class" — P168 `cdif:source` is ResourceOrString per DD IG l.121.
- D22 (4): "39 rules (… Discovery 4 …)" — 46 since D50 (Discovery 11).
- D24: "schema:url on Identifier … corrected to URI" — the workbook uses `patterns:HttpUrl` (P48). P48's Resolution still says URI while its Issue says HttpUrl.
- D29 amendment: "(workbook: Source definition)" — the input column is `Maps to`; Source definition is computed from it.
- D36: "e.g. cdif::patterns" — the package is `patterns` under CDIFUniverse (D48).
- D39: "formats_InstanceVariable" — `formatsInstanceVariable` after D41.
- D01 lists D07-B among choices that "become IG corrections that need a reason"; D07 says "no IG correction under D01".

#### R-039 · minor · Source IG (D45) inaccurate
- `cdi:UnitType`, `cdi:DescriptorVariable`: say cdifDataDescription; only the DS IG describes them (l.727, l.777).
- `cdif:ConceptOrTerm`, `cdif:ConceptOrTermOrString`: say cdifCore; the Core IG never mentions cdifConceptOrTerm (it is described in DD l.301 and DS l.767).
- `common:LanguageTaggedValue`, `cdif:LangStringOrString`: say cdifCore; only Codelist l.110 and ConceptScheme l.134 describe it.
- `cdif:VariableMeasured`: says cdifDiscovery; it is described in Core IG l.182-335, and the Discovery IG never mentions variableMeasured.
- `schema:CreativeWork` (cdifManifest) and `cdi:TabularTextDataSet` (cdifDataDescription): their own Issue text, and D32, say no IG describes them.
- A second IG is missing on the value domains, EnumerationDomain and ValueAndConceptDescription (DS), DataDownload (DS), DefinedTerm (Discovery, DS) and PropertyValueSpecification (Discovery). The Properties rows for DefinedTerm and PropertyValueSpecification list cdifDiscovery; the class rows do not.

#### R-040 · minor · Workbook README sheet, header comments and notes stale
- README sheet:
  - "Prefilled with the Data Structure profile…" — all profiles are entered now.
  - "Prose and examples stay in the Markdown implementation guides" — contradicts D43 (12).
  - "Description (CDIF's definition)" — the section is called Definition after D43.
- Header comments:
  - Classes Kind: "class, union … or enumeration" (omits datatype).
  - Properties Basis: "becomes a dependency in the model" — no such dependency kind exists in D41 (2), and D15 says EA drops property-level dependencies.
  - Properties Range check: superseded by the catalogue Range extension (D24); all 274 rows are "n/a".
  - Profile selection Value type: the comment's rule excludes the single-alternative narrowing that D14 allows (PS88 "String").
- C `common:LanguageTaggedValue` Basis `rdf:langString`: prefix `rdf` is not in Namespaces ("Prefix must be in Namespaces").
- CAT30, CAT31, CAT55 notes list pre-D46 types.

#### R-041 · minor · Divergence notes that misstate the sources
- P233, P234: "the IG a common:Resource"; Discovery IG l.212-222 says "string or DefinedTerm".
- P235, P236: no Issue, although the IG says `time:TimePosition` (only the D05 Resolution mentions it).
- P224: the IG heading "dqv:ismeasurementOf" (l.82) needs an IG correction, which is not recorded.
- P225: the schema adds `number` to dqv:value; not recorded.
- C `schema:DataDownload`: "the IG does not list schema:contentSize"; DD IG l.85 tells users to use `schema:contentSize`.
- P76 (distribution 0..1): the open question should cite Core IG l.549 ("multiple distributions from different providers"), which supports 0..*.
- P141 maintainer: IG l.956-960 and the schema allow Person or Organization inline only, but the `cdif:Agent` alternatives are *either*, and Profile selection cannot narrow embedding.

### Notes

#### R-042 · note · Deviations from non-schema.org vocabularies are unchecked
D24's comparison covers schema.org only. The pinned files show:
- SPDX 2.3: `spdx:algorithm` is an `owl:ObjectProperty` but is typed String here; `spdx:checksumValue` has range `xsd:hexBinary`; `spdx:checksum` is used on DataDownload and MediaObject.
- DQV: `dqv:value` is a DatatypeProperty, yet a DefinedTerm is allowed; `dqv:isMeasurementOf` has range `dqv:Metric`, yet strings are allowed.
- GeoSPARQL: `geosparql:hasGeometry` has domain `geo:Feature` and is used on `schema:Place`.
Consider a rationale column, or the D04/D29 policy ("CDIF-modified properties go in cdif:").

#### R-043 · note · Reference-only ends to targets with optional identity
P20, P27–P29, P171, P197–P198, P203, P205–P206, P218 and P274 allow references only, so the target must carry an @id, but the target classes have Identity *optional*. The D04 follow-up ("@id of a PrimaryKey referenced from another dataset … settle with D38") is still open in P29's Resolution, although the row is decided. Consider Identity = required for PrimaryKey, or a rule.

#### R-044 · note · Empty Concept Scheme SHACL
`sources/shacl/conceptSchemeRules.shacl` is 1 byte, while ConceptScheme IG l.62 describes its shapes. The D28 baseline for Concept Scheme SHACL is therefore empty.

#### R-045 · note · Docs and Source definition coverage
50 model elements have no docs file: 21 unions, 3 enumerations, the sf classes, `cdi:UnitType`, `cdi:DescriptorVariable`, `cdi:SubstantiveValueDomain`, `cdif:ActionEntryPoint`, `cdif:VariableMeasured`, `cdif:Key`, `time:Instant`, `time:TimePosition`, `dqv:QualityMeasurement`, `schema:Place` and others. D43 treats these as warnings, so their ownedComments will be empty. Source definition is empty for `cdi:CategoryRelationCode`, although DDI-CDI defines it.

---

## 4. Generator open questions

For each XMI element that a generator implementing D27/D42/D46–D50 must write: where no decision or column gives the answer, or where two readings are possible.

**A. Model and packages**
- GQ-01: Do the container packages (CDIFModels, CDIFUniverse, CDIFProfiles) get a PackageInformation (D48 says "per package")?
- GQ-02: Write `Package::URI` as well, or never? (D10: it is lost on EA import.)
- GQ-03: Empty packages (`dcat`: no class or property; `csvw`: empty until D32): generate them with PackageInformation only, or skip them?
- GQ-04: Composition is resolved in the workbook (D12 (6)), so no dependency between profile packages records it. Is that intended, and where is composition documented for readers?

**B. Information data types (PackageInformation, RuleInformation, KeyInformation, PatternInformation)**
- GQ-05: Attribute types: String or `xsd:anyURI` for `*Uri`; Integer or String for `majorVersion`/`minorVersion`. Multiplicity, `isReadOnly` (kept by EA in the D12 test), and LiteralString defaults.
- GQ-06: Sources for `acronym`, `documentationUri`, `fieldLevelDocumentationUri`, `subtitle`, and the profileRoot format (R-028).
- GQ-07: RuleInformation default value, "the rule in one fixed line (profile, applies-to, kind, severity, expression)". The field order, separators and quoting are undefined, as is how If, Then and "Properties (group kinds)" are combined. Generators must parse it back, so the RuleText syntax must be specified.
- GQ-08: Rules and composition: does a composed profile (e.g. DS = Core + Discovery + DD) get copies of the depended-on profiles' rules, as it gets their selection rows? Rules with an empty Profile: do they go to the package of the Applies-to class?
- GQ-09: Conformance rules generated from `Profiles: conformsTo` (D22 (4)) for skos:ConceptScheme roots: `skos:ConceptScheme` has no `schema:subjectOf` property in the workbook, although the 1.1 schemas use one.
- GQ-10: Names: PatternInformation attribute names (D36 maps `ORCID` to `orcid`; for `Iso8601Interval` and `HttpUrl`?). Rule attribute names: does "rule + ID without hyphens" also drop the leading `R-`? The examples (`ruleDS06`) imply it does.
- GQ-11: The property IRI of a property with a serialized key: D15 says "prefix + name" (`schema:queryInput`); D41/D42 (3) say the KeyInformation key; the 1.1 SHACL uses `schema:query-input`.

**C. Classes**
- GQ-12: Type anchors (R-029): synthesize them from Type values? If so, their package, Abstract flag and comment.
- GQ-13: Type values equal to the class's own CURIE produce no rdfType dependency (implied by D40, not stated). For a multi-valued list without the class itself, is there no self-dependency?
- GQ-14: Type match (contains/exact) has no UML carrier: drop the column, or define a convention.
- GQ-15: Abstract classes: generate the D30 rule "reject a node typed only with the base class" from Abstract = yes (also for `sf:Geometry`)? In which package?
- GQ-16: The `id` attribute (D38):
  - its type after D46 (`xsd:anyURI`?);
  - placement in hierarchies (inherited, or redeclared with `redefinedProperty` when Identity differs from the parent);
  - the JSON key `@id` (KeyInformation?);
  - `common:Resource` (R-004).
- GQ-17: Catalogue classes:
  - Abstract?
  - How do downstream generators recognize them? No marker exists except the `<Prefix>Properties` name.
  - Do class-typed entries become associations (D47), e.g. `SchemaProperties_subjectOf_CatalogRecord`?
- GQ-18: Union classes: Abstract (never instantiated, transparent)?
- GQ-19: The Classes "Basis" column "becomes a dependency": which kind and name? It is not in the D41 (2) list.

**D. PrimitiveTypes, data types, enumerations**
- GQ-20: The xsd, geosparql and common PrimitiveTypes (anyURI … language, wktLiteral, Regex, RuleText) are in no CSV; the Lists sheet is built by `wb_build.py`. Their source, and their docs (D51's xsd paraphrases)?
- GQ-21: Do pattern types and xsd types have Generalizations (HttpUrl → anyURI, Email → String)? D15 conformance and D12 type conformance need this (R-024).
- GQ-22: Attributes of `common:LanguageTaggedValue` and `common:Resource`: rows, or hard-coded (R-009)?
- GQ-23: EnumerationLiteral specification for Value (D23): a LiteralString? The xmi:id suffix (".specification") is missing from the D42 (1) suffix list.

**E. Attributes, associations, ends**
- GQ-24: Universe rows with Source = *refined* (P5, P7, P8): emit `redefinedProperty` in the Universe? D12, D47 and D49 cover profiles only. These rows have the same type and multiplicity as the parent; without a redefinition, an owned and an inherited member share a name (members_distinguishable).
- GQ-25: Default value on an end typed by a class (`hasTRS` → Resource, P237): LiteralString or InstanceValue? Does UML2 validation accept the type mismatch?
- GQ-26: `isUnique` on ordered @list ends (UML default true): intended?
- GQ-27: Redefining ends in profiles: are aggregation and `isOrdered` copied from the Universe (Profile selection has no Embedding or Ordered column)? Can a profile narrow embedding (e.g. maintainer, R-041)?
- GQ-28: Association naming and ownership for union alternatives (`unions.Distribution_dataDownload_DataDownload`) and catalogue entries: confirm.

**F. Profile packages and redefinitions**
- GQ-29: Abstract Universe parents selected in a profile (`cdi:DataStructure`, `cdi:DataStructureComponent`, `sf:Geometry`). With flat D12 (each profile class specializes only its Universe class), redefinitions on cdifDataStructure's DataStructure never reach cdifDataStructure's LongDataStructure and its siblings. Copy base-class rows into each concrete profile class, or allow profile-internal generalization?
- GQ-30: D30 expansion vs D16 (1) inside profiles: to Universe subclasses or to profile classes (R-002)?
- GQ-31: Precedence among several Depends on (R-023).
- GQ-32: Does a class row without property rows (e.g. `sf:Point` in Discovery) count as "selection rows for that class" (D49 (1)/(2): profile class created, union alternative retyped)?
- GQ-33: ownedComment of profile classes: the Universe Definition and Source definition merged with the profile notes (D43 (8)), or the notes only?

**G. Named dependencies**
- GQ-34: Vocabulary-prefix rule (R-012).
- GQ-35: coType supplier: the context class (workbook) or the RDF class (D18) (R-011)?
- GQ-36: `valuesFrom` (D37):
  - D37 says "A Dependency from the property", but EA drops property-level dependencies (D15 test).
  - The Vocabulary closed comment uses the class-level `<Class>_valuesFrom_<Scheme>`, which cannot say which property is meant.
  - The supplier, a concept scheme, is not a model element.
  It is unused today but undefined.

**H. Information with no XMI carrier (no stereotypes, no tagged values)**
- GQ-37: The following have no carrier: recommended (R-006); JSON shape scalar-or-array (R-032); Type match (GQ-14); fixed or contained values (R-014); @type alternatives (R-026); numeric facets (R-031); the free-text "Pattern / format" column ("MIME type", P102, P148); the Profile selection Condition. For each, choose a rule in RuleInformation, a new information type, or dropping it. Anything left out cannot be normative under D01.
- GQ-38: The union rules U1–U11 (D14, D28 generator checks) are defined in "the requirements document", which is not among the inputs. Only U4, U5, U7 and U8 can be inferred from the decisions and workbook comments.

---

## 5. Spot-check log

74 entries: 25 Core, 10 Discovery, 15 Data Description, 12 Data Structure, 6 Codelist/ConceptScheme, 6 Manifest. Result: **OK** = matches the source (or a decided deviation is recorded); **ERROR** = transcription or note wrong (→ finding); **NOTE** = acceptable, with a remark.

| # | Row | Class · property | Workbook | Source checked | Result |
|---|---|---|---|---|---|
| 1 | P70 | Dataset · name | String 1..1 | Core IG l.377-381; schema 1..1 | OK |
| 2 | P71 | Dataset · identifier | IdentifierOrURI 1..1 | Core IG l.383-387 | OK |
| 3 | P72 | Dataset · dateModified | DateOrDateTime 1..1 | Core IG l.389-393 | OK (D46) |
| 4 | P74 | Dataset · license | LabeledLinkOrString 0..1 | Core IG l.403-407 (not repeatable); schema array | OK, divergence recorded |
| 5 | P76 | Dataset · distribution | Distribution 0..1 | Core IG l.417-421; l.549; schema array | NOTE R-041 |
| 6 | P77 | Dataset · subjectOf | CatalogRecord 1..1 embedded | Core IG l.423-427 | OK |
| 7 | P85 | Dataset · sameAs | IdentifierOrString 0..* | Core IG l.485-489; schema; D21 | ERROR R-016 |
| 8 | P86 | Dataset · version | StringOrDecimal 0..1 | Core IG l.491-495 | OK; see R-005 |
| 9 | P92 | Dataset · creator | Agent 0..*, not ordered | Core IG l.527-531; schema l.749 | ERROR R-017 |
| 10 | P93 | Dataset · contributor | Agent 0..* | Core IG l.531, l.533-537, l.893-897; schema l.777-812 | ERROR R-015 |
| 11 | P99 | DataDownload · contentUrl | xsd:anyURI 1..1 | Core IG l.591-595 | OK |
| 12 | P102 | DataDownload · encodingFormat | String 0..* | Core IG l.609-613 | OK |
| 13 | P107 | DataCatalog · url | HttpUrl 0..1 | Core IG l.656-660 (string.url) | OK |
| 14 | P126 | PropertyValueSpecification · valueName | String 1..1 | Core IG l.818-822; Disc. IG l.147-151 | OK |
| 15 | P131 | WebAPI · termsOfService | LabeledLinkOrString 1..* | Core IG l.854-858 | OK (schema 1..1 recorded) |
| 16 | P134 | ContactPoint · email | patterns:Email 1..1 | Core IG l.887-891 | OK; catalogue R-024 |
| 17 | P136 | Contributor · contributor | Agent 1..1 | Core IG l.911-914 | OK (D09) |
| 18 | P137 | CatalogRecord · additionalType | xsd:anyURI 1..* | Core IG l.73-101, l.933-936; schema l.1138; SHACL l.85 | ERROR R-014 |
| 19 | P141 | CatalogRecord · maintainer | Agent 0..1 | Core IG l.956-960 | NOTE R-041 |
| 20 | P142 | CatalogRecord · sdDatePublished | xsd:date 0..1, open | Core IG l.962-966; D46 | OK; status R-035 |
| 21 | P150 | LinkEntryPoint · url | HttpUrl 1..1, open | Core IG l.1029-1033; D33 | OK; status R-035 |
| 22 | P151 | LabeledLink · url | HttpUrl 1..1 | Core IG l.1044-1048 | OK (decided 2 Dec) |
| 23 | P46 | Identifier · propertyID | String 0..1, open | Core IG l.1106-1110, l.257-261; DS IG l.543-547 | OK, question clear |
| 24 | P48 | Identifier · url | HttpUrl 0..1 | Core IG l.1100-1104; DS IG l.555-559 | OK; Resolution stale R-038 |
| 25 | C | Action · @type | contains schema:Action | Core IG l.433-437; SHACL l.54-66 | ERROR R-026 |
| 26 | P224 | QualityMeasurement · isMeasurementOf | DefinedTermOrString 1..1 | Disc. IG l.82-85; schema | ERROR R-016, R-041 |
| 27 | P225 | QualityMeasurement · value | DefinedTermOrString 1..1 | Disc. IG l.87-90 | OK; schema "number" unrecorded (R-041) |
| 28 | P226 | GeoCoordinates · latitude | xsd:decimal 1..1 | Disc. IG l.102-106; schema l.396-399; SHACL l.264-270 | cardinality OK; R-005, R-031 |
| 29 | P228 | GeoShape · box | String 0..1 | Disc. IG l.125-129; R-DISC-02 | OK |
| 30 | P230 | sf:Geometry · asWKT | wktLiteral 1..* | Disc. IG l.181-185 | OK (D50) |
| 31 | P233 | ProperInterval · intervalStartedBy | Resource ref 0..1 | Disc. IG l.212-216 | value OK (D05); Issue wrong R-041 |
| 32 | P235 | ProperInterval · hasBeginning | time:Instant 0..1 | Disc. IG l.226-230 | OK (D05); Issue missing R-041 |
| 33 | P237 | TimePosition · hasTRS | Resource 1..1 + default | Disc. IG l.247-251 | OK |
| 34 | P238 | TimePosition · numericPosition | xsd:decimal 1..1 | Disc. IG l.253-257 | OK; R-005 |
| 35 | P262 | Place · geo | union 0..* | no IG; schema single object | ERROR R-027 |
| 36 | P158 | Dataset · hasPrimaryKey | cdif:Key 0..1 either | DD IG l.67-69 | OK |
| 37 | P159/PS223 | Dataset · statistics | 0..* / DD 0..1 | DD IG l.71-73 | ERROR R-018 |
| 38 | P160/PS224 | Dataset · variableMeasured | union 0..* / DD 1..1 | DD IG l.53, l.75-77; R-DD-01 | ERROR R-018 |
| 39 | P161/PS226 | DataDownload · hasPhysicalMapping | 0..* / DD 0..1 | DD IG l.83-85 | ERROR R-018 |
| 40 | P162 | InstanceVariable · physicalDataType | ConceptOrTermOrString 0..1 | DD IG l.95-97 | OK |
| 41 | P163 | InstanceVariable · role | VariableRole 0..1 | DD IG l.99-101 (6 literals) | OK |
| 42 | P165–167 | InstanceVariable · uses / function / platformType | String | DD IG l.107-117; schema | ERROR R-018 |
| 43 | P173 | InstanceVariable · takesSubstantiveValuesFrom | 0..* | DD IG l.139-141 | OK (conflict with RV P43, R-001) |
| 44 | P184 | EnumerationDomain · references | ConceptScheme 0..1 | DD IG l.179-181; DS IG l.897-901; D07 | ERROR R-018 |
| 45 | P186 | ValueAndConceptDescription · classificationLevel | CategoryRelationCode 0..1 | DD IG l.199-201; DS IG l.967-971 | OK |
| 46 | P196 | Statistics · statistic | Statistic 0..*, ordered | DD IG l.245-247 | OK (datatype issue R-009) |
| 47 | P202 | CategoryStatistics · statistic | Statistic 0..1 either | DD IG l.275-277 | ERROR R-018, R-009 |
| 48 | P217 | PhysicalMapping · isRequired | Boolean 1..1 | DD IG l.356-358 | ERROR R-018 |
| 49 | P222 | TextMapping · displayLabel | String 0..1 | DD IG l.382-384 | OK |
| 50 | P274 | Key · isComposedOf | InstanceVariable 1..*, not ordered | DD IG l.67-69; D02 | ERROR R-017 |
| 51 | P2 | DataStructure · hasDataStructureComponent | 1..* either | DS IG l.109-113 | OK (range: R-002) |
| 52 | P6 | DimensionalDataStructure · usesDimensionGroup | 0..* either | DS IG l.143-147; D06 | OK (decided) |
| 53 | P11 | AttributeComponent · identifier | Identifier, reference | DS IG l.220-223; schema inline; D09 | ERROR R-007 |
| 54 | P13 | DimensionComponent · isDefinedByRepresentedVariable | union 1..1 | DS IG l.247-250 | OK (D03) |
| 55 | P16 | MeasureComponent · name | String 0..* | DS IG l.294-298 | OK |
| 56 | P20 | VariableDescriptorComponent · refersTo | VariableValueComponent 1..1 | DS IG l.331-334; D11 | OK (decided) |
| 57 | P25 | DimensionGroup · hasDimensionComponent | 1..* | DS IG l.388-391; D06 | OK (decided) |
| 58 | P27 | PrimaryKey · isComposedOf | RV 1..*, ordered, reference | DS IG l.409-412; D02 | OK |
| 59 | P29 | ForeignKey · references | PrimaryKey 1..1 | DS IG l.435-438; D04 | OK |
| 60 | P33 | RepresentedVariable · displayLabel | LangStringOrString 0..* | DS IG l.461-464; D25 | OK |
| 61 | P42 | RepresentedVariable · measures | UnitType 0..1, open | DS IG l.510-513 | OK (question clear) |
| 62 | — | UnitType / DescriptorVariable / DescriptorValueDomain | no rows | DS IG l.727-830; DS schema | ERROR R-008 |
| 63 | P50 | ConceptScheme · prefLabel | LangStringOrString 1..* | Codelist IG l.68-72; CS IG l.92-96 | OK; see R-019, R-032 |
| 64 | P58 | ConceptScheme · definition | 0..* | CS IG l.193-197 vs l.43-49 | ERROR R-019 |
| 65 | P61 | Concept · inScheme | 1..* reference | Codelist IG l.191-195; CS IG l.219-223 | OK; schema text wrong R-019 |
| 66 | PS88 | Codelist Concept · prefLabel | narrowed to String | Codelist IG l.249-253 | ERROR R-019 |
| 67 | P69 | Concept · notation | 0..* | Codelist IG l.255-259 vs l.8, l.316; DS IG l.935-939 | ERROR R-019 |
| 68 | P57 | ConceptScheme · creator | Agent 0..*, not ordered | Codelist IG l.163-167; CS IG l.187-191 | ERROR R-017 |
| 69 | P240 | MediaObject · name | String 1..1 | Manifest IG l.80-81 | OK |
| 70 | P242 | MediaObject · encodingFormat | String 0..* | Manifest IG l.84-85 | OK (schema 1..* recorded) |
| 71 | P244 | MediaObject · about | Resource 0..* | Manifest IG l.88-89 | OK |
| 72 | P246 | QuantitativeValue · value | xsd:decimal 1..1 | Manifest IG l.96-97 | OK; R-005 |
| 73 | P275 | DataDownload · hasPart | MediaObject 0..* embedded | Manifest IG l.39, l.70-72; R-MF-01 | OK |
| 74 | P239 | Dataset · hasPart | CreativeWork 0..*, open | Manifest IG l.57-68 | OK (question clear) |

Tally: 51 OK (including OK-with-note), 2 NOTE, 21 ERROR. The errors concentrate on Data Description (description-derived rows), Codelist/Concept Scheme, and object-reference and ordering details in Core.
