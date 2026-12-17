# CDIF artifact specification (draft): from the resolved model to JSON Schema, SHACL and Pydantic

Dec 10, 2026 · revision 1, Dec 13, 2026 · Joachim Wackerow (Claude Doc: "CDIF artifact specification (draft): from the resolved model to JSON Schema, SHACL and Pydantic")

**About revision 1.** This revision brings in what the prototype generator (`artifactgen/`, report `out/artifacts/artifact_report.md`) found when it implemented the Dec 10 draft. Every change is marked in the text with its number, **[R1-n]**, and listed in section 13. A change is one of three kinds:

- **Correction:** the draft was wrong or incomplete, and the prototype shows how. It applies at once.
- **Proposal:** a choice the draft left open. The prototype made it as an assumption; it needs a decision.
- **Open point:** a question that needs the CDIF authors or a decision first.

The prototype's assumption (A1 to A12) and finding (F1 to F10) numbers are given for each change.

## 1. Purpose, status and readers

This specification says what the generated CDIF artifacts look like: JSON Schema 2020-12, SHACL shapes graphs, Pydantic modules and the entry points per profile, and the JSON-LD instances they validate. It starts from the resolved model (section 3), not from any file format.

- **Status: exploratory draft.** It belongs to option c of D86 (open): the toolkit generates the artifacts from the resolved workbook, the XMI stays normative, and a round-trip test keeps the two equal. Nothing here is decided beyond the decisions it cites. **[R1-1]** A prototype implements it (`artifactgen/`). The prototype passes the conformance tests of section 11 as revised here, and every difference of its artifacts from 1.1 is listed in `out/divergence.csv`.
- **Content.** The target forms are those of the *Interface specification for downstream generators* (after D84): its section 9 and the JSON Schema, SHACL and Pydantic columns of its sections 4 to 7, gathered here without the XMI reading rules.
- **Readers.** The toolkit's own artifact writers; any third-party generator, whether it starts from the XMI or elsewhere; the CDIF authors, who decide how records are validated.
- **Not covered.** How the model is encoded in the XMI (the interface specification, sections 2 to 8); the layout of output files beyond the names fixed in D75 (1) and D80 (5), and those proposed in section 8 **[R1-18]**.

## 2. Layering

Two specifications share one middle layer, the resolved model:

| Step | From | To | Specified by | Checked by |
| --- | --- | --- | --- | --- |
| Resolve | workbook (CSV sheets) | resolved model | the workbook checks C01 to C20 (**[D93]** C20 retired, C21 for the composites) and the decisions | `python3 -m generator` (Stage 1, composition check) |
| Encode | resolved model | XMI (UCMIS + D81) | XMI interface specification, sections 2 to 8 | check_uml.py, Eclipse UML2 Diagnostician |
| Decode | XMI | resolved model | the same sections, read in reverse | round-trip test: decoded model equals resolved model |
| Generate | resolved model | JSON Schema, SHACL, Pydantic, entry points, documentation | **this specification** | conformance tests, section 11 |

A third-party generator may start from the XMI (decode, then generate) or from any other source of the resolved model; its artifacts conform if they follow this specification. The toolkit's own writers start from the resolved model in memory and never decode the XMI.

## 3. The resolved model

The resolved model is the CDIF model with every convention already applied: no information data types, no naming conventions, no default values carrying data. Both specifications refer to these concepts; the XMI interface specification says where each is found in the XMI.

| Concept | Attributes | XMI encoding (interface specification) |
| --- | --- | --- |
| Vocabulary | prefix, namespace IRI, title, version | PackageInformation (3) |
| Class | CURIE; abstract; **Type values** (the `@type` values); **identity** (required, optional, forbidden); kind (ordinary, context, value, DataType; **[R1-2]** with abstract classes, unions, enumerations, the reference type `common:Resource` and the language-tagged string as kinds of their own); co-types; properties, own and inherited (flattened, D16) | Class, `_rdfType_` and `_coType_` dependencies, `id` attribute (4) |
| Property | IRI (CURIE); **key** (the JSON key); value type; multiplicity; ordered; embedding (inline, inline or reference, reference); default; defined in which class | ownedAttribute, KeyInformation, PropertyInformation, aggregation (5) |
| Union | its flattened alternatives, each a type with its own embedding | unions package (4.4) |
| Enumeration | literals with their serialized values | Enumeration, LiteralInformation (4.5) |
| Primitive and pattern type | base type; regular expression; for xsd types the lexical pattern | PrimitiveType, PatternInformation (4.6) |
| Rule | ID; profile or none (Universe rule); appliesTo class; kind; severity; parsed if, then, properties; message. **[R1-2]** The generated rules (recommended properties, D56; range rules, D66; conformance rules, D78 (5)) are rules of the resolved model like the workbook's, parsed, not text | RuleInformation (7.4) |
| Profile | ID; conformsTo IRI; root classes; repeated-value form; ~~depends on (transitive)~~ (**[D93]** removed: profiles stand alone; composite profiles list their members); selection: class → properties and requirement (required, recommended, optional); narrowings: class.property → multiplicity and type, **[R1-2]** each alternative of a narrowed type with its embedding; narrowed unions | PackageInformation, SelectionInformation, profile classes and unions, `_dependsOn_` (7) |
| Documentation | per element: definition, source definition, examples, explanatory notes, profile notes | ownedComment (8) |

The in-memory form is the generator's `Workbook` object after loading and composition (`generator/load.py`); a decoded XMI must produce the same content.

**[R1-2] Correction (F9).** The prototype reads the `Workbook` through a typed view (`artifactgen/resolved.py`), which shows where the `Workbook` does not yet hold the resolved model as this table describes it:

- **Narrowed types.** `Workbook.effective` returns a narrowed property's types without their embedding. The embedding of a narrowed alternative must be taken from the Universe alternative it names.
- **Generated rules.** These exist only as rule text built for the UML model (`build_profiles.py`, `build_universe.py`). The view rebuilds them from the workbook rows.
- **Documentation.** Its parts exist only on the UML element tree that `generator/comments.py` builds. See **[R1-19]**.

A decoded XMI must produce the content of this table, not of the `Workbook` as it is now.

## 4. Instance conventions

A CDIF record is compacted JSON-LD. Every artifact validates this form; JSON Schema and Pydantic see the JSON document, SHACL sees its RDF graph.

