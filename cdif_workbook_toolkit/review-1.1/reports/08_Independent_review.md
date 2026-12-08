# Independent review: CDIF UML model reports and decision sheet

Nov 23, 2026 · @Joachim Wackerow

## Summary

The reports' facts about the model hold, but their reading of the sources and several recommendations need work. The two reviewers raised 44 findings (8 high, 21 medium, 15 low) and named 12 gaps. I confirmed 40 findings and partly confirmed one; the other three are judgement calls whose facts hold.

**What holds.** Every count, multiplicity and name in both reports reproduced exactly. So did the DDI-CDI, OWL-Time and DQV facts, the UML distinguishable-members diagnosis and the pydantic alias behaviour.

**What to act on first:**

1. **Namespaces.** The model records `https://schema.org/` where CDIF fixes `http://schema.org/`, and a `cdif:` IRI the SHACL doesn't use. CDIF's short `cdi:` properties aren't DDI-CDI IRIs at all. Both would break every generated artifact (A1, MA1).
2. **IG vs schema.** Many “model misplacements” are IG/schema conflicts, and Report 1's list for D01 misses twelve. The IGs already make schema + SHACL the 1.1 conformance criterion (A2, A5, MA3).
3. **Generalization.** DataStructure and DataStructureComponent are concrete in the schema, the SHACL and DDI-CDI, so the «union»/«mixin» proposal behind D16 doesn't hold as worded (B1, B3).
4. **TabularTextDataSet.** The DataDescription schema has its own version with DDI-CDI names, which conflicts with the Manifest's CSVW version (A4).
5. **Co-typing.** It has two hosts, and CatalogRecord isn't co-typed, which turns D18 toward option A (B6, B15).

**Decision sheet.** Six rows need rework (D01, D02, D12, D16, D17, D18), three need reframing (D07, D11, D19), and 19 hold with refinements. The reviewers propose five new rows.

**My own errors.** Six findings hit wording I added in the verification pass: A6, the DataDescription IG sentence in D02, A15, B1, B9 and B19.

## How the review was run

Two fresh reviewers ran in parallel at maximum effort. Neither had seen this conversation, my scripts or my working data, so each had to derive every check itself.

- **Reviewer A:** Report 1 and the 20 sheet rows that rest on it or on tooling (D01–D08, D10–D13, D19, D20, D22, D23, D25–D28).
- **Reviewer B:** Report 2 and its 9 rows (D09, D14–D18, D20, D21, D24). D20 draws on both reports, so it got two opinions.

**Inputs.** The current reports and sheet, and the primary sources: the model XMI, the 7 implementation guides, the 7 JSON Schemas, the 7 SHACL files, the DDI-CDI 1.1b XMI and schema.org. Specifications not on disk, such as UML 2.5.1, OWL-Time and DQV, they looked up on the web. They didn't get the verification log, so what was already corrected couldn't steer them.

**Their task.** Verify every factual claim against the sources, judge the analysis and the recommendations, and name important issues the reports missed. Each finding is typed as error, imprecise or judgement, with a severity and evidence.

**My part.** A reviewer can be wrong too, so I checked each finding against the cited source and marked it confirmed, partly confirmed or disputed. Judgement calls stay open for you.

## Report 1 findings

Reviewer A found every count, multiplicity and name in Report 1 correct, as well as its DDI-CDI, OWL-Time and DQV facts. The weak spot is the three-way comparison of IGs, schemas and DDI-CDI that D01 and the content rows rest on. I confirmed 17 of the 18 findings and partly confirmed one. Three of the errors came from my own verification pass: A6, the IG wording in A7, and A15.

