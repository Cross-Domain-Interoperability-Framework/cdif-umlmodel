# CDIF 1.1 Profile JSON Schemas – Review Report

Nov 21, 2026 · @Joachim Wackerow

## Summary

All seven schemas are valid JSON Schema 2020-12 and have no dangling or unused `$ref`s, but several constraints don't do what their descriptions say. On top of that, the same DDI-CDI classes are modelled with different vocabularies in different profiles.

**Scope.** `cdifCore`, `cdifDiscovery`, `cdifManifest`, `cdifDataDescription`, `cdifDataStructure`, `cdifConceptScheme` and `CDIFCodelistProfile` (the `*StructuredSchema.json` files from the 1.1 zip, 587 KB in total).

**Method.** Each schema was checked against the 2020-12 metaschema with Python `jsonschema` 4.26. A custom linter then checked defaults, combinators, `contains`/`items` interplay, `@type` enforcement, prefixes and typos. Every class was extracted by its `@type` constraint and diffed across profiles. 24 probe instances confirmed the behavioural findings; each probe result is cited below as "probe: VALID" or "probe: invalid".

**Most important findings**

1. **Constraints that never run.** In `cdifManifest` the archive-part `anyOf` has an empty `{}` branch, so none of the Tabular or Data Cube rules are checked (probe: a part with `csvw:delimiter: 5` and both `isDelimited` and `isFixedWidth` set to true is VALID). In `cdifDataStructure`, a `LongDataStructure` that is also typed `cdi:DataStructure` skips all Long-specific rules.
2. **One class, two vocabularies.** `cdi:TabularTextDataSet` uses DDI-CDI properties (`cdi:delimiter`, `cdi:hasHeader`, `cdi:trim` = Both/End/Neither/Start) in Data Description, but CSVW properties (`csvw:delimiter`, `csvw:header`, `csvw:trim` = true/false/start/end) in Manifest. Since both schemas are open-world, each one silently ignores the other's properties.
3. **Descriptions that don't match the constraints.** Examples: `cdif:physicalDataType` is "required" (it isn't), Codelist `skos:prefLabel` "may be language-tagged" (only plain strings pass), `@context` "may be an array" (only objects pass), DataStructure "conforms to data\_structure/1.0" (the const is 1.1), and `fileSize`/`fileSizeUofM` are announced but never defined.
4. **The extension schemas don't include core.** Discovery, Manifest, Data Description and Data Structure never `$ref` or `allOf` `cdifCore`, so `{}` is a valid Discovery record. Composition is left to an external resolver, which (by its own descriptions) loses cross-file `$ref`s and some `@type` constraints.
5. **Namespaces and naming drift.** The same concept appears under several IRIs: `schema:identifier` / `cdi:identifier` / `cdif:identifier`, `schema:name` / `cdif:name`, `cdi:simpleUnitOfMeasure` / `cdif:simpleUnitOfMeasure`. Range-suffixed properties such as `cdif:isDefinedBy_Variable`, `_RepresentedVariable` and `_DescriptorVariable` add more. The prefixes `cdif`, `csvw`, `xsd`, `bios` and (mostly) `time` are never declared in any `@context`.

## Level 1 – JSON Schema correctness

The schemas are syntactically valid; the problems are constraints that are vacuous, unenforced, self-contradicting or mistyped. Findings are ordered by impact. "Probe" means a test instance was run against the schema.

### 1.1 Constraints that are vacuous or bypassable

