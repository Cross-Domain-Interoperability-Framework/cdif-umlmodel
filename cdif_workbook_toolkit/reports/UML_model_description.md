# The CDIF UML model: coverage, UML items, UCMIS conformance and special solutions

Dec 7, 2026 · @Joachim Wackerow

The CDIF UML model is one XMI file, `out/cdif-model.xmi`, generated from the profile workbook by `python3 -m generator` (D27). It is UML 2.5.1 / XMI 2.5.1 in canonical form (D48), with readable, deterministic ids (D42); the Eclipse UML2 Diagnostician reports 0 errors and 0 warnings. It follows UCMIS except for six items, listed in section 4 and put to decision as D81.

## 1. Structure and coverage

The model `CDIFModels` has two top-level packages (D48):

- **CDIFUniverse**: one package per vocabulary (schema, dcterms, spdx, prov, xsd, skos, time, dqv, sf, geosparql, cdi, cdif) and the reserved packages unions, patterns and common. A class sits in the package of the vocabulary of its RDF type (D11). The Universe holds every class and property CDIF uses, with its widest type and multiplicity; no profile narrowing happens here.
- **CDIFProfiles**: one package per profile (cdifCore, cdifDiscovery, cdifDataDescription, cdifDataStructure, cdifCodelist, cdifConceptScheme, cdifManifest). Each holds only what that profile sets itself (D75); a profile is combined with the profiles it depends on at validation time, through generated entry points.

| Content | Count |
| --- | --- |
| Universe classifiers (workbook) | 91 classes, 4 data types, 5 enumerations, 37 unions |
| Properties on classes | 273, plus 180 entries in the property catalogue |
| Pattern types | 4, plus the xsd primitive types |
| Rules (cross-property conditions) | 59 |
| UML elements in the XMI | 153 Class, 46 DataType, 14 PrimitiveType, 5 Enumeration (58 literals), 1,472 Property, 366 Association, 63 Generalization, 56 Dependency, 24 Package, 1,337 Comment |

Not covered: the CDIFProvenance profile (dropped, D08) and the definition of `cdi:TabularTextDataSet` (D32, open with the CDIF authors).

## 2. UML items used, and whether UCMIS allows them

| UML item | Used for | UCMIS |
| --- | --- | --- |
| Model, Package (nested) | CDIFModels, CDIFUniverse/CDIFProfiles, the vocabulary and profile packages | ✔ |
| Class (`isAbstract`, single Generalization) | vocabulary classes, context classes, union classes, catalogue classes, profile classes | ✔ |
| DataType with ownedAttributes | structured values (Identifier, LanguageTaggedValue, Statistic, DescriptorValueEntry), the information data types | ✔ |
| Enumeration, EnumerationLiteral (name) | closed value sets (D23) | ✔ |
| PrimitiveType with Generalization | xsd types, pattern types, Regex, RuleText (D46, D36, D76) | ✔ |
| Property: name, type, lowerValue/upperValue, aggregation, association, isOrdered | attributes and navigable association ends | ✔ |
| Property on a DataType: defaultValue (LiteralString), isReadOnly | the values of the information data types | ✔ |
| Association: name, memberEnd, unnamed ownedEnd | relationships to classes and unions | ✔ |
| Comment (ownedComment, annotatedElement, body) | rST documentation (D26, D79) | ✔ |
| References to the OMG `PrimitiveTypes.xmi` (String, Integer, Boolean) | basic types | ✔ |
| **Dependency** (56) | rdfType, coType, uses, dependsOn | ✘ UCMIS has Abstraction (with only «Derive», «Refine», «Trace») |
| **Property.redefinedProperty** (16) | profile narrowing | ✘ |
| **EnumerationLiteral.specification** (35) | the exact value of a literal | ✘ |
| **defaultValue as LiteralInteger (46) or LiteralBoolean (1)** | majorVersion/minorVersion; `cdi:Statistic.isWeighted` | ✘ UCMIS: LiteralString only |
| **defaultValue on a Class attribute** (1) | `time:TimePosition.hasTRS` | ✘ UCMIS: defaultValue on DataType attributes only |
| **aggregation on a DataType attribute** (2) | `cdif:Identifier.propertyID` (composite), `cdif:DescriptorValueEntry.isDefinedBy` (shared) | ✘ UCMIS: aggregation on Class attributes and association ends only |

Never used: stereotypes, tagged values, interfaces, operations, constraints/OCL, association classes, n-ary associations, multiple inheritance, `isID`.

## 3. Special solutions, all without stereotypes or tagged values

