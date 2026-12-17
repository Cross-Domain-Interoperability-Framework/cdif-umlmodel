# `align-2.0/` – aligning the model with the CDIF 2.0 schemas

The model in `workbook_src/` was built from the CDIF 1.1 release (`review-1.1/`). Since then CDIF 2.0 has been
developed in metadataBuildingBlocks and published to the `updates` branch of the release repositories. The review
`docs/CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx` compared the toolkit's decisions with 2.0 and gave each
toolkit change a verdict (ACCEPT, REJECT, DISCUSS). This folder makes the model consistent with the 2.0 schemas: it
finds every difference, classifies it against the review, and (stage 3) changes the CSVs by script.

## Files

| File | Content |
|---|---|
| `fetch_inputs.py` | Copies the 2.0 JSON Schemas and SHACL from the release repositories (`updates`) into `inputs/`, with `inputs/SOURCES.md` (repository, commit) |
| `extract_review.py` | Review workbook → `review_rows.csv`: ID (C1–C22, S1–S56, A1–A20, H1–H4, rule IDs), response, proposed action, verdict |
| `review_map.csv` | Hand-written: (class, property, kind) → review rows, disposition, proposed change. First matching line wins; `*` matches anything, `value.*` any value kind |
| `other_map.csv` | Hand-written: what is not one class property (conformance URIs, the cdi: namespace, rules) → review rows, disposition, proposed change |
| `values.py` | Stage 2: compares the value types of the properties both sides have |
| `compare.py` | Runs both comparisons and the classification → `out/diffs.csv` (every difference, per profile) and `report.md` |
| `report.md` | The differences grouped by disposition, the other items, the review rows no difference cites, the 2.0 nodes not assigned |

## Running

From `cdif_workbook_toolkit/`, with the release repositories checked out beside `cdif-umlmodel` on `updates`:

```bash
python align-2.0/fetch_inputs.py      # refresh inputs/ from the release repositories
python align-2.0/extract_review.py    # refresh review_rows.csv from the review workbook
python align-2.0/compare.py           # out/diffs.csv, report.md
```

## The comparison

`compare.py` uses the Stage 6 comparison (`generator/divergence/artifacts.py`, `extract/schema_index.py`) in a 2.0
reading that the 1.1 run does not use (it still reports 1,130 differences; 461 from the JSON Schema and SHACL):

- an array alternative counts as an array: 2.0 writes "a single value or an array" as `anyOf` or as a `$ref` to
  such a `$def` (`LangStringOrString`), and `schema:creator` as an `@list` or an array;
- `if` and `not` blocks are conditions, not nodes: their `required` tests a property, it does not require it;
- a class's node also counts its ancestors' nodes (2.0 declares TextMapping's inherited properties on the
  PhysicalMapping node), and `$defs/DataStructureComponent`, which has no `@type`, is the abstract component.

It compares properties, multiplicities and serialized keys.

`values.py` (stage 2) compares the value of every property both sides have. It reduces each side to the same atoms:
an `@id` reference, an embedded object (and its `@type` values), string, uri, uri~http, date, a string with a
pattern (email, hex, lang, interval), enum, number, integer, boolean, and a language-tagged value. The toolkit side
is the composed Value type, with unions flattened and the Embedding of each alternative. The 2.0 side is the
property's alternatives, with `$defs` resolved and the patterns read (in the 2.0 reading only). Kinds:
`value.reference`, `value.object`, `value.literal`, `value.format`, `value.enum` and `value.ordered`
(an ordered toolkit property, written `{"@list": [...]}`, against 2.0). Limits:

- the alternatives of a profile and its dependencies are joined, not intersected, so a property that is a URI in Core
  and a string in Data Description reads as "string or uri";
- an `allOf` branch reads as an alternative (`variableMeasured` requires `@id` on each item; that reads as a
  reference);
- 2.0 enum value lists longer than 60 characters are not compared;
- the Manifest `additionalProperty` PropertyValue node is read as an Identifier.

Rules, conformance URIs and the cdi: namespace are not per property. `other_map.csv` lists them, and `compare.py`
fills in the toolkit values (rules.csv, profiles.csv, namespaces.csv) and the 2.0 values it finds in the inputs.
Whether 2.0 has a rule was read from the 2.0 SHACL messages by hand.

## Dispositions

