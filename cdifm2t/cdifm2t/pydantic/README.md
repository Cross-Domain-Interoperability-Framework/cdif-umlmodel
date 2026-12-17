# `cdifm2t/pydantic/` – Pydantic writer

Writes the package `cdif_models/` (spec section 6):
- one self-contained module per profile;
- one module without classes per composite profile (`CompositeModule`: composition, roots, composed rules and review
  data for `validate_entry`, D93);
- the shared runtime `_runtime.py`;
- `__init__.py`, `py.typed`, and a `pyproject.toml` at the top of the output (package version = model release + patch,
  PY-17).

The generated code passes `mypy --strict` and ruff (PY-09); `tests/test_pydantic.py` checks both.

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package marker | |
| `writer.py` | `ProfileModule`, `CompositeModule` and `write_package()` (details below) | PY-01 to PY-19, Q-29 |
| `compile.py` | turns a rule AST into the data form the runtime interprets: paths resolved against the model, CURIEs expanded to all forms. Inverse paths and `is a value of` raise `GraphOnly` (left to SHACL) | PY-06, RT-09 |
| `_runtime.py` | **hand-written**, copied unchanged into every generated package (details below) | PY-02 to PY-19 |

`ProfileModule` (in `writer.py`) generates one module:
- class names from UML, with a collision check;
- field names in snake_case, with CURIE aliases;
- value types and discriminated unions; a stub class (Type values and identity only) per class a selected property
  leads to that the profile does not select (JS-13, D93);
- `WALK`, the selected classes no selected property leads to, which `load` applies to every node carrying their Type
  values (JS-14, D93);
- identity and Type value fields;
- co-type validators (Q-30);
- one rule validator per placed rule;
- the data tables `RULES`, `COMPOSED`, `CLOSED`, `ROOTS` and `PREFIXES`;
- `Root`, `load()` and `validate()`.

`write_package()` writes the package and returns its files, the rule coverage rows, notes and warnings.

`_runtime.py` holds:
- the value types `IdRef`, `LangString`, `TypedLiteral` and `ListValue[T]`;
- the callable `@type` discriminator;
- the rule interpreter (three-valued logic, references followed through the record);
- the record-level checks, the unselected properties report (D88: warnings, not errors) and the `@context` check;
- `load`, `validate_entry`, `unselected_properties`, `as_list`, `resolve`, `EntryError`, `CdifRuleWarning` and
  `CdifUnselectedWarning`.

`_runtime.py` is part of the generated package, not of the tool's own logic. Change it only together with a
specification change; it must stay free of imports other than Pydantic and the standard library.
