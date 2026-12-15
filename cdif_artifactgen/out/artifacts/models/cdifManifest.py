"""CDIF profile cdifManifest (https://w3id.org/cdif/manifest/2.0): Pydantic models generated from the resolved workbook model; do not edit.

Open (D82 (3)): properties the profile does not select are kept as extra fields. A record of this profile must also
satisfy the profiles it depends on (cdifCore); validate it with each of their modules
(Pydantic entry modules are not generated in this prototype).

Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).
Rules not evaluated on the JSON document (graph only, or needing the entry point):
  none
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

PROFILE = 'cdifManifest'
CONFORMS_TO = 'https://w3id.org/cdif/manifest/2.0'
DEPENDS_ON = ('cdifCore',)
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

Decimal = Union[StrictInt, StrictFloat]
HexBinary = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^([0-9A-Fa-f]{2})*$')]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]
XsdAnyURI = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^\\S*$')]

class SchemaDataDownload(rt.CdifNode):
    """file-based access to a resource via URL; the DataDownload object provides a link to get the resource content, along with information about the serialization format and conventions used.
    
    Source definition: All or part of a Dataset in downloadable form. [schema.org: https://schema.org/DataDownload]
    """

    CLASS: ClassVar[str] = 'schema:DataDownload'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DataDownload',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[SchemaMediaObject], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    hasPhysicalMapping: Optional[Annotated[List[Union[CdifPhysicalMapping, CdifTextMapping, CdifLocatorMapping]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:hasPhysicalMapping', description='Distribution-level characterization — properties describing the physical file(s) on schema:distribution (e.g. character set, content size). Per-field physical mappings linking the variable measured to the physical representation in the file - column index, format, physical data type, null sequence, etc. Each item is a cdifPhysicalMapping or one of its specializations (cdifTextMapping for tabular text, cdifLocatorMapping for structured data); the dataset-type branches below tighten the item type. Note on file-size properties. Earlier drafts defined cdif:fileSize / cdif:fileSizeUofM; t\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalDataSet_has_PhysicalMapping]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')
    size: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:size', description="Source definition: A standardized size of a product or creative work, specified either through a simple textual string (for example 'XL', '32Wx34L'), a QuantitativeValue with a unitCode, or a comprehensive and structured SizeSpecification; in other cases, the width, height, depth and weight properties may be more applicable. [schema.org: https://schema.org/size]")
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    checksum: Optional[SpdxChecksum] = Field(None, alias='spdx:checksum', description="Checksum string that is 'footprint' of the described file to enable testing for file modification. Algorithm used is specified by spdx:algorithm property.\n\nSource definition: The checksum property provides a mechanism that can be used to verify that the contents of a File or Package have not changed. [SPDX 2.3: http://spdx.org/rdf/terms#checksum]")
    additionalType: Optional[Annotated[List[Union[SchemaDefinedTerm, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    contentSize: Optional[NonEmpty] = Field(None, alias='schema:contentSize', description='Source definition: File size in (mega/kilo)bytes. [schema.org: https://schema.org/contentSize]')
    width: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:width', description='Source definition: The width of the item. [schema.org: https://schema.org/width]')
    height: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:height', description='Source definition: The height of the item. [schema.org: https://schema.org/height]')

    @model_validator(mode='after')
    def _rule_R_MF_01(self):
        """[violation] R-MF-01: A bundle distribution lists its member files."""
        n = rt.raw(self)
        if not ((not (rt.type_contains(n, ('schema:Collection',)))) or (1 <= len(rt.get(n, 'schema:hasPart')))):
            rt.report('R-MF-01', 'violation', 'R-MF-01: A bundle distribution lists its member files.')
        return self

    @model_validator(mode='after')
    def _rule_R_MF_02(self):
        """[violation] R-MF-02: A file inside an archive is a MediaObject and not independently retrievable."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:hasPart'), lambda v1: (rt.type_contains(v1, ('schema:MediaObject',))) and (not (rt.type_contains(v1, ('schema:DataDownload',)))))):
            rt.report('R-MF-02', 'violation', 'R-MF-02: A file inside an archive is a MediaObject and not independently retrievable.')
        return self

    @model_validator(mode='after')
    def _rule_recMFDataDownloadHasPhysicalMapping(self):
        """[warning] cdif:hasPhysicalMapping is recommended on schema:DataDownload in cdifManifest: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:hasPhysicalMapping'))):
            rt.report('recMFDataDownloadHasPhysicalMapping', 'warning', 'cdif:hasPhysicalMapping is recommended on schema:DataDownload in cdifManifest: a record without it gets a warning (D56).')
        return self


class SchemaDataset(rt.CdifNode):
    """A collection of data described by a CDIF metadata record; the root class of the CDIF profiles (profileRoot, D12). CDIF adopts schema:Dataset; see the Source definition.
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'schema:Dataset'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    subjectOf: CdifCatalogRecord = Field(alias='schema:subjectOf', description='Source definition: A CreativeWork or Event about this Thing. [schema.org: https://schema.org/subjectOf]\n\nProfile note (cdifManifest): (required) conformance statement in the subjectOf/dcat:catalogRecord must include "dcterms:conformsTo" includes    "https://w3id.org/cdif/manifest/1.1"')
    hasPart: Optional[Annotated[List[Union[SchemaCreativeWork, rt.IdRef, SchemaDataDownload, SchemaDataset, SchemaMediaObject]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description="Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]\n\nProfile note (cdifManifest): A bundle distribution is marked positively, by including schema:Collection in its @type alongside schema:DataDownload. When that marker is present the distribution MUST carry schema:hasPart enumerating the member files, each a schema:MediaObject. The archive's media type goes in schema:encodingFormat and is not the trigger — an earlier version keyed off application/zip, which meant the rule silently failed to apply to tar, 7z, or any other bundle format.")
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    contentUrl: Optional[XsdAnyURI] = Field(None, alias='schema:contentUrl', description='Source definition: Actual bytes of the media object, for example the image file or video file. [schema.org: https://schema.org/contentUrl]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_ruleMFConformance(self):
        """[violation] A record of cdifManifest declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5))."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/manifest/2.0', 'cdif:manifest/2.0')))):
            rt.report('ruleMFConformance', 'violation', 'A record of cdifManifest declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5)).')
        return self

    @model_validator(mode='after')
    def _rule_recMFDatasetDistribution(self):
        """[warning] schema:distribution is recommended on schema:Dataset in cdifManifest: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:distribution'))):
            rt.report('recMFDatasetDistribution', 'warning', 'schema:distribution is recommended on schema:Dataset in cdifManifest: a record without it gets a warning (D56).')
        return self


class SchemaMediaObject(rt.CdifNode):
    """Source definition: A media object, such as an image, video, audio, or text object embedded in a web page or a downloadable dataset i.e. DataDownload. Note that a creative work may have many media objects associated with it on the same web page. For example, a page about a single song (MusicRecording) may have a music video (VideoObject), and a high and low bandwidth audio stream (2 AudioObject's). [schema.org: https://schema.org/MediaObject]"""

    CLASS: ClassVar[str] = 'schema:MediaObject'
    TYPE_VALUES: ClassVar[tuple] = ('schema:MediaObject',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')
    size: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:size', description="Source definition: A standardized size of a product or creative work, specified either through a simple textual string (for example 'XL', '32Wx34L'), a QuantitativeValue with a unitCode, or a comprehensive and structured SizeSpecification; in other cases, the width, height, depth and weight properties may be more applicable. [schema.org: https://schema.org/size]")
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    checksum: Optional[SpdxChecksum] = Field(None, alias='spdx:checksum', description="Checksum string that is 'footprint' of the described file to enable testing for file modification. Algorithm used is specified by spdx:algorithm property.\n\nSource definition: The checksum property provides a mechanism that can be used to verify that the contents of a File or Package have not changed. [SPDX 2.3: http://spdx.org/rdf/terms#checksum]")
    additionalType: Optional[Annotated[List[Union[SchemaDefinedTerm, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    contentSize: Optional[NonEmpty] = Field(None, alias='schema:contentSize', description='Source definition: File size in (mega/kilo)bytes. [schema.org: https://schema.org/contentSize]')
    width: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:width', description='Source definition: The width of the item. [schema.org: https://schema.org/width]')
    height: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:height', description='Source definition: The height of the item. [schema.org: https://schema.org/height]')


class SchemaQuantitativeValue(rt.CdifNode):
    """object that specifies a numeric value and units of measure
    
    Source definition: A point value or interval for product characteristics and other purposes. [schema.org: https://schema.org/QuantitativeValue]
    """

    CLASS: ClassVar[str] = 'schema:QuantitativeValue'
    TYPE_VALUES: ClassVar[tuple] = ('schema:QuantitativeValue',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    value: Decimal = Field(alias='schema:value', description="Source definition: The value of a QuantitativeValue (including Observation) or property value node. * For QuantitativeValue and MonetaryAmount, the recommended type for values is 'Number'. * For PropertyValue, it can be 'Text', 'Number', 'Boolean', 'StructuredValue' or 'QualitativeValue'. * Use values from 0123456789 (Unicode 'DIGIT ZERO' (U+0030) to 'DIGIT NINE' (U+0039)) rather than superficially similar Unicode symbols. * Use '.' (Unicode 'FULL STOP' (U+002E)) rather than ',' to indicate a decimal point. Avoid using these symbols as a readability separator. [schema.org: https://schema.org/value]")
    unitText: Optional[NonEmpty] = Field(None, alias='schema:unitText', description="Source definition: A string or text indicating the unit of measurement. Useful if you cannot provide a standard unit code for <a href='unitCode'>unitCode</a>. [schema.org: https://schema.org/unitText]")


class SpdxChecksum(rt.CdifNode):
    """Source definition: A Checksum is value that allows the contents of a file to be authenticated. Even small changes to the content of the file will change its checksum. This class allows the results of a variety of checksum and cryptographic message digest algorithms to be represented. [SPDX 2.3: http://spdx.org/rdf/terms#Checksum]"""

    CLASS: ClassVar[str] = 'spdx:Checksum'
    TYPE_VALUES: ClassVar[tuple] = ('spdx:Checksum',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    algorithm: Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty] = Field(alias='spdx:algorithm', description='Name or identifier for the algorithm used to calculate the checksum.\n\nSource definition: Identifies the algorithm used to produce the subject Checksum. Currently, SHA-1 is the only supported algorithm. It is anticipated that other algorithms will be supported at a later time. [SPDX 2.3: http://spdx.org/rdf/terms#algorithm]\n\nProfile note (cdifManifest): (Required) Name or identifier for the algorithm used to calculate the checksum. type: string')
    checksumValue: HexBinary = Field(alias='spdx:checksumValue', description='the checksum string.\n\nSource definition: The checksumValue property provides a lower case hexidecimal encoded digest value produced using a specific algorithm. [SPDX 2.3: http://spdx.org/rdf/terms#checksumValue]\n\nProfile note (cdifManifest): (required) the checksum string. type: string')


class CdifCatalogRecord(rt.CdifNode):
    """cdif:CatalogRecord: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:CatalogRecord'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'


class CdifLocatorMapping(rt.CdifNode):
    """cdif:LocatorMapping: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:LocatorMapping'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:LocatorMapping',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifPhysicalMapping(rt.CdifNode):
    """cdif:PhysicalMapping: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:PhysicalMapping'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:PhysicalMapping',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifTextMapping(rt.CdifNode):
    """cdif:TextMapping: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:TextMapping'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:TextMapping',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaCreativeWork(rt.CdifNode):
    """schema:CreativeWork: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:CreativeWork'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaDefinedTerm(rt.CdifNode):
    """schema:DefinedTerm: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:DefinedTerm'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DefinedTerm',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaWebAPI(rt.CdifNode):
    """schema:WebAPI: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:WebAPI'
    TYPE_VALUES: ClassVar[tuple] = ('schema:WebAPI',)
    IDENTITY: ClassVar[str] = 'optional'


class SkosConcept(rt.CdifNode):
    """skos:Concept: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'skos:Concept'
    TYPE_VALUES: ClassVar[tuple] = ('skos:Concept',)
    IDENTITY: ClassVar[str] = 'required'


_MODELS = [SchemaDataDownload, SchemaDataset, SchemaMediaObject, SchemaQuantitativeValue, SpdxChecksum, CdifCatalogRecord, CdifLocatorMapping, CdifPhysicalMapping, CdifTextMapping, SchemaCreativeWork, SchemaDefinedTerm, SchemaWebAPI, SkosConcept]
for _m in _MODELS:
    _m.model_rebuild()

Record = SchemaDataset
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
