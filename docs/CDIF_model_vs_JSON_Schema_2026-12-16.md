# What the workbook → UML/XMI model carries that JSON Schema cannot

Sources: `cdif_workbook_toolkit/reports/Interface_specification_for_downstream_generators.md` (IS), `cdifm2t/spec/SPECIFICATION.md` construct table (line 177), `cdifm2t/generated/reports/rule_coverage.csv` and `pydantic_notes.md`, `cdif_artifactgen/artifactgen/tests/test_conformance.py:189` (AGREEMENT_EXCEPTIONS), `cdif_artifactgen/out/artifacts/artifact_report.md` (findings F1, F2), `workbook_src/*.csv`.

Key: **SHACL** = enforced in the generated shapes; **Py** = enforced by the generated Pydantic models; **doc** = carried only as text (JSON Schema `description` note, docs).

## A. Model and semantic information (no JSON Schema counterpart)

| What | How the toolkit carries it | Where it ends up | CDIF example |
| --- | --- | --- | --- |
| Class hierarchy, abstract classes | classes.csv `Specializes`, `Abstract` → UML Generalization, `isAbstract` (IS 4.1) | JSON Schema flattens and loses it (no `allOf` to the parent). Py keeps base classes; SHACL copies the properties and rules down | abstract `cdi:DataStructure` → Dimensional/Long/WideDataStructure; abstract `sf:Geometry` → 7 geometry types |
| RDF IRIs and namespaces of classes and properties | Namespaces sheet → PackageInformation `rdfNamespaceUri`; PropertyInformation for 132 properties from another vocabulary (IS 3, 5.1) | SHACL paths and targets are real IRIs. JSON Schema only sees key strings such as `"schema:name"`; what they mean depends on an `@context` it does not check | `cdif:CatalogRecord.description` is `schema:description` |
| Class ≠ RDF type (context classes) | classes.csv `Type values` → `_rdfType_` Dependency (IS 4.2) | SHACL: untargeted shape reached by `sh:node`, plus the D59 exclusion `sh:or` on `schema:additionalType dcat:CatalogRecord`. JSON Schema only works by position in the tree | `cdif:CatalogRecord` is typed `schema:Dataset`; `cdif:Contributor` is `schema:Role`; `cdif:Identifier` is `schema:PropertyValue` |
| Mapping to DDI-CDI / source models | properties.csv `Maps to`; classes.csv `Source IG`, `Basis` | doc / trace only | `cdi:DataStructure.cdif:hasDataStructureComponent` maps to `cdi:DataStructure_has_DataStructureComponent` |
| Definitions, source definitions with release and IRI, examples, notes | ownedComment in rST: Definition, Source definition, Examples, Explanatory notes, Property notes (IS 8) | JSON Schema `description` is an untyped string; SHACL `sh:description`; Py docstring | 1,545 comments |
| Provenance and design rationale | `Status`, `Decision refs`, `Schema text (as found)`, `IG text (as found)`, `Issue / divergence`, `Resolution` | workbook, divergence.csv, trace.csv only | every row cites D-numbers; 1,133 divergences from 1.1 listed |
| Profiles as selections of one Universe, profile narrowing | profile_selection.csv → SelectionInformation; profile classes and unions with `redefinedProperty` (IS 7.1-7.2) | Generated as separate schemas; JSON Schema has no notion that profile X narrows Universe class Y | 12 profile classes, 3 profile unions |
| Profile dependencies and composition | `<P>_dependsOn_<P>` (IS 6, 7.3) | Entry points: JSON Schema `allOf`, SHACL `owl:imports`; the dependency itself is model-only. The rule predicate `profiles A and B composed` is evaluated at generation time | R-DD-09 applies only when Discovery and Data Description are composed |
| Embedding vs reference *meaning* (composition, shared, plain reference) | properties.csv `Embedding` = embedded / reference / either → UML aggregation (IS 5.4) | JSON Schema checks only the shape (`$ref` vs `{"@id"}`). That a reference names a node that may be outside the record is meaning only (SHACL `sh:nodeKind sh:IRI`, no `sh:class`, D21) | 34 embedded, 25 reference, 19 either |
| Identity (IRI vs blank node) | classes.csv `Identity` (required / optional / forbidden) → `id` attribute (IS 4.3) | JSON Schema can only fake it with `pattern: "^(?!_:)"` on a string; SHACL `sh:nodeKind sh:IRI / sh:BlankNode` | `schema:Dataset`, `skos:Concept` must have an IRI; `cdif:Identifier` must be a blank node |
| Open-world vs closed record | profiles open; closure only in the entry point, over the *union* of all profiles' selections (IS 7.3) | JSON Schema `additionalProperties:false` per `$defs`; SHACL `sh:closed` per Type value. One closure policy, two encodings | a record declaring Discovery + Data Description passes both entry points |

