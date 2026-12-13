# Special solutions without the EA round trip: what a CDIF UML profile would change

Dec 10, 2026 · Joachim Wackerow

**Question.** The CDIF UML model was built without UML stereotypes and tagged values, so that it could make a safe round trip between Enterprise Architect and Eclipse modelling. As a result the model has several special solutions, and downstream tools need special handling for them. If the round-trip requirement is dropped and only Eclipse modelling is required, would a model with fewer special solutions be possible?

**Status.** This is the first answer to that question. It was the starting point for the comparison doc (`CDIF_model_UCMIS_EclipseUML_LinkML_comparison.md`). The LinkML features listed at the end were written from memory. A test run of LinkML 1.12.1 on a CDIF slice later found important limits: the comparison doc reports them in its section "Verification: LinkML 1.12.1 on a CDIF slice", and the test is in `experiments/linkml/`.

## Answer

Yes. Most of the special solutions exist because the model may use only UCMIS items: no stereotypes, no tagged values, no constraints, nothing Enterprise Architect loses on import. With Eclipse UML2 alone, a CDIF UML profile with stereotypes and typed tagged values can replace about half of them. The rest come from the gap between UML and RDF/JSON-LD and would stay with any approach.

## What a CDIF profile would replace

| Today (UCMIS only) | With a CDIF profile (Eclipse only) |
|---|---|
| PackageInformation data type: prefix, namespace, versions, profileRoot as a string of xmi:ids, repeatableValueForm | `Package::URI` for the namespace, plus a «vocabulary» / «cdifProfile» stereotype with typed tags. `profileRoot` becomes a reference to the classes, not a string. |
| KeyInformation and PropertyInformation (serialized key, vocabulary CURIE looked up by attribute name) | «rdfProperty» on the property with tags `iri` and `key`. No naming convention for the lookup. |
| `_uses_` dependencies and partly the catalogue classes `<Prefix>Properties` | Not needed for the vocabulary any more, because each property carries its IRI. The catalogue could stay only if shared definitions and the widest type are wanted. |
| LiteralInformation | `EnumerationLiteral.specification` (native UML, which UCMIS lacks) or a tag. |
| patterns package with PatternInformation; xsd lexical patterns | «pattern» stereotype on the PrimitiveType with a `regex` tag, or a Constraint on it. |
| RuleInformation: one-line rule text, `appliesTo` as a string, severity and kind inside the text | A UML Constraint owned by its class (the context is native, which answers D84 (3)). Its body stays in the CDIF grammar, with a «rule» stereotype for severity, kind and profile. |
| SelectionInformation: attributes typed by classes, CURIE lists as default values | A «selection» stereotype on the profile class, or on a dependency to the Universe class, with a tag `properties : Property[*]`. These are typed references that the tool can resolve and check, not strings. |
| rdfType, coType and dependsOn dependencies recognized by their names | Stereotyped dependencies, or an «rdfClass» tag `types`. Type-anchor classes such as `schema:Role` would no longer be needed. |
| Identity through an `id` attribute; value classes recognized by structure | An `identity {required, optional, forbidden}` tag. Value objects could go back to being DataTypes (D81 (6) made them classes only because of a UCMIS restriction). |
| The four UCMIS extensions (Dependency, redefinedProperty, Integer and Boolean defaults, Class defaults) | No longer an issue: all are plain UML. |
| D85 (list wrapper optional) | A `listForm` tag on the property, with no new data type. |

Sections 3, 5.1, 6 and 7.1 of the interface specification, and much of 7.4, would shrink to "read the stereotype". A Python generator would read tag values instead of decoding names and default values.

## What would stay

These come from RDF and JSON-LD rather than from UCMIS:

- Unions: UML has no union type. A «union» stereotype only replaces the package convention.
- Context classes (one RDF class, several shapes) and co-typing (several `@type`s).
- Profile semantics: narrowing by redefinition, composition through entry points, closed checks.
- The rule grammar. OCL would be native, but translating OCL to JSON Schema and SHACL is much harder than translating the current grammar.
- Embedding versus reference (aggregation is native anyway) and the plain-string lexical forms (D46 R2).

## What would be given up

- **Editing and reviewing in EA.** If the workbook stays the authoring tool, EA is needed only for viewing, and Papyrus can do that.
- **UCMIS conformance.** ucmism2m, ucmism2t and the UCMIS documentation pipeline can no longer process the model, and the alignment with DDI-CDI's way of modelling weakens.
- **Canonical XMI.** It is not natural with stereotypes. The generator would write native Eclipse `.uml` files plus a `.profile.uml`, and the profile must be maintained and versioned. Stereotype applications are easy to read from Python with lxml, or with pyecore/pyuml2.

## Does it need to be UML at all?

If the UML model no longer has to travel through UCMIS and EA, and the generators become Python, the question is whether the model needs to be UML at all. LinkML is designed for this kind of pipeline and has native equivalents for most of the list above:

- `class_uri` and `slot_uri` for the IRIs;
- `any_of` for unions;
- `pattern` for patterns;
- enums with `meaning`;
- `identifier` for identity;
- `inlined` for embedding;
- `list_elements_ordered` for ordered lists;
- `slot_usage` for per-profile narrowing;
- `rules` for conditional constraints;
- generators for JSON Schema, SHACL, Pydantic, JSON-LD contexts and documentation, with UML diagrams produced from the schema.

Its weak points for CDIF are the same as those of the current toolkit: closed entry points, profile composition and the more complex rules. That part would still have to be written separately.

*Later finding:* the test run showed further limits. LinkML's JSON Schema validates LinkML's own JSON form, not CDIF JSON-LD. It also merges classes that share a `class_uri`, and it does not enforce some rules. See the comparison doc.

## Three directions

1. UML with a CDIF profile, Eclipse only.
2. Keep UCMIS and accept the special solutions.
3. Generate from the workbook into LinkML, with UML only as a view.

The workbook and the decisions carry over in all three; what changes is the generator's back end. The comparison doc develops these directions and adds a fourth: generating the artifacts directly from the workbook, combined with keeping UCMIS (option D).
