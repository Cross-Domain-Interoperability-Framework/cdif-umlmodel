# `generated/` – output of a cdifm2t run

A committed snapshot of everything cdifm2t generates from the model release in `tests/data/cdif-model.xmi`
(CDIF 2.0, toolkit branch `toolkit-align-2.0`, D87 groups A–N), with the reports and the test results of the same run. These
files are **generated: do not edit them by hand**. To change them, change the specification and the tool, then
regenerate them (see below).

- Run: 16 Dec 2026
- cdifm2t: 0.1.0
- Specification: 0.13
- Model: CDIF 2.0, `cdif-model.xmi` SHA-256 `6601fc80…f105571b`
- Toolkit: branch `toolkit-align-2.0` (D87), used for the 1.1 comparison and the toolkit tests

**Result of the run.**

| Check | Result |
| --- | --- |
| Generator | 59 files written; no errors; 6 warnings (rules the Pydantic models leave to SHACL) |
| Differences from the previous output (CDIF 2.0, groups A–N, 16 Dec 2026) | listed by requirement in `reports/divergence_vs_previous.md`: group N item 7 (package part types: Dataset, CreativeWork, ImageObject, VideoObject, AudioObject, DigitalDocument, SoftwareSourceCode, Map; no longer MediaObject or DataDownload) and the identifier `@id` description |
| Comparison with CDIF 1.1 | 905 rows, all matched in the toolkit's `divergence.csv`. Schema 670/670, shacl 38/38, profile 197/197. 5 rows of `divergence.csv` are a toolkit finding (`schema:query-input`) |
| Test suite (with the toolkit) | 423 passed, 0 failed, 0 skipped |
| ruff, mypy on the tool | clean |
| Generated Pydantic package | `mypy --strict` and ruff clean; installs with pip into a fresh environment; 32 of 32 record checks as expected |

## Files per profile

The profiles are cdifCore, cdifDiscovery, cdifManifest, cdifDataDescription, cdifDataStructure, cdifConceptScheme and
cdifCodelist.

| File | Content |
| --- | --- |
| `<profile>.schema.json` | open JSON Schema (2020-12) of the profile: one `$defs` entry per class, narrowed properties, rules (JS-01 to JS-09) |
| `<profile>.entry.schema.json` | closed JSON Schema entry point: `allOf` of the profile schemas of the `dependsOn` closure plus the closed check. Validate records against this file (JS-10) |
| `<profile>.shacl.ttl` | open SHACL shapes graph: class, property and rule shapes (SH-01 to SH-09) |
| `<profile>.entry.shacl.ttl` | SHACL entry graph: imports of the shapes graphs, closed shapes, one-root constraints (SH-10). Validate against this graph together with the shapes graphs it imports |
| `<profile>.context.jsonld` | JSON-LD context with the model's prefixes (CTX-01) |

## Shared files and folders

| Path | Content |
| --- | --- |
| `entrypoints.json` | index of the entry points: conformance IRI, dependencies, files, roots and shapes graphs per profile; same structure as the toolkit's reference set |
| `pyproject.toml` | package metadata of the generated Pydantic package `cdif-models` 2.0.0, with its mypy and ruff settings; `pip install generated/` installs it |
| [`cdif_models/`](cdif_models/) | the Pydantic package |
| [`scope/`](scope/) | scope manifests: what each profile contains, as the tool resolved it |
| [`reports/`](reports/) | run report, unmapped elements, rule coverage, trace, Pydantic notes, divergence from the previous run and from 1.1 |
| [`test-results/`](test-results/) | logs of the tests and checks run against this output |

## Regenerating

From the repository root:

```bash
python -m cdifm2t --model tests/data/cdif-model.xmi --out generated --previous <copy of the old generated/>
python tools/compare_1_1.py --toolkit <toolkit release> --out generated
CDIF_TOOLKIT=<toolkit release> pytest --junitxml=generated/test-results/pytest-junit.xml
```

Then restore the README files of `generated/` and its subfolders. The tool does not write them. Keep a copy of the
old folder for `--previous`.

The diff ignores `reports/` but not these README files, so it lists them as added or removed unless they are in both
folders.
