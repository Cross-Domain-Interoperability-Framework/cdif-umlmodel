# Schema comparison: populated rows vs the CDIF 1.1 JSON Schemas

262 Profile selection rows compared (all profiles except cdifDataStructure). **60 rows diverge (73 findings)**; another 20 properties appear only in the schemas. Each diverging row now carries the schema facts in *Schema text (as found)* and the finding in *Issue / divergence*, and has status `open`. Workbook: 0 problems, 201 open rows.

## Main themes (for the authors)

1. **Nested `required` is missing in the schema.** The IG says required, the schema has it optional: `spdx:algorithm`/`spdx:checksumValue` (Core, Manifest), `schema:target`/`schema:linkRelationship` on LinkRole, `schema:url` on the link EntryPoint (D33 requires it), `time:inTimePosition`, `cdif:isRequired` on PhysicalMapping, `schema:value` on QuantitativeValue. These look like schema omissions.
2. **The schema is stricter than the IG.** `cdif:references` on EnumerationDomain, `cdif:locator`, `cdif:for` and `cdif:statistic` on CategoryStatistics, `cdif:hasStatistics`, `schema:encodingFormat` on MediaObject (Manifest). Should the IG text be tightened? `schema:box` and `schema:line` (1..1) come from separate GeoShape branches that each require their own key, so they are probably not real divergences.
3. **Single vs repeatable.** The IG says single where the schema allows arrays: `schema:distribution`, `schema:license`, `cdif:statistics`, `cdif:hasPhysicalMapping`, `cdif:appliesTo`, `cdif:displayLabel`, `cdif:uses`. In Data Description, `schema:variableMeasured` is 1..1 in the IG and 1..* in the schema, which is almost certainly an IG reading error. In the other direction, the IG allows repeats where the schema has one value: `schema:creator`, `schema:termsOfService`, `schema:geo`, `geosparql:hasGeometry`, `geosparql:asWKT`, `cdif:takesSubstantiveValuesFrom` and all SKOS language-tagged labels. For the labels the IG is right: one value per language is the D22 *unique per language* rule.
4. **Value types.** The schema also allows a DefinedTerm/concept object for `cdif:function`, `cdif:platformType`, `cdif:uses` and Place `schema:name`, and a RepresentedVariable object for `cdif:uses`. The workbook says String. The OWL-Time IRIs (`time:hasTRS`, `time:intervalStartedBy/FinishedBy`) are plain strings in the schema. That matches `common:Resource` only if the @context coerces them to `@id`. `geosparql:asWKT` is a typed-literal object in the schema.
5. **The ConceptScheme schema lacks the Codelist metadata.** The IG lists identifier, dateModified (both required), license, conditionsOfAccess, url and creator on the scheme. The Codelist schema has all of these except creator; the ConceptScheme schema has none of them. `skos:altLabel` and `skos:topConceptOf` on Concept are in neither schema.
6. **Schema-only properties.**
   - On cdi:InstanceVariable, the DD schema co-types InstanceVariable with PropertyValue and gives it all the Discovery PropertyValue keys. In the workbook, cdi:InstanceVariable neither specializes cdif:VariableMeasured nor lists those keys. This needs a modelling decision (a generalization or the D44 co-type).
   - The DD schema has both `cdif:uses` and `cdif:isDefinedBy_RepresentedVariable` on InstanceVariable. This overlaps with D03.
   - Others: `schema:contentSize`, `cdif:characterSet`, `cdif:fingerprint` on DataDownload; `dcat:hadRole`, `dcterms:relation` on the Reference/LabeledLink; `schema:subjectOf`, `schema:version`, `skos:notation` on ConceptScheme.

Notation: schema `min..max` is 1 if the property is in `required` (including `allOf` required lists) and `*` if `type: array`. "one of a required group" marks a property inside an `anyOf` of required lists (e.g. license | conditionsOfAccess); that is a rule, not a cardinality. `$Name` is a `$defs` reference, `{type}` an inline object with that @type, and `@id` a reference object.