| ID | Where | Finding | Sev. | My assessment |
| --- | --- | --- | --- | --- |
| A1 | §1.1, §4.1, §4.3 | Two package namespaces are wrong. Schema records `https://schema.org/`, but the Core IG and Core schema fix `http://schema.org/`. CDIF records `https://cdif.codata.org/ns/`, but the SHACL binds `cdif:` to `https://w3id.org/cdif/`. Report 1 calls PackageInformation “9 of 11 complete”, and its own frame example uses the https IRI. | high | Confirmed (model l.10859 and l.7317; Core IG l.341; Core schema `@context` const). No schema or IG binds `cdif:` at all; the SHACL is the only binding. |
| A2 | §1.1, §4.5, D11 | Class IRIs are an IG/schema conflict, not model misplacement. The DataStructure IG types the six components, the keys and RepresentedVariable as `cdif:`, the schemas as `cdi:`; the value domains are the reverse; the DataDescription IG uses both for InstanceVariable. D11-A quietly takes the schema side. Only UnitType, DescriptorVariable and DescriptorValueDomain are plain model errors. | high | Confirmed (DS IG l.202–449 and l.737–875; DD IG l.53–147). The model's own value-domain comments say `cdif:`. |
| A3 | §4.5, §3.2, D07 | `takesValuesFrom` → ConceptScheme is a model bug, not an IG/schema disagreement. Both IGs, both schemas, DDI-CDI and the association's own comment say EnumerationDomain only. | high | Confirmed. D07's outcome (B) stands, but it becomes a bug fix. |
| A4 | Summary, §2.4, §3.2, §3.3 | The DataDescription schema also defines TabularTextDataSet, with 20 `cdi:` properties that use the DDI-CDI names and enumerations (the model's local names), and StructuredDataSet with `cdif:encoding`, as in the model. Both sit in `if`/`then` branches the comparison missed. The Manifest uses `csvw:` names and other enumeration values. | high | Confirmed (`#/properties/schema:distribution/items/allOf/0–2/then`; the DataDownload branch adds `cdi:characterSet` and `cdi:fingerprint`). “Retype; add a csvw package” becomes a schema-vs-schema decision. |
| A5 | Summary, §4.5, D01 | The released IGs already make the JSON Schema plus SHACL the conformance criterion, say both are generated from metadataBuildingBlocks, and link to upstream “CDIF profile UML models”. D01 doesn't mention this. | high | Facts confirmed (DS IG l.11, 76, 1042; Manifest IG l.19, 111; DD IG l.55, 414). Splitting D01 is a judgement call (see Decision sheet). |
| A6 | §3 Method; D03, D13 | “The schemas use role\_Target for most cdi:/cdif: properties” is wrong. Only 11 of 108 keys carry a target suffix, where an association is split by target; association-derived keys are mostly bare (`cdi:measures`, `cdif:references`). | medium | Confirmed: 11 of 108, and 32 bare keys match model association roles. The sentence came from my verification pass. |
| A7 | D02 | Option A reuses `cdi:ComponentPosition` and `cdi:indexes` with a domain and range DDI-CDI doesn't give them, the very test D04 applies. The DataDescription IG mentions only `cdi:value` positions, not the wrapper; the model's key association isn't ordered; the schema's PK wrapper requires `cdi:indexes` and `cdi:value`, the FK wrapper only `@type`. | medium | Facts confirmed (DD IG l.69; no `isOrdered` in the model; DS schema `$defs/PrimaryKey`, `$defs/ForeignKey`). The IG wording in D02 is mine. The recommendation is a judgement call. |
| A8 | §3.2 CatalogRecord, §4.2 item 1 | «rdfTypes» `schema:Dataset, dcat:CatalogRecord` would emit a second `@type`, but the Core schema requires `dcat:CatalogRecord` as an `additionalType` value. “Also prov:\*” is in no schema. The IG examples disagree too (CreativeWork vs Dataset). | medium | Confirmed (Core schema `schema:subjectOf`; DD IG l.47, DS IG l.67, Manifest IG l.12). |
| A9 | §2.1 table, §4.4 | The table misses departures of the same kind: the string or reference options of `conditionsOfAccess`, `license`, `publishingPrinciples` and `prov:wasDerivedFrom`; Contributor `[1]` + `[1]` where the IG says one of; `encodingFormat` typed Identifier where the IG says string; `cdi:function` and `has_CategoryStatistics`, arrays in the IG and `[0..1]` in the model. §4.4 misses these bugs and the three required `isStructuredBy` ends. | medium | Confirmed (Core IG l.397–567, 609–613, 911–914; DD IG l.113, 259). |
| A10 | §1.6, §4.2 item 8, D22 | `:choiceConstraints:` field lists exist in 8 classes, not 2, in a regular form a script can convert. D22's rule list misses DefinedTerm, PropertyValue, Person and Organization. | medium | Confirmed (8 occurrences in the model). |
| A11 | §3.2 DataStructure, §4.2 item 8 | Nothing requires “at least one identifier/measure component”. The Long schema requires exactly one Identifier, VariableDescriptor and VariableValue component; the IG asks only for one or more of the allowed kinds. The schema makes ForeignKey `cdif:references` optional, while IG and model require it. | medium | Confirmed (DS schema `#/then/anyOf/2`; DS IG l.138–183, 437). |
| A12 | §3.2 WebAPI, Action, EntryPoint | The Core schema has two EntryPoint shapes: an Action target with required `urlTemplate` and no `url`, and a relatedLink target with `url`, `name` and `encodingFormat`. The IG/schema conflicts on EntryPoint and on `termsOfService` (IG: required, repeatable) aren't listed. | medium | Confirmed (Core schema `schema:target` in both places; Core IG l.856, 1006ff). |
| A13 | §1.5 | The Person and Organization selection `alternateName, description, sameAs` excludes `name`, `identifier`, `affiliation` and `contactPoint`, all of which the Core IG lists. That is a contradiction, not just an open question. | low | Confirmed. |
| A14 | §2.1 row 13 | The IG co-types variables with PropertyValue only “if composed with the Discovery profile”; the schema requires both types. | low | Confirmed (DD IG l.77). |
| A15 | §1.4 | “No class has such a pair today” ignores Person and Organization, which get `cdif:identifier` and `cdif:name` from Agent beside their own `schema:` properties. | low | Partly confirmed: true for declared names, but the case exists through inheritance, with identical UML names. My verification-pass wording; it should point to that case. |
| A16 | Summary, §1.3, §3.2 | StructuredDataSet and TabularTextDataSet aren't unreferenced: `coTypedAs` targets their abstract supertype. RepresentedVariable `hasIntendedDataType` also allows a string; the ConceptScheme IG contradicts itself on required properties; Concept `definition` is required in the IG and the model but optional in the schemas. | low | Confirmed. |
| A17 | Summary | The leakage example says a generated Core schema would also contain “the provenance properties”, but `prov:wasGeneratedBy` and `prov:wasDerivedFrom` are Core properties. | medium | Confirmed (Core IG l.557–567; Core schema). D08's “prov:wasGeneratedBy handling” is a Core matter too. |
| A18 | §1.5, §3.2, §4.2, D12 | Report 1 contradicts itself and the sheet. §1.5 selects by “`{subsets}`/omission” (not possible in UML), §4.2 item 6 by «profileUses», D12 by neither. The DataDownload row targets the abstract DataStructure, while §4.2 item 4 adds a «union» DataStructureVariant. The embedding (D19), same-name pair (A15) and CatalogRecord (A8) contradictions come on top. | medium | Confirmed (Report 1 l.104, 211, 248, 250). |

## Report 2 findings

Reviewer B reproduced all of Report 2's counts (57 properties, 107 pairs, 119 declarations, the typing table, 25 range and 5 domain outliers, the inheritance inventory). B also confirmed the distinguishable-members diagnosis and the DDI-CDI facts behind D17 d, f, g and h. The weak part is the step from these facts to the recommendations, above all the «union»/«mixin» proposal. I confirmed 23 findings; the other three (B3, B12, B25) are judgement calls whose factual parts hold. Three of the errors came from my verification pass: B1, B9 and B19.

| ID | Where | Finding | Sev. | My assessment |
| --- | --- | --- | --- | --- |
| B1 | §2 Background, §3.3 | “No schema or SHACL shape uses an abstract type” is false for two classes. The DataStructure schema accepts plain `cdi:DataStructure` and the SHACL targets it; `cdi:qualifies` accepts `cdi:DataStructureComponent`. Both are concrete in DDI-CDI, where DataStructure even specializes DataStructureComponent; only the IG and the model call them abstract. A DataStructure «union» would reject documents the published schema accepts. | high | Confirmed (DS schema `/if` and `/then/anyOf/0`; SHACL l.473; DS IG l.96, 191; DDI-CDI XMI). The sentence is my verification-pass wording. |
| B2 | §2.2(6), §3.4, diagram, D17 e | LocatorMapping also extends PhysicalMapping in the IG, the schema and DDI-CDI, and lacks the same 12 properties. The natural fix is a concrete PhysicalMapping with two subclasses and no AbstractMapping; the report keeps AbstractMapping as a «union». | high | Confirmed (DD IG l.390; `$defs/CdifPhysicalMapping` accepts all three types; DDI-CDI). |
| B3 | Summary, §3.3, D16 | The «union»/«mixin» scheme contradicts §3.4, which keeps attributes on DataStructure and pulls them up into DataStructureComponent, both called unions. It doesn't fit concrete parents that are used as ranges (RepresentedVariable, InstanceVariable, Statistics, PhysicalMapping, MediaObject), and leaves no place for D12's profile subclasses. “No counterpart in the data” overstates: the schemas extend PhysicalMapping by `allOf` + `$ref`. B proposes keeping UML semantics with fixed flattening rules. | high | Contradictions and facts confirmed; the alternative is a judgement call (D16 below). |
| B4 | §1.2 domain outliers | `encodingFormat` on EntryPoint shouldn't become `contentType`: the Core IG and the relatedLink target in the Core schema use it; only the Action target uses `contentType`. | medium | Confirmed (Core IG l.1006–1021; Core schema). Mark it a domain extension and retype it to String. |
| B5 | §1.2 range table | “Use URL” for Dataset `sameAs` drops a branch: the IG and the Core schema allow string, `@id` or PropertyValue. | medium | Confirmed (Core IG l.488; Core schema `schema:sameAs`). It's a CDIF range extension. |
| B6 | Inheritance item 7 | The Manifest co-types bundle parts (`schema:hasPart`, typed MediaObject and never DataDownload), not distributions. The DataDownload + TabularTextDataSet co-typing is in the DataDescription schema, as an unenforced SHOULD. | medium | Confirmed (Manifest `hasPart/items/allOf/0/properties/@type`). Reviewer A found the same (MA5). |
| B7 | §2.1, §3.3 | SimpleFeature isn't an alternative of `schema:geo`; it's the range of another property, `geosparql:hasGeometry`. AbstractGeometry, GeoCoordinates and GeoShape are DataTypes, SimpleFeature is a Class, and UML doesn't let a Class specialize a DataType. | medium | Confirmed (Discovery schema `spatialCoverage`; model metaclasses). |
| B8 | §2.2(8), Summary, §3.3, D17 b | No schema.org property has StructuredValue in its domain, so a StructuredValue «mixin» would share nothing. The Identifier/AdditionalProperty drift is a duplicate-class problem (D09). | medium | Confirmed (`sdo.jsonld`: none). D17 b should go. |
| B9 | §1.3, §3.2 | A `Literal` discriminator can't work, because 158 of 162 `@type` definitions are arrays and pydantic rejects `["schema:Organization"]` against `Literal` tags. A callable `Discriminator` over the array works and needs no custom validator. | medium | Confirmed with my own test on pydantic 2.13.5 (`union_tag_invalid`; the callable variant validates). The recipe is my verification-pass wording. |
| B10 | §3.4, diagram, D09 | `schema:AgentInRole` isn't a schema.org term; the merged class must carry `schema:Role`, as the IG and the Core schema require. Identifier is a DataType and AdditionalProperty a Class, so their merge needs a DataType-or-Class decision. | medium | Confirmed (`sdo.jsonld`; Core IG l.901; model metaclasses). |
| B11 | §3.4 | Redefining `isDefinedBy` to DescriptorVariable is valid UML only if DescriptorVariable conforms to the pulled-up type: with D17 d and h, or with DescriptorVariable in D03's union. | medium | Confirmed (UML 2.5.1 `Property::isConsistentWith`; DescriptorVariable has no generalization in the model). |
| B12 | §2.2(4), §3.4 | The Long schema needs exact counts, which the report's `exists` OCL can't say. Non-serialized `{subsets has}` ends with exact multiplicities map directly to `minContains`/`maxContains` and SHACL qualified shapes. `{redefines has}` was never possible for three or four ends. | medium | Facts confirmed (DS schema `#/then/anyOf/2`). `{subsets}` is a sound alternative to OCL here. |
| B13 | §3.1, D15 B | Interface realization doesn't make the interface's attributes members of the realizing class, and DataTypes can't realize interfaces at all. | medium | Confirmed (UML 2.5.1: realization isn't generalization; `implementingClassifier` is a BehavioredClassifier). D15 option B should go. |
| B14 | §1.1 pattern E, §3.4, D21 | ObjectReference also stands in for embedded objects of missing classes: `cdi:externalDefinition` (cdif:Reference), `statistic` (Statistic), `prov:wasGeneratedBy` (prov:Activity). `sh:class` on an IRI reference fails when the target isn't typed in the data graph. | medium | Confirmed (model comment: “@id, OR a structured PropertyValue”; schemas). |
| B15 | D18 | CatalogRecord isn't co-typed: `dcat:CatalogRecord` goes in `additionalType`, not in `@type`. | medium | Confirmed; same as A8. |
| B16 | Summary, §1.2 | “Mostly legitimate CDIF extensions” contradicts the report's own table: 12 extensions, 13 bugs. | low | Confirmed by counting the table. |
| B17 | §1.2 | `schema:target` on LinkRole isn't the Role pattern (the role would repeat `relatedLink`); it's a domain extension. | low | Confirmed (`target` has domain Action only). |
| B18 | §1.2 | The domain check skipped skos:ConceptScheme, which carries `creator`, `dateModified`, `license` and `conditionsOfAccess` outside their schema.org domains. | low | Confirmed. |
| B19 | §1.1 | The model does record the union-type policy, in the comment of `schema.Identifier` (not for DefinedTerm). | low | Confirmed. My verification-pass wording said it doesn't. |
| B20 | §1.2 license row | The Codelist schema allows only string or `@id`, so “LabeledLink, as on Dataset” is wrong. | low | Confirmed. |
| B21 | §2.2(3) and (4) | `{redefines}` can't fix the Person clash, because Identifier doesn't conform to String; the supertype attribute has to go. | low | Confirmed (UML type conformance). |
| B22 | §2.2(3), §3.4 | WebAPI has no name, description or identifier in CDIF; the “schema.org mixin” fix would add them. | low | Confirmed (Core schema WebAPI branch). |
| B23 | §1.1 pattern D, Summary | “11 cdi:/cdif: properties” should read 11 ends, 7 properties. CdifConceptOrTerm lacks the schemas' `@id` and string alternatives, and “none of these patterns” contradicts pattern D. | low | Confirmed. |
| B24 | §1.3, §2.3 | Pattern A is worse than stated: two SHACL shapes on one path with `sh:class` exclude each other (no valid data for `[1]` + `[1]`), and in JSON Schema the two ends collide on one key. | low | Confirmed. |
| B25 | §3.2, D20 | The proposed union types are narrower than the schemas' shapes: `cdifConceptOrTermOrString` already types `keywords`, `additionalType`, `roleName` and `linkRelationship`. One stereotype name shouldn't cover both union forms. | low | Facts confirmed; the naming is a judgement call. |
| B26 | §2.1 diagram | AbstractDataSet is DDI-CDI's abstract PhysicalDataSet, renamed; the StructuredValue box contradicts B8; the PhysicalMapping box omits LocatorMapping. | low | Confirmed. |

