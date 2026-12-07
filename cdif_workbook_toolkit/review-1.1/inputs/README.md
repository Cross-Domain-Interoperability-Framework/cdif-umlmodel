# `review-1.1/inputs/` – the CDIF 1.1 files that were compared

The published CDIF 1.1 files as reviewed in November 2026, unchanged. Third-party material from the CDIF project;
confirm its licence before redistributing this folder publicly. Context, findings and reports: `../README.md`.

| Folder | Content | Used by |
|---|---|---|
| `implementation_guides/` | The seven implementation guides (Markdown) | the review reports; `extract/ig_raw.py`, `docs_tools/bootstrap_profiles.py` |
| `json_schemas/` | The seven `*StructuredSchema.json` files | the review reports; `extract/schema_compare.py`, `extract/apply_review_batch2.py` (defaults) |
| `shacl/` | The seven `*Rules.shacl` files (`conceptSchemeRules.shacl` is empty as published) | the SHACL report (03) |
| `model/cdif-universe.xmi` | The draft Universe UML model | reports 06, 07 |
