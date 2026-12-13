# CDIF profile workbook: sheets, columns and their counterparts

Dec 6, 2026 · @Joachim Wackerow (first version Nov 26, 2026; updated to the current workbook and decisions D01–D80)

The workbook is the editable source of the CDIF Universe and its profiles: every class, property and union is defined once, and profiles only select and narrow. The UML model is generated from it (`python3 -m generator`, D27), and the JSON Schemas, SHACL shapes, Pydantic models and the documentation are generated from the UML model by the downstream (UCMIS) generators. Definitions, examples and explanatory notes are not in the workbook: they are kept as rST files in `docs/` (D43). This document explains each sheet, what one row stands for, every column, and the counterpart of each item in UML, JSON Schema, SHACL and Pydantic.

The UML model uses no stereotypes and no tagged values (UCMIS and its processing chain support neither), so everything below is carried by plain UML: packages, classes, data types, properties, associations, generalizations, dependencies, default values and comments.

## Overview

Four principles shape the workbook:

- **Define once.** A class or property is described in one row of Classes or Properties, with its loosest cardinality across all profiles (the CDIF Universe).
- **Profiles narrow, never widen.** Profile selection records only which classes and properties a profile includes and how it tightens them; the checks reject any widening, and profiles that depend on each other must be compatible (D57).
- **Data in columns, never in formatting.** Colours, dropdowns and formulas are rebuilt by wb\_build.py from the CSV files in workbook\_src (one per input sheet, kept in git); wb\_export.py writes an edited workbook back to them. Computed (grey) columns are not stored.
- **Generated outputs.** Nobody edits the UML model, schemas, shapes or Pydantic code by hand; a change starts in the workbook (or in `docs/` for text).

| Sheet | One row is | Purpose | Normative | Rows (6 Dec) |
| --- | --- | --- | --- | --- |
| Profiles | a profile | Identity, version, root, dependencies and documentation of each profile | Yes | 7 |
| Namespaces | a vocabulary prefix or reserved package | Prefix, IRIs and pinned source release of every vocabulary used | Yes | 17 |
| Classes | a class, data type, union or enumeration | Definition of each classifier in the Universe | Yes | 139 (2 dropped) |
| Properties | a property of a class | Definition of each property, with its loosest cardinality | Yes | 276 (3 dropped) |
| Property catalogue | a property (CURIE) | Widest type and maximum of each property, its serialized key; class properties only narrow it (D15, D63) | Yes | 181 (1 dropped) |
| Unions | an alternative of a union | The allowed alternatives of each union class (D14, D73) | Yes | 109 |
| Enumerations | a literal of an enumeration | Closed value sets with their exact serialized values (D23) | Yes | 58 |
| Patterns | a pattern primitive type | Regular expressions usable as value types (D36, D63) | Yes | 5 (1 dropped) |
| Profile selection | a class or property in a profile | What a profile includes and how it narrows it (D75) | Yes | 487 (5 dropped) |
| Rules | a constraint | Conditions, groups and subtype restrictions (D22) | Yes | 60 (1 dropped) |
| Value-type scan | a property occurrence in the 1.1 schemas | Analysis input for filling Unions | No | – |
| Checks | a sheet | Count of rows with problems and open rows | No | – |
| Lists | a controlled vocabulary (one per column) | Allowed values for the dropdowns | Configuration | – |
| README | – | Legend, conventions, union rules and workflow | No | – |

All seven profiles are populated from their implementation guides and compared with their 1.1 JSON Schemas and SHACL files; the review findings and decisions D46–D80 are applied. The workbook has 0 problems and one open row: cdi:TabularTextDataSet (D32, with the CDIF authors). The generator's Stage 6 report (`out/divergence_report.md`) lists every difference between the generated model and the draft model and the 1.1 artifacts, each with its decision refs.

## How the sheets reference each other

Classes and Properties hold the definitions; the other sheets refer to them:

- Properties → Classes (Class, Value type), Property catalogue (Property), Patterns (Value type), Rules (Rule refs)
- Property catalogue → Classes, Unions, Patterns (Widest type)
- Unions → Classes (Union, Alternative type), Patterns (Alternative type)
- Enumerations → Classes (Enumeration)
- Classes → Classes (Specializes, Type values, Co-types)
- Profile selection → Profiles (Profile), Classes (Class, Value type), Properties (Property, looked up on the class or its superclasses), Rules (Condition)
- Rules → Profiles (Profile), Classes (Applies to), Properties (in If, Then and Properties)
- Profiles → Profiles (Depends on), Classes (Profile root)
- every CURIE → Namespaces (prefix)

