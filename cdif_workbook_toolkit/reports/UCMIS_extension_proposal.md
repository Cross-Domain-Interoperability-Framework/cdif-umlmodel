# UCMIS extension proposal from the CDIF UML model

Dec 9, 2026 · Joachim Wackerow (Claude Doc: "UCMIS extension proposal from the CDIF UML model")

## 1. Summary

The CDIF UML model proposes four additions to the UCMIS item list (review version 1.0). All four are standard UML 2.5.1 and pass the Eclipse UML2 Diagnostician; each answers a need that the current list cannot express without workarounds that cost readability or meaning.

| # | Proposed item | Where it goes in the UCMIS table | Use in CDIF |
| --- | --- | --- | --- |
| 1 | **Dependency** (unstereotyped), with name, client, supplier | `packagedElement` of Package, beside Abstraction | 56 dependencies: RDF type, co-typing, vocabulary use, profile dependency |
| 2 | **Property.redefinedProperty** | `ownedAttribute` of Class | 16 redefinitions: profile narrowing, one subclass narrowing |
| 3 | **LiteralInteger and LiteralBoolean as defaultValue** | `defaultValue` of DataType `ownedAttribute` (beside LiteralString) | 46 integer defaults (package versions), 1 boolean default |
| 4 | **defaultValue on Class attributes** | `ownedAttribute` of Class | 1 default: the temporal reference system of `time:TimePosition` |

Two further items the model first used were replaced by UCMIS constructs instead of being proposed (section 7). The decisions are D81 of the CDIF UML Model Decision Sheet (9 Dec 2026).

## 2. Context

The Cross-Domain Interoperability Framework (CDIF) 1.1 is modelled as one UML model, generated as canonical XMI 2.5.1 from a profile workbook (`out/cdif-model.xmi`). It describes a JSON-LD metadata framework built on schema.org, DDI-CDI, DCAT, SKOS, OWL-Time and other vocabularies: a Universe of 155 classes, 51 data types and 5 enumerations, and seven profiles that select and narrow it. Downstream generators produce JSON Schema, SHACL, Pydantic models and documentation from the XMI.

The model was checked item by item against the UCMIS item list (`index.rst` and `ucmis_table.xlsx`, review version 1.0). Everything else in it is within UCMIS: no stereotypes, tagged values, operations, constraints or multiple inheritance. JSON-LD needs that UCMIS has no construct for are expressed with UCMIS items: read-only information data types whose attributes carry values as `defaultValue` (package metadata, serialized keys, literal values, property vocabularies, rules, profile selections), union classes in a reserved package, and aggregation kinds for embedding or reference.

The generator's `check_uml.py` checks each element type of the XMI against the UCMIS list plus the four items proposed here.

## 3. Item 1: Dependency

**Proposal.** Add `Dependency` as a `packagedElement` of Package, unstereotyped, with `name`, `client`, `supplier` and `ownedComment`: the same attributes UCMIS lists for Abstraction.

**Need.** A JSON-LD model needs named, directed relations between classifiers, and between packages, that are neither generalizations nor associations: they say nothing about instances linking to instances. UCMIS offers only Abstraction, restricted to «Derive», «Refine» and «Trace». In UML, an Abstraction relates elements that represent the same concept at different levels of abstraction or from different viewpoints. None of the CDIF relations is of that kind, so an Abstraction would state a meaning the model does not have, and a stereotyped one would state a wrong meaning.

**Use in CDIF** (56 dependencies, named `<Client>_<kind>_<Supplier>`):

| Kind | Count | Client → supplier | Meaning |
| --- | --- | --- | --- |
| rdfType | 7 | class → class | instances of the client are written with the supplier's RDF type (`cdif:Contributor` is a `schema:Role`) |
| coType | 4 | class → class | an instance of the client may also carry the supplier's type and must then satisfy both (`schema:DataDownload` and `cdi:StructuredDataSet`) |
| uses | 39 | class → catalogue class | the client has properties of another vocabulary |
| dependsOn | 6 | profile package → profile package | a profile builds on another; a record must satisfy both |

