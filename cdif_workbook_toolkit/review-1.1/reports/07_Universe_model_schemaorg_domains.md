# CDIF Universe UML Model: schema.org Domains/Ranges and Inheritance

Nov 22, 2026 · @Joachim Wackerow

## Summary

**domainIncludes / rangeIncludes.** The model has no explicit representation of either construct.

- **domainIncludes** is expressed implicitly: every class re-declares the schema.org properties it uses. The model uses 57 schema.org properties on 107 class/property pairs (119 attributes and association ends), and the copies have drifted. `name` has 3 typings, `identifier` 3, and `url`, `sameAs`, `encodingFormat`, `license`, `conditionsOfAccess`, `value`, `propertyID` and `about` 2 each.
- **rangeIncludes** is expressed in five different ways:
  - one association per range class (Person + Organization in 10 places);
  - one range chosen, the others dropped;
  - a range outside schema.org (25 cases, mostly legitimate CDIF extensions that the model doesn't mark as such);
  - a CDIF union supertype (only `CdifConceptOrTerm`, and only for `cdi:`/`cdif:` properties);
  - an untyped `ObjectReference`.
- **Generation.** The schemas document a union-type policy that reads a single Identifier or DefinedTerm type as “string or object”. Beyond that convention, none of these patterns can produce the “string or object” and “Person or Organization” alternatives the JSON Schemas use, with a single cardinality.

**Inheritance.** The model has 22 generalizations in 8 hierarchies, used inconsistently:

- **Three meanings, unmarked.** Some come from DDI-CDI, some are CDIF unions, and some share attributes, and nothing in the model says which.
- **Unused supertypes.** Four CDIF supertypes (Agent, AbstractDistribution, AbstractGeometry, AbstractMapping) are never used as a property target, so the parallel associations remain.
- **Wrong namespace.** Supertypes contribute `cdif:identifier`/`cdif:name`, which clash with Person's own `schema:identifier` and `schema:name` and with Organization's `schema:identifier`. DataDownload and WebAPI get only the `cdif:` versions.
- **DataStructure.** The subclasses add parallel component ends without `{subsets}`/`{redefines}`.
- **Wrong placement.** TextMapping is a sibling of PhysicalMapping instead of its subclass.
- **Co-typing.** It is modelled as an association (`coTypedAs`).
- **Dropped hierarchies.** Where schema.org or DDI-CDI really specialize (MediaObject→DataDownload, StructuredValue, Role, RepresentedVariable→InstanceVariable, and in DDI-CDI also ValueDomain→Sentinel/SubstantiveValueDomain, Statistics→CategoryStatistics and InstanceVariable→DescriptorVariable), the model copies attributes instead, and the copies differ. There are also duplicate classes: Identifier/AdditionalProperty and Contributor/AgentInRole.

Because the CDIF artifacts are flat, generalization in the model should never mean `rdfs:subClassOf`. It should mean either “one of” («union», used as a range) or “shared attributes” («mixin», copied down by the generators).

**Top recommendations:**

1. A schema.org **property catalogue**: one definition per property, with `domainIncludes`, `rangeIncludes`, the CDIF range and documentation. Each class use references it and may only narrow it.
2. **One end per property**, typed by a single class or a «union» (class or DataType). Remove the parallel associations.
3. Stereotype every generalization as «union» or «mixin», remove attributes from union supertypes, and make generators flatten them.
4. Fix the concrete issues: the Person/Organization clash, TextMapping, DataStructure ends, the component pull-up, co-typing, and the duplicate classes.

## 1. schema.org domainIncludes and rangeIncludes in the model

**Basis.** The model uses 57 schema.org properties on 107 class/property pairs (119 attributes and association ends); all were checked against schema.org 30.1. That is: attributes and association ends on classes in package Schema, explicitly `schema:`-prefixed names elsewhere, and the schema.org properties of `cdif.Dataset`, `dcat.CatalogRecord`, `cdif.LabeledLink`, `cdif.LinkRole` and `cdif.Contributor`. The 16 attributes of the `PackageInformation` helper are excluded, and so are four names that look like schema.org properties but aren't (end of section 1.2). The model classes were mapped to their schema.org type, e.g. `schema.Identifier` → `schema:PropertyValue`, `cdif.Dataset` and `dcat.CatalogRecord` → `schema:Dataset`, `cdif.LabeledLink` → `schema:CreativeWork`.

### 1.1 How the model expresses the two constructs

schema.org attaches a property to *many* classes (`domainIncludes`) and allows *many* value types (`rangeIncludes`), and neither list is a hard constraint. UML has no free-standing property: a property exists only as an owned attribute or association end of one class, with exactly one type. The model therefore expresses both constructs indirectly, and in several different ways.

The JSON Schemas add one documented convention, their **union-type policy**: in the CDIF UML models, an attribute typed `schema:Identifier`/`schema:PropertyValue` or `schema:DefinedTerm` stands for “a plain string or that object”, while a `skos:Concept`-typed value must be an object or `@id` reference, never a plain string. The model itself doesn't record this; it lives in the schemas' descriptions. Where it matters, it is noted below.

**domainIncludes is not represented as such.** Each class that uses a schema.org property declares its own copy. No model element says “this is `schema:identifier`” once, so the copies drift apart:

| schema.org property | declared on | distinct typings in the model | typings |
| --- | --- | --- | --- |
| `name` | 12 classes | 3 | Text (10), PropertyValue (DefinedTerm), Organization (Organization) |
| `identifier` | 7 classes (+5 abstract supertypes as `cdif:identifier`) | 3 | URL (Dataset, MonetaryGrant), PropertyValue (Person, Organization, DataCatalog, DefinedTerm), Text (ConceptScheme) |
| `url` | 6 classes | 2 | URL (Dataset, LabeledLink, ConceptScheme), String (DataCatalog, EntryPoint, PropertyValue) |
| `sameAs` | 3 classes | 2 | String (Dataset), ObjectReference (Person, Organization) |
| `encodingFormat` | 3 classes | 2 | PropertyValue \[0..\*\] (DataDownload), PropertyValue \[0..1\] (EntryPoint), String \[0..1\] (MediaObject) |
| `license` | 2 classes | 2 | LabeledLink \[0..1\] (Dataset), String \[0..\*\] (ConceptScheme) |
| `conditionsOfAccess` | 2 classes | 2 | LabeledLink (Dataset), String (ConceptScheme) |
| `value` | 3 classes | 2 | Boolean (AdditionalProperty), String (PropertyValue, QuantitativeValue) |
| `propertyID` | 2 classes | 2 | DefinedTerm \[0..\*\] (AdditionalProperty), URL \[0..1\] (PropertyValue) |
| `about` | 2 classes | 2 | Dataset \[1\] (CatalogRecord), ObjectReference \[0..\*\] (MediaObject) |

Typed the same everywhere are only `description` (8 classes), `additionalType` (3) and five properties declared on two classes (`dateModified`, `roleName`, `target`, `unitText`, `alternateName`). `creator` and `contributor` always use the Person + Organization pair but with different multiplicities; `provider` is consistent. The JSON Schemas are more uniform but not fully consistent either. For example, `identifier` is “string or PropertyValue” on Dataset, Person, Organization and DefinedTerm, but PropertyValue only on MonetaryGrant and DataCatalog, although the union-type policy reads the model's Identifier type as string-or-PropertyValue. A single property definition in the model would remove this kind of drift on both sides.

**rangeIncludes is represented in five different ways:**

| Pattern | Where | Effect |
| --- | --- | --- |
| **A. One association per range class**, same property name | `creator` (×2), `contributor` (×3), `provider` (×2), `publisher`, `maintainer`, `funder`: Person + Organization; `distribution`: DataDownload + WebAPI | Two independent multiplicities. `publisher` `[0..1]` + `[0..1]` allows a Person *and* an Organization; `distribution` `[0..1]` + `[0..1]` allows at most one of each; Contributor and AgentInRole (`[1]` + `[1]`) require both. |
| **B. One range picked, others dropped** | `identifier` (URL *or* PropertyValue *or* Text, chosen per class), `version` (Number only), `sameAs`, `inLanguage` (Text, not Language), `keywords` (DefinedTerm, not Text/URL) | The schema's “string or object” alternatives are lost, except where the union-type policy reads an Identifier or DefinedTerm type as string-or-object (e.g. Person `identifier`, `keywords`); the choice differs per class. |
| **C. Range outside schema.org's rangeIncludes** | 25 occurrences, see 1.2 | Legitimate as a CDIF narrowing or extension, but nothing in the model marks it as one. |
| **D. CDIF union supertype** | `CdifConceptOrTerm` (generalized by `skos:Concept` and `schema:DefinedTerm`) as the target of 11 `cdi:`/`cdif:` properties | The right pattern, but it is used **only** for `cdi:`/`cdif:` properties, never for schema.org ones (Agent, AbstractDistribution and AbstractGeometry exist and are never used as targets). |
| **E. ObjectReference** (`{uri, value}`) | `sameAs`, `about`, `prov:wasGeneratedBy`, `skos:inScheme`, `broader`, `cdi:qualifies`, … | Stands for “a node reference”, without the class of the referenced node. A schema.org range like `Thing` or `URL` collapses to an untyped `@id`. |

### 1.2 Domain and range outliers against schema.org 30.1

**Range outside rangeIncludes (25).** Most are intentional CDIF conventions that the model should mark as such:

| Property | Model range | schema.org rangeIncludes | Assessment |
| --- | --- | --- | --- |
| `additionalType` (CatalogRecord) | DefinedTerm | Text, URL | IG: string(s) that must include `dcat:CatalogRecord`; the schema allows string or `@id` and requires the `@id` `dcat:CatalogRecord`. A DefinedTerm range is wrong here; use URL/IRI. |
| additionalType (Dataset, Organization) | DefinedTerm | Text, URL | CDIF extension: the IG says “string or DefinedTerm”, and the Core schema also accepts @id and skos:Concept. The model covers DefinedTerm (and string, via the union-type policy); CdifConceptOrTerm plus string would match. |
| `roleName` (Contributor, AgentInRole) | DefinedTerm | Text, URL | CDIF extension (controlled role vocabulary). |
| `serviceType` (WebAPI), `linkRelationship` (LinkRole) | DefinedTerm | Text (+ GovernmentBenefitsType) | CDIF extension. |
| `conditionsOfAccess` (Dataset), `termsOfService` (WebAPI) | LabeledLink (CreativeWork) | Text (+ URL for termsOfService) | CDIF extension, and the schema also allows a string; the model drops the string. |
| `distribution` | WebAPI | DataDownload | CDIF extension (WebAPI as distribution). |
| `relatedLink` | LinkRole | URL (domain: WebPage) | CDIF uses the schema.org **Role pattern** here. It is legitimate, but it is a domain *and* range extension. |
| `encodingFormat` (DataDownload, EntryPoint) | PropertyValue (`Identifier`) | Text, URL | Bug: should be String/URL, as on MediaObject. |
| `name` (DefinedTerm, Organization) | PropertyValue, Organization | Text | Bugs. |
| `sameAs` (Dataset), `url` (DataCatalog, EntryPoint, PropertyValue) | String | URL | Use URL (`XsdAnyUri`). |
| `object` (Action) | String | Thing | The schema has an object here. |
| `inDefinedTermSet` (DefinedTerm) | String | DefinedTermSet, URL | Use URL or a reference. |
| `license` (ConceptScheme) | String | CreativeWork, URL | Use URL / LabeledLink, as on Dataset. |
| `sdDatePublished` (CatalogRecord) | DateTime | Date | Minor; schema.org says Date. |
| `propertyID`, `unitCode` (AdditionalProperty) | DefinedTerm | Text, URL | CDIF extension. |

**Property not in domainIncludes (5).** `schema:contributor` on Role (Contributor, AgentInRole) and `schema:target` on LinkRole follow the schema.org Role pattern (the role node repeats the property it qualifies) and are fine. `relatedLink` on Dataset (domain WebPage) is a CDIF extension. `encodingFormat` on EntryPoint (domain CreativeWork, MediaObject) should be `contentType`, the EntryPoint property the schema uses (schema.org also has `encodingType`).

**Not schema.org properties at all (4 plus the helper).**

- `query-input` on Action is the schema.org *naming convention* `<property>-input`, not a property.
- `conformsTo` on CatalogRecord belongs to `dcterms:`.
- `hasPrimaryKey` and `statistics` on Dataset are `cdif:` properties. Note that they would also be serialized as `cdif:` today, because Dataset sits in the CDIF package.
- The `PackageInformation` DataType inside package Schema would serialize its 16 attributes as `schema:acronym`, `schema:rdfNamespaceUri`, etc., unless generators skip it by name.

### 1.3 What is missing for the conversions

- **JSON Schema** needs the CDIF-allowed subset of rangeIncludes per property, as `anyOf` (e.g. identifier = string-uri | PropertyValue). Pattern A gives two unrelated properties, and pattern B gives only one branch.
- **SHACL** needs `sh:or ( [sh:class schema:Person] [sh:class schema:Organization] )` with one `sh:maxCount`. Pattern A yields two shapes with independent counts.
- **pydantic** needs `Union[Person, Organization]` with a discriminator on the `@type` field. Pattern A yields two fields with the same alias, which pydantic (2.13) accepts silently: one input value fills both fields, and the generated JSON Schema collapses them into one property.
- **RST docs** should show one definition of `schema:identifier` that links to schema.org and lists the classes and profiles that use it. Today they would show 7 separate definitions with 3 different types.

## 2. Consistency of inheritance

**Background.** The CDIF artifacts don't use inheritance:

- The JSON Schemas reuse definitions through `$defs`/`$ref`, add profile rules with `allOf` and `if`/`then`, and list alternatives with `anyOf` over concrete `@type`s.
- No schema or SHACL shape uses an abstract type such as `cdif:Agent`, so no conforming document carries one.
- The SHACL shapes target concrete classes.

Generalization in the model therefore has no counterpart in the data. It can serve the model in only two ways: as a **union** (“one of these classes”) for a property's range, or as **structural reuse** that generators copy down into each subclass. Measured against that, the model is not consistent.

### 2.1 Inventory

The model has 22 generalizations in 8 hierarchies, all single inheritance. The model has no `{redefines}`, `{subsets}` or derived properties anywhere.

&#91;embedded content: generalization in the model · 8 hierarchies with 22 generalizations, plus 5 examples of hierarchies the model drops\]

| Supertype | Origin | Subclasses | Own attributes | Used as a property target? | Main issue |
| --- | --- | --- | --- | --- | --- |
| `cdi.DataStructure` (abstract) | DDI-CDI (concrete there) | Dimensional, Long, Wide | `has` → Component `[1..*]`, PrimaryKey `[0..1]`, ForeignKey `[0..*]` | no (`isStructuredBy` has 3 parallel ends to the subclasses) | Subclasses add their own `has_…` ends with no relation to the inherited one |
| `cdif.DataStructureComponent` (abstract) | DDI-CDI (concrete there) | 6 components | none | yes (`has`, `cdi:qualifies`, `cdi:refersTo`) | Shared attributes repeated in subclasses |
| `cdif.Agent` (abstract) | CDIF (named after `cdi:Agent`) | Person, Organization | `identifier: String`, `name: String` | **no** (6 properties, in 10 places, use Person + Organization in parallel) | Subclasses redeclare `identifier` and `name` with other types |
| `cdif.AbstractDistribution` (abstract) | CDIF | DataDownload, WebAPI | `identifier`, `name`, `description` (String) | **no** (`distribution` is 2 parallel ends) | Inherited attributes land in `cdif:`, not `schema:` |
| `cdif.AbstractGeometry` (abstract) | CDIF | GeoCoordinates, GeoShape | `identifier` | **no** (nothing references geometry) | SimpleFeature is not a subclass |
| `cdif.AbstractMapping` (abstract) | CDIF | PhysicalMapping, TextMapping, LocatorMapping | `identifier` | **no** (`hasPhysicalMapping` is 3 parallel ends) | TextMapping should specialize PhysicalMapping |
| `cdif.AbstractDataSet` (abstract) | CDIF (mirrors the abstract `cdi:PhysicalDataSet`) | StructuredDataSet, TabularTextDataSet | `identifier` | via `DataDownload.coTypedAs` | Co-typing modelled as a link |
| `cdif.CdifConceptOrTerm` (abstract) | CDIF | skos:Concept, schema:DefinedTerm | none | **yes**, 11 association ends (7 properties) | Works as intended |

### 2.2 Inconsistencies

**1. Three purposes, mixed.** Generalization is used for real specialization (DataStructure, from DDI-CDI), for pure unions (CdifConceptOrTerm, DataStructureComponent), and for attribute sharing (Agent, AbstractDistribution, AbstractGeometry, AbstractMapping, AbstractDataSet all contribute an `identifier`). Agent is both a union and an attribute holder. A generator can't tell which meaning applies, so it can't decide between emitting `allOf`/subclassing or copy-down plus `anyOf`.

**2. Supertypes that are never used as a range.** Agent, AbstractDistribution, AbstractGeometry, AbstractMapping and DataStructure exist, but every property still targets the subclasses through parallel associations (pattern A in section 1.1). The supertypes add nothing except inherited attributes, which are themselves a problem (point 3). Only CdifConceptOrTerm and DataStructureComponent are used the way a union should be.

**3. Name clashes between super- and subclass.** None of the cases below uses `{redefines}`. Where a subclass redeclares a same-named attribute, it holds two members with the same name, which violates UML's distinguishable-members rule (an inherited member is excluded only when it is redefined). They are also two different RDF properties, because the supertype sits in package CDIF:

| Subclass | Inherited | Redeclared |
| --- | --- | --- |
| Person | `Agent.identifier : String` → `cdif:identifier` | `identifier : Identifier` → `schema:identifier` |
| Person | `Agent.name : String` → `cdif:name` | `name : String` → `schema:name` |
| Organization | `Agent.identifier`, `Agent.name` | `identifier : Identifier` (UML clash); `name` only through the unnamed end of `Organization_name_Organization`, so no UML clash, but the same property under the naming convention |

DataDownload and WebAPI don't redeclare `name`/`description`, so they get **only** the `cdif:` versions from AbstractDistribution. The schema.org properties they need are lost.

**4. Specialization without redefinition (DataStructure).** The abstract DataStructure owns `has → DataStructureComponent [1..*]`. Each subclass adds three or four further ends, e.g. `has_DataStructureComponent_IdentifierComponent [1..*]`, without `{subsets has}` or `{redefines has}`. Each concrete structure therefore has four or five component-valued properties: the inherited, unconstrained one plus three or four specific ones. LongDataStructure inherits `has → ForeignKey`, as the IG says, but the Long schema omits it: an IG/schema disagreement to settle, not a model bug. The intent (“a Wide structure has identifier, measure and attribute components”) is an OCL constraint on the one inherited property, not new properties.

**5. Empty supertype with repeated attributes (components).** DataStructureComponent has no attributes, yet its subclasses repeat the same ones:

- `isDefinedBy` on all 6: to RepresentedVariable, or DescriptorVariable for VariableDescriptorComponent; `[1]` on the Identifier, Dimension and VariableDescriptor components, `[0..1]` on the others.
- `cdi:semantic` on 4: String on AttributeComponent, CdifConceptOrTerm on the others.
- `cdi:identifier` on 3.

DDI-CDI declares these on the supertype. Pulling them up with per-subclass `{redefines}` for multiplicity would remove the typing drift.

**6. Siblings that should be parent and child (mappings).** The DataDescription IG says TextMapping “extends cdifPhysicalMapping”, DDI-CDI makes TextMapping a subclass of PhysicalMapping, and the schema's TextMapping carries all of PhysicalMapping's properties. The model makes both siblings under AbstractMapping, so TextMapping lacks the 12 PhysicalMapping properties (`index`, `format`, `physicalDataType`, `formats`, the `cdi:` length and number attributes).

**7. Co-typing modelled as an association.** The Manifest schema types a CSV distribution as `@type: [schema:DataDownload, cdi:TabularTextDataSet]` (an array of at least two types). The model expresses this as an association `DataDownload → cdif:coTypedAs → AbstractDataSet`. AbstractDataSet's own comment calls these “co-types” and marks the class as PROPOSED, so the intent is clear, but a generator would produce a nested `cdif:coTypedAs` object instead of a second `@type`. Multiple typing is neither inheritance nor an association; it needs its own construct (section 3).

**8. Hierarchies in the sources that the model drops.** Where schema.org or DDI-CDI do specialize, the model copies attributes instead, and the copies have already drifted:

- **MediaObject → DataDownload** (schema.org). `encodingFormat` is String \[0..1\] on MediaObject but PropertyValue \[0..\*\] on DataDownload, and `spdx:checksum` is declared twice.
- **StructuredValue → PropertyValue, QuantitativeValue, GeoCoordinates, GeoShape** (schema.org). `schema.Identifier` and `schema.AdditionalProperty` are two unrelated classes for the same `schema:PropertyValue`, with different `value` types (String vs Boolean).
- **Role → …** (schema.org). `cdif.Contributor` and `schema.AgentInRole` are two identical copies of the Role pattern (`roleName`, `contributor`), and `cdif.LinkRole` is a third Role, unrelated to them.
- **RepresentedVariable → InstanceVariable** (DDI-CDI). `describedUnitOfMeasure`, `simpleUnitOfMeasure`, `takesSentinelValuesFrom` and `takesSubstantiveValuesFrom` are declared on both, with different multiplicities (`takesSubstantiveValuesFrom` `[0..1]` vs `[0..*]`) and even different namespaces (`cdi:simpleUnitOfMeasure` on RepresentedVariable, `cdif:` on InstanceVariable).
- **ValueDomain → SentinelValueDomain, SubstantiveValueDomain** (DDI-CDI). `displayLabel` and `recommendedDataType`, which DDI-CDI declares once on ValueDomain, are declared on both, with different multiplicities (`recommendedDataType` `[0..1]` vs `[0..*]`). `takesValuesFrom` and `isDescribedBy` are declared on each subclass in DDI-CDI too.
- **Statistics → CategoryStatistics** (DDI-CDI). `typeOfStatistic` and `hasWeight` are declared on both; the statistic values are a String on Statistics and an ObjectReference on CategoryStatistics.
- **InstanceVariable → DescriptorVariable** (DDI-CDI). The model's DescriptorVariable stands alone, with its own `name` and a `hasValuesFrom` link where DDI-CDI has `takesSubstantiveValuesFrom` → DescriptorValueDomain (itself a SubstantiveValueDomain).

Given the background, the conclusion is not to import these hierarchies wholesale. The model needs **one** shared definition for each of those classes, which a copy-down generator then flattens.

**9. Cross-vocabulary generalization.** `schema:Person` ⊂ `cdif:Agent`, `skos:Concept` ⊂ `cdif:CdifConceptOrTerm` and `schema:DataDownload` ⊂ `cdif:AbstractDistribution` read as `rdfs:subClassOf` axioms on classes CDIF doesn't own. Exported to RDFS/OWL, they would alter third-party vocabularies. Used as a SHACL `sh:targetClass`, `cdif:Agent` would match nothing, because no data is typed with it. This is harmless only if generators know these supertypes are unions with no RDF counterpart, which the model doesn't say.

### 2.3 Effect on the generators

| Target | Problem caused by the current inheritance |
| --- | --- |
| JSON Schema | Inherited `cdif:identifier`/`cdif:name` appear beside or instead of `schema:` ones. Parallel ends become separate properties. DataStructure subclasses get both the inherited and the specific component arrays. |
| JSON-LD frame | Abstract types would be emitted as `@type` filters if not marked; co-typing appears as a nested node. |
| SHACL | Shapes on abstract classes never fire; `rdfs:subClassOf` on foreign classes is invented. |
| pydantic | Person's `name` and `identifier` silently replace the base model's fields of another type, so cdif:identifier and schema:identifier collapse into one field and one alias is lost. |
| RST/PlantUML | Class diagrams show hierarchies that don't exist in the data, without saying so. |

## 3. Suggestions for improving the model

### 3.1 Represent domainIncludes: one definition per vocabulary property

UML can't share a property between classes, but the model can share its **definition**. Two options:

- **Property catalogue (recommended).** For each vocabulary package, keep a stereotyped class «propertyCatalogue» (e.g. `schema.Properties`) with one attribute per property used by CDIF: `identifier`, `name`, `url`, `sameAs`, `encodingFormat`, … Each carries the IRI, the schema.org `domainIncludes`/`rangeIncludes` (as tagged values, for documentation and checks), the **CDIF range** (the subset CDIF allows) and the documentation text. Each use in a class becomes an attribute stereotyped «uses» with a tag `definition → schema.Properties::identifier`. It may narrow multiplicity and range, but nothing else. A model check then flags any use whose type isn't within the catalogue's CDIF range, which is exactly the drift in section 1.1.
- **Interfaces as property bundles.** schema.org's own grouping by `domainIncludes` (e.g. `Thing`: `name`, `description`, `identifier`, `url`, `sameAs`, `alternateName`) can be modelled as UML Interfaces that classes *realize*. Interface realization adds the properties without claiming `rdfs:subClassOf`. This fits the CDIF stance better than generalization, but it bundles properties that CDIF may want to select individually.

Either way, RST generation gets one page per property, listing every class and profile that uses it, and JSON Schema / SHACL generation gets one shared `$def` or `sh:PropertyShape` per property.

### 3.2 Represent rangeIncludes: one end, a union type

Replace all five patterns of section 1.1 with one rule: **every property has exactly one association end or attribute, whose type is either a single class or a «union».**

| Need | Construct | Example |
| --- | --- | --- |
| several classes | abstract class stereotyped «union», generalized by the alternatives, with no attributes and no RDF type | `AgentUnion` = Person \| Organization; `DistributionUnion` = DataDownload \| WebAPI; `StatisticsUnion` |
| literal **or** object | «union» DataType with «option» attributes | `IdentifierValue` = URL \| PropertyValue; `TextOrTerm` = String \| DefinedTerm; `LinkOrText` = URL \| LabeledLink |
| reference to a node of a known class | association end with tag `embedding = ref` (instead of ObjectReference) | `CatalogRecord.about → Dataset {ref}` |
| CDIF narrowing or extension of schema.org | tag on the catalogue entry: `cdifRange`, plus `extendsRange = true` with a rationale | `distribution` adds WebAPI; `roleName` uses DefinedTerm |

Generated output: `anyOf`/`oneOf` over the branches with one `minItems`/`maxItems`, `sh:or` with one `sh:minCount`/`sh:maxCount`, and in pydantic ` Annotated[Union[...],  ``Field(discriminator='type_')]`, where `type_` is the field aliased to `@type` (pydantic takes the field name, not the alias; co-typed nodes with several `@type` values need a custom validator instead). The 25 out-of-range uses (section 1.2) then each become either a bug fix or an explicitly marked extension.

### 3.3 Inheritance: one meaning per stereotype, flattened by the generators

Since the CDIF artifacts are flat, make generalization explicit about what it means:

1. **«union»** (abstract, no attributes): used **only** as a range. No `@type`, no `rdfs:subClassOf` output, no SHACL target. CdifConceptOrTerm already fits. Convert Agent, AbstractDistribution, AbstractGeometry (add SimpleFeature as an alternative) and DataStructure (for `isStructuredBy`), and **use them as targets** in place of the parallel ends.
2. **«mixin»** (abstract, holds shared attributes): copied down into every subclass by the generators. Use it where a source vocabulary specializes (MediaObject→DataDownload, StructuredValue→PropertyValue/QuantitativeValue, Role→AgentInRole/LinkRole, RepresentedVariable→InstanceVariable, PhysicalMapping→TextMapping), so attributes are declared once. Its attributes must carry the correct namespace, i.e. a «mixin» in package Schema for schema.org attributes.
3. **Plain generalization**: avoid it, unless CDIF wants the subtype relation itself in its output (no current artifact does).

Never let a supertype contribute an attribute in another namespace than the subclass's own declaration of the same property. Move `identifier`/`name`/`description` off the five CDIF supertypes: they belong to the schema.org mixin (`Thing`-like) or to the property catalogue.

### 3.4 Specific fixes

- **Agent, Person, Organization.** Agent becomes a «union» with no attributes. Person and Organization keep `schema:identifier : IdentifierValue` and `schema:name : String`. Organization `name` becomes an attribute, not an association.
- **AbstractDistribution.** Remove its attributes. DataDownload and WebAPI get `schema:name`/`description` from a schema.org mixin; DataDownload specializes a MediaObject mixin, which also removes the `encodingFormat`/`checksum` duplication.
- **DataStructure.** Keep one `has → DataStructureComponent [1..*]` on the abstract class, and remove the parallel subclass ends. State the composition rule per subclass as OCL, e.g. if Wide structures must have identifier and measure components: `context WideDataStructure inv: has->exists(oclIsKindOf(IdentifierComponent)) and has->exists(oclIsKindOf(MeasureComponent))`. Whether LongDataStructure may have foreign keys is an IG/schema question (the IG says yes, the schema omits them); if not, restrict it with OCL.
- **DataStructureComponent.** Pull `isDefinedBy`, `cdi:semantic` (CdifConceptOrTerm or string, like the schemas' `cdifConceptOrTermOrString`) and `cdi:identifier` up. In subclasses, redefine only the multiplicity (`isDefinedBy [1]` for the Identifier and Dimension components) or the type (DescriptorVariable for VariableDescriptorComponent).
- **Mappings.** Make TextMapping specialize PhysicalMapping, as the IG and schema state. AbstractMapping becomes a «union» used as the target of a single `hasPhysicalMapping`.
- **Co-typing.** Remove `coTypedAs`. Add a construct for multiple `@type`: either a «coType» Dependency from DataDownload to TabularTextDataSet/StructuredDataSet (read by generators as “the instance may additionally carry this type and its properties”), or a profile class `TabularDistribution` that specializes both as «mixin»s and has tag `rdfTypes = [schema:DataDownload, cdi:TabularTextDataSet]`.
- **Duplicates.** Merge `schema.Identifier` and `schema.AdditionalProperty` into one `schema.PropertyValue`, with `value` as a union (String | Number | Boolean); CDIF's “Identifier” becomes a profile restriction on it. Merge `cdif.Contributor` into `schema.AgentInRole` (or a single `schema.Role`), and relate LinkRole to it through a Role mixin.
- **ObjectReference.** Replace it with typed reference ends (`{ref}`) wherever the target class is known (`broader`, `inScheme`, `about`, `cdi:qualifies`). Keep a generic `IriReference` only for truly open ranges such as `sameAs`.
- **PackageInformation.** Move it out of the vocabulary packages (e.g. to a «metadata» stereotype on the package itself), so it can't be serialized as `schema:`/`cdi:` properties.

### 3.5 Suggested order

1. Decide the stereotype set («union», «mixin», «uses»/catalogue, `{ref}`, «coType») and add a model validator for it in the UCMIS toolchain (OCL on the metamodel or a QVTo check).
2. Build the schema.org property catalogue from schema.org 30.1 for the 57 schema.org properties the model uses, including `domainIncludes`/`rangeIncludes` and the CDIF range. Generate the first draft from `sdo.jsonld`.
3. Convert the five CDIF supertypes and rewire the parallel associations to them.
4. Fix the inheritance bugs: the Person/Organization clash, TextMapping, DataStructure ends, component pull-up and co-typing.
5. Regenerate the JSON Schemas and diff them against the published ones. The remaining differences are then content decisions, not modelling artifacts.
