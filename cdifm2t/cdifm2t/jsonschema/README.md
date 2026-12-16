# `cdifm2t/jsonschema/` – JSON Schema writer

Writes, per profile, the open profile schema, the entry point (open world, D88) and the unselected properties report
(spec section 4, JSON Schema 2020-12). File names, `$id`s and the `$defs` naming follow the toolkit's reference set.

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package marker | |
| `common.py` | shared pieces: the dialect URI, the `idRef`, `typedLiteral` and scalar helper schemas, `ref()`, and `dump()` with stable key order and formatting | JS-01, JS-02, JS-11 |
| `profile.py` | `<profile>.schema.json` (details below) | JS-01 to JS-09, JS-04a, CTX-03 |
| `entry.py` | `<profile>.entry.schema.json`: `allOf` of the profile schemas of the `dependsOn` closure and composed rules on root classes (RT-04), open world (D88); `<profile>.unselected.schema.json`: the unselected properties report, the closed check of IS 7.3 (`closed-<class>` entries over the reach), not a validity test (D88) | JS-10, JS-12 |

`profile.py` builds:
- one `$defs` entry per class in scope (`entry_classes`: the selection, roots, rule places and the reach);
- the selected and narrowed properties (`selected`, `effective`);
- value forms (single, array, single-or-array, `@list`), references and union alternatives;
- route-only properties (JS-04a);
- rules as `allOf` members and notes;
- examples;
- the `@context` schema (CTX-03).

`profile_schema()` returns the schema together with the rule coverage rows.

The tests compare the entry points and unselected reports with `tests/data/reference_entrypoints/` (`tests/test_entry_points.py`). They
validate the profile schemas against the meta-schema, and validate the test records through the entry points
(`tests/test_artifacts.py`).