Each reference is a column whose values must exist in the target sheet; the row checks (and the generator's checks C01–C19) flag any value that does not.

## Conventions

These conventions apply across all sheets.

- **Names are CURIEs** (`prefix:localName`, e.g. `cdi:WideDataStructure`). The prefix must be listed in Namespaces; the generators expand it to the full IRI. Union classes are `unions:…`, pattern types `patterns:…`, the reserved JSON-LD constructs `common:…` (D54, D36, D55).
- **Keys identify rows.** Classes: the class. Properties: class + property. Unions: union + alternative. Enumerations: enumeration + literal. Profile selection: profile + class + property (property empty for the class row). Rules: the rule ID. Keys must be unique.
- **Cardinality** is two columns: Min (a whole number ≥ 0) and Max (a whole number ≥ 1 or `*` for unbounded).
- **Rule IDs** follow `R-<profile abbreviation>-<number>`, e.g. `R-DS-02`; they are never reused. The abbreviation is also the profile code in generated rule names (CORE, DISC, DD, DS, CL, CS, MF; D78).
- **Status** is `from IG` (transcribed, no divergence), `agreed` (IG and schema agree after review), `decided` (a divergence was resolved; Resolution says how), `dropped` (not part of the model; Resolution says why), or `open` (an issue or decision is pending; Issue / divergence says which). Rows are not deleted: a row that leaves the model keeps Status `dropped`, so the history stays visible; the generator skips it.
- **Divergences** (D01). The UML model is the normative source; while it is built, the IG is its source and the JSON Schema and SHACL review it. Each difference is recorded in the row: the IG wording in *IG text (as found)* (Properties), the schema wording in *Schema text (as found)*, the difference in *Issue / divergence*. It is decided in the row (Status `decided` or `dropped`, outcome in *Resolution*) or, for a structural question, by a row of the decision sheet named in *Decision refs*. The generator's divergence report cites these Decision refs for every difference (D80).
- **Colours.** White cells are input. Grey columns are formulas or computed by the build and are never edited. A red Check cell means the row has a problem; a yellow Status cell means the row is open.
- **Controlled values** come from dropdowns fed by the Lists sheet; Min and Max are validated as numbers or `*`.
- **Generated identifiers (D42).** Every model element gets a readable, deterministic xmi:id: its package's XMI prefix and its qualified name (cdi.DataStructure.hasPrimaryKey), with fixed suffixes for unnamed elements (.ownedEnd, .lowerValue, .upperValue, .defaultValue, .specification, .generalization, .ownedComment); xmi:uuid is the XMI namespace + # + xmi:id. Profile packages use the profile ID as prefix (cdifCore.Dataset). The ids stay the same from version to version.
- **Names (D41).** Every UML name is an identifier (letters and digits). Underscores appear only in relationship names: associations \<Source>\_\<role>\_\<Target> (D13) and the named dependencies \<Client>\_rdfType|coType|uses|dependsOn\_\<Supplier>; the supplier's vocabulary prefix is added when it is in another package (InstanceVariable\_coType\_CdifVariableMeasured, D58). Property keys are camelCase (cdif:hasDataStructureComponent); a key that is not an identifier (query-input) is recorded in Serialized key (Property catalogue) and kept in KeyInformation.
- **@type convention (D72 GQ-14).** `@type` must contain the Type values of the class; further types are allowed. (The former Type match column is dropped.)

## Profiles and Namespaces

**Profiles** has one row per CDIF profile. Each profile becomes its own package in CDIFProfiles and its own set of generated artifacts. A profile package holds only what the profile itself sets (D75); a profile is combined with the profiles it depends on at validation time.

| Column | Meaning | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| ID | Profile identifier, e.g. `cdifDataStructure` | Name and XMI prefix of the profile package | Schema file name (`<ID>.schema.json`) and `$id` | Shape graph `<conformsTo>/shapes` | Module name |
| Title | Human-readable name | PackageInformation title | `title` | `rdfs:label` of the graph | Module docstring |
| Version | Profile version, e.g. `1.1` | PackageInformation majorVersion, minorVersion (D48 (4)) | Part of `$id` | `owl:versionInfo` | Module constant |
| conformsTo | IRI an instance declares to claim conformance | Conformance rule rule\<CODE>Conformance in RuleInformation, unless the profile's own rules state it (D78 (5)) | `const` check on `schema:subjectOf/dcterms:conformsTo` | Shape from the rule | Validator |
| Profile root | Entry class(es) of the profile, e.g. schema:Dataset | PackageInformation profileRoot : String \[1\], the Universe qualified names space-separated (D65, D78 (2)) | Root of the profile schema | Shape targeting the root | Root model |
| Depends on | Profiles whose rows this profile builds on (D57) | Dependency \<Client>\_dependsOn\_\<Supplier> between the packages (D72 GQ-04) | Entry point `<ID>.entry.schema.json`: `allOf` of the profile's and its dependencies' schemas (D75 (1), D80) | Entry point `<conformsTo>/shapes/entry`: `owl:imports` of the shape graphs | Import of the other modules |
| Status | Review status | – | – | – | – |
| Acronym, Subtitle | Optional names (D65) | PackageInformation acronym, subtitle | – | – | – |
| Documentation URI, Field-level documentation URI | Address of the IG and of its field tables (D65) | PackageInformation documentationUri, fieldLevelDocumentationUri | `$comment` / description | `rdfs:seeAlso` | Docstring |
| Repeatable value form | `array` (default) or `single-or-array`: how values of properties with Max > 1 may be written (D66 (2)) | PackageInformation repeatableValueForm | `type: array`, or `anyOf` of the single value and the array | – (RDF has no arrays) | `list[T]` or `Union[T, list[T]]` |

**Namespaces** has one row per vocabulary prefix and per reserved package (common, unions, patterns). A package that owns no element is not written to the model; its row still gives the `@context` prefix (D72 GQ-03).

| Column | Meaning | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| Prefix | Short name, e.g. `schema`, `cdi` | Package name; PackageInformation rdfNamespacePrefix (D10) | Prefix in the JSON-LD `@context` | `@prefix` / `sh:declare` | Prefix in field aliases |
| Title | Name of the vocabulary | PackageInformation title | – | – | – |
| Namespace IRI | Full namespace IRI (D31) | PackageInformation rdfNamespaceUri | `@context` entry | Prefix IRI | Context constant |
| XMI prefix, XMI namespace IRI | Identity of the package in the XMI, separate from the RDF namespace (D31, D42) | xmiNamespacePrefix, xmiNamespaceUri; prefix of every xmi:id | – | – | – |
| Source release | Pinned release of the vocabulary (D26) | Source of the generated *Source definition* section of each comment | – | – | – |
| Source file | The pinned file in `sources/` the definitions are read from (D51) | – (read by the generator and the build) | – | – | – |
| Status, Notes | Review status and remarks | – | – | – | – |
| Acronym, Subtitle, Documentation URI, Field-level documentation URI | Optional (D65) | PackageInformation attributes of the same names | – | – | – |

Decided in D31: cdif: is https://w3id.org/cdif/ (unversioned); cdi: is http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/, provisional until DDI publishes the 1.1 namespace; schema: is http://schema.org/; xsd replaces the draft's XMLSchemaDataTypes. The reserved packages common, unions and patterns have an XMI prefix but no RDF namespace. The model's own PackageInformation (CDIFModels) carries the release identity (D65 (2), D76 (3)).

## Classes

One row per classifier of the Universe: ordinary classes, structured data types, union classes and enumerations. The row defines the classifier once; profiles refer to it in Profile selection.

| Column | Meaning | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| Class | CURIE | Classifier named by the local name, in the package of its vocabulary (D11) | Entry in `$defs` | `sh:NodeShape` | `BaseModel` subclass |
| Kind = class | An ordinary class | Class | `type: object` with `properties` | NodeShape with property shapes | `BaseModel` |
| Kind = datatype | A structured value without identity of its own (D47, D60: LanguageTaggedValue, Statistic; Identifier and DescriptorValueEntry are now classes with Identity forbidden, D81 (6)) | DataType with attributes | `type: object` | Shape reached by `sh:node` | `BaseModel` |
| Kind = union | A union class (see Unions) | Class in the reserved unions package (not abstract, D72 GQ-18) | `anyOf` of the alternatives | `sh:or` of the alternatives | `Union[…]` |
| Kind = enumeration | A closed value set | Enumeration with literals | `enum` | `sh:in` | `Enum` / `Literal[…]` |
| Abstract | Never instantiated directly | isAbstract = true | Not offered on its own; ranges over it are unions of the concrete classes (D53) | No `sh:targetClass` | Base class |
| Specializes | Superclass (single inheritance) | Generalization | Inherited properties copied in (D16: flattened, never allOf) | Inherited property shapes copied in | Class inheritance |
| Type values | `@type` value(s) every instance carries | Package prefix + name; otherwise the suppliers of \<Class>\_rdfType\_\<Supplier> dependencies (context classes, type anchors; D40, D44, D65 (4)) | `@type` must contain the value(s); a concrete class with Identity forbidden may have none (untyped value object, C05, D81); such a class must not be typed by its own name (D82 (2)) | `sh:targetClass`; context classes are reached by `sh:node` | `type_` field (alias `@type`) |
| Co-types | Further types an instance may also carry (D18, D58) | Dependency \<Client>\_coType\_\<Supplier> | `if` / `then` on `@type` containing the supplier's type | Both shapes apply to a node typed both | Combined model |
| Identity | `@id` required, optional or forbidden (D38) | Attribute `id : xsd:anyURI` \[1\] or \[0..1\], declared where Identity differs from the nearest identified ancestor (D76 (6)); none when forbidden | `@id` required, allowed, or excluded | `sh:nodeKind` `sh:IRI` / `sh:BlankNodeOrIRI` / `sh:BlankNode` | `id: str` / `Optional[str]` / no field |
| Source IG | Provenance: the IG(s) describing the class (D45); membership is only in Profile selection | – | – | – | – |
| Basis | External class it corresponds to | Documentation only (D72 GQ-19) | – | – | – |
| Source definition (grey) | Definition from the pinned source release, computed; CDIF's own text is in docs/\<prefix>/\<Class>.rst (D43) | Owned comment (rST): Definition, Source definition, Examples, Explanatory notes (D26, D79) | `description` | `sh:description` | Docstring |
| Status, Decision refs, Schema text (as found), Issue / divergence, Resolution | Review state, decision IDs, schema wording, open questions and outcome | – | – | – | – |
| Check (grey) | Problems found by the row checks | – | – | – | – |

The Class check tests for duplicates, an undeclared prefix, a missing kind, an unknown superclass, a specialization cycle, missing type values on concrete classes, a union with a superclass, a union without alternatives, and a decided or dropped row without a Resolution.

## Properties

One row per property of a class, with the loosest cardinality any profile needs. Inherited properties are not repeated (D16, D17, D52): a profile can still narrow them on the subclass (Profile selection, Declared in).

| Column | Meaning | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| Class + Property | Owning class and property CURIE | Property owned by the class, named by the local name (D13); a property from another vocabulary also gets its CURIE in the package's PropertyInformation (D82 (1)) | Entry in `properties`, keyed by the CURIE | `sh:property` with `sh:path` | Field with alias = CURIE |
| Value type = primitive or pattern | String, Boolean, Integer, xsd:anyURI, xsd:decimal, xsd:date, xsd:dateTime, xsd:gYear, xsd:gYearMonth, xsd:language, geosparql:wktLiteral, or patterns:… (D46, D50, D36) | Attribute typed by the PrimitiveType | `type` / `format` / `pattern` (see Primitive types) | `sh:datatype` / `sh:pattern` | Python type |
| Value type = enumeration or datatype | A row in Classes of that kind | Attribute typed by the Enumeration or DataType (D47 (1)) | `enum` / object | `sh:in` / `sh:node` | `Enum` / model |
| Value type = class | A class from Classes | Association \<Source>\_\<role>\_\<Target>; the navigable end is an ownedAttribute of the class (D13, D47) | `$ref` and/or an `{"@id"}` object (see Embedding) | `sh:class` | The class's model |
| Value type = union | A union class | Association to the union class, navigable end composite (D47 (3)) | `anyOf` of the alternatives | `sh:or` | `Union[…]` |
| Source | `defined-here`; `refined` = narrows an inherited property (none since D52) | `redefinedProperty` to the parent's property (D72 GQ-24) | Subclass schema overrides the property | Extra property shape | Overridden field |
| Source IG | Provenance: the IG(s) describing the property on this class (D45) | – | – | – | – |
| Embedding | `embedded`, `reference` (`@id`), `either`, `n/a` (D19) | Aggregation of the navigable end: composite, none, shared; the unnamed opposite end is \[0..1\] for composite, \[0..\*\] otherwise (D77) | `$ref`; `{"@id"}` object; `anyOf` of both | `sh:nodeKind` `sh:BlankNodeOrIRI` / `sh:IRI` | Model, `IdRef`, or both |
| Min, Max | Loosest cardinality across profiles | Multiplicity | `required` (Min ≥ 1); `minItems` / `maxItems` | `sh:minCount` / `sh:maxCount` | `Optional[…]`; `list` with lengths |
| JSON shape | `scalar` or `array`; whether a single value may also be written for an array is the profile's Repeatable value form (D66) | Derived from the upper bound | `type` single or `type: array` | – (RDF has no arrays) | `T` or `list[T]` |
| Ordered | Array order carries meaning (D35) | isOrdered = true | Values wrapped in `{"@list": […]}`; the schema requires the wrapper | Path through `rdf:rest*/rdf:first` | `list` (plus the context entry) |
| Allowed values / vocabulary | Closed list or vocabulary; a closed list is an Enumeration value type (D23) | Enumeration type; otherwise documentation | `enum` | `sh:in` | `Literal[…]` / `Enum` |
| Vocabulary closed | yes: values must come from the vocabulary (D37); currently no row | A rule 'every value of P is in scheme \<IRI>' in RuleInformation (D72) | From the rule | `sh:in` / SPARQL from the rule | Validator |
| Pattern / format | Documentation of the IG's pattern or format; the value type carries it (a patterns: type) | – (the PrimitiveType of the value type) | `pattern` / `format` | `sh:pattern` / `sh:datatype` | `constr(pattern=…)` |
| Default value | Value assumed when absent (time:hasTRS, cdi:Statistic isWeighted) | defaultValue of the property (D72 GQ-25) | `default` | – | Field default |
| Basis | External property reused | Documentation only (D72 GQ-19) | – | – | – |
| Maps to | The DDI-CDI term a cdif: property corresponds to (D29, D41) | Source definition; generated SSSOM mapping and SPARQL CONSTRUCT to DDI-CDI | – | – | – |
| Range check | Legacy column (all `n/a`); range extensions are computed on the Property catalogue (D24, D71) | – | – | – | – |
| Rule refs | Rule IDs that constrain this property | – (the rules are in RuleInformation) | From the rule | From the rule | From the rule |
| Status, Decision refs, IG text (as found), Schema text (as found), Issue / divergence, Resolution | IG and schema wording, review state and outcome | – | – | – | – |
| Min value, Max value | Inclusive numeric bounds (D66 (1), D83 (6)): latitude, longitude, index, decimal positions, minimum and maximum length, fixed column width | Range rule range\<Class>\<Prop> in the owning package's RuleInformation ('every value of P is between a and b', D76 (4)) | `minimum` / `maximum` | `sh:minInclusive` / `sh:maxInclusive` | `ge` / `le` |
| 1.1 key | The JSON key the property had in the 1.1 schemas, where it differs (review batch 2) | – | Converter for 1.1 instances (D29); key translation in the divergence report (D80) | – | – |
| Source definition (grey) | Definition from the pinned source release (D26, D29: the Maps to term for cdif: properties) | Owned comment (rST) | `description` | `sh:description` | `Field(description=…)` |
| Key, Check, Catalogue link (grey) | `Class\|Property`; row problems; `implicit` or the \<Class>\_uses\_\<Vocabulary>Properties dependency (D15) | Catalogue link → `uses` Dependency | – | – | – |

The Property check tests for an unknown class or value type, duplicates, an undeclared prefix, embedding set on primitives or unions, missing embedding on class types, missing or inverted cardinality, a JSON shape that contradicts Max, Ordered with Max 1, a missing or wider catalogue entry, unknown rule IDs, and open rows without an issue text.

## Unions

One row per alternative of a union class. The union itself is a row in Classes with Kind = union. Exactly one alternative is present in any value, and the union never appears in instance data: the value is the chosen alternative itself. The binding rules are U1–U11 of the requirements document as amended (D73), repeated in the README sheet.

| Column | Meaning | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| Union | The union class (CURIE `unions:…`) | Class in the reserved unions package; no generalization (U4) | Named `$defs` entry with `anyOf` | Named shape with `sh:or` | `Annotated[Union[…], …]` |
| Alternative | Name of the alternative, after its type: `definedTerm`, `string` (U5) | Property of the union class, \[0..1\] (U1) | Not visible | Not visible | Tag of the member |
| Alternative type | A class, data type, primitive, pattern, or another union (nested, U7) | Type of that property; nested unions are flattened by the generators | One branch of the `anyOf` | One member of `sh:or` | One member of the `Union` |
| Embedding | `embedded`, `reference`, `either` for class alternatives; `n/a` for primitives and nested unions (U6) | Aggregation of that property (association to a class alternative) | `$ref`, `{"@id"}` object, or both | `sh:nodeKind` on that member | Model, `IdRef`, or both |
| Status, Notes | Review state and remarks | – | – | – | – |
| Check (grey) | Row problems | – | – | – | – |

Example: `unions:ConceptOrTermOrString` has two rows, `conceptOrTerm` (the nested union `unions:ConceptOrTerm`: schema:DefinedTerm embedded or skos:Concept either) and `string` (String). Flattened, a value is a DefinedTerm, a Concept, a reference to a concept, or a plain string.

Distinguishability (U8, D73 (2)): after flattening, class alternatives have distinct `@type` values; several lexically constrained string alternatives (pattern and xsd lexical types) may coexist; String never together with another string-typed alternative; a string and a number are always distinguishable. U8 applies to unions that type a value; a union used only as a catalogue widest type is exempt (D74).

Profiles narrow a union to some of its alternatives (U10): the generator writes a profile union of the same name in the profile package, specializing the Universe union, with each dropped alternative redefined \[0..0\] (D12 (5), D78 (1)).

## Profile selection

One row per class a profile uses (Property empty) and one row per property it uses. Each profile lists only its own selection, never the definitions. A profile may narrow the Universe but never widen it; the grey columns show the Universe values for comparison. Rows on a class apply to its Universe subclasses unless a subclass has its own row (D72 GQ-29).

**Composition (D57, D75 (1)).** A profile that depends on others is combined with them as a conjunction: a record that declares several profiles must satisfy all of them. The composition check intersects the rows of the profile and its dependencies (highest Min, lowest Max, strictest Requirement, common value types) and rejects an empty intersection or an own row outside it. The generated entry points (Profiles: Depends on) carry the conjunction into JSON Schema and SHACL; the profile schemas are open, and the entry points close the record to the union of the composed selections (D82 (3)).

| Column | Meaning | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| Profile | Profile ID | Profile package | Profile schema file | Profile shape graph | Profile module |
| Class (Property empty) | The profile uses this class | An attribute of the profile's SelectionInformation data type, named prefix + class (schemaDataset), typed by the Universe class, \[1\], read-only (D75 (2), D78 (3)) | `$defs` entry in the profile schema | Node shape | Model |
| Property | The profile uses this property | Listed in that attribute's default value (property CURIEs, space-separated) | Entry in `properties` | Property shape | Field |
| Included | `yes`. `no` is no longer used (D75 (4)): a property without a row is not part of the profile (open world); to forbid it, write a rule 'P requirement forbidden' | – | – | – | – |
| Requirement = required | Must be present | Lower bound ≥ 1 | In `required` | `sh:minCount` ≥ 1 | Non-optional field |
| Requirement = recommended | Should be present (Min 0) | Warning rule rec\<CODE>\<Class>\<Prop> in RuleInformation (D56, D78 (4)) | Note in `description` (no severity in JSON Schema) | `sh:minCount 1` with `sh:severity sh:Warning` | Warning in a validator |
| Requirement = optional | May be present | Lower bound 0 | Not in `required` | No `sh:minCount` | `Optional[…]` |
| Requirement = conditional | Required under a rule (Condition) | Lower bound 0 plus the rule | `if` / `then` | Shape from the rule | `model_validator` |
| Min, Max | Narrowed cardinality in this profile | Where narrower than the Universe: a profile class in the profile package specializes the Universe class and redefines the member with the narrowed multiplicity (D75 (3)) | `required`, `minItems`, `maxItems` | `sh:minCount`, `sh:maxCount` | Field type and lengths |
| Value type | Narrowed value type in this profile | Where narrower: the redefinition is typed by the narrowed type; a narrowed union by a profile union (D49, D78 (1)) | `$ref` / `anyOf` of the narrowed type | `sh:class` / `sh:or` of it | Field type |
| Condition | Rule ID for a conditional requirement | – (the rule) | See Rules | See Rules | See Rules |
| Universe min, Universe max, Universe type (grey) | Values looked up from Properties (on the class or a superclass) | – | – | – | – |
| Status, Notes, Check | Review state, remarks, row problems | – | – | – | – |
| Declared in (grey) | The class whose Properties row declares the property: the class itself or a superclass (D52) | – | – | – | – |

Requirement and cardinality are kept consistent by the check: required ⇔ Min ≥ 1, otherwise Min = 0. Requirement adds what cardinality cannot say (recommended, conditional); cardinality adds Max and minimums above 1. Profile classes and redefinitions exist only where a row narrows something, so the profile packages stay readable in EA and Papyrus (current workbook: 12 profile classes, 3 profile unions, 98 SelectionInformation entries).

## Rules

One row per constraint that is not a fact about a single property. In the model each rule is an attribute of its package's RuleInformation data type (ruleDS06 : RuleText, read-only), its default value the rule as one line of `key=value` fields separated by `; ` (profile, appliesTo, kind, severity, if, then, properties; D22, D72 GQ-07); the generators parse it from there. The Profile column names the package that owns the rule; empty = Universe. The same RuleInformation attributes also carry the generated recommended rules (D56), range rules (D66) and conformance rules (D78 (5)).

| Column | Meaning |
| --- | --- |
| ID | Stable rule identifier, e.g. `R-DS-02`; the attribute name is `rule` + ID without `R-` and dashes (ruleDS02, D72 GQ-10) |
| Profile | Profile that owns the rule; empty = Universe |
| Applies to | Class whose instances the rule checks |
| Kind | One of the kinds below |
| If | Condition, in the rule grammar |
| Then | Effect |
| Properties (group kinds) | The properties a group rule ranges over |
| Enforced in (grey) | Computed from the constructs used (D22): warnings and rules with path comparisons, inverse of, this or unique per language are SHACL only; otherwise schema, shacl, pydantic |
| Severity | `violation` or `warning` |
| Status, Decision refs, Description, Schema text (as found), Issue / divergence, Resolution, Check | Review state, documentation (Description becomes the attribute's comment, D79, and the rule's message text; required, D83 (7)), schema wording, outcome, row problems |

| Kind (rows) | Example | UML | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- | --- |
| conditional (7) | A record declaring Data Structure has a DataDownload with isStructuredBy | RuleInformation attribute | `if` / `then` | `sh:or ( [condition not met] [effect] )` or SPARQL | `model_validator` |
| at-least-one-of (15) | R-CORE-01: url or distribution | RuleInformation attribute | `anyOf` of `required` lists | `sh:or` of `sh:minCount 1` shapes | `model_validator` |
| exactly-one-of (0) | One of two identifiers | RuleInformation attribute | `oneOf` of `required` lists | `sh:xone` | `model_validator` |
| mutually-exclusive (2) | Not both A and B | RuleInformation attribute | `not` with both `required` | `sh:not` | `model_validator` |
| restrict-values (4) | R-DS-02: dimensional structures allow only dimension, measure and attribute components | RuleInformation attribute | `items` with `anyOf` of the allowed `$ref`s | `sh:or` of `sh:class` | Narrowed `Union` |
| consistency (32) | Cross-property checks, range rules, recommended rules | RuleInformation attribute | Where expressible | SPARQL-based constraint or core constraint | `model_validator` |

Row counts include the one dropped rule. Severity maps to `sh:severity` in SHACL (47 violation and 13 warning rows). JSON Schema has no warnings, so `warning` rules are generated only into SHACL and Pydantic, and as a note in the schema description.

The grammar of If, Then and Properties is the IG template's (`@type contains X`, `X present` / `absent`, `X has value V`, `and` / `or` / `( )`, `some item of X where …`, `every item of X where …`; effects `X requirement required|forbidden`, `X cardinality m..n`, `X values restricted to A, B`), extended by D22: not ( … ), X matches pattern R, X has exactly n items where …, profiles A and B composed, paths P/Q and (inverse of P), this, every value of P is a value of Q, count of P equals count of Q, P equals Q, P disjoint with Q, X unique per language, is a literal (D62), and every value of P is between a and b / is at least a / is at most b (D66).

## Primitive types

The Value type and Alternative type columns use a fixed set of primitive types (wb\_schema.py PRIMITIVES, listed in Lists), plus the pattern types. Structured values are data types (Kind = datatype) or classes.

| Primitive | UML (D46) | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- |
| String | UML standard PrimitiveType String (href to the OMG PrimitiveTypes) | `type: string` | `sh:datatype xsd:string` | `str` |
| Boolean | UML Boolean | `type: boolean` | `sh:datatype xsd:boolean` | `bool` |
| Integer | UML Integer | `type: integer` | `sh:datatype xsd:integer` | `int` |
| xsd:anyURI | PrimitiveType anyURI in package xsd, specializes String (D63, D76 (5)) | `type: string`, `format: uri` | `sh:datatype xsd:anyURI` (`sh:nodeKind sh:IRI` for node references) | `AnyUrl` |
| xsd:decimal | PrimitiveType decimal in xsd (UML Real is not used) | `type: number` | `sh:datatype xsd:decimal` | `Decimal` |
| xsd:date, xsd:dateTime | PrimitiveTypes in xsd, specialize String | `format: date` / `date-time` | `sh:datatype` | `date` / `datetime` |
| xsd:gYear, xsd:gYearMonth | PrimitiveTypes in xsd, specialize String; used in unions:DateOrDateTime | `pattern` | `sh:datatype` | constrained `str` |
| xsd:language | PrimitiveType in xsd, specializes String (language tags) | `pattern` (BCP 47) | `sh:datatype xsd:language` | constrained `str` |
| geosparql:wktLiteral | PrimitiveType in geosparql (D50), written as a value object `{"@type": "geosparql:wktLiteral", "@value": …}` | object with `@type` and `@value` | `sh:datatype geo:wktLiteral` | model |
| patterns:… | PrimitiveType in patterns, specializes its base type; regex in PatternInformation (D36) | `type: string` + `pattern` | `sh:pattern` | `constr(pattern=…)` |

Instances write xsd values as plain JSON strings (D46 R2). common:Regex and common:RuleText are internal PrimitiveTypes (types of the PatternInformation and RuleInformation attributes), not value types. Language-tagged text is not a primitive (D25): it is the union unions:LangStringOrString of String and the data type common:LanguageTaggedValue, written `{"@value": …, "@language": …}`.

## Property catalogue, Enumerations and Patterns

**Property catalogue** (D15, D63) has one row per property CURIE.

| Column | Meaning | UML |
| --- | --- | --- |
| Property | Property CURIE | Attribute or association end of the abstract catalogue class \<Prefix>Properties in the vocabulary's package (SchemaProperties, CdifProperties, …; D72 GQ-17) |
| Serialized key | JSON key where it is not a valid UML name (query-input; D41 (4)) | KeyInformation attribute; the IRI is prefix + serialized key (D72 GQ-11) |
| Widest type, Min, Max | Derived by extract/catalogue\_widest.py from the class rows (D63): the union of their value types and the widest bounds | Type and multiplicity of the catalogue member |
| Extension rationale | Why CDIF's range or domain goes beyond the source vocabulary (D24, D71) | Explanatory note of the member's comment (D79 (4)) |
| Status, Notes | Review state and remarks | – |
| Source definition, Source range, Source domain, Range extension, Domain extension, Used by, Check (grey) | Computed from the pinned vocabulary files (D24, D51, D71): the source's declared range and domain, where CDIF goes beyond them, how many class rows use the property, row problems | Source definition section of the comment |

Every row in Properties must have its property here and may only narrow it (conformance, D63: a type conforms if it equals the widest type, is one of its alternatives, or is a union of conforming alternatives; a pattern conforms to its base type, an xsd lexical type to String). A class property is linked to its entry implicitly when the property is in the class's own vocabulary, otherwise by one class-level dependency \<Class>\_uses\_\<Vocabulary>Properties (Properties: Catalogue link). Union traceability (U11) goes through the catalogue entry, not through property-level dependencies, which EA drops (D73).

**Enumerations** (D23) has one row per literal: the enumeration (a row in Classes with Kind enumeration), the literal name (an identifier), the exact serialized Value where it differs (`xsd:anyURI`, `\r\n`), Source IG, Status, Notes and Check. In UML an Enumeration with EnumerationLiterals; a Value is an attribute of the package's read-only LiteralInformation data type, named enumeration + literal (xsdDataTypeAnyURI), with the value as default (D81 (3); formerly the literal's specification, D72 GQ-23); JSON Schema `enum`; SHACL `sh:in`; Pydantic `Enum` or `Literal`.

