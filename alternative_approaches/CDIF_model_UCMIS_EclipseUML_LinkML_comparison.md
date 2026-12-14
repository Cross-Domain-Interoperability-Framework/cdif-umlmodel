# CDIF model: UCMIS, Eclipse UML with a CDIF profile, or LinkML

Dec 10, 2026 · Joachim Wackerow (Claude Doc: "CDIF model: UCMIS, Eclipse UML with a CDIF profile, or LinkML")

## Summary

Dropping the Enterprise Architect round trip removes about half of the model's special solutions: those that exist only because UCMIS allows no stereotypes, tagged values or constraints. The other half come from the gap between UML and RDF/JSON-LD and stay in every direction.

Four directions are possible; D combines with A:

- **A: keep UCMIS.** The model stays as it is. A new Python generator reads the information data types and naming conventions of the interface specification.
- **B: Eclipse UML with a CDIF profile.** Stereotypes with typed tagged values replace the information data types, name-coded dependencies and identity attributes. EA editing and UCMIS conformance are given up.
- **C: LinkML.** The workbook generates a LinkML schema instead of UML. LinkML has native slots for most of the special solutions and its own generators; UML becomes a generated view.
- **D: artifacts straight from the workbook (with A).** The UCMIS model stays as the exchange format, but the toolkit's own JSON Schema, SHACL, Pydantic and documentation writers work on the resolved model in memory instead of decoding the XMI. A round-trip test keeps the XMI equal to the artifacts.

In all four the workbook, the 86 decisions, the checks and most tests carry over: what changes is the generator's back end. The choice turns on one question: does the model still have to be UML for an audience or a toolchain beyond CDIF (DDI-CDI alignment, UCMIS tools, EA users)? A test run of LinkML 1.12.1 on a CDIF slice (section "Verification") shows that its generators do not produce CDIF's JSON-LD forms and that it yields no UML model, so C would still need CDIF's own generators. The realistic choice is between A, the cheapest now but keeping the special tooling, and B, the cleaner UML. D removes the main cost of A: the special solutions stay in the XMI for UML tools, but no own generator has to decode them. Recommended: A with D (decision D86 on the Decision Sheet).

## Starting point

The model was built under one requirement: a safe round trip between Enterprise Architect and Eclipse modelling, which UCMIS guarantees by allowing only a fixed set of UML items. No stereotypes, no tagged values, no constraints, no `Package::URI`, no `EnumerationLiteral.specification`. Even the four items the model does use beyond that (Dependency, `redefinedProperty`, Integer and Boolean defaults, defaults on Class attributes) are now a UCMIS extension proposal (D81).

Everything RDF and JSON-LD need beyond plain classes and properties therefore had to be encoded in plain UML:

- metadata in read-only information data types whose attribute default values carry the data (PackageInformation, KeyInformation, PropertyInformation, LiteralInformation, PatternInformation, RuleInformation, SelectionInformation);
- meaning in names (`<Class>_rdfType_<Supplier>`, `_coType_`, `_uses_`, `_dependsOn_`, `<Prefix>Properties`, `rule<ID>`, `rec<CODE><Class><Prop>`);
- identity in an `id` attribute, value objects recognized by structure;
- rules as one line of text in a custom grammar.

The interface specification for downstream generators exists to explain these encodings. The existing ucmism2t (QVTo and Acceleo) would need special handling for most of them, so a new Python generator is planned. That raises the question whether the encodings are still worth keeping.

## The directions

**A: keep UCMIS.** The model stays a canonical XMI with UCMIS items plus the D81 extension. The new Python generator implements the interface specification as it stands: it reads information data types, decodes names and parses rule text. EA, Papyrus and the UCMIS toolchain all keep reading the model.

**B: Eclipse UML with a CDIF profile.** The generator writes native Eclipse `.uml` files and a CDIF UML profile (`.profile.uml`). Stereotypes carry what the information data types and names carry today: «vocabulary» and «cdifProfile» on packages, «rdfClass» and «rdfProperty» on classes and properties, «rule» on Constraints, «selection» on profile classes, «union», «pattern». Tagged values are typed, including references to model elements where today there are strings of CURIEs or xmi:ids. Papyrus edits and validates the model; EA can no longer be relied on, and the model is no longer a UCMIS model.

**C: LinkML.** The workbook generates a LinkML schema (YAML): one schema per vocabulary and per profile, profiles importing the Universe. LinkML's own generators produce JSON Schema, SHACL, Pydantic, JSON-LD contexts and documentation; UML diagrams (PlantUML, Mermaid) are generated from the schema. Where LinkML's generators fall short (closed entry points, profile composition, part of the rules), the CDIF Python tool post-processes or adds its own output.