| Construct | In the record | In RDF |
| --- | --- | --- |
| Property key | the property's CURIE: prefix + `:` + key (`schema:name`, `schema:query-input`); keys starting with `@` are written bare (`@value`, `@language`) | the property IRI |
| Node type | `@type`: an array of strings, also with one type (D97, IS 4.2); must contain the class's Type values; further types are allowed (D72 GQ-14) | `rdf:type` |
| Node identifier | `@id`: an IRI, never a `_:` label, where identity is required or optional | the node IRI; a blank node where identity is forbidden or `@id` is absent |
| Reference | `{"@id": IRI}` | an IRI object, not necessarily described in the graph (D21) |
| IRI values **[R1-3]** | an IRI in full, or compacted with a prefix of the model's vocabularies (`dcat:CatalogRecord`; `cdif:core/1.1` for `https://w3id.org/cdif/core/1.1`) | the expanded IRI |
| Repeated values | an array; a single value too where the profile's repeated-value form is `single-or-array` (D66) | several triples |
| Ordered values | `{"@list": […]}`, also for one value (D35); D85 (open) may allow a plain array for the two `creator` properties | an RDF list |
| xsd lexical types (date, dateTime, gYear, gYearMonth, language, anyURI) | a plain string, no `@type` coercion (D46 R2) | an `xsd:string` literal in the lexical form |
| `xsd:decimal` | a JSON number | `xsd:integer` or `xsd:double` |
| WKT literal | `{"@type": "geosparql:wktLiteral", "@value": …}` | a `geosparql:wktLiteral` literal |
| Language-tagged string | `{"@value": …, "@language": …}` | an `rdf:langString` literal |
| Strings | non-empty (D83 (3)) | non-empty |

**[R1-3] Proposal (A10).** Where a rule compares a value with an IRI (`has value <IRI>`, `has value dcat:CatalogRecord`), JSON Schema and Pydantic accept the full IRI and every compaction of it with a prefix of the model's vocabularies. JSON-LD allows both forms, and SHACL sees only the expanded one.

## 5. Classes

Every concrete class gets one schema entry, one shape and one model, each with all its own and inherited properties (D16: flattened, never `allOf` or `rdfs:subClassOf` to a parent).

| Class kind | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- |
| Ordinary class (Type value = its own CURIE) | `$defs` entry, `type: object`; `@type` contains the Type values | `sh:NodeShape` with `sh:targetClass` the Type value | `BaseModel`, fields aliased to the keys; `type_` aliased to `@type` |
| Context class (Type values from another class: catalog record as `schema:Dataset`, contributor as `schema:Role`) | its own `$defs` entry, reached through the property that leads to it | shape **without** target, reached by `sh:node` from that property (D40); **[R1-5]** it checks its Type values with `sh:hasValue` on `rdf:type` | its own model |
| Value class (identity forbidden, no rdfType: `cdif:DescriptorValueEntry`) | `$defs` entry without `@type`; **[R1-4]** `"@id": false` | shape without target, `sh:nodeKind sh:BlankNode`, reached by `sh:node` | model without `id`; **[R1-4]** a validator rejects `@id` |
| DataType (`cdi:Statistic`) | `type: object`, no `@type`, no `@id` | shape without target, reached by `sh:node` | `BaseModel` |
| Abstract class | no entry of its own; properties and rules copied into the subclasses | no shape of its own (D84 (7)) | base class |
| **[R1-6]** Class a profile artifact refers to but does not select (section 8) | a stub entry: `@type` and identity only, properties open | a stub shape without target: `rdf:type` and `sh:nodeKind` only | a stub model: Type values and identity only |

**Identity.** Required: `@id` required, an IRI (`pattern: "^(?!_:)"`), SHACL `sh:nodeKind sh:IRI`, Pydantic `id: str`. Optional: `@id` allowed, `sh:BlankNodeOrIRI`, `Optional[str]`. Forbidden: no `@id`, `sh:BlankNode`, no field.

**[R1-4] Proposal (A4).** "No `@id`" means that `@id` is not allowed (interface specification 4.3), not merely undeclared. An open JSON Schema entry and a Pydantic model that keeps extra keys would otherwise accept an `@id` that SHACL rejects as `sh:BlankNode`. JSON Schema writes `"@id": false` under `properties`; Pydantic rejects `@id` in a validator. This applies to every class with identity forbidden (`cdif:Identifier`, `cdif:DescriptorValueEntry`, `cdi:Statistic`), not only to value classes.

**Exclusion of context nodes (D59 (1)).** Where a class's Type value is also a context class's Type value, the class's shape applies its constraints only to nodes that are not context nodes: `sh:or ( [ sh:property [ sh:path schema:additionalType ; sh:hasValue dcat:CatalogRecord ] ] [ sh:node` the class's constraints `] )`. JSON Schema needs no exclusion, because the record is reached through `schema:subjectOf`.

**[R1-5] Correction.** The exclusion condition is the context class's restrict-values rule on a property (for the catalog record, R-CORE-11). The class keeps two shapes: an untargeted shape holding its constraints, which `sh:node` refers to wherever a property leads to the class, and a targeted shape that applies the exclusion. The same exclusion guards the class's rule shapes (section 7, **[R1-10]**). JSON Schema needs it only where a class is applied by type (**[R1-7]**); none of the classes concerned is.

**[D89] Package parts.** A context class's consistency rule `(inverse of P) present` is an exclusion condition too: `[ sh:property [ sh:path [ sh:inversePath P ] ; sh:minCount 1 ] ]` (R-MF-14: a `cdif:DatasetPart` is the value of a `schema:hasPart`). Every condition of every context class sharing the Type value, from the rules of any profile, is an alternative of the `sh:or` before the class's constraints, in every profile, whether or not it selects the context class: Core skips package parts as it skips catalog records. A rule shape whose body is a SPARQL constraint gets one `FILTER NOT EXISTS` per condition instead of the `sh:or`. JSON Schema and Pydantic do not change.

**Co-types (D18, D58).** JSON Schema: `if` `@type` contains the co-type's Type value `then` its schema. SHACL: both shapes apply to a node with both types. Pydantic: a combined model.

**[R1-5] Correction (SHACL).** "Both shapes apply" holds only where the co-type is targeted. Where it is a context class (`cdif:VariableMeasured`, the co-type of `cdi:InstanceVariable`), the client's shape applies it: `sh:or ( [ sh:not [ sh:property [ sh:path rdf:type ; sh:hasValue T ] ] ] [ sh:node` the co-type's shape `] )`. Every entry, shape and model applies a co-type only where the profile artifact holds that co-type.
**Proposal (Pydantic, A8).** Pydantic replaces the combined model with a validator on the client model: where `@type` contains the co-type's Type value, the co-type's model validates the same node. The effect is the same, without a generated class per pair.

**Type anchors.** A class that only provides a Type value (`schema:Role`, `schema:EntryPoint`) gets no schema, shape or model of its own.

