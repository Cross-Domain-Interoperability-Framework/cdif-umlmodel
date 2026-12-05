# CDIF 1.1 reviews: how the findings were addressed

3 December 2026 · Stephen Richard, for Joachim Wackerow

This summary goes with the workbook `CDIF_mBB_impact_review_2026-11-27_registers.xlsx` in the same folder. The workbook lists every finding with its status, what was done and the pull request or commit that did it. This document gives the overall picture: what changed, what was decided instead of changed, what is waiting, and how we checked it.

## Scope

Joachim's six documents of 21–25 November 2026 were reviewed:

- Three reviews of the published 1.1 artifacts, itemized finding by finding in the workbook:
  - *CDIF 1.1 Profile JSON Schemas – Review Report*: register A, 69 findings.
  - *CDIF 1.1 SHACL Shapes – Validity, Schema Alignment and Cross-Profile Report*: register B, 104 findings.
  - *CDIF 1.1 Implementation Guides vs JSON Schemas – Consistency Report*: register C, 132 findings.
- Three documents on the UML model:
  - *CDIF Universe UML Model (draft) vs Implementation Guides and JSON Schemas*;
  - *CDIF UML model maintenance method and open issues*;
  - *CDIF_UMLModel_Requirements_v3*.

  These concern the Enterprise Architect model and how to maintain it, not the release artifacts, so they are not itemized. Their effect on the schemas is covered in the last section.

**Where the fixes are.** All changes were made in the 2.0 draft:

