# CDIF UML model: maintenance method and open issues

Nov 25, 2026 · @Joachim Wackerow

The UML class model can only serve as the single source for documentation and schemas once three things are settled: the content conflicts in the current specifications, the open modelling decisions, and how the source is edited and maintained. This briefing lists all three for the discussion with the CDIF authors.

It draws on the model review (R1, R2), the independent review, the decision sheet D01–D33, the workbook trial with the Data Structure profile, and a scan of all seven JSON Schemas. Section numbers in brackets point to those reports.

## 1. Information a single-source UML model must hold

To generate rST, PlantUML, JSON Schema, SHACL and Pydantic without external or hand-maintained input, the model needs the information below. The last column shows where it can live in UCMIS without stereotypes, tagged values or interfaces. Three items still have no home.

| Area | Information needed | Home in UCMIS | Status |
| --- | --- | --- | --- |
| Namespaces | Prefix and IRI of every vocabulary (schema, cdi, cdif, skos, dcterms, prov, csvw, …) | Package per vocabulary, Package::URI | cdi and cdif IRIs undecided (D31) |
| Class identity | Class IRI; `@type` value(s) instances carry; whether `@type` may contain further types | Class name + package; co-typing needs a convention | Open (D18) |
| Node identity | `@id` required, optional or forbidden | Explicit `id : URI` attribute with \[1\], \[0..1\] or absent | Proposed |
| Inheritance | Superclass, abstract or concrete | Generalization, isAbstract | Policy open (D16) |
| Properties | Property IRI; attribute (primitive value) or association (class value) | Attribute / named navigable association end in the namespace package | Proposed (D13) |
| Value types | Primitive types (String, URI, Date, DateTime, Boolean, Integer, Decimal, LangString), classes | PrimitiveType, Class; no structured DataTypes | Proposed |
| Unions | Several allowed value types, incl. literal-or-object | Union classes in a reserved package (rules U1–U11) | Proposed |
| Cardinality | Min, max; loosest across profiles in the Universe | Multiplicity | Standard |
| JSON shape | Single value, array, or either | Derived from upper multiplicity + a rule for "either" | Rule needed |
| Order | Whether array order carries meaning (JSON-LD `@list`) | isOrdered; written as inline {"@list": \[…\]} in JSON-LD (decided) | Standard |
| Embedding | Embedded, referenced by `@id`, or either | Aggregation kind: composite = embedded, none = @id reference, shared = either | Decided (D19) |
| Value constraints | Enumerations, patterns, formats, vocabularies | Enumeration; formats via primitive types (URI, Date, DateTime); patterns via PatternInformation; closed vocabularies: Dependency to the concept scheme (decided); csvw enumerations kept, the cdi copies (trim, textDirection, tableDirection) dropped (decided); one Enumeration XsdDataType for the xsd type names (decided); literals with unusable names get a clean name, the exact value in the literal's specification (decided); patterns: named PrimitiveTypes in a reserved package, regexes in a PatternInformation data type at the package's main level, one attribute per pattern typed Regex and named after its PrimitiveType, e.g. orcid : Regex = '…' for ORCID (decided) | Decided |
| Profiles | Which classes and properties each profile includes; narrowed cardinality and value types; profile root; conformsTo IRI; version; dependencies | Profile package with profile classes (subset of properties, narrowing only) + Dependency | Mechanism open (D12) |
| Rules | Conditional requirements, at-least-one-of, subtype restrictions, cross-property checks | Constraint (OCL), not in UCMIS today | **No home** |
| Requirement levels | Recommended (as opposed to optional) | None | **No home** |
| Documentation | Definition, original definition from the source specification, usage notes, examples | Owned comments (rST) | Standard |
| Traceability | Source specification and source element; adapted vs taken as-is | Dependency to external element; "adapted" needs a convention | Convention needed |
| Open world | Whether undeclared properties are allowed | Model-wide setting | Decide once |

The gaps matter most for requirement 4 of the requirements document (same validation capabilities as the published JSON Schemas). Without a home for rules, the JSON Schema and SHACL generators would have to read them from outside the model.

## 2. Information missing in the IGs

The IGs are readable, but many facts a generator needs are written as prose or not stated at all. Filling the Data Structure profile into the workbook made this concrete: 40 of its rows needed an explanation or a decision.

