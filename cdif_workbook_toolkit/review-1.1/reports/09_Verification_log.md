# Verification log: CDIF UML model reports and decision sheet

Nov 23, 2026 · @Joachim Wackerow

## Summary

**What was checked.** Every factual claim in the three artifacts:

- [Report 1: model vs IGs and JSON Schemas](https://claude.ai/artifact/7mYXmC4JmwyqXZkv9yP654)
- [Report 2: schema.org domains/ranges and inheritance](https://claude.ai/artifact/8aqrqP8Xja3wWQGv24HZYw)
- [Decision sheet](https://claude.ai/artifact/8LKiU8RAQyzgFmxt9us9tV) (28 rows)

The sources were the model XMI (re-parsed with a new, independent parser), the 7 implementation guides, the 7 JSON Schemas, the 7 SHACL files, the DDI-CDI 1.1b XMI, schema.org 30.1, the W3C OWL-Time and DQV specifications, the UML 2.5.1 rules on inheritance, a pydantic 2.13.5 test and the CDIF book.

**Outcome.** The structural findings held up: every model count re-derived exactly (see the last section). The corrections are in the details: 45 in Report 1, 22 in Report 2, and 13 rows of the decision sheet. Your decision and Status columns were empty and are untouched.

**Corrections that change the picture:**

1. **The schemas document a “union-type policy”** that both reports missed: a UML attribute typed `schema:Identifier`/`PropertyValue` or `schema:DefinedTerm` stands for “plain string or that object”. Several “string option missing” findings are therefore covered by convention, though the convention lives in the schemas, not in the model.
2. **`cdif:hasPrimaryKey` is in the DataDescription IG and schema**, typed `cdif:Key` (an ordered set of InstanceVariables). Report 1 had said it was in neither; the real mismatch is that the model points it at PrimaryKey.
3. **Keys and DDI-CDI.** In DDI-CDI 1.1b, keys are made of PrimaryKeyComponent/ForeignKeyComponent and have no positions; ComponentPosition orders the components of a DataStructure. So the schema's wrapper is not “DDI-CDI aligned”. Because both schemas and the DataDescription IG use the wrapper, **D02's recommendation changed from B to A**.
4. **D04 is resolved**: DDI-CDI has no ForeignKey → PrimaryKey `references` (its `references` links the key components), so the recommendation is plainly `cdif:references`.
5. **Model choices that follow the IGs** were reported as model bugs: `cdi:measures` → RepresentedVariable (the DataStructure IG's own entry), the capitalized `cdi:Statistic`, and ForeignKey on LongDataStructure. These are IG/schema disagreements.
6. **`additionalType` as DefinedTerm** is wrong only on CatalogRecord. On Dataset and Organization the IG says “string or DefinedTerm” and the schema also accepts it.
7. **InstanceVariable** in DataDescription does carry `takesSentinel`/`SubstantiveValuesFrom`, and `cdi:qualifies` is single in the schema too.
8. **pydantic** accepts two fields with the same alias silently (it doesn't reject them), and its discriminator needs the field name, not `@type`.
9. **Counts**: 57 schema.org properties on 107 class/property pairs (not 61 on 111), 5 domain outliers (not 6), 13 `csvw:` properties (not 12); “only `description` is typed the same everywhere” was wrong.
10. **Rendering**: three table cells had lost the `*` in multiplicities (`[1..*]` shown as `[1..]`). They are fixed.

## Report 1: corrections (model vs IGs and JSON Schemas)

| # | Where | Claim as it was | What was wrong | Fix and source |
| --- | --- | --- | --- | --- |
| 1 | Summary | “About 60” differences vs schemas, “about 20” vs IGs | Unbacked estimate | Replaced by the table counts: 21 IG mismatches (2.1), 29 class rows (3.2) |
| 2 | Summary | InstanceVariable lacks “all 10 schema.org PropertyValue properties” | 4 of the 10 are Thing properties | “the ten schema.org properties the schemas give a variable”, listed (schema.org 30.1) |
| 3 | Summary, 2.1 #19, 4.4 | `cdi:measures` → RepresentedVariable is a model bug | The DataStructure IG entry says RepresentedVariable; the IG's UnitType section, the schemas and DDI-CDI (`ConceptualVariable_measures_UnitType`) say UnitType | Reframed as an IG contradiction; new bullet in 2.2; 4.4 also asks to fix the IG (DS IG lines 510–513, 733) |
| 4 | Summary, 1.3, 2.4 | Provenance profile has “no IG or schema” | True only for the files provided | “among the files provided”; the CDIF book lists the Provenance profile as under development |
| 5 | Summary, 1.3 | Contributor is an “unused class” | It is the Core IG's `schema:Role` data type, and the Core schema allows Role for `contributor`; only the wiring is missing | “classes that no property points to”, with the Role note (Core IG §Contributor; Core schema) |
| 6 | 1.1 | Namespaces without package include **rdf** | No schema uses `rdf:` | Removed; added `geosparql:` attributes on SimpleFeature (schema grep) |
| 7 | 1.1 | “every profile types the root as `schema:Dataset`” | Codelist/ConceptScheme roots are ConceptSchemes; Core's `@type` is an enum of 12 types that must contain `schema:Dataset` | “every Dataset profile”, with the Core detail (Core schema) |
| 8 | 1.1 table | — | `rdfPrefix`/`rdfNamespace` duplicate `rdfNamespacePrefix`/`rdfNamespaceUri` | Added (XMI) |
| 9 | 1.2 | DataStructureComponent is “CDIF-invented” | It comes from DDI-CDI (concrete there); AbstractDataSet mirrors `cdi:PhysicalDataSet`, Agent is named after `cdi:Agent` | Origins corrected (DDI-CDI XMI; model comments) |
| 10 | 1.2 | CdifConceptOrTerm and DataStructureComponent have “no documentation of their role” | Both comments describe it in prose | “documented only in prose”, quoted (XMI) |
| 11 | 1.3 | Discovery “has no Dependency on InstanceVariable, although … uses PropertyValue” | Muddled | The only `variableMeasured` end targets a class Discovery doesn't depend on; Discovery types it PropertyValue/PVSpecification |
| 12 | 1.4 | Association prefixes: “37 of 134, with no rule” (example `Dataset_hasPrimaryKey` vs `DataDownload_cdif:hasPhysicalMapping`) | Every prefix differs from the owning class's package, exactly as for attributes; the example is consistent | “Half consistent”: the gap is foreign-namespace properties without prefix (XMI: 0 prefixes equal their own package) |
| 13 | 1.4 | “Ambiguous” example presented as real | No class has such a pair | Marked as possible, not present |
| 14 | 1.5 | `variableMeasured` “0..\* in Discovery, 1..\* in DataDescription” | DataDescription requires the property but doesn't set `minItems` | “optional in Discovery, required in DataDescription” |
| 15 | 1.6 | — | AbstractDataSet's “PROPOSED, not a confirmed addition” is another pipeline note | Added as example |
| 16 | 2.1 #2 | IG: distribution “repeatable” | The IG doesn't say repeatable | “the IG doesn't say repeatable; the schema makes it an array”; kind “union split” |
| 17 | 2.1 #14, 2.3 (Core) | CategoryStatistics `cdi:for` optionality vs IG | The IG states no cardinality; not an IG mismatch (it stays in 3.2) | Row replaced by a real one: `creator` is an ordered “List of” in the IG (`@list` in the schema), unordered in the model (Core IG line 527) |
| 18 | 2.1 #16 | `cdi:Statistic` capitalization is a model error | The DataDescription IG itself names it `cdi:Statistic`, “ordered list” | Name marked IG issue; type, cardinality and order remain (DD IG line 245) |
| 19 | 2.1 #19 | (`cdi:measures`, see #3) | — | Row now holds `cdif:hasPrimaryKey`: IG `cdif:Key` over InstanceVariables vs model PrimaryKey (DD IG line 67) |
| 20 | 2.1 #21 | — | DQV defines `dqv:value` as an owl:DatatypeProperty | Note added (W3C DQV) |
| 21 | 2.2 | “OWL-Time's interval-to-era relations” | OWL-Time has no `time:startedBy`; `intervalStartedBy` relates two proper intervals | Reworded (W3C OWL-Time) |
| 22 | 2.2 | Keys: model follows IG, “the schema still requires ComponentPosition” | Incomplete: both schemas and the DD IG (`cdif:Key`) use the wrapper; DDI-CDI uses neither | Expanded (schemas; DD IG; DDI-CDI XMI) |
| 23 | 2.2 | `cdi:references` vs `cdif:references` | — | Added: DDI-CDI's `isDefinedBy` targets RepresentedVariable only, and its `references` links ForeignKeyComponent → PrimaryKeyComponent |
| 24 | 2.2 | DimensionGroup | — | Added: DDI-CDI calls the link `uses_DimensionGroup` |
| 25 | 2.2 | — | Missing IG/schema disagreements | New bullets: `cdi:measures`; Long `has_ForeignKey` (IG yes, schema no); Dimensional IdentifierComponent (schema yes, IG no) |
| 26 | 2.3 | `schema:Collection` under Core | It comes from the Manifest IG (bundle marker) | Moved to the Manifest bullet (Manifest IG line 71) |
| 27 | 2.4 | Provenance “with … Contributor” | Contributor belongs to Core | Removed (XMI dependencies) |
| 28 | 2.4 | `cdif:hasPrimaryKey` is model-only | Defined in the DataDescription IG | Bullet deleted (DD IG line 67) |
| 29 | 3 Method | Property name = “middle segment” of the association name | The schemas use `role_Target` for most `cdi:`/`cdif:` properties | Rule stated; suffix-only differences not counted |
| 30 | 3.1 (2) | `cdi:has` is a union split; CdifConceptOrTerm is an unused target | `has_DataStructureComponent`/`_PrimaryKey`/`_ForeignKey` are three properties (DDI-CDI, schema); the split is in the subclasses. CdifConceptOrTerm is used 11 times | Corrected; added Contributor/AgentInRole `[1]`+`[1]` |
| 31 | 3.1 (3) | Literal-or-object alternatives “missing” | The schemas' union-type policy covers Identifier and DefinedTerm | Policy described, with what it doesn't cover |
| 32 | 3.1 (5) | `@id` required “e.g. ConceptScheme” | Only in the Codelist profile | “CatalogRecord in Core, ConceptScheme in Codelist” |
| 33 | 3.2 Dataset | “`cdif:hasPrimaryKey` is not in any schema” | It is in the DataDescription schema as `cdif:Key` | Corrected; `creator` as `@list` added |
| 34 | 3.2 InstanceVariable | `cdi:qualifies` single-valued is a mismatch; “the schema has no `takesSentinel`/`SubstantiveValuesFrom` on InstanceVariable” | `cdi:qualifies` is single in the schema too; DataDescription's `variableMeasured` items carry both (Substantive single) | Corrected (DD schema `variableMeasured` allOf) |
| 35 | 3.2 TabularTextDataSet | `csvw:` (12) | 13 | Fixed (Manifest schema) |
| 36 | 3.2 DataStructure family | `cdi:has` split; Long has no ForeignKey | See #30; Long FK is IG vs schema; schema also has Dimensional IdentifierComponent and a plain `cdi:DataStructure` variant; cell had lost its `*` | Rewritten (DS schema; DS IG) |
| 37 | 3.2 GeoShape | box/line required “within its oneOf branch”; “OCL xor” | The schema uses `anyOf` (point, box or line) | “anyOf”; “OCL: box or line” (Discovery schema) |
| 38 | 3.2 ConceptScheme | “definition required; version, notation present” | Profile-specific: Codelist requires identifier and dateModified; the ConceptScheme profile requires definition and lacks identifier; cell had lost its `*` | Split by profile (both schemas) |
| 39 | 3.2 Concept | — | `definition` is optional in both schemas; `notation` required in Codelist | Added |
| 40 | 3.3 | `schema:Role` “schema only”; Contributor “model only”; StructuredDataSet “model only” | All three exist on both sides in some form | Lists rewritten |
| 41 | 4.2 (4) | “Agent already works this way” | Agent is never used as a target (contradicted Report 2) | “exists but isn't used as a target yet” |
| 42 | 4.2 (5) | — | Existing union-type policy | Noted |
| 43 | 4.2 (8) | “GeoShape: exactly one of box, line, polygon” | No polygon in the schema; anyOf, not xor | “box or line”; added “license or conditionsOfAccess” (Core, Codelist) |
| 44 | 4.4 | `cdi:measures` → UnitType | — | Also fix the IG entry |
| 45 | 4.5 (1) | List of IG/schema disagreements | Incomplete | Added `cdif:Key`, `cdi:measures`, Long ForeignKey |

## Report 2: corrections (schema.org domains/ranges and inheritance)

| # | Where | Claim as it was | What was wrong | Fix and source |
| --- | --- | --- | --- | --- |
| 1 | Summary, Basis, order list (last section) | “61 schema.org property names in 111 places” | The count included four names that aren't schema.org properties: `hasPrimaryKey`, `statistics`, `conformsTo`, `query-input` | 57 properties on 107 class/property pairs (119 attributes and association ends); `conditionsOfAccess` added to the properties with 2 typings (sdo.jsonld 30.1; model re-parse) |
| 2 | Summary (Generation), new paragraph, pattern B effect, consistency paragraph | The model can't produce the schemas' “string or object” alternatives | Five schemas (all but Codelist and ConceptScheme) document a union-type policy: an attribute typed Identifier/PropertyValue or DefinedTerm means “plain string or that object”; a skos:Concept value must be an object or `@id` | Policy described once and noted where it applies; the claim now holds only beyond the policy (descriptions of the DefinedTerm and identifier definitions in the schemas) |
| 3 | Summary (Wrong namespace), inheritance item 3 and its table | Supertypes' `cdif:name` clashes with Organization's own `schema:name`; “all three cases lack `{redefines}`, so the subclass holds two members with the same name” | Organization has no `name` attribute: its `name` is an association with an unnamed end, so there is no UML clash, only the same property under the naming convention. UML excludes an inherited member only when it is redefined | Reworded to the attribute cases; Organization row explains `name` (model; UML 2.5.1 `Classifier::inherit()`, `members_distinguishable`) |
| 4 | Summary (Dropped hierarchies), inheritance list, diagram caption | Four dropped hierarchies: MediaObject → DataDownload, StructuredValue, Role, RepresentedVariable → InstanceVariable | DDI-CDI 1.1b has three more that the model drops: ValueDomain → Sentinel/SubstantiveValueDomain, Statistics → CategoryStatistics, InstanceVariable → DescriptorVariable | Added to the summary and as three bullets; the caption now says “5 examples”. The first version of the ValueDomain bullet also called `takesValuesFrom` and `isDescribedBy` copies; DDI-CDI declares those on each subclass, so it now names only `displayLabel` and `recommendedDataType` (DDI-CDI XMI) |
| 5 | Consistency paragraph | “Only `description` (8 declarations) is typed the same everywhere” | Also `additionalType` (3) and `alternateName`, `dateModified`, `roleName`, `target`, `unitText` (2 each); `creator` and `contributor` keep the Person + Organization pair with different multiplicities; `provider` is fully consistent | Rewritten (model re-parse) |
| 6 | Pattern A, “Where” | “creator, contributor (×3)” | `creator` occurs on 2 classes | “creator (×2), contributor (×3)” (model) |
| 7 | Pattern A, effect | Examples of the lost combined cardinality | Missed the case where both are required | Added: Contributor and AgentInRole are `[1]` + `[1]`, so they require a Person and an Organization (model) |
| 8 | Range table, `additionalType` | DefinedTerm is wrong on Dataset, CatalogRecord and Organization; “the schema uses an IRI (@id); the IG requires URI-shaped values” | Wrong only on CatalogRecord, and the IG/schema rule was misdescribed. On Dataset and Organization the IG says “string or DefinedTerm” and the Core schema also accepts `@id` and skos:Concept | CatalogRecord row: the IG wants strings that include `dcat:CatalogRecord`; the schema allows string or `@id` and requires the `@id` `dcat:CatalogRecord`. New row marks Dataset/Organization as a CDIF extension (Core IG; Core schema) |
| 9 | Domain outliers | 6 | 5: `contributor` on Contributor and AgentInRole, `target` on LinkRole, `relatedLink` on Dataset, `encodingFormat` on EntryPoint; `encodingFormat`'s domain is CreativeWork and MediaObject | Count and domain fixed (sdo.jsonld) |
| 10 | pydantic bullet; “Generated output” | Two fields with the same alias, “which pydantic rejects”; `Field(discriminator='@type')` | pydantic 2.13.5 accepts duplicate aliases silently (one input value fills both fields, and the JSON Schema shows one property). `discriminator='@type'` raises PydanticUserError: it takes the field name | Corrected to `discriminator='type_'`; co-typed nodes with several `@type` values need a custom validator (pydantic 2.13.5, tested) |
| 11 | RST bullet | “7 divergent definitions” of `identifier` | 7 declarations with 3 types, so some are identical | “7 separate definitions with 3 different types” (model) |
| 12 | Background | The schemas “compose profiles with allOf” | Profiles aren't composed; the schemas reuse `$defs` by `$ref` and add profile rules with `allOf` and `if`/`then` | Reworded (schemas) |
| 13 | Background | “No instance document ever carries an abstract type such as cdif:Agent” | Not checkable for all documents | “No schema or SHACL shape uses one, so no conforming document carries one” (schemas; SHACL) |
| 14 | Inventory table, origin | DataStructureComponent and DataStructure “DDI-CDI”; Agent and AbstractDataSet “CDIF” | Incomplete: both DDI-CDI classes are concrete there, and Agent and AbstractDataSet have DDI-CDI counterparts | “(concrete there)”, “(named after cdi:Agent)”, “(mirrors the abstract cdi:PhysicalDataSet)” (DDI-CDI XMI) |
| 15 | Inventory table, DataStructure | `has` → Component `[1..]`, ForeignKey `[0..]` | Markdown had turned the asterisks into italics | Multiplicities set in code, `[1..*]` and `[0..*]` (rendering) |
| 16 | Inventory table and diagram note, CdifConceptOrTerm | Target of “11 properties” | 11 association ends, 7 distinct properties | Fixed in both (model) |
| 17 | Inheritance item 4 (DataStructure); DataStructure suggestion | “four or five component properties and an unconstrained inherited one”; LongDataStructure inherits `has → ForeignKey`, “which its schema doesn't allow”; “restrict ForeignKey on LongDataStructure with `{redefines}` to `[0..0]`” | The count was one too high (the inherited end is one of the four or five). The DataStructure IG says LongDataStructure inherits `has_ForeignKey`; only the Long schema omits it, so this is an IG/schema disagreement | Count fixed; the restriction now depends on that decision, and the composition OCL is labelled as an example (DataStructure IG; Long schema) |
| 18 | `isDefinedBy` bullet; DataStructureComponent suggestion | `[1]` on Identifier/Dimension, `[0..1]` elsewhere | VariableDescriptorComponent's `isDefinedBy` is `[1]` too | Fixed (model) |
| 19 | Inheritance item 6 (mappings) | IG and schema evidence only | DDI-CDI also makes TextMapping a subclass of PhysicalMapping | Added (DDI-CDI XMI) |
| 20 | Inheritance item 7 (co-typing) | — | AbstractDataSet's comment already calls these co-types and marks the class PROPOSED | Added (model comment) |
| 21 | RepresentedVariable → InstanceVariable bullet | Only a multiplicity difference | `simpleUnitOfMeasure` is also in two namespaces: `cdi:` on RepresentedVariable, `cdif:` on InstanceVariable | Added (model) |
| 22 | DataStructureComponent suggestion | `cdi:semantic : CdifConceptOrTerm [0..*]` | The schemas allow CdifConceptOrTerm or a string (`cdifConceptOrTermOrString`) | Fixed (Core, DataDescription and DataStructure schemas) |

## Decision sheet: changes

Your decision and Status were empty or Open on all 28 rows, so nothing of yours was overwritten and no decided row needed a flag. 13 rows changed, only in columns C (Decision needed), D (Recommended), G (Options) and H (Why it matters). The other 15 rows are unchanged.

**Recommendation changes to look at first:**

- **D02**: B → **A**, keep the ComponentPosition wrapper.
- **D04**: still B, now on DDI-CDI grounds.
- **D17**: extended to a–g, with h conditional.
- **D20**: same recommendation; option C reworded to rely on the existing union-type policy.

| Row | Cells | What was wrong or missing | Change and source |
| --- | --- | --- | --- |
| D02 | D, G, H | Recommended B (follow the DataStructure IG, no wrapper) and described the wrapper as DDI-CDI-aligned. DDI-CDI 1.1b builds keys from PrimaryKeyComponent/ForeignKeyComponent without positions; its ComponentPosition orders a DataStructure's components. Both schemas and the DataDescription IG (`cdif:Key`) use the wrapper | Recommendation **A**; option C (the DDI-CDI pattern) added; why-text adds the `cdif:Key` vs PrimaryKey question (DDI-CDI XMI; both schemas; DataDescription IG) |
| D03 | H | Said “all six component classes”, but VariableDescriptorComponent uses a different property; said the type suffix exists only because of the association-name workaround, but the schemas themselves use `role_Target` names | Five component classes (VariableDescriptorComponent uses `isDefinedBy_DescriptorVariable`); DDI-CDI's `isDefinedBy` targets RepresentedVariable only; note on `role_Target` naming (model; DDI-CDI XMI; schemas) |
| D04 | D, H | Recommendation was conditional (“B unless DDI-CDI 1.1b has a ForeignKey.references with the same meaning”), and the check hadn't been done | Still B: DDI-CDI 1.1b has no ForeignKey → PrimaryKey `references` (its `references` links ForeignKeyComponent → PrimaryKeyComponent), so `cdi:references` would be an undefined IRI (DDI-CDI XMI) |
| D05 | H | Said OWL-Time doesn't define A's IRIs “for this purpose”; it doesn't define them at all | OWL-Time defines no `time:startedBy`/`time:finishedBy`; `intervalStartedBy`/`intervalFinishedBy` relate two proper intervals (W3C OWL-Time) |
| D06 | H | DDI-CDI name missing | DDI-CDI calls the link `DimensionalDataStructure_uses_DimensionGroup` (DDI-CDI XMI) |
| D07 | H | DDI-CDI evidence missing | DDI-CDI value domains take values only from an EnumerationDomain, which supports B (DDI-CDI XMI) |
| D08 | H | Profile status missing | The CDIF book lists the Provenance profile as under development (CDIF book) |
| D09 | H | Multiplicity case missing | Contributor and AgentInRole each require both a Person and an Organization; the Core schema's `contributor` already allows schema:Role (model; Core schema) |
| D13 | H | Called the 37 prefixed association names “inconsistent”; every prefix follows the package rule (Report 1 table, row 12) | 37 of 134 association names carry a prefix; the schemas use `role_Target` names for `cdi:`/`cdif:` properties and bare roles for schema.org ones (model; schemas) |
| D17 | D, G, H | Recommended “All five” of options a–e, which missed three DDI-CDI hierarchies | f (ValueDomain), g (Statistics → CategoryStatistics) and h (InstanceVariable → DescriptorVariable) added; recommendation “a–g; h only if descriptor variables should carry all InstanceVariable properties” (DDI-CDI XMI) |
| D20 | G, H | Option C read “pick one type (current)”, without the convention the schemas already document; the why-text said `oneOf` (the schemas use `anyOf`) | Option C reworded: keep single types and rely on the union-type policy (today Identifier and DefinedTerm only). A stays recommended because it puts the policy into the model (schemas) |
| D22 | H | Said “GeoShape box xor line” (the schema uses `anyOf`); “license or conditionsOfAccess” was missing | “GeoShape box or line” (anyOf, no polygon); “license or conditionsOfAccess (Core, Codelist)” added (Discovery, Core and Codelist schemas) |
| D24 | C, H | DefinedTerm for `additionalType` treated as a bug on all three classes | C lists `additionalType` on Dataset/Organization among the CDIF extensions; H limits the bug to CatalogRecord (Core IG; Core schema) |

## Primary-source checks

| Source | Checked | Result | Changed |
| --- | --- | --- | --- |
| DDI-CDI 1.1b XMI | Keys | PrimaryKey and ForeignKey are composed of PrimaryKeyComponent/ForeignKeyComponent, each `correspondsTo` a DataStructureComponent; ForeignKeyComponent `references` PrimaryKeyComponent; no positions. ComponentPosition orders a DataStructure's components | R1 2.2; D02, D04 |
| DDI-CDI 1.1b XMI | Component and variable links | `DataStructureComponent_isDefinedBy_RepresentedVariable` (RepresentedVariable only); `ConceptualVariable_measures_UnitType`; `DimensionalDataStructure_uses_DimensionGroup`; value domains take values only from EnumerationDomain | R1 2.1, 2.2, 4.4; D03, D06, D07 |
| DDI-CDI 1.1b XMI | Hierarchies | TextMapping ⊂ PhysicalMapping; Sentinel/SubstantiveValueDomain ⊂ ValueDomain (ValueDomain holds `displayLabel` and `recommendedDataType`; `takesValuesFrom` and `isDescribedBy` are per subclass); CategoryStatistics ⊂ Statistics; DescriptorVariable ⊂ InstanceVariable; DescriptorValueDomain ⊂ SubstantiveValueDomain. DataStructure and DataStructureComponent are concrete, PhysicalDataSet abstract | R1 1.2; R2 inheritance, inventory; D17 |
| UML 2.5.1 | Inherited same-named members; XMI defaults | `Classifier::inherit()` excludes only redefined members, so `members_distinguishable` forbids a redeclared same-named attribute. Canonical XMI omits defaults (no `lowerValue` = 1; a `lowerValue` without a value = 0), which the new parser applies | R2 inheritance item 3 |
| W3C OWL-Time | Interval relations | No `time:startedBy`/`time:finishedBy`; `intervalStartedBy`/`intervalFinishedBy` relate two proper intervals; `hasBeginning`/`hasEnd` range time:Instant | R1 2.2; D05 |
| W3C DQV | `dqv:value`, `dqv:isMeasurementOf` | `dqv:value` is an owl:DatatypeProperty; `isMeasurementOf` ranges over dqv:Metric | R1 2.1 #21 |
| schema.org 30.1 (`sdo.jsonld`) | Properties, domains, ranges | 57 properties on 107 class/property pairs; `hasPrimaryKey`, `statistics`, `conformsTo` and `query-input` aren't schema.org properties; 5 domain outliers; `encodingFormat` domain CreativeWork and MediaObject; `contentType` and `encodingType` on EntryPoint | R2 summary, basis, outliers |
| CDIF book | Profile status | Provenance listed as under development | R1 summary, 1.3, 2.4; D08 |
| pydantic 2.13.5 | Duplicate aliases; discriminator | Duplicate aliases accepted silently; `discriminator` must name the field, and `'@type'` raises PydanticUserError | R2 pydantic, generated output |
| JSON Schemas, IGs, SHACL | Each contested passage re-read | Union-type policy in five schemas; `cdif:hasPrimaryKey` typed `cdif:Key`; `creator` as `@list`; GeoShape `anyOf`; license or conditionsOfAccess in Core and Codelist | Most rows above |

## Method and claims that held up

**Method**

- A new, independent XMI parser re-read the model (classes, attributes, multiplicities, associations, dependencies, generalizations, comments). It matched the parse behind the reports with 0 differences.
- Every claim was re-derived by script or re-read at the source: schemas with `$ref` resolution, IGs by line, DDI-CDI from its XMI, schema.org from `sdo.jsonld`, OWL-Time, DQV and UML from the specifications, and pydantic by running it.
- Errors were fixed in place, with revision and hash guards, leaving correct text as it was. Afterwards both reports were diffed against their pre-pass versions (68 changed blocks in Report 1, 41 in Report 2, plus the diagram caption and note; all are covered by the tables above) and re-read for stale phrases and Markdown damage.

**Held up (re-derived exactly)**

- 75 classifiers in 11 packages: CDIF 33, Schema 18, DDICDI 10, XSD 4, Common 2, SKOS 2, Time 2, and DCAT, DQV, SF and SPDX 1 each.
- 118 Dependencies, 4 with `@selected-attributes`; 134 associations, 37 names with a prefix, all ends unnamed.
- 22 generalizations in 8 hierarchies, single inheritance only; no `ownedRule`, `{redefines}`, `{subsets}`, aggregation, `isOrdered` or stereotypes.
- Empty comments on InstanceVariable, LabeledLink, Action and SimpleFeature; PackageInformation complete for 9 of 11 packages.
- 22 schema.org properties of Dataset and 7 of CatalogRecord without prefix; 25 range outliers; the typings table (`name` 3, `identifier` 3, and so on).
- The structure of both reports: the union patterns, the inheritance findings and the improvement suggestions, with the changes logged above.
- 15 of the 28 decision rows.
