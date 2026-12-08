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
| `review_map.csv` | Hand-written: (class, property, kind) → review rows, disposition, proposed change. First matching line wins; `*` matches anything, `value.*` any value kind |
| `other_map.csv` | Hand-written: what is not one class property (conformance URIs, the cdi: namespace, rules) → review rows, disposition, proposed change |
| `values.py` | Stage 2: compares the value types of the properties both sides have |
| `compare.py` | Runs both comparisons and the classification → `out/diffs.csv` (every difference, per profile) and `report.md` |
| `report.md` | The differences grouped by disposition, the other items, the review rows no difference cites, the 2.0 nodes not assigned |

## Running

From `cdif_workbook_toolkit/`, with the release repositories checked out beside `cdif-umlmodel` on `updates`:

```bash
python align-2.0/fetch_inputs.py      # refresh inputs/ from the release repositories
python align-2.0/extract_review.py    # refresh review_rows.csv from the review workbook
python align-2.0/compare.py           # out/diffs.csv, report.md
```

## The comparison

`compare.py` uses the Stage 6 comparison (`generator/divergence/artifacts.py`, `extract/schema_index.py`) in a 2.0
reading that the 1.1 run does not use (it still reports 1,130 differences; 461 from the JSON Schema and SHACL):

- an array alternative counts as an array: 2.0 writes "a single value or an array" as `anyOf` or as a `$ref` to
  such a `$def` (`LangStringOrString`), and `schema:creator` as an `@list` or an array;
- `if` and `not` blocks are conditions, not nodes: their `required` tests a property, it does not require it;
- a class's node also counts its ancestors' nodes (2.0 declares TextMapping's inherited properties on the
  PhysicalMapping node), and `$defs/DataStructureComponent`, which has no `@type`, is the abstract component.

It compares properties, multiplicities and serialized keys.

`values.py` (stage 2) compares the value of every property both sides have. It reduces each side to the same atoms:
an `@id` reference, an embedded object (and its `@type` values), string, uri, uri~http, date, a string with a
pattern (email, hex, lang, interval), enum, number, integer, boolean, and a language-tagged value. The toolkit side
is the composed Value type, with unions flattened and the Embedding of each alternative. The 2.0 side is the
property's alternatives, with `$defs` resolved and the patterns read (in the 2.0 reading only). Kinds:
`value.reference`, `value.object`, `value.literal`, `value.format`, `value.enum` and `value.ordered`
(an ordered toolkit property, written `{"@list": [...]}`, against 2.0). Limits:

- the alternatives of a profile and its dependencies are joined, not intersected, so a property that is a URI in Core
  and a string in Data Description reads as "string or uri";
- an `allOf` branch reads as an alternative (`variableMeasured` requires `@id` on each item; that reads as a
  reference);
- 2.0 enum value lists longer than 60 characters are not compared;
- the Manifest `additionalProperty` PropertyValue node is read as an Identifier.

Rules, conformance URIs and the cdi: namespace are not per property. `other_map.csv` lists them, and `compare.py`
fills in the toolkit values (rules.csv, profiles.csv, namespaces.csv) and the 2.0 values it finds in the inputs.
Whether 2.0 has a rule was read from the 2.0 SHACL messages by hand.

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
| 2.0-FIX | No toolkit change: the review accepted the toolkit, or 2.0 is inconsistent; to report to mBB |
| SAME | No toolkit change: 2.0 has the same rule (`other_map.csv` only) |

## Stages

1. **Structural comparison and classification** (done): `report.md`.
2. **Value types, rules, conformance URIs, namespace** (done): `values.py`, `other_map.csv`. The ALIGN-NEW lines
   were confirmed by the maintainer in `align_new_review.csv` (8 Dec 2026).
3. **Apply** (done): `extract/apply_align20_a_names.py` … `apply_align20_g_profiles.py`, one per group (names,
   value types, Core, Data Description and Structure, Manifest, SKOS, profiles and rules), change
   `workbook_src/*.csv` (Status `decided`, Notes and Decision refs citing D82). All checks and the workflow A build
   pass; `compare.py` reports no ALIGN or UNMAPPED line: only KEEP, SAME, 2.0-GAP, 2.0-FIX (to report to mBB),
   TOOLKIT-ONLY and no-change lines remain.
4. **Record** (done): decision D82 in `../decisions/` (amends D02, D32, D51, D61; D32 settled by H3), the
   generator run (`out/cdif-model.xmi`), and the rST for the new elements without a source definition
   (`docs/dcat/`, `cdif:indexes`). The fixes 2.0 needs went to metadataBuildingBlocks #195 (merged) or are
   listed as 2.0-FIX in `report.md`.
