# `uml2val` – Eclipse UML2 validation of the generated XMI

The authoritative UML check of `out/cdif-model.xmi` (generator Stage 3): loads the OMG XMI through Eclipse UML2's
XMI2UML resource and runs the UML2 Diagnostician (the same constraints Papyrus checks).

Run from the toolkit's root folder, after the generator has written `out/cdif-model.xmi`:

```bash
python3 -m generator
mvn -q -f generator/tools/uml2val/pom.xml compile exec:java -Dexec.args="$PWD/out/cdif-model.xmi"
```

`-Dexec.args` takes the XMI's path; an absolute path (as above) does not depend on the folder Maven runs in. For an
XMI elsewhere, give its absolute path instead.

Results: first run (6 Dec 2026) 0 errors, 233 warnings, all Property::multiplicity_of_composite, fixed by D77
(opposite end [0..1] of a composite end), which `../check_uml.py` now also checks; second run 0 errors, 0 warnings.

Inside Eclipse: import as a Maven project, or run `cdif.Main` in a plug-in project that depends on
`org.eclipse.uml2.uml` and `org.eclipse.uml2.uml.resources`.

Dependencies: Maven Central has Eclipse UML2 only as the Luna release (UML2 5.0.0, EMF 2.10, 2014), whose POMs
declare unresolvable version ranges; `pom.xml` therefore excludes all transitive dependencies and lists the matching
jars explicitly (Maven 3.2.1 or later). UML2 5.0 already reads UML 2.5 / XMI 2.5.1 (namespace 20131001). If you
prefer a current UML2 (5.5/5.6), run `cdif.Main` inside Eclipse instead.

The generator's own workspace cannot reach Maven Central, so it runs the checks without Eclipse on every run:
`python3 -m generator.validate_xmi` (structure, references, ids) and `generator/tools/check_uml.py`
(members_distinguishable, redefinition consistency, dependency names, multiplicity_of_composite).
