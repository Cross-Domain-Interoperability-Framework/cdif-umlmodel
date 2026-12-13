# CDIF artifact specification (draft): from the resolved model to JSON Schema, SHACL and Pydantic

Dec 10, 2026 · Joachim Wackerow (Claude Doc: "CDIF artifact specification (draft): from the resolved model to JSON Schema, SHACL and Pydantic")

## 1. Purpose, status and readers

This specification says what the generated CDIF artifacts look like: JSON Schema 2020-12, SHACL shapes graphs, Pydantic modules and the entry points per profile, and the JSON-LD instances they validate. It starts from the resolved model (section 3), not from any file format.

- **Status: exploratory draft.** It belongs to option c of D86 (open): the toolkit generates the artifacts from the resolved workbook, the XMI stays normative, and a round-trip test keeps the two equal. Nothing here is decided beyond the decisions it cites.
- **Content.** The target forms are those of the *Interface specification for downstream generators* (after D84): its section 9 and the JSON Schema, SHACL and Pydantic columns of its sections 4 to 7, gathered here without the XMI reading rules.
- **Readers.** The toolkit's own artifact writers; any third-party generator, whether it starts from the XMI or elsewhere; the CDIF authors, who decide how records are validated.
- **Not covered.** How the model is encoded in the XMI (the interface specification, sections 2 to 8); the layout of output files beyond the names fixed in D75 (1) and D80 (5).

## 2. Layering

Two specifications share one middle layer, the resolved model:

| Step | From | To | Specified by | Checked by |
| --- | --- | --- | --- | --- |
| Resolve | workbook (CSV sheets) | resolved model | the workbook checks C01 to C20 and the decisions | `python3 -m generator` (Stage 1, composition check) |
| Encode | resolved model | XMI (UCMIS + D81) | XMI interface specification, sections 2 to 8 | check_uml.py, Eclipse UML2 Diagnostician |
| Decode | XMI | resolved model | the same sections, read in reverse | round-trip test: decoded model equals resolved model |
| Generate | resolved model | JSON Schema, SHACL, Pydantic, entry points, documentation | **this specification** | conformance tests, section 11 |

A third-party generator may start from the XMI (decode, then generate) or from any other source of the resolved model; its artifacts conform if they follow this specification. The toolkit's own writers start from the resolved model in memory and never decode the XMI.

## 3. The resolved model

The resolved model is the CDIF model with every convention already applied: no information data types, no naming conventions, no default values carrying data. Both specifications refer to these concepts; the XMI interface specification says where each is found in the XMI.

| Concept | Attributes | XMI encoding (interface specification) |
| --- | --- | --- |
| Vocabulary | prefix, namespace IRI, title, version | PackageInformation (3) |
| Class | CURIE; abstract; **Type values** (the `@type` values); **identity** (required, optional, forbidden); kind (ordinary, context, value); co-types; properties, own and inherited (flattened, D16) | Class, `_rdfType_` and `_coType_` dependencies, `id` attribute (4) |
| Property | IRI (CURIE); **key** (the JSON key); value type; multiplicity; ordered; embedding (inline, inline or reference, reference); default; defined in which class | ownedAttribute, KeyInformation, PropertyInformation, aggregation (5) |
| Union | its flattened alternatives, each a type with its own embedding | unions package (4.4) |
| Enumeration | literals with their serialized values | Enumeration, LiteralInformation (4.5) |
| Primitive and pattern type | base type; regular expression; for xsd types the lexical pattern | PrimitiveType, PatternInformation (4.6) |
| Rule | ID; profile or none (Universe rule); appliesTo class; kind; severity; parsed if, then, properties; message | RuleInformation (7.4) |
| Profile | ID; conformsTo IRI; root classes; repeated-value form; depends on (transitive); selection: class → properties and requirement (required, recommended, optional); narrowings: class.property → multiplicity and type; narrowed unions | PackageInformation, SelectionInformation, profile classes and unions, `_dependsOn_` (7) |
| Documentation | per element: definition, source definition, examples, explanatory notes, profile notes | ownedComment (8) |

