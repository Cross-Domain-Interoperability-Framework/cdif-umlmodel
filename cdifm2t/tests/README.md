# `tests/` – test suite

pytest suite of the tool. Each test module cites the requirement IDs it checks, and `tools/traceability.py` collects
these citations.

```bash
pytest                                   # 452 tests; 3 skip without the toolkit
CDIF_TOOLKIT=<toolkit release> pytest    # adds the rule grammar parity test and the comparison with 1.1
```

Environment variables:
- `CDIF_MODEL`: another `cdif-model.xmi` (default `data/cdif-model.xmi`).
- `CDIF_REFERENCE`: another reference entry point folder (default `data/reference_entrypoints/`).
- `CDIF_TOOLKIT`: a toolkit release, for the tests that need it.

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package marker (relative imports of `conftest`) | |
| `conftest.py` | shared paths (`MODEL`, `REFERENCE`, `SPEC`) and the session fixture `model` (the resolved model) | |
| `test_reader.py` | reading the XMI; rejecting items outside IS section 2 | RM-01, GEN-06 |
| `test_resolve.py` | classifier kinds, properties, keys, multiplicity, embedding, Type values, identity as the IS defines them | RM-02 to RM-05, RM-09 |
| `test_text.py` | rST comments and their plain-text form, including backslash escapes | RM-08, TXT-01 to TXT-03 |
| `test_rules.py` | rules parsed with the reference grammar and placed on their classes | RM-07 |
| `test_profiles.py` | profile scope, profiles standing alone, the composite profiles read from `CDIFComposites`, and the entry-point reach (equal to the reference for all 7 profiles and 4 composites, D93) | RM-06, RM-10 |
| `test_rule_grammar.py` | the vendored grammar's hash; parity with the toolkit's file when `CDIF_TOOLKIT` is set; the D90 constructs parse | GEN-05 |
| `test_independence.py` | the tool reads only the XMI and imports nothing of the model generator | GEN-01, GEN-04, RM-12 |
| `test_determinism.py` | the same XMI gives byte-identical output | NF-03, RM-11 |
| `test_entry_points.py` | generated entry points and unselected properties reports of the profiles and composites equal (JSON) or isomorphic (RDF) to the reference set; profile entry points stand alone, composite entry points compose their members (D93); agreed additions; an unknown key passes the entry schema, is reported by the unselected report and gives only `sh:Info` results (D88) | JS-10, JS-12, SH-10, Q-27 |
| `test_rule_fixtures.py` | every instance of the 29 rule fixtures, through the generated JSON Schema subschema, SHACL rule shape and Pydantic rule data | RT-01 to RT-12, TST-08 |
| `test_recursive_parts.py` | D89: the recursive properties per profile; Core reports nothing on package parts or on Dataset-typed files in a bundle; Manifest validates a 4-deep part tree with pyshacl's default depth and still reports a missing licence at level 3 and an empty name; D90: files inside a download bundle are not dataset parts (scope R-MF-15), a dataset or part with parts not typed Collection is reported (R-MF-16, R-MF-17), a part without `@id` is reported once, on the part | SH-03, SH-04, SH-07, RT-08, RT-13 |
| `test_artifacts.py` | the files the command line writes: meta-schema and SHACL-for-SHACL validity, `entrypoints.json`, contexts, rule coverage, the 29 records in JSON Schema and SHACL, determinism | TST-03, TST-05 to TST-07, NF-03 |
| `test_pydantic.py` | the generated package: layout, imports, `mypy --strict`, ruff, the 29 records through `validate_entry`, round trip, load/open models, rule errors, unselected properties as `CdifUnselectedWarning` and `unselected_properties` (D88), duplicate `@id`, helpers, descriptions, three-valued rule logic, naming | PY-01 to PY-19, TST-07, TST-10, Q-29 |
| `test_reports.py` | run report, unmapped elements, complete trace, previous-run diff, run time | REP-01, REP-02, REP-04, REP-06, REP-07, NF-04 |
| `test_compare_1_1.py` | the comparison with 1.1 reproduces the toolkit's `divergence.csv` rows, and reads the generated side from the output (skipped without `CDIF_TOOLKIT`) | TST-04, CMP-01 to CMP-04, REP-05 |

| Folder | Purpose |
| --- | --- |
| [`data/`](data/) | the model release under test and the toolkit's reference entry points |
