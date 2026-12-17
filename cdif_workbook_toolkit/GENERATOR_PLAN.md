# CDIF model generator: plan (5 Dec 2026)

Anchor document for building the generator (D27): the UML model is generated from the workbook, never edited.
After a conversation summary, work resumes from this file, the decision sheet and the files listed under Status.

## Goal and scope

`generator/` (Python 3, no Eclipse dependency) reads `workbook_src/*.csv`, the rST files under `docs/` and the pinned
sources, checks them, builds an in-memory UML model and writes **one canonical XMI file** (UML 2.5 / XMI 2.5.1,
namespaces `http://www.omg.org/spec/UML/20131001` and `http://www.omg.org/spec/XMI/20131001`, D48), plus a report.
Out of scope here: the downstream generators (JSON Schema, SHACL, Pydantic, rST, PlantUML via UCMIS/Acceleo, D27/D28);
they consume the XMI.

## Inputs

| Input | Use | Reader |
|---|---|---|
| `workbook_src/*.csv` (columns in `wb_schema.py`) | all model content | new `generator/load.py` (CSV only; never the xlsx) |
| `wb_schema.PRIMITIVES` | primitive types, packages, base types (D72 GQ-20) | load.py |
| `docs/<prefix>/<Name>.rst` | Definition, Examples, Explanatory notes (D43) | `docs_tools/docs_reader.py` |
| `sources/schemaorg-current-https.jsonld`, `sources/ddi-cdi-1.1b.xmi`, `sources/vocab/*` | Source definitions (D26, D51) | `schemaorg_info.py`, `ddicdi_info.py`, `vocab_info.py` |
| decision sheet | the rules the generator implements | read by me, cited per element in the code |

## Output

- `out/cdif-model.xmi`: one model `CDIFModels` with `CDIFUniverse` and `CDIFProfiles` (D48).
- `out/generator_report.md`: check results (errors stop the run, warnings listed), element counts per package,
  rules the generator could not place, unused Universe properties per profile (D12 (7)).
- `out/divergence_report.md`, `out/divergence.csv` (stage 6): generated model vs `review-1.1/inputs/model/cdif-universe.xmi` (the draft model) and vs the 1.1 JSON Schemas and SHACL, classified against the decisions (D28).
- `out/entrypoints/` (stage 6): per profile a JSON Schema and a SHACL entry point (D75 (1)), the unselected-properties
  report `<profile>.unselected.schema.json` (D88) and `entrypoints.json`.

## Stages

Each stage ends with a delivered result and its test; the next starts only when it passes.

### Stage 1: loader and checks (`generator/load.py`, `generator/checks.py`)
- Load all sheets into typed records (dataclasses): Profile, Namespace, Class, Property, CatalogueEntry, UnionAlt,
  EnumLiteral, Pattern, Selection, Rule; keep the CSV row number for messages.
- Derived facts: Universe hierarchy (Specializes, D17), RDF types (Type values, D40), union flattening (U7),
  profile composition (D57, parent rows to subclasses D72 GQ-29; reuse `extract/compose_check.py` logic),
  catalogue conformance (D63; reuse `extract/catalogue_widest.py` logic).
- Checks, as errors: names are identifiers (D41 (1)); prefixes in Namespaces; every Value type defined; U1, U4, U7, U8
  (D73); catalogue conformance and max (D15, D63); composition conflicts (D57); redefinition conformance per profile
  (D12 (7)); references to identity-forbidden classes (D71); rule expressions parse against the D22 grammar
  (D62, D66, D72 additions); unique association and dependency names per package (D13, D41 (2)); xmi:id uniqueness (D42).
- Test: run on the current workbook: 0 errors expected (the workbook build already reports 0 problems); add
  negative fixtures (`generator/tests/`) for each check.

### Stage 2: in-memory UML model (`generator/model.py`, `generator/build_universe.py`)
- Element classes mirroring the UML metaclasses used: Model, Package, Class, DataType, Enumeration(+Literal),
  PrimitiveType, Property, Association, Generalization, Dependency, Comment, ValueSpecification
  (LiteralString/Integer/Boolean/Unlimited). Every element gets its D42 id when created.
- Universe: packages per Namespaces row with elements (skip empty, D72 GQ-03), reserved packages `common`, `unions`,
  `patterns`, `xsd`; PackageInformation data type per package (D10, D31, D48, D65, D72 GQ-05); classes / data types /
  enumerations / unions; attributes (primitive, pattern, enumeration, data type) vs associations (class or union
  typed, D47) with aggregation from Embedding (D19); ordered (D35); `id` attribute (D38, D72 GQ-16); generalizations
  (D17); PatternInformation, KeyInformation, RuleInformation (D36, D41 (4), D22, D56, D66, RuleText syntax D72 GQ-07);
  catalogue classes `<Prefix>Properties` (abstract) with their entries (D15, D72 GQ-17); named dependencies
  `_rdfType_`, `_coType_`, `_uses_` (D40, D18, D15; prefix rule D58); PrimitiveType generalizations (D63).