| # | Where | Problem | Improvement |
| --- | --- | --- | --- |
| A1 | Manifest `schema:distribution[].schema:hasPart[]` → `allOf[1].anyOf` | Branch `[2]` is `{}`, so the `anyOf` always passes. The Data Cube and Tabular branches (including the `isDelimited`/`isFixedWidth` `oneOf` and the required `cdif:hasPhysicalMapping`) are never enforced. Probe: VALID. | Dispatch on type: `if {@type contains cdi:TabularTextDataSet} then {$ref Tabular}`, and the same for `cdi:StructuredDataSet`. Remove the `{}` branch. |
| A2 | Manifest Data Cube branch | Has no `required`, so it matches any object with a matching `@type`. `allOf` wraps a single `contains`. | Fold this into the if/then from A1. Require `cdif:hasPhysicalMapping` if that is intended. |
| A3 | DataStructure `then.anyOf` and `cdi:isStructuredBy.anyOf` | Branch `[0]` (`cdi:DataStructure`) accepts any instance whose `@type` contains `cdi:DataStructure`. A Long, Wide or Dimensional structure that also states its superclass (normal RDF practice) passes through `[0]` and skips its own rules. Probe: a Long structure without descriptor or value components but also typed DataStructure is VALID; typed Long only, it is invalid. | Use `if/then` per subtype, or make the base branch `not: {contains: {enum: [Long, Wide, Dimensional]}}`. |
| A4 | DataDescription `cdif:hasPhysicalMapping` items | `anyOf [CdifPhysicalMapping, TextMapping, LocatorMapping]`: the base already accepts `@type` cdif:TextMapping/LocatorMapping, so the subtype rules are optional. Probe: a `LocatorMapping` without `cdi:locator` is VALID. | Same pattern: `if @type contains cdif:LocatorMapping then required [cdi:locator]`. Restrict the base to `cdif:PhysicalMapping`. |
| A5 | `@type` with `contains` but `@type` not `required` | 46 occurrences, e.g. Core WebAPI distribution, `potentialAction`, `relatedLink`, Discovery `spatialCoverage`, `temporalCoverage`, Manifest `hasPart`, Codelist root. `contains` only applies when `@type` is present, so an untyped object passes. Probe: a WebAPI distribution without `@type` is VALID. | Add `"required": ["@type"]` wherever `@type` carries the class discrimination. That is the only way `anyOf` branches can be told apart. |
| A6 | DataDescription root | `required: [schema:variableMeasured]` plus `if variableMeasured.minItems 1 then conformsTo data_description/1.1`. An empty array satisfies `required` but not the `if`, so no conformance is demanded. Probe: VALID. | Put `minItems: 1` on the property and make the `conformsTo` `contains` unconditional. |
| A7 | DataStructure `else` | Description: "must … attach the structure to a distribution". Nothing requires `cdi:isStructuredBy`. Probe: VALID. | `schema:distribution: {contains: {required: [cdi:isStructuredBy]}}`. |
| A8 | AttributeComponent `cdi:qualifies` | Inline items must be typed with the abstract `cdi:DataStructureComponent`, so a qualifying `cdi:MeasureComponent` is rejected. Probe: invalid. | `anyOf` the concrete component `$defs` plus `ObjectReference`. |
| A9 | LongDataStructure | `minContains/maxContains` uses `$ref` component schemas, so components given as `{@id}` references never count. A Long structure can therefore only use inline components, while Wide and Data Structure accept references. | Either document this or allow references and enforce the cardinalities in SHACL. |

### 1.2 Descriptions that contradict the constraint

| # | Where | Description says | Schema does |
| --- | --- | --- | --- |
| B1 | Codelist `skos:prefLabel` (root; copied into DD/DS) | string, language-tagged value or array | `type: string` only (probe: invalid) |
| B2 | `cdifConcept.@context`, ConceptScheme `@context` | object or array | `type: object` only (probe: invalid). The `Concept` def in DD/DS does allow arrays. |
| B3 | DataDescription root and `variableMeasured[]` | adds a `cdif:physicalDataType` requirement | not required anywhere (probe: VALID) |
| B4 | DataDescription root | describes `fileSize`, `fileSizeUofM` | properties not defined |
| B5 | DataStructure root | "declare conformance to cdif/data\_structure/1.0" and "$defs DataStructure / Dimensional / Long / Wide" | const is `…/1.1`; the four variants are duplicated inline (in `then` and in `isStructuredBy`), not in `$defs` |
| B6 | Discovery root | "thin wrapper that composes cdifCore" | no `$ref` or `allOf` to core (probe: `{}` is VALID) |
| B7 | Core `@type` | "applicable to any resource type … Default is schema:Dataset" | `contains: const schema:Dataset` makes Dataset mandatory, so the other 11 enum values can only appear next to it. `items.enum` also bans any non-schema.org type (e.g. `dcat:Dataset`). |
| B8 | CdifInstanceVariable `@type` | "must include both schema:PropertyValue and cdi:InstanceVariable" | `schema:PropertyValueSpecification` is accepted instead of PropertyValue |
| B9 | DimensionalDataStructure | "described by dimension, measure and attribute components" | also allows `IdentifierComponent`; does not require any `DimensionComponent` (probe: VALID with only an identifier) |
| B10 | Discovery `temporalCoverage[1].@context` | "must exactly match" | `additionalProperties: true` |
| B11 | Core `schema:creator` | ordered `@list` of agents | `{}` is valid (probe); `@list` not required; a plain array of Persons is rejected |