**[R1-6] Proposal (A3).** A class gets a stub entry, shape and model (the last row of the table) where a profile artifact needs to name it but the profile does not select it. There are three cases:

- a value type of a selected property;
- a root class of the profile (`schema:Dataset` in Data Structure);
- the appliesTo class of one of the profile's rules (**[R1-10]**).

The stub checks what the referring property implies (the Type values and the identity) and leaves the properties to the profiles that select the class. A type anchor reached through a property (`schema:CreativeWork` in `unions:PackagePart`) gets a stub too.

## 6. Properties

**Multiplicity and arrays.**

| Multiplicity | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- |
| lower ≥ 1 | in `required`; `minItems` = lower when upper > 1 | `sh:minCount` | required field |
| upper = 1 | a single value | `sh:maxCount 1` | single value |
| upper > 1 or `*` | an array (`maxItems` when bounded), or single-or-array where the profile says so (D66); `uniqueItems: true` when not ordered (D83 (4)) | `sh:maxCount` when bounded | `list`, with lengths; **[R1-9]** unique items checked by a validator when not ordered |
| [0..0] (narrowed union alternatives only) | the alternative is left out | left out of `sh:or` | left out of `Union` |

Recommended properties are not multiplicities but warning rules (section 7).

**Ordered properties (D35).** JSON Schema requires `{"@list": […]}`, also for one value. SHACL has two property shapes: the plain path with `sh:maxCount 1` (the list head), and `sh:minCount 1` when required; and the member path `( P [ sh:zeroOrMorePath rdf:rest ] rdf:first )` with the value constraints and the member multiplicity. Pydantic: `list`.

**[R1-8] Correction (F1).** The SHACL list head as written above does not check that the value is a list. A plain array in the record (`"schema:creator": [ … ]`) becomes one value that is not a list: the head passes, the member path finds no members, and SHACL accepts what JSON Schema rejects. The head also gets

```turtle
sh:or ( [ sh:hasValue rdf:nil ]
        [ sh:property [ sh:path rdf:first ; sh:minCount 1 ; sh:maxCount 1 ] ;
          sh:property [ sh:path rdf:rest  ; sh:minCount 1 ; sh:maxCount 1 ] ] )
```

This shape accepts lists of any length, including the empty list, and rejects a plain node or literal; it passes the SHACL meta-shapes. It has not yet been added to the prototype. Pydantic reads the list form as a model of the `{"@list": […]}` object, with the member multiplicity checked on its items, not as a plain `list`. Should D85 allow a plain array for the two `creator` properties, both the head shape and the model need an alternative for those two properties.

**Embedding (D19, D47).**

| Embedding | Record | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- |
| inline | the node | `$ref` to the class schema | `sh:node` of the class shape | the model |
| inline or reference | the node or `{"@id"}` | `anyOf` of `$ref` and an `{"@id"}` object | `sh:or ( [ sh:node … ] [ sh:nodeKind sh:IRI ] )` | `Union[Model, IdRef]` |
| reference | `{"@id"}` only | an `{"@id"}` object | `sh:nodeKind sh:IRI`, never `sh:class` (D21) | `IdRef` |

The `{"@id"}` object allows no other key (`additionalProperties: false`); `IdRef` forbids extra fields **[R1-9]**.

**[D89] Recursive properties (SHACL).** A property whose embedded value classes can reach the property's own class again through embedded values or untargeted co-types (a cycle, computed per profile from the selection) checks only each value's type: `sh:class` of the value class's first Type value, with the `sh:nodeKind sh:IRI` alternative where the embedding allows a reference, in place of `sh:node`. Each value is validated by its own target shape. An untargeted class reached through such a property gets a target shape of its own in the profiles that select it: a `sh:SPARQLTarget` of the nodes of its Type values reached through the properties typed by it (`shp:cdif_DatasetPart-target` in Manifest; Core, which does not select it, has none). Nested `sh:node` through a cycle grows with the depth of the data, and pyshacl stops at a depth of 15 by default, which three levels of package parts exceed. The recursive properties: `schema:hasPart` on `cdif:DatasetPart` and the part types (`schema:CreativeWork`, `schema:ImageObject`, `schema:VideoObject`, `schema:AudioObject`, `schema:DigitalDocument`, `schema:SoftwareSourceCode`, `schema:Map`) in Manifest; `skos:broader`, `skos:narrower`, `skos:related` on `skos:Concept` in Codelist and Concept Scheme; `cdif:qualifies` on `cdi:AttributeComponent` in Data Structure.

**[D90] Values with a target shape of their own (SHACL).** A property whose value class is an untargeted class with a `-target` shape of its own (`schema:Dataset` `schema:hasPart` to `cdif:DatasetPart` in Manifest) likewise checks only that alternative's type (`sh:class`, keeping the `sh:nodeKind sh:IRI` alternative); its other alternatives keep `sh:node`. Checking the shape as well reported each failing part twice, on the part and on its holder: a member without `@id` is now reported once, on the member.

**Unions.** `anyOf` of the flattened alternatives in JSON Schema, `sh:or` in SHACL, never `oneOf` or `sh:xone`: a reference carries no type and satisfies every reference-capable alternative (review 2 F26). Pydantic `Union[…]`. Each class alternative carries its own embedding.

**Enumerations.** JSON Schema `enum` of the serialized values; SHACL `sh:in` of string literals, also where a value looks like a CURIE; Pydantic `Literal[…]` or `Enum`.

**Primitive and pattern types.**

| Type | JSON Schema | SHACL |
| --- | --- | --- |
| String, Integer, Boolean | string (`minLength: 1`), integer, boolean | `xsd:string` (`sh:minLength 1`), `xsd:integer`, `xsd:boolean` |
| xsd anyURI, date, dateTime, gYear, gYearMonth, language | string + `pattern` of the lexical space (no `format`); **[R1-9]** `minLength: 1` | `sh:or ( [ sh:datatype xsd:X ] [ sh:datatype xsd:string ; sh:pattern … ] )`; **[R1-9]** `sh:minLength 1` |
| xsd decimal | number | `sh:or` of `xsd:decimal`, `xsd:integer`, `xsd:double` |
| wktLiteral | the value object | `sh:datatype geosparql:wktLiteral` |
| Pattern types (HttpUrl, Email, HexBinary, Iso8601Interval) | the base type + `pattern`; **[R1-9]** where the base type has a lexical pattern, both patterns (`allOf`) | the base type's form + `sh:pattern` |
| Language-tagged string | `{"@value", "@language"}` object | `sh:datatype rdf:langString`; with a plain-string alternative `sh:or` of both |
| Reference (`common:Resource`) | `{"@id"}` object | `sh:nodeKind sh:IRI` |

