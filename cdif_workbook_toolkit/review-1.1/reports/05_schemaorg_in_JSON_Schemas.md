# CDIF 1.1 – schema.org Classes, domainIncludes and rangeIncludes in the JSON Schemas

Nov 21, 2026 · @Joachim Wackerow

## Summary

The seven CDIF 1.1 JSON Schemas name 50 schema.org classes. Of these, 21 carry properties, and the rest appear only as permitted `@type` values. The schemas also use 69 `schema:` properties, 68 of which schema.org defines.

Checked against schema.org's own `schema:domainIncludes` / `schema:rangeIncludes`, 4 property uses fall outside the property's domain, and one property (`schema:query-input`) isn't a schema.org property at all. For ranges, CDIF regularly adds alternatives that schema.org doesn't list:

- **17 property uses admit an out-of-range schema.org type:** 10 × `DefinedTerm`, 3 × `CreativeWork`, plus `Role`, `WebAPI`, `LinkRole` and `PropertyValue` once each.
- **8 admit a non-schema.org value:** 6 × `skos:Concept`, `time:ProperInterval`, and a JSON-LD `@list`.

**Scope.** Release 30.1 of the schema.org vocabulary (`schemaorg-current-https.jsonld`, 1,694 properties, the newest release folder in the schema.org GitHub repository) and the seven `*StructuredSchema.json` files. All schema.org properties CDIF uses are in the core vocabulary in 30.1; none is pending or superseded.

**Method.** Every object in every schema that declares `schema:` properties was located. Its class was taken from its `@type` constraint (profile roots without `@type` count as `schema:Dataset`, SKOS profile roots as `skos:ConceptScheme`). For each `schema:` property, every value alternative (through `$ref`, `anyOf`/`oneOf`, arrays) was classified as a schema.org data type, a typed object, an `{@id}` reference, or a non-schema.org type. The owner class (with its superclasses) was checked against `domainIncludes`, and each alternative (with superclasses) against `rangeIncludes`. That gives 142 class–property pairs.

**Legend used in the tables:** ✓ in range · ≈ string standing for URL/Date/DateTime (lexically fine, no `format`) · ↗ `{@id}` reference (any Thing) · ✗ schema.org type outside `rangeIncludes` · ⊘ non-schema.org type or untyped object.

**Main findings**

1. **Outside `domainIncludes`.** `relatedLink` on Dataset (domain WebPage; its range is URL, and CDIF gives LinkRole objects). `encodingFormat` on EntryPoint (schema.org uses `encodingType` there). `target` on LinkRole (domain Action). `contributor` inside Role, which is legitimate under schema.org's Role pattern. A further three uses are range violations with real impact: \`distribution\` admits \`WebAPI\` (range: DataDownload only), \`sameAs\` admits \`PropertyValue\` (range: URL), and \`relatedLink\` admits \`LinkRole\` (range: URL).
2. **`DefinedTerm` is used as a value 13 times.** Only `keywords` and `measurementTechnique` list DefinedTerm in their range. For `additionalType`, `propertyID`, `unitCode`, `roleName`, `linkRelationship`, `serviceType`, Place `name` and `alternateName`, schema.org expects Text/URL.
3. **`CreativeWork` (labelled link) where the range is Text.** Affects `conditionsOfAccess`, `termsOfService` and PropertyValue `url`. For `license`, `publishingPrinciples` and `documentation` it is in range.
4. **Non-schema.org values for schema.org properties.** `skos:Concept` (additionalType, keywords, measurementTechnique, linkRelationship, roleName), `time:ProperInterval` (temporalCoverage), and JSON-LD `@list` for `creator`. These are valid RDF but invisible to schema.org-only consumers.
5. **Schema.org properties on non-schema.org classes.** On the SKOS ConceptScheme, `identifier`, `url` and `subjectOf` are fine (domain Thing), but `dateModified`, `license`, `conditionsOfAccess` and `version` have domain CreativeWork. The same is true of Thing-domain properties on `cdif:` / `time:` classes (fine).

## Overview – schema.org classes and where they are used

● class named in that profile's schema · – not used. "Props" counts the `schema:` properties CDIF declares on the class.