### 1.3 Smaller issues

- **`default` with the wrong type.** 23 `@type` properties are `type: array` with a string `default` (e.g. `"schema:Dataset"`). Use `["schema:Dataset"]` or drop the default.
- **`default: "missing"`.** Found on `schema:url` (Codelist) and `schema:description` (variableMeasured), 11 occurrences. That is a sentinel value, not a default; remove it.
- **No-op keywords.** `minItems: 0` (4×, Core). Single-branch `anyOf` (Core `Organization.@type.items`). Single-branch `allOf` around one `contains` (6×).
- **`contains` rejects a form that `items` allows.** `subjectOf.schema:additionalType` lets items be plain strings, but `contains` needs `{@id: dcat:CatalogRecord}`, so `["dcat:CatalogRecord"]` fails (probe). Drop the string branch, or accept both forms in `contains`.
- **No `format` on dates.** `schema:dateModified` and `datePublished` have none (probe: `"yesterday"` is VALID), while `sdDatePublished` uses `format: date`. Use `anyOf [{format: date}, {format: date-time}]` everywhere. Remember that `format` is annotation-only unless validators enable it.
- **Literal checks are missing.** No pattern on `@language` (BCP 47), `schema:box`/`schema:line`, MIME types, `spdx:algorithm`. `LanguageTaggedValue` has no `additionalProperties: false`, so `@value` + `@type` + `@language` (illegal JSON-LD) passes.
- **Mixed `oneOf`/`anyOf`.** `oneOf` is used only for `termsOfService`/`documentation` and the delimiter switch. Both are correct but inconsistent with the rest; prefer `anyOf` unless exclusivity is the point.
- **Unprefixed properties.** `countRows`/`countColumns` (Manifest Tabular) have no prefix, so JSON-LD expansion drops them.
- **Copy-paste.** The DataDescription `@context` description says "for discovery and data description" and repeats Discovery's prefixes (`geosparql`, `dqv`) instead of the ones DD uses (`cdif`, `csvw`, `xsd`).
- **Typos.** Becasue (3×), resoruce, servcie, defintion, orginator, "Uset", Minimima, liguistic (7×), prsent (2×).

### 1.4 Structural hints

1. **Generate composed schemas properly.** Ship each profile as `allOf: [{$ref: cdifCore.json}, {extension}]` with `$id`s, or have the resolver bundle cross-file `$ref`s into `$defs` (2020-12 bundling) instead of inlining. Right now the codelist schema is inlined 6 times into Data Description, and `cdifConceptOrTermOrString` exists in two shapes.
2. **Give every file an `$id`** (e.g. `https://w3id.org/cdif/schema/1.1/core.json`) and a `version`, and use `$anchor`s for shared defs.
3. **Use one discriminator pattern everywhere:** `if: {properties: {@type: {contains: {const: X}}}, required: [@type]}, then: {$ref: X}`. That fixes A1–A5 at once.
4. **Add a negative test suite.** The 24 probes used here are a good start: one invalid instance per described rule.

## Level 2 – Semantic inconsistencies and flaws

The biggest semantic risk is not wrong types but parallel ways of saying the same thing. Different profiles (and sometimes the same record) can state one fact under different IRIs, so RDF consumers see different, unrelated triples.

### 2.1 Namespace and vocabulary drift

