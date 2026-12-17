# `extract/` – population, decision scripts, derivation and checks

How the CSV content in `../workbook_src/` was created and changed: extracted from the CDIF 1.1 implementation guides,
compared with the 1.1 JSON Schemas, then changed decision by decision. Each script edits the CSVs in place; its
docstring names the decision and the script that must run before it. Run everything from the folder above.

## Run after every content change

| Script | Purpose |
|---|---|
| `catalogue_widest.py` | Derives the Property catalogue's Widest type and Max from the class rows; checks conformance (D63); adds or removes generated unions. Writes `reports/catalogue_report.md`; exit 1 on non-conforming rows. |
| `compose_check.py` | Composes each profile with its dependencies by intersection (D57), parent rows applied to subclasses; own rows may only narrow. Writes `reports/composition_report.md`; exit 1 on conflicts. |

## Extraction and comparison helpers

| Script / file | Purpose |
|---|---|
| `ig_raw.py IGDIR OUT.json` | Extracts the IG field tables (IGDIR: `review-1.1/inputs/implementation_guides`). |
| `raw.json` | Its output, the extracted IG tables. |
| `ig_map.py` | IG headings → classes, IG keys → property names (shared with the docs bootstrap). |
| `schema_index.py` | Indexes the 1.1 JSON Schemas. |
| `schema_compare.py [SCHEMAS]` | Compares workbook rows with the schemas (default `review-1.1/inputs/json_schemas`); a divergence opens the row. |
| `schema_report.py [OUT.md]` | Divergence report (default `reports/schema_comparison.md`). |

## History: population and decision scripts, in order

```
populate.py → schema_compare.py → apply_d46 → apply_cotypes_patterns → apply_geo
→ apply_d52 → apply_d53 → apply_d54 → apply_d55 → apply_d56
→ apply_review_batch1 → apply_review_batch1b
→ apply_d57 → apply_d58 → apply_d59 → apply_d60 → apply_d61 → apply_d62
→ apply_d63 → apply_d64 → apply_d65 → apply_d66
→ apply_review_batch2 → apply_review_batch3
→ apply_d67 → apply_d68 → apply_d69 → apply_d70 → apply_d71 → apply_d72 → apply_d75
→ apply_align20_a_names → apply_align20_b_values → apply_align20_c_core → apply_align20_d_ddds
→ apply_align20_e_manifest → apply_align20_f_skos → apply_align20_g_profiles
→ apply_align20_h_rollback → apply_align20_i_names → apply_align20_j_vocab → apply_align20_k_dimension
→ apply_align20_l_statistics → apply_align20_m_optional_core → apply_align20_n_records → apply_align20_n_parts → apply_align20_n_dataset_part → apply_align20_n_nested_parts → apply_align20_n_part_properties → apply_align20_n_part_discriminator → apply_align20_n_part_types_check → apply_align20_o_standalone
→ catalogue_widest.py → compose_check.py → wb_build.py
```

The decision each `apply_dNN.py` carries out is row DNN of the Decision Sheet (`../decisions/`); the review batches
carry out findings of `reports/REVIEW_REPORT_2026-12-02.md` and write `reports/review_batch*_changes.md`. The
`apply_align20_*` scripts (decision D87) align the model with the CDIF 2.0 schemas, one group each, from the
classification in `../align-2.0/`; `align20.py` is their shared helper.

> **Do not run these on the current CSVs.** Each expects the state left by its predecessor; running one again applies
> its decision twice. To replay the history, start from `populate.py` in a fresh copy.

## Adding a decision

Back up `workbook_src/`, write `apply_dNN.py` (docstring: decision, predecessor), run it, then the two scripts above,
`wb_build.py`, `docs_tools/check_docs.py` and `python3 -m generator`; add it to the order above.
