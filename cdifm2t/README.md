# cdifm2t

**cdifm2t** generates the machine-readable artifacts of the Cross-Domain Interoperability Framework (CDIF) from
the CDIF UML model:

- JSON Schema
- SHACL
- JSON-LD contexts
- Pydantic models
- reports that explain every difference from the published CDIF 1.1 files

The Sphinx/RST documentation with PlantUML diagrams follows in phase 2.

The tool is written from a specification ([`spec/SPECIFICATION.md`](spec/SPECIFICATION.md)), and that specification is the master copy.
Every requirement has an ID (for example `JS-07`). Each ID is cited in the code where it is implemented and in at least one test.
[`spec/traceability.csv`](spec/traceability.csv) is generated and shows the state of each requirement. Changes start in the
specification, not in the code (section *After a specification change* below).

- Specification version: **0.19** (17 Dec 2026)
- Tool version: **0.1.0**
- Model release covered: **CDIF 2.0** (toolkit branch `toolkit-align-2.0`, D87)

---

## Contents

1. [Purpose](#purpose)
2. [Features](#features)
3. [Installation and quick start](#installation-and-quick-start)
4. [Command line](#command-line)
5. [What the tool writes](#what-the-tool-writes)
6. [Using the Pydantic package](#using-the-pydantic-package)
7. [How it is checked](#how-it-is-checked)
8. [Repository layout](#repository-layout)
9. [After a specification change](#after-a-specification-change)
10. [Open issues](#open-issues)

---

## Purpose

The new CDIF UML model records profile scope, JSON keys, Type values, identity, embedding and validation rules in its
own conventions. These include information data types (`PackageInformation`, `KeyInformation`, `SelectionInformation`,
`RuleInformation`, …), profile classes that narrow properties, profile dependencies and a rule language.

The meaning of these conventions is defined by the toolkit's *CDIF UML model: interface specification for downstream
generators* ("IS"). The generic UCMIS generator ucmism2t (Acceleo) does not understand them. cdifm2t is a separate
Python tool for the CDIF case only; ucmism2t stays unchanged for the generic UCMIS case (GEN-03).

Design principles:

- **One input.** The tool reads exactly one file, `cdif-model.xmi` (GEN-01). It imports nothing from the model
  generator's code (GEN-04), except a vendored copy of the rule grammar that a test keeps identical (GEN-05). The XMI is
  therefore the only interface, and the toolkit and cdifm2t check each other.
- **Same purpose as the published 1.1 files.** Each profile gets an open profile artifact and an entry point, in
  JSON Schema and in SHACL, under the file names of the toolkit's reference set (`out/entrypoints/`). Each profile
  stands alone and checks only what it selects; composition belongs to the composite profiles of the model, which get
  entry points of their own (D93). All schemas are
  open world (D88): properties no CDIF profile selects, and properties of a profile the record's entry point does not
  include (undeclared profile content, D91), are listed for review, not rejected.
- **Nothing dropped without notice.** Every run writes reports:
  - elements not mapped;
  - rules a target cannot express;
  - a trace of every artifact element back to an `xmi:id` or a decision;
  - the differences from the previous run.

  A separate script compares the output with CDIF 1.1 and matches each difference against the toolkit's divergence
  list.
- **Deterministic.** The same XMI and tool version give byte-identical output (NF-03). Timestamps appear only in
  `reports/run.md`.

## Features

**Model reading (section 3 of the spec, RM)**
- Canonical XMI 2.5.1 / UML 2.5 reader with an input check: items outside IS section 2 are rejected with exit code 2 (GEN-06).
- A resolved model built from the XMI:
  - packages, prefixes and namespaces;
  - classifier kinds (ordinary, value, abstract, datatype, union, enumeration, pattern, xsd, langstring, reference,
    profile class, profile union);
  - Type values, identity and co-types;
  - serialized JSON keys (KeyInformation);
  - multiplicity, ordering, embedding and union alternatives;
  - profile selection, narrowing (`redefinedProperty`), roots and value form (each profile stands alone, D93);
  - composite profiles (`CDIFComposites`): title, entry IRI, members (`hasMember`) and roots (D93);
  - the 90 rules, parsed with the vendored grammar.
- Comments are converted from reStructuredText to plain text with docutils (TXT).

**JSON Schema (section 4, JS)**
- `<profile>.schema.json`: open profile schema (2020-12).
  - One `$defs` entry per class, named by `xmi:id`.
  - Narrowed properties, single-or-array and `@list` forms, `{"@id"}` references, language-tagged strings, enumerations
    and patterns.
  - Rules as subschemas.
  - Only what the profile selects (D93, JS-04a removed); a class a selected property leads to but the profile does
    not select gets a stub entry: Type values and identity only (JS-13).
  - A selected class that no selected property leads to is applied to every node of its Type values (`$defs/walk`;
    `WALK` in Pydantic; JS-14).
- `<profile>.entry.schema.json`: entry point, open world (D88).
  - `allOf` of the profile's schema alone; for a composite profile, of its members' schemas plus the composed rules
    (RT-04, D93).
  - Equal to the toolkit's reference entry points, except the additions agreed in the spec.
- `<profile>.unselected.schema.json`: the unselected properties report (JS-12, D88).
  - The closed check of IS 7.3: its errors list the properties no CDIF profile selects, for a reviewer to tell a typo
    from an extension, and undeclared profile content: a property another CDIF profile selects but the entry point's
    profiles do not, its schema description naming the profiles (D91). Not a validity test.
  - Equal to the toolkit's reference files.

**SHACL (section 5, SH)**
- `<profile>.shacl.ttl`: open shapes graph.
  - Class shapes with `sh:targetClass` or `sh:node`.
  - Property shapes with counts and value constraints; ordered lists.
  - The D59 catalog-record exclusion.
  - One rule shape per rule (`sh:or`, `sh:xone`, `sh:not`, comparisons, SHACL-SPARQL), with severity and message.
- `<profile>.entry.shacl.ttl`: entry graph.
  - `owl:imports` of the profile's shapes graph (a composite's: its members'), closed shapes of severity `sh:Info` (the unselected properties report, D88, with
    undeclared profile content as `sh:Info` results naming the profiles, D91;
    validate with Info allowed, pyshacl `allow_infos=True`), `singleRoot`, and the at-least-one-root shape (Q-27).
  - Isomorphic to the reference set, except the agreed additions.
- Deterministic Turtle.

**JSON-LD context (CTX)**
- `<profile>.context.jsonld`: prefixes only, from PackageInformation, so that SHACL can run on the same records as
  JSON Schema.

**Pydantic (section 6, PY)**
- `cdif_models/`: one self-contained module per profile, one module without classes per composite profile (D93), plus
  a hand-written runtime (`_runtime.py`).
  - Pydantic v2 and Python 3.11.
  - Typed classes with CURIE aliases.
  - Callable `@type` discriminators.
  - Open models (`load`).
  - `validate_entry`:
    - the profile's module, or the conjunction over a composite's member modules (D93);
    - record-level checks (one tree, no duplicate `@id`);
    - properties no CDIF profile selects, as `CdifUnselectedWarning` (Q-29, D88; listed by `unselected_properties`);
    - undeclared profile content, as `CdifUndeclaredWarning` naming the profiles (D91; listed by `undeclared_properties`);
    - the rules, run by an interpreter on the JSON form, with three-valued logic for references.
  - The round trip `model_validate` → `model_dump(by_alias=True, exclude_unset=True)` returns the input unchanged.
- The generated package passes `mypy --strict` and ruff, and has its own `pyproject.toml` (version 1.1.0).

**Rules (section 6A, RT)**
- All 90 model rules are translated for JSON Schema and SHACL; warnings and constructs JSON Schema cannot express
  become description notes.
- 85 rules run in Pydantic. 5 are graph-only (inverse paths, `is a value of`) and are left to SHACL.
- `reports/rule_coverage.csv` lists the outcome per rule and target.

**Reports (section 8, REP)**
- `run.md`, `unmapped.csv`, `rule_coverage.csv`, `trace.csv`, `pydantic_notes.md`.
- `divergence_vs_previous.md` with `--previous`: differences from the previous run, grouped by requirement ID.
- `divergence_vs_1.1.md` / `.csv`, written by `tools/compare_1_1.py`, which needs the toolkit.

**Results for CDIF 1.1**
- The entry points equal the reference set for all 7 profiles and 4 composites (JSON) and are isomorphic to it (RDF), apart from the
  agreed additions.
- The 29 test records give the expected result in all three targets.
- The 68 rule fixture instances give the expected result in all targets.
- The 1.1 comparison reproduces 642 of the 647 schema, shacl and profile rows of the toolkit's `divergence.csv`. The
  other 5 are a toolkit finding (see *Open issues*).
- A full run takes about 3 seconds.
- The output of the latest run is committed in [`generated/`](generated/), with its reports and test logs.

## Installation and quick start

Requirements: Python 3.11 or later. Runtime dependencies are lxml and docutils. Tests also need jsonschema, rdflib,
pyshacl, pydantic, mypy and ruff (NF-01).

```bash
git clone <this repository> cdifm2t && cd cdifm2t
python -m venv .venv && . .venv/bin/activate
pip install -e '.[test]'

python -m cdifm2t --model tests/data/cdif-model.xmi --out out/
pytest
```

## Command line

```
python -m cdifm2t --model <cdif-model.xmi> --out <dir>
                  [--targets scope,jsonschema,shacl,context,pydantic]
                  [--previous <dir of an earlier run>]
```

| Option | Meaning |
| --- | --- |
| `--model` | the model release, `cdif-model.xmi` from a toolkit release (the only input, GEN-01) |
| `--out` | output directory; the tool writes nothing elsewhere (OUT-01) |
| `--targets` | comma-separated subset; default all. Each writer can run alone (NF-05) |
| `--previous` | an earlier output directory; writes `reports/divergence_vs_previous.md` (REP-06) |

Exit codes:
- `0` ok;
- `1` model error, or artifact elements not traced (REP-04);
- `2` invalid input (GEN-06).

The comparison with CDIF 1.1 needs the toolkit (its 1.1 inputs, workbook and divergence procedure), so it runs as a
separate script:

```bash
python tools/compare_1_1.py --toolkit <toolkit release> --out out/     # writes out/reports/divergence_vs_1.1.md
```

## What the tool writes

Per profile (`cdifCore`, `cdifDiscovery`, `cdifManifest`, `cdifDataDescription`, `cdifDataStructure`,
`cdifConceptScheme`, `cdifCodelist`):

| File | Content | Requirements |
| --- | --- | --- |
| `<profile>.schema.json` | open JSON Schema of the profile | JS-01 to JS-09 |
| `<profile>.entry.schema.json` | JSON Schema entry point (open world, D88) | JS-10 |
| `<profile>.unselected.schema.json` | unselected properties report: errors name properties no CDIF profile selects (D88) and undeclared profile content (D91); not a validity test | JS-12 |
| `<profile>.shacl.ttl` | open SHACL shapes graph | SH-01 to SH-09 |
| `<profile>.entry.shacl.ttl` | SHACL entry graph | SH-10 |
| `<profile>.context.jsonld` | JSON-LD context (prefixes) | CTX-01 to CTX-03 |
| `scope/<profile>.scope.json` | resolved scope: classes, selected properties, narrowings, rules, reach | RM-10 |
| `cdif_models/<profile>.py` | Pydantic module | PY-01 to PY-19 |

Per composite profile (`CoreDiscovery`, `DiscoveryDataDescription`, `DiscoveryDataDescriptionStructure`,
`cdifComplete`; D93): `<composite>.entry.schema.json`, `<composite>.unselected.schema.json`,
`<composite>.entry.shacl.ttl` (graph `<entryIri>/shapes/entry`) and `cdif_models/<composite>.py` (composition, roots,
composed rules and review data for `validate_entry`).

Shared files:

| File | Content |
| --- | --- |
| `entrypoints.json` | index of the profiles' entry points, same structure as the reference set |
| `composites.json` | index of the composite profiles' entry points, same structure as the reference set (D93) |
| `cdif_models/_runtime.py`, `__init__.py`, `py.typed`, `pyproject.toml` | the rest of the Pydantic package |
| `reports/run.md` | release, versions, counts, errors, warnings (`profile::Class::item`, REP-07) |
| `reports/unmapped.csv` | XMI elements not mapped, and Universe classes no phase-1 artifact uses (REP-02) |
| `reports/rule_coverage.csv` | per rule, class and target: emitted, note, partial or graph-only (REP-03) |
| `reports/trace.csv` | every artifact element → `xmi:id` or decision (REP-04) |
| `reports/pydantic_notes.md` | graph-only rules and plain unions per Pydantic module |
| `reports/divergence_vs_previous.md` | with `--previous` (REP-06) |
| `reports/divergence_vs_1.1.md`, `.csv` | from `tools/compare_1_1.py` (REP-05) |

## Using the Pydantic package

```bash
pip install out/          # the generated package (pyproject.toml at the top of the output)
```

```python
from cdif_models import validate_entry, unselected_properties, undeclared_properties, EntryError, CdifRuleWarning
from cdif_models import CdifUnselectedWarning, CdifUndeclaredWarning
from cdif_models import cdifCore

dataset = validate_entry(record, 'DiscoveryDataDescription')
# the whole entry point: the profile alone, or every member of a composite (D93), record-level checks, composed rules;
# raises EntryError with (profile, location, message) items; warnings are CdifRuleWarning, and a
# CdifUnselectedWarning per property no CDIF profile selects (a typo or an extension; the record stays valid, D88)
# and a CdifUndeclaredWarning per property another profile selects but this entry point's profiles do not (D91)
unselected_properties(record, 'cdifDataDescription')   # the D88 findings as (location, message) pairs
undeclared_properties(record, 'cdifDataDescription')   # the D91 findings, each message naming the selecting profiles

dataset = cdifCore.load(record)     # this module only: open, no unselected properties report; raises pydantic.ValidationError
dataset.name, dataset.model_extra   # snake_case fields, unknown keys kept
dataset.model_dump(by_alias=True, exclude_unset=True) == record   # round trip
```

## How it is checked

```bash
pytest                                        # 452 tests; 3 skip without the toolkit
CDIF_TOOLKIT=<toolkit release> pytest         # also: rule grammar parity, comparison with 1.1
ruff check . && mypy cdifm2t
python tools/traceability.py                  # regenerates spec/traceability.csv
```

| Check | Where |
| --- | --- |
| Input check, resolved model, profile reach equal to the reference | `tests/test_reader.py`, `test_resolve.py`, `test_profiles.py` |
| Entry points and unselected properties reports equal / isomorphic to the reference set; unknown keys and undeclared profile content reported, not rejected (D88, D91) | `tests/test_entry_points.py` |
| Rule translation per construct; the 31 fixtures in all three targets | `tests/test_rules.py`, `test_rule_fixtures.py` |
| Generated files: meta-schema, SHACL-for-SHACL, the 34 records in JSON Schema and SHACL, determinism | `tests/test_artifacts.py`, `test_determinism.py` |
| Pydantic: mypy --strict, ruff, records, round trip, runtime behaviour | `tests/test_pydantic.py` |
| Reports: run, unmapped, trace complete, previous-run diff, run time | `tests/test_reports.py` |
| Comparison with 1.1 reproduces divergence.csv (needs the toolkit) | `tests/test_compare_1_1.py` |
| Independence from the toolkit's code; vendored grammar unchanged | `tests/test_independence.py`, `test_rule_grammar.py` |

## Repository layout

Each folder has a README describing its files.

| Path | Content |
| --- | --- |
| [`spec/`](spec/) | the specification (master copy), its changelog, the generated traceability table, rule fixtures and test records |
| [`cdifm2t/`](cdifm2t/) | the tool: reader, resolved model, writers per target, reports, command line |
| [`tests/`](tests/) | pytest suite and test data (the model release and the reference entry points) |
| [`tools/`](tools/) | the comparison with 1.1 and the traceability generator |
| [`generated/`](generated/) | committed snapshot of a full run on CDIF 1.1: all artifacts, the Pydantic package, the reports, and the test and check logs (13 Dec 2026). Regenerate after a change; do not edit |
| `pyproject.toml` | package metadata, dependencies, ruff, mypy and pytest settings |
| `.gitignore` | build, cache and output folders |

---

## After a specification change

The change process is section 11 of the specification (CHG-01 to CHG-05). There are two cases.

### A. A change to this tool's specification (`spec/SPECIFICATION.md`)

1. **Edit the specification first.**
   - Change or add the requirement rows. Never reuse an ID; mark a dropped requirement as withdrawn, with the reason
     (CHG-04).
   - Record a design question in the decisions register (`Q-nn`, status Open, then Agreed or Changed).
2. **Version it** (CHG-01, CHG-02).
   - Raise the version in the specification header and its status line: minor for compatible changes, major for
     output a consumer would notice.
   - Add a line to `spec/CHANGELOG.md`.
   - Set `SPEC_VERSION` in `cdifm2t/__init__.py`.
3. **Update test data where expectations change.**
   - Rule fixtures: `spec/fixtures/rules/*.json`.
   - Test records: `spec/records/*.json`. Each record states its expectation per target and why.
4. **Change the code.** Cite the requirement IDs in comments where they are implemented (NF-05). Add or adjust a test
   that cites the ID.
5. **Run the checks.**
   ```bash
   pytest && ruff check . && mypy cdifm2t
   CDIF_TOOLKIT=<toolkit release> pytest tests/test_compare_1_1.py tests/test_rule_grammar.py
   ```
6. **See what the change did to the output** (REP-06).
   ```bash
   python -m cdifm2t --model tests/data/cdif-model.xmi --out out-new/ --previous out-old/
   ```
   `out-new/reports/divergence_vs_previous.md` groups every changed file by requirement ID. Check that only the
   intended requirements show changes. Then check `reports/run.md` (no errors) and `reports/trace.csv` (no `UNTRACED`).
7. **Re-run the 1.1 comparison** if the change can affect keys, multiplicities or profile membership:
   ```bash
   python tools/compare_1_1.py --toolkit <toolkit release> --out out-new/
   ```
   Every difference must match a row of the toolkit's `out/divergence.csv`, or be listed as a known toolkit finding in
   `tools/compare_1_1.py` (`KNOWN`) with its explanation.
8. **Regenerate the traceability table** with `python tools/traceability.py` and check the status of the changed IDs.
9. Commit the specification, changelog, test data, code and `spec/traceability.csv` together.

### B. A new model release or a new version of the interface specification (CHG-03)

1. **Get the toolkit release** and regenerate it (`python3 -m generator` in the toolkit). Note the SHA-256 of
   `out/cdif-model.xmi`.
2. **Try it first without replacing anything.**
   ```bash
   CDIF_MODEL=<toolkit>/out/cdif-model.xmi CDIF_REFERENCE=<toolkit>/out/entrypoints CDIF_TOOLKIT=<toolkit> pytest
   ```
   - The parity test shows whether `generator/rule_grammar.py` changed. If it did, copy it to
     `cdifm2t/_vendor/rule_grammar.py` and update the SHA-256 in `tests/test_rule_grammar.py` and
     `cdifm2t/_vendor/README.md`.
   - Failures in `test_entry_points.py` or `test_profiles.py` show where the new release and this tool read the model
     differently.
3. **Review the interface specification's changes** (its decision IDs) and turn each one that affects the output into
   a change of this specification, as in case A.
4. **Replace the test data.**
   - Copy `cdif-model.xmi` and `out/entrypoints/` into `tests/data/` and `tests/data/reference_entrypoints/`.
   - Update the hash in `tests/data/README.md`.
5. **Re-check the fixtures and records** against the new release (CHG-03): `pytest tests/test_rule_fixtures.py
   tests/test_artifacts.py tests/test_pydantic.py`. Adjust instances whose model facts changed, and record why in the
   instance's `why` field and the README of its folder.
6. **Generate and compare.**
   - Run with `--previous` against the last release's output.
   - Run `tools/compare_1_1.py` against the new toolkit's `divergence.csv`. Remove entries from `KNOWN` that the
     toolkit has fixed.
7. Version the specification (minor or major), update the README's release line, regenerate the traceability table and
   commit.

---

## Open issues

**Design decision**
- **Q-30 – co-types in Pydantic.**
  - PY-04 (D18) asks for a generated combined model per co-type. `schema:DataDownload` alone has three co-types (seven
    combinations).
  - Implemented instead: a validator on the client class validates the node as the supplier as well, like the JSON
    Schema `if`/`then`. The typed object is the client class, and the supplier's keys stay in `model_extra`.
  - To decide: keep it, or add combined classes.

**Gaps in this repository**
- **TST-01:** no negative test yet that a malformed XMI (an item outside IS section 2) is rejected with exit code 2.
- **TST-02:** the trace checks artifact → model. The reverse coverage check (every selected class and property, rule
  and enumeration value appears in the output) is not yet a test.
- **TST-06:** the model's `Examples` sections become JSON Schema `examples`, but are not validated. Most are fragments,
  so complete examples have to be identified first.
- **TST-08:** the 30 rule fixtures exist. The per-requirement fixture pairs `spec/examples/<ID>` for the other
  requirements do not. JS-02 to JS-08, SH-02 to SH-08 and CTX-02/03 are covered only indirectly through the
  records and entry-point tests.
- **CTX-05:** the SHACL tests expand the records with their inline prefix context, not with the generated
  `<profile>.context.jsonld`.
- **Traceability:** the status logic counts a requirement as tested only when both code and tests cite it. Some
  test-only requirements (TST-07, TST-09, TST-10, NF-04) are listed as "specified" although tests cover them.
- `spec/fixtures/check_report.md`, `spec/records/records_check.md` and `records_rules_check.md` are design-time
  cross-checks from before the writers existed. The live checks are the tests.

**Repository setup**
- **NF-06, licence:** the licence is to be the toolkit's. No LICENSE file is included until that is confirmed.
- **No continuous integration yet.** A CI job would run `pytest`, `ruff` and `mypy`, and with a toolkit checkout the
  parity and 1.1 comparison tests.
- **Publishing `cdif_models`:** the package builds (PY-17, version `1.1.0`), but where it is published (for example
  PyPI) is not decided.
- **No second model release tried yet:** the procedure in case B has not been run on one.

**Outside this repository**
- **Q-27:** needs a Decision Sheet entry, an amendment of IS section 7.3, and the at-least-one-root shape in the
  toolkit's reference entry points. Until then, the SHACL entry graphs differ from the reference set by this shape.
- **Toolkit finding:** `out/divergence.csv` records a key change `schema:query-input` → `schema:queryInput` on
  `schema:Action` (5 `schema.key` rows), and the rename table in `generator/divergence/artifacts.py` includes it.
  The model keeps `schema:query-input` as the serialized key (IS 5.1, KeyInformation), as 1.1 does. The rows and the
  rename entry should be removed.
- **Q-15:** the test instance set (`spec/records/`) is to be reviewed with the CDIF authors.
- The 1.1 Implementation Guide examples write `schema:additionalType` as a plain string. The model's own Core notes mark
  this as incorrect (see record `R-core-11-string`).
- **w3id IRIs:** to be confirmed by the CDIF authors (Q-03, CTX-04, OUT-04). Until then the schema `$id`s are relative
  file names, and the contexts are files without a published IRI.

**Next phase**
- **Phase 2:** Sphinx/RST documentation with PlantUML (section 7 of the specification, DOC-01 onwards).