## Decision sheet

Six recommendations need rework before you decide (D01, D02, D12, D16, D17, D18), three need reframing (D07, D11, D19), and 19 hold with refinements. The reviewers also propose five new rows. All 28 rows are still Open, and nothing on the sheet has been changed by this review.

**Rows to look at first**

| Row | Recommended now | Reviewer view | My take |
| --- | --- | --- | --- |
| D01 | D: the model becomes normative | A: split it. D01a, 1.1 content: schema + SHACL win by default, as the released IGs declare; settle exceptions item by item. D01b, later: the model as single source, with a plan for metadataBuildingBlocks. | Agree with the split. The IGs' conformance statement must be on the row; D01b is your call. |
| D02 | A: keep the `cdi:ComponentPosition` wrapper | A: prefer C (DDI-CDI key components) for DataStructure, or A with the wrapper in `cdif:`. A fails the test D04 applies: DDI-CDI's ComponentPosition indexes the components of a DataStructure, not key members. | The argument holds, but it depends on new row 1: CDIF's `cdi:` short names aren't DDI-CDI IRIs either way. For 1.1 content the published wrapper stays; for the model, C is the cleaner alignment. |
| D07 | B: EnumerationDomain only | A: agree, but it's a bug fix, not a decision (A3). | Agree; move it to the bug list. |
| D11 | A: package = namespace of the class IRI | A: only with D10-A. A package gives the namespace, not the local name: Identifier and AdditionalProperty are `schema:PropertyValue`, Contributor and AgentInRole `schema:Role`, LabeledLink `schema:CreativeWork`. Settle the class-IRI conflicts (A2) first. | Agree. |
| D12 | B: profile subclasses with `{redefines}`; composition by multiple specialization | A: a hybrid, with subclasses where range or cardinality is narrowed plus «profileUses» dependencies for selection. `{subsets}` can't remove properties. Profiles also have alternative roots and disallowed properties (MA4). | Agree. Report 1 §4.2 item 6 already describes this hybrid; the sheet text lost the selection part. |
| D16 | A: «union» or «mixin» on every generalization | B: keep UML semantics and flatten by fixed rules: copy inherited features down; an end typed by a classifier with descendants generates `anyOf` over its concrete members; `@type` only for classes with an RDF IRI; never `rdfs:subClassOf`. Decide DataStructure's instantiability first (new row 2). | Agree with B. A is contradicted by Report 2's own fixes and by concrete supertypes, and B's rule also covers D12's profile classes and D09's restriction. |
| D17 | a–g; h only if needed | B: drop b (StructuredValue shares nothing); e must include LocatorMapping; c must target `schema:Role`, and a Role parent would copy `roleName` into LinkRole; a: MediaObject is instantiated by the Manifest; h is needed if the §3.4 type redefinition stays. | Agree. Under B's D16 rule these become ordinary generalizations. |
| D18 | B: a class specializing both, “consistent with D12” | B, with A's MA5: co-typing has two hosts (DataDownload in DataDescription, MediaObject parts in the Manifest), and CatalogRecord isn't co-typed. Prefer A, a «coType» dependency or tag, plus a class-level types tag for constant co-typing and a fixed `additionalType` for CatalogRecord. | Agree with A. B needs at least four combination classes and doesn't cover Manifest parts. |
| D19 | B: tagged value `embedding` | A: agree with the sheet, but Report 1 §4.2 item 3 and §4.3 still recommend aggregation kinds plus «embedOrRef». | Align Report 1 with the sheet. |

