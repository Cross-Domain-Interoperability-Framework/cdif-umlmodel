# `generator/` – the CDIF UML model generator

Reads `../workbook_src/*.csv` (never the xlsx) and `../docs/`, checks them and, in the later stages, writes the
normative XMI of the CDIF UML model (D27). Plan and status: [`../GENERATOR_PLAN.md`](../GENERATOR_PLAN.md).
All six stages are done: 1 loader and checks, 2 Universe model, 3 XMI writer, 4 profile packages, 5 comments, 6 divergence report, entry points and the EA round-trip hand-over ([`tools/EA_ROUNDTRIP.md`](tools/EA_ROUNDTRIP.md)).

## Use

```bash
python3 -m generator                       # from the folder above; checks, builds the Universe, writes and validates the XMI
python3 -m generator --src DIR --out DIR   # another CSV folder / output folder ($CDIF_WB_SRC also works)
python3 -m generator.divergence            # Stage 6 alone: divergence report and entry points
python3 -m unittest discover -s generator/tests -t .

# optional: Eclipse UML2 Diagnostician on the written XMI (needs Maven; details in tools/uml2val/README.md)
mvn -q -f generator/tools/uml2val/pom.xml compile exec:java -Dexec.args="$PWD/out/cdif-model.xmi"

# EA round trip (tools/EA_ROUNDTRIP.md): import out/cdif-model.xmi in EA, export as XMI 2.5.1, then
python3 generator/tools/compare_xmi.py out/cdif-model.xmi ea_export.xmi --report out/ea_roundtrip.md
```

Exit code 1 when a check reports an error; the later stages do not run on such a workbook. Output: `out/cdif-model.xmi` (Universe and profile packages, with comments), `out/generator_report.md`, `out/model_trace.csv` (workbook row → xmi:id), `out/divergence_report.md` and `out/divergence.csv` (Stage 6), `out/entrypoints/` (D75 (1)).

## Modules

| Module | Purpose |
|---|---|
| `load.py` | All sheets as typed records with their workbook row numbers. Derived facts: hierarchy (D17), RDF types (D40), union flattening (U7), primitive narrowing and conformance (D63), profile selection and narrowing rows (D75), composition by intersection (D57, GQ-29). |
| `rule_grammar.py` | Parser for the rule expressions (If, Then, Properties (group kinds)): the D22 grammar with the D62, D66 and GQ-36 additions. |
| `names.py` | Planned UML names and xmi:ids (D13, D41, D42, D58, D72, D74, D75), shared by the checks and the later stages, so that checked and written names are identical. |
| `checks.py` | Checks C01–C19 and C21 (C20 retired by D93) and warnings W01–W02; each finding names sheet, row, check and decision. |
| `model.py` | Stage 2: in-memory UML (Model, Package, Class, DataType, PrimitiveType, Enumeration, Property, Association, Dependency, Generalization, value specifications); every element registered under its xmi:id (D42). |
| `build_universe.py` | Stage 2: the CDIFUniverse packages from the checked workbook: PackageInformation, primitive and pattern types, classes, data types, enumerations, unions, attributes and associations, id attributes, catalogue classes, Key/Pattern/RuleInformation, rdfType / coType / uses dependencies; each element records its workbook row. |
| `__main__.py` | Command line; writes the report. |
| `build_profiles.py` | Stage 4: the CDIFProfiles packages (D75, D78): PackageInformation, SelectionInformation, profile classes and profile unions only where a row narrows, RuleInformation with the profile's rules, recommended rows and the conformance rule; the CDIFComposites packages (D92, D93): PackageInformation with the entry IRI and `<Composite>_hasMember_<Profile>` dependencies; `build_model()` runs Stages 2 and 4. |
| `comments.py` | Stage 5: one rST ownedComment per element (D26, D43): docs/ sections plus the Source definition from the pinned releases; generated texts for unions, enumerations, catalogue classes, Universe packages, pattern and information types, profile classes and unions; profile notes on SelectionInformation and the profile class (D72, D75); reports docs/ entries without an element; `invalid_comments()` parses every body with docutils. |
| `divergence/` | Stage 6: `draft.py` reads the draft model (`review-1.1/inputs/model/cdif-universe.xmi`); `model_diff.py` compares it with the generated model (packages, classes, properties, profiles); `artifacts.py` compares the composed profiles with the 1.1 JSON Schemas and SHACL (both sides composed); `entrypoints.py` writes the D75 (1) entry points; `report.py` writes the report and CSV; `common.py` holds the kind rules (decision refs per kind of difference); `aliases.csv` and `property_aliases.csv` map draft classifiers and properties without a successor by name. |
| `xmi.py` | Stage 3: canonical XMI (UML 2.5 / XMI 2.5.1, element style as DDI-CDI 1.1b): D42 ids, uuids and suffixes, href to the OMG primitive types, D48 order; deterministic. |
| `validate_xmi.py` | Stage 3: structural check of the XMI (ids, uuids, idrefs, hrefs, association ends, suffixes); `python3 -m generator.validate_xmi FILE`. |
| `tools/check_uml.py` | UML constraints without Eclipse: members_distinguishable, redefinition consistency, dependency names. |
| `tools/compare_xmi.py` | Compares an EA or Papyrus export with the generated XMI by qualified names (round trip, Stage 6): classifiers, literals, properties (multiplicity, type, aggregation, isOrdered, isReadOnly, defaults, redefinitions), dependencies, comments, kept xmi:ids; `--report FILE.md`. |
| `tools/EA_ROUNDTRIP.md` | The EA round-trip hand-over: steps, what the comparison checks, how results feed back. |
| `tools/uml2val/` | Maven project running the Eclipse UML2 Diagnostician on the XMI (authoritative check; needs Maven Central or Eclipse). |
| `tests/test_checks.py` | The current workbook, plus one negative fixture (a copy of the CSVs with one defect) per check. |
| `tests/test_profiles.py` | Stage 4: ids equal the plan, rows traced, SelectionInformation, redefinitions only where narrowed, multiplicities, profile unions, dependencies, PackageInformation, rules, the D57 composition recomputed from the model, XMI valid. |
| `tests/test_divergence.py` | Stage 6: draft reader, every draft classifier matched, aliases resolve, every difference classified, samples, an alias removed shows as unmatched, deterministic output, entry points (JSON and Turtle), the round-trip comparer detects a changed aggregation and isOrdered. |
| `tests/test_comments.py` | Stage 5: every docs/ entry placed, valid rST, no bootstrap or literalinclude left, D26 heading order, samples, an unplaced docs file reported, XMI deterministic and valid with comments. |
| `tests/test_xmi.py` | Stage 3: byte-identical rerun, structure, UML constraints, namespaces, every element written once, uuids, D48 order, negative validation. |
| `tests/test_universe.py` | Stage 2: ids equal the Stage 1 plan, counts against the workbook, every row traced, references resolve, single generalization, members distinguishable, D19/D47 aggregation, D38 identity, GQ-13 rdfType dependencies, unions, RuleText. |