- **One concept, several IRIs.** `identifier`: `schema:identifier` (Core, DefinedTerm), `cdi:identifier` (components, RepresentedVariable, UnitType), `cdif:identifier` (EnumerationDomain). `name`: `schema:name` (InstanceVariable, EnumerationDomain) and `cdif:name` (an array on RepresentedVariable, MeasureComponent, DescriptorVariable). `simpleUnitOfMeasure`: `cdi:` on RepresentedVariable but `cdif:` on InstanceVariable, even though both stand for the same DDI-CDI attribute. `description`: `schema:description`, `cdi:description` (ValueAndConceptDescription) and `cdif:descriptiveText`. `definition`: `skos:definition` and `cdif:definition`. **Suggestion:** for each DDI-CDI attribute, pick one IRI (prefer `cdi:` when CDIF keeps DDI-CDI semantics, `cdif:` only when the meaning is changed) and publish an alignment table with `owl:equivalentProperty` / `rdfs:subPropertyOf` axioms.
- **`cdi:` terms CDIF has coined itself.** `cdi:has_PrimaryKey` points to a `cdif:PrimaryKey`. `cdi:has_DataStructureComponent` and `cdi:indexes` reuse DDI-CDI *JSON key* names, but with the `cdi:` prefix they expand to `…/DDI-CDI/1.0/RDF/has_DataStructureComponent`. Check that these IRIs actually exist in the DDI-CDI 1.0 ontology; the DDI-CDI JSON-LD context maps its short keys to its own property IRIs. CDIF should not mint terms in the `cdi:` namespace.
- **Range-suffixed property names.** `cdif:isDefinedBy`, `_Variable`, `_RepresentedVariable`, `_DescriptorVariable`; `cdif:has_Statistics`, `has_CategoryStatistics`; `cdif:uses` and `uses_Concept`; `cdif:formats_InstanceVariable`. These carry UML association-end names into RDF. A consumer can't ask "what is X defined by?" without listing every variant. **Suggestion:** one property per association, with a typed range (`rdfs:range` / SHACL `sh:or`). If the suffix stays, declare each as `rdfs:subPropertyOf` the generic one.
- **Undeclared prefixes.** No schema requires or declares `cdif`, `csvw`, `xsd`, `bios`, `ada`, or (outside one temporalCoverage branch) `time`. Core requires only `schema`, `dcterms`, `dcat` and `prov`, and leaves `spdx` optional even though `spdx:checksum` is used. **Suggestion:** publish one normative CDIF JSON-LD context (a URL) and require it in `@context`, instead of asserting individual prefixes with `const`.
- **`xsd:*` values are strings.** `cdif:recommendedDataType: ["xsd:string"]` becomes a literal, not the datatype IRI, unless the context sets `@type: @vocab`/`@id` for that property. The same applies to `time:intervalStartedBy`, `time:hasTRS`, `dcterms:relation`, `schema:propertyID` and `inDefinedTermSet` given as strings. Either coerce them in the context or use `{@id}`.

### 2.2 Duplicate ways to state the same fact

| Fact | Ways offered | Suggestion |
| --- | --- | --- |
| File size | `schema:contentSize` (string, Core) · `schema:size` QuantitativeValue (Manifest parts) · `fileSize`/`fileSizeUofM` (DD, described only) | One property: `schema:contentSize` as a byte count, or a QuantitativeValue with `unitCode` |
| Checksum | `spdx:checksum` (Core, Manifest) · `cdi:fingerprint` (DD) | Keep `spdx:checksum`; map DataFingerprint to it |
| Unit | `schema:unitText` / `unitCode` · `cdif:simpleUnitOfMeasure` / `cdi:describedUnitOfMeasure` · RepresentedVariable's `cdi:simpleUnitOfMeasure` | Pick one pair, or state a precedence rule |
| Variable concept | `schema:propertyID` · `cdif:uses` ("essentially the same as propertyID") · `cdif:uses_Concept` on RepresentedVariable | Collapse into `schema:propertyID`, or declare `cdif:uses ⊑ schema:propertyID` |
| Variable role | `cdif:role` enum (Measure, Dimension, …) · the component type that wraps the variable in DataStructure | Derive the role from the component, or use SHACL to check the two agree |
| Primary key | DD: `cdif:hasPrimaryKey` → `cdif:Key` (`cdi:value` integer, no minimum, indexes InstanceVariables) · DS: `cdi:has_PrimaryKey` → `cdif:PrimaryKey` (`cdi:value` ≥ 1, "1-based", indexes references only) | One Key class, one indexing convention (1-based), one property |
| Tabular layout | DD `cdi:*` properties · Manifest `csvw:*` properties (see Level 3) | Use DDI-CDI terms and give a CSVW mapping in documentation |
| Labels | `cdif:displayLabel` is a string on value domains but an array on TextMapping/RepresentedVariable | One cardinality, ideally language-tagged |