- schemas and SHACL in metadataBuildingBlocks (mBB) `main`, about 60 pull requests (#116 to #183);
- implementation guides and examples on the `updates` branch of each release repository;
- the instance-validation tool in `CDIF/validation`.

The published 1.1 release (tag v1.1.1) is unchanged. These fixes ship with 2.0.

## Status at a glance

| Register | Findings | Resolved | Resolved, release sync pending | No action needed / decided | Partly resolved | Open | On hold |
|---|---|---|---|---|---|---|---|
| A. JSON Schemas | 69 | 62 | – | 2 | – | – | 5 |
| B. SHACL shapes | 104 | 80 | – | 24 | – | – | – |
| C. Guides vs schemas | 132 | 129 | – | 2 | – | – | 1 |
| **Total** | **305** | **271** | **–** | **28** | **–** | **–** | **6** |

"No action needed" covers:

- agreement rows in the reports;
- advisory severities that are intended;
- places where the report overstated a 1.1 problem (the impact review, section 2, lists those);
- recorded maintainer decisions.

Each row in the workbook gives the reason.

## What was done, by report

### JSON Schema review

- **Constraints that never ran.**
  - Archive parts in the Manifest profile now dispatch on `@type`, so a tabular or data-cube part is checked against its block (`if`/`then` replacing the `anyOf` that had an empty branch).
  - `cdi:DataStructure` is abstract: a record states Wide, Long or Dimensional, and the superclass token is rejected.
  - A Dimensional structure requires a dimension component.
- **One class, one vocabulary.** The Manifest path and the Data Description path share one tabular block (`cdifTabularData` composes `cdifTabularTextDataSet`). The `csvw:` duplicates are gone.
- **Descriptions that contradicted the constraints** were corrected (#121–#128, #135):
  - `physicalDataType` is optional;
  - `@context` is an object;
  - the file size is `schema:contentSize`;
  - Discovery says it does not include Core.
- **Rules that rejected reasonable records** were relaxed:
  - a plain array of creators is accepted (#129);
  - `@type` requires `schema:Dataset` and accepts further types (#124);
  - codelist labels may be language-tagged (#149);
  - `{@id}` references are accepted for `termsOfService`, `documentation` and licences (#166–#168).
- **Holes that let invalid records through** were closed:
  - `schema:creator: {}` (#129);
  - free-text dates, now one ISO 8601 pattern (#132);
  - malformed language-tagged values (#133);
  - untyped WebAPI distributions (#137);
  - untyped codelist roots and concepts (#151);
  - text-mapping properties in Manifest parts (K2, #151).
- **Duplicate ways to state one fact** were reduced to one where the decision was clear:
  - one identifier property, `schema:identifier` (#139);
  - one file size (#147) and one checksum, `spdx:checksum` (#148);
  - one primary-key property name, `cdif:has_PrimaryKey` (#157);
  - `cdif:uses_Concept` (#154);
  - display labels always arrays (#152);
  - the catalog record type is always the IRI `dcat:CatalogRecord` (#131, #159).
- **Structural suggestions.**
  - A negative test suite now runs in CI, and each negative case must fail for the reason its name gives (#138, #140).
  - Published schemas carry a w3id `$id` (#136).
  - The JSON-LD prefixes come from one normative context (#144).
  - Every profile's catalog record declares its conformance URI (#161).
  - Shipping each module as `allOf [core, extension]` was not taken. Modules stay slices by decision, and the `doc-*` composites are the whole-record schemas.
- **A composition bug the review led us to.** Merging modules into a composite dropped the catalog record's `required` list. Fixed in the resolver (#179).

### SHACL review

- **Concept Scheme has shapes.** The scheme IRI, `prefLabel` and `hasTopConcept` are checked.
- **Conformance shapes fire.** They used to match `additionalType` as a string literal. All profile-conformance advisories now share one target pattern and name the missing URI (#175). Discovery and Data Structure have them too.
- **Codelist concepts are checked.** They are typed now, and narrower concepts must point back with `skos:broader` (#151, #174).
- **Shapes that rejected schema-valid data were relaxed or rescoped:**
  - a WebAPI action result no longer needs `contentUrl` (#116);
  - a Collection download needs `hasPart`, not `contentUrl` (#163, #164);
  - named-era intervals no longer need both bounds;
  - `url` is required only where a labeled link is expected, not on every CreativeWork (#162);
  - Manifest parts typed `schema:Dataset` are no longer held to Core's mandatory properties.
- **Dead and broken rules fixed:**
  - the unreferenced temporal shape;
  - namespace sniffing;
  - the e-mail and interval regular expressions;
  - `sh:filterShape`, which is not a SHACL Core term;
  - lowercase `sh:info` (#118).
- **Schema and SHACL aligned** for agents, links, places, variables, keys, tabular layout and value domains (#142, #169–#173). Each shape now checks the values the schema rejects, not only their presence.
- **Clean-up** (#155, #176):
  - duplicate shapes and copies that reported one defect twice removed;
  - one shape namespace and no `@base`;
  - each message names the constraint it reports;
  - guide-"recommended" properties are Warnings.

### Guide/schema consistency report

- **The catalog record** now has one form in every guide and example: `@type schema:Dataset`, `additionalType {"@id": "dcat:CatalogRecord"}`, `conformsTo` as `{"@id"}` objects and `about`. Each guide checked on its `updates` branch has a record that validates against its own module schema. `profile-access` and `profile-provenance` have no `updates` branch and were not checked.
- **The Codelist, Concept Scheme and Data Structure guides were rewritten**, with the escaped JSON and the front matter fixed. All eight guides now share one layout: a class table, then one section per class with a property / cardinality / content table (IG-2.6-structure).
- **Where guide and schema disagreed, one side was chosen per finding.** The workbook records which side moved. Schema-side changes are in #177 and #178.
- **Multi-profile records.** Every guide now says that such a record lists every profile IRI.

## Decisions taken instead of a change

| Row | Decision |
|---|---|
| A6 | An empty `variableMeasured` is allowed on purpose. Only a non-empty one pins Data Description conformance (existing ADA records depend on it). |
| A J1, B SH-3.1-selfcontained | Modules stay slices. Whole records validate against the `doc-*` composites. A composite that includes the Manifest module will be generated for 2.0. |
| A3, B9 | `cdi:DataStructure` is abstract. A Dimensional structure needs a dimension component. |
| F2, F6, G1, G6, G7, K5 | One checksum property; one primary-key name; the catalog record type is never an `@type`; no defaults on tabular layout properties; `dqv:value` is a string or a number; every profile's record declares its conformance (Codelist only when standalone). |
| B SH-2.1-org | An `@id`-only Organization is accepted. SHACL is knowingly looser than the schema here. |
| B SH-2.3-mapvar | A mapping without `cdif:formats_InstanceVariable` stays a Warning until the geochemistry examples are fixed. |
| B SH-1.5, SH-3.5 | One shape namespace; "recommended" in a guide means a Warning in SHACL. |

## On hold

Five namespace findings (A E2–E6) and the matching guide row (C IG-2.4-simpleUnit) wait for the decision on how CDIF uses DDI-CDI. They cover:

- `name`, `description` and `definition` stated under two or three prefixes;
- `simpleUnitOfMeasure` under `cdi:` and `cdif:`;
- CDIF-coined terms in `cdi:`;
- range-suffixed property names.

`CDIF_DDI-CDI_namespace_alignment_2026-11-29` in this folder is the input to that decision. When it resumes, each block is renamed once, in one pass.

## Still open

Checking the workbook against the repositories (next section) turned up items that the workbook had recorded as done, or had not recorded at all. They are corrected in the workbook, and sheet D lists them.

- **Release sync not finished** (4 rows in A; all four have since been closed, see below):
  - two NetCDF examples in `doc-discoverydatadescription` still use `cdif:uses` (F4). Closed on 4 December: the 7 keys are renamed `cdif:uses_Concept`, and both examples validate as before;
  - `FrameAndValidate.py` still exempts value domains from `displayLabel` array-wrapping (F8). Closed on 4 December: the exemption is removed and the copies re-synced;
  - `profile-provenance` examples lack the catalog record or its conformance URI (K5). Closed on 4 December: the one real defect, the ODIS example, was fixed; the eight PROV-O examples declare CDIF Core only by design, and the two `examples/ddi` files are DDI-CDI source models, not records;
  - 12 of the 14 XAS-CDIF release examples give `schema:creator` as a single object, which #129 now rejects (B11). Closed on 4 December: each creator is now an array of one, and `FrameAndValidate.py` re-wraps a one-creator array that framing collapses, so all 14 examples pass.
- **Fixed later on 3 December.** The check also found three items still open, and all three were fixed the same day:
  - **A2** (#180): a data-cube archive part must now carry `@type` and at least one `cdif:hasPhysicalMapping`. The workbook had recorded this as fixed when it was not.
  - **A5** (#180): an untyped `potentialAction` or spatial-coverage `Place` is now rejected. The 67 places found by a simple count that pin `@type` without requiring it were not audited one by one; many are `if` conditions, where requiring `@type` would be wrong.
  - **B SH-2.1-placement** (#181): `skos:ConceptScheme` may now carry `subjectOf`, as Recommendation 3 asked, so a codelist embedded with its own catalog record no longer gets two SHACL Violations. This adds to the twelve types kept by the 2 December decision.
- **Guides:**
  - the Manifest guide did not say which block checks a tabular or data-cube part (IG-1.3-gap). Closed on 4 December: a new subsection says a part typed `cdi:TabularTextDataSet` or `cdi:StructuredDataSet` is held to the Tabular Data or Data Cube block, with a validated example, and `schema:additionalType` is documented;
  - the Core and Discovery guides' property headings were unprefixed (IG-2.6-naming). Closed on 4 December: 442 headings in five guides (Core, Discovery and the three `doc-*` composites that copy them) now carry their prefix, as do their class-table rows, with every link checked and kept on its target.
- **Warning-level leftover (B SH-3.3-dsparts).** Closed on 4 December. Two advisory shapes, `cdifComplete`'s and `cdifProvenance`'s, raised four Warnings on each archive part typed `schema:Dataset`. mBB #184 gives both the distribution-part exclusion `cdifCore` already has, and `profile-provenance` is re-synced (sheet D, V6).

Separately, 14 release-repository examples fail their schema, and failed the pre-review schema too. They are listed in sheet D (V11) and will be fixed or retired at the next release sync. None of them is in mBB.

## Final review of the implementation guides (3–4 December)

After the release sync, all 14 release guides were checked once more against the schema, SHACL and examples beside each of them:
- the guide/schema audit;
- every JSON block in a guide validated against that repository's schema and SHACL;
- the conformance URIs a guide names compared with the schema's pins;
- every statement about what SHACL checks compared with the shipped shapes;
- every internal link.

What it found, all fixed on the release branches (sheet D, V12–V22):
- **One mBB defect.** The Concept Scheme shape rejected a top concept given as an IRI reference, which the schema allows, so the guide's own example failed SHACL. Fixed in mBB #182, which also adds `sh:uniqueLang` on the scheme's `prefLabel`, as the guide already said.
- **Stale conformance statements.** The Provenance guide showed the 1.1 catalog record and `provenance/1.1`; the NIAID guide said `discovery/1.1`; the Access shape table said `access/2.0`; the XAS guide named `xasDocument/1.2`, which records do not declare.
- **Statements about SHACL that the shapes contradict.** Four guides said SHACL flags a URI written as a string, but their bundles don't carry those shapes. The Data Description guides listed the wrong InstanceVariable exclusivity properties. The Codelist and Concept Scheme guides misdescribed their shapes. The XAS guide had five such statements.
- **Cardinalities and composites.** Concept Scheme `subjectOf` is now Required (V2). Access choices are phrased as choices. The Data Description and Data Structure guides now say what a record needs under the composite (V7).
- **34 broken internal links** in five guides.

Two earlier findings turned out not to be defects. The Data Structure cardinalities in V10 are right; the audit tool was not walking that part of the schema (V22). That tool bug is fixed in mBB #183, and the audit now reports only description-length differences between guides: 18, and 25 after the IG-2.6-naming fix let it match prefixed headings across guides. The Data Description guides' catalog-record examples are labelled as partial.

## How this was verified

Done on 3 December 2026 against mBB `main` 3a8bdaab7c, and against the release repositories' `updates` branches (`main` for `profile-access` and `profile-provenance`):

1. **References.** Every pull request and commit the workbook cites was checked: 121 pull-request references and 398 commits, all merged on mBB `main` or on the named repository's `main` or `updates` branch.
2. **Independent re-probe of the headline findings** of all three reports. Each probe is a one-change mutation of a valid example, with a control: the unmutated example passes, and for a rule reported as never firing, a case the rule should flag is flagged.
   - All are fixed, including the Warning-level leftover for archive parts, closed on 4 December by #184. The embedded-codelist case found here was fixed afterwards by #181.
   - Two changes are by design: an `@context` array is still rejected, and the description now says so; a module accepts a record without Core properties, and its composite rejects it.
3. **Gates on mBB `main`:**
   - every example validates: 167 passed, 0 failed, 0 errors;
   - 171 of 171 negative tests fail for the reason they name (174 of 174 after #180 and #181, re-run on `main` 0838402e36);
   - the `@context` pins agree with the normative context;
   - 0 SHACL Violations across the examples.
4. **Release repositories.** Each repository's schema and SHACL were identical to the mBB build on 3a8bdaab7c; #180 and #181 reach them at the next release sync. Every release-repository example was validated against its own schema and against the schema as it was before the review, to separate regressions from older failures.

Limits:

- The SHACL bundles were built with the local `validate_shacl.py`, not the OGC postprocessor that runs in CI; the two can differ.
- The re-probe covered the reports' headline findings, not every row. The other rows rest on the cited change and on the gates above.

## The UML-model documents

The maintenance briefing's table of conflicts between schemas has been worked through:

| Conflict | State now |
|---|---|
| `cdi:indexes` in Data Description vs Data Structure | Resolved (K7) |
| SKOS Concept / ConceptScheme in Codelist vs Concept Scheme | Resolved (K4: codelist concepts typed and required to have the codelist properties; the remaining differences are intended) |
| `schema:measurementTechnique` on dataset vs variable | Resolved (K6, #152) |
| `cdi:describedUnitOfMeasure` narrowing | Not applicable: the property is gone in 2.0 |
| `schema:additionalType` on Dataset, Core vs other profiles | Not reproduced: only Core declares it |
| Union shapes of `license`, `sameAs`, `propertyID` | Not checked |

The briefing's guide/schema section is the same ground as register C.

The requirements document asks that a class be defined the same way in every profile. Most of the cross-profile drift is now removed (register A, sections A.5 to A.8). The DDI-CDI namespace questions on hold above are the largest remaining part.

Not yet taken up with the CDIF authors:

- the modelling decisions in the UML documents (D01–D32);
- the editing and maintenance method.
