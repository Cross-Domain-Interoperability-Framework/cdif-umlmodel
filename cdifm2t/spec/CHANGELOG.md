# Changelog of the specification

Versions 0.1 to 0.9 are of 10 Dec 2026, written in a shared document for discussion and moved here as version 0.9. Later versions are edited in this repository.

| Version | Change |
| --- | --- |
| 0.14 | D88 (amends D82 (3) and D84 (2)): the closed check of the entry points becomes a report, not a validity test; all CDIF schemas are open world. JS-10: the entry schema is `allOf` of the profile schemas only. JS-12 added: the unselected properties report `<profile>.unselected.schema.json` carries the closed entries. SH-10: closed shapes of severity `sh:Info` with a message, one per Type value over the union of the classes sharing it (no `sh:or` of per-class shapes); validity is judged with Info allowed. PY-02, PY-05, PY-10, PY-18: `validate_entry` warns with `CdifUnselectedWarning` instead of raising; `unselected_properties` added; shared Type values allow the union of keys, as in SHACL. JS-04, RM-09, TST-05, Q-10, Q-28 reworded; Q-29 changed. Test records X-unknown-root and X-unknown-nested now expect acceptance. |
| 0.13 | Model release CDIF 2.0 (toolkit branch `toolkit-align-2.0`, D87), case B of the change process (CHG-03). RT-05: boolean values `true` / `false` in rules (grammar D87) compare as JSON booleans and `xsd:boolean` literals; synthetic fixture S08 added. RT-12: embedded nodes without `@id` count as distinct blank nodes in Pydantic too (fixture F15 found the runtime counting them as one). RM-06: a narrowing applies per class, not per redefined property (2.0 narrows inherited properties differently on sibling classes). Rule grammar re-vendored (GEN-05). Test data, fixtures and test records moved to the 2.0 release; every changed instance says why. |
| 0.12 | Implementation stage 4 (reports). REP-05: the 1.1 comparison runs as `tools/compare_1_1.py` (needs the toolkit; GEN-01, GEN-04). CMP-03: only the D05 OWL-Time renames; the `schema:query-input` rows of `divergence.csv` recorded as a toolkit finding. REP-07: `profile::Class::rule` form, graph-only rules warned. |
| 0.11 | Implementation stage 3 (Pydantic). Q-29 agreed: closed check in `validate_entry` (PY-05, PY-10 amended, PY-18 added). PY-04: plain union where Type values do not decide. PY-19 (rule evaluation order, three-valued logic) added. Q-30 (co-types as validator instead of combined classes) raised. Test record R-ds-04 corrected. |
| 0.10 | Clarifications from implementation stage 2: JS-10 and SH-10 name what the comparison with the reference set leaves out; JS-04a (route-only properties and reach entries in profile schemas) added. No decision changed. |
| 0.9 | Q-27 (at-least-one-root check in each SHACL entry graph) and Q-28 (records are one tree, no top-level `@graph`) agreed; SH-10 and JS-03 amended. Master copy moved to this repository (CHG-05). |
| 0.8 | First test instance set: 8 valid records, 11 entry-point cases, 10 rule counter-examples; Q-27 and Q-28 raised. |
| 0.7 | 29 rule construct fixtures (22 from model rules, 7 synthetic), cross-checked with jsonschema and pyshacl. RT-03 (severity on property shapes), RT-05 (reference-typed values compare as `{"@id"}`), RT-06 (empty array is absent), RT-08 (one shape per concrete subclass, D59 exclusion in rule shapes) amended; RT-12 (no nested SELECT, distinct counts) added. |
| 0.6 | Q-26 agreed (the record's `@context`, published context IRI). |
| 0.5 | Section 6B: JSON-LD context (CTX), plain text from rST (TXT), comparison with 1.1 (CMP); TST-04 points to CMP. Q-23 to Q-25 agreed. |
| 0.4 | Section 6A: rule translation (RT-01 to RT-11) and construct table; Q-23 to Q-25 raised. |
| 0.3 | Pydantic plan: PY-10 to PY-17, construct mapping; Q-18 to Q-22 agreed. |
| 0.2 | Q-01 to Q-17 agreed; OPEN markers replaced by decisions; JSON-LD context added to the output catalogue. |
| 0.1 | First draft: sections 1 to 11, 17 open questions. |