**Rows that hold, with refinements**

| Row | Refinement |
| --- | --- |
| D03 | Drop the role\_Target sentence (A6). |
| D04 | A better reason: the IGs' own cdi/cdif namespace policy puts CDIF-modified properties in `cdif:` (DD IG l.384). See also new row 1. |
| D05 | Use `intervalEquals` when the dataset covers exactly one era; `time:hasTRS` takes an IRI (range `time:TRS`). |
| D06 | Excluding DimensionGroup from generation drops `has_DimensionGroup` from a regenerated IG. DDI-CDI's `DimensionGroup_has_DimensionComponent` is `[1..*]`, the model's `[0..*]`. |
| D08 | `prov:wasGeneratedBy` and `prov:wasDerivedFrom` are already Core properties. |
| D09 | One class with the IRI `schema:Role` (“AgentInRole” isn't a schema.org term); decide whether the merged PropertyValue is a DataType or a Class. |
| D10 | Store an explicit `iri` plus a separate `jsonKey`, because for `cdi:` terms the two differ (new row 1); fix the namespace values (new row 3). |
| D13 | Drop the role\_Target sentence (A6). For DDI-CDI-derived associations the name is the basis of the DDI-CDI IRI, so keep it or move it into the `iri` tag. |
| D14 | pydantic needs a callable `Discriminator` over the `@type` array (B9); unions by generalization work only within one metaclass (MB6). |
| D15 | Couple it with D10, so the catalogue entry holds the IRI; define how catalogue range, class use and profile narrowing stack; drop option B (B13). |
| D20 | Both reviewers agree. Derive the union set from the schemas' shapes (`cdifConceptOrTermOrString`; string, `@id` or LabeledLink) and give it a stereotype name distinct from the class «union». |
| D21 | Add the missing classes for embedded uses (cdif:Reference, Statistic, prov:Activity); route “either” ends through D19; generate `sh:nodeKind sh:IRI` for references. |
| D22 | Complete the rule list from the 8 field lists (A10); keep OCL to a small pattern library; profile-specific rules need D12 first; Long needs exact counts (B12). |
| D23 | Choose the value source first: DDI-CDI enumerations (DataDescription) or CSVW (Manifest), see new row 4. |
| D24 | Extend the list: `sameAs` on Dataset, `target` on LinkRole, `encodingFormat` on EntryPoint, and the schema.org properties on skos:ConceptScheme; mark domain extensions too. |
| D25 | Narrow per profile: Codelist allows only a plain string. |
| D26 | No change. |
| D27 | Script the bulk edits, but author the UML Profile in Papyrus or as an EA MDG and validate each revision with Eclipse UML2; script-written stereotype applications are fragile in round trips. |
| D28 | Add UML2 metamodel validation and a Papyrus/EA re-import test; the diff baseline needs D01. |

**New rows the reviewers propose**

1. **Namespace strategy for `cdi:` property IRIs (MA1).** DDI-CDI names its RDF properties `cdi:DataStructure_has_DataStructureComponent` or `cdi:Class-attribute`; CDIF's `cdi:has_DataStructureComponent` or `cdi:semantic` aren't DDI-CDI IRIs. Options: map each short term to the DDI-CDI IRI in the context, or move CDIF's short terms to `cdif:`. This is the open question from your earlier JSON-LD namespace discussion.
2. **Is `cdi:DataStructure` (and `cdi:DataStructureComponent`) instantiable? (MB1)** The IG and the model say abstract; the schema, the SHACL and DDI-CDI say concrete. Decide before D16.
3. **The `cdif:` namespace IRI (A1).** The model has `https://cdif.codata.org/ns/`, the SHACL `https://w3id.org/cdif/`. The `https://schema.org/` value is a plain bug.
4. **Which TabularTextDataSet (A4)?** DataDescription (`cdi:`, DDI-CDI names and enumerations) or Manifest (`csvw:`).
5. **EntryPoint (A12, MB3).** Two classes, or one class narrowed per use (Action target vs link target).

As worded, D09, D12, D16, D18 and the D28 lint contradict each other on what generalization means (MB5); B's D16 rule resolves that.

## Issues the reports missed

The reviewers named 12 gaps; three were found by both, independently. The two that would break every generated artifact are the namespace IRIs (A1/MB7) and the `cdi:` property IRIs (MA1).

| ID | Issue | Why it matters | My assessment |
| --- | --- | --- | --- |
| MA1 | CDIF's `cdi:` property IRIs aren't DDI-CDI terms. DDI-CDI's JSON-LD context maps `has_DataStructureComponent` to `cdi:DataStructure_has_DataStructureComponent`; CDIF writes `cdi:has_DataStructureComponent`, `cdi:semantic` or `cdi:takesSubstantiveValuesFrom`, which expand to IRIs DDI-CDI doesn't define. | Every generated context, `sh:path` and frame depends on it. It decides what D10's `iri` tag holds and weakens D04's stated reason. | Confirmed against the DDI-CDI 1.0 field-level documentation ([DataStructure](https://docs.ddialliance.org/DDI-CDI/1.0/model/FieldLevelDocumentation/DDICDILibrary/Classes/DataDescription/DataStructure.html)). New row 1. |
| A1 / MB7 | The `schema:` and `cdif:` namespace IRIs in PackageInformation are wrong or unconfirmed (see A1). | Every `schema:` and `cdif:` IRI a generator emits depends on them. | Found by both reviewers. New row 3. |
| MA2 | The ConceptScheme `@selected-attributes` note lists `identifier`, `dateModified`, `license` and `conditionsOfAccess`, none of which the ConceptScheme schema has, and omits its required `definition`. It follows the IG's model section, which contradicts the IG's own conformance list. | One of the four existing selections is wrong. | Confirmed (xmi l.12596; ConceptScheme schema `required`; IG l.43–49 vs l.104–106). |
| MA3 | Twelve more IG/schema conflicts beyond Report 1's list of eight: class IRIs, TabularTextDataSet, `termsOfService` cardinality, the EntryPoint shape, `cdif:references` cardinality, the Long composition, `takesSubstantiveValuesFrom` on InstanceVariable, `cdi:for` (Concept vs Category), UnitType properties, Concept `definition`, ConceptScheme properties, and CatalogRecord typing in the IG examples. | A D01 decision taken on the shorter list would leave most conflicts open. | Confirmed for the 11 I checked; I didn't recheck UnitType. |
| MA4 | Profiles have alternative roots (a stand-alone DataStructure or a Dataset; Codelist and ConceptScheme rooted at skos:ConceptScheme) and properties disallowed under composition. The profile schemas are additive modules with no `$ref` to Core, and the model's Dependencies list deltas, not closures. | “One «profileRoot» class that specializes cdif.Dataset” doesn't cover this, and multiple specialization can't remove properties. | Confirmed (DS schema `if`/`then`/`else`; no external `$ref` in any profile schema). |
| MA5 / B6 | Co-typing has two hosts: DataDownload in DataDescription, MediaObject parts in the Manifest. | Any D18 construct must allow both. | Found by both reviewers. |
| MB1 | No row decides whether `cdi:DataStructure` and `cdi:DataStructureComponent` are instantiable. | It decides 3 or 4 structure variants, the SHACL target, and whether DataStructure can become a union. | Confirmed (B1). New row 2. |
| MB2 | Copy-down and profile selection interact. A MediaObject parent adds `about` and `size` to DataDownload (the Core schema has `contentSize`), a Role parent adds `roleName` to LinkRole, a Thing parent adds `name` to WebAPI. | Without a rule, D16 and D17 enlarge every generated schema. | Valid. D12's selection has to cover inherited properties. |
| A12 / MB3 | EntryPoint has two shapes in the Core schema but one class in the model, and both reports fix it towards the Action-target shape. | One of the two generated targets would be wrong. | Found by both reviewers. New row 5. |
| MB4 | Report 2's inventory misses DDI-CDI generalizations: DataStructure → DataStructureComponent; PhysicalMapping → LocatorMapping; the abstract PhysicalDataSet → StructuredDataSet and TabularTextDataSet (the model's AbstractDataSet, with `encoding` moved to one subclass). DDI-CDI's `DataStructure_has_DataStructureComponent` is `[0..*]`, the model's `[1..*]`. | The origin column and D17's options are incomplete. | Confirmed (DDI-CDI XMI). |
| MB5 | The sheet's generalization rows contradict each other (D09, D12, D16, D18, the D28 lint). | Adopted as worded, D16-A and the lint would reject every D12 profile class. | Confirmed by reading the rows. |
| MB6 | Metaclass constraints are missing: UML doesn't allow generalization between a Class and a DataType, and only Classes realize interfaces. | It rules out SimpleFeature under AbstractGeometry, a StructuredValue parent and a cross-metaclass PropertyValue merge. DataTypes are also always embedded (D19, D21). | Confirmed in principle. B's count of 24 DataTypes includes the 11 PackageInformation helpers; there are 13 without them. |

## Proposed changes

Nothing in the reports or the sheet has been changed yet. With your go-ahead I'd lay the report corrections as suggestions you accept or reject one by one, edit only columns C, D, G and H on the sheet, and add the new rows. Six of these corrections undo wording from my verification pass (A6, the DataDescription IG sentence in D02, A15, B1, B9, B19); the verification log stays as the record of that pass.

**Report 1**

- §1.1, §4.1, §4.3: add the wrong `schema:` and unconfirmed `cdif:` namespaces, write “9 of 11 filled, 2 wrong”, and use `http://schema.org/` in the frame example (A1).
- §1.1, §4.5: separate model errors (UnitType, DescriptorVariable, DescriptorValueDomain) from IG/schema conflicts on class IRIs (A2).
- §2.1, §4.4, §4.5: move `takesValuesFrom` → ConceptScheme to the bugs (A3).
- Summary, §2.4, §3.2, §3.3: add the DataDescription definitions of TabularTextDataSet, StructuredDataSet and the DataDownload branch (A4).
- §4.5: add the IGs' conformance statement and the full list of conflicts (A5, MA3).
- §3 Method: replace the role\_Target sentence (A6).
- §3.2 CatalogRecord, §4.2 item 1: a fixed `additionalType` value instead of a second `@type`; drop “also prov:\*” (A8).
- §2.1, §4.4: add the missing departures and bugs (A9).
- §1.6, §4.2 item 8: eight constraint field lists, and the complete rule list (A10).
- §3.2 DataStructure: composition as the schema or the IG states it, and the ForeignKey `references` cardinality (A11).
- §3.2 EntryPoint: two shapes (A12).
- §1.3, §1.4, §1.5, §2.1 row 13, §3.2: the low-severity fixes (A13–A16).
- Summary: drop the provenance properties from the leakage example, because they're Core properties (A17).
- §1.5, §3.2 DataDownload row, §4.2 items 4 and 6: one selection mechanism and one union target for `isStructuredBy` (A18).
- §4.2 item 3, §4.3: align with D19 (a tagged value, not aggregation kinds).

**Report 2**

- §2 Background, §3.3: DataStructure and DataStructureComponent are concrete in the schema, the SHACL and DDI-CDI; take DataStructure off the union list (B1).
- §2.2(6), §3.4, diagram: LocatorMapping too; a concrete PhysicalMapping and no AbstractMapping (B2, B26).
- §1.2: `encodingFormat` on EntryPoint and `target` on LinkRole are domain extensions, Dataset `sameAs` a range extension, ConceptScheme's schema.org properties out of domain; fix the license row and “mostly” (B4, B5, B16–B18, B20).
- Inheritance item 7: co-typing in the DataDescription schema and in Manifest parts (B6).
- §2.1, §3.3: AbstractGeometry and SimpleFeature (B7); drop StructuredValue (B8).
- §1.3, §3.2: a callable `Discriminator` (B9).
- §3.4: `schema:Role` and the DataType-or-Class choice (B10), the DescriptorVariable redefinition (B11), `{subsets}` or counting OCL for composition (B12).
- §3.1: drop the interface option (B13). §1.1 pattern E, §3.4: the three uses of ObjectReference (B14).
- §1.1, §1.3, §2.2, §3.4: the remaining low-severity fixes (B19, B21–B24).
- §3.3: rewrite the generalization rule after you decide D16 (B3).

**Decision sheet**

- Factual fixes: D02 (the DataDescription IG mentions only `cdi:value`; the model isn't ordered; the wrappers' requirements), D03 and D13 (role\_Target), D07 (a bug), D08 (prov:wasGeneratedBy is a Core property), D09 (`schema:Role`), D12 (add the «profileUses» selection), D15 (drop option B), D17 (drop b, add LocatorMapping to e, `schema:Role` in c), D18 (CatalogRecord isn't co-typed; two hosts), and completions in D20, D21, D22 and D24.
- New rows 1–5 from the Decision sheet section.

**Yours to decide.** The judgement calls the reviewers raise: splitting D01; C or A for D02; B's flattening rule instead of «union»/«mixin» for D16; A instead of B for D18; the hybrid profile mechanism for D12; and authoring the UML Profile in Papyrus or EA for D27.