## cdifCore (10 divergences)

### Cardinality (9)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `cdif:LinkEntryPoint` | `schema:url` | 1..1 | `URI` | 0..1 string:uri |
| `schema:Dataset` | `schema:creator` | 0..* | `cdif:Agent` | 0..1 {object} |
| `schema:Dataset` | `schema:distribution` | 0..1 | `cdif:Distribution` | 0..* (one of a required group) {schema:DataDownload} \| {schema:WebAPI} |
| `schema:Dataset` | `schema:license` | 0..1 | `cdif:LabeledLinkOrString` | 0..* (one of a required group) string \| @id \| $Reference |
| `schema:LinkRole` | `schema:linkRelationship` | 1..1 | `cdif:DefinedTermOrString` | 0..1 $cdifConceptOrTermOrString |
| `schema:LinkRole` | `schema:target` | 1..1 | `cdif:LinkEntryPoint` | 0..1 {schema:EntryPoint} |
| `schema:WebAPI` | `schema:termsOfService` | 1..* | `cdif:LabeledLinkOrString` | 1..1 string \| $Reference |
| `spdx:Checksum` | `spdx:algorithm` | 1..1 | `String` | 0..1 string |
| `spdx:Checksum` | `spdx:checksumValue` | 1..1 | `String` | 0..1 string |

### In the IG, not in the schema (1)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `cdif:CatalogRecord` | `schema:description` | 0..1 | `String` | not in the schema |

### In the schema, not in the IG

| Class | Schema-only properties |
|---|---|
| `schema:DataDownload` | schema:contentSize |
| `cdif:LabeledLink` | dcat:hadRole, dcterms:relation |

## cdifDiscovery (11 divergences)

### Cardinality (6)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `schema:GeoShape` | `schema:box` | 0..1 | `String` | 1..1 string |
| `schema:GeoShape` | `schema:line` | 0..1 | `String` | 1..1 string |
| `schema:Place` | `geosparql:hasGeometry` | 0..* | `sf:SimpleFeature` | 0..1 (one of a required group) {object} |
| `schema:Place` | `schema:geo` | 0..* | `cdif:GeoCoordinatesOrGeoShape` | 0..1 (one of a required group) {schema:GeoCoordinates} \| {schema:GeoShape} |
| `sf:SimpleFeature` | `geosparql:asWKT` | 1..* | `String` | 0..1 {geosparql:wktLiteral} |
| `time:Instant` | `time:inTimePosition` | 1..1 | `time:TimePosition` | 0..1 {time:TimePosition} |

### Value type (5)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `schema:Place` | `schema:name` | 0..1 | `String` | 0..1 (one of a required group) string \| $DefinedTerm |
| `sf:SimpleFeature` | `geosparql:asWKT` | 1..* | `String` | 0..1 {geosparql:wktLiteral} |
| `time:ProperInterval` | `time:intervalFinishedBy` | 0..1 | `common:Resource` | 0..1 (one of a required group) string:uri |
| `time:ProperInterval` | `time:intervalStartedBy` | 0..1 | `common:Resource` | 0..1 (one of a required group) string:uri |
| `time:TimePosition` | `time:hasTRS` | 1..1 | `common:Resource` | 1..1 string |

## cdifDataDescription (17 divergences)

