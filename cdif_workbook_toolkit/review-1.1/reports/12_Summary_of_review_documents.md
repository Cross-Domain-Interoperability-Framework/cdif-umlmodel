# CDIF review and modelling documents – summary of work and results

Dec 5, 2026 · @Joachim Wackerow

These six documents were written in two phases. First, three reviews of the published CDIF 1.1 artifacts (JSON Schemas, implementation guides, SHACL) and a review of the draft Universe UML model, all from 21–22 November. Then two documents that turned those findings into a way of working: the maintenance briefing (25 November) and the requirements.

**CDIF\_UMLModel\_Requirements\_v3.docx** was not found among the docs or in the workspace. The newest version available is v2 with the unions section, so that is what the last summary covers.

## 1. CDIF 1.1 Profile JSON Schemas – Review Report (21 Nov)

**Work.** All seven 1.1 `*StructuredSchema.json` files (587 KB) were checked against the 2020-12 metaschema. A custom linter then looked at defaults, combinators, `contains`/`items`, `@type` enforcement, prefixes and typos. Every class was pulled out by its `@type` and compared across profiles, and 24 test instances ("probes") confirmed how the schemas actually behave.

**Results.** All seven schemas are valid and have no broken `$ref`s, but they have five kinds of problem:

- **Constraints that never run.** The Manifest archive-part `anyOf` has an empty `{}` branch, so no Tabular or Data Cube rule is ever checked. A Long structure that also carries `cdi:DataStructure` skips every Long rule.
- **One class with two vocabularies.** `TabularTextDataSet` uses `cdi:` properties in Data Description but `csvw:` properties in Manifest.
- **Descriptions that contradict the constraints.** For example, "required" fields that aren't required, "may be language-tagged" values where only plain strings pass, and `fileSize` announced but never defined.
- **Extension schemas that don't include Core,** so `{}` is a valid Discovery record.
- **Namespace drift.** The same property appears under `schema:`/`cdi:`/`cdif:` IRIs, there are range-suffixed property names, and several prefixes are never declared in any `@context`.

## 2. CDIF 1.1 Implementation Guides vs JSON Schemas – Consistency Report (21 Nov)

**Work.** All seven IGs (156 KB) were read in full. Every documented class and property was compared with its schema on IRI, cardinality, value type and single-vs-array form. Four IG examples were validated against the schemas, and three failed. A second level compared the copies of the same class across different IGs.

**Results.** The IGs and schemas disagree in every profile. The three biggest conflicts:

- **Catalogue record:** it appears in four different shapes, and no IG conformance example validates.
- **Data Structure:** the IG uses `cdif:` components, `isDefinedBy_RepresentedVariable` and keys without wrappers. The schema uses `cdi:` and `ComponentPosition` wrappers.
- **Codelist concepts:** the IG and schema contradict each other on `@type`, `notation`, `definition` and label forms.

Other findings: Concept Scheme requirements wrongly copied from the Codelist IG, term errors (`dqv:ismeasurementOf`, `time:startedBy`), large parts of the schemas left undocumented, and IG copies of shared classes that have drifted apart. The report made eight recommendations, the main one being to generate the IGs and the schemas from one source.

## 3. CDIF 1.1 SHACL Shapes – Validity, Schema Alignment and Cross-Profile Report (21 Nov)

**Work.** The seven `*Rules.shacl` files (3,232 triples) were parsed with rdflib and meta-checked with pyshacl. Shapes with the same IRI in different files were compared for isomorphism, and 12 JSON-LD probes were validated to confirm behaviour.

**Results.**

- **Concept Scheme has no shapes:** its SHACL file is 1 byte.
- **Checks that never fire:** the conformance checks match `dcat:CatalogRecord` as a literal instead of an IRI, and the Codelist concept shape targets an `@type` that the schema doesn't require.
- **Shapes that reject data the JSON Schemas accept,** and the reverse.
- **Defects inside shapes:** malformed `schema.orgDataset/` IRIs, an untargeted `temporalExtentProperty`, a non-SHACL `sh:filterShape`, and test-fixture triggers in production targets.
- **Copies are consistent, but files aren't self-contained:** all 33 shapes that appear in more than one file are identical copies. Even so, the DD and DS files omit every Core shape despite calling themselves self-contained.

