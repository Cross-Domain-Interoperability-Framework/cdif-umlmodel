# CDIF UML Model

## 1. Purpose and Role of the UML Model

The UML class model is a conceptual model representing the information architecture of CDIF (Cross-Domain Interoperability Framework). It describes the information structures required to support cross-domain interoperability and is not tied to a particular technical implementation.

The model should serve as a single, authoritative source from which multiple technical representations can be generated. It should contain all relevant information required for these representations and provide a conceptual foundation that can accommodate future technologies. Beyond code and schema generation, the overarching formal model should also provide a structured basis against which AI agents can operate.

CDIF metadata instances are implemented as JSON-LD. The syntax representations currently envisaged for the model include JSON Schema and SHACL for validation, as well as Pydantic for processing.

## 2. Requirements for the Source Specifications

Seven CDIF profiles, version 1.1, are currently published in two formats: JSON Schema and implementation guides in Markdown format. Both formats provide input for developing the UML class model.

The source specifications must be consistent across all profiles:

- Class definitions must be consistent across profiles. A class may occur in multiple profiles, and its underlying definition, including its details, must be consistent.

- It must be possible for a class to expose different subsets of its properties in different profiles.

- Implementation guidelines must be aligned across all profiles and consistent with the corresponding JSON Schemas.

Resolving these inconsistencies is a prerequisite for using the JSON Schemas as a reliable basis for creating the UML model.

## 3. Requirements for the UML Model

### 3.1. Modelling Approach

The model should use the UCMIS (UML Class Model Interoperable Subset) specification. UCMIS defines a restricted subset of UML class diagram elements designed for data modelling and model interoperability. It focuses on core object-oriented concepts, specifically classes, attributes, and relationships, to ensure portability across different UML tools and formats.

The UML dependency relationship can be used to describe the origin of model elements, for example, to identify the specification from which a class or property originates.

### 3.2. Representation of CDIF Profiles

The model must support the representation of individual CDIF profiles as subsets of the overall CDIF information architecture.

This includes the ability to define which classes and properties are included in a particular profile. A key challenge is to represent profile-specific selections of class properties without compromising the consistency of the underlying class definitions.

### 3.3. Representation of Data Structures

The model must be capable of representing the structures and relationships required by the source specifications and their use in CDIF.

This includes:

- Classes and their properties.

- Relationships between classes, including their cardinalities.

- Inheritance of classes and their properties.

- Union data types, such as the domainIncludes property used in Schema.org.

The model must retain sufficient information to support the generation of the envisaged technical representations.

### 3.4. Model Completeness and Traceability

The UML model must contain all information required to generate the envisaged technical representations without relying on additional, external definitions or manually maintained information. It must provide a complete and unambiguous representation of the CDIF information architecture, including classes, properties, relationships, cardinalities, data types, and profile-specific selections.

All model elements originating from external specifications must be traceable to their respective sources. This includes identifying the specification and, where applicable, the specific element (e.g., class or property) from which a model element is derived.

Furthermore, it must be possible to determine which CDIF profiles use a particular class or property and to identify the elements belonging to each profile. This traceability should work in both directions: from a CDIF profile to its constituent model elements and from a model element to the profiles in which it is used.

The model should also support the identification of elements that have been adapted or extended by CDIF beyond their original definitions in the source specifications.

## 4. Requirements for Generated Representations

The model should support the generation of multiple representations from the same underlying source.

The currently envisaged representations include:

- JSON Schema for structural validation.

- SHACL for validation of JSON-LD/RDF data.

- Pydantic models for data processing.

- reStructuredText documentation.

- PlantUML diagrams.

A particularly important requirement is that it must be possible to generate JSON Schemas that provide the same validation capabilities as the currently published versions.

## 5. Modelling Tools and Processing Environment

The model can be created and maintained using Enterprise Architect (EA). EA can export the model in its own XMI format. A conversion tool can transform this format into Canonical XMI, which can subsequently be imported into other UML tools.

Eclipse modelling tools, particularly QVTo and Acceleo, are used for further processing of the UML model.

