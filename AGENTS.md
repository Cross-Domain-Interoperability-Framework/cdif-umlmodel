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
  - **Forward (JSON Schema → XMI):** `uml_to_schema.py` is the production generator from XMI to metadataBuildingBlocks building-block schemas, also used by `ucmism2m/script/build-docs.ps1` and two ucmism2m audit scripts. `bblock_to_xmi.py` and `roundtrip.py` generate Canonical XMI (UML 2.5 / XMI 2.5.1) from building-block JSON Schemas and check the round trip; `bblock_to_xmi.py --linked` writes one XMI per block, composed the way the schemas are, and `linked_to_ea.py` + `import_to_ea.ps1` (with `hide_association_names.ps1`) convert and import that set into Enterprise Architect.
  - **Backward (EA → JSON Schema, pilot):** `export_from_ea.ps1` → `to_canonical.py` → `canonical_to_linked.py` take an edited EA package out to Canonical XMI and back to the linked layout `uml_to_schema.py` regenerates from, so the EA model can become normative.
  - `reuse_report.py` finds reuse between building blocks (explicit `$ref`s and repeated shapes) and writes `reuse_report.md`.
  - Supporting modules (`rst_augment.py`, `definition_lookup.py`, `rst_documentation.py`, `classification.yaml`, `vocabularies/`) moved here with `uml_to_schema.py`. All of this tooling assumes `metadataBuildingBlocks` and `ucmism2m` are sibling checkouts.
- `cdif_workbook_toolkit/`: a separate, workbook-driven source for the CDIF UML model (Core, Discovery, Manifest, Data Description, Data Structure, Concept Scheme, Codelist). Ten CSVs (`workbook_src/`) and rST definitions (`docs/`) are the source, edited through a generated Excel workbook; a generator (`python3 -m generator`) writes the normative model to `out/cdif-model.xmi`, alongside the decision record (D01–D81), the CDIF 1.1 review and the phase reports. This is a parallel effort to `cdifjsonxmi/`, not the same tooling. It has its own detailed `cdif_workbook_toolkit/README.md` and a README in each sub-folder; read those before working in it.
- `docs/`: reference PDFs and review documents.
- The HTML model documentation is published from the `gh-pages` branch, not from `main`.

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
- Both examples should validate with no `sh:Violation` in all three workflows. Use this as a regression check. There is no other test suite.
