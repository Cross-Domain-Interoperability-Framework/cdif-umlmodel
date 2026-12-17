# `cdifm2t/` – the tool

The Python package that reads `cdif-model.xmi` and writes the CDIF artifacts. Run it as `python -m cdifm2t` (see the
[main README](../README.md)).

## How the pieces fit

1. **Read and check the XMI.** `reader.py` checks the input against IS section 2.
2. **Build the resolved model.** `resolve.py` builds it as `model.py` defines it; comments are converted by `text.py`.
3. **Compute the profile scope.** `scope.py` computes the scope of each profile.
4. **Run the writers.** One package per target, all fed from the resolved model and the shared rule translation in
   `rules.py`:
   - `jsonschema/`
   - `shacl/`
   - `pydantic/`
   - `context.py`
5. **Orchestrate and report.** `write.py` calls the writers for the selected targets, and `reports.py` writes the
   reports. `__main__.py` is the command line.

Every module cites the requirement IDs of [`spec/SPECIFICATION.md`](../spec/SPECIFICATION.md) it implements;
`tools/traceability.py` collects these citations.

## Files

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package version (`__version__`) and the specification version it implements (`SPEC_VERSION`) | CHG-02 |
| `__main__.py` | command line: options, exit codes, `reports/run.md`, the unmapped and trace reports, `--previous` | NF-02, REP-01, REP-07 |
| `reader.py` | XMI 2.5.1 reader. Indexes elements by `xmi:id`, resolves references and the three primitive hrefs; rejects items outside IS section 2 (`InputError`) | RM-01, GEN-06 |
| `model.py` | dataclasses of the resolved model: `Package`, `Classifier`, `Property`, `Alternative`, `Rule`, `Profile`, `Composite`, `Model` | RM-02 to RM-12 |
| `resolve.py` | builds the `Model`: packages and prefixes, classifier kinds, Type values, identity, co-types, keys, multiplicity, flattening, union alternatives, rules, profiles (selection, narrowing, conformance IRI; each stands alone, D93), composite profiles (`CDIFComposites`: entry IRI, members, roots). `load(path)` reads and resolves | RM-02 to RM-11 |
| `text.py` | rST comments: sections by title, and the plain-text form used in descriptions and docstrings | RM-08, TXT-01 to TXT-03 |
| `scope.py` | the reach closure of the entry points (IS 7.3) and the scope manifests `scope/<profile>.scope.json` | RM-06, RM-10 |
| `rules.py` | rule paths resolved against the model, and rule translation to JSON Schema subschemas (`JsonRules`) and SHACL rule shapes (`ShaclRules`); `Untranslatable` for constructs a target cannot express | RT-01 to RT-12 |
| `context.py` | JSON-LD context per profile (prefixes only) | CTX-01, CTX-02 |
| `write.py` | output catalogue: calls the writers per target, writes `entrypoints.json`, `composites.json`, `reports/rule_coverage.csv`, `reports/pydantic_notes.md`; returns files and warnings | OUT-01, REP-03 |
| `reports.py` | `reports/unmapped.csv`, `reports/trace.csv` (read from the written files), `reports/divergence_vs_previous.md` | REP-02, REP-04, REP-06 |

## Subfolders

| Folder | Purpose |
| --- | --- |
| [`jsonschema/`](jsonschema/) | JSON Schema profile schemas and entry points |
| [`shacl/`](shacl/) | SHACL shapes graphs and entry graphs |
| [`pydantic/`](pydantic/) | Pydantic package writer, rule compiler and the runtime shipped with the generated package |
| [`_vendor/`](_vendor/) | the toolkit's rule grammar, vendored unchanged |