The UCMISM2T tool, which is based on Acceleo, is used to generate representations such as reStructuredText and PlantUML, which are subsequently processed using the Python documentation generator Sphinx. The processing chain also supports the generation of JSON Schemas and SHACL.

The current processing chain imposes certain technical constraints. In particular, it does not support UML extension mechanisms such as:

- **Stereotypes:** extending existing UML model elements to define domain-specific concepts.

- **Tagged values:** adding user-defined metadata properties to UML model elements.

These limitations must be considered when deciding how to represent additional information required for CDIF.

## 6. Open Design Questions and Challenges

Several modelling decisions and technical challenges remain to be addressed:

**Profile-specific property selection**

How should the selection of class properties for individual CDIF profiles be represented in the UML model, given that the current processing chain does not support UML extension mechanisms?

**Cardinalities**

May the cardinality of class properties differ between profiles, or must cardinalities be consistent across all profiles?

**Inheritance**

Should and how should the UML model make use of inheritance for classes and their properties? Both DDI-CDI and Schema.org, which are among the specifications used in CDIF, make use of inheritance.

**Union data types** **— proposed approach**

Several CDIF properties accept values of more than one type. Schema.org states the permitted value types of a property with rangeIncludes. CDIF defines further unions of its own, for example cdifConceptOrTermOrString, which admits a plain string, an @id reference to a SKOS concept, a schema:DefinedTerm or an embedded skos:Concept. (domainIncludes, named in Section 3.3, states which classes a property may be used on. It concerns the reuse of properties, not union value types.)

UCMIS does not include interfaces, interface realization or interface generalization, and the processing chain supports neither stereotypes nor tagged values. Modelling a union as an abstract superclass of its alternatives is not suitable either: a class that occurs in several unions would need several superclasses, membership of a union would change the definition of the alternative class in the CDIF Universe, and literal alternatives such as strings cannot be subclasses of a class.

Proposed approach: a union is modelled as an ordinary UML class, called a union class, in a reserved package (provisionally cdif::unions). Membership of this package identifies a union class, so no extension mechanism is needed. The union class refers to its alternatives, so the alternative classes remain unchanged. The following rules apply.

**U1** **Alternatives.** Each property of a union class represents one alternative. Its type is a class, a primitive type or another union class, and its multiplicity is \[0..1\].

**U2** **Choice.** In every value exactly one alternative is present. This follows from membership of the reserved package and needs no separate constraint.

**U3** **Transparency.** A union class does not appear in instance data. The value of a property typed by a union class is the value of the chosen alternative itself, not an object that wraps it. Union classes produce no RDF class and no @type value.

**U4** **No inheritance.** Union classes neither specialize other classes nor are specialized by them.

**U5** **Names.** Each alternative property is named after its type, for example definedTerm, concept or string. These names are used in the model and in generated code only. They never appear in instance data.

**U6** **Embedding.** Each alternative has its own aggregation kind, following the general convention for embedded values and references by @id. Alternatives of the same union may therefore differ, for example an embedded schema:DefinedTerm alongside a referenced skos:Concept.

**U7** **Nesting.** An alternative typed by another union class contributes all alternatives of that union. Generators flatten nested unions.

**U8** **Distinguishability.** After flattening, class alternatives must have distinct @type values, and a union may contain at most one alternative per JSON value type (string, number, boolean, object without @type). String and URI, for example, cannot both be alternatives unless a format distinguishes them. Generators report violations as errors. This rule lets validators and Pydantic discriminators identify the alternative of every value.

**U9** **Multiplicity of the using property.** A property typed by a union class with an upper bound greater than 1 holds an array whose items are each one of the alternatives.

**U10** **Profiles.** A profile may narrow a union by including only some of its alternatives, using the same mechanism as for any other class. It may not add alternatives.

**U11** **Traceability.** A union derived from an external specification, such as a Schema.org rangeIncludes declaration, has a dependency on its source property. Unions defined by CDIF have none.

**Example**

In the current JSON Schemas, the property cdi:hasIntendedDataType of cdi:RepresentedVariable is typed cdifConceptOrTermOrString. In the model this becomes:

