# `tools/` – helper scripts

Scripts that are not part of the tool's run. Requirement IDs cited here count as implementation locations in
`spec/traceability.csv`.

| File | Purpose | Requirements |
| --- | --- | --- |
| `compare_1_1.py` | comparison with CDIF 1.1 (details below) | REP-05, CMP-01 to CMP-04, TST-04 |
| `traceability.py` | generates `spec/traceability.csv` (details below). Run it after every change | CHG-05 |

**`compare_1_1.py`.**
- Generated side: the output of a cdifm2t run (scope manifests, profile JSON Schemas, profile shapes).
- 1.1 side and draft profiles: the toolkit's own procedure, with only the D05 OWL-Time key renames (CMP-03).
- Writes `<out>/reports/divergence_vs_1.1.md` and `.csv`. Exit code 0 when the schema, shacl and profile rows equal
  those of the toolkit's `out/divergence.csv`.
- `KNOWN` lists rows of `divergence.csv` explained as toolkit findings.
- Needs a toolkit release, which is why it is not part of `python -m cdifm2t` (GEN-01, GEN-04 bind the tool).

**`traceability.py`.** Reads the requirement rows of `spec/SPECIFICATION.md`, the decisions they name, the fixtures and
records that cite them, and the code (`cdifm2t/`, `tools/`) and test (`tests/`) locations that cite them.

```bash
python tools/compare_1_1.py --toolkit <toolkit release> --out <cdifm2t output>
python tools/traceability.py
```