**D: artifacts straight from the workbook, combined with A.** The generator already holds the resolved model in memory: Type values, identity, selections with the subclass expansion, composition, flattened unions, parsed rules. Today it encodes this into the XMI, and a second tool would decode it again. In D one Python pipeline goes workbook → resolved model → writers for the XMI, JSON Schema, SHACL, Pydantic and documentation; the entry-point writer and the divergence report already work this way. The XMI stays a UCMIS model for EA, Papyrus, the UCMIS toolchain and DDI-CDI alignment. To keep it normative and equal to the artifacts, a small reader built strictly from the interface specification reads the generated XMI back into the resolved model, and a test fails on any difference. That reader proves a third-party tool gets everything from the XMI, without a full ucmism2t replacement.

## Special solutions per direction

The rows are the model's special solutions that exist because of the UCMIS restriction; the next section lists those that stay in every direction.

| Need | A: UCMIS (today) | B: Eclipse UML + CDIF profile | C: LinkML |
| --- | --- | --- | --- |
| Namespace, prefix, versions of a vocabulary | PackageInformation attributes with default values | `Package::URI` + «vocabulary» tags | `id`, `prefixes`, `default_prefix`, `version` |
| Profile root, repeated-value form | PackageInformation: a string of xmi:ids; `array` or `single-or-array` | «cdifProfile» tags: `root : Class[1..*]`, an enumeration | `tree_root` on each root class, a schema annotation |
| Property IRI and JSON key | KeyInformation, PropertyInformation looked up by attribute name; `_uses_` dependencies | «rdfProperty» tags `iri`, `key` | `slot_uri`; the key is the slot name or an alias |
| Class IRI, `@type` values | `<Class>_rdfType_<Supplier>` dependencies, type-anchor classes | «rdfClass» tag `types : String[*]` | `class_uri`; `designates_type` for the `@type` slot |
| Co-types | `_coType_` dependencies | stereotyped dependency «coType» | `mixins` or a rule; no exact equivalent |
| Profile dependencies | `_dependsOn_` dependencies | stereotyped dependency «dependsOn» | `imports` |
| Identity | an `id` attribute, value classes by structure | tag `identity {required, optional, forbidden}`; value objects as DataTypes | `identifier: true`; classes without one are inlined |
| Enumeration values | LiteralInformation | `EnumerationLiteral.specification` | `permissible_values` with `meaning` |
| Patterns, xsd lexical spaces | patterns package, PatternInformation | «pattern» tag `regex` on the PrimitiveType | `types` with `pattern` |
| Rules | RuleInformation: text with profile, appliesTo, kind, severity | a Constraint owned by its class, «rule» tags for severity and profile; body in the CDIF grammar | `rules` (pre- and postconditions) for most; the rest as annotations for the CDIF tool |
| Recommended properties | generated `rec…` rules | a tag on the selection | `recommended: true` |
| Profile selection | SelectionInformation: CURIE lists in default values | «selection» tag `properties : Property[*]` | the profile schema lists its classes and `slots`; `slot_usage` narrows |
| Narrowing in a profile | profile classes with `redefinedProperty` (UCMIS extension) | the same, plain UML | `slot_usage` |
| Narrowed unions | profile unions redefining alternatives [0..0] | a tag on the union listing allowed alternatives | `slot_usage` with a narrower `any_of` |
| Embedding or reference | aggregation composite / shared / none | the same | `inlined`, `inlined_as_list` |
| Defaults | LiteralString/Integer/Boolean (UCMIS extension) | plain UML | `ifabsent` |
| Ordered values (D35) | `isOrdered`; D85 adds ListInformation | `isOrdered` + tag `listForm` | `list_elements_ordered`; "list or array" needs an annotation |
| Element identifiers | `xmi:id` convention (D42) | Eclipse keeps ids; convention optional | not needed (names are ids) |

In B every row becomes a stereotype or plain UML; in C most rows have a native slot, three need an annotation the CDIF tool reads (co-types, list form, rules beyond pre- and postconditions).

D keeps column A in the XMI. The difference is who decodes it: in A every artifact generator does; in D only the round-trip reader does, and only to prove the XMI complete. The artifact writers read the resolved model, in which none of these rows needs decoding.

## What stays in every direction

These come from the gap between an object model and RDF/JSON-LD, not from UCMIS:

- **Unions.** UML has no union type, so B still needs union classes (marked «union» instead of by their package). LinkML's `any_of` is native, which removes the generated alternative names.
- **Context classes.** One RDF class with several shapes (catalog record and dataset as `schema:Dataset`, contributor as `schema:Role`) needs a class per shape and an exclusion in SHACL, in every direction.
- **Co-typing.** A node with several `@type`s that must satisfy several classes has no direct equivalent in UML or LinkML.
- **Profile semantics.** Composition as a conjunction, closed entry points over all selections, the single-root check: CDIF's own design, generated by CDIF's own code in every direction.
- **The rule grammar.** OCL (B) would be native but is hard to translate to JSON Schema and SHACL; LinkML rules cover conditionals and value constraints, not path comparisons, inverse paths or per-language uniqueness. The CDIF grammar or something close to it stays.
- **JSON-LD forms.** Plain strings for xsd lexical types (D46 R2), language-tagged strings, `@list` or a plain array (D85).

This part of the interface specification (sections 4.4, 7.3, 7.4 and the JSON-LD rules of section 5) does not get shorter in any direction.

## Criteria compared

| Criterion | A: UCMIS | B: Eclipse UML + CDIF profile | C: LinkML | D: A, artifacts from the workbook |
| --- | --- | --- | --- | --- |
| Editing and viewing | EA, Papyrus, Eclipse | Papyrus, Eclipse; EA not reliable for stereotype applications | YAML in an editor; diagrams generated; no UML editor | as A |
| Tools that read the model | UCMIS toolchain (ucmism2m, ucmism2t, documentation pipeline), any UML tool | Eclipse UML2, Papyrus, a Python reader (lxml, pyecore) for `.uml` and stereotype applications | the LinkML toolchain (Python), any YAML reader | as A; the own artifact writers read the resolved model |
| Generators to write | all of them, in Python: JSON Schema, SHACL, Pydantic, docs, entry points | the same set, reading tags instead of conventions | entry points, closed checks, the rules LinkML lacks, post-processing; the JSON-LD-facing generators still to be written (see Verification) | the same set as A, but on the resolved model, without decoding; plus a small XMI reader for the round-trip test |
| Interface specification | as now (11 sections), the contract for every generator | sections 3, 5.1, 6, 7.1, much of 7.4 become "read the stereotype" | replaced by the LinkML metamodel plus a short CDIF supplement | as now, the contract for third-party tools; its conformance is tested by the round trip |
| Validation of the model | check_uml.py, Eclipse UML2 Diagnostician | Diagnostician plus profile constraints (a stereotype applied where it is allowed) | `linkml-lint`, schema validation | as A, plus the round-trip test |
| Alignment with DDI-CDI and UCMIS | full: same metamodel and conventions as DDI-CDI | partial: UML, but no longer UCMIS | none at the model level; DDI-CDI mappings stay as IRIs (D29) | full, as A |
| Effort from today | least now; most in the generators | moderate: profile definition, new writer, rewrite of the specification | largest switch: new writer, new metamodel, learning LinkML; the JSON-LD-facing generators still to be written (see Verification) | small switch: the writers are needed in A too; they read the in-memory model the generator already builds |
| Main risk | special tooling stays special; every new generator reimplements the conventions | maintaining a profile and its versions; Papyrus-only editing | confirmed: LinkML's generators do not match CDIF's JSON-LD forms, class unions and shared RDF types (see Verification) | the XMI and the artifacts drift apart if the round-trip test is skipped; the normative statement (D01, D27) must change |

A keeps the widest audience for the model; B gives the cleanest UML at the cost of UCMIS and EA; C would save code only if LinkML's own data forms were acceptable, which the verification rules out for CDIF. D keeps A's audience and removes A's decoding burden from the toolkit's own generators.

## Verification: LinkML 1.12.1 on a CDIF slice

A slice of CDIF Core was written as a LinkML schema and run through `gen-json-schema`, `gen-shacl`, `gen-jsonld-context`, `gen-pydantic` and `gen-plantuml` (10 Dec 2026). The slice: Dataset with name, identifier, language-tagged keywords, an ordered creator list of Person or Organization, distribution, and the catalog record as a second class with `class_uri: schema:Dataset`; two rules (a conditional on Dataset, "name or identifier" on Person). The generated artifacts were tested with a CDIF-style JSON-LD record and with the same record in LinkML's own JSON form. Files: `experiments/linkml/`.

