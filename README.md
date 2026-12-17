# cdif-umlmodel
This repository holds the UML models that define CDIF, and serve as the source for the syntactic implementations of each profile. 

The EAmodelFiles contains the EnterpriseArchitect renditions of UML models for CDIF.  Conventions will be developed to identify authoritative files that can be updated to update model documentation.

The xmiModels folder contains Canonical XMI exports of the CDIF UML models (UML 2.5 / XMI 2.5.1), with diagrams where available.

The tools folder contains the code and supporting documents for validating CDIF JSON-LD metadata instances: JSON schemas, ttl-encoded SHACL rules, and the frame and validate code with the JSON-LD framing document that transforms JSON into the expanded hierarchy expected by the JSON schemas. These files are mirrored daily from the [validation](https://github.com/Cross-Domain-Interoperability-Framework/validation) repository, which is the source of truth; edit them there, not here. See [tools/readme.md](tools/readme.md) for usage.

The cdifjsonxmi folder contains tooling that converts between the metadataBuildingBlocks building-block JSON Schemas and UML/XMI in both directions: `uml_to_schema.py` generates the building-block schemas and the UML profile models from XMI, and companion scripts generate Canonical and Enterprise Architect XMI from the schemas, round-trip an edited EA model back to schemas, and report reuse between blocks. See [cdifjsonxmi/README.md](cdifjsonxmi/README.md).

The cdif_workbook_toolkit folder holds a workbook-driven source for the CDIF UML model: CSV sources and rST definitions edited through a generated Excel workbook, with a generator that writes the normative model as XMI, plus the decision record and review reports. On the `toolkit-align-2.0` branch the model is aligned with CDIF 2.0: each profile stands alone, and composite profiles (CoreDiscovery, DiscoveryDataDescription, DiscoveryDataDescriptionStructure, cdifComplete) combine them; [cdif_workbook_toolkit/align-2.0/README.md](cdif_workbook_toolkit/align-2.0/README.md) describes how a metadataBuildingBlocks change is carried into it. See [cdif_workbook_toolkit/README.md](cdif_workbook_toolkit/README.md).

The cdifm2t and cdif_artifactgen folders hold two generators of the JSON Schema, SHACL and Pydantic profile artifacts: cdifm2t reads the toolkit's XMI, and cdif_artifactgen reads the workbook. Each folder has its committed output. See [cdifm2t/README.md](cdifm2t/README.md) and [cdif_artifactgen/artifactgen/README.md](cdif_artifactgen/artifactgen/README.md).

The docs folder holds reference PDFs and review documents.

The html files and supporting images for the https://cross-domain-interoperability-framework.github.io/cdif-umlmodel/ web pages are on the gh-pages branch in this repository.