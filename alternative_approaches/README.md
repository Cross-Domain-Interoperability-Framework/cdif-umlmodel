# Alternative approaches for the CDIF model and its generators

This repository collects explorations of other ways to build the CDIF model and generate its artifacts. They are an alternative to the current approach of the CDIF workbook toolkit, which builds a UCMIS-only UML model from the workbook.

**Status: exploratory.** No direction has been decided. On the CDIF UML Model Decision Sheet the related decisions are open: D86 (where the artifacts come from) and D85 (list form of ordered properties). The Decision Sheet and the generator are in the CDIF workbook toolkit repository, not here.

## Background

The CDIF UML model is generated from the CDIF profile workbook. It uses only UCMIS items, with no stereotypes, tagged values or constraints, so that it can make a safe round trip between Enterprise Architect and Eclipse modelling. Because of that restriction, the model encodes RDF and JSON-LD information through special solutions: information data types, name-coded dependencies, an `id` attribute for identity, and a rule-text grammar. Downstream generators must decode these. The documents here ask whether a different approach would need fewer special solutions.

## Contents

| Path | What it is |
| --- | --- |
| `Special_solutions_without_the_EA_round_trip.md` | The first answer to the question: which special solutions a CDIF UML profile could replace if only Eclipse modelling is required; what stays; what is given up; LinkML as a further option (10 Dec 2026) |
| `CDIF_model_UCMIS_EclipseUML_LinkML_comparison.md` | Comparison of four directions:<br>A: keep UCMIS;<br>B: Eclipse UML with a CDIF profile;<br>C: LinkML;<br>D: generate the artifacts directly from the workbook, combined with A.<br>Covers special solutions per direction, criteria, what carries over, the LinkML verification and open questions. Recommends A with D (D86 option c). Claude Doc of the same title, 10 Dec 2026 |
| `experiments/linkml/` | The LinkML test behind the comparison's verification section |

Read them in this order: the special-solutions note first, then the comparison.

## The LinkML experiment

`experiments/linkml/` contains:
- `cdif_slice.yaml`: a slice of CDIF Core as a LinkML schema. It covers Dataset with name, identifier, language-tagged keywords, an ordered creator list of Person or Organization, distribution, and the catalog record as a second class with `class_uri: schema:Dataset`, plus two rules.
- `out.json-schema`, `out.shacl`, `out.jsonld-context`, `out.pydantic`, `out.plantuml`: the generated outputs (LinkML 1.12.1).
- `test.py`: validates a CDIF JSON-LD record and LinkML-form records against the generated JSON Schema and SHACL.

To reproduce:

```bash
pip install linkml jsonschema pyshacl rdflib
cd experiments/linkml
gen-json-schema cdif_slice.yaml > out.json-schema
gen-shacl cdif_slice.yaml > out.shacl
gen-jsonld-context cdif_slice.yaml > out.jsonld-context
gen-pydantic cdif_slice.yaml > out.pydantic
gen-plantuml cdif_slice.yaml > out.plantuml
python3 test.py
```

On 13 Dec 2026, regenerating the JSON Schema and SHACL with LinkML 1.12.1 gave files identical to the ones stored here. `test.py` now reads the outputs from its own folder; the original read them from `/tmp/lml/`.

Main findings, detailed in the comparison:
- The JSON Schema validates LinkML's own JSON form, not CDIF JSON-LD.
- A union of classes becomes a string.
- The `@type` enum is applied to an array, so every value fails.
- A rule's `then` is generated without its `if`.
- Two classes with the same `class_uri` are merged into one closed SHACL shape.
- There is no `@list` handling.
- References become `sh:class`.
- There is no UML model output, only PlantUML.

## Related material in the CDIF workbook toolkit

These files are in the toolkit repository, not here:
- `reports/Interface_specification_for_downstream_generators.md`: the XMI encodings that the special solutions refer to (its section numbers are cited in both documents here);
- `reports/Artifact_specification_draft.md`: the draft specification for option D (D86 option c);
- `decisions/decisions.csv`: the decisions cited here (D22, D35, D42, D46, D57, D75, D81, D82, D84, D85, D86 and others);
- `reports/UCMIS_extension_proposal.md`: the four UML items the model uses beyond UCMIS (D81).
