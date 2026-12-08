# `docs_tools/` – documentation reader, checker and bootstrap

Tools for the rST documentation in `../docs/` (D43). Run from the folder above.

| Script | Purpose | Use |
|---|---|---|
| `docs_reader.py` | Reads the rST files into sections per element; the interface the generator uses for ownedComments (Stage 5). | imported |
| `check_docs.py` | Checks the docs against the workbook: missing files, classes without a Definition, structure; prints example comment bodies. | `python3 docs_tools/check_docs.py CDIF_profile_workbook.xlsx docs PROFILE\|all [element …]` |
| `bootstrap_docs.py` | One-time (D43): initial docs of the Data Structure profile from the IG, the workbook and the earlier model. | history |
| `bootstrap_package.py` | One-time: a profile package's index.rst from its IG. | history |
| `bootstrap_profiles.py` | One-time: initial docs of the other profiles; only adds to existing files. | `python3 docs_tools/bootstrap_profiles.py WORKBOOK review-1.1/inputs/implementation_guides docs` |

The bootstrap result is described in `../reports/docs_bootstrap_report.md`. Bootstrapped text carries a
`.. bootstrap:` line until reviewed.
