# `sources/` – pinned source releases and the requirements

The external specifications the model refers to, pinned to one release each, so that definitions and range checks
are reproducible. The loaders `../schemaorg_info.py`, `../ddicdi_info.py` and `../vocab_info.py` read them; the
workbook's Source definition columns and the catalogue comparison (D24, D71) come from here.

| File | Content | Read by |
|---|---|---|
| `schemaorg-current-https.jsonld` | schema.org vocabulary | `schemaorg_info.py` |
| `ddi-cdi-1.1b.xmi` | DDI-CDI 1.1b UML model | `ddicdi_info.py` |
| `vocab/csvw-20151217.ttl` | CSV on the Web | `vocab_info.py` |
| `vocab/dcmi-terms-dublin_core_terms.ttl` | DCMI Metadata Terms | `vocab_info.py` |
| `vocab/dqv-20161215.ttl` | Data Quality Vocabulary | `vocab_info.py` |
| `vocab/geosparql-1.1-geo.ttl`, `vocab/geosparql-1.1-sf_geometries.ttl` | GeoSPARQL 1.1 and Simple Features | `vocab_info.py` |
| `vocab/owl-time-2016.ttl` | OWL-Time | `vocab_info.py` |
| `vocab/prov-o-20130430.ttl` | PROV-O | `vocab_info.py` |
| `vocab/skos-20090818.rdf` | SKOS | `vocab_info.py` |
| `vocab/spdx-2.3-ontology.owl.xml` | SPDX 2.3 | `vocab_info.py` |
| `vocab/xsd-1.1-part2-definitions.ttl` | Short CDIF paraphrases of XML Schema 1.1 Part 2 datatypes, with section links (XML Schema has no official RDF) | `vocab_info.py` |
| `requirements/CDIF_UMLModel_Requirements_v2_unions.docx`, `.pdf` | Requirements for the CDIF UML model, v2, with the union rules U1–U11 (binding text per D73); Markdown copy in `../review-1.1/reports/11_UML_model_requirements_v2.md` | – |

The Namespaces sheet (`../workbook_src/namespaces.csv`) names, per prefix, the release (Source release) and the file
(Source file) used. To move to another release: replace the file, update those two columns, rebuild the workbook and
rerun the checks.