Pydantic follows JSON Schema: `constr(pattern=…)` for patterns.

**[R1-9] Proposal (A9).** Pydantic uses strict scalar types (`StrictStr`, `StrictInt`, `StrictBool`; a decimal is `StrictInt` or `StrictFloat`), so that it does not coerce what JSON Schema rejects (`"5"` for an integer). Patterns are written as `Annotated[StrictStr, StringConstraints(min_length=1, pattern=…)]`, with the base type's lexical pattern as a second check where there is one. The models use Python's regular-expression engine, because the IRI pattern `^(?!_:)` needs look-ahead, which Pydantic's default engine lacks.

**Defaults.** JSON Schema `default` and a Pydantic field default; SHACL nothing. On a reference property the default is `{"@id": IRI}`.

## 7. Rules

A rule's condition and effect are parsed by the CDIF rule grammar (`generator/rule_grammar.py`, D22, D72 GQ-07, D83, D84 (3)); its message is its Definition (D83 (7)).

**Placement (D84 (3)).** A rule goes into the schema entry, shape and model of its appliesTo class and is copied into every subclass's. An abstract class's rules land in its concrete subclasses. A context or value class's shape is reached by `sh:node`, so its rules fire where its nodes occur. Universe rules (no profile) apply in every artifact that contains their class; profile rules apply in the profile's artifacts and, through composition, in every entry point that includes the profile.

**[R1-10] Correction (F4, F8).** Two cases need a different placement.

- **The profile does not select the appliesTo class.** Data Structure has R-DS-01 and its conformance rule on `schema:Dataset`, which it does not select. Under the placement above these rules land nowhere, in any target. The rule goes into the class's stub entry, shape and model (**[R1-6]**), and the class becomes a root or is applied by type (**[R1-7]**) where the profile's own properties do not reach it.
- **SHACL.** Each rule is a node shape of its own, one per concrete class, with the rule's `sh:severity` and `sh:message`. It is not a constraint inside the class shape: a failed `sh:node` is reported with the severity and message of the shape that refers to it, so a warning rule reached that way would surface as a violation without its text.
  - On a targeted class, the rule shape has the class's `sh:targetClass`, guarded by the D59 exclusion where it applies: the exclusion conditions are `sh:or` alternatives before the rule, or one `FILTER NOT EXISTS` each in a SPARQL rule (**[D89]**).
  - On a context, value or DataType class, the rule shape has `sh:targetObjectsOf` each property that leads to the class: in the profile, or, where none does, in the profiles it depends on (**[D93]** in the profile only). It is guarded by the class's Type values, or, for an untyped class, by the absence of `rdf:type`. The guard is `sh:or ( [ sh:not` guard `] [` rule `] )`.
- **[D90] Scope rules.** A rule of kind `scope` is not a constraint and has no shape of its own: its `then` says which nodes belong to the class, and every target of the class is narrowed to them. The class's SPARQL `-target` shape gets one `FILTER` per conjunct (`FILTER NOT EXISTS` for a `not`); each rule shape of the class gets `sh:or ( [ sh:not` scope `] [` rule `] )`, or the same FILTERs in a SPARQL rule, inside the guard or exclusion. JSON Schema and Pydantic: a note only; the rule coverage lists it as `scope (D90)`. The one scope rule, R-MF-15, keeps files inside a download bundle (below a distribution or a `schema:DataDownload` through `schema:hasPart`, at any depth) out of `cdif:DatasetPart` in Manifest, as 2.0's CDIFCollectionMemberShape. A scope on a targeted class's class shape itself is not generated, since no such rule exists.

**Semantics.** Each path step is resolved like a property (its IRI and key). A step through an ordered property reaches the list members. `every value of P where (C)` without a value predicate asserts C for every value; with one, the where clause filters. The kind is informative: the meaning comes from if, then and properties. `profiles A and B composed` is evaluated when an entry point is generated.

**[D90] Grammar.** `( one or more of PATH )`: SHACL `[ sh:oneOrMorePath P ]`, SPARQL `(P)+`. `PATH has type X`: SHACL `sh:property [ sh:path PATH ; sh:qualifiedValueShape [ sh:class X ] ; sh:qualifiedMinCount 1 ]`, SPARQL `$this PATH ?v . ?v a X`. Both are graph-only in JSON Schema and Pydantic, like inverse paths.

**[R1-12] Correction (F9).** After a step whose value type is a union, the next step is resolved on any class of the union's alternatives, and on their co-types.

**[R1-12] Proposal (A6).** JSON Schema and Pydantic cannot see what a reference `{"@id"}` refers to.

- **Step holds references only.** Where a rule looks into the values of such a step (their `@type`, or their properties), the rule is graph-only: a note in JSON Schema, documented in Pydantic. This covers R-DD-10 and R-DS-11.
- **Step may hold nodes or references.** A reference passes there, and the nodes are checked.
- **Comparing the reference itself** (`has value <IRI>`, `is an IRI in namespace`) is not affected.

**[R1-13] Open point (A7, F6).** "Evaluated when an entry point is generated" has no target as yet: the entry points carry only the closed check and the root check, and a profile artifact is used in several entry points. This affects R-DD-09 only. Two options:

- **(a)** The entry point writer adds the rules whose `profiles A and B composed` holds for the entry point.
- **(b)** The condition reads "the record declares conformance to A and B" (`schema:subjectOf/dcterms:conformsTo has value` both IRIs), which a profile artifact can check in every target.

Until this is decided, the prototype writes a note in JSON Schema, a shape with `sh:deactivated true` in SHACL, and in Pydantic evaluates the condition against the module variable `COMPOSED`, set by `validate(…, composed=…)`.

| Construct | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- |
| conditional (if, then) | `if` / `then` | `sh:or ( [ sh:not if ] [ then ] )` | `model_validator` |
| at-least-one-of | `anyOf` of `required` | `sh:or` of `sh:minCount 1` | validator |
| exactly-one-of | `oneOf` of `required` | `sh:xone` | validator |
| mutually-exclusive | `not` of both | `sh:not` of both | validator |
| restrict-values, consistency | the effect | the effect | validator |
| `PATH less than PATH`, `at most` | a note in `description` | `sh:lessThan`, `sh:lessThanOrEquals`, or SPARQL for longer paths | validator |
| `is an IRI in namespace <IRI>` | `pattern` on `@id` | `sh:nodeKind sh:IRI` + `sh:pattern` | validator |
| inverse paths, `this`, equals, disjoint, unique per language, is a value of, `@type` of a reference | a note in `description` | SHACL Core or SPARQL | documented if graph-only |
| **[R1-14]** `count of P equals count of Q` | a note | SPARQL, the two counts in grouped subqueries that project `$this`, each `OPTIONAL` and compared with `COALESCE(…, 0)` so that a missing count is 0 | graph-only where a path passes through references |

