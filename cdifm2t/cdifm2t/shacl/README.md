# `cdifm2t/shacl/` – SHACL writer

Writes, per profile, the open shapes graph and the entry graph, and per composite profile its entry graph (D93)
(spec section 5). Shape IRIs are
`<shapes graph>#<xmi:id with . replaced by _>`, as in the toolkit's reference set. All Turtle is written as
deterministic text, not through an RDF serializer, so that two runs give identical bytes (NF-03).

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package marker | |
| `turtle.py` | deterministic Turtle text: prefix block, IRIs and CURIEs, literals, nested blank nodes, RDF lists, subjects | NF-03 |
| `profile.py` | `<profile>.shacl.ttl` (details below) | SH-01 to SH-09, RT-08 |
| `entry.py` | `<profile>.entry.shacl.ttl`: `owl:imports` of the profile's shapes graph, or of a composite's members' (graph `<entryIri>/shapes/entry`, D93), closed shapes over the reach of severity `sh:Info` (the unselected properties report, D88; one per Type value over the union of the classes sharing it, co-type clients, list heads for ordered properties), `singleRoot`, the at-least-one-root shape on the conformance IRI (Q-27), and composed-rule shapes | SH-10 |

`profile.py` builds:
- class shapes, targeted where the Type value is the class's own CURIE, otherwise reached by `sh:node`;
- property shapes, including lists for ordered properties; a recursive property (a cycle through embedded values,
  D89) checks its values by `sh:class`, not `sh:node`; so does a value class with a `-target` shape of
  its own (D90), so that a failing value is reported once;
- the `-target` wrappers with the exclusion of catalog records and package parts (D59 (1), D89), and a SPARQL-targeted
  `-target` wrapper for a context class reached through a recursive property, where the profile selects it (D89);
- the scope of a class (scope rules, D90): `FILTER`s in its SPARQL targets, `sh:or ( [ sh:not scope ] [ body ] )` with
  `sh:targetClass`; a scope rule gets no shape of its own;
- a `-stub` shape (Type values and identity only) per class a selected property leads to that the profile does not
  select (JS-13, D93);
- one rule shape per rule, with a SPARQL target for classes reached only by `sh:node`;
- the rule coverage rows.

The tests check the entry graphs for isomorphism with the reference set and run SHACL-for-SHACL on every graph. They
validate the test records with pyshacl on the full composition (`tests/test_entry_points.py`, `tests/test_artifacts.py`),
and nested package parts with pyshacl's default depth (`tests/test_recursive_parts.py`).
