# Test instance set (Q-15, TST-05 to TST-07)

Draft for review with the CDIF authors, 10 Dec 2026. Model release CDIF 1.1; moved to CDIF 2.0 (D87) on 15 Dec 2026 (spec 0.13): conformance IRIs `/2.0`, `schema:license` as an array, `schema:name` in place of `cdif:name` on variables. Each changed record says so at the end of its `why`. The design-time reports below are of the 1.1 release.

The model has no complete example records: its 18 code blocks are fragments or templates, and the 1.1 Implementation Guides hold fragments only. The records here are therefore written from the model: required properties of each profile's composition, profile narrowings and every violation rule of the profile.

## Contents (`records/<id>.json`)

| Group | Instances | Purpose |
| --- | --- | --- |
| `V-*` valid | 7 minimal records (one per profile) + `V-combined-disc-dd` + `V-core-creator-array` (an ordered property as a plain array, D85) | must pass every entry point they declare (TST-06, TST-05 (2)) |
| `X-*` entry-point cases | `X-dd-violates-core`, `X-discovery-violates-core`, `X-variablemeasured-string`, `X-unknown-root`, `X-unknown-nested`, `X-undeclared-content`, `X-two-roots`, `X-empty-<profile>` (7) | the behavioural cases of TST-05; since D88 the two `X-unknown-*` records are accepted (unknown properties are reported for review, not rejected), and since D91 `X-undeclared-content` (undeclared profile content, reported for review); since D93 a record that breaks one member of a composite is accepted by the other member, which stands alone, and rejected by the composite |
| `R-*` rule counter-examples | 10, each a valid record with one rule broken, + `R-core-creator-empty-list` (an ordered property with no value, D85) | must be rejected (TST-06) |

Each file: `entryPoints` (where it is checked: profiles and, since D93, composite profiles), `expect` per entry point (`jsonSchema` pass/fail, `shacl` conforms/Violation/Warning, `pydantic` ok/error/warning), `covers` (test cases, rules, decisions), `why`, `document` (the JSON-LD record with an inline prefix context, CTX-01).

## What has been checked

| Check | When | Result |
| --- | --- | --- |
| Against the toolkit's reference entry points: closed JSON Schema entries and root, closed SHACL shapes, singleRoot | design time, before the writers existed (`records_check.md`) | 30 checks, 0 mismatches; 17 then pending on the profile artifacts |
| Against the fixture rule shapes of every rule in each entry point's composition | design time (`records_rules_check.md`) | 220 checks, 0 mismatches |
| Against the files cdifm2t generates: JSON Schema entry points with the profile schemas, SHACL entry graphs with the profile shapes, Pydantic `validate_entry` | every test run (`tests/test_artifacts.py`, `tests/test_pydantic.py`) | 45 checks per target (34 records on 45 entry points; 9 records also on a composite entry point, D93), 0 mismatches; each valid record round-trips through Pydantic unchanged (TST-10) |

The two design-time reports are kept as the record of how the expectations were established; the live checks are the
tests.

**Corrections.** R-ds-04 (11 Dec 2026) had a dimension component without `cdif:isDefinedByRepresentedVariable`, so it
broke a required property besides DS04; the component now references the record's variable, and all three targets
reject it for DS04 only (a control with a MeasureComponent passes all three).

## Findings