| Check | Result |
| --- | --- |
| CDIF JSON-LD record against the generated JSON Schema | Rejected (4 errors): `@context`, `@id`, `@type` and all `schema:` keys are "additional properties"; the schema expects `id`, `type`, `name` |
| The same record in LinkML's JSON form | Rejected (2 errors): the creator union became `anyOf [{type: string}]`, so a Person object fails; the `type` enum is put on an array and fails for every value |
| Rule "name or identifier" on Person | Not enforced: JSON Schema gets a `then` without `if`; Pydantic keeps both rules only as metadata |
| Catalog record and Dataset, both `schema:Dataset` | SHACL merges them into one closed shape: every Dataset must have `conformsTo`, every record a name and identifier. The CDIF record fails on both nodes |
| Ordered creator | No `@container: @list` in the context and no list handling in SHACL; an `@list` value fails the creator shape |
| References (`about`, `subjectOf`) | `sh:class`, which fails when the referenced node is not in the graph (CDIF uses `sh:nodeKind` only, D21) |
| Language-tagged keywords | SHACL accepts only `rdf:langString`, so plain strings fail; JSON Schema reduces them to plain strings |
| A fixed IRI value (`additionalType` = `dcat:CatalogRecord`) | Not expressible: `equals_string` requires range string, so the generators refuse it for an IRI slot |
| UML | PlantUML text only; the creator union is shown as `string`. No XMI, Ecore or UML-model generator exists in the package |

Both limitations are confirmed: the generated JSON Schema and SHACL describe LinkML's data form, not CDIF's JSON-LD, and LinkML yields UML pictures, not a UML model. On top of that, two features CDIF depends on fail even for LinkML's own form: unions of classes in JSON Schema, and two classes sharing one RDF type in SHACL. For CDIF, C would mean writing the JSON-LD-facing generators anyway, so it loses its main advantage.

## What carries over

Most of the work done so far is independent of the output format:

| Part of the toolkit | A | B | C | D |
| --- | --- | --- | --- | --- |
| Workbook (classes, properties, unions, rules, selections) and its sources | unchanged | unchanged | unchanged | unchanged |
| Decisions D01 to D86 | unchanged | the conventions D42, D48, D76, D78 (1), D81, D82 (1) and parts of D22, D36, D41, D75 are replaced by profile decisions | the same, replaced by LinkML equivalents | unchanged, except D01 and D27 (D86) |
| Workbook checks (C01 to C20), composition check, catalogue derivation | unchanged | unchanged | unchanged | unchanged |
| Rule grammar and parser | unchanged | unchanged; rules move into Constraints | unchanged; rules LinkML can express are translated | unchanged; the artifact writers use the parsed rules directly |
| Universe and profile builders (`build_universe.py`, `build_profiles.py`) | unchanged | rewritten for the profile | replaced by a LinkML writer | unchanged |
| XMI writer, check_uml.py | unchanged | replaced by a `.uml` writer and profile checks | dropped | unchanged, plus an XMI reader for the round-trip test |
| Entry-point writer and its tests | unchanged | unchanged (reads the workbook) | unchanged, or post-processing of LinkML output | unchanged (already reads the workbook) |
| Divergence report against 1.1 or 2.0 | unchanged | reader adjusted | reader adjusted | unchanged |
| docs/ (rST definitions, examples) | unchanged | unchanged | unchanged; rST may need conversion for LinkML descriptions | unchanged |

D keeps every part and adds the artifact writers on the resolved model plus a small XMI reader. B and C cost a new back end, not a new model: about a third of the generator code changes (the UML-specific modules are 1,538 of 4,693 lines: names.py, build_universe.py, build_profiles.py, model.py, xmi.py, validate_xmi.py, check_uml.py, compare_xmi.py), the workbook and the decisions about content do not.

## Open questions and next steps

**Questions that decide the direction:**

1. Does the CDIF model have to be UML for anyone beyond the toolkit: the DDI-CDI community, UCMIS tool users, EA users among the CDIF authors? If yes, A (with D) or B. The verification has taken C out of the running either way.
2. Who edits the model? If the workbook stays the only authoring tool, the editing argument for EA (A) disappears and B loses little.
3. Answered by the verification: LinkML's generators do not produce CDIF's JSON-LD forms, so C would need CDIF's own generators.

**Proposed next steps:**

1. Where the artifacts come from is on the Decision Sheet as D86 (options: artifacts read from the XMI; from the resolved workbook with the XMI as an exchange output; from the resolved workbook with a round-trip test keeping the XMI normative). Recommended: the last, together with A.
2. If D86 is decided as recommended, prototype D on a Core slice (Dataset, Person, Organization, catalog record, one union, one rule): a JSON Schema writer on the resolved model, compared with the reference entry points, and the XMI reader with the round-trip test. A B prototype (a CDIF profile with a `.uml` writer, validated by the Eclipse UML2 Diagnostician) is needed only if B is still considered.
3. The B prototype needs Eclipse UML2 in the workspace: either `repo.maven.apache.org` allowed in the network settings, or the nine UML2 and EMF jars uploaded.
4. D85 (ordered properties) and the decisions from the author response (CDIF 2.0) are about content and go ahead in any direction.
