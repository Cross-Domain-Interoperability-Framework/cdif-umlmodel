# CDIF UML model: interface specification for downstream generators

Dec 9, 2026 · Joachim Wackerow (Claude Doc: "CDIF UML model: interface specification for downstream generators")

## 1. Purpose and scope

A downstream generator reads one file, `out/cdif-model.xmi`, and nothing else from the toolkit: every fact it needs for JSON Schema, SHACL, Pydantic and documentation is in the XMI, found by the rules below. Three facts that the XMI first left implicit were settled by D82 (section 11), so a generator never has to guess.

- **Readers:** ucmism2t (QVTo and Acceleo on Eclipse UML2) and any other tool that turns the model into artifacts.
- **Normative:** the XMI is normative (D01, D27). The workbook and docs/ are its sources; a generator never reads them.
- **Stable:** element names, `xmi:id`s, the reserved packages and the information data types described here. A change to any of them is a decision on the Decision Sheet and a new minor version of this specification.
- **Not covered:** how a generator lays out its output files, beyond the entry-point names already fixed (D75 (1), D80 (5)); the layout of the JSON-LD `@context`, whose prefixes and namespaces come from PackageInformation (section 3).
- **Version:** this specification describes the model after D84 (9 Dec 2026), which settled the open points of the second independent review. It is final for ucmism2t.

## 2. Input file and UML items

The input is one UML 2.5 model in XMI 2.5.1, canonical form (D48), namespaces `http://www.omg.org/spec/XMI/20131001` and `http://www.omg.org/spec/UML/20131001`. Every UML attribute is a child element, never an XML attribute; a missing element has its UML default.

| Item | What a generator reads |
| --- | --- |
| `xmi:id` | Package XMI prefix + qualified name (`schema.Dataset.name`); unnamed parts add `.ownedEnd`, `.lowerValue`, `.upperValue`, `.defaultValue`, `.generalization`, `.ownedComment` (D42). Stable across versions; use it as the key for anything a generator keeps |
| `xmi:uuid` | XMI namespace IRI of the package + `#` + `xmi:id` |
| Names | Identifiers (letters and digits). Property names are local names of the RDF property; associations and dependencies are `<Source>_<role>_<Target>`; no other name has an underscore (D13, D41) |
| Multiplicity | `lowerValue` LiteralInteger (no value = 0), `upperValue` LiteralUnlimitedNatural (`*` unbounded); a missing element = 1 |
| Primitive types | `href` to `PrimitiveTypes.xmi#String`, `#Integer`, `#Boolean`; all others are PrimitiveTypes of the model (section 4) |

The model uses only the UCMIS items plus four extension items (D81): **Dependency** (named rdfType, coType, uses, hasMember; dependsOn until D93); **redefinedProperty**; **LiteralInteger and LiteralBoolean as defaultValue**; **defaultValue on a Class attribute** (`time:TimePosition.hasTRS`). There are no stereotypes, tagged values, operations, constraints, interfaces, association classes, multiple inheritance or `EnumerationLiteral.specification`; `generator/tools/check_uml.py` enforces this. A generator may reject anything else as malformed input.

## 3. Packages and information data types

The Model `CDIFModels` holds three packages, found by name: `CDIFUniverse` (one package per vocabulary plus the reserved packages), `CDIFProfiles` (one package per profile) and `CDIFComposites` (one package per composite profile, D93). Package order in the file is the order of the Namespaces, Profiles and Composites sheets; generators keep it.

| Package | Role |
| --- | --- |
| schema, dcterms, dcat, spdx, prov, xsd, skos, time, dqv, sf, geosparql, cdi, cdif | Vocabulary packages: a classifier sits in the package of its RDF vocabulary (D11). A vocabulary package is written when it owns an element or when a rule or a Type value uses its prefix (D72 GQ-03, D84 (4)): `dcat` holds only its PackageInformation, for `dcat:CatalogRecord` in ruleCORE09 and ruleCORE11 |
| unions | Reserved: union classes (section 4.4) |
| patterns | Reserved: pattern types and their regular expressions |
| common | Reserved: JSON-LD constructs: `Resource` (an IRI reference), `LanguageTaggedValue`, the PrimitiveTypes `Regex` and `RuleText` |
| cdifCore, cdifDiscovery, cdifDataDescription, cdifDataStructure, cdifCodelist, cdifConceptScheme, cdifManifest | Profile packages (section 7) |

UCMIS has no tagged values, so package-level facts are **information data types**: read-only DataTypes whose attributes are `isReadOnly = true` and carry their value as `defaultValue`. A generator reads them as name → value tables. An attribute without `defaultValue` has no value: an optional PackageInformation item (\[0..1\]) left empty, or a SelectionInformation entry that selects a class without properties. SelectionInformation attributes are typed by Universe classes but are plain attributes, not association ends. Information data types are never instantiated and never become schema types. `CDIFUniverse`, `CDIFProfiles` and `CDIFComposites` are containers and have no PackageInformation.