The in-memory form is the generator's `Workbook` object after loading and composition (`generator/load.py`); a decoded XMI must produce the same content.

## 4. Instance conventions

A CDIF record is compacted JSON-LD. Every artifact validates this form; JSON Schema and Pydantic see the JSON document, SHACL sees its RDF graph.

| Construct | In the record | In RDF |
| --- | --- | --- |
| Property key | the property's CURIE: prefix + `:` + key (`schema:name`, `schema:query-input`); keys starting with `@` are written bare (`@value`, `@language`) | the property IRI |
| Node type | `@type`: a string or an array; must contain the class's Type values; further types are allowed (D72 GQ-14) | `rdf:type` |
| Node identifier | `@id`: an IRI, never a `_:` label, where identity is required or optional | the node IRI; a blank node where identity is forbidden or `@id` is absent |
| Reference | `{"@id": IRI}` | an IRI object, not necessarily described in the graph (D21) |
| Repeated values | an array; a single value too where the profile's repeated-value form is `single-or-array` (D66) | several triples |
| Ordered values | `{"@list": […]}`, also for one value (D35); D85 (open) may allow a plain array for the two `creator` properties | an RDF list |
| xsd lexical types (date, dateTime, gYear, gYearMonth, language, anyURI) | a plain string, no `@type` coercion (D46 R2) | an `xsd:string` literal in the lexical form |
| `xsd:decimal` | a JSON number | `xsd:integer` or `xsd:double` |
| WKT literal | `{"@type": "geosparql:wktLiteral", "@value": …}` | a `geosparql:wktLiteral` literal |
| Language-tagged string | `{"@value": …, "@language": …}` | an `rdf:langString` literal |
| Strings | non-empty (D83 (3)) | non-empty |

## 5. Classes

Every concrete class gets one schema entry, one shape and one model, each with all its own and inherited properties (D16: flattened, never `allOf` or `rdfs:subClassOf` to a parent).

| Class kind | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- |
| Ordinary class (Type value = its own CURIE) | `$defs` entry, `type: object`; `@type` contains the Type values | `sh:NodeShape` with `sh:targetClass` the Type value | `BaseModel`, fields aliased to the keys; `type_` aliased to `@type` |
| Context class (Type values from another class: catalog record as `schema:Dataset`, contributor as `schema:Role`) | its own `$defs` entry, reached through the property that leads to it | shape **without** target, reached by `sh:node` from that property (D40) | its own model |
| Value class (identity forbidden, no rdfType: `cdif:DescriptorValueEntry`) | `$defs` entry without `@type` and `@id` | shape without target, `sh:nodeKind sh:BlankNode`, reached by `sh:node` | model without `id` |
| DataType (`cdi:Statistic`) | `type: object`, no `@type`, no `@id` | shape without target, reached by `sh:node` | `BaseModel` |
| Abstract class | no entry of its own; properties and rules copied into the subclasses | no shape of its own (D84 (7)) | base class |

**Identity.** Required: `@id` required, an IRI (`pattern: "^(?!_:)"`), SHACL `sh:nodeKind sh:IRI`, Pydantic `id: str`. Optional: `@id` allowed, `sh:BlankNodeOrIRI`, `Optional[str]`. Forbidden: no `@id`, `sh:BlankNode`, no field.

**Exclusion of context nodes (D59 (1)).** Where a class's Type value is also a context class's Type value, the class's shape applies its constraints only to nodes that are not context nodes: `sh:or ( [ sh:property [ sh:path schema:additionalType ; sh:hasValue dcat:CatalogRecord ] ] [ sh:node` the class's constraints `] )`. JSON Schema needs no exclusion, because the record is reached through `schema:subjectOf`.

**Co-types (D18, D58).** JSON Schema: `if` `@type` contains the co-type's Type value `then` its schema. SHACL: both shapes apply to a node with both types. Pydantic: a combined model.

**Type anchors.** A class that only provides a Type value (`schema:Role`, `schema:EntryPoint`) gets no schema, shape or model of its own.

## 6. Properties

**Multiplicity and arrays.**