| Disposition | Meaning |
|---|---|
| ALIGN | Change the toolkit to 2.0: the review rejected the toolkit change, or 2.0 implemented an accepted one differently |
| ALIGN-NEW | Change the toolkit to 2.0: a 2.0 change no review row covers (to confirm) |
| KEEP | Keep the toolkit: the review row is DISCUSS or open |
| 2.0-GAP | No toolkit change: the toolkit and the 2.0 JSON Schema agree; the 2.0 SHACL does not check it |
| TOOLKIT-ONLY | No toolkit change: an optional toolkit property 2.0 does not declare (the 2.0 schemas are open) |
| NO-CHANGE-MODEL | No toolkit change: the same constraint, modelled differently (inheritance, subclass nodes) |
| NO-CHANGE-TOOL | No toolkit change: a reading the comparison gets wrong |
| 2.0-FIX | No toolkit change: the review accepted the toolkit, or 2.0 is inconsistent; to report to mBB |
| SAME | No toolkit change: 2.0 has the same rule (`other_map.csv` only) |

## Stages

1. **Structural comparison and classification** (done): `report.md`.
2. **Value types, rules, conformance URIs, namespace** (done): `values.py`, `other_map.csv`. The ALIGN-NEW lines
   were confirmed by the maintainer in `align_new_review.csv` (8 Dec 2026).
