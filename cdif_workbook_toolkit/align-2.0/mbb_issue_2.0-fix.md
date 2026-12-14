# Issue draft for metadataBuildingBlocks

**Title:** CDIF 2.0: seven points where the schemas disagree with each other or with the review

---

The CDIF UML toolkit (cdif-umlmodel, `cdif_workbook_toolkit/align-2.0/`) was compared with the 2.0 JSON Schemas and SHACL on the `updates` branches of the release repositories (synced from metadataBuildingBlocks 2b8ba251fd, 8 Dec 2026). The comparison used the decisions in the review workbook `CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx`. The points below are where we think 2.0 should change. Each one is either inconsistent within 2.0, or differs from a review decision or a maintainer decision of 8 Dec. Two smaller points (`format: uri` on two URL properties, and an Info message for codelist concepts without `skos:definition`) were already fixed in #195.

### 1. `cdi:` namespace still DDI-CDI 1.0

- **2.0 now:** `cdi:` is bound to `http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/`. This holds in all seven profile schemas and in the Data Description, Data Structure, Discovery and Manifest SHACL. In `_sources`, the binding is in the `context.jsonld`, `rules.shacl` and examples of the DDI-CDI building blocks.
- **Review:** S7 / H2 accepted `http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/`.
- **Proposed:** bind `cdi:` to the DDI-CDI 1.1 namespace everywhere.

### 2. `schema:identifier`: a string is allowed in some places and not in others

- **2.0 now:** these places allow only a structured identifier (`$defs/Identifier`, a `schema:PropertyValue`):
  - `schema:includedInDataCatalog` (Core);
  - the DDI-CDI classes of Data Description and Data Structure: the data structure components (attribute, dimension, identifier, measure, variable descriptor and variable value components), `cdi:InstanceVariable`, `cdi:RepresentedVariable`, `cdi:DescriptorVariable`, `cdi:DimensionGroup`, `cdi:UnitType`, `cdif:EnumerationDomain`.

  These places accept a string or an Identifier: `schema:DefinedTerm`, Person, an organization's affiliation, and the Codelist.
- **Proposed:** `schema:identifier` is a string or an Identifier wherever it occurs (`anyOf: [{type: string}, {$ref: Identifier}]`). This was the maintainer's decision of 8 Dec, and the toolkit already does it.

### 3. `schema:maintainer` on a catalog record: no `@id` reference

- **2.0 now:** an embedded `schema:Person` or `schema:Organization` only (Core, `schema:subjectOf/schema:maintainer`).
- **Proposed:** also allow an object reference (`{"@id": …}`) to an agent described elsewhere in the document. Maintainer decision, 8 Dec.

### 4. Concept Scheme `schema:subjectOf`: required, and embedded only

- **2.0 now:** `schema:subjectOf` is in the Concept Scheme's top-level `required`, and must be an embedded `schema:Dataset` (catalog record) with no `@id` reference option. This applies in the Concept Scheme profile, and the Codelist has the same embedded-only form.
- **Proposed:** make it optional in the Concept Scheme, and allow an `@id` reference to a catalog record published separately, as well as the embedded record. Maintainer decision, 8 Dec.

### 5. `cdif:isStructuredBy` on a distribution allows an array

- **2.0 now:** `$defs/IsStructuredByProperty` in Data Structure is a structure (inline or `@id` reference), or an array of them (`minItems: 1`).
- **Proposed:** a single value only: one structure, inline or by reference, per distribution or part. Maintainer decision, 8 Dec.

### 6. `skos:hasTopConcept` differs between Codelist and Concept Scheme

- **2.0 now:**
  - In the Codelist, each top concept must be an inline `CdifCodelistConcept`.
  - In the Concept Scheme, it may be an inline concept or an `@id` reference (`ConceptRef`).
- **Proposed:** the same choice in both profiles: inline, or an `@id` reference to a concept defined elsewhere in the document. The toolkit has one rule for both.

### 7. `dqv:value` allows a number

- **2.0 now:** the value of a quality measurement (`dqv:hasQualityMeasurement`, Discovery and Data Structure) may be a string, a number or a `schema:DefinedTerm`.
- **Review:** S49 accepted "a `schema:DefinedTerm` or a string, no number".
- **Proposed:** drop the number alternative.

---

The full comparison report, with every difference and its review row, is available on request.