**Patterns** (D36) has one row per pattern type in the reserved package patterns (patterns:HttpUrl, patterns:Email, patterns:Iso8601Interval, patterns:HexBinary, …): Base type (D63: the type the pattern narrows, String or xsd:anyURI), Regex, Source IG, Status, Notes and Check. In UML a PrimitiveType specializing its base type, plus an attribute of the patterns package's PatternInformation holding the regex as default value (lowerCamel name, D72 GQ-10); JSON Schema `pattern`; SHACL `sh:pattern`; Pydantic a constrained `str`.

## Information data types in the model

Several sheets end up as read-only attributes with default values of data types at package level, because UCMIS has no tagged values:

| Data type | Where | Fed by |
| --- | --- | --- |
| PackageInformation | every package with elements, and CDIFModels | Namespaces, Profiles (titles, versions, namespaces, documentation, profileRoot, repeatableValueForm; D48, D65) |
| PatternInformation | patterns | Patterns: Regex |
| KeyInformation | packages with serialized keys | Property catalogue: Serialized key |
| RuleInformation | every package that owns rules | Rules; recommended rows of Profile selection (D56); Min value / Max value of Properties (D66); Profiles: conformsTo (D78 (5)) |
| SelectionInformation | every profile package | Profile selection (D75 (2)) |

