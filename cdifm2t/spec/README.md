# `spec/` – specification and test data

The master copy of what cdifm2t writes and how that is checked (CHG-05), together with the test data written from it.
Changes to the tool start here (see *After a specification change* in the [main README](../README.md)).

| Path | Purpose |
| --- | --- |
| `SPECIFICATION.md` | the specification (details below) |
| `CHANGELOG.md` | version history of the specification (0.1 to 0.13) and what each version changed |
| `traceability.csv` | **generated** by `tools/traceability.py` (details below); do not edit by hand |
| [`fixtures/`](fixtures/) | rule construct fixtures (RT-11, TST-08): format, findings and the 30 fixtures in `fixtures/rules/` |
| [`records/`](records/) | the test instance set (Q-15, TST-05 to TST-07): valid records, entry-point cases, rule counter-examples |

`SPECIFICATION.md` has:
- sections 1 to 11 with requirement IDs (GEN, OUT, RM, JS, SH, PY, RT, CTX, TXT, CMP, DOC, REP, NF, TST, CHG);
- the construct tables;
- the decisions register (Q-01 to Q-30).

`traceability.csv` has one row per requirement, with these columns:
- section and statement;
- decisions and open questions;
- the fixtures and test records that cover it;
- the code and test locations that cite it;
- status: specified, implemented, tested or test data.

The specification refers to the toolkit's *interface specification for downstream generators* ("IS"). The IS defines
what the model means; this specification defines output form, Pydantic conventions, documentation, reports and tests
(GEN-02).
