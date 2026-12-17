"""CDIF profile cdifConceptScheme (https://w3id.org/cdif/conceptscheme/2.0): Pydantic models generated from the resolved workbook model; do not edit.

Open (D82 (3)): properties the profile does not select are kept as extra fields. The profile stands alone (D93);
a record of a composite profile (D92) is validated with the module of each member
(Pydantic entry modules are not generated in this prototype).

Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).
Rules not evaluated on the JSON document (graph only, or needing the entry point):
  R-CS-02 on skos:Concept: P equals Q with an inverse path (graph only)
"""
from __future__ import annotations
import warnings
from typing import Annotated, ClassVar, List, Literal, Optional, Union
from pydantic import (AfterValidator, Field, StrictBool, StrictFloat, StrictInt, StrictStr, StringConstraints,
                      TypeAdapter, model_validator)
try:
    from . import cdif_runtime as rt
except ImportError:
    import cdif_runtime as rt

PROFILE = 'cdifConceptScheme'
CONFORMS_TO = 'https://w3id.org/cdif/conceptscheme/2.0'
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

AbsoluteUri = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^[a-zA-Z][a-zA-Z0-9+.-]*:[^\\s]*$'), AfterValidator(rt.base_pattern('^\\S*$'))]
Decimal = Union[StrictInt, StrictFloat]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]
XsdDate = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdDateTime = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\\.[0-9]+)?|24:00:00(\\.0+)?)(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYear = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYearMonth = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]