## Documentation and files

Definitions, examples and explanatory notes are written in rST files, not in the workbook (D43): docs/\<XMI prefix>/\<Name>.rst per class and per catalogue class (with a Properties section for per-property text), and docs/\<prefix>/index.rst per package and profile. The generator (Stage 5) joins them to the model by qualified name, inserts the Source definition from the pinned release (D26), adds generated definitions where no text exists (unions, enumerations, information types, profile classes; D79) and writes one rST ownedComment per element. Profile notes go to the SelectionInformation attribute and to the profile class (D72 GQ-33, D75, D79 (3)). docs\_tools/check\_docs.py reports elements without text and text without an element; the generator treats a docs entry without an element as an error.

The workbook itself is built from the CSV files in workbook\_src by wb\_build.py; after editing it in LibreOffice, Excel or Google Sheets, wb\_export.py writes the input columns back. extract/catalogue\_widest.py derives the catalogue's widest types and extract/compose\_check.py checks profile composition; both must pass before the build. The model is generated by `python3 -m generator` (checks, Universe, profiles, comments, XMI, divergence report; GENERATOR\_PLAN.md).

## Support sheets

These sheets help editing and analysis; none of them is generated into the model or the schemas.

**Value-type scan** has one row per property occurrence in the seven 1.1 JSON Schemas that has more than one value branch. It reduces the branches to model terms so the Unions sheet can be filled consistently.

