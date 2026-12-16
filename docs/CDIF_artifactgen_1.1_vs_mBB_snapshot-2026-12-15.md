# Artifactgen 1.1 (main) vs mBB snapshot-2026-12-15 (CDIF 2.0)

Method: the branch's `align-2.0/compare.py` was run on a scratch copy. Toolkit side: main's `workbook_src`, which is the model that artifactgen on main renders. 2.0 side: `resolvedSchema.json` and `rules.shacl` of the seven profiles at mBB tag `snapshot-2026-12-15`. Full list: [CDIF_artifactgen_1.1_vs_mBB_snapshot-2026-12-15_diffs.csv](CDIF_artifactgen_1.1_vs_mBB_snapshot-2026-12-15_diffs.csv).

Result: 230 unique differences (kind, class, property). 58 of them are modelling or reading artefacts (NO-CHANGE-MODEL and NO-CHANGE-TOOL in the branch review), which leaves **172 substantive**: 64 added in 2.0, 17 removed, 22 multiplicity, 62 value type, 7 SHACL-only. Status from the branch review: 118 ALIGN (already adopted on toolkit-align-2.0), 11 KEEP, 5 2.0-FIX, 3 TOOLKIT-ONLY, 3 2.0-GAP, 32 not classified.

The comparison covers properties, multiplicities, keys and value types. It does not cover artifactgen's own conventions (closed entry points, `uniqueItems`, `minLength 1`, `@id` patterns, rule notes).

## 1. Properties 2.0 adds (64)
- `schema:identifier` replaces `cdif:identifier` on the DDI-CDI classes: variables, components, DimensionGroup, UnitType, EnumerationDomain.
- Data Description: InstanceVariable takes the VariableMeasured properties (`schema:name` required, plus description, propertyID, unitCode/unitText, min/maxValue, measurementTechnique, url, alternateName, displayLabel, usesConcept).
- Contributor: `schema:agent` and `schema:participant` as alternatives to `schema:contributor`.
- LabeledLink: `dcat:hadRole` and `dcterms:relation`. ContactPoint: `schema:url`. DefinedTerm: `schema:about`.
- DataDownload and MediaObject: `additionalType`, `width`, `height`. Manifest Dataset parts: `about`, `contentUrl`, `encodingFormat`.
- skos:Concept: 12 SKOS properties (the match relations, related, the notes, example, hiddenLabel).
- Others: `cdif:categoricalAdditivity` on DimensionComponent; `cdif:usesConcept` on UnitType; `schema:description` on EnumerationDomain; `schema:name` on DimensionGroup, MeasureComponent, RepresentedVariable, UnitType; `schema:sameAs` on Place; `time:inXSDDate` required on time:Instant.

## 2. Properties 1.1 has and 2.0 does not (17)
`cdif:identifier` (becomes `schema:identifier`), `cdif:uses` on variables (dropped for `cdif:usesConcept`), `cdif:name` on variables, components and DimensionGroup, `schema:size` on DataDownload and MediaObject, and `schema:description` on time:ProperInterval.

## 3. Multiplicity (22)
- **Required → optional:** Contributor `schema:contributor`, LabeledLink and LinkEntryPoint `schema:url`, ContactPoint `schema:email`, DataDownload `schema:contentUrl` (bundles) and `schema:name` (Manifest), EnumerationDomain `cdif:references`, VariableDescriptorComponent `cdif:refersTo`, ConceptScheme `schema:identifier` and `schema:dateModified`.
- **Single → array:** Dataset `schema:license`, Person and Organization `schema:alternateName`, `cdif:displayLabel` on value domains and TextMapping, WebAPI `schema:serviceType`, `cdif:statistic`, `dqv:isMeasurementOf`, LinkEntryPoint `schema:encodingFormat`.
- **Array → single:** `cdif:hasCategoryStatistics`.

## 4. Value types (62)
- **Broader concept values** (`unions:ConceptOrTermOrString`: a free string, a DefinedTerm, a skos:Concept or an `@id`): `cdif:semantic`, `cdif:hasIntendedDataType`, `cdif:typeOfStatistic`, `cdif:for`, `schema:roleName`, `schema:keywords`, `schema:linkRelationship`, `schema:serviceType`, `spdx:algorithm`, `dqv:value`, Place `schema:name`.
- **Identifiers and URLs:** `schema:identifier` accepts any string (1.1: URI only). `schema:url` accepts any URI (1.1: http(s) only).
- **Keys:** `cdif:isComposedOf` changes from an `@list` of `@id` references to a list of `cdi:ComponentPosition` objects. `cdif:statistic` is no longer ordered.
- **Embedding:**
  - reference only: `cdif:isDefinedByRepresentedVariable`; `prov:used` (an `@id` or a string, no inline Entity)
  - embedded only: Action `schema:object` (a Thing), WebAPI `schema:potentialAction`, ConceptScheme `schema:subjectOf` and `skos:hasTopConcept`
  - both: `skos:broader` (adds embedded)
- **Other:**
  - `cdif:displayLabel` may be an object (language-tagged string)
  - `time:hasTRS` may be a URI string
  - `schema:inDefinedTermSet` may be an `@id`
  - `schema:unitCode` is narrower in 2.0: no skos:Concept, no `@id`

## 5. SHACL only (7)
The 2.0 SHACL does not check constraints that both sides' JSON Schemas share or that the toolkit requires: Dataset `schema:variableMeasured` and `schema:subjectOf` 1..1, ConceptScheme `schema:identifier`, `schema:dateModified` and `skos:prefLabel`, Concept `skos:prefLabel`.