```xml
<packagedElement xmi:id="cdif.Contributor_rdfType_SchemaRole" xmi:type="uml:Dependency">
  <name>Contributor_rdfType_SchemaRole</name>
  <client xmi:idref="cdif.Contributor"/>
  <supplier xmi:idref="schema.Role"/>
</packagedElement>

<packagedElement xmi:id="cdifDiscovery.cdifDiscovery_dependsOn_cdifCore" xmi:type="uml:Dependency">
  <name>cdifDiscovery_dependsOn_cdifCore</name>
  <client xmi:idref="cdifDiscovery"/>
  <supplier xmi:idref="cdifCore"/>
</packagedElement>
```

**Alternatives considered.** (a) Unstereotyped Abstraction with the same names and ends: it validates, and Abstraction is a subclass of Dependency, but it claims an abstraction relation that is not there. (b) Usage («use»), which fits `uses` only and is a further metaclass outside UCMIS. (c) Information data types listing the relations as text: invisible in diagrams. The plain Dependency is the most general client–supplier relation in UML and carries no claim beyond its name.

## 4. Item 2: Property.redefinedProperty

**Proposal.** Add `redefinedProperty` (a reference by `xmi:idref` to a Property of an ancestor, zero or more) to the `ownedAttribute` of Class.

**Need.** A profile narrows an inherited property: it raises the minimum, lowers the maximum or restricts the type to fewer alternatives. In UML a subclass may own a property with the name of an inherited one only if it redefines it; otherwise the two are indistinguishable members (`Namespace::members_distinguishable`), and the Eclipse UML2 Diagnostician reports an error. UCMIS allows single inheritance, so a profile class that specializes a Universe class and redefines the narrowed property is the only UML way to show the narrowing in a diagram.

**Use in CDIF** (16 redefinitions):

- 12 profile classes in the profile packages, for example `cdifDiscovery.Dataset.variableMeasured`, which accepts only `cdif:VariableMeasured` where the Universe also allows `cdi:InstanceVariable`.
- 3 profile unions, which specialize a Universe union and redefine each dropped alternative with multiplicity \[0..0\].
- 1 subclass narrowing in the Universe: `cdi:DescriptorVariable.name` narrows `cdi:RepresentedVariable.name`.

```xml
<packagedElement xmi:id="cdifDiscovery.Dataset" xmi:type="uml:Class">
  <name>Dataset</name>
  <generalization xmi:id="cdifDiscovery.Dataset.generalization" xmi:type="uml:Generalization">
    <general xmi:idref="schema.Dataset"/>
  </generalization>
  <ownedAttribute xmi:id="cdifDiscovery.Dataset.variableMeasured" xmi:type="uml:Property">
    <name>variableMeasured</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="cdifDiscovery.Dataset_variableMeasured_VariableMeasuredOrInstanceVariable"/>
    <redefinedProperty xmi:idref="schema.Dataset.variableMeasured"/>
    <type xmi:idref="cdifDiscovery.VariableMeasuredOrInstanceVariable"/>
  </ownedAttribute>
</packagedElement>
```

**Alternatives considered.** (a) Narrowing only as rules in a data type: the narrowed multiplicity and type would not appear in diagrams. (b) A complete copy of each class per profile: the first CDIF approach produced 1,225 redefinitions and unreadable diagrams, and still needed redefinition. (c) A renamed property in the profile class: a second property for one RDF property, which the generators would have to merge again.

## 5. Item 3: LiteralInteger and LiteralBoolean as defaultValue

**Proposal.** Allow `defaultValue` of a DataType `ownedAttribute` to be a `LiteralInteger` or a `LiteralBoolean` (with `value`), besides `LiteralString`. LiteralInteger is already in UCMIS, for multiplicities.