| Class (superclass) | Core | Disc | Man | DD | DS | CS | CL | Props | Reached via |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dataset (CreativeWork) | ● | ●¹ | ●¹ | ● | ● | ● | ● | 31 | Root of every non-SKOS record; `subjectOf` (catalog record) in all profiles |
| DataDownload (MediaObject) | ● | – | ● | ● | – | – | – | 7 | `distribution` (Dataset), `result` (Action) |
| WebAPI (Service) | ● | – | – | ● | – | – | – | 4 | `distribution` (Dataset) |
| Action + 12 subtypes | ● | – | – | – | – | – | – | 5 | `potentialAction` (WebAPI) |
| EntryPoint (Intangible) | ● | – | – | – | – | – | – | 7 | `target` (Action, LinkRole) |
| PropertyValueSpecification (Intangible) | ● | ● | – | ● | ● | – | – | 4 | `query-input` (Action); alternative `@type` of `variableMeasured` |
| PropertyValue (StructuredValue) | ● | ● | ● | ● | ● | – | ● | 3 / 10 | `identifier` (7 owners), `sameAs` (Dataset); as a variable: `variableMeasured` (10 properties) |
| DefinedTerm (Intangible) | ● | ● | ● | ● | ● | – | – | 4 | 13 properties, e.g. `keywords`, `measurementTechnique`, `additionalType`, `propertyID`, `unitCode`, `roleName`, `serviceType` |
| CreativeWork (Thing) | ● | ● | – | ● | ● | – | – | 3 | Labelled link: `license`, `conditionsOfAccess`, `publishingPrinciples` (Dataset); `documentation`, `termsOfService` (WebAPI); `url` (PropertyValue) |
| Person (Thing) | ● | – | – | – | – | – | – | 7 | `creator`, `contributor`, `publisher`, `provider`, `maintainer`, `funder` |
| Organization (Thing) + 9 subtypes | ● | – | – | – | – | – | – | 6 | Same as Person, plus `affiliation` (Person) |
| Role (Intangible) | ● | – | – | – | – | – | – | 2 | `contributor` (Dataset) |
| LinkRole (Role) | ● | – | – | – | – | – | – | 2 | `relatedLink` (Dataset) |
| ContactPoint (StructuredValue) | ● | – | – | – | – | – | – | 1 | `contactPoint` (Person) |
| MonetaryGrant (Grant) | ● | – | – | – | – | – | – | 4 | `funding` (Dataset) |
| DataCatalog (CreativeWork) | ● | – | – | – | – | – | – | 3 | `includedInDataCatalog` (catalog record) |
| Place (Thing) | – | ● | – | – | – | – | – | 5 | `spatialCoverage` (Dataset) |
| GeoCoordinates, GeoShape (StructuredValue) | – | ● | – | – | – | – | – | 2 each | `geo` (Place) |
| MediaObject (CreativeWork) | ●² | – | ● | – | – | – | – | 5 | `hasPart` (DataDownload, archive members) |
| QuantitativeValue (StructuredValue) | – | – | ● | – | – | – | – | 2 | `size` (MediaObject) |
| Collection (CreativeWork) | ●² | – | ● | – | – | – | – | – | Extra `@type` marking an archive DataDownload |

¹ Discovery and Manifest roots carry no `@type`; they extend the Core Dataset. ² Only as a permitted root `@type`.

**Classes that appear only as permitted `@type` values** (no properties of their own):

- Core root `@type` enum: CreativeWork, SoftwareApplication, SoftwareSourceCode, Product, WebAPI, DigitalDocument, Collection, ImageObject, DataCatalog, DefinedTermSet, MediaObject (beside the mandatory Dataset).
- Organization subtypes: FundingAgency, Consortium, Corporation, EducationalOrganization, FundingScheme, GovernmentOrganization, NGO, Project, ResearchOrganization.
- Action subtypes: AssessAction, ConsumeAction, ControlAction, CreateAction, DeleteAction, FindAction, InteractAction, MoveAction, PlayAction, SearchAction, TransferAction, UpdateAction.
- Manifest resource parts: a regex on `@type` admitting about 20 CreativeWork subtypes (Dataset, DataDownload, MediaObject, ImageObject, VideoObject, AudioObject, 3DModel, the DigitalDocument family, SoftwareApplication, …), in `schema:` or full-IRI form.
- `schema:Thing` appears in Core only in a description; `schema:Grant` is reached as MonetaryGrant's superclass.

