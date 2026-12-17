# cdifm2t – specification

Version 0.19 · 17 Dec 2026 · Joachim Wackerow

This specification defines a new Python tool, **cdifm2t**, that reads the generated CDIF UML model (`cdif-model.xmi`) and writes JSON Schema, SHACL, Pydantic models and Sphinx/RST documentation with PlantUML. Questions Q-01 to Q-28 were settled on 10 Dec 2026 and Q-29 on 11 Dec 2026 (changed by D88 on 16 Dec 2026); Q-30 is open. All are recorded in the decisions register at the end.

## Purpose and status

- **Why a new tool.** The new CDIF model encodes profile scope, JSON keys, types and rules in ways the generic UCMIS generator ucmism2t does not understand. Almost all CDIF-relevant queries would have to be new, and the Acceleo build cannot be run in the assistant's environment. A Python tool can be generated, run and tested end to end there; ucmism2t stays unchanged for the generic UCMIS case.
- **How the code relates to this text.** The Python code is written from this specification and updated when it changes. Every requirement has an ID (for example `JS-07`), at least one acceptance test, and a citation in the code where it is implemented. Changes start here, not in the code.
- **Requirement IDs.** Prefixes: `GEN` general, `OUT` output catalogue, `RM` resolved model, `JS` JSON Schema, `SH` SHACL, `PY` Pydantic, `DOC` documentation, `REP` reports, `NF` non-functional, `RT` rule translation, `CTX` JSON-LD context, `TXT` plain text, `CMP` comparison with 1.1, `TST` tests, `CHG` change process. **MUST**, **SHOULD** and **MAY** have their usual meaning.
- **Status.** Version 0.13 (Q-01 to Q-28 agreed on 10 Dec 2026, Q-29 on 11 Dec 2026; Q-30 open; 0.10 to 0.12 add clarifications from implementation; 0.13 follows model release CDIF 2.0; 0.14 implements D88: the closed check is a report, not a validity test; 0.15 implements D89: Core ignores `schema:hasPart`, recursive properties are checked by type in SHACL; 0.16 implements D90: the path step `( one or more of PATH )`, the condition `PATH has type X` and the rule kind scope, which narrows a class's SHACL targets; 0.17 implements D91: the review report also lists undeclared profile content; 0.18 implements D93: each profile stands alone, composition belongs to the composite profiles (CDIFComposites), which get entry points of their own, and JS-04a is removed; 0.19 implements D97: the `@type` of a node is always an array). This file is the master copy (CHG-05); the fixtures and test records are in `fixtures/` and `records/` next to it, and `traceability.csv` is generated from them. The history of the draft is in `CHANGELOG.md`.
- **Changes** follow section 11: a change to this file first, naming the requirement IDs, then fixtures, code and tests.

## 1 Scope and inputs

cdifm2t turns one model file into the CDIF artifacts; the interface specification says what the model means, this specification says what the tool writes and how it is checked.

| ID | Requirement |
| --- | --- |
| GEN-01 | The tool MUST read exactly one input, `cdif-model.xmi`, as described in *CDIF UML model: interface specification for downstream generators* (9 Dec 2026, after D84). It MUST NOT read the workbook, `docs/` or any other toolkit file. |
| GEN-02 | The interface specification is normative for the meaning of every model construct, including its mapping table (section 9). This specification adds output form, layout, Pydantic conventions, documentation, reports and tests. A conflict between the two is a defect in this specification. |
| GEN-03 | The tool covers the CDIF model only. ucmism2t stays unchanged and keeps serving the generic UCMIS case. |
| GEN-04 | The tool MUST NOT import the model generator's code (`generator/*.py`), so that the XMI is the only interface and both tools are checked against each other. The one exception is the rule grammar (GEN-05). |
| GEN-05 | The rule parser is a vendored copy of `generator/rule_grammar.py`, the reference implementation, kept identical by a parity test (Q-01). |
| GEN-06 | The tool MUST reject an XMI with items outside section 2 of the interface specification, and report every element it did not map (conformance test 1). |
| GEN-07 | The tool MUST write output for a fixed model release, identified by `majorVersion` and `minorVersion` in `CDIFModels.PackageInformation`, and record that release in every artifact and report. |

**Targets and phases.** Phase 1: JSON Schema, SHACL and Pydantic, profile artifacts and entry points. Phase 2: Sphinx/RST documentation with PlantUML.

**Also in scope:** a JSON-LD `@context` per profile, built from PackageInformation, so that SHACL can run on the same test instances as JSON Schema (Q-02). **Out of scope:** OWL/Turtle vocabularies, ShEx and XSD; generating or editing the model; publishing to w3id.

## 2 Output catalogue

The tool writes per profile one open artifact and one entry point per target, using the names the reference set in `out/entrypoints/` already fixes (D75 (1), D80 (5)); the 7 profiles are cdifCore, cdifDiscovery, cdifManifest, cdifDataDescription, cdifDataStructure, cdifConceptScheme and cdifCodelist. Each profile stands alone (D93): its entry point composes the profile only. Composition belongs to the composite profiles of the model (packages in `CDIFComposites`, IS 3, D93): per composite the tool writes the three entry files and a Pydantic module, with `<composite>` in place of `<profile>`; the 4 composites are CoreDiscovery, DiscoveryDataDescription, DiscoveryDataDescriptionStructure and cdifComplete.

| Artifact | File name | Identifier | Phase |
| --- | --- | --- | --- |
| JSON Schema, profile (open) | `<profile>.schema.json` | `$id` = file name, relative (as in the reference set); an absolute base once the w3id IRIs are confirmed (Q-03) | 1 |
| JSON Schema, entry point (open, D88) | `<profile>.entry.schema.json` | `$id` = file name; `allOf` `$ref` by file name | 1 |
| JSON Schema, unselected properties report (D88) | `<profile>.unselected.schema.json` | `$id` = file name; self-contained (`$defs`) | 1 |
| SHACL, profile shapes | `<profile>.shacl.ttl` (Q-04) | graph `<conformsTo>/shapes` | 1 |
| SHACL, entry point | `<profile>.entry.shacl.ttl` | `<conformsTo>/shapes/entry` (a composite: `<entryIri>/shapes/entry`), `owl:imports` of each shapes graph | 1 |
| JSON-LD context | `<profile>.context.jsonld` | prefixes and namespaces from PackageInformation (Q-02) | 1 |
| Pydantic | `cdif_models/<profile>.py`, `cdif_models/<composite>.py` (no classes, PY-10) + shared `cdif_models/_runtime.py` | package `cdif_models` (Q-05) | 1 |
| Entry point index | `entrypoints.json` (profiles), `composites.json` (composite profiles, D93) | same structure as the reference set | 1 |
| Scope manifest | `scope/<profile>.scope.json` | classes, selected properties, redefinitions per profile (RM-10) | 1 |
| Reports | `reports/` | see section 8 | 1 |
| Sphinx sources | `doc/` with RST, PlantUML `.pu`, Vega and appendix data | layout as ucmism2t's CDIF docs (DOC-01) | 2 |

| ID | Requirement |
| --- | --- |
| OUT-01 | Output goes into one directory given on the command line, with the subfolders above; the tool MUST NOT write anywhere else. |
| OUT-02 | Profile names and conformance IRIs come from the model (profile package name, the conformance rule's `has value <IRI>`); none are typed into the tool. |
| OUT-03 | No Universe-wide artifacts in phase 1 (Q-06). |
| OUT-04 | The w3id IRIs are used as the model states them, even while they await confirmation by the CDIF authors. |

## 3 Resolved model

All CDIF knowledge is computed once, in a resolved model built from the XMI; the writers for JSON Schema, SHACL, Pydantic and documentation only read it, so the targets cannot disagree on what a profile contains or how a property is keyed.

| ID | Requirement | Interface spec |
| --- | --- | --- |
| RM-01 | The reader parses the canonical XMI into elements keyed by `xmi:id`, resolves `idref`s and the three `PrimitiveTypes.xmi` hrefs, and applies UML defaults for missing elements. | 2 |
| RM-02 | Every classifier gets exactly one kind: concrete or abstract Universe class, value or context class, DataType, LanguageTaggedValue, union, profile class, profile union, enumeration, pattern type, primitive type, catalogue class, or one of the seven information data types. Information data types are never emitted as schema types. | 3, 4 |
| RM-03 | Inheritance is single; inherited properties and rules are copied down to concrete subclasses (D16). | 4.1, 7.4 |
| RM-04 | Each class gets its Type values, its identity (`@id` required, allowed or not allowed) and its co-types and `uses` dependencies. | 4.2, 4.3, 6 |
| RM-05 | Each property gets its JSON key and IRI, multiplicity, single-or-array form, ordering, embedding (composite, shared, none), default value, string constraints and flattened union alternatives. | 4.4, 5 |
| RM-06 | Each profile gets its selection, its profile classes and unions (narrowed properties replacing Universe ones), its root classes, and its reach closure for the entry point; a profile stands alone (D93: the model has no `dependsOn`). Each composite profile (a package in `CDIFComposites`, IS 3, D93) gets its title and `entryIri` from its PackageInformation, its members (the suppliers of its `<Composite>_hasMember_<Profile>` Dependencies, in the model's profile order, since the canonical XMI sorts the Dependencies by `xmi:id`) and its roots (the members' `profileRoot` classes in member order, each once); its reach follows from these roots. A narrowing belongs to the class its profile class stands for, not to the redefined property: it applies on that class and on subclasses that inherit the selection from it, but not on a subclass that selects the property itself (CDIF 2.0: two profile classes narrow the inherited variable link of `cdi:DataStructureComponent`; `schema:name` is narrowed on `schema:MediaObject` and selected as optional on `schema:DataDownload`). | 7.1–7.3 |
| RM-07 | Each rule is parsed (GEN-05), its paths resolved against the model, and placed on its `appliesTo` class and all subclasses; the targets that can express it are recorded per rule. | 7.4 |
| RM-08 | Each comment is parsed with docutils into its sections; a plain-text form of each section is derived by stripping markup, never by editing the text. | 8 |
| RM-09 | Every resolved element keeps the `xmi:id` it came from, or the decision it implements for elements added by rule (closed entries of the unselected properties report, singleRoot, `idRef`, `typedLiteral`, D59 exclusion). | 10 (2) |
| RM-10 | The resolved profile scope is written as `scope/<profile>.scope.json`, so any other tool (ucmism2t, review scripts) can check against it. | – |
| RM-11 | Iteration order is deterministic (sorted by `xmi:id` unless a target needs model order, such as enumeration literals); the same XMI gives byte-identical output. | – |
| RM-12 | Writers MUST NOT read the XMI themselves; anything they need is added to the resolved model first. | – |

## 4 JSON Schema

The JSON Schemas serve the purpose of the published CDIF 1.1 `*StructuredSchema.json` files: validating a JSON-LD record of a profile in compact form with CURIE keys. Construct by construct they follow the mapping table in section 9 of the interface specification; the requirements below fix what that table leaves to the generator.

| ID | Requirement |
| --- | --- |
| JS-01 | Dialect JSON Schema 2020-12; every file validates against the meta-schema. |
| JS-02 | One `$defs` entry per concrete class, DataType, union and pattern type in the profile, named by its `xmi:id` (`schema.Dataset`), the convention of the reference set's `closed-<xmi:id>` entries. Shared helpers `idRef` and `typedLiteral` as in the reference set. |
| JS-03 | A record is one tree, with no top-level @graph (Q-28). The schema root is `anyOf` of the `$ref`s to the profile's root classes (`profileRoot`). |
| JS-04 | Profile schemas are open: no `additionalProperties: false`, no `unevaluatedProperties`. All CDIF schemas are open world (D88); closedness appears only in the unselected properties report (JS-12), which is not a validity test. |
| JS-05 | Each property's value schema follows its single-or-array form, `@list` or array form of an ordered property (IS 5.3), embedding and union alternatives as resolved (RM-05); `required`, `minItems`, `maxItems`, `uniqueItems`, `default`, `minLength` and `pattern` as the model states. |
| JS-04a | Removed by D93 (16 Dec 2026). It made a profile schema carry route-only properties and `$defs` entries for every class in the entry point's reach. A profile schema now checks only what the profile selects: its selected classes, its roots and the classes its rules are placed on (JS-02), and on each only the selected properties. A selected class that the profile's own selected properties do not lead to from a root (Data Structure's `schema:DataDownload` under a `schema:Dataset` root; Data Description's physical mappings) is not reached by the JSON Schema and Pydantic tree, in a profile or a composite entry point (whose members are checked independently); SHACL still checks it, because its shapes target by type (records R-ds-04, X-variablemeasured-string). |
| JS-13 | A class that a selected property leads to but the profile does not select gets a stub entry (D93): its Type values (`@type` required and checked, JS-07's type check) and its identity (`@id` required, allowed or `false`, IS 4.3), its properties open, no rules; the description says that the profile does not select the class. cdif_artifactgen writes the same stub entries (its assumption A3). SHACL: a stub shape `#<xmi:id>-stub` with `sh:nodeKind` and the `rdf:type` `sh:hasValue` shapes, reached by `sh:node` (SH-04); Pydantic: a stub class with `type_` and `id` only (PY-11). A DataType the profile does not select keeps its entry without properties (JSON Schema, Pydantic) and `sh:nodeKind sh:BlankNodeOrIRI` (SHACL). |
| JS-14 | A class the profile checks (JS-02) that has Type values but that no selected property of the profile leads to from the roots (embedded or shared values, co-types included) is applied wherever a node carrying all its Type values occurs, as SHACL targets it by type (D93). Only the head of such a chain is listed; the classes it leads to are checked through its entry. JSON Schema: `$defs/walk`, which descends every array and object value and applies `if` (all Type values) `then` the class's entry, referenced from the document's `allOf`; Pydantic: `WALK` (class, Type value forms) in the module, applied by `load` to every node of the record, its errors reported with `EntryError` (PY-14). cdif_artifactgen writes the same walk (its assumption A2). CDIF 2.0: PropertyValueSpecification in Discovery; DescriptorVariable, TabularTextDataSet, the three mappings and DataDownload in Data Description; DataDownload in Data Structure. |
| JS-15 | The `@type` of a node is an array of strings, also with one type (IS 4.2, D97; cdif-umlmodel#5): `type: array`, `items` strings, and JS-07's check that it contains each Type value; a bare string is rejected. A typed literal's `@type` stays a single string (IS 4.6). Conditions on `@type` (co-types, `@type contains X`) keep accepting both forms. |
| JS-06 | A narrowed property in a profile class replaces the Universe property in that profile's `$defs` entry; the profile class's own name never appears (7.2). |
| JS-07 | Rules map as in 7.4 of the interface specification (`if`/`then`, `anyOf` of `required`, `oneOf`, `not`). A rule JSON Schema cannot express, and every warning, becomes a note in the `description` of the class entry: rule ID, severity and message. |
| JS-08 | `title` = the element name; `description` = plain text of Definition, then Source definition, then rule notes, separated by blank lines. |
| JS-09 | `examples` from the Examples sections where a snippet parses as JSON (Q-07). |
| JS-10 | The tool generates the entry point (Q-16): `allOf` of the `$ref` to the profile's schema alone (the profile stands alone, D93), or for a composite profile of the `$ref`s to its members' schemas in member order; open world, no closed `$defs` and no root `anyOf` of closed entries (D88, amending D82 (3) and D84 (2)). It MUST be JSON-equal to the reference file in `out/entrypoints/` for the same model release; any difference is a defect in one of the two tools. The comparison leaves out `description` texts and the composed-rule members (`if` root Type value `then` rule) that cdifm2t adds and the reference set does not carry. |
| JS-11 | Key order inside each object is stable (RM-11); files are written with 2-space indentation and a trailing newline. |
| JS-12 | The tool generates the unselected properties report `<profile>.unselected.schema.json` (D88): the closed check of 7.3 as it stood in the entry point before D88, one `closed-<xmi:id>` entry per class in the reach (the union of all profiles' selections per class plus co-types, D84 (2)) with `additionalProperties: false`, plus `idRef` and `typedLiteral`; the root is the `$ref` to the single root's closed entry, or `anyOf` of them for several roots. Title `<Title> <Version> - unselected properties report`; the description says that it is not a validity test, that its errors list properties no CDIF profile selects, for a reviewer to tell a typo from an extension, and that validity is decided by the entry schema. **Undeclared profile content (D91, IS 7.3).** For a class that the entry point's own profiles (the profile alone, or a composite's members, D93) select, through the class itself, an ancestor or a co-type, each allowed key that another CDIF profile selects but none of the entry point's profiles does is listed too: its value in the closed entry is `{"not": {}, "description": "<key>: undeclared profile content (D91): selected by <profiles>, which this entry point (<entry profiles>) does not include. Review: declare the profile, or the key is outside CDIF."}`, the selecting profiles sorted, the entry profiles in composition order (`schema:variableMeasured` on `schema:Dataset` in Core, selected by cdifDataDescription and cdifDiscovery). The reach is unchanged. The report is relative to one entry point: for a standalone profile it lists the keys of every other profile (Discovery's report lists Core's keys, D93); a record declaring several profiles is reviewed with the composite of those profiles, whose report lists none of them (the tool does not intersect reports). It MUST be JSON-equal to the reference file in `out/entrypoints/`, apart from the `description`. |

## 5 SHACL

The shapes serve the purpose of the published CDIF 1.1 `*Rules.shacl` files: validating the RDF graph of a profile's record after JSON-LD processing. Construct by construct they follow section 9 of the interface specification.

| ID | Requirement |
| --- | --- |
| SH-01 | Turtle; SHACL Core, plus SHACL-SPARQL where the interface specification requires it (longer comparison paths, the singleRoot check) and for the rule shape targets of RT-08. Every file parses with rdflib and validates against the SHACL-for-SHACL shapes. |
| SH-02 | Shape IRIs are `<shapes graph IRI>#<xmi:id with . replaced by _>`, the convention of the reference set (`#closed-cdi_AttributeComponent`). |
| SH-03 | `sh:targetClass` only where a class's Type value is its own CURIE; all other shapes are reached by `sh:node` (4.2). Abstract classes have no shape; their properties and rules are copied into the subclass shapes (D84 (7)). A context class reached through a recursive property (SH-04; `cdif:DatasetPart`) gets a target shape `#<xmi:id>-target` with the SPARQL target of RT-08 and `sh:node` of its shape, in the profiles that select the class only (D89). Every target of a class's nodes, the `-target` shape and the rule shapes, is narrowed by the class's scope rules (RT-13, D90). |
| SH-04 | One property shape per property: `sh:path` = property IRI, `sh:minCount`/`sh:maxCount`, value constraint by kind (`sh:datatype`, `sh:node`, `sh:nodeKind`, `sh:or`, `sh:in`, `sh:pattern`); an ordered property gets the list-head shape (a non-empty list or a plain value, IS 5.3, D85 (B)) and the list-member shape of 5.3. A recursive property, one whose value classes reach the property's own class again through the class alternatives that a shape checks by `sh:node` (a cycle; computed from the model per profile), checks only the type of each value: `sh:class` of the value class's first Type value instead of `sh:node`, keeping the `sh:nodeKind sh:IRI` alternative where the embedding allows a reference. Each value is checked by its own target shape instead (SH-03). Nested `sh:node` through a cycle grows with the depth of the data, beyond pyshacl's default `max_validation_depth` of 15 at three levels of package parts (D89). A value class with a `-target` shape of its own (SH-03; `schema:Dataset` `schema:hasPart` to `cdif:DatasetPart` in Manifest) is likewise checked by `sh:class` only, so that a failing value is reported once, on the value, not also on its holder (D90); other properties keep `sh:node`. A value class the profile does not select is checked by `sh:node` of its stub shape (JS-13, D93). |
| SH-05 | Profile shapes are open: no `sh:closed`. |
| SH-06 | Rules map as in 7.4: `sh:or`, `sh:xone`, `sh:not`, `sh:lessThan(OrEquals)` or SPARQL, with `sh:severity` from the rule and `sh:message` from the rule's Definition. Recommended properties are warning rules already in the model (D39/D56) and need no extra handling. |
| SH-07 | The profile root shape for `schema:Dataset` excludes catalog record nodes (D59 (1)) and package parts (D89), in every profile, whether or not the profile selects the context class: every condition of every untargeted context class sharing the class's Type value is an alternative of the `sh:or` before the class's constraints, in the `-target` shape and in the rule shapes (RT-08). A context class's rule `then=schema:additionalType has value X` gives `[ sh:property [ sh:path schema:additionalType ; sh:hasValue X ] ]`; its rule `then=(inverse of P) present` (ruleMF14) gives `[ sh:property [ sh:path [ sh:inversePath P ] ; sh:minCount 1 ] ]`. |
| SH-08 | `sh:name` = element name; `sh:description` = plain text of Definition and Source definition. |
| SH-09 | Prefixes come only from PackageInformation; only prefixes used in the file are declared. |
| SH-10 | The entry point (closed shapes with `sh:ignoredProperties ( rdf:type )`, `sh:severity sh:Info` and the `sh:message` "Property not selected by any CDIF profile: review (a typo or an extension; D88).", one per Type value and closed over the union of the properties of all reached classes that share it, property shapes that close nested values by `sh:node`/`sh:or` also of severity `sh:Info` (D88: a report, not a violation); a key that is undeclared profile content (D91, JS-12) gets `sh:property [ sh:path <key> ; sh:maxCount 0 ; sh:severity sh:Info ; sh:message "<the JS-12 text>" ]` instead of its allowed-property shape, and for a Type value shared by several classes it is listed if some member class lists it and no member class selected by the entry point's profiles declares it; the singleRoot SPARQL constraint, and the at-least-one-root constraint of Q-27 on a fixed sh:targetNode, once the reference set carries it) MUST be isomorphic as an RDF graph to the reference file in `out/entrypoints/`. The comparison leaves out `rdfs:comment`, the Q-27 shape (until the reference set carries it) and the composed-rule shapes. Validity is judged with `sh:Info` results allowed (pyshacl `allow_infos=True`); the singleRoot, at-least-one-root and composed-rule shapes stay violations. |

## 6 Pydantic

The Pydantic models let Python users load, validate and write CDIF records as JSON documents; they have no published 1.1 counterpart, so their conventions are set here. They validate the JSON document, like the JSON Schemas; the RDF graph is SHACL's job.

| ID | Requirement |
| --- | --- |
| PY-01 | Pydantic v2; Python 3.11 or later (Q-08). |
| PY-02 | One module per profile, one module without classes per composite profile (PY-10, D93), plus a shared, hand-written runtime module `_runtime.py` with `IdRef`, `LangString`, `TypedLiteral`, `ListValue[T]`, the single-or-array type, the `@type` discriminator, the rule interpreter, the warning categories `CdifRuleWarning`, `CdifUnselectedWarning` and `CdifUndeclaredWarning` (D91), the record-level checks, `validate_entry`, `unselected_properties`, `undeclared_properties`, `as_list` and `resolve`. Generated modules import only the runtime module, Pydantic and the standard library. |
| PY-03 | Class names = UML class names, which are unique across the Universe; the tool MUST stop with an error if two would collide. Field names = snake\_case of the UML property name, `alias` = the serialized CURIE key, `populate_by_name=True` (Q-09). |
| PY-04 | `type_` with alias `@type` and `id` with alias `@id` follow Type values and identity (interface spec section 9); `type_` is a list of strings (JS-15, D97). Unions use a callable discriminator over the `@type` array, since a `Literal` discriminator rejects arrays (D14); where the Type values do not decide between the alternatives (two alternatives share a Type value, or more than one is untyped) the union is a plain Pydantic union, which has the `anyOf` semantics of JSON Schema, and `reports/pydantic_notes.md` lists it. Co-types (D18): see Q-30. |
| PY-05 | Profile modules are open (`extra="allow"`, unknown keys kept in `model_extra`), like the profile schemas; `load` validates against the open module. Properties no CDIF profile selects are reported by `validate_entry` as warnings (Q-29, D88, PY-18), not by a closed model variant (Q-10). |
| PY-06 | Each rule is stored in the module as its parsed AST (data) and evaluated by the runtime interpreter on the JSON form of the record (`model_dump(by_alias=True)`) in a `model_validator(mode="after")` on the `appliesTo` class and its subclasses (Q-20). Violations raise validation errors, warnings call `warnings.warn` with `CdifRuleWarning`; the message is the rule's Definition and the validator's docstring gives the rule ID and text (D84 (8)). Graph-only rules (inverse paths, is a value of across nodes) are listed in the module docstring, not implemented. |
| PY-07 | Docstrings and `Field(description=...)` = plain text of Definition and Source definition. |
| PY-08 | `model_validate` of a record followed by `model_dump(by_alias=True, exclude_unset=True)` gives back JSON equal to the input. |
| PY-09 | The generated code passes `mypy --strict` and `ruff`, checked as an acceptance test (Q-11). |
| PY-10 | Composition (Q-18, D93): each profile module holds only its own selection, and a profile stands alone. `validate_entry(record, entry)` validates the record against the module of the profile, or, for a composite profile, against the module of each member, which gives the conjunction of JSON Schema `allOf` because the modules are open; it runs the record-level checks (PY-15, Q-28) and the unselected properties report (Q-29, PY-18) once, applies the composed rules (RT-04) and returns the typed object from the profile's module, for a composite from its first member's module. Errors from all of them are reported together (`EntryError`); unselected properties and undeclared profile content are warnings, not errors (D88, D91). A composite's module `cdif_models/<composite>.py` holds `PROFILE`, `ENTRY_IRI`, `COMPOSITION` (the members), `ROOTS`, `COMPOSED` and `CLOSED` of its entry point and `validate()`; `cdif_models.COMPOSITES` lists the composites. |
| PY-11 | Modules are self-contained (Q-19): each profile module defines every class it needs, mirroring the per-profile `$defs`; profile modules never import each other. |
| PY-12 | Single-or-array values keep the input's shape (`T \| list[T]`), so PY-08 holds; the runtime function `as_list(value)` gives a list either way (Q-21). |
| PY-13 | The runtime function `resolve(record, ref)` returns the node of the same record whose `@id` equals the `IdRef`; validation does not use it (Q-22). |
| PY-14 | Each module offers `load(json) -> Root`, where `Root` is the discriminated union of the profile's root classes (`profileRoot`); it also applies the module's `WALK` (JS-14). |
| PY-15 | Record-level checks: a second node with the same `@id` in one record is an error, since SHACL cannot see it after JSON-LD processing (interface spec 7.3). |
| PY-18 | The unselected properties report (Q-29, amended by D88): each module carries `CLOSED`, generated from the same scope data as the closed entries of the unselected properties report (IS 7.3: the reach, the union of all profiles' selections per class plus co-types, the members of each key), and `ROOTS`; as in the SHACL entry graph, a class whose Type value is shared by several reached classes (or by a co-type client) allows the union of their keys. The runtime checks every node of the record against it and issues one `CdifUnselectedWarning` per finding (location, "property not selected by any CDIF profile on <class> (review: a typo or an extension; D88)"); the record stays valid. The public function `unselected_properties(record, profile)` returns the findings as (location, message) pairs. Undeclared profile content (D91, JS-12): in `CLOSED` such a key maps to its review message instead of its members, computed as in the SHACL entry graph (SH-10); the runtime issues one `CdifUndeclaredWarning` per finding with the JS-12 message naming the selecting profiles, does not check the key's value, and `undeclared_properties(record, profile)` returns these findings (`unselected_properties` keeps those of D88 only). JSON Schema (JS-12), SHACL (`sh:Info`, SH-10) and Pydantic thus agree on unknown properties and undeclared profile content (TST-07). |
| PY-19 | Rules on a node run in its `model_validator(mode="after")`, so they run only when the node's own fields validate; a record that breaks a field constraint and a rule on the same node reports the field error. The interpreter uses three-valued logic: without a record context a reference cannot be followed and counts as unknown (RT-07); with one, an unresolvable reference is a node without properties, as SHACL sees it (RT-09). A rule fails only when its result is false. |
| PY-16 | `model_json_schema()` is not used as an artifact; the JSON Schemas are generated independently, so the agreement test TST-07 compares two independent results. |
| PY-17 | The package has a `pyproject.toml`; its version is the model release (`1.1`) plus a patch number for the tool's own changes. |

Constructs map as follows (PY-04 to PY-06):

| Model construct | Pydantic |
| --- | --- |
| Concrete class | `BaseModel`, inherited fields copied in |
| Abstract class | base class whose fields the subclasses inherit |
| DataType | `BaseModel` without `type_` and `id` |
| Union | `Annotated[Union[...], Discriminator(callable)]` |
| Enumeration | `Literal[...]` of the serialized values |
| Pattern type | `Annotated[str, StringConstraints(pattern=...)]` |
| Multiplicity | `T`, `T \| None`, `list[T]` with `min_length`/`max_length`, or single-or-array, as the profile's `repeatableValueForm` says |
| Ordered | `ListValue[T]` (`{"@list": [...]}`) or `list[T]`, at least one value (IS 5.3, D85 (B)) |
| Embedding | composite: nested model; shared: `IdRef`; none: `Model \| IdRef` |
| Default value | field default |
| Profile class | its narrowed field types replace the Universe ones in that profile's module |

## 6A Rule translation

Each of the 90 rules is translated construct by construct with the fixed forms below (D22 (2): "each construct has a fixed template per target"); the rules use all constructs of the grammar except less than, is at most, is in scheme, is an IRI in namespace and exactly-one-of; 61 are violations and 29 warnings, 7 have an `if`, and 16 paths have two steps. Section 7.4 of the interface specification stays normative; this section adds the forms it leaves open.

| ID | Requirement |
| --- | --- |
| RT-01 | **Placement.** A rule goes into the entry of its `appliesTo` class and is copied into every subclass (D16): JSON Schema as a member of the class entry's `allOf`; SHACL as a rule shape (RT-08); Pydantic as a validator on the class. |
| RT-02 | **Conditional rules.** JSON Schema `{"if": C, "then": E}`; SHACL `sh:or ( [ sh:not C ] E )` (Core, no SPARQL); Pydantic: E is checked only when C holds. Several effects joined by `and` are `allOf` / `sh:and` / all checked. |
| RT-03 | **Severity and message.** Violations go to all three targets where the construct allows; warnings to SHACL (`sh:Warning`) and Pydantic (`CdifRuleWarning`) only, and as a note in the JSON Schema description. A SHACL rule shape carries `sh:severity` and `sh:message` from the rule's Definition, and so does each of its top-level property shapes, because SHACL reports a result with the severity of the shape that produced it (fixture F11). |
| RT-04 | **`profiles A and B composed`** (1 rule, ruleDD09) is decided per entry point: the rule is emitted only into entry points whose composition holds both profiles, never into a profile artifact; since D93 these are composite entry points only (ruleDD09: DiscoveryDataDescription, DiscoveryDataDescriptionStructure, cdifComplete). JSON Schema: a member of the entry point's `allOf`; SHACL: a shape in the entry graph; Pydantic: run by `validate_entry`. |
| RT-05 | **Value forms in JSON.** A property value is single or an array (RM-05), when ordered, a `{"@list"}` object or a plain array, at least one value (IS 5.3, D85 (B)). A literal is a plain scalar or `{"@value", "@type"}`; a language string is `{"@value", "@language"}`. The value of a reference-typed property (a class or `common:Resource`) is an `{"@id"}` object, and `has value <IRI>` accepts its CURIE and expanded forms there; a CURIE or IRI written as a plain string is a string literal in RDF and does not match (fixture F01). `@type` values are IRIs and also accept both forms. The boolean values `true` and `false` of the rule grammar (CDIF 2.0, D87) compare as JSON booleans, plain or as `@value`, and as `xsd:boolean` literals in SHACL; they never match the strings `"true"` and `"false"` (fixture S08). |
| RT-06 | **Quantifiers on paths.** `present`, `has value`, `@type contains` and `some item of` are existential: some value along the path satisfies them. `absent` is the negation of `present`; an empty array counts as absent. `every item of` and `every value of` are universal. `P matches pattern R` asserts that every value matches (as `sh:pattern`), and does not by itself require a value (fixture S07). JSON Schema realizes existential steps with `contains` and universal steps with `items`, both also accepting the single-value form. |
| RT-07 | **References in JSON paths** (Q-23). JSON Schema cannot follow a step whose value is an `{"@id"}` reference, so it never rejects a valid record because of one: a universal check lets a reference pass, and an existential check counts a reference as possibly satisfying. Such rules are marked partial in `rule_coverage.csv`. |
| RT-08 | **SHACL rule shapes** (Q-24). Each rule is its own node shape `<shapes graph>#<rule name>`, so severity and message stay per rule. It has `sh:targetClass` where the `appliesTo` class has its own Type value; a rule copied down from an abstract class gets one shape per concrete subclass, named `<rule name>-<subclass>` (fixture F14). For classes reached only by `sh:node` (context and value classes; 9 rules plus the recommendation warnings on them) it has a SPARQL target selecting the nodes reached through the properties whose resolved type is that class, as the 1.1 shapes do (fixture F03). A rule shape targeted at a Type value shared with a context class (`schema:Dataset`) carries the exclusion of SH-07 (D59, D89): in the `sh:or` form, or in a SPARQL-based rule as one `FILTER NOT EXISTS` per condition (`{ $this schema:additionalType X }`, `{ ?s0 P $this }`) (fixtures F01, F20). The target is narrowed by the class's scope rules (RT-13, D90). |
| RT-09 | **Pydantic semantics** are those of JSON Schema, plus every construct the JSON document can decide (equals, disjoint, count equals, comparisons, unique per language, `this` via the node's `@id`). Rule paths follow `IdRef`s inside the record through `resolve` (Q-25), which matches SHACL on a one-record graph; TST-07 lists these cases as known differences to JSON Schema. Inverse paths, `is a value of`, `( one or more of PATH )` and `PATH has type X` (D90) stay graph-only, as the interface specification says. |
| RT-10 | A construct a target cannot express is reported per rule in `rule_coverage.csv` (REP-03) and, for JSON Schema, written as a note in the class entry's description. |
| RT-11 | Each row of the construct table has a fixture (TST-08) with instances that satisfy and violate it, checked in all three targets. The current set: 31 fixtures (21 from model rules, 10 synthetic: S01–S09 and F22, whose rule CDIF 2.0 dropped), 77 instances, JSON Schema and SHACL in agreement. |
| RT-12 | **SPARQL-based constraints** use no nested SELECT, since pre-binding `$this` into it is not defined in SHACL-SPARQL; aggregates use `OPTIONAL` patterns with `GROUP BY $this HAVING` (fixture F15). `count of P equals count of Q` counts distinct values, as RDF does; an embedded node without `@id` is a blank node and counts as distinct from every other node, also in Pydantic (fixture F15, CDIF 2.0). |
| RT-13 | **Scope rules** (kind `scope`, D90, IS 7.4). A scope rule is not a constraint: its `then` says which nodes belong to its class, and no rule shape is emitted for it. SHACL narrows every target of the class's nodes to them, the `-target` shape (SH-03) and the rule shapes (RT-08), with the scope rules of the profile's composition and the Universe: a SPARQL target gets one `FILTER EXISTS` per conjunct of `then`, `FILTER NOT EXISTS` for a `not` (patterns `?this PATH ?v` for `present`, plus `?v a X` for `has type`, `?this a X` for `@type contains`); a `sh:targetClass` shape gets `sh:or ( [ sh:not` scope `] [` body `] )`, a SPARQL-based rule on it the filters in its query. JSON Schema and Pydantic write a note (the class entry's description; the module docstring) and `rule_coverage.csv` records outcome `note`, reason `scope`, in all three targets. The one scope rule, R-MF-15 (ruleMF15, `cdif:DatasetPart`), keeps files inside a download bundle, below a distribution or a `schema:DataDownload` through `schema:hasPart` at any depth, from being checked as dataset parts, as 2.0's CDIFCollectionMemberShape (fixture S09 for the grammar). |

**Group kinds.** At-least-one-of (14 rules): at least one listed property present; JSON Schema `anyOf` of `required`, SHACL `sh:or` of `sh:minCount 1` shapes. Mutually-exclusive (2 rules): no two listed groups both present, where a group `(a or b)` is present when either is (ruleDISC03); JSON Schema `not` of each pair, SHACL `sh:not` of each pair. Exactly-one-of (unused): `oneOf` / `sh:xone`.

**Construct table.** "Used" counts occurrences in the 90 rules of model release 1.1; "note" means a note in the JSON Schema description (RT-10); value comparisons accept the forms of RT-05.

| Construct | Used | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- |
| Path `P` (one step) | 91 | key `P` | `sh:path P` | key by alias |
| Path `P1/P2` | 16 | nested `properties`, quantified per RT-06 | sequence path `( P1 P2 )` | step through the values |
| Step through an ordered property | by model | through the `@list` or array items | `[ sh:alternativePath ( ( P [ sh:zeroOrMorePath rdf:rest ] rdf:first ) P ) ]` | through `ListValue` or the list |
| `(inverse of P)` | 3 | note | `[ sh:inversePath P ]` | graph-only, not checked |
| `( one or more of P )` (D90) | 0 (2.0: 2) | note | `[ sh:oneOrMorePath P ]`; SPARQL `(P)+` | graph-only, not checked |
| `this` | 2 | note | SPARQL `$this` | the node's `@id` |
| `P present` | 19 | `required`, non-empty | `sh:minCount 1` | at least one value |
| `P absent` | 2 | `not` `required` | `sh:maxCount 0` | no value |
| `P has value V` | 13 | some value `const` V | `sh:hasValue V` | some value equals V |
| `P has type X` (D90) | 0 (2.0: 1) | note | `sh:qualifiedValueShape [ sh:class X ]` ; `sh:qualifiedMinCount 1`; SPARQL `?this P ?v . ?v a X` | graph-only, not checked |
| `P matches pattern "R"` | 12 | `pattern` R on the string forms | `sh:pattern R` | `re.search` on every value |
| `@type contains X` | 11 | `@type` contains X's Type value | `rdf:type` `sh:hasValue` X's Type value | Type value in `@type` |
| `is a literal` | 5 | scalar or `{"@value"}` object | `sh:nodeKind sh:Literal` | scalar or `@value` |
| `profiles A and B composed` | 1 | RT-04 | RT-04 | RT-04 |
| `not` / `and` / `or` | 8 / 4 / 1 | `not` / `allOf` / `anyOf` | `sh:not` / `sh:and` / `sh:or` | boolean |
| `PATHS requirement required` / `forbidden` | 4 | `required` / `not` `required`, per path | `sh:minCount 1` / `sh:maxCount 0` | presence |
| `PATHS cardinality m..n` | 2 | `required` if m ≥ 1; `minItems`/`maxItems` (a single value counts 1) | `sh:minCount m`, `sh:maxCount n` | value count |
| `PATHS values restricted to A, B` | 3 | every value: `anyOf` of `@type` contains each Type value; references per RT-07 | `sh:or ( [ sh:class A ] [ sh:class B ] )` on the values (Type values) | `@type` of every value |
| `some item of P where (C)` | 1 | `contains` C | `sh:qualifiedValueShape C` ; `sh:qualifiedMinCount 1` | any value satisfies C |
| `every item of P where (C)` | 4 | `items` C | `sh:node C` on the property shape | all values satisfy C |
| `P has exactly n items where (C)` | 2 | `contains` C with `minContains` = `maxContains` = n | `sh:qualifiedValueShape C`, qualified min and max count n | count |
| `every value of P` PRED | 17 | `items`: PRED | property shape with PRED's parameters | all values |
| `every value of P where (F)` | 3 | `items`: F | `sh:node F` | all values |
| `every value of P where (F)` PRED | 5 | `items`: `if` F `then` PRED | `sh:node [ sh:or ( [ sh:not F ] PRED ) ]` | filter, then assert |
| `count of P equals count of Q` | 1 | note | SPARQL | compare counts |
| `P equals Q` | 2 | note | `sh:equals Q` (Q one step), else SPARQL | compare value sets |
| `P disjoint with Q` / `with this` | 2 | note | `sh:disjoint Q`; with `this` SPARQL | compare |
| `P less than Q` / `P at most Q` | 0 / 2 | note | `sh:lessThan` / `sh:lessThanOrEquals` (both one step), else SPARQL | all pairs |
| `P unique per language` | 4 | note | `sh:uniqueLang true` | languages of the values |
| `is between a and b` / `is at least a` / `is at most b` | 2 / 5 / 0 | `minimum`/`maximum` on number and `@value` forms | `sh:minInclusive` / `sh:maxInclusive` | numeric compare |
| `not ( PRED )` | 7 | `not` | `sh:not` | negate |
| `is a value of PATH` | 3 | note | SPARQL | graph-only, not checked |
| `is in scheme <IRI>` | 0 | note | `sh:node [ sh:path skos:inScheme ; sh:hasValue <IRI> ]` | per Q-25 |
| `is an IRI in namespace <IRI>` | 0 | `pattern` on the `@id` and string forms | `sh:nodeKind sh:IRI` + `sh:pattern` | prefix test |

**Differences from the 1.1 files.**

- The 1.1 Discovery shapes check latitude and longitude with `sh:minValue`/`sh:maxValue`, which are not SHACL terms, so validators ignore them. The generated shapes use `sh:minInclusive`/`sh:maxInclusive`; this difference is reported in `divergence_vs_1.1.md` (CMP-04).
- The 1.1 SHACL selects many focus nodes with SPARQL targets (46 `sh:SPARQLTarget`); the generated shapes use class targets and `sh:node` (SH-03), and SPARQL targets only for the rule shapes of RT-08.
- The 1.1 JSON Schemas express 9 rules with `if`/`then`; the generated schemas express every violation rule whose constructs allow it.
- The 1.1 Implementation Guide examples write `"schema:additionalType": ["dcat:CatalogRecord"]` as a plain string. The model types the catalog record's `schema:additionalType` as `common:Resource`, so a record must write `{"@id": "dcat:CatalogRecord"}`; the plain string is a literal in RDF and fails ruleCORE11 and the D59 exclusion. The model's own Core notes already mark the plain string as incorrect; the IG examples need the same correction. Because the D59 exclusion then no longer recognises the catalog record, every schema:Dataset rule also fires on the record node (test instance R-core-11-string).

**Decisions of this section:** Q-23 to Q-25 in the decisions register.

## 6B JSON-LD context, plain text and the 1.1 comparison

Three supporting rules used by all writers and tests: what the generated context contains, how comment text becomes plain text, and how generated output is compared with the 1.1 files.

**JSON-LD context.** The context holds prefixes only, because keys are CURIEs, references are `{"@id"}` objects and xsd values are plain strings without type coercion (D46 R2, interface spec 4.6).

| ID | Requirement |
| --- | --- |
| CTX-01 | `<profile>.context.jsonld` holds one prefix definition for every prefix used by the keys, Type values and enumeration values of the profile, which stands alone (D93), and by the Type values of the value classes its selected properties lead to (stub entries, JS-13 included), mapped to the namespace in PackageInformation (`rdfNamespacePrefix` → `rdfNamespaceUri`). No term definitions, no `@vocab`, no type coercion. |
| CTX-02 | Prefixes are sorted; a prefix that two packages map to different namespaces is an error. |
| CTX-03 | Profile schemas require `@context` on the root node, as the 1.1 schemas do. Accepted forms: an object, an IRI string, or an array of these. In the object form every prefix the model defines must map to the model's namespace; other entries are free, and no prefix is required on its own **(Q-26)**. |
| CTX-04 | The published IRI of the context is `<conformsTo>/context` once the w3id IRIs are confirmed **(Q-26)**; until then the context is a file only. |
| CTX-05 | Tests expand every test instance with the profile's context before SHACL validation (TST-07). |

**Plain text from rST** (RM-08). The 1,545 comments use 633 references, 263 inline literals, 18 literal blocks, 16 bullet lists, 6 definition lists, 1 table and no custom roles; the conversion covers exactly these.

| ID | Requirement |
| --- | --- |
| TXT-01 | The comment is parsed with docutils; the sections of interface spec 8 are taken by title. |
| TXT-02 | Paragraphs: whitespace collapsed, separated by one blank line. Inline literal, emphasis and strong: their text. Reference: its text, followed by `  (URI) ` when the text differs from the URI. Bullet list: one line per item starting ` -  `. Definition list: `term: definition`. Table: one line per row, cells joined by `\|`. Literal block: verbatim, as its own block. Comments: dropped. |
| TXT-03 | The result is UTF-8 without trailing whitespace; escaping is left to the JSON, Turtle and Python serializers. |
| TXT-04 | The documentation (phase 2) keeps the rST as written. |

**Comparison with 1.1** (TST-04). `divergence.csv` records differences per composed profile, class and property (presence, JSON key, multiplicity) and per profile membership; the comparison reproduces exactly that granularity.

| ID | Requirement |
| --- | --- |
| CMP-01 | Scope: the areas schema, shacl and profile of `divergence.csv`. The area model concerns the model, not the artifacts, and is not checked here. |
| CMP-02 | Generated side: the test builds the table (composed profile, class, property) → (key, min, max) from cdifm2t's own artifacts: JSON Schema from the profile schemas of the composition (class by its `$defs` entry), SHACL from the shapes (class by `sh:targetClass`, or by the class of the `sh:node` or rule shape), profile membership from the scope manifests. |
| CMP-03 | 1.1 side: built with the toolkit's procedure (`generator/divergence/artifacts.py` with `extract/schema_index.py`): 1.1 JSON Schema nodes assigned to classes by `@type` and path; SHACL property shapes by `sh:targetClass`, or for SPARQL and objects-of targets by the class named in the shape IRI; property shapes inside `sh:or`/`sh:xone` count as present but not required; warning minCounts as not required; 1.1 keys translated by the workbook's "1.1 key" column and the D05 OWL-Time renames. Tests may use toolkit code; GEN-04 binds only the tool. The renames are those of D05 (OWL-Time) only: the toolkit's table also renames `schema:query-input`, which the model keeps as the serialized key (IS 5.1); the 5 `schema.key` rows of `divergence.csv` for it are a toolkit finding, listed as such in the report. |
| CMP-04 | The diff of both tables, in the kinds of `divergence.csv` (`schema.class`, `schema.key`, `schema.missing`, `schema.extra`, `schema.multiplicity`, `shacl.missing`, `shacl.extra`, `shacl.multiplicity`, `profile.*`), must equal that file's rows of these areas (Kind, Subject, Before, Generated). Differences below this granularity (value types, rules, targets, SHACL terms) are listed in `divergence_vs_1.1.md` for review, without a CSV counterpart. |

## 7 Documentation (phase 2)

The documentation keeps the content, look and Sphinx build of the current ucmism2t CDIF documentation, with the changes the new model brings; this section will be detailed after phase 1, starting from a page-by-page inventory of the current output.

| ID | Requirement |
| --- | --- |
| DOC-01 | Baseline: the current ucmism2t CDIF output (page types, file and anchor layout, RST conventions). The generated sources MUST build with ucmism2t's existing Sphinx pipeline (steps 2–4), theme and extensions, unchanged. |
| DOC-02 | Page types: model and package pages; class, DataType, enumeration and pattern type pages; union pages (new); profile pages; appendices. |
| DOC-03 | Class pages show the comment sections in model order (Definition, Source definition, Examples, Explanatory notes), a property table with JSON key, IRI, type, multiplicity, embedding and "inherited from", the Type values, identity and co-types, and the rules that apply with severity and message. |
| DOC-04 | Profile pages show the selection, narrowed properties with their Property notes, the profile's rules, the composite profiles it is a member of (D93), and a back-link to the Universe page. Universe pages list the profiles that use them. |
| DOC-05 | Profile scope follows the rule decided for ucmism2t: every referenced item must itself be in the profile; otherwise the tool logs a warning and renders plain text, never a link into the Universe docs. XSD and primitive types are exempt. |
| DOC-06 | PlantUML: one diagram per class with its context classes, labelled by role names; rdfType and coType dependencies shown in class diagrams, hasMember in a composite overview diagram (Q-12, D93); diagrams per profile filtered to the profile's scope. Diagram links must resolve (checked, since PlantUML link errors are silent). |
| DOC-07 | Hand-edited diagrams for the core classes of each profile can replace the generated one: a `.pu` file named by the class's `xmi:id` in a given folder takes precedence; the generated diagram is still written for comparison (Q-13). |
| DOC-08 | Appendices as now: Vega tree layout and edge bundling, profile dependency Sankey, profile membership UpSet, fed from the resolved model. |

## 8 Reports

Every run writes reports next to the artifacts, so each delivery comes with a divergence report and nothing is dropped without notice.

| ID | Requirement |
| --- | --- |
| REP-01 | `reports/run.md`: model release, tool version, specification version, counts per artifact, errors and warnings with the `xmi:id` they concern. |
| REP-02 | `reports/unmapped.csv`: every XMI element the tool did not map, with the reason (conformance test 1). |
| REP-03 | `reports/rule_coverage.csv`: per rule and target, emitted, emitted as note, or not expressible, with the construct that prevents it (D22 (3), D28). |
| REP-04 | `reports/trace.csv`: every artifact element back to its `xmi:id` or decision (RM-09, conformance test 2). |
| REP-05 | `reports/divergence_vs_1.1.md` (and `divergence_vs_1.1.csv`): differences between the generated artifacts and the published 1.1 files, each matched against `out/divergence.csv`; a difference not listed there is flagged as a tool error or a missing decision (conformance test 4). Because the 1.1 side needs the toolkit (CMP-03) and the tool reads only the XMI (GEN-01, GEN-04), the report is written by `tools/compare_1_1.py --toolkit <release> --out <dir>`, which TST-04 runs, not by `python -m cdifm2t`. |
| REP-06 | `reports/divergence_vs_previous.md`: differences from the previous run's artifacts, grouped by requirement ID, so a specification change shows exactly what it changed in the output. |
| REP-07 | Warnings use profile context (`profile::Class::property` or `profile::Class::rule`) where one exists, as in ucmism2t. Phase 1 warns about rules the Pydantic models leave to SHACL (graph-only, RT-09). |

## 9 Non-functional requirements

The tool is a small, dependency-light Python package that runs the same way on a laptop, in CI and in the assistant's environment.

| ID | Requirement |
| --- | --- |
| NF-01 | Python version as PY-01; dependencies limited to lxml, docutils, rdflib, jsonschema, pyshacl and pydantic (the last three also for tests). |
| NF-02 | Command line: `python -m cdifm2t --model cdif-model.xmi --out <dir> [--targets jsonschema,shacl,pydantic,doc] [--reference out/entrypoints] [--previous <dir>]`. Exit code 0 = no errors, 1 = errors, 2 = invalid input. |
| NF-03 | Deterministic: the same XMI and tool version give byte-identical output (RM-11); no timestamps inside artifacts, only in `reports/run.md`. |
| NF-04 | A full run of phase 1 for all profiles takes under one minute on a normal laptop. |
| NF-05 | Code layout: `reader`, `resolve`, one package per writer, `reports`, `tests`; each writer can be run alone. Requirement IDs are cited in code comments where they are implemented. |
| NF-06 | The code lives in a repository of its own that takes a toolkit release as input (Q-14). Licence as the toolkit's. |

## 10 Acceptance tests

The test suite covers the seven conformance tests of the interface specification plus one fixture test per requirement of this specification; unlike the tool, tests may read toolkit files such as the reference set, `divergence.csv` and the published 1.1 artifacts.

| ID | Test | Source |
| --- | --- | --- |
| TST-01 | Input check: a malformed XMI (an item outside section 2) is rejected; unmapped elements are reported. | conformance 1 |
| TST-02 | Coverage: every concrete class, selected class and property, rule and enumeration value appears; every element traces to an `xmi:id` or decision. | conformance 2 |
| TST-03 | Well-formed: meta-schema validation, SHACL-for-SHACL validation, Pydantic modules import, `mypy`/`ruff` if Q-11 is accepted. | conformance 3 |
| TST-04 | Against 1.1: the comparison of section 6B (CMP-01 to CMP-04) reproduces the schema, shacl and profile rows of `out/divergence.csv`. | conformance 4 |
| TST-05 | Entry points: JSON-equal and graph-isomorphic to the reference set; the five behavioural cases (a member of a composite violated: rejected by the composite, accepted by the other member, which stands alone, D93; combined record; unknown property; two roots; `{}`). An unknown property is accepted by every target and reported by the unselected properties report, `sh:Info` results and `CdifUnselectedWarning` (D88); undeclared profile content likewise, with `CdifUndeclaredWarning`, naming the profiles that select it (D91, record X-undeclared-content); for the combined record each profile's entry point lists the other profiles' keys and the composite of the declared profiles none (D93). | conformance 5 |
| TST-06 | Instances: complete records from the Examples sections validate; rule counter-examples are rejected. | conformance 6 |
| TST-07 | Agreement: JSON Schema, SHACL and Pydantic accept and reject the same test instances, except warnings and graph-only rules. | conformance 7 |
| TST-08 | Per requirement: a fixture (for the rule constructs the 30 fixtures of RT-11, format in their README), otherwise a fixture pair `spec/examples/<ID>.input.xmi` (a minimal model fragment) and `<ID>.expected.*`. | this spec |
| TST-09 | Determinism: two runs give byte-identical output. | NF-03 |
| TST-10 | Pydantic round trip as PY-08 on every valid instance. | PY-08 |

**Test instances** come from a test set in the tool's repository, built from the Examples sections plus written counter-examples and reviewed with the CDIF authors (Q-15). The model holds no complete example records (its code blocks are fragments or templates), so the first version is written from the model: 8 valid records (one per profile plus a combined Discovery and Data Description record), 11 entry-point cases of TST-05 and 10 rule counter-examples. Checked against the reference entry points (30 checks, 0 mismatches, 17 pending until the profile artifacts exist) and against the fixture rule shapes (220 checks, 0 mismatches). Records are single trees: the entry points have no top-level @graph form (Q-28). Since D93 records also declare composite entry points where the expectation relies on composition (records README).

## 11 Change process and versioning

A change to the tool starts as a change to this specification and ends with a report of what it changed in the output.

1. Propose the change as a comment or edit here (after the move to the repository: a change to the Markdown file), naming the affected requirement IDs and any decision on the Decision Sheet.
2. Agree the text; update or add the fixture files for each affected requirement.
3. Update the code where those IDs are cited; add tests for new IDs.
4. Run the full suite and the tool; deliver the artifacts with `divergence_vs_previous.md` (REP-06).
5. Review the divergence report; release.

| ID | Requirement |
| --- | --- |
| CHG-01 | The specification has a version (major.minor). Minor: new or clarified requirements with compatible output. Major: output a consumer would notice (file names, keys, closedness). |
| CHG-02 | The tool records the specification version it implements; a run reports it. |
| CHG-03 | A new minor version of the interface specification triggers a review of this one; its changes are listed with their decision IDs. |
| CHG-04 | Requirement IDs are never reused; a dropped requirement is marked withdrawn with the reason. |
| CHG-05 | After agreement the master copy is Markdown in the repository, with a generated traceability CSV (requirement, tests, code locations, status). |

## Decisions register

Q-01 to Q-28 were agreed as recommended on 10 Dec 2026, Q-29 on 11 Dec 2026; a later change to one of them sets its status to Changed.

| ID | Question | Decision | Affects | Status |
| --- | --- | --- | --- | --- |
| Q-27 | SHACL cannot reject the empty record `{}` (an empty graph has no focus node), but TST-05 (5) expects every entry point to | each SHACL entry graph gets an at-least-one-root shape on a fixed `sh:targetNode` (the conformance IRI) with a SPARQL constraint that reports when no root node exists (tested with pyshacl: rejects `{}`, accepts a record with one root). Needs an amendment of interface spec 7.3 and of the reference entry points, as a decision on the Decision Sheet | SH-10, TST-05 (5), interface spec 7.3 | Agreed |
| Q-28 | Records with a top-level `@graph` | not accepted in 1.1, as the reference entry points already behave (the root lacks the required properties of the profile schemas; before D88 also: the root is one closed node); state it in the documentation and the IGs, since SKOS data is often written as `@graph` | JS-03, CTX-03, docs | Agreed |
| Q-29 | Pydantic and closedness: the modules are open (PY-05, Q-10), but the records X-unknown-root and X-unknown-nested expect Pydantic to reject an unknown property, and TST-07 asks the targets to agree | `validate_entry` also runs the closed check, from a generated table built from the same scope data as the JSON Schema entry; the models stay open. Changed by D88 (16 Dec 2026): the closed check is a report in every target; X-unknown-root and X-unknown-nested are accepted, and `validate_entry` warns with `CdifUnselectedWarning` | PY-05, PY-10, PY-18, TST-07 | Changed |
| Q-30 | Co-types in Pydantic: PY-04 (D18) asks for a generated combined model per co-type; `schema:DataDownload` alone has three co-types (seven combinations) | A validator on the client class validates a node whose `@type` contains the supplier's Type value also as the supplier (the JSON Schema `if`/`then` of IS 6); the typed object is the client class, the supplier's keys stay in `model_extra`. Implemented this way in stage 3; combined classes can be added if wanted | PY-04 | Open |
| Q-26 | The record's `@context`: what the profile schemas require, and the published context IRI | `@context` required on the root node as an object, IRI string or array of these; in the object form every prefix the model defines must map to the model's namespace, other entries free, no prefix required on its own. Published IRI `<conformsTo>/context` once w3id is confirmed | CTX-03, CTX-04 | Agreed |
| Q-23 | JSON Schema: a rule path step whose value is an `{"@id"}` reference, which JSON Schema cannot follow | Universal checks let references pass and existential checks count a reference as possibly satisfying, so JSON Schema never rejects a valid record; the rule is marked partial in `rule_coverage.csv` | RT-07 | Agreed |
| Q-24 | SHACL: targeting rule shapes on classes reached only by `sh:node` (context, value and abstract classes) | A SPARQL target selecting the nodes reached through the properties whose resolved type is the class, as 1.1 does; keeps severity and message per rule | RT-08, SH-01 | Agreed |
| Q-25 | Pydantic: follow `IdRef`s inside the record on rule paths | Yes, through `resolve`; matches SHACL on a one-record graph; TST-07 lists these cases as known differences to JSON Schema | RT-09, PY-13 | Agreed |
| Q-16 | Does cdifm2t generate the entry points, or is the Python generator's reference set delivered as is? | Generate them and compare with the reference set, so two independent implementations check each other | JS-10, SH-10 | Agreed |
| Q-01 | Rule parser: vendored copy of `rule_grammar.py` or independent reimplementation? | Vendored copy plus parity test | GEN-05, RM-07 | Agreed |
| Q-02 | Generate a JSON-LD `@context` per profile? | Yes, from PackageInformation; needed to run SHACL on the same test instances | Scope, OUT, TST-07 | Agreed |
| Q-05 | Pydantic package name | `cdif_models` | PY-02 | Agreed |
| Q-08 | Minimum Python version | 3.11 | PY-01, NF-01 | Agreed |
| Q-09 | Pydantic naming: class and field names | UML class names; snake\_case fields with the CURIE key as alias | PY-03 | Agreed |
| Q-18 | Pydantic composition of profiles (no `allOf` in Pydantic) | Each module holds its own selection; `validate_entry` validates against every module of the `dependsOn` closure; since D93 against the profile's module, or each member's module of a composite | PY-10 | Agreed |
| Q-19 | Pydantic: self-contained modules or shared Universe classes | Self-contained modules, mirroring the per-profile `$defs` | PY-11 | Agreed |
| Q-20 | Pydantic rules: data plus interpreter, or generated code | Parsed AST as data, one tested interpreter in the runtime module | PY-06 | Agreed |
| Q-21 | Pydantic single-or-array values: keep shape or normalize | Keep the input's shape; `as_list` helper | PY-12, PY-08 | Agreed |
| Q-22 | Pydantic helper to resolve `IdRef`s within a record | Yes, `resolve` in the runtime module | PY-13 | Agreed |
| Q-03 | Absolute `$id` base for the JSON Schemas | Relative now; absolute once the w3id IRIs are confirmed | OUT | Agreed |
| Q-04 | SHACL profile file name | `<profile>.shacl.ttl`, parallel to the entry point name | OUT | Agreed |
| Q-06 | Universe-wide artifacts | Not in phase 1 | OUT-03 | Agreed |
| Q-07 | `examples` in the JSON Schemas from the Examples sections | Yes, where a snippet parses as JSON | JS-09 | Agreed |
| Q-10 | A closed Pydantic variant per entry point | Not in phase 1; the JSON Schema and SHACL entry points cover closedness (since D88 a report, not a validity test) | PY-05 | Agreed |
| Q-11 | `mypy --strict` and `ruff` on generated code | Yes, as acceptance tests | PY-09, TST-03 | Agreed |
| Q-14 | Home of the code | A repository of its own that takes a toolkit release as input, which also keeps GEN-04 honest | NF-06 | Agreed |
| Q-15 | Source of test instances | A test set in the tool's repository, built from the Examples plus written counter-examples, reviewed with the CDIF authors | TST-06, TST-07 | Agreed |
| Q-12 | Dependencies shown in PlantUML | rdfType and coType in class diagrams; dependsOn in a profile overview diagram (since D93: hasMember in a composite overview diagram) | DOC-06 | Agreed |
| Q-13 | Mechanism for hand-edited diagrams | Folder of `.pu` files named by `xmi:id`; the generated diagram is still written for comparison | DOC-07 | Agreed |
| Q-17 | Name of the tool | cdifm2t | All | Agreed |
