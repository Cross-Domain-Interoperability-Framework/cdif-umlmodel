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

## Explainers (exported from Claude Docs)

| File | Content |
|---|---|
| `Workbook_sheets_and_columns.md` | CDIF profile workbook: sheets, columns and their counterparts (UML, JSON Schema, SHACL, Pydantic); current to D81 (9 Dec) |
| `UML_model_description.md` | The generated UML model: coverage, UML items used and their UCMIS conformance, special solutions, UCMIS conformance (D81) |
| `Questions_for_the_CDIF_authors.md` | Open questions for the CDIF authors, current to D81 (9 Dec); what was decided since the first version (1 Dec) is listed at the end |
| `Interface_specification_for_downstream_generators.md` | What a downstream generator (ucmism2t: JSON Schema, SHACL, Pydantic, docs) reads from `out/cdif-model.xmi` and how; mapping per target; conformance tests; the decisions behind it (D82, D83); final, 9 Dec |
| `Artifact_specification_draft.md` | Exploratory draft for D86 option c: the generated artifacts (JSON Schema, SHACL, Pydantic, entry points, documentation) specified from the resolved model rather than from the XMI; layering, resolved-model concepts, mapping rules, conformance tests, relation to the interface specification and open points; not decided, 10 Dec |
| `UCMIS_extension_proposal.md` | The four items the CDIF model proposes for the UCMIS item list (Dependency, redefinedProperty, integer and boolean defaults, defaults on Class attributes): need, use, XMI examples, alternatives, tool results, proposed table rows (D81; 9 Dec) |

The comparison of directions for the model (UCMIS, Eclipse UML with a CDIF profile, LinkML, artifacts straight from the workbook), the note on special solutions without the EA round trip and the LinkML experiment are in the separate repository `alternative_approaches`.