| Column | Meaning |
| --- | --- |
| Result | `union`, `superclass + rule`, `no union: one type`, `no union: reference only`, `needs review` |
| Property, Owner class(es), Profiles (schemas) | Where the occurrence was found; `(inferred)` marks owners derived from the schema path |
| Alternatives after reduction | The real alternatives after removing `@id`-only branches, array/scalar duplicates and constraint-only branches |
| Embedding, JSON shape | What the removed branches mean: `either` = a bare `@id` is also accepted |
| Proposed union | Suggested union name, existing or new |
| Named def in schema | Named schema definition used, if any |
| Notes | Consistency findings; `INCONSISTENT` = the same class has different value types in different schemas |

**Checks** has one row per data sheet (Classes, Properties, Unions, Profile selection, Rules, Property catalogue, Enumerations, Patterns): rows with problems, rows, open rows, and a total. It is the first place to look after editing; the target is "Total 0 problems".

**Lists** has one column per controlled vocabulary (Kind, YesNo, Identity, Embedding, JSONShape, Requirement, RangeCheck, Source, RuleKind, EnforcedIn, Severity, Status, Primitive; TypeMatch is a leftover of the dropped column). It feeds the dropdowns and the checks; the export and the generator use the same values (wb\_schema.py).

**README** holds the legend, the sheet descriptions, the union rules U1–U11, the conventions (identifiers, naming, documentation, generator conventions D72) and the workflow; it is regenerated with the workbook.

