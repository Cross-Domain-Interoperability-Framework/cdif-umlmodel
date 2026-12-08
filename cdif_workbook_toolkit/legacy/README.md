# `legacy/` – earlier builder (reference only)

`build_workbook_literals.py` is the workbook builder used before 1 Dec, when the content was kept as Python literals.
`../wb_migrate.py` moved that content into `../workbook_src/*.csv`; since then the CSVs are the source and
`../wb_build.py` the builder. Kept for traceability; not run (it contains absolute paths of the original workspace).