**Need.** A default must have the type of its property. An Integer property with a LiteralString default `"1"` is a type mismatch in UML: tools show or round-trip it as text, and a generator must parse the string by the property's type. With the matching literal kind the value is typed in the model itself, and a JSON Schema `default` or a Pydantic default comes out as a number or a boolean without conversion.

**Use in CDIF** (47 defaults):

- 46 LiteralInteger: `majorVersion` and `minorVersion` in the read-only `PackageInformation` data type of each of the 22 packages and of the model (CDIF 1.1).
- 1 LiteralBoolean: `cdi:Statistic.isWeighted`, default false (DDI-CDI).

```xml
<ownedAttribute xmi:id="cdif.PackageInformation.majorVersion" xmi:type="uml:Property">
  <name>majorVersion</name>
  <isReadOnly>true</isReadOnly>
  <defaultValue xmi:id="cdif.PackageInformation.majorVersion.defaultValue" xmi:type="uml:LiteralInteger">
    <value>1</value>
  </defaultValue>
  <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#Integer" xmi:type="uml:PrimitiveType"/>
</ownedAttribute>

<ownedAttribute xmi:id="cdi.Statistic.isWeighted" xmi:type="uml:Property">
  <!-- multiplicity [0..1] -->
  <name>isWeighted</name>
  <defaultValue xmi:id="cdi.Statistic.isWeighted.defaultValue" xmi:type="uml:LiteralBoolean">
    <value>false</value>
  </defaultValue>
  <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#Boolean" xmi:type="uml:PrimitiveType"/>
</ownedAttribute>
```

**Alternative considered.** LiteralString defaults (`"1"`, `"false"`), interpreted by the property's type: UCMIS-conformant, but the model states a string where the type says Integer or Boolean. LiteralReal is not proposed: CDIF has no Real defaults (decimals are `xsd:decimal`).

## 6. Item 4: defaultValue on Class attributes

**Proposal.** Allow `defaultValue` (LiteralString, and the kinds of item 3) on the `ownedAttribute` of Class, as UCMIS already allows it on the `ownedAttribute` of DataType.

**Need.** Some vocabularies define a default for a property of a class whose instances are nodes, not values. OWL-Time's `time:TimePosition` is such a class in CDIF (it may carry an `@id`), and CDIF states that its temporal reference system `time:hasTRS` is, unless given, the OGC chronometric geologic time scale. The default belongs to the property in the model, where generators can turn it into a JSON Schema `default` and documentation can show it; in a comment it is prose a generator cannot use.

**Use in CDIF** (1 default): `time:TimePosition.hasTRS`, an association end typed by the generic IRI reference `common:Resource`; the default is the IRI of the reference system.

```xml
<ownedAttribute xmi:id="time.TimePosition.hasTRS" xmi:type="uml:Property">
  <!-- multiplicity [1..1] -->
  <name>hasTRS</name>
  <association xmi:idref="time.TimePosition_hasTRS_Resource"/>
  <defaultValue xmi:id="time.TimePosition.hasTRS.defaultValue" xmi:type="uml:LiteralString">
    <value>http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime</value>
  </defaultValue>
  <type xmi:idref="common.Resource"/>
</ownedAttribute>
```

**Alternatives considered.** (a) The default only in the property's documentation: no machine-readable default (JSON Schema `default` is an annotation without validation effect, so validation would not change, but the information is lost to generators). (b) Turning `time:TimePosition` into a DataType: it would lose its optional identity, which OWL-Time and CDIF allow.

## 7. Items resolved without an extension

Two further non-UCMIS items were in the first generated model. Both had a UCMIS alternative of equal value, so CDIF changed the model instead of proposing them.