1. **Records are single trees.** The entry points accept one root node; a top-level `@graph` is rejected (since D88 by the required root properties of the profile schemas, before by the closed root). Concept schemes therefore embed their top concepts. A record with two roots can only be written with `@graph`, so JSON Schema rejects it for that reason, SHACL through singleRoot. (Q-28)
2. **SHACL rejects `{}` through the at-least-one-root shape** (Q-27, decided): an empty record is an empty graph with no focus node, so the check sits on a fixed `sh:targetNode`. The expectations of `X-empty-*` were updated from `conforms` to `Violation` when Q-27 was decided; the toolkit's reference entry points do not carry the shape yet.
3. **The closed check alone accepts `{}`;** the rejection comes from the profile schemas in the entry point's `allOf` (required root properties). This is correct, but TST-05 (5) depends on the profile schemas.
4. **Cascade of a plain-string `additionalType`.** Written as `"dcat:CatalogRecord"` (as in the 1.1 IG examples), the value is a literal in RDF; the D59 exclusion no longer recognises the catalog record, and every `schema:Dataset` rule fires on the record node as well (R-core-11-string). The model's own Core notes already mark the plain string as incorrect.
5. **Self-broader breaks two rules.** A concept that is its own broader violates ruleCL05 and ruleCL02 (R-cl-05).
6. **Discovery and Data Description narrow the same union in opposite directions** (Discovery keeps only the PropertyValue alternative of `schema:variableMeasured`, Data Description only the InstanceVariable alternative). A record declaring both must co-type its variables, which ruleDD09 also requires; V-combined-disc-dd and V-datastructure show it.
7. **Unknown properties are reported, not rejected** (D88, 16 Dec 2026). The closed check of D82 (3) is a report in every target: `<profile>.unselected.schema.json` (JSON Schema), `sh:Info` results of the entry graph (SHACL) and `CdifUnselectedWarning` / `unselected_properties` (Pydantic). The expectations of `X-unknown-root` and `X-unknown-nested` changed from fail/Violation/error to pass/conforms/ok.
8. **Undeclared profile content is reported, not rejected** (D91, 16 Dec 2026). A key that another CDIF profile selects but the entry point's profiles do not (`schema:variableMeasured` in a Core record) is listed in the same reports, naming the selecting profiles; `CdifUndeclaredWarning` / `undeclared_properties` in Pydantic. `X-undeclared-content` covers it. Until D93 a plain-string `schema:variableMeasured` in a Core record was rejected by JSON Schema and Pydantic through Core's route-only property (JS-04a), but not by SHACL; since D93 all three accept it (X-variablemeasured-string).
9. **Profiles stand alone; composites compose** (D93, 16 Dec 2026). An entry point of a profile checks the profile only, so records whose expectation relied on the dependsOn composition now also declare a composite entry point: R-core-08 and X-dd-violates-core are accepted by their profile and rejected by CoreDiscovery and DiscoveryDataDescription; R-dd-09 (ruleDD09, composed) is accepted by cdifDataStructure and rejected by DiscoveryDataDescriptionStructure; V-discovery, V-combined-disc-dd and V-datastructure also pass their composite. X-discovery-violates-core is the clean case of TST-05 (1): valid for Discovery, missing Core's schema:name, rejected by CoreDiscovery and cdifCore.
10. **JSON Schema and Pydantic reach only what a profile selects** (D93, JS-04a removed). Data Structure does not select `schema:distribution` on `schema:Dataset`, so in a record rooted at a Dataset its JSON Schema and Pydantic models never reach the data structure, and no member of the composite reaches it either (members are checked independently). R-ds-04 is therefore rejected by SHACL only (pass/Violation/ok, in cdifDataStructure and DiscoveryDataDescriptionStructure); before D93 the route-only properties made all three targets reject it.

## Files

| File | Purpose |
| --- | --- |
| `README.md` | this description |
| `records_check.md` | design-time check against the reference entry points |
| `records_rules_check.md` | design-time check against the fixture rule shapes |
| `*.json` | the records, listed below |

Expected result per entry point as JSON Schema / SHACL / Pydantic:

| Record | Expected | Why |
| --- | --- | --- |
| `R-cl-05.json` | cdifCodelist: pass/Violation/error | A concept that is its own broader concept; it also breaks ruleCL02 (inverse of broader no longer equals narrower). JSON Schema cannot see either. |
| `R-core-02.json` | cdifCore: fail/Violation/error | Neither license nor conditionsOfAccess. |
| `R-core-08.json` | cdifDiscovery: pass/conforms/ok; CoreDiscovery: fail/Violation/error | Declares Discovery without the Core conformance IRI. Since D93 cdifDiscovery accepts it; CoreDiscovery rejects it. |
| `R-core-11-string.json` | cdifCore: fail/Violation/error | additionalType written as a plain string, as in the 1.1 IG examples: a literal in RDF, rejected. Cascade: the D59 exclusion no longer recognises the catalog record, so the schema:Dataset rules (CORE01, CORE08, ...) also fire on the record node. |
| `R-cs-04.json` | cdifConceptScheme: pass/Violation/error | Two English preferred labels; JSON Schema cannot see it. |
| `R-dd-01.json` | cdifDataDescription: fail/Violation/error | Declares Data Description without variableMeasured. |
| `R-dd-09.json` | cdifDataStructure: pass/conforms/ok; DiscoveryDataDescriptionStructure: fail/Violation/error | Discovery and Data Description composed, variable not co-typed PropertyValue. Since D93 cdifDataStructure accepts it (no composition); DiscoveryDataDescriptionStructure rejects it. |
| `R-ds-01.json` | cdifDataStructure: fail/Violation/error | Declares Data Structure but no distribution is structured. |
| `R-ds-04.json` | cdifDataStructure: pass/Violation/ok; DiscoveryDataDescriptionStructure: pass/Violation/ok | A wide structure with a dimension component (otherwise complete: the component references its represented variable, so DS04 is the only rule broken). Since D93 rejected by SHACL only: the JSON Schema and Pydantic models do not reach the structure from the Dataset root (finding 10). |
| `R-mf-01.json` | cdifManifest: fail/Violation/error | A bundle without parts. |
| `V-codelist.json` | cdifCodelist: pass/conforms/ok | As V-conceptscheme with the notation Codelist requires. |
| `V-combined-disc-dd.json` | cdifDiscovery: pass/conforms/ok; cdifDataDescription: pass/conforms/ok; DiscoveryDataDescription: pass/conforms/ok | Declares Discovery and Data Description (two profiles outside one dependency chain); a co-typed variable satisfies both narrowings. Also valid for DiscoveryDataDescription (D93). |
| `V-conceptscheme.json` | cdifConceptScheme: pass/conforms/ok | Scheme with its top concept inline (the entry points have no @graph form); single values without arrays (single-or-array). |
| `V-core.json` | cdifCore: pass/conforms/ok | Minimal Core record: required properties, url (CORE01), license (CORE02), catalog record with conformance. |
| `V-datadescription.json` | cdifDataDescription: pass/conforms/ok | Core record plus Data Description conformance and one InstanceVariable (DD01). |
| `V-datastructure.json` | cdifDataStructure: pass/conforms/ok; DiscoveryDataDescriptionStructure: pass/conforms/ok | All four conformance IRIs; variables co-typed InstanceVariable + PropertyValue (DD09); a DataDownload structured by a WideDataStructure (DS01, DS04). Also valid for DiscoveryDataDescriptionStructure (D93). |
| `V-discovery.json` | cdifDiscovery: pass/conforms/ok; CoreDiscovery: pass/conforms/ok | Core record plus Discovery conformance and a variableMeasured PropertyValue. Also valid for CoreDiscovery (D93). |
| `V-manifest.json` | cdifManifest: pass/conforms/ok | A bundle DataDownload co-typed Collection with one MediaObject part, each with the name Manifest requires. |
| `X-dd-violates-core.json` | cdifDataDescription: pass/conforms/ok; DiscoveryDataDescription: fail/Violation/error | Satisfies Data Description but not Core: schema:name is missing. Rejected through the cdifCore.schema.json member of allOf and the Core shapes graph; the closed check alone accepts it. Since D93 cdifDataDescription accepts it; DiscoveryDataDescription rejects it. |
| `X-discovery-violates-core.json` | cdifDiscovery: pass/conforms/ok; cdifCore: fail/Violation/error; CoreDiscovery: fail/Violation/error | V-discovery without schema:name: valid for Discovery, which stands alone (D93), rejected by cdifCore and by the composite CoreDiscovery. |
| `X-empty-cdifCodelist.json` | cdifCodelist: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-empty-cdifConceptScheme.json` | cdifConceptScheme: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-empty-cdifCore.json` | cdifCore: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-empty-cdifDataDescription.json` | cdifDataDescription: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-empty-cdifDataStructure.json` | cdifDataStructure: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-empty-cdifDiscovery.json` | cdifDiscovery: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-empty-cdifManifest.json` | cdifManifest: fail/Violation/error | The empty record {} is rejected by JSON Schema (the profile schemas in the allOf require the root properties), by SHACL through the at-least-one-root shape of the entry graph (Q-27) and by Pydantic. |
| `X-two-roots.json` | cdifDataDescription: fail/Violation/error | Two root Dataset nodes in one @graph: JSON Schema rejects the @graph form (the root lacks the required properties of the profile schemas; D88 removed the closed root), the SHACL singleRoot constraint rejects two roots, Pydantic counts roots. |
| `X-undeclared-content.json` | cdifCore: pass/conforms/ok | A Core record with a schema:variableMeasured PropertyValue, a key Data Description and Discovery select: accepted, and listed for review naming both profiles (D91). |
| `X-unknown-nested.json` | cdifDataDescription: pass/conforms/ok | An unknown property on a nested InstanceVariable: accepted, and reported for review (D88). |
| `X-unknown-root.json` | cdifDataDescription: pass/conforms/ok | An unknown property on the root node: accepted, and reported for review (D88). |
| `X-variablemeasured-string.json` | cdifCore: pass/conforms/ok; CoreDiscovery: fail/Violation/error | V-discovery with schema:variableMeasured as a plain string: accepted by all three Core targets (D93, JS-04a removed; listed for review, D91), rejected by CoreDiscovery through Discovery. |
