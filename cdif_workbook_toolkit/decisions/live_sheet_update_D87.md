# Live Decision Sheet: what to copy in (D87, 14 Dec 2026)

Generated from `decisions/decisions.csv`, so the text matches the exported xlsx exactly. The alignment decision was D82 on the local branch until 14 Dec; main's D82 is the interface for downstream generators, so it is D87 here.

## 1. Add a new row D87

Paste each block into the column named in its heading. Each block is one cell.

### ID

```text
D87
```

### Area

```text
Content
```

### Decision needed

```text
Align the model with the CDIF 2.0 schemas: the JSON Schemas and SHACL on the updates branches of the release repositories (synced from metadataBuildingBlocks, 8 Dec 2026, again 14 and 15 Dec 2026), using the review docs/CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx (rows C1-C22, S1-S56, A1-A20, H1-H4 and rule rows; verdicts ACCEPT, REJECT, DISCUSS).
```

### Recommended

```text
Compare the model with 2.0 structurally and by value type (align-2.0/compare.py, values.py) and classify every difference against the review (review_map.csv, other_map.csv): ALIGN where the review rejected the toolkit change or 2.0 implemented an accepted one differently; KEEP where the review row is DISCUSS or open; 2.0-FIX where the review accepted the toolkit or 2.0 is inconsistent (report to mBB); 2.0 changes no review row covers (ALIGN-NEW) confirmed by the maintainer. Apply by script, one per group; then the checks, the workflow A build and the comparison again.
```

### Your decision

```text
Decided 8 Dec 2026, as recommended; second pass 14 Dec 2026 (metadataBuildingBlocks #196-#202). Numbered D82 on the local alignment branch; renumbered D87 when the branch was rebuilt on D81-D84 (main, 9 Dec): the scripts were re-run on that workbook. ALIGN-NEW answers in align-2.0/align_new_review.csv (APPROVE: as in 2.0; KEEP: the toolkit). Maintainer choices: schema:maintainer keeps the object reference; DataCatalog schema:identifier is an Identifier or any string; Contributor and ContactPoint follow the 2.0 rule text (R-CORE-12, R-CORE-13); skos:definition on a Codelist concept is recommended, not required; 14 Dec: follow 2.0 on the Concept Scheme schema:subjectOf (required, embedded) and skos:hasTopConcept (embedded only); add R-DS-13 (a dimensional structure without a dimension component, warning). 15 Dec (group L, metadataBuildingBlocks #203): statistics as in DDI-CDI: cdif:hasCategoryStatistics dropped (2.0 rejects it), cdif:hasStatistics takes a Statistics or a CategoryStatistics (unions:StatisticsOrCategoryStatistics), a CategoryStatistics carries every Statistics property (cdif:statistic 1..*, reversing D84 (1); cdif:appliesTo selected). 15 Dec (group M, metadataBuildingBlocks #205, #207): a link target (cdif:LinkEntryPoint) gives a schema:url or a schema:name (url 0..1; rule R-CORE-16); on a Codelist and a Concept Scheme the cdifCore properties are optional and recommended (a warning where 2.0 has an Info advisory): schema:identifier, schema:dateModified and schema:subjectOf (no longer required, which supersedes the 14 Dec required subjectOf and S54), schema:name (added) and schema:url; R-CL-01 and R-CS-01 (licence or conditions of access) become warnings. 16 Dec (group N, the 2.0 examples and tests validated against the generated artifacts): a schema:identifier object may carry an @id (cdif:Identifier Identity optional); the catalog record of a Codelist or Concept Scheme, when given, follows the Core pattern (@id required, schema:additionalType dcat:CatalogRecord as an IRI by R-CL-06 and R-CS-06, schema:about, dcterms:conformsTo); a data structure is not typed with the abstract cdi:DataStructure (R-DS-14); a Manifest archive part may be a cdi:TabularTextDataSet with the layout properties, delimited or fixed width (R-MF-03; physical mappings on a part are not selected); an ordered property accepts an @list or a plain array, at least one value (D85 settled, option B). Item 7: a package part (schema:hasPart of a Manifest dataset) is typed schema:Dataset, schema:CreativeWork, schema:ImageObject, schema:VideoObject, schema:AudioObject, schema:DigitalDocument, schema:SoftwareSourceCode or schema:Map, other types beside one of these (2.0 accepts any CreativeWork subtype); schema:MediaObject is the archive part and schema:DataDownload only a distribution, so neither is a part type (unions:PackagePart). Item 7 (c): a dataset inside a package is a cdif:DatasetPart (typed schema:Dataset) with the 2.0 requirements of a Dataset part: @id, name, identifier, licence or conditions of access (R-MF-05), distribution or url (R-MF-04, R-MF-06), no catalog record; the description of a part inside another dataset may be lighter, since the package supplies the context. Item 7 (d): every part type has schema:hasPart with the part types, so a part may have parts of its own at any depth, as in 2.0 (metadataBuildingBlocks #209). Item 7 (e): the other part types (schema:CreativeWork and the six subtypes) have 2.0's part properties, all optional (name, description, encodingFormat, url, identifier, licence, conditions of access, about, provider, dateModified, distribution; not contentUrl), and a part gives a url or a distribution (R-MF-07 to R-MF-13, for nodes that are the value of schema:hasPart, since cdif:LabeledLink is also typed schema:CreativeWork). Kept: the hex checksum pattern, the non-empty description, cdif:usesConcept and the typed physical mapping (reported to metadataBuildingBlocks). Choices made in applying: schema:creator stays ordered; cdi:ComponentPosition restored; cdi:TabularTextDataSet added (H3; rules R-DD-13, R-DD-14); the rule grammar accepts true and false; profiles at version 2.0 (conformsTo https://w3id.org/cdif/<profile>/2.0); 14 Dec: cdif:isDefinedByRepresentedVariable again on components and R-DS-07 a warning (#198); cdif:name becomes schema:name (#201); vocabulary values as cdifConceptOrTermOrString and arrays (#202); R-CORE-15 (contentUrl on a non-collection DataDownload). Result: compare.py reports no ALIGN, UNMAPPED or 2.0-FIX difference (16 Dec: KEEP 20, 2.0-GAP 7, TOOLKIT-ONLY 3, no change 123; other items: SAME 22, KEEP 10; metadataBuildingBlocks #204, #206 and #208 need no toolkit change). Amends D02, D32 (settled), D51, D61, D84, D85 (settled).
```