| Item | Use | Replaced by |
| --- | --- | --- |
| `EnumerationLiteral.specification` (LiteralString) | 35 literals whose serialized value is not a valid name (`xsd:anyURI`, `\r\n`) | The literal keeps an identifier name (`anyURI`); the exact value is the default of an attribute of a read-only data type `LiteralInformation` in the enumeration's package, named enumeration + literal (`xsdDataTypeAnyURI = "xsd:anyURI"`), as the model already does for serialized keys and regular expressions |
| `aggregation` on DataType attributes | 2: `cdif:Identifier` propertyID (composite), `cdif:DescriptorValueEntry` isDefinedBy (shared), where the aggregation says whether a related node is embedded or referenced | The two classifiers became Classes whose instances have no `@id`; their properties are Class attributes, where UCMIS allows aggregation |

UCMIS might still consider `EnumerationLiteral.specification`: closed value sets in RDF-based standards often have values that are IRIs or CURIEs. The information data type works, but it separates the value from its literal.

## 8. Tool support and validation

| Tool | Result | Status |
| --- | --- | --- |
| Eclipse UML2 Diagnostician (org.eclipse.uml2 5.0) | 0 errors, 0 warnings on the complete CDIF model with all four items | run 9 Dec 2026 |
| Enterprise Architect, round trip of test models (canonical XMI → EA → XMI 2.5.1) | **Kept:** class-to-class Dependencies with name, client and supplier; attribute redefinitions, including \[0..0\] and an association-end redefinition with a narrowed type; read-only attributes with their default values. **Lost:** Dependencies whose client and supplier are properties (not used by CDIF for this reason); a second redefinedProperty on one association end (not used by CDIF) | test models, 30 Nov 2026 |
| Enterprise Architect, round trip of the complete model | to confirm: package-level Dependencies (dependsOn), LiteralInteger and LiteralBoolean defaults, the default on a class attribute | pending |
| Papyrus | loads canonical XMI with `xmi:id`s kept | used during development |
| `check_uml.py` (CDIF generator) | every element type of the XMI is in UCMIS or in the four proposed items; no EnumerationLiteral.specification, no aggregation on DataType attributes | 0 problems, 9 Dec 2026 |

The EA results suggest restricting item 1 to Dependencies between classifiers and between packages, and item 2 to one redefined property per property; CDIF uses no other form.

## 9. Proposed changes to the UCMIS item table

The rows below use the columns of `ucmis_table.xlsx`: item path, class in the UML metamodel, value of `xmi:type`, type as UML primitive, reference, comment.

| Item path | Class in UML metamodel | xmi:type | Type / reference | Comment |
| --- | --- | --- | --- | --- |
| uml:Model / packagedElement (Package) / packagedElement | Package | **Dependency** | – | New. Unstereotyped; between two classifiers or two packages |
| … / Dependency / name | NamedElement | – | string | New |
| … / Dependency / client | Dependency | – | ● (xmi:idref, one) | New. A Classifier or a Package |
| … / Dependency / supplier | Dependency | – | ● (xmi:idref, one) | New. A Classifier or a Package |
| … / Dependency / ownedComment | Element | Comment | – | New, as for every element |
| … / Class / ownedAttribute / redefinedProperty | Property | – | ● (xmi:idref) | New. A property of an ancestor with the same name; at most one per property |
| … / Class / ownedAttribute / defaultValue | Property | LiteralString | value: string | New on Class attributes (already on DataType attributes) |
| … / Class / ownedAttribute / defaultValue | Property | **LiteralInteger**, **LiteralBoolean** | value: integer, boolean | New, by item 3 |
| … / DataType / ownedAttribute / defaultValue | Property | **LiteralInteger**, **LiteralBoolean** | value: integer, boolean | New beside LiteralString; the literal kind matches the property's type |

The CDIF UML model and its generator are in the CDIF workbook toolkit (`out/cdif-model.xmi`, `generator/tools/check_uml.py`); the decision is D81 of the CDIF UML Model Decision Sheet, and `reports/UML_model_description.md` (section 7) describes the model's UCMIS conformance.
