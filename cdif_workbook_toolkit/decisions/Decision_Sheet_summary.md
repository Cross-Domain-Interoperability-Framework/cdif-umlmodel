# CDIF UML Model Decision Sheet – development and work summary

Dec 7, 2026 · @Joachim Wackerow (first version Dec 5, 2026; updated to D84, Dec 9)

The **CDIF UML Model – Decision Sheet** records every design decision behind the CDIF single-source UML model. It now holds **84 decisions (D01–D84)**. 83 are decided; **D32** (which TabularTextDataSet definition the model follows) needs discussion with the CDIF authors. The sheet is at revision 135. A snapshot is kept in `decisions/` (the xlsx and `decisions.csv`).

## Structure

Each decision is one row on the *Decisions* sheet, and row = D-number + 1. The columns are:

- **ID**
- **Area**
- **Decision needed**
- **Recommended**
- **Your decision**
- **Status:** a dropdown with Open, Decided, Needs discussion or Deferred.
- **Options**
- **Why**
- **Report:** the source finding.

The way it worked: Claude proposed a recommendation with the options and the reasoning, and the decision was made row by row or in groups. When a later decision changed an earlier one, the earlier cell was rewritten in full with "Amended … by Dxx: …" added, or the later decision names what it amends (for example D75 amends D12, D65, D69 and D72; D77 amends D47; D78 amends D12, D56, D65 and D75). One correction was made in place: D79's comment count, first given as 2,638, is 1,337.

By area:

| Area | Count | Decisions |
| --- | --- | --- |
| Convention | 39 | D10–D25, D29, D34–D42, D44–D45, D53–D56, D58, D63, D65, D71, D73, D77, D81 |
| Content | 21 | D02–D07, D09, D30–D33, D50, D52, D59, D60, D62, D64, D66, D67, D69, D70 |
| Generator | 12 | D46–D49, D72, D74, D76, D79, D80, D82–D84 |
| Profiles | 4 | D57, D61, D75, D78 |
| Docs | 3 | D26, D43, D51 |
| Tooling | 2 | D27, D28 |
| Authority, Scope, Rules | 1 each | D01, D08, D68 |

## How it developed

**Phase 1: from the reviews to D01–D33 (late November).** These came out of the six review documents.

- **D01, the root decision:** the IG wins; if the IG says nothing, the schema decides; if the IG contradicts itself, the other sources decide.
- **Content conflicts the reviews found (D02–D09):** ComponentPosition in keys, the component→variable property, the ForeignKey namespace, the OWL-Time bounds, DimensionGroup, takesValuesFrom, the status of the Provenance profile, duplicate classes.
- **How the model is built without stereotypes or tagged values (D10–D25):** namespaces and IRIs, packages, profile narrowing, association-end names, rangeIncludes and domainIncludes, generalization, mixins, co-typing, embedding vs reference, literal-or-object, ObjectReference, rule language, closed value sets, multilingual text.
- **Documentation and tooling:** D26 documentation hygiene. D27 says how model changes are applied: the workbook is the source, the UML generated from it is normative, with an EA/Papyrus round trip. D28 covers validation of each revision.
- **Content questions:** D29–D33.

The maintenance briefing of 25 November covered D01–D33.

**Phase 2: workbook and generator conventions (D34–D52).** These settled what was needed to fill the workbook and generate from it: EntryPoint, spelling of `@type` and keys, ordered values, regex patterns, closed vocabularies, `@id` rules, "recommended", context classes and their RDF types, naming, deterministic XMI ids, where documentation lives, what the workbook columns mean, primitives, attribute vs association, file and package layout, redefining ends, GeoSPARQL, pinned source vocabularies.

**Phase 3: review findings (D53–D56 and on).** An independent review of the workbook produced findings R-001 to R-045, which were fed back as decisions:

- carry out the D17 generalizations (R-001)
- abstract DataStructure ranges (R-002)
- the package for unions (R-003)
- the kind of common:Resource (R-004)
- where "recommended" lives (R-006)

**Phase 4: completing the workbook (D57–D73).** Highlights:

- **D57:** profile composition by intersection.
- **D58:** dependency naming.
- **D59–D60:** CatalogRecord, Identifier and LanguageTaggedValue.
- **D61:** standalone Codelist rules.
- **D62:** isDefinedByRepresentedVariable and the split R-CORE-10.
- **D63:** the conformance definition and the derived widest types.
- **D64:** Actions.
- **D65:** the new Profiles/Namespaces columns and profileRoot.
- **D66:** value ranges.
- **D67:** ConceptOrTermOrURI.
- **D68:** rule adoption.
- **D69:** a batch of typing fixes.
- **D70:** cdif:Key merged into PrimaryKey.
- **D71:** catalogue comparison, the build check, an empty Concept Scheme SHACL file, and doc bootstraps.
- **D72:** answers to GQ-01–37, including UML Dependencies between profiles.
- **D73:** U1–U11 made binding.

Along the way, review batches 1, 1b, 2 and 3 settled the remaining rows using the D01 rule.

**Phase 5: the generator (D74–D84, 6–9 Dec).** The UML generator (`python3 -m generator`, GENERATOR\_PLAN.md) was built in six stages; each stage's open choices were put to a decision before they were recorded:

- **D74 (Stage 1, checks):** U8 distinguishability applies only to unions that type a value; the reserved member names are narrowed to generalization and ownedComment.
- **D75 (profiles):** a profile package holds only its own rows. Membership is the SelectionInformation data type; profile classes and redefinitions exist only where a row narrows; exclusion is a rule; profiles are combined at validation time by generated entry points. This replaced D12's merged packages (1,225 redefinitions, of which 12 narrowed anything) for readability in EA and Papyrus and because UCMIS has single inheritance only.
- **D76 (Stage 2, Universe):** aggregation of catalogue members, PackageInformation types, the CDIFModels XMI namespace, range rules, generalizations of primitive types, where the id attribute is declared.
- **D77 (Stage 3, XMI):** the unnamed opposite end of a composite association is \[0..1\], after the Eclipse UML2 Diagnostician reported 233 warnings; Eclipse then reported 0 errors, 0 warnings.
- **D78 (Stage 4, profiles):** profile unions for narrowed unions (dropped alternatives \[0..0\]), profileRoot as one string, SelectionInformation naming, recommended rules, the conformance rule per profile.
- **D79 (Stage 5, comments):** generated definitions where docs/ has no text, catalogue source definitions, where profile notes go, rationales, rST escaping, unplaced docs entries as errors.
- **D80 (Stage 6, divergence):** alias tables for the draft model, decision refs per difference, reading the draft's property names, composing the 1.1 artifacts for comparison, entry-point names, unmatched draft classifiers as errors.
- **D81 (UCMIS conformance, 9 Dec):** UCMIS is extended by four items (Dependency, redefinedProperty, LiteralInteger and LiteralBoolean default values, a default value on a class attribute); exact literal values moved from EnumerationLiteral.specification to LiteralInformation data types; cdif:Identifier and cdif:DescriptorValueEntry became classes with Identity forbidden, and such value classes may be untyped (C05). `check_uml.py` checks the item list.
- **D82 (interface for downstream generators, 9 Dec):** what the XMI states for ucmism2t: a PropertyInformation data type gives the CURIE of every class property from another vocabulary (132; the `_uses_` rule had resolved 9 wrongly); a value class without an `_rdfType_` dependency is untyped (C05 forbids one typed by its own name); profile artifacts are open and the entry points closed (per reached class, the union of the composed selections), since the closed 1.1 schemas cannot be combined. The interface specification is final (`reports/Interface_specification_for_downstream_generators.md`).
- **D84 (open points of the second review, 9 Dec):** D52 (3) is implemented (`cdi:Statistics.statistic` [0..*], CategoryStatistics [0..1]); `schema:distribution` is [0..*] in Core and Manifest; the closed entry points close over the union of all profiles' selections, so records combining profiles outside one dependency chain pass; rules apply to the UML class and its subclasses, with defined semantics; a `dcat` package carries the prefix of `dcat:CatalogRecord` (ready for the planned dcat-based Discovery profile); the root check allows the model's back-links; D30's abstract-class rule is dropped; Pydantic gets every rule it can evaluate. The second independent review's other findings were corrected under existing decisions, with dated amendment notes on 30 decisions.
- **D83 (validation options, 9 Dec):** a review of the model against what JSON Schema and SHACL can check: the lexical patterns of the xsd types are now in `xsd.PatternInformation`; the rule grammar can compare two properties (`less than`, `at most`) and test an IRI's namespace; two comparison rules (minValue at most maxValue, minimumLength at most maximumLength) and four numeric bounds where the IGs support them; every rule has a message text; strings are non-empty and unordered repeatable values unique by convention; the SHACL entry point checks for a single root node.