### Cardinality (14)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `cdi:CategoryStatistics` | `cdif:for` | 0..1 | `skos:Concept` | 1..1 {cdi:Category} \| @id |
| `cdi:CategoryStatistics` | `cdif:statistic` | 0..1 | `cdi:Statistic` | 1..* {object} |
| `cdi:InstanceVariable` | `cdif:takesSubstantiveValuesFrom` | 0..* | `cdi:SubstantiveValueDomain` | 0..1 {cdif:SubstantiveValueDomain} \| @id |
| `cdi:InstanceVariable` | `cdif:uses` | 0..1 | `String` | 0..* $cdifConceptOrTermOrString \| {cdi:RepresentedVariable} |
| `cdi:Statistics` | `cdif:appliesTo` | 0..1 | `cdi:InstanceVariable` | 0..* $CdifInstanceVariable \| @id |
| `cdi:Statistics` | `cdif:statistic` | 0..* | `cdi:Statistic` | 1..* {object} |
| `cdi:StatisticsCollection` | `cdif:hasStatistics` | 0..* | `cdi:Statistics` | 1..* $Statistics \| @id |
| `cdif:EnumerationDomain` | `cdif:references` | 0..1 | `skos:ConceptScheme` | 1..1 {skos:ConceptScheme} \| @id |
| `cdif:LocatorMapping` | `cdif:locator` | 0..1 | `String` | 1..1 string |
| `cdif:PhysicalMapping` | `cdif:isRequired` | 1..1 | `Boolean` | 0..1 boolean |
| `cdif:TextMapping` | `cdif:displayLabel` | 0..1 | `String` | 0..* string |
| `schema:DataDownload` | `cdif:hasPhysicalMapping` | 0..1 | `cdif:PhysicalMappingOrTextMappingOrLocatorMapping` | 0..* $CdifPhysicalMapping \| {cdif:TextMapping} \| {cdif:LocatorMapping} |
| `schema:Dataset` | `cdif:statistics` | 0..1 | `cdif:StatisticsOrCategoryStatisticsOrStatisticsCollection` | 0..* $Statistics \| $CategoryStatistics \| $StatisticsCollection \| @id |
| `schema:Dataset` | `schema:variableMeasured` | 1..1 | `cdif:VariableMeasuredOrInstanceVariable` | 1..* @id \| {object} \| $CdifInstanceVariable |

### Value type (3)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `cdi:InstanceVariable` | `cdif:function` | 0..* | `String` | 0..* $cdifConceptOrTermOrString |
| `cdi:InstanceVariable` | `cdif:platformType` | 0..1 | `String` | 0..1 $cdifConceptOrTermOrString |
| `cdi:InstanceVariable` | `cdif:uses` | 0..1 | `String` | 0..* $cdifConceptOrTermOrString \| {cdi:RepresentedVariable} |

### In the schema, not in the IG

| Class | Schema-only properties |
|---|---|
| `schema:DataDownload` | cdif:characterSet, cdif:fingerprint |
| `cdi:InstanceVariable` | cdif:isDefinedByRepresentedVariable, schema:alternateName, schema:description, schema:maxValue, schema:measurementTechnique, schema:minValue, schema:name, schema:propertyID, schema:unitCode, schema:unitText, schema:url |

## cdifManifest (6 divergences)

### Cardinality (6)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `schema:Dataset` | `schema:distribution` | 0..1 | `cdif:Distribution` | 0..* {object} |
| `schema:Dataset` | `schema:subjectOf` | 1..1 | `cdif:CatalogRecord` | 0..1 {object} |
| `schema:MediaObject` | `schema:encodingFormat` | 0..* | `String` | 1..* string |
| `schema:QuantitativeValue` | `schema:value` | 1..1 | `Decimal` | 0..1 number |
| `spdx:Checksum` | `spdx:algorithm` | 1..1 | `String` | 0..1 string |
| `spdx:Checksum` | `spdx:checksumValue` | 1..1 | `String` | 0..1 string |

## cdifCodelist (12 divergences)