3. **Apply** (done): one script per group in `../extract/`, each changing `workbook_src/*.csv` (Status
   `decided`, Notes and Decision refs citing D87):
   - 8 Dec, first pass: `apply_align20_a_names.py` … `apply_align20_g_profiles.py` (names, value types, Core, Data
     Description and Structure, Manifest, SKOS, profiles and rules).
   - 14 Dec, second pass (metadataBuildingBlocks #196–#202): `h_rollback`, `i_names`, `j_vocab`, `k_dimension`.
   - 15 Dec (metadataBuildingBlocks #203): `l_statistics`, statistics as in DDI-CDI (a CategoryStatistics is a
     member of a StatisticsCollection, with every Statistics property plus `cdif:for`).
   - 15 Dec (metadataBuildingBlocks #205, #207): `m_optional_core`, a link target gives a url or a name (R-CORE-16);
     the cdifCore properties of a codelist or concept scheme are recommended, not required (2.0's Info advisories
     become warnings). #204 (UML browser), #206 (temporalCoverage SHACL target) and #208 (conformance-rule targets)
     need no toolkit change.
   - 16 Dec (2.0 examples and tests validated against the generated artifacts): `n_records`, a `schema:identifier`
     object may carry an `@id`; the catalog record of a codelist or concept scheme follows the Core pattern
     (R-CL-06, R-CS-06); no abstract `cdi:DataStructure` in `@type` (R-DS-14); a Manifest archive part may be a
     tabular text dataset, delimited or fixed width (R-MF-03); ordered properties accept `@list` or a plain array
     (D85 (B), in the generators and interface specification 5.3).
   - 16 Dec (group N item 7): `n_parts`, a package part is typed `schema:Dataset`, `schema:CreativeWork`,
     `schema:ImageObject`, `schema:VideoObject`, `schema:AudioObject`, `schema:DigitalDocument`,
     `schema:SoftwareSourceCode` or `schema:Map` (other types beside one of these); not `schema:MediaObject` or
     `schema:DataDownload`.
     `n_dataset_part`: a dataset part is a `cdif:DatasetPart` (typed `schema:Dataset`) with 2.0's lighter
     requirements and no catalog record (R-MF-04 to R-MF-06).
     `n_nested_parts`: every part type has `schema:hasPart`, so a part may have parts of its own at any depth.
     `n_part_properties`: the other part types have 2.0's part properties, all optional, and need a url or a
     distribution (R-MF-07 to R-MF-13).
     `n_part_discriminator` (D89): a dataset part is the value of a `schema:hasPart` (R-MF-14), so the
     `schema:Dataset` shapes skip parts in every profile: Core ignores package parts, as in 2.0 (mBB #209).
     `n_part_types_check` (D90): a file inside a download bundle is never a dataset part (R-MF-15, a scope rule,
     as 2.0's CDIFCollectionMemberShape), and a dataset or part with parts is typed `schema:Collection` (R-MF-16 to
     R-MF-24, as CDIFCollectionTypeShape).
   - 17 Dec (D94, the 2.0 releases of 16 Dec): `p_uri_links`, every URI value has a scheme (`patterns:AbsoluteUri`,
     2.0's pattern at every `format: uri` site; `values.py` reads it as `uri~scheme`); a labelled link requires
     `schema:url`; `schema:affiliation` is repeatable; `dqv:isMeasurementOf` is single; a dataset's
     `schema:conditionsOfAccess` may be an ODRL Offer, an open class `odrl:Offer` for now (the comparison reads the
     Offer's `odrl:permission`, `odrl:prohibition` and `odrl:obligation` on the dataset: NO-CHANGE-TOOL).
   All checks and the workflow A build pass; `compare.py` reports no ALIGN, 2.0-FIX or UNMAPPED line. What remains is
   KEEP, SAME, 2.0-GAP, TOOLKIT-ONLY and no-change lines (`report.md`).
4. **Record** (done): decision D87 in `../decisions/` (amends D02, D32, D51, D61; D32 settled by H3), the
   generator run (`out/cdif-model.xmi`), and the rST for the new elements without a source definition
   (`docs/dcat/`, `cdif:indexes`). The fixes 2.0 needs went to metadataBuildingBlocks #195 (merged) or are
   listed as 2.0-FIX in `report.md`.

## Following a new 2.0 change (the repeatable workflow)

The toolkit follows 2.0; it does not generate it. A change made in metadataBuildingBlocks reaches the toolkit as data
(the CSVs in `workbook_src/`), and from there the generators build the XMI and the artifacts. Code changes only when
2.0 needs something the model or the generators cannot express yet (D87: boolean values in rules, in
`generator/rule_grammar.py` and in the two downstream generators).

1. **Wait for the release sync.** mBB changes reach the release repositories' `updates` branches through a sync
   commit ("Sync with metadataBuildingBlocks …"). Pull the `profile-*` checkouts beside `cdif-umlmodel`.
2. **Compare.** From `cdif_workbook_toolkit/`:
   ```bash
   python align-2.0/fetch_inputs.py     # inputs/ and inputs/SOURCES.md
   python align-2.0/compare.py          # out/diffs.csv, report.md
   ```
   New differences show as UNMAPPED (or move between dispositions). Ones unrelated to the change at hand stay
   UNMAPPED until their own pass. UNMAPPED is not the whole list: a broad `review_map.csv` line (Kind `*`, or Class
   `*`) also catches a new difference on its property and gives it an old disposition, and `compare.py` does not
   read SHACL rule targets or rule severities. So also read the mBB merges since the last sync
   (`git log --first-parent` in metadataBuildingBlocks) and look at every row of `out/diffs.csv` that changed (on 15 Dec
   the S54 and Concept Scheme `schema:subjectOf` lines hid #207 this way).
3. **Classify.** For each new difference, add a line to `review_map.csv` (per property) or `other_map.csv` (rules,
   conformance URIs, namespace) with its disposition. A change no review row covers is ALIGN-NEW: the maintainer
   decides it. A difference that is a misreading by `compare.py` (for example a property 2.0 declares only to reject
   it, `{not: {}}`) is NO-CHANGE-TOOL.
4. **Apply.** Write the next `extract/apply_align20_<letter>_<topic>.py` with the helpers of `extract/align20.py`
   (`set_prop`, `add_prop`, `drop_prop`, `select`, `unselect`, `union`, `add_rule`, …). Each edit notes D87 and the
   mBB issue. Add the script to the order in `../extract/README.md`.
5. **Documentation.** Update `docs/` for the changed elements, and remove the entry of a dropped property: the
   generator reports a docs entry without a model element as an error.
6. **Check and build** (workflow A of `../README.md`):
   ```bash
   python extract/catalogue_widest.py && python extract/compose_check.py && python wb_build.py
   python docs_tools/check_docs.py CDIF_profile_workbook.xlsx docs all
   python -m generator                  # out/cdif-model.xmi, out/entrypoints/
   python -m unittest discover -s generator/tests -t .
   python align-2.0/compare.py          # the change is gone from report.md
   ```
7. **Record.** Add the pass to D87 in `decisions/decisions.csv` and `decisions/live_sheet_update_D87.md`
   (Your decision, Report), and to the Status section of `../README.md`.
8. **Downstream generators** (in `cdif-umlmodel/`, both by Joachim Wackerow):
   - `cdifm2t/` (from the XMI): copy `out/cdif-model.xmi` and every file of `out/entrypoints/` into
     `cdifm2t/tests/data/` and `tests/data/reference_entrypoints/`, and update the SHA-256 in `tests/data/README.md`.
     If `generator/rule_grammar.py` changed, re-vendor it (`cdifm2t/_vendor/`, SHA-256 in
     `tests/test_rule_grammar.py`). Run `CDIF_TOOLKIT=<toolkit> python -m pytest` and fix counts the model change
     moved. Then regenerate `cdifm2t/generated/` (its README, section Regenerating). Spec changes follow cdifm2t's
     own change process (`spec/`, CHANGELOG, `tools/traceability.py`).
   - `cdif_artifactgen/` (from the workbook): `artifactgen/` imports the toolkit's `generator` package, so run it
     with `cdif_artifactgen/artifactgen/` placed in a copy of the toolkit folder: `python -m pytest artifactgen/tests`,
     then `python -m artifactgen --out <cdif-umlmodel>/cdif_artifactgen/out/artifacts`. A changed rule construct needs
     the same change in its three writers (`jsonschema_writer.py`, `shacl_writer.py`, `pydantic_writer.py`).
   - Commit regenerated output separately from the source change.