## Checks

| Code | Check | Decisions |
|---|---|---|
| C01 | Names are identifiers | D41 (1) |
| C02 | Prefixes declared in Namespaces | D10, D31, D42 (4) |
| C03 | Every value type defined | D46, D72 GQ-20 |
| C04 | Sheet integrity (controlled values, duplicates, cardinalities, no Included = no) | D27, D75 |
| C05 | Hierarchy, co-types, Type values | D17, D18, D40 |
| C06 | Union alternatives | D73 U1, U5, U6 |
| C07 | No inheritance of unions | D73 U4 |
| C08 | Acyclic union nesting | D73 U7 |
| C09 | Distinguishability (unions that type a value) | D73 U8, D46, D63, D74 |
| C10 | Catalogue conformance and max | D15, D63 |
| C11 | Profile composition satisfiable | D57, GQ-29 |
| C12 | Selection rows resolve and only narrow | D12 (7), D75 |
| C13 | No reference to identity-forbidden classes | D71 |
| C14 | Rules parse and resolve | D22, D56, D62, D66, D72 |
| C15 | Member names distinguishable | D13, D41 (3) |
| C16 | Relationship names unique per package | D13, D41 (2), D58 |
| C17 | xmi:id unique, no reserved names | D42, D74 |
| C18 | Range values | D66 |
| C19 | Profiles: roots, value form | D57, D65, D66, D93 |
| C21 | Composites: members are profiles, unique ID, https entry IRI | D92, D93 |
| W01, W02 | Open rows; pending D32 | D01, D32 |

## Report (`../out/generator_report.md`)

Checks with counts, all findings, records loaded, planned elements per package (with a legend of the element kinds),
unions used only as catalogue widest types (D74), the profile packages (selection, profile classes, narrowing; D75),
Universe properties outside each profile (D12 (7)), the composites (D93), and rules per profile; Stage 5 comments; Stage 3 XMI
checks; Stage 6 summary.

## Divergence report (`../out/divergence_report.md`, `../out/divergence.csv`)

One line per difference between the draft UML model and the generated model (packages, classes, properties, profiles),
and between the composed profiles and the 1.1 JSON Schemas and SHACL files (the checklist for the downstream
generators, D28). Each line carries decision refs: from the alias tables, else the workbook row's Decision refs, else
the rule for its kind (`divergence/common.py`, KIND_RULES); the summary counts the lines classified by rule only.
