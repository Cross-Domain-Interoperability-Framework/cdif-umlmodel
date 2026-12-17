# AGENTS.md

Guidance for AI coding agents (Claude Code and any other) working in this repository.
This is the canonical agent-instruction file; `CLAUDE.md` points here.

## What this repo is

This repo holds the UML models that define CDIF (Cross-Domain Interoperability Framework). The syntactic profiles (JSON Schema, SHACL) are generated from these models. Most of the repo is model artifacts, not code:

- `EAmodelFiles/`: Enterprise Architect projects (`.qea`, `.eapx`). These are binary, so edit them in EA, not here.
- `xmiModels/`: Canonical XMI exports (UML 2.5 / XMI 2.5.1). Each sub-model has `model/` (XMI, including `*-eclipse.xmi` variants that have unique association names for Eclipse tooling) and, where present, `diagram/` (SVG/PDF).
  - `cdifmodels/cdifmodels.xmi` is generated. **Do not hand-edit it.** Its README says changes go into the generation process, not into EA.
  - `ddi-cdi_ea15.2026.March.xml` is the DDI-CDI source model. `ddi_xmi_consistency_audit.txt` lists the attributes and association roles that each CDIF `ddicdi*` class is missing compared with that source.
- `tools/`: Python validation tooling for CDIF JSON-LD instance documents. **Mirrored** from the `validation` repo (see below).
- `cdifjsonxmi/`: XMI ↔ JSON Schema tooling, in both directions. See `cdifjsonxmi/README.md` and `cdifjsonxmi/uml_to_schema.md`.
  - **Production (XMI → JSON Schema):** `uml_to_schema.py` is the production generator from XMI to metadataBuildingBlocks building-block schemas, also used by `ucmism2m/script/build-docs.ps1` and two ucmism2m audit scripts.
  - **Forward (JSON Schema → XMI):** `bblock_to_xmi.py` and `roundtrip.py` generate Canonical XMI (UML 2.5 / XMI 2.5.1) from building-block JSON Schemas and check the round trip. They cover 69 blocks in 9 `_sources` folders; `ddiProperties` is deliberately out of scope. `bblock_to_xmi.py --linked` writes one XMI per block, composed the way the schemas are, and `linked_to_ea.py` + `import_to_ea.ps1` (with `hide_association_names.ps1`) convert and import that set into Enterprise Architect.
  - **Backward (EA → JSON Schema, pilot):** `export_from_ea.ps1` → `to_canonical.py` → `canonical_to_linked.py` take an edited EA package out to Canonical XMI and back to the linked layout `uml_to_schema.py` regenerates from, so the EA model can become normative.
  - `reuse_report.py` finds reuse between building blocks (explicit `$ref`s and repeated shapes) and writes `reuse_report.md`.
  - Supporting modules (`rst_augment.py`, `definition_lookup.py`, `rst_documentation.py`, `classification.yaml`, `vocabularies/`) moved here with `uml_to_schema.py`. All of this tooling assumes `metadataBuildingBlocks` and `ucmism2m` are sibling checkouts.
- `cdif_workbook_toolkit/`: a separate, workbook-driven source for the CDIF UML model (Core, Discovery, Manifest, Data Description, Data Structure, Concept Scheme, Codelist). Eleven CSVs (`workbook_src/`) and rST definitions (`docs/`) are the source, edited through a generated Excel workbook; a generator (`python3 -m generator`) writes the normative model to `out/cdif-model.xmi`, alongside the decision record (D01–D94), the CDIF 1.1 review and the phase reports. This is a parallel effort to `cdifjsonxmi/`, not the same tooling. It has its own detailed `cdif_workbook_toolkit/README.md` and a README in each sub-folder; read those before working in it.
  - Run its commands from that folder. Tests: `python3 -m unittest discover -s generator/tests -t .`.
  - `CDIF_profile_workbook.xlsx` is a build product (`wb_build.py`). After editing it, export it back to the CSVs (`wb_export.py`), and never commit an xlsx whose edits weren't exported. Resolve merge conflicts in the CSVs. `out/cdif-model.xmi` is the only committed file in `out/`.
  - Following CDIF 2.0: the model is aligned with the 2.0 JSON Schemas and SHACL on the release repositories' `updates` branches by decision D87. A change from metadataBuildingBlocks goes in as data, not code: compare (`align-2.0/compare.py`), classify (`align-2.0/review_map.csv`), apply with the next `extract/apply_align20_*.py`, then the checks and build. The steps are in `cdif_workbook_toolkit/align-2.0/README.md`, section "Following a new 2.0 change". Don't hand-edit the CSVs for this, and don't re-run earlier `apply_*` scripts: each expects the state its predecessor left.
  - Profiles stand alone, as in CDIF 2.0 (D93): no profile depends on another. Composition is declared only in the Composites sheet (`workbook_src/composites.csv`, D92), which the XMI carries as packages in `CDIFComposites` with `<Composite>_hasMember_<Profile>` dependencies; generators write an entry point per profile and per composite.
