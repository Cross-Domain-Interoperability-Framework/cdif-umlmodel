# `align-2.0/` – aligning the model with the CDIF 2.0 schemas

The model in `workbook_src/` was built from the CDIF 1.1 release (`review-1.1/`). Since then CDIF 2.0 has been
developed in metadataBuildingBlocks and published to the `updates` branch of the release repositories. The review
`docs/CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx` compared the toolkit's decisions with 2.0 and gave each
toolkit change a verdict (ACCEPT, REJECT, DISCUSS). This folder makes the model consistent with the 2.0 schemas: it
finds every difference, classifies it against the review, and (stage 3) changes the CSVs by script.

## Files

| File | Content |
|---|---|
| `fetch_inputs.py` | Copies the 2.0 JSON Schemas and SHACL from the release repositories (`updates`) into `inputs/`, with `inputs/SOURCES.md` (repository, commit) |
| `extract_review.py` | Review workbook → `review_rows.csv`: ID (C1–C22, S1–S56, A1–A20, H1–H4, rule IDs), response, proposed action, verdict |
| `review_map.csv` | Hand-written: (class, property, kind) → review rows, disposition, proposed change. First matching line wins; `*` matches anything |
| `compare.py` | Runs the comparison and the classification → `out/diffs.csv` (every difference, per profile) and `report.md` |
| `report.md` | The differences grouped by disposition, the review rows with no structural difference, the 2.0 nodes not assigned |

## Running

From `cdif_workbook_toolkit/`, with the release repositories checked out beside `cdif-umlmodel` on `updates`:

```bash
python align-2.0/fetch_inputs.py      # refresh inputs/ from the release repositories
python align-2.0/extract_review.py    # refresh review_rows.csv from the review workbook
python align-2.0/compare.py           # out/diffs.csv, report.md
```

## The comparison

`compare.py` uses the Stage 6 comparison (`generator/divergence/artifacts.py`, `extract/schema_index.py`) in a 2.0
reading that the 1.1 run does not use (it still reports 1,130 differences):

- an array alternative counts as an array: 2.0 writes "a single value or an array" as `anyOf` or as a `$ref` to
  such a `$def` (`LangStringOrString`), and `schema:creator` as an `@list` or an array;
- `if` and `not` blocks are conditions, not nodes: their `required` tests a property, it does not require it;
- a class's node also counts its ancestors' nodes (2.0 declares TextMapping's inherited properties on the
  PhysicalMapping node), and `$defs/DataStructureComponent`, which has no `@type`, is the abstract component.

It compares properties, multiplicities and serialized keys. It does not compare value types, patterns, enumerations
or cross-property rules, and it cannot see a 2.0 node whose class the model does not have (`cdi:ComponentPosition`).

## Dispositions

| Disposition | Meaning |
|---|---|
| ALIGN | Change the toolkit to 2.0: the review rejected the toolkit change, or 2.0 implemented an accepted one differently |
| ALIGN-NEW | Change the toolkit to 2.0: a 2.0 change no review row covers (to confirm) |
| KEEP | Keep the toolkit: the review row is DISCUSS or open |
| 2.0-GAP | No toolkit change: the toolkit and the 2.0 JSON Schema agree; the 2.0 SHACL does not check it |
| TOOLKIT-ONLY | No toolkit change: an optional toolkit property 2.0 does not declare (the 2.0 schemas are open) |
| NO-CHANGE-MODEL | No toolkit change: the same constraint, modelled differently (inheritance, subclass nodes) |
| NO-CHANGE-TOOL | No toolkit change: a reading the comparison gets wrong |

## Stages

1. **Structural comparison and classification** (done): `report.md`.
2. **What the comparison does not see:** value types and unions, patterns, enumerations, rules, conformance URIs and
   classes the model lacks, for the review rows listed under "Review rows with no structural difference"
   (C2/S9 ComponentPosition, C15/S26 creator, S8 conformance URIs, S15/S20/S29/S48 value types, S39 time:hasTRS,
   C17/C20/C21 rules, ...). Confirm the ALIGN-NEW lines.
3. **Apply:** `extract/apply_align20_*.py` scripts, one per group, change `workbook_src/*.csv` (Status `decided`,
   Notes citing the review IDs); then the checks and the build of workflow A, and `compare.py` again until only
   KEEP and no-change lines remain.
4. **Record:** a decision in the Decision Sheet for the alignment, the generator run (`out/cdif-model.xmi`), and the
   rST documentation for changed properties.
