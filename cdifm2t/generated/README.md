# `generated/` – output of a cdifm2t run

A committed snapshot of everything cdifm2t generates from the model release in `tests/data/cdif-model.xmi`
(CDIF 2.0, toolkit branch `toolkit-align-2.0-d94`, D87 groups A–N, D93, D94), with the reports and the test results of the same run. These
files are **generated: do not edit them by hand**. To change them, change the specification and the tool, then
regenerate them (see below).

- Run: 17 Dec 2026
- cdifm2t: 0.1.0
- Specification: 0.18
- Model: CDIF 2.0, `cdif-model.xmi` SHA-256 `815314c9…a9889af3b`
- Toolkit: branch `toolkit-align-2.0-d94` (D87, D94), used for the 1.1 comparison and the toolkit tests

**Result of the run.**

| Check | Result |
| --- | --- |
| Generator | 83 files written; no errors; 14 warnings (rules the Pydantic models leave to SHACL) |
| Differences from the previous output (CDIF 2.0, D93 and JS-14, 16 Dec 2026) | listed by requirement in `reports/divergence_vs_previous.md`: D94, the 2.0 changes of 16 Dec. Every URI value (schema:url, schema:contentUrl, the URI alternative of time:hasTRS, dcterms:relation and a variable's schema:url) has a scheme: `patterns:AbsoluteUri`, pattern `^[a-zA-Z][a-zA-Z0-9+.-]*:[^\s]*$`, beside the xsd:anyURI lexical pattern. A dataset's schema:conditionsOfAccess (Core) may be an ODRL Offer (`unions:LabeledLinkOrOfferOrString`); odrl:Offer is an open class, a stub checking its Type values and identity only (JS-13), and the contexts that include it bind `odrl`. A labelled link requires schema:url; schema:affiliation of a person is an array; dqv:isMeasurementOf is a single value |
| Comparison with CDIF 1.1 | 920 rows, all matched in the toolkit's `divergence.csv`. Schema 676/676, shacl 39/39, profile 205/205. 5 rows of `divergence.csv` are a toolkit finding (`schema:query-input`) |
| Test suite (with the toolkit) | 504 passed, 0 failed, 0 skipped |
| ruff, mypy on the tool | clean |
| Generated Pydantic package | `mypy --strict` and ruff clean; installs with pip into a fresh environment; 47 of 47 record checks as expected |

## Files per profile

The profiles are cdifCore, cdifDiscovery, cdifManifest, cdifDataDescription, cdifDataStructure, cdifConceptScheme and
cdifCodelist.

| File | Content |
| --- | --- |
| `<profile>.schema.json` | open JSON Schema (2020-12) of the profile: one `$defs` entry per class, narrowed properties, rules (JS-01 to JS-09) |
| `<profile>.entry.schema.json` | JSON Schema entry point, open world (D88): `allOf` of the profile's schema alone; the profile stands alone (D93). Validate records against this file (JS-10) |
| `<profile>.unselected.schema.json` | unselected-properties report (D88, JS-12): its errors list the properties no CDIF profile selects and undeclared profile content (D91), for review; not a validity test |
| `<profile>.shacl.ttl` | open SHACL shapes graph: class, property and rule shapes (SH-01 to SH-09) |
| `<profile>.entry.shacl.ttl` | SHACL entry graph: import of the profile's shapes graph, closed shapes with `sh:severity sh:Info` (the unselected-properties report, D88, with undeclared profile content, D91), one-root constraints (SH-10). Validate against this graph together with the shapes graphs it imports, with Info results allowed |
| `<profile>.context.jsonld` | JSON-LD context with the model's prefixes (CTX-01) |

## Files per composite profile

The composite profiles (D93) are CoreDiscovery, DiscoveryDataDescription, DiscoveryDataDescriptionStructure and
cdifComplete. A record of a composite satisfies every member profile.

| File | Content |
| --- | --- |
| `<composite>.entry.schema.json` | JSON Schema entry point: `allOf` of the members' profile schemas and the composed rules (JS-10, RT-04) |
| `<composite>.unselected.schema.json` | unselected-properties report relative to the members (D88, D91, JS-12) |
| `<composite>.entry.shacl.ttl` | SHACL entry graph `<entryIri>/shapes/entry`: imports of the members' shapes graphs, closed shapes of severity `sh:Info`, one-root constraints, composed-rule shapes (SH-10) |
| `cdif_models/<composite>.py` | Pydantic module without classes: composition, roots, composed rules and review data for `validate_entry` (PY-10) |

## Shared files and folders

| Path | Content |
| --- | --- |
| `entrypoints.json` | index of the entry points: conformance IRI, files, roots and shapes graphs per profile; same structure as the toolkit's reference set |
| `composites.json` | index of the composite profiles: members, entry IRI, conformance IRIs, files, roots and shapes graphs; same structure as the toolkit's reference set (D93) |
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