**[R1-14] Correction.** The last two rows of the table above, made precise for Pydantic, which evaluates on the JSON document what the document holds:

- **Evaluated on the JSON document:** `less than` and `at most` (on JSON numbers); `unique per language`; `disjoint with this` (the values' `@id` against the node's); `is a value of` without inverse steps (compared by `@id` or literal value).
- **Graph-only, documented in the module:** inverse paths; `equals` with an inverse path; counts and `@type` across references.

**SPARQL.** A SHACL processor binds `$this` only in the outermost query, so a subquery that needs the focus node projects `$this` and groups by it.

**Severity.** Violation: an error in every target. Warning: SHACL `sh:severity sh:Warning`; a Python warning in Pydantic (D84 (8)); a note in the JSON Schema description, which has no severities. Recommended properties are warning rules `P present`.

**[R1-11] Correction (F8).** A SHACL result carries the severity and message of the shape that declares the failing constraint. Where a rule's effect is a property constraint (`[ sh:property [ sh:path P ; sh:minCount 1 ] ]`), a failure is reported by that nested property shape, with the default severity (violation) and no message. The rule shape therefore wraps its body in `sh:and ( … )`, or in the guard's `sh:or`, so that every result comes from the rule shape. Pydantic evaluates rules after field validation (`model_validator(mode='after')`), so that a rule never fires on a value that a union tries and rejects.

**Message.** SHACL `sh:message`, the Pydantic error text, the JSON Schema note.

## 8. Profiles

**Profile artifacts (D75).** Each profile has its own artifacts, holding only what it sets: its selected classes with their selected properties (the subclass expansion already applied, D72 GQ-29), its narrowings in place of the Universe properties, its rules and recommendations. They are **open**: a property the profile does not select passes (D82 (3)).

**[R1-6]** A profile artifact also holds stubs of the classes it refers to without selecting them (section 5).

**[R1-7] Proposal (A2, F3): reach in JSON Schema and Pydantic.** JSON Schema reaches a node only through the property that leads to it. Some profiles select classes that only a depended-on profile's properties lead to (**[D93]** another profile's; profiles stand alone):

- Discovery: `schema:PropertyValueSpecification`;
- Data Description: `schema:DataDownload`, `cdif:PhysicalMapping`, `cdif:TextMapping`, `cdif:LocatorMapping`, `cdi:DescriptorVariable`;
- Data Structure: `schema:DataDownload`.

The same holds for a rule's appliesTo class that the profile's properties do not reach. Their entries would never apply.

In SHACL, `sh:targetClass` applies them anyway. JSON Schema and Pydantic apply them **by type**: the profile schema has `$defs/walk`, which visits every node of the document and applies the class's entry where `@type` contains the class's Type values; Pydantic validates such nodes against the model after the record. This applies only to ordinary (targeted) classes; the D59 exclusion guards it where a Type value is shared. All the classes listed above are ordinary.

The alternative is to copy into the profile artifact the properties of the depended-on profiles that lead to these classes, as navigation without constraints. It keeps JSON Schema path-based, but puts into the artifact what the profile does not set, against D75 (1).

**[R1-15] Open point (F5): root classes of Data Structure.** The Data Structure profile names `schema:Dataset`, `cdi:WideDataStructure`, `cdi:LongDataStructure` and `cdi:DimensionalDataStructure` as root classes. Its entry point also applies Core (D57), whose only root is `schema:Dataset` and whose conformance rule sits on `schema:Dataset`, so a record whose root is a data structure cannot pass. JSON Schema and Pydantic reject such a record through Core; SHACL accepts it, because nothing targeted rejects it. Either the extra root classes go, or the CDIF authors decide how Core's root and conformance rules apply to records rooted elsewhere. **[D93]** Closed: the entry point of a profile applies that profile only, so Core's root no longer applies to a Data Structure record; Core and Data Structure are composed only in the composite profiles, whose roots are their members' roots.

**[R1-6] Correction.** A profile schema's root is the `anyOf` of **all** its concrete root classes, with the stub entry for a root class the profile does not select.