### 2.3 Modelling flaws

1. **The catalog record is typed `schema:Dataset`.** `schema:subjectOf` must be `schema:Dataset` + `additionalType dcat:CatalogRecord`. Under the schema.org semantics, harvesters will count every metadata record as a second dataset. Prefer `@type: ["dcat:CatalogRecord"]` (or `schema:CreativeWork`), and document the reason if schema.org-only consumers force this choice.
2. **Codelist concepts have no type.** `CdifCodelistConcept` has no `@type` property at all, and SKOS gives `skos:inScheme`/`skos:notation` no domain, so the concepts are never `skos:Concept` in RDF. Require `@type contains skos:Concept`.
3. **Codelist root does not require `@type`.** A codelist without `skos:ConceptScheme` typing validates (probe), while ConceptScheme requires it.
4. **DataStructureComponent semantics are lost.** In DDI-CDI every component inherits `identifier`, `semantic` and `isDefinedBy RepresentedVariable` from DataStructureComponent. Here `isDefinedBy_Variable` is required on Identifier and Dimension components only. `cdi:identifier`/`cdi:semantic` are missing on Identifier and Dimension. `cdif:name` appears only on MeasureComponent. **Suggestion:** one `DataStructureComponentBase` def that every component `allOf`s.
5. **InstanceVariable `cdi:qualifies`.** This is an AttributeComponent association in DDI-CDI. On the variable it overlaps AttributeComponent `cdi:qualifies` (array, different range).
6. **Questionable CSVW defaults.** The Manifest gives `csvw:skipInitialSpace` a default of `true` (CSVW: `false`), uses capitalised `Ltr`/`Rtl` (CSVW: `ltr`/`rtl`/`auto`, and there is no `auto` in tableDirection), and `lineTerminators` mixes tokens (`CRLF`) with literal characters (`\r\n`). DD's `cdi:skipInitialSpace` also defaults to `true`. Verify both against DDI-CDI and CSVW.
7. **`dqv:value` may be a DefinedTerm.** DQV defines `dqv:value` as a literal. Use `dqv:isMeasurementOf` for the metric and a literal for the value.
8. **`prov:reagent` and `bios:computationalTool`.** `prov:reagent` is not a PROV-O term, and `bios:` is never declared. Use namespaces you own, or existing terms (`schema:instrument` is fine).
9. **`schema:creator` only as `@list`.** Order is kept, but schema.org consumers that don't understand `@list` (e.g. many harvesters reading JSON, not RDF) lose the creators. Allow a plain array as well, and recommend `@list` in the documentation.
10. **The root `@type` enum is closed.** Domain types such as `dcat:Dataset` or `ada:*` can't be added. Use `contains` to require the schema.org type and leave `items` open.
11. **`The schema prefix: http vs https.`** The const prefix is `http://schema.org/`. That is fine for RDF identity, but should be stated, because many generators emit `https://schema.org/` contexts that will fail the const.

### 2.4 Validation-approach limits

JSON Schema checks a single compacted serialization: fixed prefixes, arrays everywhere, `{@id}` objects. Semantically equivalent JSON-LD (full IRIs, a different prefix, a single value instead of an array) is rejected, and cross-node rules (every `cdif:formats_InstanceVariable` resolves to a `variableMeasured`; Foreign Key arity equals Primary Key arity; narrower/broader symmetry) can't be expressed. The schemas already defer some rules to SHACL in their descriptions. **Suggestion:** publish a JSON-LD frame plus a SHACL shapes graph for each profile, and treat the JSON Schema as a check of that frame's syntax only.

## Level 3 – Classes and properties across profiles

68 class shapes were extracted, one for each distinct `@type` constraint. Of the shared classes, most are byte-identical copies. The real divergences are in seven places: the tabular/structured physical datasets, physical mappings, keys, concept schemes, concepts, the catalog record and `variableMeasured`.

### 3.1 Where each class is defined

● identical copy · ◐ same class, different shape · + extends the Core shape · – absent

