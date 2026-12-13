# The CDIF UML model: coverage, UML items, UCMIS conformance and special solutions

Dec 7, 2026 · @Joachim Wackerow (detailed version with examples; first version Dec 7, 2026)

The CDIF UML model is one XMI file, [`out/cdif-model.xmi`](../out/cdif-model.xmi), generated from the CDIF profile workbook by `python3 -m generator` (D27). It holds the CDIF Universe (every class and property CDIF uses, defined once) and the seven CDIF 1.1 profiles (which select and narrow the Universe). It is UML 2.5.1 / XMI 2.5.1 in canonical form (D48), with readable, deterministic identifiers (D42); the Eclipse UML2 Diagnostician reports 0 errors and 0 warnings (after D83, 9 Dec). The model uses plain UML without stereotypes or tagged values; it follows UCMIS extended by four items (Dependency, redefinedProperty, integer and boolean default values, a default on a class attribute), proposed as a UCMIS extension by D81 (section 7).

Contents:

1. How the model is made
2. Structure and coverage
3. UML items used and their UCMIS status
4. Conventions of the XMI
5. Special solutions, with examples
6. Checks and validation
7. UCMIS conformance (D81)
8. Where to find what

The XMI excerpts in this document are taken from the generated file and shortened: `xmi:uuid` attributes and comments are left out, and the `lowerValue` / `upperValue` elements of a property are shown as one XML comment, e.g. `<!-- multiplicity [0..1] -->`. The JSON-LD excerpts are illustrative instances that the model allows; key names are the property CURIEs.

## 1. How the model is made

```
workbook_src/*.csv (10 sheets)  ──┐
docs/<prefix>/<Name>.rst          ├──▶ python3 -m generator ──▶ out/cdif-model.xmi
sources/ (pinned vocabularies)  ──┘          │                    out/generator_report.md
                                             │                    out/model_trace.csv
                                             │                    out/divergence_report.md, divergence.csv
                                             └──▶                 out/entrypoints/
```

The generator works in six stages (GENERATOR\_PLAN.md):

| Stage | What it does | Decisions |
| --- | --- | --- |
| 1 Load and check | Reads the ten CSV files; checks C01–C19 (references resolve, names are identifiers, no widening, union rules U1–U11, composition) and W01–W02; stops on an error | D57, D63, D72, D73, D74 |
| 2 Universe | Builds packages, classifiers, properties, associations, generalizations, dependencies and the information data types of the Universe | D10–D25, D35–D48, D53–D56, D63, D65, D66, D76, D77 |
| 4 Profiles | Builds the seven profile packages: SelectionInformation, profile classes and profile unions where a profile narrows, rules, dependsOn | D12, D56, D57, D75, D78 |
| 5 Comments | Adds one rST comment per element from docs/ and the pinned source definitions | D26, D43, D79 |
| 3 XMI | Writes the canonical XMI, validates it (structure, UML constraints) and writes the trace of workbook rows to xmi:ids | D42, D48 |
| 6 Divergence | Compares with the draft model and the 1.1 JSON Schemas and SHACL; writes the entry points | D28, D75 (1), D80 |

The model is never edited by hand: a change starts in the workbook (structure) or in docs/ (text). The same input always gives the same file, byte for byte.

## 2. Structure and coverage

### 2.1 Package tree

```
CDIFModels                                   (Model; PackageInformation: CDIF 1.1, xmi namespace https://w3id.org/cdif/xmi/)
├── CDIFUniverse                             (one package per vocabulary, plus reserved packages)
│   ├── schema   dcterms   spdx   prov   xsd   skos   time   dqv   sf   geosparql   cdi   cdif
│   └── unions   patterns   common           (reserved: union classes, pattern types, JSON-LD constructs)
└── CDIFProfiles                             (one package per profile)
    └── cdifCore   cdifDiscovery   cdifDataDescription   cdifDataStructure
        cdifCodelist   cdifConceptScheme   cdifManifest
```

A class sits in the package of the vocabulary of its RDF type (D11): `cdi:InstanceVariable` in cdi, CDIF's own `cdif:PrimaryKey` in cdif. Every package has a `PackageInformation` data type with its metadata (section 5.12).

### 2.2 Universe packages

| Package | Class | DataType | Enumeration | PrimitiveType | Association | Dependency | Content |
| --- | --- | --- | --- | --- | --- | --- | --- |
| schema | 35 | 4 | | | 108 | 10 | Dataset, DataDownload, Person, Organization, Place, DefinedTerm, Action types, … |
| dcterms | 1 | 1 | | | 1 | | dcterms properties catalogue |
| dcat | | 1 | | | | | PackageInformation only: the prefix of dcat:CatalogRecord in ruleCORE09 and ruleCORE11 (D84 (4)); the planned dcat-based Discovery profile adds its classes here |
| spdx | 2 | 1 | | | 1 | | Checksum |
| prov | 3 | 1 | | | 4 | | Activity, Entity |
| xsd | | 2 | | 7 | | | anyURI, decimal, date, dateTime, gYear, gYearMonth, language; their lexical patterns |
| skos | 3 | 2 | | | 36 | 1 | Concept, ConceptScheme |
| time | 4 | 2 | | | 12 | 1 | ProperInterval, Instant, TimePosition |
| dqv | 2 | 1 | | | 5 | | QualityMeasurement |
| sf | 8 | 2 | | | | 1 | Geometry hierarchy (D50) |
| geosparql | 1 | 1 | | 1 | 1 | | wktLiteral |
| cdi | 27 | 3 | 2 | | 52 | 21 | InstanceVariable, data structures and components, value domains, statistics |
| cdif | 15 | 4 | 3 | | 63 | 16 | CatalogRecord, Identifier, Contributor, PrimaryKey, ForeignKey, mappings, entry points |
| unions | 36 | 1 | | | 85 | | the union classes (D54) |
| patterns | | 2 | | 4 | | | HttpUrl, Email, HexBinary, Iso8601Interval |
| common | 2 | 3 | | 2 | | | Resource, LanguageTaggedValue, Regex, RuleText |

The DataType column includes each package's information data types (PackageInformation, and where needed PatternInformation, KeyInformation, LiteralInformation, PropertyInformation, RuleInformation). Each vocabulary package also has one abstract catalogue class (`SchemaProperties`, `CdifProperties`, …; section 5.7).

### 2.3 Profile packages

| Profile | Depends on | Selected classes | Selected properties | Profile classes | Profile unions | Narrowed members |
| --- | --- | --- | --- | --- | --- | --- |
| cdifCore | – | 32 | 157 | 0 | 0 | – |
| cdifDiscovery | cdifCore | 19 | 51 | 1 | 1 | schema:Dataset schema:variableMeasured |
| cdifDataDescription | cdifCore | 16 | 114 | 6 | 2 | Dataset variableMeasured; InstanceVariable and DescriptorVariable describedUnitOfMeasure; TextMapping displayLabel; Statistics and CategoryStatistics statistic |
| cdifDataStructure | cdifCore, cdifDiscovery, cdifDataDescription | 22 | 88 | 0 | 0 | – |
| cdifCodelist | – | 2 | 21 | 1 | 0 | skos:Concept skos:notation |
| cdifConceptScheme | – | 2 | 23 | 2 | 0 | ConceptScheme and Concept skos:definition |
| cdifManifest | cdifCore | 5 | 21 | 2 | 0 | MediaObject and DataDownload name |

