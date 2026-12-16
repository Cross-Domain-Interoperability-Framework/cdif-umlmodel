# Rule construct fixtures (spec section 6A, RT-11, TST-08)

Draft for review, 10 Dec 2026. Model release CDIF 1.1 (`cdif-model.xmi` after D84); moved to CDIF 2.0 (D87) on 15 Dec 2026 (spec 0.13): F01, F07, F11, F14 and F15 follow the 2.0 rules, F22 runs as a synthetic rule, S08 added; S09 added for D90 (spec 0.16).

One fixture per row of the rule construct table. 21 use a real rule from the model (`F01`–`F21`); 10 are synthetic, for constructs no rule uses yet or uses only in a scope rule (`S01`–`S09`, and `F22`, whose rule CDIF 2.0 dropped). Together they cover every row of the table, the three group kinds, conditional rules, warnings, the `profiles composed` placement, the D59 exclusion, the SPARQL target for context classes, copy-down from an abstract class and steps through ordered properties.

## Format (`rules/<id>.json`)

| Field | Content |
| --- | --- |
| `id`, `covers` | fixture ID and the construct-table rows it covers |
| `source` | `xmi:id` of the rule's RuleInformation attribute, or `synthetic\|<rule line>` |
| `rule` | the rule line as in the model |
| `appliesTo`, `modelFacts` | the UML class and the model facts the translation depends on (keys, types, multiplicity, embedding, Type values) |
| `expected.jsonSchema` | the subschema that becomes a member of the class entry's `allOf`; `{"note": …}` where JSON Schema gives only a description note (warnings, graph-only constructs); `{"placement", "schema"}` for an entry-point-only rule |
| `expected.shacl` | the rule shape in Turtle, with prefixes; SPARQL-based shapes carry their `sh:declare` prefixes |
| `expected.pydantic` | what the Pydantic validator does: evaluated, warning, or not checked (graph-only) |
| `helpers` | shared `$defs` the JSON Schema uses (`reference` = an `{"@id"}`-only object, RT-07) |
| `instances` | each with a full JSON-LD `document` (inline prefix context, CTX-01), the JSON pointer `focus` of the node the class rule applies to, and the expected result per target: JSON Schema `pass`/`fail`/`n/a`, SHACL `conforms`/`Violation`/`Warning`, Pydantic `ok`/`error`/`warning`/`n/a` |

Instances contain only what the rule needs; they are not complete records and are not meant to pass the class schemas or shapes as a whole.

## Check

`check_report.md` lists every instance: the JSON Schema subschema (with the `reference` helper) is applied to the node at `focus` with jsonschema (2020-12, meta-schema checked); the SHACL shape is run with pyshacl on the instance parsed as JSON-LD. Result: 68 instances in 29 fixtures, 0 mismatches (model release 1.1; not redone for 2.0). This was the design-time check of the hand-written expectations. Since the writers exist, `tests/test_rule_fixtures.py` runs every instance through the rule forms cdifm2t generates, in all three targets (JSON Schema, SHACL and, through the runtime interpreter, Pydantic), on every test run.

## Findings from building the fixtures

1. **Severity on property shapes.** SHACL reports a result with the severity of the shape that produced it. A warning rule built from property shapes was reported as a Violation until each top-level property shape carried `sh:severity` and `sh:message` itself (F11).
2. **No nested SELECT in SPARQL constraints.** Pre-binding `$this` into a nested SELECT is not defined in SHACL-SPARQL; the first form of `count of P equals count of Q` never fired. The fixture uses `OPTIONAL` + `GROUP BY $this HAVING` (F15).
3. **Reference-typed values compare as `{"@id"}` only.** `dcterms:conformsTo` and `schema:additionalType` of the catalog record are typed `common:Resource`; a CURIE or IRI written as a plain string is a string literal in RDF and does not satisfy `has value <IRI>` (F01 `string-not-iri`). The IG examples write `"schema:additionalType": ["dcat:CatalogRecord"]`, which fails ruleCORE11 under the model.
4. **D59 exclusion in rule shapes.** Every rule shape targeted at `schema:Dataset` needs the exclusion of catalog-record nodes, in the `sh:or` form or, for SPARQL-based rules, as a filter in the query (F01, F20).
5. **Copy-down needs one rule shape per concrete subclass** with its own Type value (F14, abstract `cdi:DataStructure`).
6. **`count of P equals count of Q`** counts distinct values, as RDF does.

## Files

| Path | Purpose |
| --- | --- |
| `README.md` | this description: format, check, findings |
| `check_report.md` | design-time cross-check of every instance (JSON Schema and SHACL expectations) |
| [`rules/`](rules/) | the 31 fixtures, one JSON file each, listed in its README |

Planned (TST-08): `spec/examples/<ID>` fixture pairs for requirements other than the rule constructs.