| Data type | Where | Attribute name | Value |
| --- | --- | --- | --- |
| PackageInformation | every vocabulary, reserved, profile and composite package, and CDIFModels (a composite's: title, majorVersion, minorVersion, language, xmiNamespacePrefix, xmiNamespaceUri and entryIri, D93) | title, subtitle, acronym, majorVersion, minorVersion, language, rdfNamespacePrefix, rdfNamespaceUri, xmiNamespacePrefix, xmiNamespaceUri, documentationUri, fieldLevelDocumentationUri; profiles add profileRoot, repeatableValueForm | the metadata item; profileRoot = space-separated `xmi:id`s of the root classes; repeatableValueForm = `array` or `single-or-array` |
| KeyInformation | vocabulary packages, common | the UML property name | the serialized key where it is not the name (`queryInput` → `query-input`; `value` → `@value`) |
| LiteralInformation | the enumeration's package | enumeration (lowerCamel) + literal (capitalised): `xsdDataTypeAnyURI` | the serialized literal value where it is not the name (D81 (3)) |
| PatternInformation | patterns; xsd | pattern name in lowerCamel: `httpUrl`; in xsd the type name: `date`, `dateTime`, `gYear`, `gYearMonth`, `language`, `anyURI` | the regular expression (type `common:Regex`); in xsd the lexical space of the type (D83 (1)) |
| RuleInformation | the package owning the rule | `rule<ID>`, `rec<CODE><Class><Prop>`, `range<Class><Prop>`, `rule<CODE>Conformance` | the rule text (type `common:RuleText`, section 7.4) |
| SelectionInformation | profile packages | prefix + class: `schemaDataset` | the selected property CURIEs, space-separated; the attribute is typed by the selected class (section 7.1) |
| PropertyInformation | every package with a class property from another vocabulary | class (lowerCamel) + property (capitalised): `catalogRecordDescription` | the property's CURIE (`schema:description`; D82 (1)) |

The RDF namespace of a vocabulary package is `rdfNamespacePrefix` / `rdfNamespaceUri`; together they give every CURIE in this specification its IRI.

## 4. Classifiers

Every classifier kind is recognized from its metaclass and its package, not from a name pattern; the one exception is the catalogue class, recognized by the name `<Prefix>Properties` (D72 GQ-17). The rows are tried in order; the first that matches decides (a union is not a value class, a value class is not an ordinary class).

| Classifier | Recognized by | Instances |
| --- | --- | --- |
| Union | Class in package `unions`, or a profile union (section 7.2) | transparent: the chosen alternative itself |
| Reference | `common:Resource` | an IRI reference `{"@id": IRI}`; no node, no `@type`, no properties (D55) |
| Catalogue class | abstract Class named `<Prefix>Properties` (`SchemaProperties`) | none; carries each property's widest type and documentation (D15, D63) |
| Abstract class | `isAbstract = true` | none of its own; no property is typed by an abstract class (D16, D53) |
| Value class | Class whose hierarchy has no `id` attribute: `cdif:Identifier`, `cdif:DescriptorValueEntry` | blank nodes, never `@id` (D81 (6)) |
| Ordinary class | any other Class in a vocabulary package | JSON-LD node objects |
| Language-tagged string | `common:LanguageTaggedValue` | an `rdf:langString` literal, `{"@value": …, "@language": …}` (D25, D60 (2)); not a structured value |
| DataType | any other DataType outside the information data types: `cdi:Statistic` | structured values (blank nodes), no `@id`, no `@type` |
| Enumeration | Enumeration | one literal value |
| PrimitiveType | PrimitiveType, or `href` to String, Integer, Boolean | a JSON scalar or a typed literal |

### 4.1 Inheritance

Each classifier has at most one Generalization (D17). Generators flatten: a class's schema or shape contains its own and all inherited properties, never `allOf` to the parent (D16). A property with `redefinedProperty` replaces the inherited property of that name in the subclass; it is narrower (multiplicity, type), never wider (D72 GQ-24).

### 4.2 `@type`

An instance of a concrete class carries in `@type` the class's **Type values**:

1. If the class is the client of one or more `<Class>_rdfType_<Supplier>` Dependencies, the CURIEs of the suppliers (context classes: `cdif:Contributor` → `schema:Role`; D40, D44).
2. Otherwise, if the class is a value class (no `id` in its hierarchy), none: it is untyped, like a DataType (D82 (2); `cdif:DescriptorValueEntry`). Check C05 ensures that no value class is typed by its own name, so this rule cannot misread one.
3. Otherwise the class's own CURIE: its package's `rdfNamespacePrefix` + `:` + the class name.
4. DataTypes, unions and `common:Resource` have no Type values.

`@type` must contain the Type values; further types are allowed (D72 GQ-14) and are constrained only by co-types (section 6).

**Array form (D97).** In JSON the `@type` of a node is always an array of strings, also when it holds one type, so that an extension can add types (CDIF Core Implementation Guide, "JSON-LD @type"; issue cdif-umlmodel#5): `"@type": ["schema:Dataset"]`, never `"@type": "schema:Dataset"`. JSON Schema: `type: array` with string items that `contains` each Type value; Pydantic: a list of strings. The `@type` of a value object (a typed literal, 4.6) is a single string, as JSON-LD requires. RDF does not see the difference, so SHACL is unchanged. A condition on `@type` (a co-type's `if`, a rule's `@type contains X`) may accept both forms: the node's own `@type` check already rejects a string.

**SHACL targets** (D30, D33, D40). A class whose Type values are its own CURIE gets a node shape with `sh:targetClass` of that CURIE. A class with `_rdfType_` dependencies (a context class: `cdif:CatalogRecord` is a `schema:Dataset`, `cdif:Contributor` a `schema:Role`), an abstract class and a value class get a shape **without** target, reached through `sh:node` from the property shapes that lead to them. An abstract class gets no shape and no rule of its own: its properties and rules are copied into its subclasses (D16, D72 GQ-15, D84 (7)); no end is typed by it and it never appears as `@type`.

**Exclusion of context nodes (D59 (1)).** Leaving the context class untargeted is not enough: a catalog record is typed `schema:Dataset`, so `sh:targetClass schema:Dataset` reaches it as well, together with every rule whose appliesTo is `schema:Dataset`. The shape of a class whose Type value is also the Type value of a context class therefore applies its constraints only to nodes that are not such context nodes: `sh:or ( [ sh:property [ sh:path schema:additionalType ; sh:hasValue dcat:CatalogRecord ] ] [ sh:node` the class's constraints `] )`. The distinguishing condition is the context class's restrict-values rule on `schema:additionalType` (ruleCORE11), or its consistency rule `(inverse of P) present`, which gives `[ sh:property [ sh:path [ sh:inversePath P ] ; sh:minCount 1 ] ]` (ruleMF14: a `cdif:DatasetPart` is the value of a `schema:hasPart`, D89). Every condition of every context class that shares the Type value is an alternative of the `sh:or`, in every profile, whether or not the profile selects the context class: Core does not select `cdif:DatasetPart`, yet skips package parts, as 2.0 does. A rule written with SPARQL gets one `FILTER NOT EXISTS` per condition. JSON Schema needs no exclusion: the root is the Dataset, the record is reached through `schema:subjectOf` and a part through `schema:hasPart`.

**Recursive properties (D89).** A property whose value classes can reach the property's own class again through embedded values (a cycle: `schema:hasPart` on the part types; `skos:broader` on `skos:Concept`) checks in SHACL only the type of each value (`sh:class` of the value class's Type value), not its shape through `sh:node`: each value is validated by its own target shape instead. A context class reached through such a property (`cdif:DatasetPart`) gets a target shape of its own in the profiles that select it, with the SPARQL target of the nodes reached through the properties typed by it. Nested `sh:node` through a cycle grows with the depth of the data; pyshacl stops at a depth of 15 by default, which three levels of package parts exceed. A property whose value class is such a context class with a `-target` shape of its own (`schema:Dataset` `schema:hasPart` to `cdif:DatasetPart`) likewise checks only the value's type (D90): checking the shape as well reported each failing part twice, on the part and on its holder. The `dcat` prefix and IRI come from the `dcat` package's PackageInformation (section 3).

A supplier of `rdfType` that has no properties (`schema:Role`, `schema:EntryPoint`) is a **type anchor**: it provides the IRI only and needs no schema or shape of its own unless a property is typed by it.

### 4.3 `@id`

The attribute `id : xsd:anyURI` gives Identity (D38, D76 (6)). Look it up in the class and its ancestors, nearest first:

| Found | Identity | JSON-LD |
| --- | --- | --- |
| `id` \[1..1\] | required | `@id` required, an IRI: JSON Schema `pattern: "^(?!_:)"`, since a `_:` blank-node label would pass `type: string` but fail SHACL `sh:nodeKind sh:IRI` |
| `id` \[0..1\] | optional | `@id` allowed |
| no `id` in the hierarchy | forbidden | `@id` not allowed (a blank node) |

A subclass that changes Identity redefines `id`. The `id` attribute is written as `@id`, never as a property.

### 4.4 Unions

A union class has one \[0..1\] property per alternative; exactly one alternative is present in a value (U1). The property names are generated (U5) and carry no meaning: generators use the property **types**. A union has no Generalization in the Universe (U4) and no `@type` or wrapper in instances (U3). An alternative typed by another union is flattened (U7); a class alternative carries its own embedding (section 5.4). After flattening, the inline class alternatives of a value-typing union differ in `@type` (U8). A reference `{"@id"}` carries no type, so an IRI satisfies every reference-capable alternative at once (9 unions have two or more, such as `unions:Agent`): unions are therefore always JSON Schema `anyOf` and SHACL `sh:or`, never `oneOf` or `sh:xone`; U1 (one alternative per value) is a modelling statement, not a validation rule.

### 4.5 Enumerations

The allowed values are the literal names, except where the package's `LiteralInformation` has an attribute named enumeration (lowerCamel) + literal (capitalised): then that attribute's default value is the serialized value (`cdif:XsdDataType.anyURI` → `xsd:anyURI`). There are 5 enumerations with 58 literals; 35 values come from LiteralInformation. Values are strings in JSON and plain `xsd:string` literals in RDF, also where they look like CURIEs (`xsd:anyURI`): SHACL `sh:in` lists string literals, not IRIs.

### 4.6 Primitive and pattern types

| Type | General | JSON | SHACL |
| --- | --- | --- | --- |
| String, Integer, Boolean (`href`) | – | string, integer, boolean | `xsd:string`, `xsd:integer`, `xsd:boolean` |
| `xsd.anyURI`, `date`, `dateTime`, `gYear`, `gYearMonth`, `language` | String | string + `pattern` of the xsd lexical space (no `format`: `date-time` requires a time zone, gYear and gYearMonth have none) | `sh:or ( [ sh:datatype xsd:X ] [ sh:datatype xsd:string ; sh:pattern … ] )` (D46 R2) |
| `xsd.decimal` | none | number | `sh:or ( [ sh:datatype xsd:decimal ] [ sh:datatype xsd:integer ] [ sh:datatype xsd:double ] )`: JSON numbers become xsd:integer or xsd:double in RDF |
| `geosparql.wktLiteral` | none | `{"@type": "geosparql:wktLiteral", "@value": …}` | `geosparql:wktLiteral` |
| `patterns.HttpUrl`, `Email`, `HexBinary`, `Iso8601Interval` | String or `xsd.anyURI` | the base type + `pattern` | the base type's SHACL form + `sh:pattern`: for String `sh:datatype xsd:string`, for `xsd.anyURI` the D46 R2 form `sh:or ( [ sh:datatype xsd:anyURI ] [ sh:datatype xsd:string ] )`, so the plain string `"https://example.org"` passes |
| `common.Regex`, `common.RuleText` | String | only in information data types | – |

A pattern type's regular expression is the PatternInformation attribute named by its lowerCamel name. Instances write xsd values as plain JSON strings, without `@type` coercion in the `@context` (D46 R2), so in RDF they are `xsd:string` literals; SHACL therefore accepts either the typed literal or a string in the lexical form. The lexical pattern of each such xsd type is the attribute of the same name in `xsd.PatternInformation` (D83 (1)).

`common:Resource` is the generic IRI reference: a value typed by it is `{"@id": IRI}` (SHACL `sh:nodeKind sh:IRI`).

`common:LanguageTaggedValue` is a language-tagged string: JSON `{"@value": string, "@language": language}`, SHACL `sh:datatype rdf:langString`, never `sh:node`. Where a property allows both a plain and a tagged string (`unions:LangStringOrString`), SHACL is `sh:or ( [ sh:datatype xsd:string ] [ sh:datatype rdf:langString ] )`.

## 5. Properties

A class's properties are its `ownedAttribute`s plus those of its ancestors (section 4.1), in file order, which is the workbook row order (D48 (5)). A property typed by a class or a union is the navigable end of an Association; its other end is the association's unnamed `ownedEnd`, which no generator serializes. A property typed by a primitive, a pattern type, an enumeration or a DataType is a plain attribute (D47).

### 5.1 The JSON key and the property IRI

The key in an instance is the property's CURIE: vocabulary prefix + `:` + serialized key.

- **Serialized key:** the property name, unless the vocabulary package's `KeyInformation` has an attribute of that name; then its default value (`queryInput` → `query-input`, `value` → `@value`). A key that starts with `@` is a JSON-LD keyword and is written without prefix (`@value`, `@language`).
- **Vocabulary:** if the package's `PropertyInformation` has an attribute named class (lowerCamel) + property (capitalised), its default value is the property's CURIE (`cdif.PropertyInformation.catalogRecordDescription` = `schema:description`); otherwise the property is in the class's own vocabulary (D82 (1)). All 132 class properties from another vocabulary are listed, so a generator never infers a vocabulary; the `_uses_` dependencies are for EA and documentation. `check_uml.py` checks that every class property has its vocabulary stated.

### 5.2 Cardinality and arrays

| Multiplicity | JSON Schema | SHACL |
| --- | --- | --- |
| lower ≥ 1 | in `required`; `minItems` = lower when upper > 1 | `sh:minCount` |
| upper = 1 | a single value | `sh:maxCount 1` |
| upper > 1 or `*` | array (`maxItems` when bounded), or single-or-array where the profile's `repeatableValueForm` is `single-or-array` (D66) | `sh:maxCount` when bounded |
| \[0..0\] (profile unions only) | the alternative is not allowed | the alternative is left out of `sh:or` |

The Universe has no `repeatableValueForm`; artifacts generated for the Universe use `array`. A repeatable property that is not ordered rejects duplicate values: JSON Schema `uniqueItems: true` (D83 (4)); RDF has no duplicate triples, so SHACL needs nothing; an ordered list may repeat values. Recommended properties are rules with severity warning (section 7.4), not multiplicities.

### 5.3 Ordered values

`isOrdered = true` means the order of the values matters when it is known: the values are written as an RDF list, `{"@list": […]}` (D35), or, where the order is unknown (a harvested record), as a plain array (D85 (B), 16 Dec 2026). Either form holds at least one value, even when the property is optional, and the upper bound applies to the members; a single value outside an array or list is not allowed (`repeatableValueForm` does not apply, D66). JSON Schema: `anyOf` of the `{"@list"}` object (`additionalProperties: false`, `minItems` max(lower, 1)) and the array (the same bounds, `uniqueItems`, D83 (4)). SHACL has two property shapes: the plain path, with `sh:minCount 1` when the property is required, the upper bound, and `sh:or` of a non-empty list head (`sh:property [ sh:path rdf:first ; sh:minCount 1 ]`) and the value constraints (a plain value), with `sh:not [ sh:hasValue rdf:nil ]` (an empty `@list`); and the member path `( P [ sh:zeroOrMorePath rdf:rest ] rdf:first )` with the value constraints and the upper bound. A rule path step through an ordered property reaches the members of either form (SHACL `sh:alternativePath ( ( P [ sh:zeroOrMorePath rdf:rest ] rdf:first ) P )`). Three properties are ordered: `schema:Dataset` and `skos:ConceptScheme` `schema:creator`, `cdi:DescriptorValueDomain` `cdif:takesValuesFrom`.

### 5.4 Embedding or reference

The `aggregation` of the navigable end says how a related node is written (D19, D47):

| aggregation | Instance | JSON Schema | SHACL |
| --- | --- | --- | --- |
| composite | the node inline | `$ref` to the class schema | `sh:node` of the class shape |
| shared | inline, or `{"@id": …}` | `anyOf` of `$ref` and an `{"@id"}` object | `sh:or ( [ sh:node` class shape `] [ sh:nodeKind sh:IRI ] )` |
| none | `{"@id": …}` only | an `{"@id"}` object | `sh:nodeKind sh:IRI` only, no `sh:class`: the referenced node is often not in the data graph (D21) |

A union-typed property is always composite; the embedding is on each class alternative of the union (D47 (3)). Every end typed by a value class is composite.

### 5.5 Default values

`defaultValue` (LiteralString, LiteralInteger or LiteralBoolean, matching the type) on a class or DataType attribute is the value assumed when an optional property is absent (`cdi:Statistic.isWeighted`). It becomes JSON Schema `default` and a Pydantic field default; it never makes a value required or forbidden. On a required property it is the value to write when the producer has no other (`time:TimePosition.hasTRS`, \[1..1\]: `http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime`). On a property typed by `common:Resource` the LiteralString holds the IRI, and the value is the reference `{"@id": IRI}`: JSON Schema `default: {"@id": IRI}`. Defaults in information data types are their values (section 3), not defaults.

### 5.6 Strings

Every value of `String` or of a string-based xsd or pattern type is non-empty: JSON Schema `minLength: 1`, SHACL `sh:minLength 1`, Pydantic `min_length=1` (D83 (3)). There are no maximum lengths. This is a model-wide convention, not stated per property.

### 5.7 Catalogue members

A member of a catalogue class `<Prefix>Properties` holds the widest type and the largest maximum any class gives the property, and its documentation. A class property only narrows it (D63). Generators validate against the class property; they may use the catalogue member for a shared property definition (a `$defs` entry, a property shape) and for documentation.

## 6. Dependencies

The Dependencies (76 at D93) are recognized by the middle part of their name; client and supplier are given by `xmi:idref`.

| Name | Client → supplier | Meaning for generators |
| --- | --- | --- |
| `<Class>_rdfType_<Supplier>` | class → class | The supplier's CURIE is a Type value of the client (section 4.2). The supplier is often a type anchor |
| `<Class>_coType_<Supplier>` | class → class | An instance of the client may also be typed with the supplier's Type values; if it is, it must satisfy both classes (D18, D58). JSON Schema: `if` `@type` contains the supplier's type `then` the supplier's schema; SHACL: both shapes apply to a node with both types |
| `<Class>_uses_<Prefix>Properties` | class → catalogue class | The class has properties of that vocabulary (section 5.1); no validation effect |
| `<Composite>_hasMember_<Profile>` | composite package → profile package | The supplier is a member of the composite; a record of the composite must satisfy every member (D93, section 7.3). Profiles have no dependencies: each stands alone |

The supplier part of a name gets its prefix when it lies in another package (`DataDownload_coType_CdiStructuredDataSet`). Four co-types exist: `schema:DataDownload` with `cdi:StructuredDataSet`, `cdi:TabularTextDataSet` and `schema:Collection`; `cdi:InstanceVariable` with `cdif:VariableMeasured`.

## 7. Profiles

A profile package holds only what that profile itself sets (D75). Generating a profile's artifacts takes three inputs from the XMI: its selection, its profile classes and profile unions, and its rules. A profile stands alone (D93): it never takes content from another profile.

### 7.1 Selection

`SelectionInformation` has one attribute per selected class, named prefix + class (`schemaDataset`), typed by the Universe class. Its default value lists the selected properties, space-separated, each as vocabulary prefix + `:` + **UML property name** (`schema:queryInput`); a generator matches an entry to the property by name and then writes the serialized key of section 5.1 (`schema:query-input`). A missing default value selects the class without properties. The selection already includes the subclass expansion (D72 GQ-29): a generator does not expand it again. A selected property takes its type, multiplicity and embedding from the Universe class unless a profile class narrows it (7.2). A Universe property that is not listed is not part of the profile; exclusion is a rule `P requirement forbidden` (D75 (4)). Profile artifacts are open: they validate what the profile selects and let other properties pass; so are the entry points. Properties no profile selects are listed for review by the unselected-properties report (7.3, D82 (3), D88).

### 7.2 Profile classes and profile unions

Where a profile narrows a property, its package has a Class with the Universe class's name that specializes the Universe class and owns only the narrowed properties, each with `redefinedProperty` to the Universe property. Where a profile allows fewer alternatives of a union, its package has a profile union of the same name that specializes the Universe union and redefines each dropped alternative with \[0..0\]; the narrowed property is typed by it. In the profile's artifacts the narrowed property replaces the Universe property; the profile class's own name never appears in instances (its Type values are the Universe class's). A narrowed property takes its JSON key and IRI from the Universe property it redefines (follow `redefinedProperty`; profile packages have no KeyInformation or PropertyInformation), its Definition from that Universe property, and the profile's text in its own comment as a Property note. There are 12 profile classes and 3 profile unions.