## B. Constraints JSON Schema cannot check on a JSON-LD tree

All come from rules.csv (`If`, `Then`, `Severity`) through the rule grammar (`generator/rule_grammar.py`; IS 7.4; construct table SPECIFICATION.md:177). In JSON Schema each becomes a **note** in the description (RT-10, rule_coverage.csv `outcome=note`).

| Constraint type | CDIF example | SHACL | Pydantic |
| --- | --- | --- | --- |
| Inverse path | R-CS-02 / R-CL-02 on `skos:Concept`: `(inverse of skos:broader) equals skos:narrower`; R-CORE-15: a DataDownload that is no `schema:result` needs `schema:contentUrl` | `sh:inversePath` | graph-only, not checked (pydantic_notes.md) |
| "is a value of" across nodes (referential integrity inside the graph) | R-DD-05: every `variableMeasured/cdif:qualifies` is itself a `variableMeasured` of the dataset; R-DS-06, R-DS-10 for data structure components | SPARQL | graph-only, not checked |
| References resolved by `@id` | R-DD-10, R-DS-11: keys' `cdif:indexes` must point to `cdi:InstanceVariable` / `cdi:RepresentedVariable`; the `@type` of a referenced node | follows the graph | follows `IdRef` inside the record (`resolve`, RT-09); unknown outside |
| Equality of value sets | R-CS-02 (`equals`) | `sh:equals` or SPARQL | checked |
| Disjointness, `this` | R-CS-03 / R-CL-05: `skos:broader disjoint with this` (no self-broader) | SPARQL `$this` | checked via the node's `@id` |
| Value comparison across properties | R-DISC-12 `schema:minValue at most schema:maxValue`; R-DD-12 `cdif:minimumLength at most cdif:maximumLength` | `sh:lessThanOrEquals` | validator |
| Count comparison | R-DS-08: a ForeignKey has as many columns as the key it references (`count of cdif:isComposedOf equals count of cdif:references/cdif:isComposedOf`) | SPARQL with GROUP BY | checked |
| Unique per language | R-CS-04/05, R-CL-03/04: `skos:prefLabel unique per language` | `sh:uniqueLang` | checked |
| At most one root node | entry point singleRoot (D83 (8)) | SPARQL in entry shapes | checked on the JSON document |
| Severity: warning vs violation | rules.csv `Severity`; 29 of 90 rules are warnings, e.g. the WKT-prefix checks R-DISC-05..11 | `sh:severity sh:Warning` | Python warnings |
| "Recommended" properties | profile_selection.csv `Requirement = recommended` (29 rows) → `rec…` warning rules, e.g. recCOREDatasetDescription | `sh:Warning` | warning |
| Conditions spanning profiles | R-DD-09 `profiles cdifDiscovery and cdifDataDescription composed` | resolved when the entry point is generated | same |
| Rule message text | each rule's Definition | `sh:message` | error text |

JSON Schema *can* do conditional, at-least-one-of, mutually-exclusive, restrict-values on `@type`, patterns and numeric ranges within one embedded subtree; it cannot do anything that needs a second node by `@id`, the inverse direction, two values compared, or graded severity.

## C. Expressible only awkwardly or partially in JSON Schema

