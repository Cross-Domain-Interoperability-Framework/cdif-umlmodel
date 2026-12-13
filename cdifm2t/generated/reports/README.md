# `generated/reports/` – reports of the run

Every difference and omission of the run, so nothing is dropped silently (spec section 8).

| File | Content | Requirement |
| --- | --- | --- |
| `run.md` | tool and specification version, model release, targets, counts, errors (none) and warnings, as `profile::Class::rule` | REP-01, REP-07 |
| `unmapped.csv` | 1,139 rows (details below) | REP-02 |
| `rule_coverage.csv` | 513 rows, one per rule, class and target, with the outcome (details below) | REP-03 |
| `trace.csv` | 11,308 rows (details below) | REP-04 |
| `pydantic_notes.md` | per Pydantic module: rules left to SHACL, and unions decided without a discriminator (none in 1.1) | PY-04, RT-09 |
| `divergence_vs_previous.md` | differences from the previous delivered output (stage 4), grouped by requirement: none | REP-06 |
| `divergence_vs_1.1.md` | comparison with the published CDIF 1.1 files (details below) | REP-05, CMP-01 to CMP-04 |
| `divergence_vs_1.1.csv` | the 642 generated difference rows with the column `In divergence.csv` (all `yes`) | REP-05 |

`unmapped.csv` lists XMI elements the tool does not carry into any phase-1 artifact, each with its reason:
- 376 association-owned ends;
- 39 «uses» dependencies;
- 717 comments on metadata types;
- 7 Universe classes no profile uses, marked "not in phase-1 artifacts".

`rule_coverage.csv` outcomes:
- JSON Schema: 124 emitted, 47 description notes (warnings and constructs JSON Schema cannot express).
- SHACL: 171 emitted.
- Pydantic: 166 emitted, 5 graph-only.

`trace.csv` links every element of every generated file (`$defs` entries and properties, shapes and property shapes,
Python classes, fields and validators, context prefixes) to its `xmi:id` or to the decision it comes from. None are
`UNTRACED`.

`divergence_vs_1.1.md`:
- Per area, the generated difference rows and how many match the toolkit's `divergence.csv`: schema 416/416,
  shacl 37/37, profile 189/189.
- The 5 rows explained as a toolkit finding (`schema:query-input` keeps its key, IS 5.1).
- The items below the granularity of `divergence.csv`, for review.