> package cdif::unions
>
> class ConceptOrTerm
>
> definedTerm : schema:DefinedTerm \[0..1\] -- embedded
>
> concept : skos:Concept \[0..1\] -- embedded or @id reference
>
> class ConceptOrTermOrString
>
> conceptOrTerm : ConceptOrTerm \[0..1\]
>
> string : String \[0..1\]
>
> class cdi:RepresentedVariable
>
> cdi:hasIntendedDataType : ConceptOrTermOrString \[0..1\]

Valid values of cdi:hasIntendedDataType are therefore:

> "float64"
>
> {"@id": "http://www.w3.org/2001/XMLSchema#double"}
>
> {"@type": \["schema:DefinedTerm"\], "schema:name": "double"}
>
> {"@type": \["skos:Concept"\], "skos:notation": "xsd:double"}

Generated JSON Schema, after flattening:

> "cdi:hasIntendedDataType": {
>
> "anyOf": \[
>
> {"type": "string"},
>
> {"\$ref": "#/\$defs/DefinedTerm"},
>
> {"\$ref": "#/\$defs/Concept"},
>
> {"\$ref": "#/\$defs/ObjectReference"}
>
> \]
>
> }

Generated SHACL:

> sh:property \[
>
> sh:path cdi:hasIntendedDataType ; sh:maxCount 1 ;
>
> sh:or ( \[ sh:datatype xsd:string \]
>
> \[ sh:class schema:DefinedTerm \]
>
> \[ sh:class skos:Concept \]
>
> \[ sh:nodeKind sh:IRI \] )
>
> \] .

Generated Pydantic: a Union of str, DefinedTerm, Concept and an @id reference type, with a discriminator that selects the alternative by JSON value type and @type value, as guaranteed by rule U8.

**Consequences**

- Alternative classes are not changed by their use in unions. Knowledge of the union is held by the union class.

- Literal alternatives are attributes of primitive type, so no wrapper classes and no user-defined data types are needed for unions. Whether structured data types are kept elsewhere in the model is a separate decision.

- The current implicit policy that any schema:DefinedTerm property may also hold a plain string becomes explicit: each property that admits a string is typed by a union with a string alternative.

- Some current schema constraints cannot be reproduced exactly. For example, skos:prefLabel admits a string, a language-tagged value or an array of language-tagged values, but not an array of strings. A union of a string and a language-tagged string with multiplicity \[0..\*\] also admits an array of strings. Such differences must be listed in the divergence report and either accepted or resolved.

- Rules U2 and U3 are a CDIF convention beyond plain UML semantics, under which a union class would be a class whose instances carry up to N properties. The convention must be documented for consumers of the model outside the generator chain, including other UML tools and AI agents (see Section 1).

**Points to confirm**

- The name of the reserved package.

- Whether union classes are also marked isAbstract = true, a standard UML attribute, as an additional signal that they are never instantiated on their own.

- Whether the EA XMI export and the conversion to Canonical XMI preserve the aggregation kind of each association and the reserved package unchanged.

- The general convention for properties whose values may be either embedded or referenced by @id (rule U6), which applies beyond unions.

These questions need to be resolved to establish a modelling approach that meets the conceptual requirements while remaining compatible with the chosen UML subset and processing environment.

## 7. Background: CDIF Profiles

A CDIF (Cross-Domain Interoperability Framework) profile is a targeted specification that selects specific metadata fields and implementation methods from established, domain-neutral standards to support core FAIR (Findable, Accessible, Interoperable, Reusable) functions across research disciplines. Rather than creating entirely new standards, CDIF profiles align existing specifications, such as Schema.org, DDI-CDI, and SKOS, so that data can be exchanged and understood by both humans and machines across domain and institutional boundaries.

CDIF profiles are developed based on specific use cases. Each profile brings together selected elements from multiple specifications, focusing on widely adopted and generally accepted standards. Rather than adopting these specifications in their entirety, CDIF selects only those elements that are relevant to its scope and purposes.

The collection of all selected elements from these specifications constitutes the CDIF Universe. To ensure consistency and interoperability, CDIF complements these elements with explicitly defined associations and cardinalities. A CDIF profile then specifies a particular subset of the CDIF Universe tailored to the requirements of its underlying use cases.

### 