## Per class – properties, domainIncludes and rangeIncludes

Each table covers one class that carries properties. Its columns give the schema.org property CDIF declares on the class, the profiles that declare it, whether the class (or a superclass) is in the property's `domainIncludes`, the property's `rangeIncludes`, and the value alternatives the CDIF schemas actually allow (legend in the summary). Arrays are marked `[]`. Alternatives that only restate an `allOf` part (for example the DCAT relationship surface of a labelled link) are folded into their parent type.

### schema.org classes

#### Action

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:name` | Core | ✓ | Text | Text ✓ |
| `schema:object` | Core | ✓ | Thing | untyped object (Thing) ✓ |
| `schema:query-input` | Core | not a schema.org property | – | PropertyValueSpecification\[\] |
| `schema:result` | Core, DD | ✓ | Thing | DataDownload ✓ |
| `schema:target` | Core | ✓ | EntryPoint, URL | EntryPoint ✓ |

#### ContactPoint

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:email` | Core | ✓ | Text | Text ✓ |

#### CreativeWork (labelled link)

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:description` | Core, DD, DS, Disc | ✓ | Text, TextObject | Text ✓ |
| `schema:name` | Core, DD, DS, Disc | ✓ | Text | Text ✓ |
| `schema:url` | Core, DD, DS, Disc | ✓ | URL | URL ✓ |

#### DataCatalog

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:identifier` | Core | ✓ | PropertyValue, Text, URL | PropertyValue ✓ |
| `schema:name` | Core | ✓ | Text | Text ✓ |
| `schema:url` | Core | ✓ | URL | URL ✓ |

