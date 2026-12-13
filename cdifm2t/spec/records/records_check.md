# Test instance check against the reference entry points

Only the parts that exist now are checked: the closed JSON Schema entries and root, the closed SHACL shapes and the singleRoot constraint. "pending" = the expected rejection comes from the profile artifacts, which cdifm2t will generate.

30 checks, 0 mismatches.

| Instance | Entry point | Kind | JSON Schema expected | closed check | SHACL expected | closed shapes | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R-cl-05 | cdifCodelist | invalid | pass | pass | Violation | conforms | pending |
| R-core-02 | cdifCore | invalid | fail | pass | Violation | conforms | pending |
| R-core-08 | cdifDiscovery | invalid | fail | pass | Violation | conforms | pending |
| R-core-11-string | cdifCore | invalid | fail | fail | Violation | conforms | ok |
| R-cs-04 | cdifConceptScheme | invalid | pass | pass | Violation | conforms | pending |
| R-dd-01 | cdifDataDescription | invalid | fail | pass | Violation | conforms | pending |
| R-dd-09 | cdifDataStructure | invalid | fail | pass | Violation | conforms | pending |
| R-ds-01 | cdifDataStructure | invalid | fail | pass | Violation | conforms | pending |
| R-ds-04 | cdifDataStructure | invalid | fail | pass | Violation | conforms | pending |
| R-mf-01 | cdifManifest | invalid | fail | pass | Violation | conforms | pending |
| V-codelist | cdifCodelist | valid | pass | pass | conforms | conforms | ok |
| V-combined-disc-dd | cdifDiscovery | valid | pass | pass | conforms | conforms | ok |
| V-combined-disc-dd | cdifDataDescription | valid | pass | pass | conforms | conforms | ok |
| V-conceptscheme | cdifConceptScheme | valid | pass | pass | conforms | conforms | ok |
| V-core | cdifCore | valid | pass | pass | conforms | conforms | ok |
| V-datadescription | cdifDataDescription | valid | pass | pass | conforms | conforms | ok |
| V-datastructure | cdifDataStructure | valid | pass | pass | conforms | conforms | ok |
| V-discovery | cdifDiscovery | valid | pass | pass | conforms | conforms | ok |
| V-manifest | cdifManifest | valid | pass | pass | conforms | conforms | ok |
| X-dd-violates-core | cdifDataDescription | invalid | fail | pass | Violation | conforms | pending |
| X-empty-cdifCodelist | cdifCodelist | invalid | fail | pass | conforms | conforms | pending |
| X-empty-cdifConceptScheme | cdifConceptScheme | invalid | fail | pass | conforms | conforms | pending |
| X-empty-cdifCore | cdifCore | invalid | fail | pass | conforms | conforms | pending |
| X-empty-cdifDataDescription | cdifDataDescription | invalid | fail | pass | conforms | conforms | pending |
| X-empty-cdifDataStructure | cdifDataStructure | invalid | fail | pass | conforms | conforms | pending |
| X-empty-cdifDiscovery | cdifDiscovery | invalid | fail | pass | conforms | conforms | pending |
| X-empty-cdifManifest | cdifManifest | invalid | fail | pass | conforms | conforms | pending |
| X-two-roots | cdifDataDescription | invalid | fail | fail | Violation | Violation | ok |
| X-unknown-nested | cdifDataDescription | invalid | fail | fail | Violation | Violation | ok |
| X-unknown-root | cdifDataDescription | invalid | fail | fail | Violation | Violation | ok |