On the local branch `toolkit-align-2.0` (CDIF 2.0 alignment), D85 to D94 follow; the rows are in `decisions.csv`:

- **D85 (ordered properties, decided by D87):** an ordered property accepts `{"@list": [...]}` or a plain array.
- **D86 (authority, open):** whether the XMI or the workbook is normative for the artifacts.
- **D87 (CDIF 2.0, 8 to 16 Dec):** the model is aligned with the CDIF 2.0 schemas, difference by difference (`align-2.0/`).
- **D88 (16 Dec):** the closed check of the entry points is a review report, not a validity test; CDIF schemas are open world.
- **D89 (16 Dec):** Core ignores `schema:hasPart`; package parts are checked in SHACL by Manifest only.
- **D90 (16 Dec):** a file inside a download bundle is never a dataset part (rule kind scope); collection rules as in 2.0.
- **D91 (16 Dec):** the review report also lists undeclared profile content: keys another profile selects.
- **D92 (16 Dec):** a Composites sheet lists 2.0's composite profiles (CoreDiscovery, DiscoveryDataDescription, DiscoveryDataDescriptionStructure, cdifComplete), each with an entry point.
- **D93 (16 Dec):** Depends on is replaced by the composites: each profile stands alone, and the XMI carries the composites as packages in `CDIFComposites` (issue cdif-umlmodel#4).
- **D94 (17 Dec):** the 2.0 changes of 16 Dec: URI values have a scheme (`patterns:AbsoluteUri`), a labelled link requires `schema:url`, `schema:affiliation` is repeatable, `dqv:isMeasurementOf` is single, and a dataset's `schema:conditionsOfAccess` may be an ODRL Offer (an open class `odrl:Offer` for now).
- **D95 (17 Dec):** a descriptor value entry is a typed node (`cdif:DescriptorValueEntry`, `@id` optional) whose `cdif:isDefinedBy` references an instance or represented variable defined in `schema:variableMeasured` (issue cdif-umlmodel#8, metadataBuildingBlocks#221).

## How decisions reach the model

Each decision is carried out by its own script (`extract/apply_dNN.py`, `apply_review_batchN.py`), with a backup before every run. After each run:

- the workbook is rebuilt and recalculated; it now shows 0 problems across 1,315 rows, with 1 open row
- the export round trip is checked
- the docs are checked
- `compose_check.py` and `catalogue_widest.py` are rerun

The changes are recorded in the change reports (`review_batch*_changes.md`, `composition_report.md`, `catalogue_report*.md`) and in `generator_questions.md`. Since Phase 5 the generator is the final check: `python3 -m generator` reports 0 errors and 2 warnings (both D32), the Eclipse UML2 Diagnostician 0 errors and 0 warnings, and the divergence report (`out/divergence_report.md`) cites the decisions behind each of its 1,131 differences from the draft model and the 1.1 artifacts.

## Still open

- **D32, TabularTextDataSet:** needs the CDIF authors.
- **To confirm with the authors:** the 15 drafted catalogue rationales, the 12 D71 bootstrap docs, and the w3id IRIs of the entry points (D80 (5)); the full list is `reports/Questions_for_the_CDIF_authors.md`.
- **EA round trip:** on the maintainer's machine (`generator/tools/EA_ROUNDTRIP.md`); it also answers whether EA keeps the package dependencies (D72) and the hasTRS default.
- **UCMIS extension proposal (D81):** the four extension items are to be proposed to the UCMIS maintainers (`reports/UCMIS_extension_proposal.md`); the Eclipse UML2 Diagnostician reports 0 errors and 0 warnings on the D83 model (9 Dec).