| Class (`@type`) | Core | Disc | Man | DD | DS | CS | CL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Catalog record (`schema:Dataset` + `dcat:CatalogRecord`) | ● full | + conformsTo | + conformsTo | + conformsTo | + conformsTo | ◐ | ◐ |
| `schema:DataDownload` | ● | – | + hasPart, Collection rule | + mappings, characterSet, fingerprint | + `cdi:isStructuredBy` | – | – |
| `schema:WebAPI` | ● | – | – | + mappings on `result` | – | – | – |
| `variableMeasured` (PropertyValue) | – | ● base | – | ◐ base + `@id` + InstanceVariable | ● via InstanceVariable | – | – |
| `cdi:InstanceVariable`, `cdi:RepresentedVariable`, value domains, Statistics, UnitType, Category | – | – | – | ● (inlined) | ● (`$defs`) | – | – |
| `cdi:TabularTextDataSet` | – | – | ◐ csvw: | ◐ cdi: | – | – | – |
| `cdi:StructuredDataSet` | – | – | ◐ | ◐ | – | – | – |
| `cdif:PhysicalMapping` family | – | – | ◐ | ◐ | – | – | – |
| Key classes | – | – | – | `cdif:Key` | `cdif:PrimaryKey`, `cdif:ForeignKey` | – | – |
| DataStructure family + 6 components | – | – | – | – | ● | – | – |
| `skos:ConceptScheme` | – | – | – | ● CL copy | ● CL copy | ◐ | ◐ |
| `skos:Concept` (`cdifConcept`) | ● | ● | ● | ● | ● | ● | – |
| `skos:Concept` (`Concept`) | – | – | – | ◐ | ◐ | – | – |
| Codelist concept (untyped) | – | – | – | ● | ● | – | ● |
| `schema:DefinedTerm` | ● | ●¹ | ●¹ | ● | ● | – | – |
| Identifier (`schema:PropertyValue`) | ● | ●¹ | ●¹ | ● | ● | – | ◐ |
| `LanguageTaggedValue` | ● | ● | ● | ● + ◐ | ● + ◐ | ● | – |
| `spdx:Checksum` | ● | – | ● | – | – | – | – |

¹ Same constraints, but the Identifier is inlined instead of `$ref`'d. Agents, funding, provenance and actions are Core-only. Place, time and DQV are Discovery-only. Disc = Discovery, Man = Manifest, DD = Data Description, DS = Data Structure, CS = Concept Scheme, CL = Codelist.

### 3.2 `cdi:TabularTextDataSet` – Data Description vs Manifest

Same class, two vocabularies. Only four properties match exactly.

| Concept | Data Description | Manifest (archive part) |
| --- | --- | --- |
| Delimiter, comment prefix | `cdi:delimiter`, `cdi:commentPrefix` | `csvw:delimiter`, `csvw:commentPrefix` |
| Header present | `cdi:hasHeader` (default true) | `csvw:header` |
| Header rows | `cdi:headerRowCount` (default 1) | `csvw:headerRowCount` (≥ 0, default 1) |
| Quote | `cdi:quoteCharacter` | `csvw:quoteChar` |
| Line terminators | `cdi:lineTerminator`: array of any string | `csvw:lineTerminators`: one string, enum CRLF, LF, \\r\\n, \\n |
| Skip rows / blank rows / initial space | `cdi:skipRows`, `cdi:skipBlankRows`, `cdi:skipInitialSpace` | `csvw:` equivalents (same defaults) |
| Skip columns | `cdi:skipDataColumns` | `csvw:skipColumns` |
| Trim | `cdi:trim`: Both, End, Neither, Start | `csvw:trim`: true, end, false, start |
| Table direction | `cdi:tableDirection`: Auto, Ltr, Rtl (default Auto) | `csvw:tableDirection`: Ltr, Rtl (default Ltr) |
| Text direction | `cdi:textDirection` (no default) | `csvw:textDirection` (default Auto) |
| Null sequence | `cdi:nullSequence` on the dataset | only on the mapping |
| Delimited vs fixed width | `cdi:isDelimited` / `cdi:isFixedWidth` with defaults, no exclusivity rule | same properties + `oneOf` exclusivity (not enforced, see A1) |
| Identical | `cdi:arrayBase` (DD default 1), `cdi:escapeCharacter`, `cdi:headerIsCaseSensitive`, `cdi:treatConsecutiveDelimitersAsOne` | same |
| Physical mappings | `cdif:hasPhysicalMapping` optional, on any DataDownload | required on the tabular part |
| Only here | `cdi:characterSet`, `cdi:fingerprint` (on any DataDownload) | `countRows`, `countColumns` (unprefixed), `@type` minItems 2 |