| Multiplicity | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- |
| lower ≥ 1 | in `required`; `minItems` = lower when upper > 1 | `sh:minCount` | required field |
| upper = 1 | a single value | `sh:maxCount 1` | single value |
| upper > 1 or `*` | an array (`maxItems` when bounded), or single-or-array where the profile says so (D66); `uniqueItems: true` when not ordered (D83 (4)) | `sh:maxCount` when bounded | `list`, with lengths |
| [0..0] (narrowed union alternatives only) | the alternative is left out | left out of `sh:or` | left out of `Union` |

Recommended properties are not multiplicities but warning rules (section 7).

**Ordered properties (D35).** JSON Schema requires `{"@list": […]}`, also for one value. SHACL has two property shapes: the plain path with `sh:maxCount 1` (the list head), and `sh:minCount 1` when required; and the member path `( P [ sh:zeroOrMorePath rdf:rest ] rdf:first )` with the value constraints and the member multiplicity. Pydantic: `list`.

**Embedding (D19, D47).**

| Embedding | Record | JSON Schema | SHACL | Pydantic |
| --- | --- | --- | --- | --- |
| inline | the node | `$ref` to the class schema | `sh:node` of the class shape | the model |
| inline or reference | the node or `{"@id"}` | `anyOf` of `$ref` and an `{"@id"}` object | `sh:or ( [ sh:node … ] [ sh:nodeKind sh:IRI ] )` | `Union[Model, IdRef]` |
| reference | `{"@id"}` only | an `{"@id"}` object | `sh:nodeKind sh:IRI`, never `sh:class` (D21) | `IdRef` |

**Unions.** `anyOf` of the flattened alternatives in JSON Schema, `sh:or` in SHACL, never `oneOf` or `sh:xone`: a reference carries no type and satisfies every reference-capable alternative (review 2 F26). Pydantic `Union[…]`. Each class alternative carries its own embedding.

**Enumerations.** JSON Schema `enum` of the serialized values; SHACL `sh:in` of string literals, also where a value looks like a CURIE; Pydantic `Literal[…]` or `Enum`.

**Primitive and pattern types.**

| Type | JSON Schema | SHACL |
| --- | --- | --- |
| String, Integer, Boolean | string (`minLength: 1`), integer, boolean | `xsd:string` (`sh:minLength 1`), `xsd:integer`, `xsd:boolean` |
| xsd anyURI, date, dateTime, gYear, gYearMonth, language | string + `pattern` of the lexical space (no `format`) | `sh:or ( [ sh:datatype xsd:X ] [ sh:datatype xsd:string ; sh:pattern … ] )` |
| xsd decimal | number | `sh:or` of `xsd:decimal`, `xsd:integer`, `xsd:double` |
| wktLiteral | the value object | `sh:datatype geosparql:wktLiteral` |
| Pattern types (HttpUrl, Email, HexBinary, Iso8601Interval) | the base type + `pattern` | the base type's form + `sh:pattern` |
| Language-tagged string | `{"@value", "@language"}` object | `sh:datatype rdf:langString`; with a plain-string alternative `sh:or` of both |
| Reference (`common:Resource`) | `{"@id"}` object | `sh:nodeKind sh:IRI` |

Pydantic follows JSON Schema: `constr(pattern=…)` for patterns.

**Defaults.** JSON Schema `default` and a Pydantic field default; SHACL nothing. On a reference property the default is `{"@id": IRI}`.

## 7. Rules

A rule's condition and effect are parsed by the CDIF rule grammar (`generator/rule_grammar.py`, D22, D72 GQ-07, D83, D84 (3)); its message is its Definition (D83 (7)).

**Placement (D84 (3)).** A rule goes into the schema entry, shape and model of its appliesTo class and is copied into every subclass's. An abstract class's rules land in its concrete subclasses. A context or value class's shape is reached by `sh:node`, so its rules fire where its nodes occur. Universe rules (no profile) apply in every artifact that contains their class; profile rules apply in the profile's artifacts and, through composition, in every entry point that includes the profile.

