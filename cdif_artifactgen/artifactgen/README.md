# `artifactgen/`: CDIF artifact generator (prototype)

Writes the CDIF JSON Schema, SHACL and Pydantic profile artifacts **directly from the resolved workbook model**, without
reading the XMI (option D of the direction comparison, with D86 option c). Exploratory: it informs D86 and decides nothing.
Specification: `reports/Artifact_specification_draft.md`, revision 1 (Dec 13, 2026), which brings in the prototype's assumptions and findings as marked changes R1-1 to R1-21 (section 13); `reports/Artifact_specification_draft_rev1.diff` shows them against the Dec 10 draft. Where the report names an assumption (A) or finding (F), section 13 of the specification gives the change that takes it up.

```bash
python3 -m artifactgen                    # writes out/artifacts/ (about 10 s), compares with 1.1, writes the reports
python3 -m artifactgen --no-compare       # artifacts only (about 1 s)
python3 -m pytest -q artifactgen/tests    # conformance tests, section 11 (about 35 s)
```

Needs `rdflib`, `docutils` (existing code), `jsonschema`, `pyshacl`, `pydantic` (v2). The test of the CDIF 2.0 composite examples reads them with `git show origin/main:...` from a metadataBuildingBlocks checkout: set `CDIF_MBB` to its folder (else a sibling folder of a parent is tried; skipped if none is found).

## Output (`out/artifacts/`)

| File | Content |
| --- | --- |
| `<profile>.schema.json` | JSON Schema 2020-12 profile artifact, open (D82 (3)) |
| `<profile>.shacl.ttl` | SHACL shapes graph `<conformsTo>/shapes`, open; `schema:Dataset` shapes and rules skip catalog records and package parts (D59 (1), D89); a recursive property (`schema:hasPart` on the part types, `skos:broader` ...) checks only its values' types, each value having its own target shape (D89), as does a value class with a target shape of its own (D90); a scope rule (R-MF-15) narrows the class's targets: files inside a download bundle are not dataset parts (D90) |
| `models/<profile>.py`, `models/cdif_runtime.py` | Pydantic v2 modules; `validate(document, composed=...)` |
| `<profile>.entry.*`, `entrypoints.json` | the D75 entry points, written by `generator/divergence/entrypoints.py` (unchanged), so the folder validates as is; a profile's entry point applies the profile alone (D93: profiles stand alone); open world (D88): the SHACL closed shapes report unselected properties, and undeclared profile content (D91), as `sh:Info` |
| `<composite>.entry.*`, `<composite>.unselected.schema.json`, `composites.json` | the entry points of the composite profiles (D92: CoreDiscovery, DiscoveryDataDescription, DiscoveryDataDescriptionStructure, cdifComplete), from the same module: the conjunction of the members; composition belongs to them (D93) |
| `<profile>.unselected.schema.json` | the unselected-properties report (D88), from the same module: its errors list the properties no CDIF profile selects, for a reviewer, and (D91) the undeclared profile content: each property another CDIF profile selects but none of the entry point's profiles does (`{"not": {}}` with a description naming the selecting profiles), e.g. `schema:variableMeasured` in a Core record; not a validity test |
| `artifact_report.md` | the prototype report: per-profile counts, rules per target, the test-record matrix, assumptions A1–A12, findings F1–F10 |
| `artifact_divergence.md`, `.csv` | every difference from the 1.1 artifacts, each looked up in `out/divergence.csv` with its decision refs |
| `rule_coverage.csv`, `artifact_trace.csv`, `coverage.json` | rule copies per target; origin of every artifact element; coverage problems |

## Modules

| Module | Role |
| --- | --- |
| `resolved.py` | the resolved model (section 3) as a typed view over `generator.load.Workbook`: classes with role, Type values, identity; flattened properties with key, IRI, alternatives and embedding; profiles with the narrowed selection; all 90 rules parsed (workbook, recommended, range, conformance). The writers read only this. |
| `docs.py` | documentation parts per element (D26, D79), from `generator/comments.py` on the in-memory model; rST to plain text |
| `plan.py` | what one profile artifact contains: selected classes, reach, stubs (A3), gaps (A2), rule placement (D84 (3)); shared by the three writers |
| `jsonschema_writer.py`, `shacl_writer.py`, `pydantic_writer.py` | sections 4 to 9 per target, each with its rule translator (section 7) |
| `turtle.py` | deterministic Turtle output |
| `runtime/cdif_runtime.py` | shared Pydantic base models and rule helpers, copied next to the generated modules |
| `compare.py` | test 1 (coverage) and test 6 (artifacts against the workbook: each profile alone, each composite's members composed (D93); and against 1.1 via `generator/divergence/artifacts.py`, each profile composed as in 1.1, `CHAIN_1_1`) |
| `harness.py` | validates a record through an entry point, a profile's (the profile alone, D93) or a composite's (each member, D92), with each target (tests 3 to 5); `unselected(profile, record)` lists the properties no CDIF profile selects (D88), `undeclared(profile, record)` the undeclared profile content with the selecting profiles (D91) |
| `report.py` | `artifact_report.md` |
| `tests/` | `records.py` (test records and counter-examples), `test_conformance.py` |
