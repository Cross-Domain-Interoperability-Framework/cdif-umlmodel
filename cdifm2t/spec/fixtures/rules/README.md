# `spec/fixtures/rules/` – rule construct fixtures

One JSON file per fixture (spec section 6A, RT-11, TST-08); the format is described in
[`../README.md`](../README.md). `F*` use a real rule of the model, `S*` are synthetic rules for constructs no model
rule uses yet. Each instance carries the expected result for JSON Schema, SHACL and Pydantic;
`tests/test_rule_fixtures.py` runs every instance through the rule forms the writers generate, in all three targets.

| File | Rule | Applies to | Covers | Instances |
| --- | --- | --- | --- | --- |
| `F01.json` | ruleCORE08 | `schema.Dataset` | Path P1/P2; P has value V (IRI); D59 exclusion | 4 |
| `F02.json` | ruleCORE09 | `schema.Dataset` | every item of P where (C); not / or; P has value V (CURIE); P present | 3 |
| `F03.json` | ruleCORE10a | `cdif.Identifier` | every value of P where (F) PRED; is a literal; not ( PRED ); matches pattern (value predicate); SPARQL target for a context class (RT-08) | 3 |
| `F04.json` | recCOREDatasetDescription | `schema.Dataset` | P present; severity warning | 2 |
| `F05.json` | ruleDD08 | `schema.Dataset` | P absent; and; every item of P where (C) | 2 |
| `F06.json` | ruleDD09 | `schema.Dataset` | profiles A and B composed; @type contains X; every item of P where (C) | 2 |
| `F07.json` | ruleDS01 | `schema.Dataset` | conditional (if/then); some item of P where (C); @type contains X; P present | 3 |
| `F08.json` | ruleDD04 | `cdi.InstanceVariable` | P has value V (string); PATHS requirement forbidden; conditional (if/then); severity warning | 2 |
| `F09.json` | ruleMF01 | `schema.DataDownload` | @type contains X (condition); PATHS cardinality m..n | 3 |
| `F10.json` | ruleDS02 | `cdi.DimensionalDataStructure` | PATHS values restricted to A, B | 2 |
| `F11.json` | ruleDS07 | `cdi.LongDataStructure` | P has exactly n items where (C); severity warning | 3 |
| `F12.json` | rangeGeoCoordinatesLatitude | `schema.GeoCoordinates` | every value of P PRED; is between a and b; Universe rule (no profile) | 2 |
| `F13.json` | rangePhysicalMappingIndex | `cdif.PhysicalMapping` | is at least a | 2 |
| `F14.json` | ruleDS11 | `cdi.DataStructure` | every value of P where (F); Path P1/P2; abstract appliesTo (copy-down) | 2 |
| `F15.json` | ruleDS08 | `cdif.ForeignKey` | count of P equals count of Q; severity warning | 2 |
| `F16.json` | ruleCL02 | `skos.Concept` | (inverse of P); P equals Q | 2 |
| `F17.json` | ruleCL05 | `skos.Concept` | P disjoint with Q / with this; this | 2 |
| `F18.json` | ruleDISC12 | `cdif.VariableMeasured` | P less than Q / P at most Q | 2 |
| `F19.json` | ruleCL03 | `skos.Concept` | P unique per language | 2 |
| `F20.json` | ruleDD05 | `schema.Dataset` | is a value of PATH; severity warning | 2 |
| `F21.json` | ruleCORE01 | `schema.Dataset` | group: at-least-one-of | 3 |
| `F22.json` | ruleDISC03 (dropped in 2.0; run as synthetic) | `time.ProperInterval` | group: mutually-exclusive (with or-groups) | 2 |
| `S01.json` | synthetic | `cdif.VariableMeasured` | P less than Q | 2 |
| `S02.json` | synthetic | `cdif.PhysicalMapping` | is at most b | 2 |
| `S03.json` | synthetic | `cdi.InstanceVariable` | is in scheme <IRI> | 2 |
| `S04.json` | synthetic | `cdi.InstanceVariable` | is an IRI in namespace <IRI> | 2 |
| `S05.json` | synthetic | `cdi.RepresentedVariable` | group: exactly-one-of | 3 |
| `S06.json` | synthetic | `schema.Dataset` | some item of P where (C) through an ordered property | 2 |
| `S07.json` | synthetic | `schema.Dataset` | P matches pattern "R" (condition) | 4 |
| `S08.json` | synthetic | `cdi.TabularTextDataSet` | P has value true (boolean value, D87) | 5 |
| `S09.json` | synthetic | `schema.DataDownload` | ( one or more of PATH ); PATH has type X (D90) | 3 |

30 fixtures, 74 instances.