### Status

```text
Decided
```

### Options

```text
Per difference: ALIGN (change the toolkit to 2.0); KEEP (keep the toolkit: review DISCUSS or open); 2.0-FIX (no toolkit change; report to mBB); 2.0-GAP, SAME, TOOLKIT-ONLY, NO-CHANGE-MODEL, NO-CHANGE-TOOL (no toolkit change). ALIGN-NEW lines: APPROVE (2.0), KEEP (toolkit) or a custom answer.
```

### Why it matters / what it changes

```text
The model in workbook_src was built from the CDIF 1.1 release; CDIF 2.0 has since been developed in metadataBuildingBlocks. The model and the 2.0 schemas must agree before the toolkit can generate the 2.0 artifacts, and the review decided per toolkit change which side is right.
```

### Report

```text
align-2.0/ (report.md, out/diffs.csv, review_map.csv, other_map.csv, align_new_review.csv); extract/apply_align20_a_names.py ... apply_align20_n_records.py, apply_align20_n_parts.py, apply_align20_n_dataset_part.py, apply_align20_n_nested_parts.py, apply_align20_n_part_properties.py with extract/align20.py; workbook_src rows with Decision refs D87; docs/dcat (Role, hadRole), docs/cdif/CdifProperties.rst (indexes added; uses, name and hasCategoryStatistics removed; hasStatistics, statistic revised), docs/cdi/CategoryStatistics.rst, docs/cdif/LinkEntryPoint.rst, docs/skos/ConceptScheme.rst (name), docs/cdifCodelist and docs/cdifConceptScheme index pages; generator/rule_grammar.py (boolean values); metadataBuildingBlocks #195 (Codelist definition Info shape, format uri on two URL properties); decisions/live_sheet_update_D87.md (text for the live sheet).
```

## 2. Append to "Your decision" of five existing rows, and settle D85

Add each text at the end of the row's existing "Your decision" cell, after a space. Earlier text is never replaced.

### D02

```text
Amended 8 Dec 2026 by D87: cdi:ComponentPosition is restored as the member of cdif:PrimaryKey and cdif:ForeignKey (cdif:indexes, a variable reference; cdif:value, the 1-based position), as in CDIF 2.0 (review C2, S9).
```

### D32 (also change Status from "Needs discussion" to "Decided")

```text
Amended 8 Dec 2026 by D87: settled by review H3 (2.0, 2 Dec: delimited or fixed-width, cdif:hasPhysicalMapping required). The model follows option A: cdi:TabularTextDataSet with the 20 DDI-CDI 1.1b properties as cdif: keys (Maps to cdi:TabularTextDataSet-<name>), selected in Data Description; enumerations cdif:TableDirection, cdif:TextDirection, cdif:Trim; rules R-DD-13 (cdif:hasPhysicalMapping 1..*) and R-DD-14 (exactly one of cdif:isDelimited, cdif:isFixedWidth is true).
```

### D51

```text
Amended 8 Dec 2026 by D87: dcat:Role and dcat:hadRole are used (labelled link, CDIF 2.0); still no source file pinned, definitions in docs/dcat.
```

### D61

```text
Amended 8 Dec 2026 by D87: skos:definition on a Codelist concept is recommended (warning when absent); the 2.0 Codelist SHACL reports it at Info severity (metadataBuildingBlocks #195). Required in Concept Scheme.
```

### D85 (an empty cell: write the text, and change Status from "Open" to "Decided")

```text
Decided 16 Dec 2026 by D87 (group N): B. isOrdered keeps its place in the UML but means that the order matters when it is known: an ordered property accepts {"@list": [...]} or a plain array, at least one value in either form (interface specification 5.3). The three ordered properties (schema:Dataset and skos:ConceptScheme schema:creator, cdi:DescriptorValueDomain cdif:takesValuesFrom) then follow CDIF 2.0. Changes: the toolkit SHACL entry point, cdifm2t and cdif_artifactgen (JSON Schema, SHACL list head, Pydantic, rule paths).
```

### D84

```text
Amended 14 Dec 2026 by D87 (alignment with CDIF 2.0): unions:ResourceOrURI is used again (time:hasTRS, dcterms:relation); the Data Description selection of cdi:DescriptorVariable cdif:name (F52) is schema:name (metadataBuildingBlocks #201); cdi:Statistics cdif:statistic is a plain array, not ordered; a schema:Dataset may carry schema:about, so the N1 test tells a Dataset from a catalog record by schema:sdDatePublished. (1) is kept: a CategoryStatistics carries one statistic, where 2.0 allows an array.
```

