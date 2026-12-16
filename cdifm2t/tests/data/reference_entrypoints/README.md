# `tests/data/reference_entrypoints/` – reference entry points

The toolkit's reference entry points for model release CDIF 2.0 (`out/entrypoints/` of the toolkit, branch `toolkit-align-2.0`, D87), written by the
model generator independently of cdifm2t. `tests/test_entry_points.py` compares the entry points cdifm2t generates
with these files:
- **JSON Schema:** JSON equality, apart from description texts and composed-rule members; the unselected properties
  reports apart from description texts.
- **SHACL:** RDF graph isomorphism, apart from comments, the Q-27 shape and composed-rule shapes.

`tests/test_profiles.py` takes the expected reach of each profile from the closed entries of the unselected reports. Do not edit; replace them as a whole with
a new release.

| File | Purpose |
| --- | --- |
| `entrypoints.json` | index: per profile its conformance IRI, dependencies, entry files, profile schemas, roots, shapes graphs, title, unselected report, version |
| `<profile>.entry.schema.json` | JSON Schema entry point of the profile, open world (D88) (7 files) |
| `<profile>.unselected.schema.json` | unselected properties report: the closed check, not a validity test (D88) (7 files) |
| `<profile>.entry.shacl.ttl` | SHACL entry graph of the profile (7 files) |

Profiles: cdifCore, cdifDiscovery, cdifManifest, cdifDataDescription, cdifDataStructure, cdifConceptScheme,
cdifCodelist.