**Semantics.** Each path step is resolved like a property (its IRI and key). A step through an ordered property reaches the list members. `every value of P where (C)` without a value predicate asserts C for every value; with one, the where clause filters. The kind is informative: the meaning comes from if, then and properties. `profiles A and B composed` is evaluated when an entry point is generated.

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

**Severity.** Violation: an error in every target. Warning: SHACL `sh:severity sh:Warning`; a Python warning in Pydantic (D84 (8)); a note in the JSON Schema description, which has no severities. Recommended properties are warning rules `P present`.

**Message.** SHACL `sh:message`, the Pydantic error text, the JSON Schema note.

## 8. Profiles

**Profile artifacts (D75).** Each profile has its own artifacts, holding only what it sets: its selected classes with their selected properties (the subclass expansion already applied, D72 GQ-29), its narrowings in place of the Universe properties, its rules and recommendations. They are **open**: a property the profile does not select passes (D82 (3)).

| Target | Profile artifact | Entry point |
| --- | --- | --- |
| JSON Schema | `<profile>.schema.json` | `<profile>.entry.schema.json`: `allOf` of `$ref` to the profile's schema and each depended-on profile's, plus the closed check |
| SHACL | shapes graph `<conformsTo>/shapes` | `<conformsTo>/shapes/entry`: an `owl:Ontology` importing each shapes graph, plus closed shapes and the root check |
| Pydantic | one module per profile | a module combining the profile with its dependencies (proposed; not yet in a decision) |

**Composition (D57).** A record that declares a profile must satisfy it and every profile it depends on, transitively, as a conjunction. The composition check guarantees the conjunction is satisfiable.

**Closed check (D82 (3), D84 (2)).** The entry point makes the record closed. For each class a record can reach from the root classes, the allowed keys are the union of the selections of **all** profiles, with the subclass expansion and the properties of co-types; a class no profile selects allows its Universe properties. Reach follows the Universe types of the allowed properties, references included, without subclass expansion and ignoring narrowed unions. The closed check is key closure only.

- JSON Schema: a closed `$defs` entry per reached class (`additionalProperties: false`; keys plus `@id`, `@type`, `@context` where they apply); each value an `anyOf` of the reached classes' closed entries, an `{"@id"}` object, scalars and typed literals, alone, in an array or in `{"@list"}`; the entry point adds `anyOf` of the root classes' closed entries.
- SHACL: one `sh:closed` shape per Type value with `sh:ignoredProperties ( rdf:type )`, targeted by the Type value; where several reached classes share a Type value, the `sh:or` of one closed shape per class. Value classes and DataTypes are closed by `sh:node` where a property reaches only them, on the list members for an ordered property.

**Root check (D83 (8), D84 (5)).** A root is a node of a root class's Type value that is not the object of any triple except the back-links `schema:about`, `skos:inScheme`, `skos:topConceptOf`. The SHACL entry point reports every root when there are two or more; JSON Schema's root and each profile's conformance rule ensure at least one. Pydantic checks duplicate `@id`s on the JSON document.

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

Generators strip the rST markup where the target takes plain text and never change the wording.

## 10. Mapping summary

One row per construct of the resolved model; sections 4 to 9 give the details.

