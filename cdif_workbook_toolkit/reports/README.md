# Reports of the workbook phase

Reports produced since the workbook became the source (late November 2026). The earlier review of the published CDIF 1.1 files is in `../review-1.1/`; the decisions are in `../decisions/`.

## Generated (rewritten by a script on every run)

| File | Written by | Content |
|---|---|---|
| `catalogue_report.md` | `extract/catalogue_widest.py` | Property catalogue: derived widest types and max, conformance (D63), unions created or removed |
| `composition_report.md` | `extract/compose_check.py` | Each profile composed with its dependencies by intersection (D57); conflicts |
| `schema_comparison.md` | `extract/schema_report.py` | Workbook rows compared with the 1.1 JSON Schemas |
| `../out/generator_report.md` | `python3 -m generator` | Generator checks C01–C19, planned elements, profile packages (not committed; see `../out/`) |

## Written once (history)

| File | Content |
|---|---|
| `catalogue_report_d63.md` | First catalogue run after D63 |
| `REVIEW_REPORT_2026-12-02.md` | Independent review of the workbook (findings R-001–R-045) |
| `review_batch1_changes.md`, `review_batch1b_changes.md`, `review_batch2_changes.md`, `review_batch3_changes.md` | Every row changed by each review batch (`extract/apply_review_batch*.py`) |
| `generator_questions.md` | Generator questions GQ-01–38 and their answers (D72, D73) |
| `docs_bootstrap_report.md` | Result of the documentation bootstrap (D43) |
| `DDI-CDI_SHACL_validation_2026-12-07.md` | The `cdi:` classes checked against the DDI-CDI 1.1 beta SHACL (`ddi_shacl_check.py` prints the numbers) |

## Explainers (exported from Claude Docs)

| File | Content |
|---|---|
| `Workbook_sheets_and_columns.md` | CDIF profile workbook: sheets, columns and their counterparts (UML, JSON Schema, SHACL, Pydantic); current to D80 (6 Dec) |
| `UML_model_description.md` | The generated UML model: coverage, UML items used and their UCMIS conformance, special solutions, the six UCMIS gaps (D81, open) |
| `Questions_for_the_CDIF_authors.md` | Open questions for the CDIF authors, current to D80 (7 Dec); what was decided since the first version (1 Dec) is listed at the end |