class CdifCatalogRecord(rt.CdifNode):
    """This is the class used to provide information about the metadata record itself.
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'cdif:CatalogRecord'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    additionalType: Union[rt.IdRef, Annotated[List[rt.IdRef], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    about: rt.IdRef = Field(alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    conformsTo: Union[rt.IdRef, Annotated[List[rt.IdRef], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='dcterms:conformsTo', description="Identifiers for conformance classes/profiles that the metadata record follows. For CDIF Core this must include 'https://w3id.org/cdif/core/1.1'; a record that also conforms to a higher-level profile (e.g. Discovery) lists that profile's identifier as well.\n\nSource definition: An established standard to which the described resource conforms. [DCMI Metadata Terms 2020-01-20: http://purl.org/dc/terms/conformsTo]")
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    maintainer: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:maintainer', description='Source definition: A maintainer of a Dataset, software package (SoftwareApplication), or other Project. A maintainer is a Person or Organization that manages contributions to, and/or publication of, some (typically complex) artifact. It is common for distributions of software and data to be based on "upstream" sources. When maintainer is applied to a specific version of something e.g. a particular version or packaging of a Dataset, it is always possible that the upstream source has a different maintainer. The isBasedOn property can be used to indicate such relationships between datasets to make the different maintenance roles clear. Similarly in the case of software, a package may have dedicated maintainers working on integration into software distributions such as Ubuntu, as well as upstream maintainers of the underlying work. [schema.org: https://schema.org/maintainer]')
    sdDatePublished: Optional[XsdDate] = Field(None, alias='schema:sdDatePublished', description='Source definition: Indicates the date on which the current structured data was generated / published. Typically used alongside sdPublisher. [schema.org: https://schema.org/sdDatePublished]')
    includedInDataCatalog: Optional[SchemaDataCatalog] = Field(None, alias='schema:includedInDataCatalog', description='Source definition: A data catalog which contains this dataset. [schema.org: https://schema.org/includedInDataCatalog]')

    @model_validator(mode='after')
    def _rule_R_CS_06(self):
        """[violation] R-CS-06: A catalog record declares dcat:CatalogRecord in schema:additionalType (as an IRI), as R-CORE-11."""
        n = rt.raw(self)
        if not (rt.some(rt.get(n, 'schema:additionalType'), lambda v1: rt.has_value(v1, ('dcat:CatalogRecord', 'http://www.w3.org/ns/dcat#CatalogRecord')))):
            rt.report('R-CS-06', 'violation', 'R-CS-06: A catalog record declares dcat:CatalogRecord in schema:additionalType (as an IRI), as R-CORE-11.')
        return self


class SkosConcept(rt.CdifNode):
    """SKOS Concept with CDIF concept scheme constraints. Represents a single term or category within a concept scheme.
    
    Source definition: An idea or notion; a unit of thought. [SKOS 2009: http://www.w3.org/2004/02/skos/core#Concept]
    """

    CLASS: ClassVar[str] = 'skos:Concept'
    TYPE_VALUES: ClassVar[tuple] = ('skos:Concept',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    inScheme: Union[rt.IdRef, Annotated[List[rt.IdRef], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='skos:inScheme', description='The concept scheme(s) this concept belongs to. Each must be {"@id": "scheme-uri"}.\n\nSource definition: Relates a resource (for example a concept) to a concept scheme in which it is included. [SKOS 2009: http://www.w3.org/2004/02/skos/core#inScheme]')
    notation: Optional[Union[NonEmpty, Annotated[List[NonEmpty], AfterValidator(rt.unique)]]] = Field(None, alias='skos:notation', description='Classification codes. Should be unique within the scheme.\n\nSource definition: A notation, also known as classification code, is a string of characters such as "T58.5" or "303.4833" used to uniquely identify a concept within the scope of a given concept scheme. [SKOS 2009: http://www.w3.org/2004/02/skos/core#notation]')
    broader: Optional[Union[Union[SkosConcept, rt.IdRef], Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:broader', description='Broader (parent) concepts. Any concept that is the target of skos:narrower on another concept must declare skos:broader pointing back. See Bidirectional hierarchy below. Each item is {"@id": "parent-concept-uri"}.\n\nSource definition: Relates a concept to a concept that is more general in meaning. [SKOS 2009: http://www.w3.org/2004/02/skos/core#broader]')
    narrower: Optional[Union[Union[SkosConcept, rt.IdRef], Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:narrower', description='Narrower (child) concepts. If present, each inline child concept must have skos:broader pointing back to this concept. Items can be full inline concept objects (for building the JSON tree) or {"@id": "child-uri"} references.\n\nSource definition: Relates a concept to a concept that is more specific in meaning. [SKOS 2009: http://www.w3.org/2004/02/skos/core#narrower]')
    altLabel: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:altLabel', description='Alternative labels.\n\nSource definition: An alternative lexical label for a resource. [SKOS 2009: http://www.w3.org/2004/02/skos/core#altLabel]')
    note: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:note', description='General note.\n\nSource definition: A general note, for any purpose. [SKOS 2009: http://www.w3.org/2004/02/skos/core#note]')
    topConceptOf: Optional[Union[rt.IdRef, Annotated[List[rt.IdRef], AfterValidator(rt.unique)]]] = Field(None, alias='skos:topConceptOf', description='Scheme(s) for which this is a top concept.\n\nSource definition: Relates a concept to the concept scheme that it is a top level concept of. [SKOS 2009: http://www.w3.org/2004/02/skos/core#topConceptOf]')
    prefLabel: Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='skos:prefLabel', description='Preferred label. At most one per language (enforced by SHACL sh:uniqueLang).\n\nSource definition: The preferred lexical label for a resource, in a given language. [SKOS 2009: http://www.w3.org/2004/02/skos/core#prefLabel]')
    definition: Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='skos:definition', description='Formal definition of this concept.\n\nSource definition: A statement or formal explanation of the meaning of a concept. [SKOS 2009: http://www.w3.org/2004/02/skos/core#definition]')
    broadMatch: Optional[Union[rt.IdRef, Annotated[List[rt.IdRef], AfterValidator(rt.unique)]]] = Field(None, alias='skos:broadMatch', description='Source definition: skos:broadMatch is used to state a hierarchical mapping link between two conceptual resources in different concept schemes. [SKOS 2009: http://www.w3.org/2004/02/skos/core#broadMatch]')
    closeMatch: Optional[Union[rt.IdRef, Annotated[List[rt.IdRef], AfterValidator(rt.unique)]]] = Field(None, alias='skos:closeMatch', description='Source definition: skos:closeMatch is used to link two concepts that are sufficiently similar that they can be used interchangeably in some information retrieval applications. In order to avoid the possibility of "compound errors" when combining mappings across more than two concept schemes, skos:closeMatch is not declared to be a transitive property. [SKOS 2009: http://www.w3.org/2004/02/skos/core#closeMatch]')
    exactMatch: Optional[Union[rt.IdRef, Annotated[List[rt.IdRef], AfterValidator(rt.unique)]]] = Field(None, alias='skos:exactMatch', description='Source definition: skos:exactMatch is used to link two concepts, indicating a high degree of confidence that the concepts can be used interchangeably across a wide range of information retrieval applications. skos:exactMatch is a transitive property, and is a sub-property of skos:closeMatch. [SKOS 2009: http://www.w3.org/2004/02/skos/core#exactMatch]')
    narrowMatch: Optional[Union[rt.IdRef, Annotated[List[rt.IdRef], AfterValidator(rt.unique)]]] = Field(None, alias='skos:narrowMatch', description='Source definition: skos:narrowMatch is used to state a hierarchical mapping link between two conceptual resources in different concept schemes. [SKOS 2009: http://www.w3.org/2004/02/skos/core#narrowMatch]')
    relatedMatch: Optional[Union[rt.IdRef, Annotated[List[rt.IdRef], AfterValidator(rt.unique)]]] = Field(None, alias='skos:relatedMatch', description='Source definition: skos:relatedMatch is used to state an associative mapping link between two conceptual resources in different concept schemes. [SKOS 2009: http://www.w3.org/2004/02/skos/core#relatedMatch]')
    related: Optional[Union[Union[SkosConcept, rt.IdRef], Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:related', description='Source definition: Relates a concept to a concept with which there is an associative semantic relationship. [SKOS 2009: http://www.w3.org/2004/02/skos/core#related]')
    changeNote: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:changeNote', description='.. review 2 (F14): D25; SKOS Reference, section 7\n\nA note about a modification to a concept.\n\nSource definition: A note about a modification to a concept. [SKOS 2009: http://www.w3.org/2004/02/skos/core#changeNote]')
    editorialNote: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:editorialNote', description='.. review 2 (F14): D25; SKOS Reference, section 7\n\nA note for an editor, translator or maintainer of the vocabulary.\n\nSource definition: A note for an editor, translator or maintainer of the vocabulary. [SKOS 2009: http://www.w3.org/2004/02/skos/core#editorialNote]')
    historyNote: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:historyNote', description='.. review 2 (F14): D25; SKOS Reference, section 7\n\nA note about the past state, use or meaning of a concept.\n\nSource definition: A note about the past state/use/meaning of a concept. [SKOS 2009: http://www.w3.org/2004/02/skos/core#historyNote]')
    scopeNote: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:scopeNote', description='.. review 2 (F14): D25; SKOS Reference, section 7\n\nA note that helps to clarify the meaning or the use of a concept.\n\nSource definition: A note that helps to clarify the meaning and/or the use of a concept. [SKOS 2009: http://www.w3.org/2004/02/skos/core#scopeNote]')
    example: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:example', description='Source definition: An example of the use of a concept. [SKOS 2009: http://www.w3.org/2004/02/skos/core#example]')
    hiddenLabel: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:hiddenLabel', description='Source definition: A lexical label for a resource that should be hidden when generating visual displays of the resource, but should still be accessible to free text search operations. [SKOS 2009: http://www.w3.org/2004/02/skos/core#hiddenLabel]')

    @model_validator(mode='after')
    def _rule_R_CS_03(self):
        """[violation] R-CS-03: A concept is not its own broader concept."""
        n = rt.raw(self)
        if not (not any(rt.ident(v1) == rt.ident(n) for v1 in rt.get(n, 'skos:broader')) if "@id" in n else True):
            rt.report('R-CS-03', 'violation', 'R-CS-03: A concept is not its own broader concept.')
        return self

    @model_validator(mode='after')
    def _rule_R_CS_04(self):
        """[violation] R-CS-04: At most one prefLabel per language (SKOS integrity condition S14)."""
        n = rt.raw(self)
        if not (rt.unique_lang(rt.get(n, 'skos:prefLabel'))):
            rt.report('R-CS-04', 'violation', 'R-CS-04: At most one prefLabel per language (SKOS integrity condition S14).')
        return self


class SkosConceptScheme(rt.CdifNode):
    """The root object representing the concept scheme.
    
    Source definition: A set of concepts, optionally including statements about semantic relationships between those concepts. [SKOS 2009: http://www.w3.org/2004/02/skos/core#ConceptScheme]
    """

    CLASS: ClassVar[str] = 'skos:ConceptScheme'
    TYPE_VALUES: ClassVar[tuple] = ('skos:ConceptScheme',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    prefLabel: Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='skos:prefLabel', description='Preferred label. At most one per language (enforced by SHACL sh:uniqueLang).\n\nSource definition: The preferred lexical label for a resource, in a given language. [SKOS 2009: http://www.w3.org/2004/02/skos/core#prefLabel]')
    hasTopConcept: Union[SkosConcept, Annotated[List[SkosConcept], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='skos:hasTopConcept', description='Top-level concepts that have no skos:broader within this scheme. The JSON-LD hierarchy is rooted here — all child concepts are reached by traversing skos:narrower from these top concepts.\n\nSource definition: Relates, by convention, a concept scheme to a concept which is topmost in the broader/narrower concept hierarchies for that scheme, providing an entry point to these hierarchies. [SKOS 2009: http://www.w3.org/2004/02/skos/core#hasTopConcept]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]\n\nProfile note (cdifConceptScheme): Primary identifier for the concept scheme. CDIF core metadata property; takes precedence over dcterms:identifier.')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]\n\nProfile note (cdifConceptScheme): Date when the concept scheme was last modified. Takes precedence over dcterms:modified.")
    license: Optional[Union[Union[CdifLabeledLink, rt.IdRef, NonEmpty], Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]\n\nProfile note (cdifConceptScheme): License for the concept scheme. Takes precedence over dcterms:license.')
    conditionsOfAccess: Optional[Union[Union[CdifLabeledLink, rt.IdRef, NonEmpty], Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description="Source definition: URL of the item. [schema.org: https://schema.org/url]\n\nProfile note (cdifConceptScheme): Web location of a page describing the concept scheme. Default: 'missing'.")
    creator: Optional[Union[Annotated[rt.ListOf[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.list_len(1, None))], Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], Field(min_length=1), AfterValidator(rt.unique)]]] = Field(None, alias='schema:creator', description='Source definition: The creator/author of this CreativeWork. This is the same as the Author property for CreativeWork. [schema.org: https://schema.org/creator]')
    definition: Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='skos:definition', description='Formal definition of this concept.\n\nSource definition: A statement or formal explanation of the meaning of a concept. [SKOS 2009: http://www.w3.org/2004/02/skos/core#definition]')
    altLabel: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:altLabel', description='Alternative labels.\n\nSource definition: An alternative lexical label for a resource. [SKOS 2009: http://www.w3.org/2004/02/skos/core#altLabel]')
    note: Optional[Union[Union[rt.LangString, NonEmpty], Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]]] = Field(None, alias='skos:note', description='General note.\n\nSource definition: A general note, for any purpose. [SKOS 2009: http://www.w3.org/2004/02/skos/core#note]')
    subjectOf: Optional[CdifCatalogRecord] = Field(None, alias='schema:subjectOf', description='Source definition: A CreativeWork or Event about this Thing. [schema.org: https://schema.org/subjectOf]')
    version: Optional[Union[NonEmpty, Decimal]] = Field(None, alias='schema:version', description='Source definition: The version of the CreativeWork embodied by a specified resource. [schema.org: https://schema.org/version]')
    notation: Optional[Union[NonEmpty, Annotated[List[NonEmpty], AfterValidator(rt.unique)]]] = Field(None, alias='skos:notation', description='Classification codes. Should be unique within the scheme.\n\nSource definition: A notation, also known as classification code, is a string of characters such as "T58.5" or "303.4833" used to uniquely identify a concept within the scope of a given concept scheme. [SKOS 2009: http://www.w3.org/2004/02/skos/core#notation]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')

    @model_validator(mode='after')
    def _rule_ruleCSConformance(self):
        """[violation] A record of cdifConceptScheme declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5))."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/conceptscheme/2.0', 'cdif:conceptscheme/2.0')))):
            rt.report('ruleCSConformance', 'violation', 'A record of cdifConceptScheme declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5)).')
        return self

    @model_validator(mode='after')
    def _rule_R_CS_01(self):
        """[warning] R-CS-01: A concept scheme should have a licence or conditions of access."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:license')) or (rt.present(n, 'schema:conditionsOfAccess'))):
            rt.report('R-CS-01', 'warning', 'R-CS-01: A concept scheme should have a licence or conditions of access.')
        return self

    @model_validator(mode='after')
    def _rule_R_CS_05(self):
        """[violation] R-CS-05: At most one prefLabel per language on the concept scheme."""
        n = rt.raw(self)
        if not (rt.unique_lang(rt.get(n, 'skos:prefLabel'))):
            rt.report('R-CS-05', 'violation', 'R-CS-05: At most one prefLabel per language on the concept scheme.')
        return self

    @model_validator(mode='after')
    def _rule_recCSConceptSchemeIdentifier(self):
        """[warning] schema:identifier is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:identifier'))):
            rt.report('recCSConceptSchemeIdentifier', 'warning', 'schema:identifier is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_recCSConceptSchemeDateModified(self):
        """[warning] schema:dateModified is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:dateModified'))):
            rt.report('recCSConceptSchemeDateModified', 'warning', 'schema:dateModified is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_recCSConceptSchemeUrl(self):
        """[warning] schema:url is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:url'))):
            rt.report('recCSConceptSchemeUrl', 'warning', 'schema:url is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_recCSConceptSchemeSubjectOf(self):
        """[warning] schema:subjectOf is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:subjectOf'))):
            rt.report('recCSConceptSchemeSubjectOf', 'warning', 'schema:subjectOf is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_recCSConceptSchemeName(self):
        """[warning] schema:name is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:name'))):
            rt.report('recCSConceptSchemeName', 'warning', 'schema:name is recommended on skos:ConceptScheme in cdifConceptScheme: a record without it gets a warning (D56).')
        return self


class CdifIdentifier(rt.CdifNode):
    """cdif:Identifier: not selected by cdifConceptScheme. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:Identifier'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValue',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifLabeledLink(rt.CdifNode):
    """cdif:LabeledLink: not selected by cdifConceptScheme. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:LabeledLink'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaDataCatalog(rt.CdifNode):
    """schema:DataCatalog: not selected by cdifConceptScheme. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:DataCatalog'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DataCatalog',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaOrganization(rt.CdifNode):
    """schema:Organization: not selected by cdifConceptScheme. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:Organization'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Organization',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaPerson(rt.CdifNode):
    """schema:Person: not selected by cdifConceptScheme. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:Person'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Person',)
    IDENTITY: ClassVar[str] = 'optional'


_MODELS = [CdifCatalogRecord, SkosConcept, SkosConceptScheme, CdifIdentifier, CdifLabeledLink, SchemaDataCatalog, SchemaOrganization, SchemaPerson]
for _m in _MODELS:
    _m.model_rebuild()

Record = SkosConceptScheme
_TARGETS = {}
_ADAPTER = TypeAdapter(Record)


def validate(document: dict, composed: set | None = None):
    """Validate a record of this profile: a root class (D83 (8)), the duplicate-@id check (D83 (4)) and the
    classes selected but not reachable through this profile's properties (A2)."""
    global COMPOSED
    COMPOSED = set(composed or ()) | {PROFILE}
    dup = rt.duplicate_ids(document)
    if dup:
        raise ValueError(f"two node objects share an @id: {', '.join(dup)}")
    rec = _ADAPTER.validate_python(document)
    rt.apply_targets(document, _TARGETS)
    return rec