- **Union data types** (schema.org's several allowed types; D14, D73, rules U1–U11): a class in the reserved `unions` package with one \[0..1\] property per alternative; exactly one is present; no inheritance; transparent in instances (written as anyOf / sh:or / Union\[…\]). Membership of the package is the union marker.
- **Profiles** (D12, D57, D75, D78):
  - The selection is a read-only DataType `SelectionInformation`: one attribute per selected class, typed by the Universe class, its default value the selected property IRIs.
  - A profile class specializes the Universe class and redefines only the narrowed members, only where a profile narrows something.
  - A narrowed union becomes a profile union of the same name that specializes it and redefines the dropped alternatives \[0..0\].
  - `<P>_dependsOn_<Q>` dependencies record how profiles combine; generated entry points (JSON Schema allOf, SHACL owl:imports) combine them at validation time.
- **Package metadata** (D10, D48, D65): a read-only DataType `PackageInformation` per package; its default values hold the RDF prefix and namespace, the XMI namespace, title, versions and documentation links, and, for profiles, `profileRoot` and `repeatableValueForm`.
- **Rules without OCL** (D22, D56, D66, D78): a DataType `RuleInformation` per package, one RuleText attribute per rule; the rule is its default value in a fixed `key=value; …` grammar that the downstream generators parse. The same form carries recommended properties (severity warning), numeric bounds and each profile's conformance rule.
- **Patterns** (D36): one PrimitiveType per regex-checked type (ORCID, DOI, hex, …) specializing its base type; the regular expressions are in `PatternInformation`.
- **Serialized keys** (D41 (4)): keys that are not UML names (`query-input`, `@value`, `@language`) are in `KeyInformation`.
- **RDF typing** (D18, D40, D44, D58): context classes are separate UML classes for one RDF class used in different shapes (Contributor and Identifier are written as `schema:Role` and `schema:PropertyValue`); an `rdfType` dependency gives such a class its `@type`; optional co-typing is a `coType` dependency.
- **Shared property definitions** (D15, D63): one abstract catalogue class per vocabulary (`SchemaProperties`, …) holds each property with its widest type; `uses` dependencies link the classes that use a property of another vocabulary.
- **Embedding vs reference** (D19, D47, D77): `aggregation` carries it: composite = embedded object, none = `@id` reference, shared = either. The unnamed opposite end is \[0..1\] for composite ends, \[0..\*\] otherwise.
- **Mapping to JSON-LD**: `@id` is an `id` attribute, \[1\] when required, \[0..1\] when optional, absent when forbidden (D38, D76); `isOrdered` is written as `@list` (D35); literals whose values are not valid names keep the exact value (D23).
- **Names and ids** (D13, D41, D42): the property name is the role name on the navigable end; associations and dependencies are named `<Source>_<role>_<Target>`; no other UML name contains an underscore; `xmi:id` is the qualified name, `xmi:uuid` the namespace IRI + `#` + id.
- **Documentation** (D26, D43, D79): one rST comment per element with the sections Definition, Source definition (from the pinned source release), Examples and Explanatory notes, taken from `docs/`.

## 4. The six UCMIS gaps (D81, open)

| # | Item | Where | Options | Recommended |
| --- | --- | --- | --- | --- |
| 1 | Dependency | rdfType, coType, uses, dependsOn (56) | (a) unstereotyped Abstraction, same names and ends; (b) keep Dependency, extend UCMIS | (a) |
| 2 | redefinedProperty | profile classes and profile unions (16) | (a) extend UCMIS by redefinedProperty; (b) narrowing as rules only, no profile classes or unions | (a) |
| 3 | EnumerationLiteral.specification | literals with a value that is not a name (35) | (a) values in a read-only information data type per package, as KeyInformation; (b) values in the literal's comment; (c) extend UCMIS | (a) |
| 4 | LiteralInteger / LiteralBoolean defaults | majorVersion, minorVersion (46), isWeighted (1) | (a) LiteralString ("1", "false"), read by the attribute's type; (b) extend UCMIS | (a) |
| 5 | defaultValue on a class attribute | `time:TimePosition.hasTRS` (1) | (a) move the default into the property's Explanatory notes; (b) extend UCMIS | (a) |
| 6 | aggregation on DataType attributes | `cdif:Identifier.propertyID`, `cdif:DescriptorValueEntry.isDefinedBy` (2) | (a) make the two classifiers Classes with Identity forbidden; (b) drop the aggregation and fix embedding by convention; (c) extend UCMIS | (a) |

With the recommendations, the model uses one item outside UCMIS, redefinedProperty, which profile narrowing needs and which would be proposed as a UCMIS extension. The reasoning per item is in D81 of the decision sheet.