#### DataDownload

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:contentSize` | Core | ✓ | Text | Text ✓ |
| `schema:contentUrl` | Core | ✓ | URL | URL ✓ |
| `schema:description` | Core | ✓ | Text, TextObject | Text ✓ |
| `schema:encodingFormat` | Core | ✓ | Text, URL | Text\[\] ✓ |
| `schema:hasPart` | Man | ✓ | CreativeWork | MediaObject\[\] ✓ (optionally co-typed `cdi:TabularTextDataSet` / `cdi:StructuredDataSet`) |
| `schema:name` | Core | ✓ | Text | Text ✓ |
| `schema:provider` | Core | ✓ | Organization, Person | @id\[\] ↗; Person\[\] ✓; Organization\[\] ✓ |

#### Dataset (root and catalog record)

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:about` | CL, CS, Core, DD, DS | ✓ | Thing | @id ↗ |
| `schema:additionalType` | CL, CS, Core, DD, DS | ✓ | Text, URL | Text\[\] ✓; @id\[\] ↗; DefinedTerm\[\] ✗; skos:Concept\[\] ⊘ |
| `schema:conditionsOfAccess` | Core | ✓ | Text | Text\[\] ✓; @id\[\] ↗; CreativeWork\[\] ✗ |
| `schema:contributor` | Core | ✓ | Organization, Person | @id\[\] ↗; Person\[\] ✓; Organization\[\] ✓; Role\[\] ✗ (Role pattern) |
| `schema:creator` | Core | ✓ | Organization, Person | {@list: Person / Organization / @id} ⊘ |
| `schema:dateModified` | Core | ✓ | Date, DateTime | Text ≈ |
| `schema:datePublished` | Core | ✓ | Date, DateTime | Text ≈ |
| `schema:description` | Core | ✓ | Text, TextObject | Text ✓ |
| `schema:distribution` | Core, DD, DS, Man | ✓ | DataDownload | DataDownload\[\] ✓; WebAPI\[\] ✗ |
| `schema:funding` | Core | ✓ | Grant | MonetaryGrant\[\] ✓ |
| `schema:hasPart` | Man | ✓ | CreativeWork | CreativeWork subtypes (regex)\[\] ✓ |
| `schema:identifier` | Core | ✓ | PropertyValue, Text, URL | PropertyValue ✓; Text ✓ |
| `schema:inLanguage` | Core | ✓ | Language, Text | Text ✓ |
| `schema:includedInDataCatalog` | Core | ✓ | DataCatalog | DataCatalog ✓ |
| `schema:keywords` | Core | ✓ | DefinedTerm, Text, URL | Text\[\] ✓; @id\[\] ↗; DefinedTerm\[\] ✓; skos:Concept\[\] ⊘ |
| `schema:license` | Core | ✓ | CreativeWork, URL | Text\[\] ≈; @id\[\] ↗; CreativeWork\[\] ✓ |
| `schema:maintainer` | Core | ✓ | Organization, Person | Person ✓; Organization ✓ |
| `schema:measurementTechnique` | Disc | ✓ | DefinedTerm, MeasurementMethodEnum, Text, URL | Text\[\] ✓; @id\[\] ↗; DefinedTerm\[\] ✓; skos:Concept\[\] ⊘ |
| `schema:name` | Core | ✓ | Text | Text ✓ |
| `schema:provider` | Core | ✓ | Organization, Person | @id\[\] ↗; Person\[\] ✓; Organization\[\] ✓ |
| `schema:publisher` | Core | ✓ | Organization, Person | @id ↗; Person ✓; Organization ✓ |
| `schema:publishingPrinciples` | Core | ✓ | CreativeWork, URL | Text\[\] ≈; @id\[\] ↗; CreativeWork\[\] ✓ |
| `schema:relatedLink` | Core | ✗ (WebPage) | URL | LinkRole\[\] ✗ |
| `schema:sameAs` | Core | ✓ | URL | Text\[\] ≈; @id\[\] ↗; PropertyValue\[\] ✗ |
| `schema:sdDatePublished` | Core | ✓ | Date | Date ✓ |
| `schema:spatialCoverage` | Disc | ✓ | Place | Place\[\] ✓ |
| `schema:subjectOf` | Core, DD, DS, Disc, Man | ✓ | CreativeWork, Event | Dataset ✓ |
| `schema:temporalCoverage` | Disc | ✓ | DateTime, Text, URL | Text\[\] ✓; time:ProperInterval\[\] ⊘ |
| `schema:url` | Core | ✓ | URL | URL ✓ |
| `schema:variableMeasured` | DD, Disc | ✓ | Property, PropertyValue, StatisticalVariable, Text | PropertyValue\[\] ✓ (co-typed `cdi:InstanceVariable` in DD/DS); PropertyValueSpecification\[\] ✗; @id\[\] ↗ |
| `schema:version` | Core | ✓ | Number, Text | Text ✓; Number ✓ |

#### DefinedTerm

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:identifier` | Core, DD, DS, Disc, Man | ✓ | PropertyValue, Text, URL | Text ✓; PropertyValue ✓ |
| `schema:inDefinedTermSet` | Core, DD, DS, Disc, Man | ✓ | DefinedTermSet, URL | Text ≈; @id ↗ |
| `schema:name` | Core, DD, DS, Disc, Man | ✓ | Text | Text ✓ |
| `schema:termCode` | Core, DD, DS, Disc, Man | ✓ | Text | Text ✓ |

#### EntryPoint

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:contentType` | Core | ✓ | Text | Text\[\] ✓ |
| `schema:description` | Core | ✓ | Text, TextObject | Text ✓ |
| `schema:encodingFormat` | Core | ✗ (CreativeWork, MediaObject) | Text, URL | Text ✓ |
| `schema:httpMethod` | Core | ✓ | Text | Text\[\] ✓ |
| `schema:name` | Core | ✓ | Text | Text ✓ |
| `schema:url` | Core | ✓ | URL | URL ✓ |
| `schema:urlTemplate` | Core | ✓ | Text | Text ✓ |

#### GeoCoordinates and GeoShape

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:latitude` | Disc | ✓ | Number, Text | Number ✓ |
| `schema:longitude` | Disc | ✓ | Number, Text | Number ✓ |
| `schema:box` | Disc | ✓ | Text | Text ✓ |
| `schema:line` | Disc | ✓ | Text | Text ✓ |

#### LinkRole

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:linkRelationship` | Core | ✓ | Text | Text ✓; @id ↗; DefinedTerm ✗; skos:Concept ⊘ |
| `schema:target` | Core | ✗ (Action) | EntryPoint, URL | EntryPoint ✓ |