`cdi:StructuredDataSet`: DD adds `cdif:encoding` only. Manifest adds `cdif:hasPhysicalMapping`, whose items may carry `cdi:locator` without being typed `cdif:LocatorMapping`.

### 3.3 Physical mappings

The base property set (`cdif:index`, `cdif:format`, `cdif:physicalDataType`, `cdi:numberPattern`, `nullSequence`, `defaultValue`, `scale`, `decimalPositions`, `minimumLength`, `maximumLength`, `isRequired`, `cdif:formats_InstanceVariable`) is identical in DD and Manifest. Differences:

- DD defines **TextMapping** (`cdi:length`, `defaultDecimalSeparator`, `defaultDigitGroupSeparator`, `cdif:displayLabel[]`) and **LocatorMapping** (`cdi:locator` required). Manifest accepts both `@type` values but defines none of their properties.
- Manifest's Data Cube branch adds `cdi:locator` to *every* mapping through `allOf`. DD ties it to LocatorMapping.
- `cdif:formats_InstanceVariable` refers to "a variable in `schema:variableMeasured`", which the Manifest profile doesn't define.

### 3.4 Keys

|  | DD `cdif:Key` | DS `cdif:PrimaryKey` | DS `cdif:ForeignKey` |
| --- | --- | --- | --- |
| Attached by | `cdif:hasPrimaryKey` (dataset root) | `cdi:has_PrimaryKey` (DataStructure) | `cdi:has_ForeignKey[]` |
| `cdi:ComponentPosition` required | `@type`, `cdi:indexes`, `cdi:value` | `@type`, `cdi:indexes`, `cdi:value` | `@type` only |
| `cdi:indexes` range | InstanceVariable (inline) or `@id` | `@id` only ("RepresentedVariable") | `@id`, Instance- or RepresentedVariable |
| `cdi:value` | integer, no lower bound | integer ≥ 1 ("1-based") | integer ≥ 1 |
| Extra | – | – | `cdif:references` → PK in another dataset |

A dataset that has both profiles can therefore state its primary key twice, with different classes, properties and index bases.

### 3.5 Concept schemes and concepts

| Property | Codelist `skos:ConceptScheme` | ConceptScheme `skos:ConceptScheme` |
| --- | --- | --- |
| Required | `@id`, `skos:prefLabel`, `schema:identifier`, `schema:dateModified`, `skos:hasTopConcept`, + license or conditionsOfAccess | `@type`, `skos:prefLabel`, `skos:definition`, `skos:hasTopConcept` |
| `@type` | optional | required |
| prefLabel / definition / note | plain string | string, language-tagged or array |
| altLabel, notation, version | – | yes |
| identifier, dateModified, url, license, conditionsOfAccess | yes | – |
| hasTopConcept items | inline codelist concepts only | `cdifConcept` or `@id` |
| `subjectOf` required | `@type`, additionalType, conformsTo (codelist/1.1) | same (conceptscheme/1.1) |

The Codelist is used as the target of `cdif:EnumerationDomain/cdif:references` in DD/DS, so value domains can't point to a ConceptScheme-profile scheme unless they use `{@id}`.

| Property | `cdifConcept` (6 profiles) | `Concept` (DD/DS, `cdif:uses_Concept`) | Codelist concept (CL, DD, DS) |
| --- | --- | --- | --- |
| Required | `@type`, prefLabel | `@type`, prefLabel, **definition**, **inScheme** | `@id`, inScheme, prefLabel, **notation** |
| `@type skos:Concept` | required | required | no `@type` property |
| prefLabel | string / lang / \[lang\] | string / lang² / \[lang²\] | string only |
| inScheme | object or array | object or array | array |
| Notes | note | note, scope-, history-, change-, editorialNote | – |
| topConceptOf | – | yes | – |
| Hierarchy | broader/narrower, inline or ref | same | narrower inline requires broader; broader refs only |
| `@context` | object | object or array | – |

