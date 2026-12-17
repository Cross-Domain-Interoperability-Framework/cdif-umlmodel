# EA round trip: hand-over (Stage 6)

The generator writes `out/cdif-model.xmi` (UML 2.5 / XMI 2.5.1, canonical element style, D48). This checks what
Enterprise Architect (and, optionally, Papyrus) keeps when the file is imported and exported again. It runs on your
machine; the results go back into the Decision Sheet as decisions where something is lost.

## Steps

1. **Generate and validate** from the toolkit root:
   ```
   python3 -m generator
   mvn -q -f generator/tools/uml2val/pom.xml compile exec:java -Dexec.args="$PWD/out/cdif-model.xmi"
   ```
   Expected: `0 errors, 2 warnings` (D32) and Eclipse `0 errors, 0 warnings`.
2. **Import into EA**: in a new, empty project, import `out/cdif-model.xmi` as XMI 2.5.1 (EA 15/16: *Publish* ribbon,
   *Model Exchange* group, *Import XMI*; menu names differ between versions). Keep the default options; note any
   import warnings in the result file.
3. **Look** at a few diagrams, as a reader would: a profile package (cdifDataStructure: SelectionInformation,
   PackageInformation, RuleInformation, the profile classes), a union (unions.ConceptOrTermOrString), a class with
   comments (schema.Dataset).
4. **Export from EA** the CDIFModels root package as UML 2.5 / XMI 2.5.1 (*Publish*, *Export XMI*, *Export to other
   XMI formats*), without EA extensions if the dialog offers that, e.g. to `ea_export.xmi`.
5. **Compare**:
   ```
   python3 generator/tools/compare_xmi.py out/cdif-model.xmi ea_export.xmi --report out/ea_roundtrip.md
   ```
   Exit code 0 when nothing was lost or changed. The report lists each changed or missing element.
6. **Optional, Papyrus**: open the same file in Papyrus (Eclipse with UML2 5.x), save it as `.uml`, and compare that
   file the same way.

## What the comparison checks

| Question (GENERATOR_PLAN Stage 6) | Where `compare_xmi.py` shows it |
|---|---|
| xmi:ids kept? | first line: `xmi:ids kept N of M` (EA usually assigns its own ids; the comparison then works by qualified names) |
| Package dependencies kept (hasMember, rdfType, coType, uses, valuesFrom; dependsOn before D93)? | `dependency` lines: client and supplier |
| Aggregation kinds kept (composite, shared, none: D19, D47)? | `property` lines: `aggregation` |
| Default values kept (PackageInformation, SelectionInformation, RuleInformation)? | `property` lines: `default` |
| Redefinitions and the [0..0] alternatives of profile unions (D75, D78)? | `property` lines: `redefines`, `lower`, `upper` |
| isOrdered (D35), isReadOnly (D72 GQ-05)? | `property` lines: `ordered`, `readOnly` |
| Enumerations and literals, isAbstract, generalizations? | `classifier` lines: `literals`, `abstract`, `generals` |
| Comments (D26, D79) kept, body text unchanged? | `classifier`, `package` and `property` lines: `comment` (whitespace-normalized) |
| Opposite ownedEnd multiplicities (D77)? | `assocEnd` lines |

## Feeding back

Send `out/ea_roundtrip.md` (and any EA import messages). Each kind of loss becomes either a generator change (if EA
needs a different but equivalent form) or a decision row (if the model has to give something up).
