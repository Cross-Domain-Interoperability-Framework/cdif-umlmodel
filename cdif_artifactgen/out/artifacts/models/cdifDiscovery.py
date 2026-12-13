"""CDIF profile cdifDiscovery (https://w3id.org/cdif/discovery/1.1): Pydantic models generated from the resolved workbook model; do not edit.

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

PROFILE = 'cdifDiscovery'
CONFORMS_TO = 'https://w3id.org/cdif/discovery/1.1'
DEPENDS_ON = ('cdifCore',)
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

Decimal = Union[StrictInt, StrictFloat]
Iso8601Interval = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^([1-2][0-9]{3}(-(0[1-9]|1[0-2])(-([0-2][0-9]|3[0-1]))?)?|\\.\\.)/([1-2][0-9]{3}(-(0[1-9]|1[0-2])(-([0-2][0-9]|3[0-1]))?)?|\\.\\.)$')]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]
XsdAnyURI = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^\\S*$')]
XsdDate = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdDateTime = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\\.[0-9]+)?|24:00:00(\\.0+)?)(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYear = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYearMonth = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]

class CdifVariableMeasured(rt.CdifNode):
    """A variable described with the schema.org PropertyValue shape at schema:variableMeasured (Core IG, "Polymorphism of PropertyValue"). Serialized as schema:PropertyValue; a cdi:InstanceVariable may carry it as a co-type when Discovery and Data Description are composed (D58).
    
    Source definition: A property-value pair, e.g. representing a feature of a product or place. Use the 'name' property for the name of the property. If there is an additional human-readable version of the value, put that into the 'description' property. Always use specific schema.org properties when a) they exist and b) you can populate them. Using PropertyValue as a substitute will typically not trigger the same effect as using the original, specific property. [schema.org: https://schema.org/PropertyValue]
    """

    CLASS: ClassVar[str] = 'cdif:VariableMeasured'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValue',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    alternateName: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:alternateName', description='Source definition: An alias for the item. [schema.org: https://schema.org/alternateName]')
    propertyID: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:propertyID', description='Source definition: A commonly used identifier for the characteristic represented by the property, e.g. a manufacturer or a standard code for a property. propertyID can be (1) a prefixed string, mainly meant to be used with standards for product properties; (2) a site-specific, non-prefixed string (e.g. the primary key of the property or the vendor-specific ID of the property), or (3) a URL indicating the type of the property, either pointing to an external vocabulary, or a Web resource that describes the property (e.g. a glossary entry). Standards bodies should promote a standard prefix for the identifiers of properties from their standards. [schema.org: https://schema.org/propertyID]')
    measurementTechnique: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='schema:measurementTechnique', description='Source definition: A technique, method or technology used in an Observation, StatisticalVariable or Dataset (or DataDownload, DataCatalog), corresponding to the method used for measuring the corresponding variable(s) (for datasets, described using variableMeasured; for Observation, a StatisticalVariable). Often but not necessarily each variableMeasured will have an explicit representation as (or mapping to) an property such as those defined in Schema.org, or other RDF vocabularies and "knowledge graphs". In that case the subproperty of variableMeasured called measuredProperty is applicable. The measurementTechnique property helps when extra clarification is needed about how a measuredProperty was measured. This is oriented towards scientific and scholarly dataset publication but may have broader applicability; it is not intended as a full representation of measurement, but can often serve as a high level summary for dataset discovery. For example, if variableMeasured is: molecule concentration, measurementTechnique could be: "mass spectrometry" or "nmr spectroscopy" or "colorimetry" or "immunofluorescence". If the variableMeasured is "depression rating", the measurementTechnique could be "Zung Scale" or "HAM-D" or "Beck Depression Inventory". If there are several variableMeasured properties recorded for some given data object, use a PropertyValue for each variableMeasured and attach the corresponding measurementTechnique. The value can also be from an enumeration, organized as a MeasurementMethodEnum. [schema.org: https://schema.org/measurementTechnique]')
    unitText: Optional[NonEmpty] = Field(None, alias='schema:unitText', description="Source definition: A string or text indicating the unit of measurement. Useful if you cannot provide a standard unit code for <a href='unitCode'>unitCode</a>. [schema.org: https://schema.org/unitText]")
    unitCode: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='schema:unitCode', description='Source definition: The unit of measurement given using the UN/CEFACT Common Code (3 characters) or a URL. Other codes than the UN/CEFACT Common Code may be used with a prefix followed by a colon. [schema.org: https://schema.org/unitCode]')
    minValue: Optional[Decimal] = Field(None, alias='schema:minValue', description='Source definition: The lower value of some characteristic or property. [schema.org: https://schema.org/minValue]')
    maxValue: Optional[Decimal] = Field(None, alias='schema:maxValue', description='Source definition: The upper value of some characteristic or property. [schema.org: https://schema.org/maxValue]')
    url: Optional[Union[CdifLabeledLink, XsdAnyURI]] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')

    @model_validator(mode='after')
    def _rule_R_CORE_10b(self):
        """[violation] R-CORE-10b: A URI- or CURIE-like value of schema:propertyID is written as {"@id": ...}, not as a string."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:propertyID'), lambda v1: (not (rt.is_literal(v1))) or (not (rt.matches(v1, '^[A-Za-z][A-Za-z0-9+.-]*:\\S+$'))))):
            rt.report('R-CORE-10b', 'violation', 'R-CORE-10b: A URI- or CURIE-like value of schema:propertyID is written as {"@id": ...}, not as a string.')
        return self

    @model_validator(mode='after')
    def _rule_R_DISC_12(self):
        """[violation] R-DISC-12: The minimum value of a measured variable is not greater than its maximum value (schema.org: minValue and maxValue are the lower and the upper value of the characteristic)."""
        n = rt.raw(self)
        if not (all(rt.number(v1) is None or rt.number(v2) is None or rt.number(v1) <= rt.number(v2) for v1 in rt.get(n, 'schema:minValue') for v2 in rt.get(n, 'schema:maxValue'))):
            rt.report('R-DISC-12', 'violation', 'R-DISC-12: The minimum value of a measured variable is not greater than its maximum value (schema.org: minValue and maxValue are the lower and the upper value of the characteristic).')
        return self

    @model_validator(mode='after')
    def _rule_recDISCVariableMeasuredPropertyID(self):
        """[warning] schema:propertyID is recommended on cdif:VariableMeasured in cdifDiscovery: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:propertyID'))):
            rt.report('recDISCVariableMeasuredPropertyID', 'warning', 'schema:propertyID is recommended on cdif:VariableMeasured in cdifDiscovery: a record without it gets a warning (D56).')
        return self


class DqvQualityMeasurement(rt.CdifNode):
    """Source definition: Represents the evaluation of a given dataset (or dataset distribution) against a specific quality metric. [DQV 2016: http://www.w3.org/ns/dqv#QualityMeasurement]"""

    CLASS: ClassVar[str] = 'dqv:QualityMeasurement'
    TYPE_VALUES: ClassVar[tuple] = ('dqv:QualityMeasurement',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isMeasurementOf: Union[SchemaDefinedTerm, rt.IdRef, NonEmpty] = Field(alias='dqv:isMeasurementOf', description='Source definition: Indicates the metric being observed. [DQV 2016: http://www.w3.org/ns/dqv#isMeasurementOf]')
    value: Union[SchemaDefinedTerm, NonEmpty] = Field(alias='dqv:value', description='Source definition: Refers to values computed by metric. [DQV 2016: http://www.w3.org/ns/dqv#value]')


class SchemaDataset(rt.CdifNode):
    """A collection of data described by a CDIF metadata record; the root class of the CDIF profiles (profileRoot, D12). CDIF adopts schema:Dataset; see the Source definition.
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'schema:Dataset'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    measurementTechnique: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:measurementTechnique', description='Source definition: A technique, method or technology used in an Observation, StatisticalVariable or Dataset (or DataDownload, DataCatalog), corresponding to the method used for measuring the corresponding variable(s) (for datasets, described using variableMeasured; for Observation, a StatisticalVariable). Often but not necessarily each variableMeasured will have an explicit representation as (or mapping to) an property such as those defined in Schema.org, or other RDF vocabularies and "knowledge graphs". In that case the subproperty of variableMeasured called measuredProperty is applicable. The measurementTechnique property helps when extra clarification is needed about how a measuredProperty was measured. This is oriented towards scientific and scholarly dataset publication but may have broader applicability; it is not intended as a full representation of measurement, but can often serve as a high level summary for dataset discovery. For example, if variableMeasured is: molecule concentration, measurementTechnique could be: "mass spectrometry" or "nmr spectroscopy" or "colorimetry" or "immunofluorescence". If the variableMeasured is "depression rating", the measurementTechnique could be "Zung Scale" or "HAM-D" or "Beck Depression Inventory". If there are several variableMeasured properties recorded for some given data object, use a PropertyValue for each variableMeasured and attach the corresponding measurementTechnique. The value can also be from an enumeration, organized as a MeasurementMethodEnum. [schema.org: https://schema.org/measurementTechnique]')
    variableMeasured: Optional[Annotated[List[CdifVariableMeasured], AfterValidator(rt.unique)]] = Field(None, alias='schema:variableMeasured', description='Source definition: The variableMeasured property can indicate (repeated as necessary) the variables that are measured in some dataset, either described as text or as pairs of identifier and description using PropertyValue, or more explicitly as a StatisticalVariable. [schema.org: https://schema.org/variableMeasured]')
    spatialCoverage: Optional[Annotated[List[SchemaPlace], AfterValidator(rt.unique)]] = Field(None, alias='schema:spatialCoverage', description='Source definition: The spatialCoverage of a CreativeWork indicates the place(s) which are the focus of the content. It is a subproperty of contentLocation intended primarily for more technical and detailed materials. For example with a Dataset, it indicates areas that the dataset describes: a dataset of New York weather would have spatialCoverage which was the place: the state of New York. [schema.org: https://schema.org/spatialCoverage]')
    temporalCoverage: Optional[Annotated[List[Union[TimeProperInterval, TimeInstant, XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime, Iso8601Interval]], AfterValidator(rt.unique)]] = Field(None, alias='schema:temporalCoverage', description='Source definition: The temporalCoverage of a CreativeWork indicates the period that the content applies to, i.e. that it describes, either as a DateTime or as a textual string indicating a time period in ISO 8601 time interval format. In the case of a Dataset it will typically indicate the relevant time period in a precise notation (e.g. for a 2011 census dataset, the year 2011 would be written "2011/2012"). Other forms of content, e.g. ScholarlyArticle, Book, TVSeries or TVEpisode, may indicate their temporalCoverage in broader terms - textually or via well-known URL. Written works such as books may sometimes have precise temporal coverage too, e.g. a work set in 1939 - 1945 can be indicated in ISO 8601 interval format format via "1939/1945". Open-ended date ranges can be written with ".." in place of the end date. For example, "2015-11/.." indicates a range beginning in November 2015 and with no specified final date. This is tentative and might be updated in future when ISO 8601 is officially updated. [schema.org: https://schema.org/temporalCoverage]')
    hasQualityMeasurement: Optional[Annotated[List[DqvQualityMeasurement], AfterValidator(rt.unique)]] = Field(None, alias='dqv:hasQualityMeasurement', description='Source definition: Refers to the performed quality measurements. Quality measurements can be performed to any kind of resource (e.g., a dataset, a linkset, a graph, a set of triples). However, in the DQV context, this property is generally expected to be used in statements in which subjects are instances of dcat:Dataset or dcat:Distribution. [DQV 2016: http://www.w3.org/ns/dqv#hasQualityMeasurement]')

    @model_validator(mode='after')
    def _rule_ruleDISCConformance(self):
        """[violation] A record of cdifDiscovery declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5))."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/discovery/1.1', 'cdif:discovery/1.1')))):
            rt.report('ruleDISCConformance', 'violation', 'A record of cdifDiscovery declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5)).')
        return self


class SchemaDefinedTerm(rt.CdifNode):
    """A schema:DefinedTerm represents a concept drawn from a controlled vocabulary, providing a human-readable name together with a resolvable identifier and a link to the vocabulary that defines it.
    
    Source definition: A word, name, acronym, phrase, etc. with a formal definition. Often used in the context of category or subject classification, glossaries or dictionaries, product or creative work types, etc. Use the name property for the term being defined, use termCode if the term has an alpha-numeric code allocated, use description to provide the definition of the term. Use the about property to specify what the term is about. [schema.org: https://schema.org/DefinedTerm]
    """

    CLASS: ClassVar[str] = 'schema:DefinedTerm'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DefinedTerm',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    identifier: Optional[Union[CdifIdentifier, XsdAnyURI]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    termCode: Optional[NonEmpty] = Field(None, alias='schema:termCode', description='Source definition: A code that identifies this DefinedTerm within a DefinedTermSet. [schema.org: https://schema.org/termCode]\n\nProfile note (cdifDiscovery): A representative code for this keyword in the controlled vocabulary. Analogous to skos:Notation.')
    inDefinedTermSet: Optional[NonEmpty] = Field(None, alias='schema:inDefinedTermSet', description='Source definition: A DefinedTermSet that contains this term. [schema.org: https://schema.org/inDefinedTermSet]')


class SchemaGeoCoordinates(rt.CdifNode):
    """A point location specified with latitude and longitude in decimal degrees, using the WGS84 spatial reference system.
    
    Source definition: The geographic coordinates of a place or event. [schema.org: https://schema.org/GeoCoordinates]
    """

    CLASS: ClassVar[str] = 'schema:GeoCoordinates'
    TYPE_VALUES: ClassVar[tuple] = ('schema:GeoCoordinates',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    latitude: Decimal = Field(alias='schema:latitude', description='Source definition: The latitude of a location. For example \\37.42242\\ (WGS 84). [schema.org: https://schema.org/latitude]')
    longitude: Decimal = Field(alias='schema:longitude', description='Source definition: The longitude of a location. For example \\-122.08585\\ (WGS 84). [schema.org: https://schema.org/longitude]')

    @model_validator(mode='after')
    def _rule_rangeGeoCoordinatesLatitude(self):
        """[violation] Every value of schema:latitude on schema:GeoCoordinates must be between -90 and 90 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:latitude'), lambda v1: rt.number(v1) is None or -90.0 <= rt.number(v1) <= 90.0)):
            rt.report('rangeGeoCoordinatesLatitude', 'violation', 'Every value of schema:latitude on schema:GeoCoordinates must be between -90 and 90 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangeGeoCoordinatesLongitude(self):
        """[violation] Every value of schema:longitude on schema:GeoCoordinates must be between -180 and 180 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:longitude'), lambda v1: rt.number(v1) is None or -180.0 <= rt.number(v1) <= 180.0)):
            rt.report('rangeGeoCoordinatesLongitude', 'violation', 'Every value of schema:longitude on schema:GeoCoordinates must be between -180 and 180 (D66).')
        return self


class SchemaGeoShape(rt.CdifNode):
    """CDIF limits schema:GeoShape to a box or line (schema.org includes other options). Point locations are tuples of {latitude east-longitude} (y x). (documentation from Science on Schema.org (https://github.com/ESIPFed/science-on-schema.org/blob/develop/guides/Dataset.md#spatial-coverage) see details there)
    
    Source definition: The geographic shape of a place. A GeoShape can be described using several properties whose values are based on latitude/longitude pairs. Either whitespace or commas can be used to separate latitude and longitude; whitespace should be used when writing a list of several such points. [schema.org: https://schema.org/GeoShape]
    """

    CLASS: ClassVar[str] = 'schema:GeoShape'
    TYPE_VALUES: ClassVar[tuple] = ('schema:GeoShape',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    box: Optional[NonEmpty] = Field(None, alias='schema:box', description='Source definition: A box is the area enclosed by the rectangle formed by two points. The first point is the lower corner, the second point is the upper corner. A box is expressed as two points separated by a space character. [schema.org: https://schema.org/box]')
    line: Optional[NonEmpty] = Field(None, alias='schema:line', description='Source definition: A line is a point-to-point path consisting of two or more points. A line is expressed as a series of two or more point objects separated by space. [schema.org: https://schema.org/line]')

    @model_validator(mode='after')
    def _rule_R_DISC_02(self):
        """[violation] R-DISC-02: A GeoShape needs a box or a line."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:box')) or (rt.present(n, 'schema:line'))):
            rt.report('R-DISC-02', 'violation', 'R-DISC-02: A GeoShape needs a box or a line.')
        return self


class SchemaPlace(rt.CdifNode):
    """Source definition: Entities that have a somewhat fixed, physical extension. [schema.org: https://schema.org/Place]"""

    CLASS: ClassVar[str] = 'schema:Place'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Place',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    identifier: Optional[Union[CdifIdentifier, XsdAnyURI]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    alternateName: Optional[Annotated[List[Union[SchemaDefinedTerm, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:alternateName', description='Source definition: An alias for the item. [schema.org: https://schema.org/alternateName]')
    additionalType: Optional[Annotated[List[Union[SchemaDefinedTerm, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    geo: Optional[Union[SchemaGeoCoordinates, SchemaGeoShape]] = Field(None, alias='schema:geo', description='Source definition: The geo coordinates of the place. [schema.org: https://schema.org/geo]')
    hasGeometry: Optional[Union[SfPoint, SfLineString, SfPolygon, SfMultiPoint, SfMultiLineString, SfMultiPolygon, SfGeometryCollection]] = Field(None, alias='geosparql:hasGeometry', description='Source definition: A spatial representation for a given Feature. [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#hasGeometry]')

    @model_validator(mode='after')
    def _rule_R_DISC_01(self):
        """[violation] R-DISC-01: A place needs a name, an identifier, a geo location or a geometry."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:name')) or (rt.present(n, 'schema:identifier')) or (rt.present(n, 'schema:geo')) or (rt.present(n, 'geosparql:hasGeometry'))):
            rt.report('R-DISC-01', 'violation', 'R-DISC-01: A place needs a name, an identifier, a geo location or a geometry.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_10e(self):
        """[violation] R-CORE-10e: A URI- or CURIE-like value of schema:additionalType is written as {"@id": ...}, not as a string."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:additionalType'), lambda v1: (not (rt.is_literal(v1))) or (not (rt.matches(v1, '^[A-Za-z][A-Za-z0-9+.-]*:\\S+$'))))):
            rt.report('R-CORE-10e', 'violation', 'R-CORE-10e: A URI- or CURIE-like value of schema:additionalType is written as {"@id": ...}, not as a string.')
        return self


class SchemaPropertyValueSpecification(rt.CdifNode):
    """Description of the kind of value expected for a parameter value.
    
    Source definition: A Property value specification. [schema.org: https://schema.org/PropertyValueSpecification]
    """

    CLASS: ClassVar[str] = 'schema:PropertyValueSpecification'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValueSpecification',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    valueName: NonEmpty = Field(alias='schema:valueName', description="Source definition: Indicates the name of the PropertyValueSpecification to be used in URL templates and form encoding in a manner analogous to HTML's input@name. [schema.org: https://schema.org/valueName]")
    description: NonEmpty = Field(alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    valueRequired: Optional[StrictBool] = Field(None, alias='schema:valueRequired', description='Source definition: Whether the property must be filled in to complete the action. Default is false. [schema.org: https://schema.org/valueRequired]')
    valuePattern: Optional[NonEmpty] = Field(None, alias='schema:valuePattern', description='Source definition: Specifies a regular expression for testing literal values according to the HTML spec. [schema.org: https://schema.org/valuePattern]')


class SfGeometryCollection(rt.CdifNode):
    """Source definition: A GeometryCollection is a geometric object that is a collection of some number of geometric objects. All the elements in a GeometryCollection shall be in the same Spatial Reference System. This is also the Spatial Reference System for the GeometryCollection. GeometryCollection places no other constraints on its elements. Subclasses of GeometryCollection may restrict membership based on dimension and may also place other constraints on the degree of spatial overlap between elements. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#GeometryCollection]"""

    CLASS: ClassVar[str] = 'sf:GeometryCollection'
    TYPE_VALUES: ClassVar[tuple] = ('sf:GeometryCollection',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_11(self):
        """[warning] R-DISC-11: The WKT of a sf:GeometryCollection starts with the keyword GEOMETRYCOLLECTION (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?GEOMETRYCOLLECTION(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-11', 'warning', 'R-DISC-11: The WKT of a sf:GeometryCollection starts with the keyword GEOMETRYCOLLECTION (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class SfLineString(rt.CdifNode):
    """Source definition: A LineString is a Curve with linear interpolation between Points. Each consecutive pair of Points defines a Line segment. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#LineString]"""

    CLASS: ClassVar[str] = 'sf:LineString'
    TYPE_VALUES: ClassVar[tuple] = ('sf:LineString',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_06(self):
        """[warning] R-DISC-06: The WKT of a sf:LineString starts with the keyword LINESTRING (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?LINESTRING(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-06', 'warning', 'R-DISC-06: The WKT of a sf:LineString starts with the keyword LINESTRING (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class SfMultiLineString(rt.CdifNode):
    """Source definition: A MultiLineString is a MultiCurve whose elements are LineStrings. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#MultiLineString]"""

    CLASS: ClassVar[str] = 'sf:MultiLineString'
    TYPE_VALUES: ClassVar[tuple] = ('sf:MultiLineString',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_09(self):
        """[warning] R-DISC-09: The WKT of a sf:MultiLineString starts with the keyword MULTILINESTRING (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?MULTILINESTRING(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-09', 'warning', 'R-DISC-09: The WKT of a sf:MultiLineString starts with the keyword MULTILINESTRING (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class SfMultiPoint(rt.CdifNode):
    """Source definition: A MultiPoint is a 0-dimensional GeometryCollection. The elements of a MultiPoint are restricted to Points. ThePoints are not connected or ordered in any semantically important way. A MultiPoint is simple if no two Points in the MultiPoint are equal (have identical coordinate values in X and Y). Every MultiPoint is spatially equal to a simple Multipoint. The boundary of a MultiPoint is the empty set. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#MultiPoint]"""

    CLASS: ClassVar[str] = 'sf:MultiPoint'
    TYPE_VALUES: ClassVar[tuple] = ('sf:MultiPoint',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_08(self):
        """[warning] R-DISC-08: The WKT of a sf:MultiPoint starts with the keyword MULTIPOINT (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?MULTIPOINT(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-08', 'warning', 'R-DISC-08: The WKT of a sf:MultiPoint starts with the keyword MULTIPOINT (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class SfMultiPolygon(rt.CdifNode):
    """Source definition: A MultiPolygon is a MultiSurface whose elements are Polygons. The assertions for MultiPolygons are as follows. a) The interiors of 2 Polygons that are elements of a MultiPolygon may not intersect. b) The boundaries of any 2 Polygons that are elements of a MultiPolygon may not cross and may touch at only a finite number of Points. c) A MultiPolygon is defined as topologically closed. d) A MultiPolygon may not have cut lines, spikes or punctures, a MultiPolygon is a regular closed Point set, e) The interior of a MultiPolygon with more than 1 Polygon is not connected; the number of connected components of the interior of a MultiPolygon is equal to the number of Polygons in the MultiPolygon. The boundary of a MultiPolygon is a set of closed Curves (LineStrings) corresponding to the boundaries of its element Polygons. Each Curve in the boundary of the MultiPolygon is in the boundary of exactly 1 element Polygon, and every Curve in the boundary of an element Polygon is in the boundary of the MultiPolygon. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#MultiPolygon]"""

    CLASS: ClassVar[str] = 'sf:MultiPolygon'
    TYPE_VALUES: ClassVar[tuple] = ('sf:MultiPolygon',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_10(self):
        """[warning] R-DISC-10: The WKT of a sf:MultiPolygon starts with the keyword MULTIPOLYGON (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?MULTIPOLYGON(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-10', 'warning', 'R-DISC-10: The WKT of a sf:MultiPolygon starts with the keyword MULTIPOLYGON (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class SfPoint(rt.CdifNode):
    """Source definition: A Point is a 0-dimensional geometric object and represents a single location in coordinate space. A Point has an x-coordinate value, a y-coordinate value. If called for by the associated Spatial Reference System, it may also have coordinate values for z and m. The boundary of a Point is the empty set. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#Point]"""

    CLASS: ClassVar[str] = 'sf:Point'
    TYPE_VALUES: ClassVar[tuple] = ('sf:Point',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_05(self):
        """[warning] R-DISC-05: The WKT of a sf:Point starts with the keyword POINT (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?POINT(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-05', 'warning', 'R-DISC-05: The WKT of a sf:Point starts with the keyword POINT (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class SfPolygon(rt.CdifNode):
    """Source definition: A Polygon is a planar Surface defined by 1 exterior boundary and 0 or more interior boundaries. Each interior boundary defines a hole in the Polygon. The exterior boundary LinearRing defines the top of the surface which is the side of the surface from which the exterior boundary appears to traverse the boundary in a counter clockwise direction. The interior LinearRings will have the opposite orientation, and appear as clockwise when viewed from the top, The assertions for Polygons (the rules that define valid Polygons) are as follows: a) Polygons are topologically closed; b) The boundary of a Polygon consists of a set of LinearRings that make up its exterior and interior boundaries; c) No two Rings in the boundary cross and the Rings in the boundary of a Polygon may intersect at a Point but only as a tangent. d) A Polygon may not have cut lines, spikes or punctures. e) The interior of every Polygon is a connected point set; f) The exterior of a Polygon with 1 or more holes is not connected. Each hole defines a connected component of the exterior. [GeoSPARQL 1.1 sf vocabulary: http://www.opengis.net/ont/sf#Polygon]"""

    CLASS: ClassVar[str] = 'sf:Polygon'
    TYPE_VALUES: ClassVar[tuple] = ('sf:Polygon',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('sf:Geometry',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    asWKT: Annotated[List[rt.WktLiteral], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='geosparql:asWKT', description='geosparql specifies that a well known text (WKT) geometry object has an @value is a string, and an @type "geosparql:wktLiteral"\n\nSource definition: The WKT serialization of a Geometry [GeoSPARQL 1.1: http://www.opengis.net/ont/geosparql#asWKT]')

    @model_validator(mode='after')
    def _rule_R_DISC_07(self):
        """[warning] R-DISC-07: The WKT of a sf:Polygon starts with the keyword POLYGON (after an optional CRS IRI; Z, M or ZM and EMPTY allowed)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'geosparql:asWKT'), lambda v1: rt.matches(v1, '^(<[^>]+>\\s+)?POLYGON(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'))):
            rt.report('R-DISC-07', 'warning', 'R-DISC-07: The WKT of a sf:Polygon starts with the keyword POLYGON (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).')
        return self


class TimeInstant(rt.CdifNode):
    """Source definition: A temporal entity with zero extent or duration [OWL-Time 2016 (published version): http://www.w3.org/2006/time#Instant]"""

    CLASS: ClassVar[str] = 'time:Instant'
    TYPE_VALUES: ClassVar[tuple] = ('time:Instant',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    inTimePosition: TimeTimePosition = Field(alias='time:inTimePosition', description='Source definition: Position of a time instant expressed as a TimePosition [OWL-Time 2016 (published version): http://www.w3.org/2006/time#inTimePosition]')


class TimeProperInterval(rt.CdifNode):
    """Intervals can be bounded by named ordinal eras (e.g. Jurassic, Tang dynasty, Paleolithic) identified by URI, or by numeric bounds that are time coordinates in a specified reference system (implemented by the TimePosition data type). This implementation is a simplified profile based on the W3C OWL time specification (https://www.w3.org/TR/owl-time/), using the http://www.w3.org/2006/time# namespace, which is included in the default context for this profile.
    
    Source definition: A temporal entity with non-zero extent or duration, i.e. for which the value of the beginning and end are different [OWL-Time 2016 (published version): http://www.w3.org/2006/time#ProperInterval]
    """

    CLASS: ClassVar[str] = 'time:ProperInterval'
    TYPE_VALUES: ClassVar[tuple] = ('time:ProperInterval',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    intervalStartedBy: Optional[rt.IdRef] = Field(None, alias='time:intervalStartedBy', description="identifier for a named time ordinal era that is older bound of time interval, e.g. 'isc:LowerDevonian'\n\nSource definition: If a proper interval T1 is intervalStarted another proper interval T2, then the beginning of T1 is coincident with the beginning of T2, and the end of T1 is after the end of T2. [OWL-Time 2016 (published version): http://www.w3.org/2006/time#intervalStartedBy]")
    intervalFinishedBy: Optional[rt.IdRef] = Field(None, alias='time:intervalFinishedBy', description="identifier for a named time ordinal era that is younger bound of time interval, e.g. 'isc:LowerDevonian'\n\nSource definition: If a proper interval T1 is intervalFinishedBy another proper interval T2, then the beginning of T1 is before the beginning of T2, and the end of T1 is coincident with the end of T2. [OWL-Time 2016 (published version): http://www.w3.org/2006/time#intervalFinishedBy]")
    hasBeginning: Optional[TimeInstant] = Field(None, alias='time:hasBeginning', description='Temporal position for the beginning (older bound) of the interval, located by a numeric value in a temporal reference system\n\nSource definition: Beginning of a temporal entity. [OWL-Time 2016 (published version): http://www.w3.org/2006/time#hasBeginning]')
    hasEnd: Optional[TimeInstant] = Field(None, alias='time:hasEnd', description='Temporal position for the end (younger bound) of the interval, located by a numeric value in a temporal reference system\n\nSource definition: End of a temporal entity. [OWL-Time 2016 (published version): http://www.w3.org/2006/time#hasEnd]')

    @model_validator(mode='after')
    def _rule_R_DISC_03(self):
        """[violation] R-DISC-03: An interval is bounded either by eras or by numeric positions, not both."""
        n = rt.raw(self)
        if not (sum([(rt.present(n, 'time:intervalStartedBy') or rt.present(n, 'time:intervalFinishedBy')), (rt.present(n, 'time:hasBeginning') or rt.present(n, 'time:hasEnd'))]) <= 1):
            rt.report('R-DISC-03', 'violation', 'R-DISC-03: An interval is bounded either by eras or by numeric positions, not both.')
        return self

    @model_validator(mode='after')
    def _rule_R_DISC_04(self):
        """[violation] R-DISC-04: An interval has at least one bound."""
        n = rt.raw(self)
        if not ((rt.present(n, 'time:intervalStartedBy')) or (rt.present(n, 'time:intervalFinishedBy')) or (rt.present(n, 'time:hasBeginning')) or (rt.present(n, 'time:hasEnd'))):
            rt.report('R-DISC-04', 'violation', 'R-DISC-04: An interval has at least one bound.')
        return self


class TimeTimePosition(rt.CdifNode):
    """Source definition: A temporal position described using either a (nominal) value from an ordinal reference system, or a (numeric) value in a temporal coordinate system. [OWL-Time 2016 (published version): http://www.w3.org/2006/time#TimePosition]"""

    CLASS: ClassVar[str] = 'time:TimePosition'
    TYPE_VALUES: ClassVar[tuple] = ('time:TimePosition',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasTRS: rt.IdRef = Field(rt.IdRef(**{"@id": 'http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime'}), alias='time:hasTRS', description='identifier for a temporal reference system; default is million years before prsent as a decimal number. Default is http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime\n\nSource definition: The temporal reference system used by a temporal position or extent description. [OWL-Time 2016 (published version): http://www.w3.org/2006/time#hasTRS]')
    numericPosition: Decimal = Field(alias='time:numericPosition', description='Number that locates a temporal position in the reference frame defined by the hasTRS property.\n\nSource definition: The (numeric) value indicating position within a temporal coordinate system [OWL-Time 2016 (published version): http://www.w3.org/2006/time#numericPosition]')


class CdifIdentifier(rt.CdifNode):
    """cdif:Identifier: not selected by cdifDiscovery. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:Identifier'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValue',)
    IDENTITY: ClassVar[str] = 'forbidden'


class CdifLabeledLink(rt.CdifNode):
    """cdif:LabeledLink: not selected by cdifDiscovery. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:LabeledLink'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'


class SkosConcept(rt.CdifNode):
    """skos:Concept: not selected by cdifDiscovery. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'skos:Concept'
    TYPE_VALUES: ClassVar[tuple] = ('skos:Concept',)
    IDENTITY: ClassVar[str] = 'required'


_MODELS = [CdifVariableMeasured, DqvQualityMeasurement, SchemaDataset, SchemaDefinedTerm, SchemaGeoCoordinates, SchemaGeoShape, SchemaPlace, SchemaPropertyValueSpecification, SfGeometryCollection, SfLineString, SfMultiLineString, SfMultiPoint, SfMultiPolygon, SfPoint, SfPolygon, TimeInstant, TimeProperInterval, TimeTimePosition, CdifIdentifier, CdifLabeledLink, SkosConcept]
for _m in _MODELS:
    _m.model_rebuild()

Record = SchemaDataset
_TARGETS = {('schema:PropertyValueSpecification',): SchemaPropertyValueSpecification}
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