- **Value types stated loosely.** "One of", "object", "inline object or reference" without the exact alternatives; e.g. `cdi:externalDefinition` is just "object" (the schema has `cdif:Reference`).
- **JSON shape.** "Repeatable" or "array of" is used inconsistently; single value vs array vs either is often unclear.
- **Embedding vs reference.** Usually stated, but not for every property.
- **Rules in prose.** "Required if no url" (distribution), CHOICE blocks (MonetaryGrant: at least one of identifier, name, funder), the broader/narrower rule in Codelist, "required on conforming DataDownload items".
- **Classes the schemas use but no IG describes:** `cdi:ComponentPosition`, `cdif:Reference`, `cdi:Category`, `schema:Place`, `schema:Collection`, `prov:Activity`, `prov:Entity`, `time:Instant`, TabularTextDataSet, StructuredDataSet.
- **Properties only in the schemas:** Discovery's `spatialCoverage`, `temporalCoverage`, `measurementTechnique`, `dqv:hasQualityMeasurement` (value classes are described, the properties are not headings); Manifest's `hasPart`.
- **Namespace IRIs** for `cdi:` and `cdif:` are declared nowhere; the Core context lists neither.
- **Ownership of shared classes.** RepresentedVariable appears in both the Data Description and Data Structure IGs; which guide defines it is not stated.
- **Enumerations and formats** are partly missing (e.g. XSD data type names, HTTP methods, csvw value sets).
- **Type match.** Whether `@type` may contain further types is not stated per class.

## 3. Disagreements across IGs

The main cross-guide conflict is the key model; the others are naming and prefix inconsistencies, some even within one guide.

| Topic | Data Description IG | Data Structure IG (or other) |
| --- | --- | --- |
| Keys | `cdif:Key`: ordered set of InstanceVariables, each wrapped with a `cdi:value` position | PrimaryKey/ForeignKey over RepresentedVariables, "no intermediate ComponentPosition wrapper" (D02) |
| Value domain prefixes | `cdi:SentinelValueDomain` / `cdi:SubstantiveValueDomain`, but `cdif:` in one passage | `cdi:` |
| InstanceVariable | Heading `cdif:InstanceVariable`, text `cdi:InstanceVariable` | – |
| UnitType | – | Heading `cdif:UnitType`, `@type` `cdi:UnitType` |
| `cdi:measures` target | – | RepresentedVariable entry says RepresentedVariable; the guide's own UnitType section says UnitType |
| RepresentedVariable | Listed | Listed; ownership unclear |

Term errors that exist in one guide only: `dqv:ismeasurementOf` (should be `isMeasurementOf`) and `time:startedBy`/`finishedBy` (OWL-Time defines `intervalStartedBy`/`intervalFinishedBy`), both in Discovery.

## 4. Information missing in the JSON Schemas

The schemas are precise about valid instances but carry little of the model structure, so a model cannot be derived from them alone.

- **Inheritance and abstract classes.** Hierarchies are flattened or expressed through `allOf`; the abstract DataStructure appears as a fourth concrete variant.
- **Reusable definitions.** Classes are copied inline into each schema (e.g. the SKOS concept in five files, `LanguageTaggedValue` under two names), which hides whether they are one definition.
- **Union names.** Alternatives are anonymous `anyOf` lists; only `cdifConceptOrTermOrString` is a named definition.
- **Embedding intent.** Almost every class-valued property accepts both an embedded object and a bare `{"@id"}`, so the intended form is not recorded.
- **Attribute vs association, order** (except where `@list` is used), and **requirement levels** such as recommended.
- **Profile structure.** Which profile adds which property is only implicit in the schema composition.
- **Namespace IRIs** for `cdi:` and `cdif:` are not in any `@context`.
- **Documentation and traceability.** Descriptions exist per property, but not the source specification, original definition or decision references.
- **IG-only content:** DimensionGroup is in no schema.

## 5. Disagreements across JSON Schemas

The scan of all seven schemas found two outright conflicts (the same class typed differently) and several divergences between classes that should probably be harmonized.