### Cardinality (8)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `skos:Concept` | `skos:definition` | 1..* | `cdif:LangStringOrString` | 0..1 string \| $LanguageTaggedValue |
| `skos:Concept` | `skos:inScheme` | 1..* | `skos:ConceptScheme` | 0..1 @id |
| `skos:Concept` | `skos:notation` | 0..* | `String` | 0..1 string |
| `skos:Concept` | `skos:note` | 0..* | `cdif:LangStringOrString` | 0..1 string \| $LanguageTaggedValue |
| `skos:Concept` | `skos:prefLabel` | 1..* | `cdif:LangStringOrString` | 1..1 string \| $LanguageTaggedValue |
| `skos:ConceptScheme` | `skos:definition` | 0..* | `cdif:LangStringOrString` | 0..1 string |
| `skos:ConceptScheme` | `skos:note` | 0..* | `cdif:LangStringOrString` | 0..1 string |
| `skos:ConceptScheme` | `skos:prefLabel` | 1..* | `cdif:LangStringOrString` | 1..1 string |

### In the IG, not in the schema (4)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `skos:Concept` | `skos:altLabel` | 0..* | `cdif:LangStringOrString` | not in the schema |
| `skos:Concept` | `skos:topConceptOf` | 0..* | `skos:ConceptScheme` | not in the schema |
| `skos:ConceptScheme` | `schema:creator` | 0..* | `cdif:Agent` | not in the schema |
| `skos:ConceptScheme` | `skos:altLabel` | 0..* | `cdif:LangStringOrString` | not in the schema |

### In the schema, not in the IG

| Class | Schema-only properties |
|---|---|
| `skos:ConceptScheme` | schema:subjectOf |

## cdifConceptScheme (17 divergences)

### Cardinality (9)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `skos:Concept` | `skos:definition` | 1..* | `cdif:LangStringOrString` | 0..1 string \| $LanguageTaggedValue |
| `skos:Concept` | `skos:inScheme` | 1..* | `skos:ConceptScheme` | 0..1 @id |
| `skos:Concept` | `skos:notation` | 0..* | `String` | 0..1 string |
| `skos:Concept` | `skos:note` | 0..* | `cdif:LangStringOrString` | 0..1 string \| $LanguageTaggedValue |
| `skos:Concept` | `skos:prefLabel` | 1..* | `cdif:LangStringOrString` | 1..1 string \| $LanguageTaggedValue |
| `skos:ConceptScheme` | `skos:altLabel` | 0..* | `cdif:LangStringOrString` | 0..1 string \| $LanguageTaggedValue |
| `skos:ConceptScheme` | `skos:definition` | 0..* | `cdif:LangStringOrString` | 1..1 string \| $LanguageTaggedValue |
| `skos:ConceptScheme` | `skos:note` | 0..* | `cdif:LangStringOrString` | 0..1 string \| $LanguageTaggedValue |
| `skos:ConceptScheme` | `skos:prefLabel` | 1..* | `cdif:LangStringOrString` | 1..1 string \| $LanguageTaggedValue |

### In the IG, not in the schema (8)

| Class | Property | IG | IG value type | Schema (as found) |
|---|---|---|---|---|
| `skos:Concept` | `skos:altLabel` | 0..* | `cdif:LangStringOrString` | not in the schema |
| `skos:Concept` | `skos:topConceptOf` | 0..* | `skos:ConceptScheme` | not in the schema |
| `skos:ConceptScheme` | `schema:conditionsOfAccess` | 0..* | `String` | not in the schema |
| `skos:ConceptScheme` | `schema:creator` | 0..* | `cdif:Agent` | not in the schema |
| `skos:ConceptScheme` | `schema:dateModified` | 1..1 | `String` | not in the schema |
| `skos:ConceptScheme` | `schema:identifier` | 1..1 | `cdif:IdentifierOrString` | not in the schema |
| `skos:ConceptScheme` | `schema:license` | 0..* | `cdif:ResourceOrString` | not in the schema |
| `skos:ConceptScheme` | `schema:url` | 0..1 | `URI` | not in the schema |

### In the schema, not in the IG

| Class | Schema-only properties |
|---|---|
| `skos:ConceptScheme` | schema:subjectOf, schema:version, skos:notation |