² `SkosConcept_LanguageTaggedValue` requires `@language`; the shared `LanguageTaggedValue` doesn't.

### 3.6 Catalog record and conformance

| Profile | `subjectOf` required? | Required on the record | Conformance IRI |
| --- | --- | --- | --- |
| Core | yes | `@id`, `@type`, additionalType, `schema:about`, conformsTo | `https://w3id.org/cdif/core/1.1` |
| Discovery | no (only checked if present) | – | `…/discovery/1.1` |
| Manifest | no (only checked if present) | – | `…/manifest/1.1` |
| Data Description | only if variableMeasured is non-empty | conformsTo | `…/data_description/1.1` |
| Data Structure | yes, unless the root is a DataStructure | conformsTo | `…/data_structure/1.1` (description says 1.0) |
| Concept Scheme / Codelist | no | `@type`, additionalType, conformsTo (no `@id` or `about`) | `…/conceptscheme/1.1`, `…/codelist/1.1` |

Only Core carries `schema:maintainer`, `sdDatePublished` and `includedInDataCatalog`. The two SKOS profiles omit `schema:about`, so their record isn't linked back to the scheme.

### 3.7 `variableMeasured` and other dataset-level properties

- **Discovery:** items need `@type` (PropertyValue or PropertyValueSpecification) and `schema:name`.
- **Data Description:** additionally needs `@id` and `cdi:InstanceVariable` typing (through CdifInstanceVariable). It allows value domains directly on the variable, which DS's InstanceVariable forbids when `isDefinedBy_RepresentedVariable` is set. Note that `schema:measurementTechnique` at the variable level is a single value without the `cdifConcept` option, while at the dataset level (Discovery) it is an array with it.
- **Data Structure:** doesn't constrain `variableMeasured` at the root. Variables appear only inside components and keys.
- `@context`: Core requires `schema`, `dcterms`, `dcat`, `prov`. Discovery and DD declare `geosparql`, `dqv`, `cdi` as optional consts. Manifest, DS and the SKOS profiles declare nothing dataset-level (SKOS profiles: `skos` only).
- Identifier in Codelist vs Core: Codelist's `schema:PropertyValue` doesn't require `@type`, doesn't require `value` or `url`, and its `schema:url` has no `format: uri`.
- `cdifConceptOrTermOrString`: Core inlines DefinedTerm, DD/DS `$ref` it, Discovery and Manifest inline the whole union. These are semantically identical; only the description text differs.

## Recommendations, in priority order

| Priority | Action | Fixes |
| --- | --- | --- |
| 1 | Replace type-switching `anyOf`s with `if @type contains X then $ref X` and require `@type` on every discriminated object | A1–A5, A9 |
| 2 | Pick one vocabulary for `cdi:TabularTextDataSet` (DDI-CDI `cdi:*`, CSVW as a documented mapping) and share one def between DD and Manifest | 3.2, 2.2 |
| 3 | Unify keys into one class, property and index base (1-based), shared by DD and DS | 3.4 |
| 4 | Align every description with its constraint, or the constraint with the description | B1–B11 |
| 5 | Merge the three concept shapes into a base `cdifConcept` plus profile refinements via `allOf`; type codelist concepts as `skos:Concept`; allow language-tagged labels in Codelist | 3.5, 2.3 #2–3 |
| 6 | Publish one alignment table for `identifier` / `name` / `simpleUnitOfMeasure` / `description` / `definition` / `isDefinedBy_*`, and stop minting new terms in `cdi:` | 2.1 |
| 7 | Ship a normative JSON-LD context URL and require it; declare `cdif`, `csvw`, `xsd`, `time`; coerce IRI-valued properties | 2.1 |
| 8 | Build profiles as `allOf [core, extension]` with `$id`s and bundled `$defs`, not resolver-inlined copies; add a negative test suite | 1.4, B6 |
| 9 | Decide whether a `subjectOf` conformance declaration is mandatory in every profile, and make it consistent | 3.6 |
| 10 | Clean up defaults, `minItems: 0`, single-branch combinators, `default: "missing"`, date formats and typos | 1.3 |

Rules that span nodes (mapping → variable resolution, FK/PK arity, broader/narrower symmetry, role vs component consistency) belong in SHACL shapes published next to each JSON Schema.
