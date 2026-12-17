# `cdifm2t/jsonschema/` – JSON Schema writer

Writes, per profile, the open profile schema, the entry point (open world, D88) and the unselected properties report,
and per composite profile its entry point and report (D93) (spec section 4, JSON Schema 2020-12). File names, `$id`s and the `$defs` naming follow the toolkit's reference set.

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package marker | |
| `common.py` | shared pieces: the dialect URI, the `idRef`, `typedLiteral` and scalar helper schemas, `ref()`, and `dump()` with stable key order and formatting | JS-01, JS-02, JS-11 |
| `profile.py` | `<profile>.schema.json` (details below) | JS-01 to JS-09, JS-13, JS-14, CTX-03 |
| `entry.py` | `<profile>.entry.schema.json`: `allOf` of the profile's schema alone, or of a composite's member schemas plus composed rules on root classes (RT-04, D93), open world (D88); `<profile>.unselected.schema.json`: the unselected properties report, the closed check of IS 7.3 (`closed-<class>` entries over the reach), not a validity test (D88) | JS-10, JS-12 |

`profile.py` builds:
- one `$defs` entry per class the profile checks (`entry_classes`: the selection, roots and rule places; D93);
- the selected and narrowed properties (`selected`, `effective`);
- value forms (single, array, single-or-array, `@list`), references and union alternatives;
- a stub entry (Type values and identity only) per class a selected property leads to that the profile does not
  select (JS-13, D93; JS-04a's route-only properties are removed);
- `$defs/walk` for the selected classes no selected property leads to (`unreached`), applied to every node carrying
  their Type values (JS-14, D93);
- rules as `allOf` members and notes;
- examples;
- the `@context` schema (CTX-03).

`profile_schema()` returns the schema together with the rule coverage rows.

The tests compare the entry points and unselected reports with `tests/data/reference_entrypoints/` (`tests/test_entry_points.py`). They
validate the profile schemas against the meta-schema, and validate the test records through the entry points
(`tests/test_artifacts.py`).