#### MediaObject (Manifest archive member)

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:about` | Man | ✓ | Thing | @id\[\] ↗ |
| `schema:description` | Man | ✓ | Text, TextObject | Text ✓ |
| `schema:encodingFormat` | Man | ✓ | Text, URL | Text\[\] ✓ |
| `schema:name` | Man | ✓ | Text | Text ✓ |
| `schema:size` | Man | ✓ | DefinedTerm, QuantitativeValue, SizeSpecification, Text | QuantitativeValue ✓ |

#### MonetaryGrant

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:description` | Core | ✓ | Text, TextObject | Text ✓ |
| `schema:funder` | Core | ✓ | Organization, Person | @id ↗; Person ✓; Organization ✓ |
| `schema:identifier` | Core | ✓ | PropertyValue, Text, URL | PropertyValue ✓ |
| `schema:name` | Core | ✓ | Text | Text ✓ |

#### Organization and Person

| Property | Owner | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:additionalType` | Organization | ✓ | Text, URL | Text\[\] ✓; @id\[\] ↗; DefinedTerm\[\] ✗; skos:Concept\[\] ⊘ |
| `schema:alternateName` | both | ✓ | Text | Text ✓ |
| `schema:description` | both | ✓ | Text, TextObject | Text ✓ |
| `schema:identifier` | both | ✓ | PropertyValue, Text, URL | PropertyValue ✓; Text ✓ |
| `schema:name` | both | ✓ | Text | Text ✓ |
| `schema:sameAs` | both | ✓ | URL | Text\[\] ≈; @id\[\] ↗ |
| `schema:affiliation` | Person | ✓ | Organization | Organization ✓ |
| `schema:contactPoint` | Person | ✓ | ContactPoint | ContactPoint ✓ |

All in Core.

#### Place

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:additionalType` | Disc | ✓ | Text, URL | Text\[\] ✓; DefinedTerm\[\] ✗; @id\[\] ↗ |
| `schema:alternateName` | Disc | ✓ | Text | Text\[\] ✓; DefinedTerm\[\] ✗ |
| `schema:geo` | Disc | ✓ | GeoCoordinates, GeoShape | GeoCoordinates ✓; GeoShape ✓ |
| `schema:identifier` | Disc | ✓ | PropertyValue, Text, URL | Text ✓; PropertyValue ✓ |
| `schema:name` | Disc | ✓ | Text | Text ✓; DefinedTerm ✗ |

#### PropertyValue (as identifier)

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:propertyID` | CL, Core, DD, DS, Disc, Man | ✓ | Text, URL | Text ✓; @id ↗ |
| `schema:url` | CL, Core, DD, DS, Disc, Man | ✓ | URL | URL ✓; Text ≈ (Codelist, no format) |
| `schema:value` | CL, Core, DD, DS, Disc, Man | ✓ | Boolean, Number, QualitativeValue, StructuredValue, Text | Text ✓ |

#### PropertyValue (as variableMeasured)

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:alternateName` | DD, DS, Disc | ✓ | Text | Text\[\] ✓ |
| `schema:description` | DD, DS, Disc | ✓ | Text, TextObject | Text ✓ |
| `schema:maxValue`, `schema:minValue` | DD, DS, Disc | ✓ | Number | Number ✓ |
| `schema:measurementTechnique` | DD, DS, Disc | ✓ | DefinedTerm, MeasurementMethodEnum, Text, URL | Text ✓; @id ↗; DefinedTerm ✓ |
| `schema:name` | DD, DS, Disc | ✓ | Text | Text ✓ |
| `schema:propertyID` | DD, DS, Disc | ✓ | Text, URL | Text\[\] ✓; @id\[\] ↗; DefinedTerm\[\] ✗ |
| `schema:unitCode` | DD, DS, Disc | ✓ | Text, URL | Text ✓; @id ↗; DefinedTerm ✗ |
| `schema:unitText` | DD, DS, Disc | ✓ | Text | Text ✓ |
| `schema:url` | DD, DS, Disc | ✓ | URL | URL ✓; CreativeWork ✗ |