| Construct | Toolkit column / info | JSON Schema workaround | Stronger in |
| --- | --- | --- | --- |
| Ordered values | properties.csv `Ordered` → `isOrdered` (IS 5.3); e.g. `schema:Dataset.schema:creator` | require `{"@list": [...]}` wrapper syntactically | Update 16 Dec 2026: D85 (B) now allows `{"@list"}` or a plain array, at least one value; the SHACL head is `sh:or` of a non-empty list head and a plain value, so F1 is closed and the three targets agree |
| Co-types (multiple inheritance by typing) | classes.csv `Co-types` → `_coType_` (IS 6); `schema:DataDownload` with `cdi:StructuredDataSet`, `cdi:TabularTextDataSet`, `schema:Collection`; `cdi:InstanceVariable` with `cdif:VariableMeasured` | `if @type contains X then $ref X` | SHACL: both shapes apply naturally by `rdf:type` |
| `@type` dispatch and unions | union classes (IS 4.4), Type values | `anyOf` plus `contains`-on-`@type` tests; a bare `{"@id"}` satisfies every reference alternative, so never `oneOf` | SHACL `sh:or` / `sh:class`; Py discriminator callable |
| Single-or-array | profile PackageInformation `repeatableValueForm` (D66) | `anyOf [T, array of T]` per property | in RDF the difference does not exist |
| xsd datatypes | Value type `xsd.date`, `gYear`, … | regex on strings (no `format`) | SHACL accepts the typed literal or the lexical string |
| Language-tagged strings | `common:LanguageTaggedValue`, `unions:LangStringOrString` | `{"@value","@language"}` object shape | `rdf:langString` |
| Default values | properties.csv `Default value` | `default` is annotation only | Py field default |

## D. The reverse: what JSON Schema checks and SHACL cannot (agreement exceptions)

From `test_conformance.py:189` and records.py: duplicates (`uniqueItems`, RDF has no duplicate triples), the empty record `{}` (an empty graph conforms in SHACL, F2), and two nodes with the same `@id` (merged by JSON-LD processing; checked by Pydantic). These are syntax-level facts about the JSON document that the RDF view erases.

## E. Does SHACL fill the JSON Schema gaps? Yes, for validation, with caveats

Every rule that JSON Schema carries only as a note has a SHACL form (rule_coverage.csv: `note` for jsonschema, enforced for SHACL), and the agreement test checks that both accept and reject the same records apart from the named exceptions. Caveats:

1. **The pairing goes both ways.** SHACL misses duplicate values, the empty record and duplicate `@id`s (section D); JSON Schema or Pydantic catch them. Full validation means running JSON Schema (or Pydantic) and SHACL together; neither alone is complete.
2. **SHACL sees only the data graph.** Rules that follow a reference (R-DD-10: a key must point to an InstanceVariable) can be checked only when the referenced node is in the record; a bare `{"@id"}` to an outside node is a node without properties (RT-09). That is also why reference ends use `sh:nodeKind sh:IRI` and not `sh:class` (D21).
3. **SHACL depends on the `@context`.** It validates the RDF that JSON-LD processing produces; a wrong or missing context changes what SHACL sees, and JSON Schema does not check the context.
4. **Model information is not validation.** Mappings to DDI-CDI, definitions and source definitions, decision provenance and the profile hierarchy have no validator in any target; they survive only as documentation (`sh:description`, docstrings, trace and divergence reports).

## Short answer

The workbook/UML approach carries (1) **meaning**: classes as RDF types with IRIs, a class hierarchy, context classes typed by another vocabulary's class, mappings to DDI-CDI, definitions with provenance and decision records, and profiles as selections of one Universe with explicit dependencies. It also carries (2) **graph constraints** that span nodes or compare values: inverse paths, "is a value of", resolving `@id` references, equals, disjoint-with-this, ≤ comparisons, count equality, unique per language, single root. And it carries (3) **graded severity** (warning and recommended vs violation). JSON Schema validates one JSON tree, shape by shape. It gets (1) only as description text and (2)/(3) only as notes. SHACL enforces all of (2) and (3), and Pydantic enforces everything except inverse paths and cross-node "is a value of" (6 rules: ruleCL02, ruleCS02, ruleCORE15 inverse; ruleDD05, ruleDS06, ruleDS10 is-a-value-of). In the other direction, JSON Schema stays stricter on JSON syntax: duplicates, an empty record, two nodes with the same `@id`.