### 7.3 Composition and entry points

Each profile stands alone (D93, as in 2.0): its artifact contains only its own package's content and checks only what the profile selects. Composition belongs to the **composite profiles**: a composite package's `<Composite>_hasMember_<Profile>` Dependencies name its members, and a record of the composite must satisfy every member, as a conjunction (D57). Each profile and each composite has an **entry point** (D75 (1), D80 (5)); a profile's composes the profile alone, a composite's its members:

| Target | Profile artifact | Entry point |
| --- | --- | --- |
| JSON Schema | `<profile>.schema.json` | `<profile>.entry.schema.json`: `allOf` of `$ref` to the profile's schema, or to each member's schema for a composite |
| SHACL | shapes graph `<conformsTo>/shapes` | `<conformsTo>/shapes/entry` (a composite: `<entryIri>/shapes/entry`): an `owl:Ontology` with `owl:imports` of each shapes graph |
| JSON Schema report | | `<profile>.unselected.schema.json`: the unselected-properties report (D88), not a validity test |

Every CDIF schema is open world, entry points included (D88, amending D82 (3) and D84 (2)): a property that no profile selects does not make a record invalid. It is **listed for review** instead, so that a human can tell a typo (`schema:nmae`) from an intended extension. For each class a record can reach from `profileRoot`, the properties no profile selects are those outside the union of the selections of **all** profiles (with the subclass expansion and the properties of co-types), so a record that declares any combination of profiles (Discovery and Data Description, D57 (1)) gets no report for properties some profile selects. A class reached but selected by no profile allows its Universe properties. **Reach** follows the Universe types of the allowed properties, reference ends included, without subclass expansion (D16) and ignoring profile unions, since the check is about keys. It is key closure only: types, multiplicities and rules of a class are checked by the profile artifacts that select it. JSON Schema has no warnings, so the report is a separate schema, `<profile>.unselected.schema.json`: one closed `$defs` entry per reached class (`additionalProperties: false`, keys plus `@id`, `@type`, `@context` where they apply), each property value an `anyOf` of the reached classes' closed entries, an `{"@id"}` object, scalars and typed literals, alone, in an array or in `{"@list"}`; its root is the root class's closed entry (`anyOf` for several). Each validation error against it names an unselected property; validity is decided by `<profile>.entry.schema.json`. SHACL: the entry graph holds one `sh:closed` shape per Type value with `sh:ignoredProperties ( rdf:type )`, targeted by `sh:targetClass`, with `sh:severity sh:Info` and a message asking for review; the property shapes that lead to nested closed shapes carry `sh:severity sh:Info` too. A Type value shared by several reached classes (`cdif:CatalogRecord`, `cdif:DatasetPart` and `schema:Dataset`; a co-type client and its supplier) is closed over the union of their properties, so that every unselected property gets a result of its own. Untyped value classes and DataTypes (`cdi:Statistic`) are closed by `sh:node` (`sh:or` for several) where a property reaches only them; for an ordered property the node constraint is on the member path (5.3). A SHACL validator is run with Info results allowed (pyshacl `allow_infos`): they are the report, and a record with only Info results conforms. Pydantic: one `CdifUnselectedWarning` per unselected property, not an error. **Undeclared profile content (D91).** Both reports also list, for a class that the entry point's own profiles (the profile and its dependencies) select, each property that another CDIF profile selects but none of the entry point's profiles does: `schema:variableMeasured` in a Core record, selected by Data Description and Discovery. JSON Schema: the key's value in the closed `$defs` entry is `{"not": {}}` with a `description` that names the selecting profiles, so the error names the key; nothing below it is checked. SHACL: `sh:property [ sh:path P ; sh:maxCount 0 ; sh:severity sh:Info ; sh:message` naming the profiles `]` in the closed shape. Pydantic: one `CdifUndeclaredWarning` per such property, naming the profiles. A class that only undeclared content reaches is reported at its parent's key. The list is relative to one entry point: for a record that declares several profiles outside one chain (Discovery and Data Description, D57 (1)), a key is undeclared only if every declared entry point lists it. Since D93 a profile need not select every property the Universe requires of a class it selects (check C20 retired): such a property, selected by another profile, is listed as undeclared content in the profile's own report and is checked by the composites that include the profile requiring it. The SHACL entry point also checks that a record has **at most one root node** (D83 (8), D84 (5)): a root is a node of a `profileRoot` Type value that is not the object of any triple other than the back-links the model requires (`schema:about` of the catalog record, `skos:inScheme`, `skos:topConceptOf`); a SPARQL constraint reports every root when there are two or more. At least one root is enforced by the JSON Schema root and by each profile's conformance rule. A second node with the same `@id` cannot be seen after JSON-LD processing (the nodes merge); Pydantic checks it on the JSON document. `out/entrypoints/` holds a reference set generated from the workbook.