A profile package holds only what the profile itself sets (D75). The Core and Data Structure profiles narrow nothing (Core's `schema:distribution` is [0..*] as in the Universe since D84 (6)), so the Data Structure package has only its three information data types and three dependsOn dependencies.

### 2.4 Totals and what is not covered

| Content | Count |
| --- | --- |
| Universe classifiers (workbook) | 93 classes, 2 data types, 5 enumerations, 36 unions |
| Properties on classes | 278, plus 184 entries in the property catalogue |
| Pattern types | 4, plus the xsd primitive types |
| Rules (cross-property conditions) | 61 in the workbook; 90 in the XMI with the generated recommendation, range and conformance rules |
| UML elements in the XMI | 154 Class, 53 DataType, 14 PrimitiveType, 5 Enumeration (58 literals), 1,681 Property, 376 Association, 63 Generalization, 56 Dependency, 25 Package, 1,545 Comment |

Not covered: the CDIFProvenance profile (dropped, D08) and the properties of `cdi:TabularTextDataSet` (D32, open with the CDIF authors; the class exists only as an optional co-type of DataDownload).

## 3. UML items used and their UCMIS status

UCMIS (UML Class Model Interoperable Subset, review version 1.0) lists the UML items a model may use so that it moves between UML tools without loss: Model, Package, Class, Property, Abstraction, Association, Generalization, DataType, Enumeration, EnumerationLiteral, LiteralInteger, LiteralString, LiteralUnlimitedNatural, PrimitiveType and Comment, each with the attributes its detailed table names.

| UML item | Attributes used | Used for | UCMIS |
| --- | --- | --- | --- |
| Model | name, packagedElement, ownedComment | CDIFModels | yes |
| Package | name, packagedElement, ownedComment | CDIFUniverse, CDIFProfiles, 16 Universe and 7 profile packages | yes |
| Class | name, isAbstract, generalization, ownedAttribute, ownedComment | vocabulary classes, context classes, union classes, catalogue classes, profile classes; value classes without `id` (cdif:Identifier, cdif:DescriptorValueEntry, D81 (6)) | yes |
| Generalization | general (one per classifier) | single inheritance of classes, profile classes and profile unions; primitive and pattern types | yes |
| DataType | name, ownedAttribute | structured values (LanguageTaggedValue, Statistic) and the information data types (PackageInformation, PatternInformation, KeyInformation, LiteralInformation, PropertyInformation, RuleInformation, SelectionInformation) | yes |
| Enumeration, EnumerationLiteral | name, ownedLiteral | closed value sets: CategoryRelationCode, ComputationBaseList, HttpMethod, VariableRole, XsdDataType (D23) | yes |
| PrimitiveType | name, generalization | xsd types, pattern types, geosparql:wktLiteral, Regex, RuleText (D46, D36, D76) | yes |
| Property (Class attribute) | name, type, lowerValue, upperValue, aggregation, association, isOrdered, redefinedProperty, defaultValue | attributes and navigable association ends | yes |
| Property (DataType attribute) | name, type, lowerValue, upperValue, isReadOnly, defaultValue (LiteralString, LiteralInteger, LiteralBoolean) | members of data types; the values of the information data types | yes |
| Association | name, memberEnd, ownedEnd (unnamed: type, lowerValue, upperValue, association) | every relationship to a class or a union | yes |
| LiteralInteger, LiteralUnlimitedNatural | value | multiplicities | yes |
| LiteralString | value | default values | yes |
| Comment | annotatedElement, body | rST documentation of every element (D26, D79) | yes |
| href to OMG PrimitiveTypes.xmi | String, Integer, Boolean | basic types | yes |
| **Dependency** (56) | name, client, supplier | rdfType, coType, uses, dependsOn | extension (D81 (1)): UCMIS has Abstraction («Derive», «Refine», «Trace» only) |
| **Property.redefinedProperty** (16) | | profile narrowing | extension (D81 (2)) |
| **defaultValue as LiteralInteger (46) or LiteralBoolean (1)** | | majorVersion/minorVersion; `cdi:Statistic` isWeighted | extension (D81 (4)): UCMIS has LiteralString only |
| **defaultValue on a Class attribute** (1) | | `time:TimePosition` hasTRS | extension (D81 (5)): UCMIS only on DataType attributes |

Never used: stereotypes, tagged values, profiles in the UML sense, interfaces, operations, constraints and OCL, association classes, n-ary associations, multiple inheritance, `isID`, `isUnique`, `isDerived`, qualified associations.

## 4. Conventions of the XMI

- **Canonical style** (D48): every UML attribute is written as a child element (`<name>Dataset</name>`, `<isAbstract>true</isAbstract>`), never as an XML attribute; elements appear in a fixed order; packages are sorted as in the Namespaces and Profiles sheets, classifiers and properties in workbook row order (D48 (5)). Namespaces: `xmlns:xmi="http://www.omg.org/spec/XMI/20131001"`, `xmlns:uml="http://www.omg.org/spec/UML/20131001"`.
- **Identifiers** (D42): `xmi:id` is the package's XMI prefix plus the qualified name (`schema.Dataset.name`); unnamed elements get fixed suffixes (`.ownedEnd`, `.lowerValue`, `.upperValue`, `.defaultValue`, `.generalization`, `.ownedComment`); `xmi:uuid` is the package's XMI namespace IRI + `#` + `xmi:id` (`https://w3id.org/cdif/schema/xmi/#schema.Dataset.name`). Identifiers stay the same across versions as long as the qualified name does.
- **Names** (D13, D41): every name is an identifier (letters and digits); property names are the local names of their CURIEs (`schema:name` → `name`); associations and dependencies are named `<Source>_<role>_<Target>`; no other name contains an underscore.
- **Multiplicity**: `lowerValue` is a LiteralInteger (no value = 0), `upperValue` a LiteralUnlimitedNatural (`*` for unbounded); a missing element means 1.
- **Navigability**: the navigable end of an association is an `ownedAttribute` of the source class; the other end is an unnamed `ownedEnd` of the association, never serialized.

## 5. Special solutions, with examples

UCMIS has no stereotypes and no tagged values, so everything a JSON-LD-based model needs beyond plain class modelling is expressed with the items in section 3. Each solution below states the need, the solution, an XMI excerpt, an instance excerpt and the decisions behind it.

### 5.1 Union types

**Need.** schema.org allows several types for most properties (a creator is a Person or an Organization; a unit of measure is a DefinedTerm, a SKOS concept or a plain string). UML has no union type, and modelling the alternatives as a common superclass would invent classes that do not exist in any vocabulary.

**Solution** (D14, D20, D54, D73, rules U1–U11):

- A union is a **Class in the reserved package `unions`**, named after its alternatives (`ConceptOrTermOrString`).
- It has **one property per alternative**, each \[0..1\], named after the alternative's type (U5). Exactly one alternative is present in a value (U1, a rule the generators enforce).
- A union has **no generalization** (U4) and is never abstract (GQ-18).
- A union is **transparent** in instances: the value is the chosen alternative itself; the union has no `@type` and no wrapper object (U3).
- Unions **nest** (U7): an alternative may be another union; the generators flatten them.
- Each class-typed alternative carries its own **embedding** (section 5.2): composite, none or shared.
- Being in the `unions` package is the only marker; no stereotype is needed.

**XMI.** `unions:ConceptOrTermOrString` has a nested union and a string alternative; `unions:ConceptOrTerm` has two class alternatives with different embedding:

```xml
<packagedElement xmi:id="unions.ConceptOrTermOrString" xmi:type="uml:Class">
  <name>ConceptOrTermOrString</name>
  <ownedAttribute xmi:id="unions.ConceptOrTermOrString.conceptOrTerm" xmi:type="uml:Property">
    <!-- multiplicity [0..1] -->
    <name>conceptOrTerm</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="unions.ConceptOrTermOrString_conceptOrTerm_ConceptOrTerm"/>
    <type xmi:idref="unions.ConceptOrTerm"/>
  </ownedAttribute>
  <ownedAttribute xmi:id="unions.ConceptOrTermOrString.string" xmi:type="uml:Property">
    <!-- multiplicity [0..1] -->
    <name>string</name>
    <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#String" xmi:type="uml:PrimitiveType"/>
  </ownedAttribute>
</packagedElement>

<packagedElement xmi:id="unions.ConceptOrTerm" xmi:type="uml:Class">
  <name>ConceptOrTerm</name>
  <ownedAttribute xmi:id="unions.ConceptOrTerm.definedTerm" xmi:type="uml:Property">
    <!-- multiplicity [0..1] -->
    <name>definedTerm</name>
    <aggregation>composite</aggregation>          <!-- embedded -->
    <association xmi:idref="unions.ConceptOrTerm_definedTerm_DefinedTerm"/>
    <type xmi:idref="schema.DefinedTerm"/>
  </ownedAttribute>
  <ownedAttribute xmi:id="unions.ConceptOrTerm.concept" xmi:type="uml:Property">
    <!-- multiplicity [0..1] -->
    <name>concept</name>
    <aggregation>shared</aggregation>             <!-- embedded or @id reference -->
    <association xmi:idref="unions.ConceptOrTerm_concept_Concept"/>
    <type xmi:idref="skos.Concept"/>
  </ownedAttribute>
</packagedElement>
```

A property uses the union as its type, e.g. `cdi:RepresentedVariable` `describedUnitOfMeasure : unions:ConceptOrTermOrString [0..1]`.

**Instances.** Flattened, the union allows four forms; none mentions the union:

```json
{ "cdif:describedUnitOfMeasure": { "@type": "schema:DefinedTerm", "schema:name": "metre", "schema:termCode": "m" } }
{ "cdif:describedUnitOfMeasure": { "@id": "http://qudt.org/vocab/unit/M" } }
{ "cdif:describedUnitOfMeasure": { "@type": "skos:Concept", "@id": "http://qudt.org/vocab/unit/M", "skos:prefLabel": "metre" } }
{ "cdif:describedUnitOfMeasure": "metre" }
```

**Generated counterparts.** JSON Schema: `anyOf` of `$ref` to the DefinedTerm schema, an `{"@id"}` object or the Concept schema, and `type: string`. SHACL: `sh:or` of `sh:node` of the DefinedTerm shape, `sh:nodeKind sh:IRI` (the reference), `sh:node` of the Concept shape and `sh:datatype xsd:string`; never `sh:class`, since a referenced node is often not in the data graph (D21). Pydantic: `Union[DefinedTerm, IdRef, Concept, str]`.

**Distinguishability** (U8, D73, D74): after flattening, the class alternatives of a union that types a value must have different `@type` values; several lexically constrained string types (patterns, xsd lexical types) may coexist, a plain String only alone among the string types. A union used only as the widest type of a catalogue property is exempt.

### 5.2 Embedding or reference

**Need.** In JSON-LD a related object is either written inline (embedded, often a blank node) or referred to by its `@id`. Some properties must embed, some must refer, some allow both. The relationship in UML must say which.

**Solution** (D19, D47, D77): the `aggregation` of the navigable end carries it.

| Workbook Embedding | aggregation | Instance |
| --- | --- | --- |
| embedded | composite | an object written inline |
| reference | none | `{"@id": "…"}` only |
| either | shared | inline or `{"@id": "…"}` |

The unnamed opposite end (`ownedEnd`) is \[0..1\] when the navigable end is composite (an embedded object belongs to at most one owner, as UML requires) and \[0..\*\] otherwise (D77). Union-typed properties are composite; the embedding sits on the union's alternatives (D47 (3)).

**XMI.** Embedded (`schema:Dataset` `subjectOf`), reference (`cdif:ForeignKey` `references`) and the association with its owned end:

```xml
<ownedAttribute xmi:id="schema.Dataset.subjectOf" xmi:type="uml:Property">
  <!-- multiplicity [1..1] -->
  <name>subjectOf</name>
  <aggregation>composite</aggregation>
  <association xmi:idref="schema.Dataset_subjectOf_CatalogRecord"/>
  <type xmi:idref="cdif.CatalogRecord"/>
</ownedAttribute>

<ownedAttribute xmi:id="cdif.ForeignKey.references" xmi:type="uml:Property">
  <!-- multiplicity [1..1] -->
  <name>references</name>
  <association xmi:idref="cdif.ForeignKey_references_PrimaryKey"/>
  <type xmi:idref="cdif.PrimaryKey"/>
</ownedAttribute>

<packagedElement xmi:id="schema.Dataset_distribution_Distribution" xmi:type="uml:Association">
  <name>Dataset_distribution_Distribution</name>
  <memberEnd xmi:idref="schema.Dataset.distribution"/>
  <memberEnd xmi:idref="schema.Dataset_distribution_Distribution.ownedEnd"/>
  <ownedEnd xmi:id="schema.Dataset_distribution_Distribution.ownedEnd" xmi:type="uml:Property">
    <!-- multiplicity [0..1] -->
    <association xmi:idref="schema.Dataset_distribution_Distribution"/>
    <type xmi:idref="schema.Dataset"/>
  </ownedEnd>
</packagedElement>
```

**Instances.**

```json
{ "@id": "#ds", "@type": "schema:Dataset",
  "schema:subjectOf": { "@type": "schema:Dataset", "schema:additionalType": [ { "@id": "dcat:CatalogRecord" } ],
                        "schema:about": { "@id": "#ds" },
                        "dcterms:conformsTo": [ { "@id": "https://w3id.org/cdif/core/1.1" } ] } }

{ "@type": "cdif:ForeignKey", "cdif:references": { "@id": "#pk-stations" },
  "cdif:isComposedOf": { "@list": [ { "@id": "#var-station-id" } ] } }
```

### 5.3 Node identifiers (`@id`)

**Need.** Some classes must have an `@id` (a Dataset), some may have one (a PrimaryKey that is referenced), some must not (a value object such as cdif:Identifier or cdif:DescriptorValueEntry, which D81 (6) made classes so that their association ends may carry an aggregation kind; a concrete class with Identity forbidden may also have no Type values, C05).

**Solution** (D38, D76 (6)): the Classes column Identity becomes an attribute `id : xsd:anyURI`, \[1\] for required and \[0..1\] for optional; there is no attribute when Identity is forbidden. The attribute is declared only where Identity differs from the nearest identified ancestor, so subclasses inherit it (55 id attributes, none redefined). The generators write it as `@id`.

```xml
<ownedAttribute xmi:id="schema.Dataset.id" xmi:type="uml:Property">
  <!-- multiplicity [1..1] -->
  <name>id</name>
  <type xmi:idref="xsd.anyURI"/>
</ownedAttribute>
```

```json
{ "@id": "https://doi.org/10.5281/zenodo.1234567", "@type": "schema:Dataset", "schema:name": "Snow depth, Northern Hemisphere" }
```

### 5.4 Ordered values (`@list`)

**Need.** JSON arrays are ordered, but in JSON-LD (RDF) repeated values are a set. Where the order carries meaning (author order, key components), it must survive the RDF round trip.

**Solution** (D35): `isOrdered = true`; the generators require the values to be wrapped in `{"@list": […]}` (an RDF list). Six properties use it: `schema:Dataset` creator, `skos:ConceptScheme` creator, `cdi:DescriptorValueDomain` takesValuesFrom, `cdi:Statistics` statistic, `cdif:PrimaryKey` and `cdif:ForeignKey` isComposedOf.

```xml
<ownedAttribute xmi:id="cdif.PrimaryKey.isComposedOf" xmi:type="uml:Property">
  <!-- multiplicity [1..*] -->
  <name>isComposedOf</name>
  <isOrdered>true</isOrdered>
  <aggregation>composite</aggregation>
  <association xmi:idref="cdif.PrimaryKey_isComposedOf_RepresentedOrInstanceVariableRef"/>
  <type xmi:idref="unions.RepresentedOrInstanceVariableRef"/>
</ownedAttribute>
```

```json
{ "schema:creator": { "@list": [
    { "@type": "schema:Person", "schema:name": "A. Author" },
    { "@id": "https://ror.org/03yrm5c26" } ] } }
```

### 5.5 Context classes and their RDF type

**Need.** One RDF class is used in different shapes. `schema:Role` wraps a contributor with a role; `schema:PropertyValue` is used both for identifiers and for measured variables; `schema:Dataset` is used for the dataset and for its catalog record. One UML class per RDF class would merge unrelated properties and cardinalities.

**Solution** (D40, D44, D65 (4)): a **context class** per shape, in the cdif package, with its own properties; a Dependency `<Class>_rdfType_<Supplier>` names the RDF class written as `@type`. Five context classes: `cdif:Contributor` (schema:Role), `cdif:CatalogRecord` (schema:Dataset), `cdif:LabeledLink` (schema:CreativeWork), `cdif:ActionEntryPoint` and `cdif:LinkEntryPoint` (schema:EntryPoint). The classes `cdif:Identifier` and `cdif:VariableMeasured` are written as `schema:PropertyValue` in the same way (their Type values).

```xml
<packagedElement xmi:id="cdif.Contributor" xmi:type="uml:Class">
  <name>Contributor</name>
  <ownedAttribute xmi:id="cdif.Contributor.roleName" xmi:type="uml:Property">
    <!-- multiplicity [1..1] -->
    <name>roleName</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="cdif.Contributor_roleName_DefinedTermOrString"/>
    <type xmi:idref="unions.DefinedTermOrString"/>
  </ownedAttribute>
  <ownedAttribute xmi:id="cdif.Contributor.contributor" xmi:type="uml:Property">
    <!-- multiplicity [1..1] -->
    <name>contributor</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="cdif.Contributor_contributor_Agent"/>
    <type xmi:idref="unions.Agent"/>
  </ownedAttribute>
</packagedElement>

<packagedElement xmi:id="cdif.Contributor_rdfType_SchemaRole" xmi:type="uml:Dependency">
  <name>Contributor_rdfType_SchemaRole</name>
  <client xmi:idref="cdif.Contributor"/>
  <supplier xmi:idref="schema.Role"/>
</packagedElement>
```

```json
{ "schema:contributor": [ {
    "@type": "schema:Role",
    "schema:roleName": "Data curator",
    "schema:contributor": { "@type": "schema:Person", "schema:name": "B. Curator" } } ] }
```

The supplier `schema:Role` is a type anchor: a class without properties that only provides the IRI.

### 5.6 Co-typing

**Need.** An instance may carry two types at once: a DataDownload that is also a `cdi:StructuredDataSet`; an InstanceVariable that is also a `cdif:VariableMeasured` when Discovery and Data Description are combined (D58).

**Solution** (D18, D58): a Dependency `<Class>_coType_<Supplier>` (supplier's prefix added when it is in another package). An instance typed with both must satisfy both classes. Four co-types: DataDownload with cdi:StructuredDataSet, cdi:TabularTextDataSet and schema:Collection; cdi:InstanceVariable with cdif:VariableMeasured.

```xml
<packagedElement xmi:id="schema.DataDownload_coType_CdiStructuredDataSet" xmi:type="uml:Dependency">
  <name>DataDownload_coType_CdiStructuredDataSet</name>
  <client xmi:idref="schema.DataDownload"/>
  <supplier xmi:idref="cdi.StructuredDataSet"/>
</packagedElement>
```

```json
{ "@type": ["schema:DataDownload", "cdi:StructuredDataSet"],
  "schema:contentUrl": "https://example.org/data/stations.csv",
  "cdif:isStructuredBy": { "@id": "#structure-stations" } }
```

### 5.7 The property catalogue

**Need.** A property such as `schema:identifier` is used on many classes with different value types. Its definition, its widest type and its link to the source vocabulary should exist once.

**Solution** (D15, D24, D63, D72 GQ-17): each vocabulary package whose properties CDIF uses (all but cdi, sf and xsd) has an **abstract catalogue class** `<Prefix>Properties` holding every property of that vocabulary CDIF uses, with its widest type and maximum (derived from the class rows; a class property may only narrow it). A class that uses properties of another vocabulary depends on that catalogue with `<Class>_uses_<Prefix>Properties` (39 such dependencies); properties of the class's own vocabulary need no link. Since the `_uses_` link alone cannot tell which vocabulary a property name belongs to when two catalogues have it, the package's read-only `PropertyInformation` data type states the CURIE of every class property from another vocabulary (132 attributes, named class + property: `cdif.PropertyInformation.catalogRecordDescription` = `schema:description`; D82 (1)). The catalogue member carries the documentation and the source definition.

```xml
<packagedElement xmi:id="schema.SchemaProperties" xmi:type="uml:Class">
  <name>SchemaProperties</name>
  <isAbstract>true</isAbstract>
  <ownedAttribute xmi:id="schema.SchemaProperties.identifier" xmi:type="uml:Property">
    <!-- multiplicity [0..1] -->
    <name>identifier</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="schema.SchemaProperties_identifier_IdentifierOrString"/>
    <type xmi:idref="unions.IdentifierOrString"/>
  </ownedAttribute>
  <!-- … one member per schema: property CDIF uses -->
</packagedElement>

<packagedElement xmi:id="schema.Dataset_uses_CdifProperties" xmi:type="uml:Dependency">
  <name>Dataset_uses_CdifProperties</name>
  <client xmi:idref="schema.Dataset"/>
  <supplier xmi:idref="cdif.CdifProperties"/>
</packagedElement>
```

Conformance (D63): a class property's type conforms to the catalogue's widest type if it is the same, one of its union alternatives, or a union of conforming alternatives; a pattern conforms to its base type, an xsd lexical type to String. Extensions beyond the source vocabulary's range are documented with a rationale (D24, D71).

### 5.8 Primitive types

**Need.** Value types beyond UML's String, Integer, Boolean: URIs, dates, language tags, decimals, WKT geometries, with their JSON Schema formats and SHACL datatypes.

**Solution** (D46, D50, D63, D76 (5)): the xsd package holds PrimitiveTypes named after the xsd local names (anyURI, decimal, date, dateTime, gYear, gYearMonth, language); the lexical ones specialize UML String, so a String-typed catalogue property accepts them; xsd:decimal (UML Real is not used) and geosparql:wktLiteral have no general. Instances write them as plain JSON strings (D46 R2); wktLiteral is a typed value object.

```xml
<packagedElement xmi:id="xsd.date" xmi:type="uml:PrimitiveType">
  <name>date</name>
  <generalization xmi:id="xsd.date.generalization" xmi:type="uml:Generalization">
    <general href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#String" xmi:type="uml:PrimitiveType"/>
  </generalization>
</packagedElement>
```

```json
{ "schema:dateModified": "2026-11-30",
  "geosparql:asWKT": [ { "@type": "geosparql:wktLiteral", "@value": "POINT(10.0 53.5)" } ] }
```

**Language-tagged text** (D25) is not a primitive: the union `unions:LangStringOrString` has the alternatives String and the data type `common:LanguageTaggedValue` (value : String, language : xsd:language), written with the JSON-LD keys `@value` and `@language`:

```json
{ "skos:prefLabel": [ "snow depth", { "@value": "Schneehöhe", "@language": "de" } ] }
```

### 5.9 Pattern types

**Need.** Strings with a fixed form (HTTP URLs, e-mail addresses, hex checksums, ISO 8601 intervals) need a regular expression the generators turn into `pattern` / `sh:pattern`, without tagged values.

**Solution** (D36, D63): a PrimitiveType per pattern in the reserved package `patterns`, specializing its base type (String or xsd:anyURI); the regular expression is the default value of an attribute of `PatternInformation` (lowerCamel name of the pattern), typed `common:Regex`. The string-based xsd types have their lexical space in the same way in `xsd.PatternInformation` (`date`, `dateTime`, `gYear`, `gYearMonth`, `language`, `anyURI`; D46 R2, D83 (1)), since instances write their values as plain strings.

```xml
<packagedElement xmi:id="patterns.HttpUrl" xmi:type="uml:PrimitiveType">
  <name>HttpUrl</name>
  <generalization xmi:id="patterns.HttpUrl.generalization" xmi:type="uml:Generalization">
    <general xmi:idref="xsd.anyURI"/>
  </generalization>
</packagedElement>

<packagedElement xmi:id="patterns.PatternInformation" xmi:type="uml:DataType">
  <name>PatternInformation</name>
  <ownedAttribute xmi:id="patterns.PatternInformation.httpUrl" xmi:type="uml:Property">
    <!-- multiplicity [1..1] -->
    <name>httpUrl</name>
    <isReadOnly>true</isReadOnly>
    <defaultValue xmi:id="patterns.PatternInformation.httpUrl.defaultValue" xmi:type="uml:LiteralString">
      <value>^https?://[^\s]+$</value>
    </defaultValue>
    <type xmi:idref="common.Regex"/>
  </ownedAttribute>
</packagedElement>
```

Used by, e.g., `cdif:Identifier` url, `cdif:LabeledLink` url, `schema:ContactPoint` email (patterns:Email), `spdx:Checksum` checksumValue (patterns:HexBinary):

```json
{ "@type": "spdx:Checksum", "spdx:algorithm": "SHA256",
  "spdx:checksumValue": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08" }
```

### 5.10 Serialized keys

**Need.** A few JSON keys are not valid UML names: `schema:query-input`, and the JSON-LD keywords `@value` and `@language`.

**Solution** (D41 (4), D72 GQ-11): the UML property gets an identifier name (`queryInput`, `value`, `language`); the package's read-only `KeyInformation` data type maps that name to the key written in instances.

```xml
<packagedElement xmi:id="schema.KeyInformation" xmi:type="uml:DataType">
  <name>KeyInformation</name>
  <ownedAttribute xmi:id="schema.KeyInformation.queryInput" xmi:type="uml:Property">
    <!-- multiplicity [1..1] -->
    <name>queryInput</name>
    <isReadOnly>true</isReadOnly>
    <defaultValue xmi:id="schema.KeyInformation.queryInput.defaultValue" xmi:type="uml:LiteralString">
      <value>query-input</value>
    </defaultValue>
    <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#String" xmi:type="uml:PrimitiveType"/>
  </ownedAttribute>
</packagedElement>
```

`common.KeyInformation` maps `value` → `@value` and `language` → `@language`. The property IRI is the prefix plus the serialized key (`schema:query-input`).

### 5.11 Enumerations with exact values

**Need.** Some closed value sets have values that are not valid UML names: `xsd:anyURI`, `\r\n`.

**Solution** (D23, D81 (3)): the literal's name is an identifier. The exact value goes into the read-only data type **LiteralInformation** of the enumeration's package, one attribute per literal whose value differs from its name, named enumeration (lowerCamel) + literal (capitalised), with the value as default (a LiteralString), like KeyInformation (5.10). The generators use it for `enum` / `sh:in`; a literal without an attribute serializes as its name. (Until D81 the value was the literal's `specification`, which UCMIS does not include.) 35 attributes, all in `cdif.LiteralInformation`.

```xml
<packagedElement xmi:id="cdif.XsdDataType" xmi:type="uml:Enumeration">
  <name>XsdDataType</name>
  <ownedLiteral xmi:id="cdif.XsdDataType.anyURI" xmi:type="uml:EnumerationLiteral">
    <name>anyURI</name>
  </ownedLiteral>
  <!-- … -->
</packagedElement>
<packagedElement xmi:id="cdif.LiteralInformation" xmi:type="uml:DataType">
  <name>LiteralInformation</name>
  <ownedAttribute xmi:id="cdif.LiteralInformation.xsdDataTypeAnyURI" xmi:type="uml:Property">
    <name>xsdDataTypeAnyURI</name>
    <isReadOnly>true</isReadOnly>
    <defaultValue xmi:id="cdif.LiteralInformation.xsdDataTypeAnyURI.defaultValue" xmi:type="uml:LiteralString">
      <value>xsd:anyURI</value>
    </defaultValue>
    <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#String" xmi:type="uml:PrimitiveType"/>
  </ownedAttribute>
  <!-- … -->
</packagedElement>
```

```json
{ "@type": "cdi:SubstantiveValueDomain", "cdif:recommendedDataType": [ "xsd:decimal" ] }
```

### 5.12 Package metadata

**Need.** Each package needs metadata (title, versions, RDF namespace, XMI namespace, documentation links; for profiles their root classes and how repeated values are written), and UCMIS has no tagged values.

**Solution** (D10, D31, D48, D65, D66, D76 (2), D78 (2)): a read-only data type `PackageInformation` in every package; each metadata item is an attribute whose default value is the value.

| Attribute | Type | Example (cdifDataStructure) |
| --- | --- | --- |
| title, subtitle, acronym | String | CDIF Data Structure |
| majorVersion, minorVersion | Integer | 1, 1 |
| language | String | en |
| rdfNamespacePrefix, rdfNamespaceUri | String, xsd:anyURI | (vocabulary packages: schema, http://schema.org/) |
| xmiNamespacePrefix, xmiNamespaceUri | String, xsd:anyURI | cdifDataStructure, https://w3id.org/cdif/cdifDataStructure/xmi/ |
| documentationUri, fieldLevelDocumentationUri | xsd:anyURI | links to the IG and its field tables |
| profileRoot (profiles) | String | schema.Dataset cdi.WideDataStructure cdi.LongDataStructure cdi.DimensionalDataStructure |
| repeatableValueForm (profiles) | String | array |

```xml
<ownedAttribute xmi:id="cdifDataStructure.PackageInformation.profileRoot" xmi:type="uml:Property">
  <!-- multiplicity [1..1] -->
  <name>profileRoot</name>
  <isReadOnly>true</isReadOnly>
  <defaultValue xmi:id="cdifDataStructure.PackageInformation.profileRoot.defaultValue" xmi:type="uml:LiteralString">
    <value>schema.Dataset cdi.WideDataStructure cdi.LongDataStructure cdi.DimensionalDataStructure</value>
  </defaultValue>
  <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#String" xmi:type="uml:PrimitiveType"/>
</ownedAttribute>
```

`CDIFModels` has its own PackageInformation with the release identity (Cross-Domain Interoperability Framework, CDIF, 1.1, XMI namespace https://w3id.org/cdif/xmi/).

### 5.13 Rules

**Need.** Conditions that involve more than one property (at least one of url or distribution; a dimensional structure has only dimension, measure and attribute components; a record that declares a profile must have certain parts) cannot be expressed by multiplicities, and UCMIS has no constraints or OCL.

**Solution** (D22, D56, D66, D68, D72 GQ-07/GQ-10, D78): a read-only data type `RuleInformation` in the package that owns the rule; one attribute per rule, typed `common:RuleText`; its default value is the rule as `key=value` fields separated by `; `. The downstream generators parse it into JSON Schema (`if`/`then`, `anyOf`, `not`), SHACL (`sh:or`, `sh:xone`, `sh:not`, SPARQL) and Pydantic validators.

| Field | Meaning |
| --- | --- |
| profile | the owning profile (absent for Universe rules) |
| appliesTo | the class whose instances are checked |
| kind | conditional, at-least-one-of, exactly-one-of, mutually-exclusive, restrict-values, consistency |
| severity | violation or warning |
| if, then | condition and effect in the rule grammar (D22) |
| properties | the properties of a group rule |

The same form carries four kinds of rule attributes:

| Attribute name | Source | Example |
| --- | --- | --- |
| rule\<ID> | Rules sheet | ruleDS02 |
| rec\<CODE>\<Class>\<Prop> | recommended rows of Profile selection (D56, D78 (4)) | recDSRepresentedVariableName |
| range\<Class>\<Prop> | Min value / Max value of Properties (D66, D76 (4)) | rangeGeoCoordinatesLatitude |
| rule\<CODE>Conformance | Profiles conformsTo, unless the profile's own rules state it (D78 (5)) | ruleDSConformance |

There are 90 rules. Each has a Definition comment that generators use as its message (`sh:message`, Pydantic error text; D83 (7)); for the generated kinds the text is specific ("schema:description is recommended on schema:Dataset in cdifCore: a record without it gets a warning"). D83 (2) and (5) added the predicates `PATH less than PATH`, `PATH at most PATH` (SHACL `sh:lessThan`, `sh:lessThanOrEquals`) and `is an IRI in namespace <IRI>`; the first rules using them are R-DISC-12 (`schema:minValue at most schema:maxValue`) and R-DD-12 (`cdif:minimumLength at most cdif:maximumLength`). Strings are non-empty and repeatable unordered values unique by convention (D83 (3), (4)); the SHACL entry point checks that a record has one root node (D83 (8)).

```xml
<ownedAttribute xmi:id="cdifDataStructure.RuleInformation.ruleDS02" xmi:type="uml:Property">
  <!-- multiplicity [1..1] -->
  <name>ruleDS02</name>
  <isReadOnly>true</isReadOnly>
  <defaultValue xmi:id="cdifDataStructure.RuleInformation.ruleDS02.defaultValue" xmi:type="uml:LiteralString">
    <value>profile=cdifDataStructure; appliesTo=cdi:DimensionalDataStructure; kind=restrict-values; severity=violation; then=cdif:hasDataStructureComponent values restricted to cdi:DimensionComponent, cdi:MeasureComponent, cdi:AttributeComponent</value>
  </defaultValue>
  <type xmi:idref="common.RuleText"/>
</ownedAttribute>
```

Further values from the generated model:

```
ruleCORE01                   profile=cdifCore; appliesTo=schema:Dataset; kind=at-least-one-of; severity=violation; properties=schema:url, schema:distribution
ruleDS09                     profile=cdifDataStructure; appliesTo=cdi:RepresentedVariable; kind=mutually-exclusive; severity=violation; properties=cdif:definition, cdif:externalDefinition
recDSRepresentedVariableName profile=cdifDataStructure; appliesTo=cdi:RepresentedVariable; kind=consistency; severity=warning; then=cdif:name present
rangeGeoCoordinatesLatitude  appliesTo=schema:GeoCoordinates; kind=consistency; severity=violation; then=every value of schema:latitude is between -90 and 90
ruleDSConformance            profile=cdifDataStructure; appliesTo=schema:Dataset; kind=consistency; severity=violation; then="schema:subjectOf/dcterms:conformsTo has value \"https://w3id.org/cdif/data_structure/1.1\""
```

An instance that breaks ruleDS02, because a dimensional structure may not have an identifier component:

```json
{ "@type": "cdi:DimensionalDataStructure",
  "cdif:hasDataStructureComponent": [
    { "@type": "cdi:DimensionComponent", "cdif:isDefinedByRepresentedVariable": { "@id": "#var-time" } },
    { "@type": "cdi:IdentifierComponent", "cdif:isDefinedByRepresentedVariable": { "@id": "#var-id" } } ] }
```

Warnings (13 rules plus the recommended rules) exist only in SHACL and Pydantic; JSON Schema has no severity and gets a note in the description.

### 5.14 Profiles

**Need.** Seven profiles select parts of the Universe and narrow some of them (a property required instead of optional, a union with fewer alternatives). Profiles build on each other (Data Structure on Core, Discovery and Data Description). The profile packages must stay readable in EA and Papyrus, and UCMIS allows single inheritance only.

**Solution** (D12, D57, D75, D78):

1. **Own rows only.** A profile package holds what the profile itself sets; what it takes from the profiles it depends on stays there.
2. **Membership: `SelectionInformation`.** A read-only data type with one attribute per selected class, named prefix + class (`schemaDataset`), typed by the Universe class, its default value the selected property CURIEs, space-separated. Subclasses of a selected class are included (subclass expansion, GQ-29).
3. **Narrowing: profile classes.** Only where a profile narrows a property (higher minimum, lower maximum, narrower type) does the package get a class with the Universe class's name that specializes it and redefines only the narrowed members.
4. **Narrowed unions: profile unions.** Where a profile allows only some alternatives of a union, the package gets a union of the same name that specializes the Universe union and redefines the dropped alternatives with multiplicity \[0..0\]; the narrowed property is typed by it.
5. **Exclusion** is a rule `P requirement forbidden` (no \[0..0\] on ordinary properties): a property not listed is simply not part of the profile.
6. **Composition: `dependsOn` and entry points.** A Dependency `<Client>_dependsOn_<Supplier>` between the packages records which profiles a profile builds on. Validation combines them as a conjunction: a record must satisfy the profile and every profile it depends on (D57). The generator writes per profile an entry point that does this (out/entrypoints/).

**XMI: selection** (excerpt of cdifDiscovery):

```xml
<packagedElement xmi:id="cdifDiscovery.SelectionInformation" xmi:type="uml:DataType">
  <name>SelectionInformation</name>
  <ownedAttribute xmi:id="cdifDiscovery.SelectionInformation.schemaDataset" xmi:type="uml:Property">
    <!-- multiplicity [1..1] -->
    <name>schemaDataset</name>
    <isReadOnly>true</isReadOnly>
    <defaultValue xmi:id="cdifDiscovery.SelectionInformation.schemaDataset.defaultValue" xmi:type="uml:LiteralString">
      <value>schema:measurementTechnique schema:variableMeasured schema:spatialCoverage schema:temporalCoverage dqv:hasQualityMeasurement</value>
    </defaultValue>
    <type xmi:idref="schema.Dataset"/>
  </ownedAttribute>
  <ownedAttribute xmi:id="cdifDiscovery.SelectionInformation.schemaDefinedTerm" xmi:type="uml:Property">
    <!-- multiplicity [1..1] -->
    <name>schemaDefinedTerm</name>
    <isReadOnly>true</isReadOnly>
    <defaultValue xmi:id="cdifDiscovery.SelectionInformation.schemaDefinedTerm.defaultValue" xmi:type="uml:LiteralString">
      <value>schema:name schema:identifier schema:termCode schema:inDefinedTermSet</value>
    </defaultValue>
    <type xmi:idref="schema.DefinedTerm"/>
  </ownedAttribute>
  <!-- … one attribute per selected class -->
</packagedElement>
```

**XMI: profile class, profile union and dependency** (cdifDiscovery: a dataset's measured variables are only cdif:VariableMeasured, not cdi:InstanceVariable):

```xml
<packagedElement xmi:id="cdifDiscovery.Dataset" xmi:type="uml:Class">
  <name>Dataset</name>
  <generalization xmi:id="cdifDiscovery.Dataset.generalization" xmi:type="uml:Generalization">
    <general xmi:idref="schema.Dataset"/>
  </generalization>
  <ownedAttribute xmi:id="cdifDiscovery.Dataset.variableMeasured" xmi:type="uml:Property">
    <!-- multiplicity [0..*] -->
    <name>variableMeasured</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="cdifDiscovery.Dataset_variableMeasured_VariableMeasuredOrInstanceVariable"/>
    <redefinedProperty xmi:idref="schema.Dataset.variableMeasured"/>
    <type xmi:idref="cdifDiscovery.VariableMeasuredOrInstanceVariable"/>
  </ownedAttribute>
</packagedElement>

<packagedElement xmi:id="cdifDiscovery.VariableMeasuredOrInstanceVariable" xmi:type="uml:Class">
  <name>VariableMeasuredOrInstanceVariable</name>
  <generalization xmi:id="cdifDiscovery.VariableMeasuredOrInstanceVariable.generalization" xmi:type="uml:Generalization">
    <general xmi:idref="unions.VariableMeasuredOrInstanceVariable"/>
  </generalization>
  <ownedAttribute xmi:id="cdifDiscovery.VariableMeasuredOrInstanceVariable.instanceVariable" xmi:type="uml:Property">
    <!-- multiplicity [0..0] -->
    <name>instanceVariable</name>
    <aggregation>composite</aggregation>
    <association xmi:idref="cdifDiscovery.VariableMeasuredOrInstanceVariable_instanceVariable_InstanceVariable"/>
    <redefinedProperty xmi:idref="unions.VariableMeasuredOrInstanceVariable.instanceVariable"/>
    <type xmi:idref="cdi.InstanceVariable"/>
  </ownedAttribute>
</packagedElement>

<packagedElement xmi:id="cdifDiscovery.cdifDiscovery_dependsOn_cdifCore" xmi:type="uml:Dependency">
  <name>cdifDiscovery_dependsOn_cdifCore</name>
  <client xmi:idref="cdifDiscovery"/>
  <supplier xmi:idref="cdifCore"/>
</packagedElement>
```

In Data Description the opposite holds (instanceVariable kept, variableMeasured \[0..0\]), and `describedUnitOfMeasure` on InstanceVariable and DescriptorVariable drops the string alternative through the profile union `cdifDataDescription.ConceptOrTermOrString`:

```xml
<packagedElement xmi:id="cdifDataDescription.ConceptOrTermOrString" xmi:type="uml:Class">
  <name>ConceptOrTermOrString</name>
  <generalization xmi:id="cdifDataDescription.ConceptOrTermOrString.generalization" xmi:type="uml:Generalization">
    <general xmi:idref="unions.ConceptOrTermOrString"/>
  </generalization>
  <ownedAttribute xmi:id="cdifDataDescription.ConceptOrTermOrString.string" xmi:type="uml:Property">
    <!-- multiplicity [0..0] -->
    <name>string</name>
    <redefinedProperty xmi:idref="unions.ConceptOrTermOrString.string"/>
    <type href="http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#String" xmi:type="uml:PrimitiveType"/>
  </ownedAttribute>
</packagedElement>
```

So the Universe allows `"cdif:describedUnitOfMeasure": "metre"`; a record that declares Data Description must use a DefinedTerm or a concept instead (section 5.1).

**Entry points** (out/entrypoints/, D75 (1), D80 (5)): for cdifDataStructure

```json
{ "$id": "cdifDataStructure.entry.schema.json",
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "CDIF Data Structure 1.1 - entry point",
  "allOf": [ { "$ref": "cdifDataStructure.schema.json" }, { "$ref": "cdifCore.schema.json" },
             { "$ref": "cdifDiscovery.schema.json" }, { "$ref": "cdifDataDescription.schema.json" },
             { "anyOf": [ { "$ref": "#/$defs/closed-schema.Dataset" } ] } ],
  "$defs": { "closed-schema.Dataset": { "type": "object", "additionalProperties": false, "properties": { … } }, … } }
```

```turtle
<https://w3id.org/cdif/data_structure/1.1/shapes/entry> a owl:Ontology ;
    owl:imports <https://w3id.org/cdif/data_structure/1.1/shapes> ;
    owl:imports <https://w3id.org/cdif/core/1.1/shapes> ;
    owl:imports <https://w3id.org/cdif/discovery/1.1/shapes> ;
    owl:imports <https://w3id.org/cdif/data_description/1.1/shapes> .
```

The profile schemas and shapes are open; the entry point adds the **closed check** (D82 (3)): per class a record can reach, only the properties in the union of the composed selections (a reached but unselected class: its Universe properties). In JSON Schema these are closed `$defs` entries (`additionalProperties: false`) combined with the `allOf` above; in SHACL `sh:closed` shapes per Type value. So a Data Structure record may carry Core, Discovery and Data Description properties, but no others, at any depth. (The 1.1 schemas are closed per profile, which made them impossible to combine.)

**Why this design.** D12's first approach (each profile package holding the merged profile) produced 1,225 redefinitions and 754 profile associations, of which 12 narrowed anything; the diagrams were unreadable, and chaining profile classes to the depended-on profiles would need multiple inheritance. The published 1.1 schemas also contain only their own profile; their missing entry point accepted `{}` as a valid Discovery record. With D75 the profile packages hold 12 profile classes, 3 profile unions and 98 SelectionInformation entries.

### 5.15 Documentation in comments

**Need.** Every element needs a definition; where it comes from a source vocabulary, the source definition and its release must be visible; CDIF adds examples and notes. The downstream documentation generator needs structured text.

**Solution** (D26, D43, D51, D79): one `ownedComment` per element, its body in reStructuredText with the sections **Definition**, **Source definition**, **Examples**, **Explanatory notes**, in that order. Definitions, examples and notes are written in `docs/<prefix>/<Name>.rst`; the Source definition is taken from the pinned release (schema.org, DDI-CDI 1.1b, the vocabularies in sources/) with the release and IRI in brackets. Where no text exists, the generator writes one (unions, enumerations, information data types, profile classes; D79). Profile notes go to the SelectionInformation attribute of the class and, where one exists, to the profile class (D75, D79 (3)).

```xml
<ownedComment xmi:id="schema.Dataset.name.ownedComment" xmi:type="uml:Comment">
  <annotatedElement xmi:idref="schema.Dataset.name"/>
  <body>Source definition
=================

The name of the item. [schema.org: https://schema.org/name]

Explanatory notes
=================

A descriptive name of a dataset (e.g., 'Snow depth in Northern Hemisphere'). The name should uniquely identify the described resource for human use, in the scope of the metadata catalog containing this metadata record. …</body>
</ownedComment>
```

A profile's notes on its selected properties, in the SelectionInformation attribute (cdifCore, schemaDataDownload):

```
Property notes
==============

description
   string providing information to document this download option in user interface

encodingFormat
   Identifier for format from a registry
```

1,545 elements have a comment; every body is checked as valid rST (docutils, warning level).

## 6. Checks and validation

| Check | Where | Result (9 Dec) |
| --- | --- | --- |
| Workbook row checks and the Checks sheet | CDIF_profile_workbook.xlsx | 0 problems, 1 open row (D32) |
| Catalogue derivation and conformance (D63) | extract/catalogue_widest.py | 0 non-conforming |
| Profile composition (D57) | extract/compose_check.py | 0 conflicts |
| Generator checks C01–C19, W01–W02 | python3 -m generator, Stage 1 | 0 errors, 2 warnings (D32) |
| XMI structure (ids unique, references resolve, canonical order) | generator/validate_xmi.py | 0 problems |
| UML constraints (generalization, redefinition consistency, multiplicity_of_composite, …) and the UCMIS item list plus the D81 extension | generator/tools/check_uml.py | 0 problems |
| Eclipse UML2 Diagnostician | generator/tools/uml2val (Maven) | 0 errors, 0 warnings (after D83, 9 Dec) |
| Documentation (every docs entry placed, valid rST) | Stage 5; docs_tools/check_docs.py | 0 errors |
| Divergence from the draft model and the 1.1 artifacts | Stage 6 | 1,133 differences, each with its decision refs |
| Unit tests | generator/tests (94 tests) | all pass |
| EA round trip | generator/tools/compare_xmi.py, EA_ROUNDTRIP.md | pending |

## 7. UCMIS conformance (D81)

D81 (decided 9 Dec) settles the six items the model used that UCMIS does not include: four are kept and proposed as a UCMIS extension, two are replaced by UCMIS items. `generator/tools/check_uml.py` checks every element type of the XMI against the UCMIS item list plus the four extension items, and reports any EnumerationLiteral.specification or aggregation on a DataType attribute.

| # | Item | Where | Decision | Effect |
| --- | --- | --- | --- | --- |
| 1 | Dependency | rdfType, coType, uses, dependsOn (56) | extend UCMIS | none |
| 2 | redefinedProperty | profile classes and profile unions (16) | extend UCMIS | none |
| 3 | EnumerationLiteral.specification | literals whose value is not a name (35) | replaced: LiteralInformation data type | literals keep only their names; `cdif.LiteralInformation.xsdDataTypeAnyURI = 'xsd:anyURI'` (5.11) |
| 4 | LiteralInteger / LiteralBoolean defaults | majorVersion, minorVersion (46), isWeighted (1) | extend UCMIS | none |
| 5 | defaultValue on a class attribute | time:TimePosition hasTRS (1) | extend UCMIS | none |
| 6 | aggregation on DataType attributes | cdif:Identifier propertyID, cdif:DescriptorValueEntry isDefinedBy (2) | replaced: the two become Classes with Identity forbidden | no `id` attribute, no `@id`; DescriptorValueEntry has no Type values, so no `@type` is required (C05 exempts value classes) |

The extension proposal for the UCMIS maintainers (reports/UCMIS_extension_proposal.md): Dependency (unstereotyped, between classifiers and packages); Property.redefinedProperty; LiteralInteger and LiteralBoolean as defaultValue; defaultValue on Class attributes. The Eclipse UML2 Diagnostician reports 0 errors and 0 warnings on the D83 model; the EA round trip should confirm that EA keeps the four extension items.

## 8. Where to find what

| Topic | Source |
| --- | --- |
| The model | out/cdif-model.xmi |
| Every sheet and column and its UML counterpart | reports/Workbook_sheets_and_columns.md |
| Every decision | decisions/decisions.csv (D01–D84); live sheet: CDIF UML Model – Decision Sheet |
| The generator stages, inputs and outputs | GENERATOR_PLAN.md, generator/README.md |
| Counts per package, profile composition, comments, XMI checks | out/generator_report.md |
| Differences from the draft model and the 1.1 artifacts | out/divergence_report.md, out/divergence.csv |
| Workbook row → xmi:id | out/model_trace.csv |
| The UCMIS item list | UCMIS review version 1.0 (index.rst, ucmis_table.xlsx) |
