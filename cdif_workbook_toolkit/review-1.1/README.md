# Review of the CDIF 1.1 specifications (November 2026)

This folder records the comparison that started the work on the CDIF UML model. It is **closed and historical**: the findings live on in the decisions (`../decisions/`) and in the workbook (`../workbook_src/`), not here. The reports describe the CDIF 1.1 files as published; they are not updated when the model changes.

## Why the review was done

The CDIF 1.1 profiles were specified in three places that were maintained by hand: the implementation guides (IGs), the JSON Schemas and the SHACL shapes. A draft UML model (`cdif-universe.xmi`) was meant to become the single source for all of them. The review asked two questions: do the three published artifacts agree with each other, and can the draft model generate them?

## What it found

- **The artifacts disagree in every profile.** The IGs and the JSON Schemas give different IRIs, cardinalities and value types; no IG conformance example of the catalogue record validates against its schema; copies of shared classes have drifted between the IGs.
- **Several JSON Schema and SHACL constraints never run** (an empty `anyOf` branch in Manifest, conformance shapes that match a literal instead of an IRI, a codelist concept shape whose target the schema never produces), and the Concept Scheme SHACL file is empty.
- **The extension profiles do not include Core.** Discovery, Manifest, Data Description and Data Structure neither `$ref` nor copy Core's rules, so `{}` is a valid Discovery record; the SHACL files copy a few shared building blocks but omit Core's dataset shapes.
- **The draft model could not yet generate either artifact:** profile restriction was lost, property names were encoded in association names, union ranges were split into parallel associations, and the content diverged from both the IGs and the schemas.

## What came out of it

- **D01**, the authority rule: where an IG and its JSON Schema disagree, the IG wins; where the IG says nothing, the schema decides; where the IG contradicts itself, the reading shared by the other sources wins.
- The decisions **D02–D33** (content conflicts and modelling conventions), recorded in the Decision Sheet.
- The maintenance method: a CSV-sourced workbook as the editing source, a generator, and a normative UML model (D27), described in report 10 and the requirements (report 11).

## Contents

### `inputs/` – the files that were compared (CDIF 1.1 as published, November 2026)

| Folder | Content |
|---|---|
| `implementation_guides/` | The seven IGs (`CDIF{Core,Discovery,Manifest,DataDescription,DataStructure,ConceptScheme,Codelist}ImplementationGuide.md`) |
| `json_schemas/` | The seven `*StructuredSchema.json` files from the 1.1 release |
| `shacl/` | The seven `*Rules.shacl` files (`conceptSchemeRules.shacl` is empty as published) |
| `model/` | `cdif-universe.xmi`, the draft Universe UML model |

These are third-party files published by the CDIF project, included unchanged so that the reports and the scripts in `../extract/` can be re-run. Origin and licence: as stated by the CDIF project for the 1.1 release; confirm the licence before redistributing this folder publicly.

The scripts default to these inputs: `extract/schema_compare.py` and `extract/apply_review_batch2.py` read `inputs/json_schemas/`; `extract/ig_raw.py` and `docs_tools/bootstrap_profiles.py` take `inputs/implementation_guides/` as their IG folder argument.

### `reports/` – the review documents

| File | Document | Date |
|---|---|---|
| `01_IGs_vs_JSON_Schemas.md` | CDIF 1.1 Implementation Guides vs JSON Schemas – Consistency Report | 21 Nov |
| `02_JSON_Schemas_review.md` | CDIF 1.1 Profile JSON Schemas – Review Report | 21 Nov |
| `03_SHACL_shapes.md` | CDIF 1.1 SHACL Shapes – Validity, Schema Alignment and Cross-Profile Report | 21 Nov |
| `04_JSON_Schemas_vs_DDI-CDI.md` | CDIF 1.1 JSON Schemas vs DDI-CDI 1.1b UML Model – Consistency Report | 21 Nov |
| `05_schemaorg_in_JSON_Schemas.md` | CDIF 1.1 – schema.org Classes, domainIncludes and rangeIncludes in the JSON Schemas | 21 Nov |
| `06_Universe_model_vs_IGs_and_schemas.md` | CDIF Universe UML Model (draft) vs Implementation Guides and JSON Schemas (R1) | 22 Nov |
| `07_Universe_model_schemaorg_domains.md` | CDIF Universe UML Model: schema.org Domains/Ranges and Inheritance (R2) | 22 Nov |
| `08_Independent_review.md` | Independent review: CDIF UML model reports and decision sheet | 23 Nov |
| `09_Verification_log.md` | Verification log: CDIF UML model reports and decision sheet | 23 Nov |
| `10_Maintenance_method_and_open_issues.md` | CDIF UML model: maintenance method and open issues | 25 Nov |
| `11_UML_model_requirements_v2.md` | CDIF UML Model – Requirements, v2 with the union rules U1–U11 (the .docx is in `../sources/requirements/`) | 24 Nov |
| `12_Summary_of_review_documents.md` | Summary of the work and results behind reports 01–03, 06, 10 and 11 | 5 Dec |

Reports 01–10 and 12 were written as Claude Docs and exported to Markdown; report 11 was converted from the .docx with pandoc. Read 01–03 for the state of the published artifacts, 06–07 for the draft model, 08–09 for the check of those reports, and 10–11 for the method that followed.

## Order of reading

1. `12_Summary_of_review_documents.md` for an overview.
2. `02`, `01`, `03`: the published JSON Schemas, IGs and SHACL.
3. `06`: why the draft model could not generate them.
4. `10`, `11`: the method and requirements adopted.
5. `../decisions/README.md`: how the decisions continued from there.
