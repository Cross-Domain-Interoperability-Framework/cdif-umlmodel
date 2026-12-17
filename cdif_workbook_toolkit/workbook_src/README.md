# `workbook_src/` – the source of the model content

The eleven CSV files are **the source of the CDIF UML model** (D27): every class, property, union, enumeration, pattern,
profile selection and rule. They are edited by hand (through the workbook, see below) or by script (`../extract/apply_*.py`).
The column definitions are in `../wb_schema.py` (`SHEETS`).

| File | Workbook sheet | One row per |
|---|---|---|
| `namespaces.csv` | Namespaces | Vocabulary or reserved package: prefix, IRI, XMI prefix and namespace, pinned source release and file, PackageInformation texts (D31, D48, D65) |
| `profiles.csv` | Profiles | Profile: ID, IRI, Depends on, Profile root(s), repeatable value form, PackageInformation texts (D12, D65, D66, D75) |
| `composites.csv` | Composites | Composite profile (D92): ID, title, the member profiles (each member's dependencies included), the entry IRI; reference entry points only, not in the XMI |
| `classes.csv` | Classes | Universe class: package, Kind (class, datatype, enumeration, union), Abstract, Specializes, Type values (@type, D40), Co-types (D18), Identity (D38) |
| `properties.csv` | Properties | Property of a class: value type, embedding, multiplicity, ordering, Maps to (DDI-CDI), Min/Max value (D66), 1.1 key, the IG and schema texts as found |
| `property_catalogue.csv` | Property catalogue | Property IRI: serialized key, widest type and max (derived, D63), rationale for a range outside the source vocabulary (D15, D24) |
| `unions.csv` | Unions | Alternative of a union class: name, type, embedding (U1–U11, D73) |
| `enumerations.csv` | Enumerations | Literal: name and serialized value (D23) |
| `patterns.csv` | Patterns | Pattern type: base type and regex (D36, D63) |
| `profile_selection.csv` | Profile selection | Class or property a profile selects, with requirement and narrowing (D12, D57, D75) |
| `rules.csv` | Rules | Cross-property rule in the rule grammar (D22), with severity |

## Rules for editing

- Edit the CSVs through the workbook (`../wb_build.py` → edit → `../wb_export.py`) or with a script; never edit
  computed columns (they are not in the CSVs).
- Every row has a **Status** (open, agreed, decided, from IG, dropped). Dropped rows stay for traceability; every
  generator and check ignores them.
- After any change run, from the folder above: `extract/catalogue_widest.py`, `extract/compose_check.py`,
  `wb_build.py`, `docs_tools/check_docs.py … all` and `python3 -m generator`.
- Review changes with `git diff workbook_src/`.