- Test: element counts against the workbook (classes, properties, unions, literals, rules), every workbook row
  mapped to exactly one element (trace table in the report).

### Stage 3: XMI writer (`generator/xmi.py`)
- Canonical XMI (element style, as DDI-CDI 1.1b): ids and uuids per D42, suffixes `.generalization`, `.ownedEnd`,
  `.ownedComment`, `.lowerValue`, `.upperValue`, `.defaultValue`, `.specification`; standard primitives by href to
  the OMG PrimitiveTypes (D46); order per D48 (5); deterministic output (byte-identical on rerun).
- Validation: `d12test/check_uml.py` (members_distinguishable, redefinition consistency, dependency names) on the
  output; Eclipse UML2 Diagnostician if `uml2val/` (Maven, org.eclipse.uml2 5.0) can be resolved in this workspace,
  otherwise in your Eclipse.
- Test: rerun determinism; well-formed XML; Papyrus-style load check (all hrefs and idrefs resolve).

### Stage 4: profile packages (`generator/build_profiles.py`)
- One package per Profiles row (D12, D75), holding its own rows only: SelectionInformation with one attribute per
  selected class (typed by the Universe class, default value the selected property CURIEs; parent rows to subclasses
  D72 GQ-29); profile classes specializing their Universe class only where a row narrows, with redefinitions of the
  narrowed members (higher Min, lower Max, narrower type); a narrowed union becomes a profile union with the Universe
  union's name that specializes it and redefines the dropped alternatives [0..0], and types the member (D12 (5), D78);
  PackageInformation with profileRoot [1..*] as Universe qualified names (D65 as amended by D75), repeatableValueForm
  (D66); `<Client>_dependsOn_<Supplier>` package dependencies (D72 GQ-04; replaced by D93 with composite packages in
  `CDIFComposites` and `<Composite>_hasMember_<Profile>` dependencies); RuleInformation with the profile's rules
  and recommended / range rules (D22, D56, D66). No [0..0] exclusions (D75 (4)).
- Composition is not materialized: generators combine a profile with its dependencies (since D93: a composite's members) through an entry point (JSON
  Schema allOf, SHACL owl:imports; D75 (1)); Stage 6 writes these entry points next to the XMI as a reference set.
- Test: SelectionInformation equals Workbook.selected(); redefinitions equal the Stage 1 narrowing rows; the D57
  composition check reproduced from the model; each profile's class list equals the docs check membership.

### Stage 5: comments (`generator/comments.py`) - done (6 Dec 2026; D79)
- One ownedComment per element in rST (D26, D43): Definition, Source definition (pinned release), Examples,
  Explanatory notes; generated definitions for unions and enumerations (D71 (4)); profile classes get the profile notes
  only (D72 GQ-33); `.. bootstrap:` comments dropped; `.. literalinclude::` expanded (D43 (10)).
- Test: `docs_tools/check_docs.py <wb> docs all` passes; every ownedComment parses as rST.
- Result: 1,337 ownedComments; every docs/ entry placed (0 unplaced), every body valid rST (docutils, warning level);
  12 properties stay without a comment (no docs/ text, no source definition: key members, LanguageTaggedValue,
  DescriptorValueEntry, three catalogue members, cdi:isDefinedByRepresentedVariable). Associations, dependencies and
  enumeration literals get a comment only where docs/ has one. Eclipse UML2 Diagnostician: 0 errors, 0 warnings.

### Stage 6: divergence report and hand-over (`generator/divergence/`) - done (6 Dec 2026; D80)
- Compare the generated XMI with the current model (classes, properties, multiplicities, types, names) and classify
  each difference by decision ref; list what the downstream generators need to verify against the 1.1 artifacts (D28).
- Hand-over for the EA round trip (on your machine): import, export, `d12test/compare_xmi.py` (ids kept? package
  dependencies kept? aggregation kinds and defaults kept?) - results feed back as decisions if needed.
- Result: 1,130 differences, every one with decision refs (alias 40, workbook row 791, kind rule 299); all 75 draft
  classifiers matched (60 by name, 15 through aliases.csv); entry points for the seven profiles. The comparer is
  `generator/tools/compare_xmi.py` (extended: aggregation, isOrdered, defaults, literals, comments, kept ids); steps in
  `generator/tools/EA_ROUNDTRIP.md`.
- Test: `tests/test_divergence.py`.

## Decisions the generator implements (index)

D10 D11 D12 D13 D14 D15 D16 D17 D18 D19 D21 D22 D23 D24 D25 D26 D27 D29 D31 D35 D36 D38 D40 D41 D42 D43 D46 D47 D48
D49 D50 D52 D53 D55 D56 D57 D58 D59 D60 D63 D64 D65 D66 D69 D70 D71 D72 D73 D74 D75 D76 D77 D78 D79 D80; open: D32 (TabularTextDataSet: no
properties generated until decided). Details per question: `reports/generator_questions.md`.