## Decisions behind the mappings, and what is open

The mappings rest on the decision sheet, D01–D80 (decisions/decisions.csv). The main groups:

- **Authority and tooling.** The UML model is the single normative source (D01), generated from the workbook (D27) and validated by regenerating the artifacts and by Eclipse UML2 (D28).
- **Packages, namespaces, names, ids.** D10, D11, D31, D41, D42, D48, D54.
- **Types.** Primitive types D46; patterns D36, D63; unions D14, D20, D25, D73, D74; enumerations D23; data types D47, D60; conformance D63.
- **Classes and properties.** Generalization D16, D17, D52; embedding D19, D47, D77; @id D38, D76; RDF typing and co-typing D18, D40, D44, D58; catalogue D15, D24, D63, D71; DDI-CDI keys D29.
- **Profiles.** D12 as amended by D57 (composition), D75 (own rows, SelectionInformation, profile classes only where narrowed, entry points) and D78 (profile unions, profileRoot, rule names, conformance rule); recommended D39, D56.
- **Rules.** D22 (grammar and RuleInformation), D66 (ranges), D68 (rules from the 1.1 SHACL).
- **Documentation.** D26, D43, D51, D79.
- **Generator choices.** D72 (GQ-01–38), D76–D80.

Still open:

- **TabularTextDataSet (D32)** is parked for the CDIF authors; its properties are not entered.
- **Questions for the authors** (reports/Questions\_for\_the\_CDIF\_authors.md): among them the 15 drafted catalogue rationales, the bootstrapped documentation files, and the w3id IRIs used by the entry points (D80 (5)).
- **UCMIS conformance (D81, decided).** The generated XMI uses UCMIS extended by four items (Dependency; redefinedProperty; LiteralInteger and LiteralBoolean default values; a default value on a class attribute, time:hasTRS), proposed as a UCMIS extension. Literal values went to LiteralInformation and Identifier/DescriptorValueEntry became classes without @id, so EnumerationLiteral.specification and aggregation on data type attributes are gone (reports/UML\_model\_description.md, section 7).
- **EA round trip.** Pending on the maintainer's machine (generator/tools/EA\_ROUNDTRIP.md); its results may add decisions.