| Target | Profile artifact | Entry point |
| --- | --- | --- |
| JSON Schema | `<profile>.schema.json` | `<profile>.entry.schema.json`: `allOf` of `$ref` to the profile's schema and each depended-on profile's (**[D93]** the profile's only; a composite's entry point `<composite>.entry.schema.json` refers to each member's, D92); **[D88]** open world, the closed check is the separate report `<profile>.unselected.schema.json` |
| SHACL | shapes graph `<conformsTo>/shapes`; **[R1-18]** file `<profile>.shacl.ttl` | `<conformsTo>/shapes/entry`: an `owl:Ontology` importing each shapes graph, plus closed shapes (**[D88]** `sh:Info`, a report) and the root check |
| Pydantic | one module per profile; **[R1-18]** `models/<profile>.py`, with the shared base models and helpers in `models/cdif_runtime.py` | a module combining the profile with its dependencies (proposed; not yet in a decision) |

**[R1-16] Proposal (A1).** Until the Pydantic entry modules are decided, each profile module has `validate(document, composed=…)`. It checks the root, duplicate `@id`s, the classes applied by type (**[R1-7]**) and the profile's rules. A record is checked against a profile and its dependencies by calling the module of each; that is the conjunction of D57, without the closed check. **[D93]** A profile's module alone checks a record of the profile; a composite's members are checked by calling the module of each member.

**[R1-18] Proposal (A12).** File names beyond D75 (1) and D80 (5): the SHACL profile artifact is `<profile>.shacl.ttl`, holding the graph `<conformsTo>/shapes`; the Pydantic modules are named as in the table above. The folder is not named `pydantic`, because a folder of that name would hide the library from Python's imports.

**Composition (D57).** A record that declares a profile must satisfy it and every profile it depends on, transitively, as a conjunction. The composition check guarantees the conjunction is satisfiable.

**[D93]** Profiles stand alone, as in CDIF 2.0 (16 Dec 2026, issue cdif-umlmodel#4): a profile no longer depends on others, and composition belongs to the composite profiles (D92, Composites sheet: CoreDiscovery, DiscoveryDataDescription, DiscoveryDataDescriptionStructure, cdifComplete), each the conjunction of its members. A profile's entry point applies the profile alone; a composite's entry point (`<composite>.entry.schema.json`, `.entry.shacl.ttl`, `.unselected.schema.json`, listed in `composites.json`) applies each member, and the composition check runs over the members. The profile artifacts contain only the profile's own content. The comparison with CDIF 1.1 (test 6) composes each profile as 1.1 did (`generator/divergence/common.CHAIN_1_1`: Discovery, Data Description and Manifest on Core; Data Structure on Core, Discovery and Data Description), on both sides, so it stays comparable.

**Closed check (D82 (3), D84 (2)).** **[D88]** The closed check is a report, not a validity test: every CDIF schema is open world, a property no profile selects leaves the record valid and is listed for a human reviewer (a typo or an intended extension). The text below describes what the report checks. The entry point makes the record closed. For each class a record can reach from the root classes, the allowed keys are the union of the selections of **all** profiles, with the subclass expansion and the properties of co-types; a class no profile selects allows its Universe properties. Reach follows the Universe types of the allowed properties, references included, without subclass expansion and ignoring narrowed unions. The closed check is key closure only.

- JSON Schema: a closed `$defs` entry per reached class (`additionalProperties: false`; keys plus `@id`, `@type`, `@context` where they apply); each value an `anyOf` of the reached classes' closed entries, an `{"@id"}` object, scalars and typed literals, alone, in an array or in `{"@list"}`; the entry point adds `anyOf` of the root classes' closed entries. **[D88]** These `$defs` and the root (a `$ref` to the root's closed entry, `anyOf` for several roots) move to `<profile>.unselected.schema.json`, whose errors list the unselected properties; `<profile>.entry.schema.json` keeps only the `allOf`.
- SHACL: one `sh:closed` shape per Type value with `sh:ignoredProperties ( rdf:type )`, targeted by the Type value; where several reached classes share a Type value, the `sh:or` of one closed shape per class (**[D88]** one closed shape over the union of their properties, since `sh:or` results do not name the property; every closed shape, and every property shape in it that reaches a nested closed shape, has `sh:severity sh:Info` and the message "Property not selected by any CDIF profile"; validity is judged with Info allowed, the root check stays a violation). Value classes and DataTypes are closed by `sh:node` where a property reaches only them, on the list members for an ordered property.

**[D91] Undeclared profile content.** The report also lists, for a class the entry point's own profiles (the profile and its dependencies; **[D93]** the profile alone, or the composite's members) select, each property another CDIF profile selects but none of the entry point's profiles does, naming the selecting profiles: `schema:variableMeasured` in a Core record, selected by cdifDataDescription and cdifDiscovery. Not a validity test: the record stays valid. JSON Schema: in `<profile>.unselected.schema.json` the key's value is `{"not": {}}` with a description naming the profiles, so its error lists the key; SHACL: `sh:property [ sh:path P ; sh:maxCount 0 ; sh:severity sh:Info ; sh:message ]` in the entry point's closed shape, the message naming the profiles. A class only undeclared content reaches is reported at its parent's key. The harness separates the two: `unselected()` gives the D88 items (no profile selects the key), `undeclared()` the D91 items with the selecting profiles; where an `anyOf` fails through every alternative, the one needing the fewest keys removed, then the fewest D88 keys, is taken. Pydantic has no entry module (**[R1-16]**), so it reports neither.

**Root check (D83 (8), D84 (5)).** A root is a node of a root class's Type value that is not the object of any triple except the back-links `schema:about`, `skos:inScheme`, `skos:topConceptOf`. The SHACL entry point reports every root when there are two or more; JSON Schema's root and each profile's conformance rule ensure at least one. Pydantic checks duplicate `@id`s on the JSON document.

**[R1-17] Correction (F2).** "At least one root" holds only in JSON Schema and Pydantic. A graph with no node of a targeted class, the empty record included, conforms in SHACL: the conformance rule sits on the root class and fires only on a node of it. SHACL cannot reject such a record without a SPARQL-based target, which would be a decision of its own.

**Conformance declaration.** Each profile has a conformance rule: `schema:subjectOf/dcterms:conformsTo has value <conformsTo>` on its first root class, a violation (R-CORE-08, D78 (5)). The conformsTo IRIs (/1.1 now, /2.0 under discussion) await the CDIF authors.

Reference set: `out/entrypoints/`, generated from the workbook.

## 9. Documentation

Each element's documentation has up to five parts, in this order, each present only when it has text (D26, D79): Definition, Source definition (with release and IRI), Examples, Explanatory notes, and for profile selections the profile's notes per property. The text is reStructuredText.

| Part | JSON Schema | SHACL | Pydantic | Documentation pages |
| --- | --- | --- | --- | --- |
| Definition | `description` | `sh:description` (shapes) or `rdfs:comment` | docstring, field `description` | the definition |
| Source definition | appended to `description` | appended | appended | a separate block with the source link |
| Examples | `examples` where an example parses as a value | – | – | code blocks |
| Explanatory notes | – | – | – | notes |
| Profile notes | the profile artifact's `description` of the property | the profile shapes' `sh:description` | the profile module's field description | the profile's field-level page |
| Rule Definition | a note in `description` | `sh:message` | the error or warning text | listed with its class |
| **[R1-6]** Stub | a `description` naming the class as not selected by the profile | `sh:description` | docstring | – |

Generators strip the rST markup where the target takes plain text and never change the wording.

**[R1-19] Open point (A11, F9, F10).**

- **Where the parts come from.** The documentation parts are assembled only by `generator/comments.py`, as comments on the UML element tree. A generator from the resolved model has to build that tree, or the resolved model needs the parts itself. The second follows from section 3 and suits a round-trip reader (D86 c).
- **Examples.** No example in the docs or the implementation guides parses as a property value, so no JSON Schema `examples` are generated at present. If `examples` are wanted, the Examples parts need examples written as JSON values or as record fragments with the key.

**[R1-6] Traceability.** JSON Schema entries name their origin in `$comment` (the class and its workbook row, or "stub"); SHACL shapes in `rdfs:label`. Every generated element is also listed with its workbook row or decision in a trace file, which conformance test 1 reads.

## 10. Mapping summary

One row per construct of the resolved model; sections 4 to 9 give the details.

| Construct | JSON Schema (2020-12) | SHACL | Pydantic |
| --- | --- | --- | --- |
| Concrete class | `$defs` entry, all inherited properties copied in | `sh:NodeShape`; `sh:targetClass` only for own-CURIE Type values, else reached by `sh:node` | `BaseModel`, fields aliased to the keys |
| Abstract class | no entry; properties and rules in the subclasses | no shape | base class |
| **[R1-6]** Class referred to, not selected | stub entry: `@type`, identity | stub shape | stub model |
| Type values | `@type` contains each | `sh:targetClass` or `sh:hasValue` on `rdf:type` | `type_`, alias `@type` |
| Identity | `@id` required / allowed / **[R1-4]** `false` | `sh:IRI` / `sh:BlankNodeOrIRI` / `sh:BlankNode` | `id: str` / `Optional[str]` / **[R1-4]** none, `@id` rejected |
| Co-type | `if` / `then` on `@type` | both shapes; **[R1-5]** `sh:or` with `sh:node` where the co-type is untargeted | **[R1-5]** validator applying the co-type's model |
| DataType | `type: object`, no `@type`, no `@id` | `sh:node` | `BaseModel` |
| Language-tagged string | `{"@value", "@language"}` | `sh:datatype rdf:langString` | `LangString` model |
| Union | `anyOf` of the flattened alternatives | `sh:or`, never `sh:xone` | `Union[…]` |
| Enumeration | `enum` of serialized values | `sh:in` of string literals | `Literal[…]` or `Enum` |
| Pattern type | `pattern` | `sh:pattern` | **[R1-9]** `Annotated[StrictStr, StringConstraints(pattern=…)]` |
| Multiplicity | `required`, `minItems`, `maxItems`, array or single | `sh:minCount`, `sh:maxCount` | `Optional`, `list` with lengths |
| Unordered repeated values | `uniqueItems: true` | – (RDF has no duplicates) | **[R1-9]** validator |
| Ordered | `{"@list": […]}` required | list head + member path; **[R1-8]** the head checks the list form | **[R1-8]** model of the `{"@list"}` object |
| Embedding | `$ref` / `{"@id"}` / `anyOf` of both | `sh:node` / `sh:nodeKind sh:IRI` / `sh:or` of both | model / `IdRef` / union |
| Default | `default` | – | field default |
| Rule | `if`/`then`, `anyOf`, `oneOf`, `not`; notes for what it cannot express | **[R1-10]** one node shape per rule and class, body in `sh:and` or `sh:or`; `sh:xone`, `sh:not`, `sh:lessThan(OrEquals)`, SPARQL; `sh:severity`, `sh:message` | `model_validator` (after field validation); warnings as Python warnings |
| Selected class not reached by the profile's properties | **[R1-7]** applied by type (`$defs/walk`) | `sh:targetClass` | **[R1-7]** applied by type after the record |
| Documentation | `description` | `sh:description` | docstring |
| Profile | `<profile>.schema.json` + entry point | shapes graph + entry ontology | module per profile |

## 11. Conformance tests

A generator conforms when its artifacts pass these tests, whatever it reads.

1. **Coverage.** Every concrete class, every selected class and property of each profile, every rule and every enumeration value appears in the artifacts; every artifact element traces to an element of the resolved model, except the elements added by rule (closed entries and shapes, the root check, the `idRef` and `typedLiteral` helpers, the D59 exclusion), which trace to their decision. **[R1-20]** "Every rule" means every rule in every target: enforced, or written as a note, a deactivated shape or a documented graph-only rule, each saying why. "Every enumeration value" means every value of an enumeration that a selected property uses. Stubs and the type walk trace to their decision or proposal.
2. **Well-formed output.** Each JSON Schema validates against the 2020-12 meta-schema; each shapes graph parses and is valid SHACL; Pydantic modules import. **[R1-20]** "Valid SHACL" means that the graph passes the SHACL-SHACL meta-shapes.
3. **Entry points.** For each profile: a record that satisfies the profile but violates a depended-on profile is rejected; a combined record with properties of several profiles, also outside one dependency chain, is accepted; an unknown property, at the root or nested, is rejected (**[D88]** accepted, and listed by the unselected report and as `sh:Info`); a record with two root nodes is rejected; the empty record is rejected. **[R1-20]** The empty record is rejected by JSON Schema and Pydantic; SHACL cannot reject it (**[R1-17]**). The closed check is the entry point's, so the Pydantic modules accept unknown properties until there are Pydantic entry modules (**[R1-16]**). **[D88]** Accepting them is now the expected outcome in every target. **[D91]** A property another profile selects but the entry point's profiles do not is accepted and listed as undeclared profile content with the selecting profiles, apart from the D88 items; in a combined Discovery and Data Description record each entry point lists only the other profile's keys. **[D93]** A member violated is tested through the composite entry points: a record that violates Core but satisfies the other members, each alone, is rejected by the composite and accepted by those members' entry points; a combined record is accepted by its composite with no review items; each profile's entry point refers to that profile only; a profile's entry point now also lists Core's keys in a combined record as undeclared.
4. **Instances.** Examples that are complete records validate against the entry point of their profile; the counter-examples of the rules are rejected. **[R1-20]** Neither the implementation guides nor the docs hold complete records in the compacted form with CURIE keys. The test therefore needs a maintained set of test records: one valid record per profile, accepted without warnings, and counter-examples, each breaking one rule or constraint with its expected outcome per target. Every SHACL rule that uses SPARQL or a path-based Core constraint (count, equals, disjoint, is a value of, less than, unique per language, `@type` of a reference) is also tested on a small graph of its own: it reports the bad graph and not the good one.
5. **Agreement.** JSON Schema and SHACL accept and reject the same test records, except for warnings and for constructs JSON Schema cannot express (section 7). **[R1-20]** The exceptions, each named with the test record:
   - warnings;
   - the constructs of section 7 that JSON Schema cannot express;
   - duplicate values in an unordered array, which RDF cannot see (`uniqueItems`);
   - the empty record (**[R1-17]**);
   - a record whose root is not a dependency's root class (**[R1-15]**), until that is decided (**[D93]** no longer arises: profiles stand alone).
6. **Comparison with the published artifacts.** Every difference from the reference artifacts (1.1 now; 2.0 under discussion) is listed with its decision refs in `out/divergence.csv`; an unlisted difference is a generator error or a missing decision. **[R1-20]** The facts are read from the written artifacts, composed per profile with its dependencies, and must also equal the composed workbook. **[D93]** For 1.1, each profile is composed with its 1.1 chain (`CHAIN_1_1`), so the count is unchanged (722); against the workbook, each profile artifact alone equals the profile's rows, and the members' artifacts of each composite, composed, equal the members composed in the workbook. `out/divergence.csv` covers classes, keys, requirement and counts only, so value forms, the `@type` form, rules and documentation are not compared (**[R1-21]**).
7. **[R1-20] Determinism.** Two runs on the same workbook write byte-identical artifacts and reports.

The toolkit's reference: `out/entrypoints/` and the tests in `generator/tests/test_divergence.py` (closed check, root check, combined records). **[R1-20]** For the profile artifacts: `artifactgen/tests/` (`records.py` for the test records, `test_conformance.py` for tests 1 to 7).

## 12. Relation to the XMI interface specification and open points

**If this split is adopted** (with D86 option c), the interface specification keeps sections 2 to 8 as the XMI reading rules, each table reduced to the "recognized by" and "resolved model" columns; its section 9 and the target columns move here; its section 10 keeps the input check and gains the round-trip test; its section 1 names third-party tools and the round-trip reader as readers. Both documents refer to section 3 of this one for the resolved model.

**Open points that change this specification:**

| Point | Effect here |
| --- | --- |
| D85 (open): ordered properties whose list wrapper may be optional | sections 4, 6 and 10: `@list` or a plain array for the two `creator` properties; **[R1-8]** then also an alternative in the SHACL list-head check and the Pydantic list model |
| D86 (open): where the artifacts come from | whether this document exists as a separate specification |
| CDIF 2.0 (author response of 9 Dec, under discussion) | conformsTo /2.0; many content items (keys, categorical values, URL schemes, rule severities, archive parts), which change the model, not these mapping rules; the comparison artifacts move to mBB 2.0 |
| Pydantic entry modules | section 8: proposed here, not yet decided; **[R1-16]** interim: `validate` per module |
| w3id IRIs of the artifacts | awaiting the CDIF authors (D80 (5)) |
| **[R1-13]** `profiles A and B composed` (R-DD-09) | section 7: evaluated by the entry point (a), or read as declared conformance (b) |
| **[R1-15]** root classes of Data Structure | section 8: drop the extra roots, or decide how Core's root and conformance rules apply to records rooted elsewhere |
| **[R1-7]** reach of selected classes outside the profile's own paths | sections 8 and 10: by type (proposed) or by copied navigation properties |
| **[R1-19]** source of the documentation parts | section 9: the resolved model holds them, or the generator builds the UML element tree |
| **[R1-21]** comparison facets beyond `out/divergence.csv` | section 11, test 6: a reference list per facet (value forms, `@type`, rules, documentation) would make them checkable |

**Proposals that need a decision** (made as assumptions by the prototype):

- **[R1-3]** IRI values may be compacted;
- **[R1-4]** forbidden identity rejects `@id`;
- **[R1-5]** co-types in Pydantic by validator;
- **[R1-6]** stubs;
- **[R1-7]** reach by type;
- **[R1-9]** strict Pydantic types;
- **[R1-12]** references are opaque;
- **[R1-16]** interim Pydantic `validate`;
- **[R1-18]** file names.

This draft follows the interface specification after D84 and adds to it only the layering (section 2), the resolved-model vocabulary (section 3), the per-target detail for documentation (section 9) and rule kinds (section 7), and the proposed Pydantic entry modules. **[R1-1]** Revision 1 adds what the prototype found (section 13).

## 13. Changes from the draft of Dec 10, 2026 (revision 1)

Kinds: **C** correction, applies now; **P** proposal, needs a decision; **O** open point. Source: the prototype's assumptions (A) and findings (F) in `out/artifacts/artifact_report.md`.

| No. | Kind | Sections | Change | Source |
| --- | --- | --- | --- | --- |
| R1-1 | C | header, 1, 12 | Revision note; the prototype as a reference implementation | – |
| R1-2 | C | 3 | Class kinds completed; generated rules are parsed rules of the resolved model; narrowed alternatives keep their embedding; where the `Workbook` falls short of section 3 | F9 |
| R1-3 | P | 4 | IRI values may be compacted with a model prefix; rule comparisons with an IRI accept both forms | A10 |
| R1-4 | P | 5, 10 | Identity forbidden: `"@id": false` in JSON Schema, `@id` rejected in Pydantic, for every class with forbidden identity | A4 |
| R1-5 | C / P | 5, 10 | Context class shapes check their Type values; the D59 exclusion uses an untargeted constraints shape plus a targeted shape and guards rule shapes; untargeted co-types applied by `sh:or` (C); Pydantic co-types by validator (P) | A8 |
| R1-6 | P / C | 5, 8, 9, 10 | Stub entries, shapes and models for classes referred to but not selected (P); profile root `anyOf` over all root classes; trace in `$comment` and `rdfs:label` (C) | A3, F4 |
| R1-7 | P | 8, 10, 12 | Selected classes not reached through the profile's own properties are applied by type in JSON Schema and Pydantic | A2, F3 |
| R1-8 | C | 6, 10, 12 | SHACL list head checks the list form (tested shape given); Pydantic models the `{"@list"}` object | F1 |
| R1-9 | P / C | 6, 10 | Strict Pydantic types, `StringConstraints`, Python regex engine (P); `minLength 1` on lexical types, both patterns for pattern types with a lexical base, closed `{"@id"}` object, Pydantic unique-items validator (C) | A9 |
| R1-10 | C | 7, 10 | Rules on classes the profile does not select land in the stub; SHACL: one rule shape per rule and class, targeted or by `sh:targetObjectsOf` with a guard | A5, F4, F8 |
| R1-11 | C | 7 | SHACL rule bodies wrapped so results carry the rule's severity and message; Pydantic rules after field validation | F8 |
| R1-12 | C / P | 7 | Path steps after a union resolve on all alternatives (C); references are opaque to JSON Schema and Pydantic (P) | A6, F9 |
| R1-13 | O | 7, 12 | `profiles A and B composed` has no target as yet; two options; interim forms | A7, F6 |
| R1-14 | C | 7 | Count comparison in SPARQL (form given); what Pydantic evaluates on the JSON document and what stays graph-only | – |
| R1-15 | O | 8, 11, 12 | Data Structure's extra root classes cannot pass Core | F5 |
| R1-16 | P | 8, 11, 12 | Interim Pydantic `validate` per module until entry modules are decided | A1 |
| R1-17 | C | 8, 11 | SHACL cannot ensure "at least one root" or reject the empty record | F2 |
| R1-18 | P | 1, 8 | File names `<profile>.shacl.ttl`, `models/<profile>.py`, `models/cdif_runtime.py` | A12 |
| R1-19 | O | 9, 12 | Source of the documentation parts; examples as JSON values | A11, F9, F10 |
| R1-20 | C | 11 | Tests made precise: every rule in every target, SHACL meta-shapes, empty record and Pydantic openness in test 3, maintained test records and graph tests in test 4, the named agreement exceptions in test 5, facts read from the artifacts in test 6; new test 7 (determinism) | F2, F7, F10 |
| R1-21 | O | 11, 12 | Comparison facets not covered by `out/divergence.csv` | F7 |