- `cdifm2t/` and `cdif_artifactgen/`: Joachim Wackerow's downstream generators of the JSON Schema, SHACL and Pydantic profile artifacts. `cdifm2t` reads only the toolkit's `out/cdif-model.xmi`. It has its own specification and change process in `cdifm2t/spec/`, and vendors the toolkit's rule grammar, checked by a SHA-256 parity test. `cdif_artifactgen/artifactgen` reads the workbook through the toolkit's `generator` package, so it runs inside the toolkit folder. After a model change, refresh their test data and regenerate their committed output (`cdifm2t/generated/`, `cdif_artifactgen/out/artifacts/`), and commit that separately from the source change. For cdifm2t: copy the XMI and the toolkit's reference entry points into `cdifm2t/tests/data/`, run `python -m cdifm2t --model tests/data/cdif-model.xmi --out generated --previous <copy of the committed generated/>`, keep `generated/README.md` and `generated/test-results/` (they are written by hand and by the test run), run `tools/compare_1_1.py`, and run pytest with `CDIF_TOOLKIT` set and `ruff` on PATH.
- `docs/`: reference PDFs and review documents. `~$*.xlsx` files are Excel lock files; don't commit them.
- The HTML model documentation is published from the `gh-pages` branch, not from `main`.

## Issues, branches and pull requests (CDIF 2.0 alignment)

Every change to the 2.0 alignment goes through an issue and a reviewed pull request:

1. **Issue.** Record the problem as an issue in cdif-umlmodel before fixing it.
2. **Fix where it belongs.** A fix to the model, the toolkit or the generators goes on a topic branch cut from `toolkit-align-2.0`, one issue per branch. A fix to the 2.0 schemas goes to metadataBuildingBlocks instead.
3. **Pull request.** Open the PR into `toolkit-align-2.0` (or into metadataBuildingBlocks). The PR names its issue, and the issue gets a comment linking to the PR.
4. **Review.** `toolkit-align-2.0` is the stable target that Deirdre's schema-generation tools work from. It changes only by merging a PR she has reviewed and approved: don't commit to it directly, and don't merge a PR yourself.
5. **metadataBuildingBlocks fixes.** After review and approval by Joachim Wackerow and/or Deirdre, the fix propagates to the dependent building blocks and is then synced into the release repositories' `updates` branches. A 2.0 change reaches the toolkit through the "Following a new 2.0 change" steps, under its own issue and PR.

Commit the regenerated output (workbook, XMI, `cdifm2t/generated/`, `cdif_artifactgen/out/artifacts/`) on the same topic branch, in a separate commit from the source change. `toolkit-align-2.0` is never merged into `main`.

## tools/ is a mirror. Don't edit the mirrored files

`.github/workflows/sync-tools-from-validation.yml` runs daily, and also on demand through workflow_dispatch. It copies files from the public `Cross-Domain-Interoperability-Framework/validation` repo into `tools/`. That repo is the source of truth, and the list of mirrored files is `tools/sync_mirror_tools.sh` in the validation repo. Fix scripts, schemas, SHACL shapes and the frame upstream, then re-sync. Edits made here get overwritten.

Only `tools/examples/` and `tools/readme.md` belong to this repo. The sync never touches them.

## Running validation (from `tools/`)

`examples/` holds a `-v1` (CDIF 1.1) and a `-v2` (CDIF 2.0) version of each sample; the commands below use the v2 samples.

```bash
pip install pyld jsonschema pyshacl rdflib requests

# 1. Frame (graph -> tree) + JSON Schema. Always pass --schema; three schemas sit side by side
python FrameAndValidate.py examples/cdifComplete-example-v2.json -v --schema CDIFCompleteSchema.json
python FrameAndValidate.py examples/cdifComplete-example-v2.json -o framed.json   # frame only, to inspect

# 2. SHACL on the RDF graph (no framing)
python ShaclJSONLDContext.py examples/cdifComplete-example-v2.json ShaclValidation/CDIF-Complete-Shapes.ttl

# 3. Resolve the record's dcterms:conformsTo profile URIs -> schema + SHACL for each
python ConformanceValidate.py examples/cdifComplete-example-v2.json --source local   # offline, via conformance-schema-map.json
python ConformanceValidate.py examples/cdifComplete-example-v2.json --source w3id    # authoritative, needs network
```

Things that aren't obvious:
- JSON Schema validates trees, and JSON-LD is a graph. That's why `CDIF-frame-2026.jsonld` reshapes the document into a tree rooted at `schema:Dataset` before schema validation. SHACL skips this step.
- In SHACL output, only `sh:Violation` means the document fails to conform. A `Conforms: False` result that contains only `sh:Info` or `sh:Warning` is advisory. For example, `prov-ocean-temp-example-v2.json` reports one `sh:Info`.
- Workflow 3 needs a `schema:subjectOf` catalog record (`dcat:CatalogRecord`) that has `dcterms:conformsTo` URIs. `conformance-schema-map.json` is deliberately partial: some profiles map only to SHACL. So `--source local` and `--source w3id` can give different results.
- Regression check (there is no other test suite for `tools/`): neither `-v2` example may have an `sh:Violation` under workflow 2 or 3. In workflow 1, `cdifComplete-example-v2.json` passes all three schemas; `prov-ocean-temp-example-v2.json` passes only `CDIFDiscoverySchema.json`, since it declares no data description. The `-v1` files are the original CDIF 1.1 records, kept for comparison, and are expected to fail the 2.0 schemas.