## 4. CDIF Universe UML Model (draft) vs Implementation Guides and JSON Schemas (22 Nov)

**Work.** The draft `cdif-universe.xmi` was compared with the IGs and the schemas. It has 75 classifiers in 11 packages and 8 profiles linked to them by 118 Dependencies. The comparison covered package structure, abstract and union types, how profiles are expressed, workarounds and documentation, plus a property-level comparison for 29 classes or class groups. The report ends with fitness for generation, a JSON-LD context sketch, bugs and the decisions needed.

**Results.** The model is a good basis but couldn't yet generate matching artifacts, for three reasons:

- **Structural gaps:**
  - Profile restriction is lost: only 4 of the 118 Dependencies select attributes.
  - Property names are encoded in association names, and unprefixed attributes take their package's namespace. As a result, 22 schema.org properties would come out as `cdif:`.
  - Union ranges are split into parallel associations, which gives wrong cardinalities.
- **Content mismatches:** 21 with the IGs, plus the schema differences above. Examples: InstanceVariable lacks 10 schema.org properties, TabularTextDataSet is typed all-String, Statistics is a String, keys have no ComponentPosition, and there are typing bugs.
- **Content in only one place:** a Provenance profile with no IG or schema, orphan classes, and missing Discovery and Manifest properties.

The report's key conclusion: decide which artifact is normative where the IG and schema disagree, then make the model that source. That became **D01**: the IG wins, if the IG says nothing the schema decides, and if the IG contradicts itself the other sources decide.

The doc still holds three unaccepted suggestions from 23 November. They correct the wording on variableMeasured/prov, TabularTextDataSet and StructuredDataSet.

## 5. CDIF UML model: maintenance method and open issues (25 Nov)

**Work.** A briefing for the discussion with the CDIF authors. It draws on the model reviews (R1, R2), the independent review, decisions D01–D33, a workbook trial with the Data Structure profile, and a scan of all seven JSON Schemas.

**Results.** It sets out what a single-source UML model must hold to generate rST, PlantUML, JSON Schema, SHACL and Pydantic in UCMIS without stereotypes or tagged values; three items had no home yet. It also covers:

- what the IGs and schemas each say, and where they disagree
- open decisions, grouped as authority, conventions and content (D02–D07 and others)
- two maintenance approaches compared:
  - a spreadsheet as the source, with the UML generated from it
  - editing the model directly in Enterprise Architect

That comparison led to today's set-up: the CSV-sourced workbook, the Python generator and the EA/Papyrus round trip, with the UML model normative (D27).

## 6. CDIF\_UMLModel\_Requirements (v2 with unions; v3 not found)

**Work.** The requirements document for the model, about 1,200 words. Its sections:

1. Purpose and role
2. Requirements for the source specifications
3. Modelling approach, profiles, data structures, completeness and traceability
4. Generated representations
5. Tools and environment
6. Open design questions, including the union rules U1–U11
7. Background on the CDIF profiles

**Results.** It sets the binding requirements. Section 6 of v2 contains U1–U11, which **D73** made the binding text in the workbook README. U4 has an exception for profile unions, U8 uses the D46/D63 wording, and U11 is traced through the Property catalogue. That closed GQ-38.

## How the six fit together

The three artifact reviews showed that the IGs, schemas and SHACL contradict each other, and that their copies of shared classes drift between profiles. The Universe review showed the draft model couldn't settle this as it stood. The maintenance briefing and the requirements then defined the fix: one normative UML model, D01 for conflicts, a workbook as the editing source, and generated artifacts.

Since then that approach has produced decisions D01–D73, review findings R-001–R-045 and generator questions GQ-01–38, all resolved or recorded. Next is generator Stage 1 in GENERATOR\_PLAN.md, which is not yet approved.