## Conventions for the code

- Pure functions from records to elements; no global state; one module per stage; `python3 -m generator` runs all.
- Every element records the workbook row (sheet, row) and the decisions applied, for the report and the trace table.
- Errors carry sheet, row and the decision or rule violated.
- Output is deterministic: sorted per D48 (5), no timestamps in the XMI.

## Status

| Stage | State | Files |
|---|---|---|
| Plan | done 5 Dec | GENERATOR_PLAN.md |
| 1 Loader and checks | done 6 Dec (D74, D75 applied): 0 errors, 2 warnings (D32) | generator/load.py, rule_grammar.py, names.py, checks.py, __main__.py, tests/test_checks.py; out/generator_report.md |
| 2 Universe model | done 6 Dec: 1,478 elements = planned ids, every Universe row traced; choices confirmed as D76 | generator/model.py, build_universe.py, tests/test_universe.py; out/universe_trace.csv, report section Stage 2 |
| 3 XMI writer | done 6 Dec: out/cdif-model.xmi deterministic, 0 structural and 0 UML-constraint problems; Eclipse UML2 Diagnostician: 0 errors, 0 warnings (after D77; the first run's 233 multiplicity_of_composite warnings are now also caught by check_uml.py) | generator/xmi.py, validate_xmi.py, tools/check_uml.py, tools/compare_xmi.py, tools/uml2val/, tests/test_xmi.py |
| 4 Profiles | done 6 Dec: 7 packages, 98 SelectionInformation entries, 12 profile classes + 3 profile unions, 15 redefinitions; ids = plan; composition reproduced from the model; 0 structural and UML-constraint problems (D78) | generator/build_profiles.py, tests/test_profiles.py |
| 5 Comments | done 6 Dec: 1,337 rST ownedComments, every docs/ entry placed, valid rST; Eclipse 0/0 (D79) | generator/comments.py, tests/test_comments.py |
| 6 Divergence report, EA hand-over | done 6 Dec: 1,130 differences classified, entry points, round-trip comparer and hand-over (D80) | generator/divergence/, tools/compare_xmi.py, tools/EA_ROUNDTRIP.md, tests/test_divergence.py; out/divergence_report.md, out/divergence.csv, out/entrypoints/ |
| D81 UCMIS conformance | done 9 Dec: LiteralInformation per package (no EnumerationLiteral.specification), Identifier and DescriptorValueEntry as classes with Identity forbidden, C05 exempts untyped value classes, UCMIS item check in check_uml.py; 0 errors, 2 warnings; 83 tests; 1,131 differences; Eclipse 0/0 | names.py, build_universe.py, comments.py, checks.py, tools/check_uml.py, tests/test_universe.py |
| D82 interface for downstream generators | done 9 Dec: PropertyInformation (132 CURIEs), check_uml vocabulary check, C05 untyped-value-class check, closed entry points (JSON Schema closed $defs, SHACL sh:closed shapes); 87 tests; interface specification final; Eclipse 0/0 | names.py, build_universe.py, comments.py, checks.py, tools/check_uml.py, divergence/entrypoints.py, tests |
| D83 validation options | done 9 Dec: xsd.PatternInformation (6 lexical patterns), grammar predicates less than / at most / is an IRI in namespace, R-DISC-12, R-DD-12, 4 range rules (extract/apply_d83.py), specific texts for generated rules and a check that every rule has one, single-root SPARQL check in the SHACL entry points; 90 tests; Eclipse 0/0 | wb_schema.py, build_universe.py, names.py, comments.py, rule_grammar.py, divergence/entrypoints.py, extract/apply_d83.py, tests |
| Review 2 corrections | done 9 Dec: conformance conditions as IRIs (F05), rule descriptions without pipeline text (F48), selections of required properties (F52) and check C20, four SKOS note properties (F14, D25), unions:ResourceOrURI dropped (F46); entry points: DataTypes closed in SHACL (F53), list members (N3), one closed shape per class for shared Type values (N1); spec and description corrected; 93 tests; Eclipse 0/0; D84 open | extract/apply_review2.py, checks.py, build_profiles.py, divergence/entrypoints.py, tests |
| D84 open points of review 2 | done 9 Dec: Statistics.statistic [0..*], CategoryStatistics [0..1]; distribution [0..*] in Core and Manifest; dcat package (referenced_prefixes, amends GQ-03); entry points closed over all profiles' selections, reach without subclass expansion; single root with back-links; rule semantics in rule_grammar.py; 94 tests; Eclipse 0/0 | workbook_src, load.py, names.py, build_universe.py, divergence/entrypoints.py, rule_grammar.py, tests |
| EA round trip | on your machine | tools/EA_ROUNDTRIP.md |