| Property | Schemas | Difference | Kind |
| --- | --- | --- | --- |
| `schema:additionalType` on Dataset | Core vs other profiles | DefinedTerm \| Concept \| String vs plain String | Conflict |
| `cdi:indexes` on ComponentPosition | Data Description vs Data Structure | InstanceVariable only vs RepresentedVariable or InstanceVariable | Conflict |
| skos:Concept / ConceptScheme | Codelist vs ConceptScheme | Different required properties (`identifier`, `dateModified`, `definition`), label forms and `inScheme` cardinality | Profile narrowing or conflict, to decide |
| `schema:measurementTechnique` | Discovery (Dataset) vs Data Description (InstanceVariable) | ConceptOrTermOrString vs TermOrString | Different classes; harmonize |
| `cdi:describedUnitOfMeasure` | RepresentedVariable vs InstanceVariable | String alternative dropped on the subclass | Narrowing in subclass; confirm |
| `schema:license`, `schema:sameAs`, `schema:propertyID` | Dataset vs ConceptScheme, Person/Organization, PropertyValue | Union on one class, plain String on another | Different classes; harmonize |

The schemas also repeat shared definitions as inline copies in each file, which is how such drift arises. Across all schemas, 53 union rows reduce to about 15 distinct unions (see the workbook's Value-type scan sheet).

## 6. Disagreements between IGs and JSON Schemas

These need an authority decision (D01) before any model can be generated, because the model can follow only one side.

| Topic | IG | JSON Schema | Decision |
| --- | --- | --- | --- |
| Key members | Data Structure: no wrapper, array order | `cdi:ComponentPosition` with `cdi:indexes` and explicit `cdi:value` | D02 |
| Component → variable | `cdif:isDefinedBy_RepresentedVariable` | `cdif:isDefinedBy_Variable`, InstanceVariable or RepresentedVariable | D03 |
| ForeignKey target | `cdi:references` | `cdif:references` | D04 |
| Interval bounds | `time:startedBy`/`finishedBy`, bounds to TimePosition | `intervalStartedBy`/`intervalFinishedBy`, bounds via `time:Instant` | D05 |
| DimensionGroup | Described | Absent | D06 |
| `takesValuesFrom` | EnumerationDomain or ConceptScheme | EnumerationDomain only | D07 |
| Class prefixes | `cdif:AttributeComponent` etc., `cdif:RepresentedVariable`, `cdi:Sentinel/SubstantiveValueDomain` | `cdi:AttributeComponent` etc., `cdi:RepresentedVariable`, `cdif:Sentinel/SubstantiveValueDomain` | D29 |
| `cdi:measures` | RepresentedVariable (one entry) | UnitType (matches DDI-CDI) | Fix IG |
| DataStructure components | Required (≥1) | At least one of components, primary key, foreign key | Decide |
| `cdi:isStructuredBy` | Required on every DataDownload | At least one DataDownload per record | Decide |
| Structure variants | Long inherits `has_ForeignKey`; Dimensional excludes IdentifierComponent; DataStructure abstract | Long omits ForeignKey; Dimensional admits IdentifierComponent; plain DataStructure is a valid variant | D30 |
| Concept/term values | `hasIntendedDataType`, unit of measure: IRI string or `@id` reference only | Any string, embedded DefinedTerm or Concept | Decide |
| `cdif:displayLabel` | May be language-tagged | Plain strings only | D25 |
| `dqv:value` | String or DefinedTerm | Adds number | Decide |
| `schema:Identifier` | Treated as a class | `schema:PropertyValue` (schema.org has no Identifier class) | D09 |
| Discovery properties | Value classes described, properties not | `spatialCoverage`, `temporalCoverage`, `measurementTechnique`, `dqv:hasQualityMeasurement` | Add to IG |
| TabularTextDataSet | Not described | Manifest schema, `csvw:` / `cdi:` properties | D32 |

## 7. Open decisions on UML modelling

Several recommendations in the decision sheet assumed stereotypes. UCMIS and the processing chain allow neither stereotypes, tagged values nor interfaces, so those rows need new proposals; the ones worked out since are listed with them.

**Authority and scope**

| ID | Question | Current proposal |
| --- | --- | --- |
| D01 | Which source is normative where IG and schema disagree | The model, after settling the content points in section 6 |
| D08 | Status of the Provenance profile (model only) | Keep as draft, excluded from generation |
| D27 | How the model is maintained | Spreadsheet/CSV source with generated model, or EA (sections 8 and 9) |

**Conventions affected by the no-stereotype constraint**

| ID | Question | Revised proposal |
| --- | --- | --- |
| D10 | Where namespace and IRI are recorded | Package per vocabulary with Package::URI; plain UML names |
| D12 | How profiles select and narrow Universe classes | Profile packages with profile classes (property subset) + Dependency; narrowing only |
| D14, D20 | Several allowed value types, literal-or-object | Union classes in a reserved package (U1–U11); about 15 unions across all profiles |
| D16, D17 | Meaning of generalization; mixins | Generalization only where instances rely on it; schema.org hierarchy flattened |
| D18 | Multiple `@type` (co-typing) | Needs a convention without tagged values |
| – | Structured DataTypes | Drop; only primitive types, everything structured a Class |
| – | `@id` required / optional / forbidden | Explicit `id` attribute with multiplicity |
| – | Rules (conditions, groups) | Admit Constraint in UCMIS, or keep rules outside the model and relax requirement 3.4 |
| – | Recommended level, type match | Keep with a convention, or drop |

**Other conventions**

| ID | Question | Current proposal |
| --- | --- | --- |
| D11 | Which package a class lives in | Package = vocabulary of the class IRI |
| D13 | Where the property name of an association lives | Named navigable association ends |
| D15 | Shared schema.org property definitions | Property catalogue per vocabulary |
| D19 | Embedding vs reference | Aggregation kind: composite / none / shared |
| D21 | Replace the generic ObjectReference | Typed references via embedding setting |
| D22 | Language for cross-property rules | Depends on the Constraint question above |
| D23 | Closed value sets | Enumerations |
| D24 | CDIF ranges outside schema.org rangeIncludes | Allowed, with a decision reference each |
| D25 | Multilingual text | LangString primitive; String/LangString union where both are allowed |
| – | Cardinality across profiles | Universe holds the loosest; profiles may narrow, never widen |
| – | Same property, different value types on different classes | Allowed, but harmonize where possible |

**Content decisions** D02–D07, D09 and D29–D33 (cdi: IRI strategy, DataStructure instantiability, namespace IRIs, TabularTextDataSet source, EntryPoint) are listed in section 6 and the decision sheet.

## 8. Spreadsheet approach: pros and cons

In this approach the workbook, stored as one CSV file per sheet in git, is the source. The UML model and all artifacts are generated from it in CI; editors work in an xlsx built from the current CSVs.

| Pros | Cons |
| --- | --- |
| Accessible to all CDIF authors; no UML tool needed | No visual modelling while editing; generated PlantUML must compensate |
| Each class and property defined once; profiles only select and narrow, so cross-profile consistency is built in | Long prose and examples do not fit cells; they stay in Markdown, keyed by IDs |
| Dropdowns and row checks catch errors while typing; the build re-checks everything | Rules remain expressions in cells |
| Row-wise diffs; changes reviewed in pull requests | Needs tooling: CSV↔xlsx round trip, import, checks, model generator |
| Narrowing and "no widening" can be checked mechanically for every profile | Risk of edits in a stale xlsx copy never exported; the round trip must be strict |
| Deterministic IDs (UUIDv5 from IRIs) keep generated XMI stable between versions | The UML model becomes a build output; requirements sections 1 and 5 need rewording |
| Scales with new profiles: a new profile adds selection rows | Merge conflicts on shared CSVs as the Universe grows; split files by namespace |
| Existing converter technology (config2uml, jsonschema2uml) can be reused | The CDIF authors must accept the CSVs as normative and the IG field tables as generated |

The workbook trial with the Data Structure profile (28 classes, 47 properties, 5 rules) worked with zero check errors and exposed the divergences listed in sections 2 and 6. LinkML was evaluated as an off-the-shelf alternative: its spreadsheet tooling fits, but its generators mishandle multi-typed `@type`, optional `@id` and profiles, and it produces no UML.

## 9. Enterprise Architect approach: pros and cons

In this approach the model is edited in Enterprise Architect, exported as EA XMI, converted to Canonical XMI and processed by the Eclipse chain (QVTo, Acceleo).

| Pros | Cons |
| --- | --- |
| A real UML tool: diagrams, structural editing, navigation | Few CDIF authors use EA; editing concentrates on one or two people |
| The model is edited directly; no extra import step | EA XMI export and its conversion are the fragile part of the chain |
| Matches the current requirements document (model as the edited source) | Model files cannot be diffed or merged usefully; no review via pull requests, no parallel editing |
| Standard UML well-formedness checks in the tool | Profile selection without stereotypes is awkward to edit and to check |
| Diagrams are maintained together with the model | "Narrow, never widen" and other CDIF rules need separate checks anyway |
|  | Rules still have no home without Constraint in UCMIS |
|  | Licence cost and platform dependency for every editor |

A middle course is possible: the spreadsheet as the source, with EA used only as a viewer that imports the generated XMI.
