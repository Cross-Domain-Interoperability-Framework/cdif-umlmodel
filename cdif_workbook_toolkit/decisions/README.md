# Decisions

Every design decision behind the CDIF UML model is recorded as one row of the **CDIF UML Model – Decision Sheet**: D01–D94 at the time of writing (17 Dec 2026; the xlsx and CSV here are a snapshot of the live sheet up to D86, plus D87, the alignment with CDIF 2.0, D88, the closed check as a report, D89, Core ignores package parts, D90, the checks on package parts, D91, undeclared profile content in the review report, D92, the composite profile table, D93, standalone profiles, and D94, the 2.0 changes of 16 Dec, from the local alignment branch; `live_sheet_update_D87.md` has D87's text for the live sheet, and the rows of D88 to D94 are in `decisions.csv`). D85 and D86 are open; D32 (TabularTextDataSet) is settled by D87.

| File | Content |
|---|---|
| `CDIF_UML_Model_Decision_Sheet.xlsx` | Export of the Decision Sheet (sheet *Decisions*) |
| `decisions.csv` | The same rows as CSV, for diffs in git; written by `decisions_to_csv.py` |
| `decisions_to_csv.py` | `python3 decisions/decisions_to_csv.py [xlsx]` |
| `Decision_Sheet_summary.md` | How the sheet developed: phases (including the generator decisions D74–D80), areas, how decisions reach the workbook and the model; current to D80 (7 Dec) |

## Where the master lives

Until the generator is finished, the **live Decision Sheet (a Claude Sheet) is the master**: new decisions are recorded there first. At each milestone the sheet is exported to `CDIF_UML_Model_Decision_Sheet.xlsx` and `decisions_to_csv.py` refreshes `decisions.csv`; both are committed together. After the generator is finished, the master moves into this folder (`decisions.csv`), edited through the same script workflow as the workbook.

## Columns

| Column | Content |
|---|---|
| ID | D01, D02, … (row = number + 1) |
| Area | Authority, Content, Convention, Docs, Generator, Profiles, Rules, Scope, Tooling |
| Decision needed | The question, with the finding or report it comes from |
| Recommended | The recommendation put forward |
| Your decision | The decision as taken, with its date; later changes are appended as "Amended <date> by Dxx: …" |
| Status | Open, Decided, Needs discussion, Deferred |
| Options | The alternatives considered and which was chosen |
| Why | The reason the question came up |
| Report | Where the decision was applied: workbook columns, scripts (`extract/apply_dNN.py`), reports |

## How a decision reaches the model

1. Recommendation and options are written into the sheet; the decision is taken (row by row or as a group).
2. A script `extract/apply_dNN.py` changes `workbook_src/*.csv` (backup first); for review batches `extract/apply_review_batchN.py`.
3. `extract/catalogue_widest.py`, `extract/compose_check.py`, `wb_build.py`, `docs_tools/check_docs.py` and `python3 -m generator` must pass.
4. The sheet's Report column names what changed; change reports go to `../reports/`.

Earlier decisions are never overwritten: an amendment is appended to the earlier row and the new row names the decisions it amends.