When the variable is typed `schema:PropertyValueSpecification` instead, `minValue`, `maxValue`, `description` and `name` stay in domain, but `propertyID`, `unitCode`, `unitText` and `measurementTechnique` do not: their domains don't include PropertyValueSpecification.

#### PropertyValueSpecification (query input)

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:description` | Core | ✓ | Text, TextObject | Text ✓ |
| `schema:valueName` | Core | ✓ | Text | Text ✓ |
| `schema:valuePattern` | Core | ✓ | Text | Text ✓ |
| `schema:valueRequired` | Core | ✓ | Boolean | Boolean ✓ |

#### QuantitativeValue

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:unitText` | Man | ✓ | Text | Text ✓ |
| `schema:value` | Man | ✓ | Boolean, Number, QualitativeValue, StructuredValue, Text | Number ✓ |

#### Role

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:contributor` | Core | ✗ formally; valid under the Role pattern | Organization, Person | @id ↗; Person ✓; Organization ✓ |
| `schema:roleName` | Core | ✓ | Text, URL | Text ✓; @id ↗; DefinedTerm ✗; skos:Concept ⊘ |

#### WebAPI

| Property | Profiles | Domain | schema.org range | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `schema:documentation` | Core | ✓ | CreativeWork, URL | Text ≈; CreativeWork ✓ |
| `schema:potentialAction` | Core, DD | ✓ | Action | Action\[\] ✓ |
| `schema:serviceType` | Core | ✓ (via Service) | GovernmentBenefitsType, Text | Text ✓; DefinedTerm ✗ |
| `schema:termsOfService` | Core | ✓ (via Service) | Text, URL | Text ✓; CreativeWork ✗ |

### Non-schema.org owners of schema.org properties

Schema.org properties whose domain is `Thing` (`name`, `description`, `url`, `identifier`, `subjectOf`, `additionalType`, `sameAs`) fit any resource. The others assume a CreativeWork.

| Owner | Property | Profiles | Domain | CDIF alternatives |
| --- | --- | --- | --- | --- |
| `skos:ConceptScheme` | `schema:identifier` | CL, DD, DS | ✓ (Thing) | Text ✓; PropertyValue ✓ |
| `skos:ConceptScheme` | `schema:url` | CL, DD, DS | ✓ (Thing) | URL ✓ |
| `skos:ConceptScheme` | `schema:subjectOf` | CL, CS, DD, DS | ✓ (Thing) | Dataset ✓ |
| `skos:ConceptScheme` | `schema:dateModified` | CL, DD, DS | ✗ (CreativeWork) | Text ≈ |
| `skos:ConceptScheme` | `schema:license` | CL, DD, DS | ✗ (CreativeWork) | Text\[\] ≈; @id\[\] ↗ |
| `skos:ConceptScheme` | `schema:conditionsOfAccess` | CL, DD, DS | ✗ (CreativeWork) | Text\[\] ✓ |
| `skos:ConceptScheme` | `schema:version` | CS | ✗ (CreativeWork) | Text ✓; Number ✓ |
| `cdif:Reference` | `schema:name`, `schema:description`, `schema:url` | DD, DS | ✓ (Thing) | Text / URL ✓ |
| `cdif:EnumerationDomain` | `schema:name` | DD, DS | ✓ (Thing) | Text ✓ |
| `time:ProperInterval` | `schema:description` | Disc | ✓ (Thing) | Text ✓ |
| Manifest resource part (CreativeWork subtypes by regex) | `about`, `description`, `encodingFormat`, `name`, `url` | Man | ✓ | @id\[\] ↗; Text ✓; Text\[\] ✓; Text ✓; Text ≈ |

## Deviations and recommendations

schema.org's `domainIncludes`/`rangeIncludes` are recommendations, not constraints, so none of the deviations below makes a record invalid. They matter because harvesters and validators built for schema.org (Google Dataset Search, the Schema.org validator, the ESIP science-on-schema.org tools) follow these declarations, and an out-of-range value is often dropped or flagged.

### Grouped deviations

| Pattern | Where | Uses | Suggestion |
| --- | --- | --- | --- |
| `DefinedTerm` where the range is Text/URL | `additionalType` (Dataset, Organization, Place), `propertyID`, `unitCode`, `roleName`, `linkRelationship`, `serviceType`, Place `name` and `alternateName` | 10 | Keep it as a documented CDIF extension, and recommend `{@id}` (URL) as the interoperable form. Where possible, propose `DefinedTerm` for these ranges to schema.org: `measurementTechnique` and `keywords` already have it. For Place `name`/`alternateName` drop it; a name is a string |
| `CreativeWork` (labelled link) where the range is Text | `conditionsOfAccess`, `termsOfService`, PropertyValue `url` | 3 | For PropertyValue `url`, allow only URL. For the other two, accept the deviation or move the link into `license` / `publishingPrinciples`, whose range includes CreativeWork |
| Wrong property for the domain | `relatedLink` on Dataset (WebPage only, range URL); `encodingFormat` on EntryPoint (use `encodingType`); `target` on LinkRole (`target` belongs to Action) | 3 | Replace `relatedLink`/LinkRole with `schema:isBasedOn`, `schema:citation` or `dcat:qualifiedRelation`, or apply the Role pattern correctly (LinkRole wrapping a `relatedLink` URL). Rename `encodingFormat` → `encodingType` on EntryPoint |
| Out-of-range class | `distribution` → WebAPI (range DataDownload); `sameAs` → PropertyValue (range URL); `variableMeasured` → PropertyValueSpecification | 3 | Use `schema:potentialAction` or `schema:offers`/`provider` for services, or type the access point as DataDownload + WebAPI. Restrict `sameAs` to URLs. Allow PropertyValueSpecification only for the protocol use case, and document that `propertyID`/`unitCode` are then out of domain |
| Role pattern | `contributor` → Role → `contributor` | 1 | Valid per schema.org's Role documentation; no change |
| Non-schema.org values | `skos:Concept` (6 properties), `time:ProperInterval` (`temporalCoverage`), `@list` (`creator`) | 8 | Fine for RDF consumers. For schema.org-only consumers, also allow the plain form (Text/URL for concepts, an ISO 8601 interval string for time) and keep `@list` optional |
| CreativeWork-domain properties on `skos:ConceptScheme` | `dateModified`, `license`, `conditionsOfAccess`, `version` | 4 | Add `schema:DefinedTermSet` (a CreativeWork) as a co-type of the scheme, or use `dcterms:modified` / `dcterms:license`. The schema.org properties then fall in domain |
| Not a schema.org property | `schema:query-input` | 1 | It is the schema.org `-input` annotation convention, not a vocabulary term. Document it as such, or model the parameters with `schema:PropertyValueSpecification` under `schema:object` |
| Strings for URL/Date ranges without `format` | `dateModified`, `datePublished`, `license`, `sameAs`, `publishingPrinciples`, `inDefinedTermSet`, PropertyValue `url` (Codelist), Manifest part `url` | 8 | Add `format: uri` / `date` / `date-time` in the schemas so the values match the declared range |

### Alternatives per class in brief

- **Agents (Person, Organization)** are always offered as inline object **or** `{@id}`, consistently across `creator`, `contributor`, `publisher`, `provider`, `maintainer` and `funder`. The exception is `maintainer`, which lacks the `{@id}` option, and `affiliation`, which lacks it too.
- **Concept-like values** follow a common union, `cdifConceptOrTermOrString` (Text | `{@id}` | DefinedTerm | `skos:Concept`), wherever schema.org expects Text/URL or DefinedTerm. Place `name`/`alternateName` and `serviceType` use a reduced Text | DefinedTerm form.
- **Link-like values** follow the union Text | `{@id}` | labelled-link CreativeWork (+ DCAT relationship) for `license`, `conditionsOfAccess` and `publishingPrinciples`, and Text | CreativeWork for `documentation` and `termsOfService`.
- **Identifiers** are always Text | PropertyValue, which matches the range exactly, except `sameAs` (which adds PropertyValue) and `DataCatalog`/`MonetaryGrant` `identifier` (PropertyValue only).