| Construct | JSON Schema (2020-12) | SHACL | Pydantic |
| --- | --- | --- | --- |
| Concrete class | `$defs` entry, all inherited properties copied in | `sh:NodeShape`; `sh:targetClass` only for own-CURIE Type values, else reached by `sh:node` | `BaseModel`, fields aliased to the keys |
| Abstract class | no entry; properties and rules in the subclasses | no shape | base class |
| Type values | `@type` contains each | `sh:targetClass` or `sh:hasValue` on `rdf:type` | `type_`, alias `@type` |
| Identity | `@id` required / allowed / absent | `sh:IRI` / `sh:BlankNodeOrIRI` / `sh:BlankNode` | `id: str` / `Optional[str]` / none |
| Co-type | `if` / `then` on `@type` | both shapes | combined model |
| DataType | `type: object`, no `@type`, no `@id` | `sh:node` | `BaseModel` |
| Language-tagged string | `{"@value", "@language"}` | `sh:datatype rdf:langString` | `LangString` model |
| Union | `anyOf` of the flattened alternatives | `sh:or`, never `sh:xone` | `Union[…]` |
| Enumeration | `enum` of serialized values | `sh:in` of string literals | `Literal[…]` or `Enum` |
| Pattern type | `pattern` | `sh:pattern` | `constr(pattern=…)` |
| Multiplicity | `required`, `minItems`, `maxItems`, array or single | `sh:minCount`, `sh:maxCount` | `Optional`, `list` with lengths |
| Unordered repeated values | `uniqueItems: true` | – (RDF has no duplicates) | – |
| Ordered | `{"@list": […]}` required | list head + member path | `list` |
| Embedding | `$ref` / `{"@id"}` / `anyOf` of both | `sh:node` / `sh:nodeKind sh:IRI` / `sh:or` of both | model / `IdRef` / union |
| Default | `default` | – | field default |
| Rule | `if`/`then`, `anyOf`, `oneOf`, `not`; notes for what it cannot express | `sh:or`, `sh:xone`, `sh:not`, `sh:lessThan(OrEquals)`, SPARQL; `sh:severity`, `sh:message` | `model_validator`; warnings as Python warnings |
| Documentation | `description` | `sh:description` | docstring |
| Profile | `<profile>.schema.json` + entry point | shapes graph + entry ontology | module per profile |

## 11. Conformance tests

A generator conforms when its artifacts pass these tests, whatever it reads.

1. **Coverage.** Every concrete class, every selected class and property of each profile, every rule and every enumeration value appears in the artifacts; every artifact element traces to an element of the resolved model, except the elements added by rule (closed entries and shapes, the root check, the `idRef` and `typedLiteral` helpers, the D59 exclusion), which trace to their decision.
2. **Well-formed output.** Each JSON Schema validates against the 2020-12 meta-schema; each shapes graph parses and is valid SHACL; Pydantic modules import.
3. **Entry points.** For each profile: a record that satisfies the profile but violates a depended-on profile is rejected; a combined record with properties of several profiles, also outside one dependency chain, is accepted; an unknown property, at the root or nested, is rejected; a record with two root nodes is rejected; the empty record is rejected.
4. **Instances.** Examples that are complete records validate against the entry point of their profile; the counter-examples of the rules are rejected.
5. **Agreement.** JSON Schema and SHACL accept and reject the same test records, except for warnings and for constructs JSON Schema cannot express (section 7).
6. **Comparison with the published artifacts.** Every difference from the reference artifacts (1.1 now; 2.0 under discussion) is listed with its decision refs in `out/divergence.csv`; an unlisted difference is a generator error or a missing decision.

The toolkit's reference: `out/entrypoints/` and the tests in `generator/tests/test_divergence.py` (closed check, root check, combined records).

## 12. Relation to the XMI interface specification and open points

**If this split is adopted** (with D86 option c), the interface specification keeps sections 2 to 8 as the XMI reading rules, each table reduced to the "recognized by" and "resolved model" columns; its section 9 and the target columns move here; its section 10 keeps the input check and gains the round-trip test; its section 1 names third-party tools and the round-trip reader as readers. Both documents refer to section 3 of this one for the resolved model.

**Open points that change this specification:**

| Point | Effect here |
| --- | --- |
| D85 (open): ordered properties whose list wrapper may be optional | sections 4, 6 and 10: `@list` or a plain array for the two `creator` properties |
| D86 (open): where the artifacts come from | whether this document exists as a separate specification |
| CDIF 2.0 (author response of 9 Dec, under discussion) | conformsTo /2.0; many content items (keys, categorical values, URL schemes, rule severities, archive parts), which change the model, not these mapping rules; the comparison artifacts move to mBB 2.0 |
| Pydantic entry modules | section 8: proposed here, not yet decided |
| w3id IRIs of the artifacts | awaiting the CDIF authors (D80 (5)) |

This draft follows the interface specification after D84 and adds to it only the layering (section 2), the resolved-model vocabulary (section 3), the per-target detail for documentation (section 9) and rule kinds (section 7), and the proposed Pydantic entry modules.
