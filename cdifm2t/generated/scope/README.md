# `generated/scope/` – scope manifests

One JSON file per profile (RM-10): the profile as cdifm2t resolved it from the model. The other artifacts are built
from this scope, and the 1.1 comparison takes profile membership from it.

| File | Content |
| --- | --- |
| `cdifCore.scope.json` | scope of cdifCore |
| `cdifDiscovery.scope.json` | scope of cdifDiscovery |
| `cdifManifest.scope.json` | scope of cdifManifest |
| `cdifDataDescription.scope.json` | scope of cdifDataDescription |
| `cdifDataStructure.scope.json` | scope of cdifDataStructure |
| `cdifConceptScheme.scope.json` | scope of cdifConceptScheme |
| `cdifCodelist.scope.json` | scope of cdifCodelist |

Each manifest holds:
- the profile's conformance IRI, roots, value form and composition (the profile, then its `dependsOn` closure);
- the selected classes with their selected properties: key, multiplicity and narrowing;
- the rules placed in the profile;
- the reach of the entry point (IS 7.3).