**Composite profiles (D92, D93).** The workbook's Composites sheet lists composite profiles, as in 2.0's composite profile folder: each the conjunction of its member profiles (two or more), whose record declares every member's `conformsTo`. Check C11 verifies that the members' rows on a shared class and property intersect (D57). In the XMI a composite is a package in `CDIFComposites` with a PackageInformation (`entryIri` gives the base of its SHACL entry graph) and one `<Composite>_hasMember_<Profile>` Dependency per member. Its entry files are those of a profile, with the members' profile schemas in `allOf`, their shape graphs in `owl:imports`, the members' roots (`profileRoot` of each member, in member order), and the review report relative to the members (D88, D91); `composites.json` lists them (title, version, entryIri, members, roots, conformsTo IRIs, file names). The toolkit's reference set (`out/entrypoints/`) holds them.

`<conformsTo>` is the profile's conformance IRI (`https://w3id.org/cdif/data_structure/1.1`), stated as a `has value <IRI>` condition (an IRI, not a string; review 2 F05) on `schema:subjectOf/dcterms:conformsTo` in the profile's conformance rule (the `rule<CODE>Conformance` rule, or a rule of the profile's own that states it, D78 (5)); the w3id IRIs await confirmation by the CDIF authors. `profileRoot` in PackageInformation names the classes a record of the profile starts from (JSON Schema root; SHACL targets).

### 7.4 Rules

Each attribute of a `RuleInformation` (90 in all) is one rule. Its default value is one line of `key=value` fields separated by `; `, in the fixed order profile, appliesTo, kind, severity, if, then, properties; an empty field is left out; a value containing `;`, `=` or `"` is in double quotes with `\"` for a quote (D72 GQ-07).

| Field | Meaning |
| --- | --- |
| profile | the owning profile; absent for Universe rules (range rules), which apply in every artifact that contains their class |
| appliesTo | the UML class whose instances are checked (not an RDF type; see below) |
| kind | informative: conditional, at-least-one-of, exactly-one-of, mutually-exclusive, restrict-values, consistency; the meaning comes from if, then and properties. One kind has an effect of its own: scope (D90), see below |
| severity | violation or warning |
| if, then | condition and effect in the rule grammar (D22) |
| properties | the CURIEs of a group rule (the `-of` and mutually-exclusive kinds) |

The grammar is specified in the docstring of `generator/rule_grammar.py`, whose parser is the reference implementation; a generator in another language ports it. D83 added three predicates:

| Predicate | SHACL | JSON Schema | Pydantic |
| --- | --- | --- | --- |
| `PATH less than PATH` | `sh:lessThan` for a direct property, SPARQL for a longer path | cannot compare values: a note in the description | validator |
| `PATH at most PATH` | `sh:lessThanOrEquals`, or SPARQL | a note | validator |
| `is an IRI in namespace <IRI>` | `sh:nodeKind sh:IRI` + `sh:pattern` on the namespace | `pattern` on `@id` | validator |

**Placement and semantics** (D84 (3)):

- `appliesTo` is the UML class. The rule goes into that class's JSON Schema `$defs` entry and SHACL shape and is copied into every subclass's (D16 copy-down): an abstract class's rules land in its concrete subclasses; a context or value class's shape is reached by `sh:node` (4.2), so its rules fire where its nodes occur. Nine rules apply to such classes (`cdif:Identifier`, `cdif:VariableMeasured`, `cdif:CatalogRecord`, abstract `cdi:DataStructure`).
- Each path step is resolved against the model like a property (section 5.1). A step through an ordered property reaches the list members (`@list` items; SHACL `P/rdf:rest*/rdf:first`, 5.3).
- `every value of P where (C)` without a value predicate asserts C for every value; with a value predicate, the where clause filters and the predicate is asserted.
- At-least-one-of is JSON Schema `anyOf` of `required` (SHACL `sh:or`), exactly-one-of `oneOf` (`sh:xone`), mutually-exclusive `not` of both (`sh:not`); restrict-values and consistency are their `then`.
- `profiles A and B composed` is evaluated when an entry point is generated: true if its composition contains both.
- A rule of kind **scope** (D90) is not a constraint: its `then` says which nodes belong to `appliesTo`. SHACL narrows the class's target to them: a SPARQL target gets a `FILTER` (or `FILTER NOT EXISTS` for a `not`) per conjunct; a `sh:targetClass` shape gets `sh:or ( [ sh:not` the scope `] [` the body `] )`. Every shape and rule targeted at the class's nodes is narrowed, including its `-target` shape (4.2). JSON Schema and Pydantic emit nothing for it but a note. One scope rule exists, R-MF-15: a `cdif:DatasetPart` is not a file inside a download bundle, that is not below a distribution or a `schema:DataDownload` through `schema:hasPart` at any depth (as 2.0).
- D90 added a path step and a condition: `( one or more of PATH )`, the transitive closure (SHACL `sh:oneOrMorePath`, SPARQL `(PATH)+`), and `PATH has type X`, true when some value of the path is typed X (SHACL `sh:qualifiedValueShape [ sh:class X ] ; sh:qualifiedMinCount 1`, SPARQL `?this PATH ?v . ?v a X`). Both are graph-only, like inverse paths.
- Constructs JSON Schema cannot express (inverse paths, `one or more of`, `has type` on a path, `this`, equals, disjoint, unique per language, is a value of, the `@type` of a reference, comparisons) appear in the JSON Schema description as a note.

**Pydantic** (D84 (8), amending D22 (3) and D39) gets every rule it can evaluate on the JSON document: violations as validation errors, warnings as Python warnings, comparisons and namespace checks as validators. Graph-only constructs (inverse paths, is a value of across nodes) are listed in its documentation.

Every rule's `ownedComment` Definition is its message text (D83 (7)): SHACL `sh:message`, the Pydantic error text, and a note in the JSON Schema description. The generator refuses a rule without a description. Severity warning has no JSON Schema form: it goes to SHACL `sh:Warning` and Pydantic warnings, and to a note in the JSON Schema description.

## 8. Documentation

Every element that needs text has one `ownedComment` (1,545 in all), annotating that element. Its body is reStructuredText, checked with docutils, with these sections in this order, each present only when it has text (D26, D79):

| Section | Content | Target |
| --- | --- | --- |
| Definition | CDIF's definition | JSON Schema `description`, SHACL `sh:description`, docstring |
| Source definition | the definition from the pinned source release, with release and IRI in brackets | the same, after the Definition |
| Examples | instance snippets | documentation; may become JSON Schema `examples` where they parse |
| Explanatory notes | usage notes | documentation |
| Property notes | in SelectionInformation attributes and profile classes only: a definition list of property name → the profile's note | the profile's field-level documentation |

Section titles are underlined with `=`. A generator that needs plain text strips the rST markup; it never edits the text. Comments on information data types and their attributes describe the metadata and are not copied into schemas, with two exceptions: the Definition of a RuleInformation attribute is the rule's message (7.4), and the Property notes of a SelectionInformation attribute go into the profile's field-level documentation.

## 9. Mapping per target

One row per model construct; the sections above give the rules, this table the target forms. Pydantic follows JSON Schema where nothing else is said.

| Model construct | JSON Schema (2020-12) | SHACL | Pydantic |
| --- | --- | --- | --- |
| Concrete class | `$defs` entry, `type: object`, all inherited properties copied in | `sh:NodeShape`; `sh:targetClass` only when its Type value is its own CURIE, otherwise reached by `sh:node` (4.2) | `BaseModel`, fields with alias = CURIE |
| Abstract class | no entry of its own; its properties and rules are copied into the subclasses (4.1) | no shape of its own; properties and rules copied into the subclass shapes (D84 (7)) | base class |
| Type values | `@type` an array of strings that contains each value (4.2, D97) | `sh:property [ sh:path rdf:type ; sh:hasValue` Type value `]`; `sh:targetClass` only where 4.2 allows | `type_` field, alias `@type` |
| Identity | `@id` required / allowed / not allowed | `sh:nodeKind` `sh:IRI` / `sh:BlankNodeOrIRI` / `sh:BlankNode` | `id: str` / `Optional[str]` / no field |
| Co-type | `if` / `then` on `@type` | both shapes apply | combined model |
| DataType | `type: object`, no `@type`, no `@id` | `sh:node` | `BaseModel` |
| LanguageTaggedValue | `{"@value", "@language"}` object | `sh:datatype rdf:langString` | `LangString` model |
| Union | `anyOf` of the flattened alternatives | `sh:or`, never `sh:xone` (4.4) | `Union[…]` |
| Enumeration | `enum` of the serialized values | `sh:in` | `Literal[…]` or `Enum` |
| Pattern type | `pattern` | `sh:pattern` | `constr(pattern=…)` |
| Multiplicity | `required`, `minItems`, `maxItems`, array or single | `sh:minCount`, `sh:maxCount` | `Optional`, `list` with lengths |
| isOrdered | `{"@list": […]}` required | list head on the plain path, members on `( P [ sh:zeroOrMorePath rdf:rest ] rdf:first )` (5.3) | `list` |
| aggregation | `$ref` / `{"@id"}` / `anyOf` of both | `sh:node` / `sh:nodeKind sh:IRI` / `sh:or` of both (D21) | model / `IdRef` / union |
| defaultValue | `default` | – | field default |
| Rule | `if`/`then`, `anyOf`, `oneOf`, `not`; warnings, comparisons and graph-only constructs as a note | `sh:or`, `sh:xone`, `sh:not`, `sh:lessThan(OrEquals)`, SPARQL; `sh:severity`; `sh:message` from the rule's comment | `model_validator`; warnings as Python warnings (D84 (8)) |
| Comment | `description` | `sh:description` | docstring |
| Profile | `<profile>.schema.json` + entry point | shapes graph + entry ontology | one module per profile |

## 10. Conformance of a generator

A downstream generator conforms when its artifacts express the model by the rules above and nothing else. The tests below make that checkable; the published 1.1 JSON Schemas and SHACL serve as a test oracle, not as a source.

1. **Input check.** The generator rejects an XMI with items outside section 2 and reports elements it did not map.
2. **Coverage.** Every concrete class, every selected class and property of each profile, every rule and every enumeration value appears in the artifacts; every artifact element traces back to an `xmi:id`, except the elements a generator adds by rule: the closed entries and shapes, the singleRoot constraint, the `idRef` and `typedLiteral` helpers and the D59 exclusion, which trace to their decision (D82 (3) and D88, D83 (8), D59 (1)).
3. **Well-formed output.** Each JSON Schema validates against the 2020-12 meta-schema; each shapes graph parses and is valid SHACL; Pydantic modules import.
4. **Against 1.1.** Every difference between the generated artifacts and the 1.1 artifacts is listed in `out/divergence.csv` (1,133 entries, each with its decision refs). A difference not listed there is a generator error or a missing decision.
5. **Entry points.** For each composite, an instance that satisfies one member but violates another is rejected by the composite's entry point, and a combined record with properties of all its members is accepted (D84 (2), D93); an unknown property, at the root or nested, is rejected; a record with two root nodes is rejected; the empty record `{}` is rejected by every entry point.
6. **Instances.** The Examples sections that are complete records validate against the entry point of their profile; the counter-examples of the rules (as in ruleDS02) are rejected.
7. **Agreement.** JSON Schema and SHACL accept and reject the same test instances, except for warnings, which JSON Schema cannot express.

The tests run against a fixed model release: the `majorVersion` and `minorVersion` in `CDIFModels.PackageInformation` and the date of this specification.

## 11. Decisions behind this specification (D82)

Writing this specification showed three facts the XMI left implicit. D82 (decided 9 Dec 2026) settled them; the w3id IRIs of the artifacts (D80 (5)) remain with the CDIF authors.

### 11.1 Decided (D82)

| Point | Decision | Where in this specification |
| --- | --- | --- |
| The vocabulary of a property: the `_uses_` rule left 13 properties ambiguous (9 of the 132 foreign properties and 4 own-vocabulary ones, such as `schema:Dataset.name`) and resolved 9 wrongly (`cdif:CatalogRecord.description` is `schema:description`) | PropertyInformation lists the CURIE of every class property from another vocabulary (132 attributes); `check_uml.py` checks that every class property has its vocabulary stated | 3, 5.1 |
| Instances without `@type` (`cdif:DescriptorValueEntry`) | rule by structure: a value class without an `_rdfType_` dependency is untyped; C05 forbids a value class typed by its own name | 4.2 |
| Content a profile does not select: closed 1.1 schemas cannot be combined by `allOf` | open profile artifacts and entry points; properties no profile selects are listed for review (D88); unselected classes reached by a record allow their Universe properties | 7.1, 7.3 |

### 11.2 Decided (D83)

A review of the validation options against the model (9 Dec 2026) found one fact a generator needs that the XMI did not carry and seven validation options the model did not use. D83 (decided 9 Dec 2026) settled them:

| Point | Decision | Where |
| --- | --- | --- |
| (1) xsd lexical patterns (D46 R2) | `xsd.PatternInformation`, one attribute per type | 3, 4.6 |
| (2) comparing two properties | predicates `less than`, `at most`; rules only where a source states them: `schema:minValue` at most `schema:maxValue` (R-DISC-12), `cdif:minimumLength` at most `cdif:maximumLength` (R-DD-12) | 7.4 |
| (3) empty strings | non-empty by convention | 5.6 |
| (4) duplicate values | `uniqueItems` for unordered repeatable properties; duplicate `@id` checked by Pydantic | 5.2, 7.3 |
| (5) external code lists | predicate `is an IRI in namespace`; no rule yet, since no IG names an IRI code list | 7.4 |
| (6) numeric bounds | range rules where a source supports them: decimal positions, minimum and maximum length, fixed column width at least 0 | 7.4 |
| (7) error messages | every rule's Definition is its message; generated rules get specific texts | 7.4 |
| (8) one root node | SPARQL constraint in the SHACL entry point | 7.3 |

### 11.3 Corrections after the second independent review (9 Dec 2026)

The second review checked this specification against the XMI and the decisions. Corrections that follow existing decisions are made above; the open points are D84.

| Finding | Correction | Where |
| --- | --- | --- |
| F22 | the Dataset shape excludes catalog records (D59 (1)); targeting alone did not | 4.2 |
| F25 | `common:LanguageTaggedValue` is `rdf:langString`, not a structured value | 4, 4.6, 9 |
| F26 | unions are always `anyOf` / `sh:or`: references cannot be told apart | 4.4, 9 |
| F27 | pattern types on `xsd.anyURI` keep the D46 R2 form | 4.6 |
| F29, F31, F43 | classifier table ordered; abstract classes type no property; `common:Resource` is a reference without Type values | 4, 4.2, 9 |
| F30 | key, IRI and Definition of a narrowed property come from the redefined Universe property | 7.2 |
| F32 | default of a required reference property | 5.5 |
| F33 | ordered properties: `@list` always; head and member property shapes | 5.3, 9 |
| F35 | selection entries name the UML property | 7.1 |
| F36, F38–F42, F44, F45, F47, N5 | wording, references and counts | 2, 3, 4.3, 4.5, 7.1, 8, 10, 11.1 |
| F52, F53, N1, N3 | closed check (a report since D88): required properties selected (C20), DataTypes closed, shared Type values closed over the union of their classes (D88; N1's one shape per class dropped), list members | 7.3 |
| F05 | conformance conditions compare IRIs: `has value <IRI>` | 7.3 (rule texts) |
| F23, F24, F28, F34, F51, F54 | rule placement, the `dcat` namespace, reach, rule semantics, the root test | D84 (11.4) |

### 11.4 Decided (D84)

D84 (decided 9 Dec 2026) settled the open points of the second review:

| Point | Decision | Where |
| --- | --- | --- |
| (1) `cdi:Statistics.statistic` | D52 (3) implemented: \[0..*\] embedded ordered; `cdi:CategoryStatistics` redefines it to \[0..1\] | model |
| (2) entry points for combined records; reach | closure over the union of all profiles' selections; reach by Universe types, reference ends included, no subclass expansion, profile unions ignored; key closure only | 7.3 |
| (3) rule placement and semantics | `appliesTo` is the UML class, rules copied into subclasses; list members for ordered steps; `where` without predicate asserts; the kind is informative | 7.4 |
| (4) the `dcat` namespace | a `dcat` package with its PackageInformation; amends D72 GQ-03; the planned dcat-based Discovery profile adds its classes there | 3, 4.2 |
| (5) the root test | roots may be objects of `schema:about`, `skos:inScheme`, `skos:topConceptOf`; SHACL checks at most one | 7.3 |
| (6) `schema:distribution` | \[0..*\] in cdifCore and cdifManifest, as the Universe; the Core IG's missing "Repeatable" is an IG correction | model |
| (7) D30's rule | dropped (D72 GQ-15): abstract classes get no shape and no rule of their own | 4.2, 9 |
| (8) Pydantic | every rule it can evaluate; amends D22 (3), D39 | 7.4, 9 |
