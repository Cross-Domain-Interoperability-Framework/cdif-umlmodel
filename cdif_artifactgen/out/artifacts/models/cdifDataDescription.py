"""CDIF profile cdifDataDescription (https://w3id.org/cdif/data_description/2.0): Pydantic models generated from the resolved workbook model; do not edit.

Open (D82 (3)): properties the profile does not select are kept as extra fields. The profile stands alone (D93);
a record of a composite profile (D92) is validated with the module of each member
(Pydantic entry modules are not generated in this prototype).

Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).
Rules not evaluated on the JSON document (graph only, or needing the entry point):
  R-DD-10 on schema:Dataset: @type or properties of a reference (graph only)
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

PROFILE = 'cdifDataDescription'
CONFORMS_TO = 'https://w3id.org/cdif/data_description/2.0'
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

AbsoluteUri = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^[a-zA-Z][a-zA-Z0-9+.-]*:[^\\s]*$'), AfterValidator(rt.base_pattern('^\\S*$'))]
Decimal = Union[StrictInt, StrictFloat]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]

class CdiCategoryStatistics(rt.CdifNode):
    """Statistics for a specific Category of an instance variable within a data set. A specialization of Statistics: it carries every Statistics property and adds cdif:for, the category the values are for. It is a member of a StatisticsCollection (cdif:hasStatistics), beside the collection's Statistics nodes, not a property of a Statistics (mBB #203).
    
    Source definition: Statistics related to a specific category of an instance variable within a data set. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/CategoryStatistics]
    """

    CLASS: ClassVar[str] = 'cdi:CategoryStatistics'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:CategoryStatistics',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    cdif_for: Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty] = Field(alias='cdif:for', description='The Category this CategoryStatistics is for (inline CDIF Concept or an object reference).\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/CategoryStatistics_for_Category]')
    typeOfStatistic: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:typeOfStatistic', description='Controlled-vocabulary entry naming the kind of statistic. Inline CDIF concept or object reference\n\nSource definition: Type of summary statistics (e.g. count, mean, mode, median, etc.) or category statistics for the associated instance variable [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics-typeOfStatistic]')
    hasWeight: Optional[rt.IdRef] = Field(None, alias='cdif:hasWeight', description='The InstanceVariable whose values were used as weights (an @id-reference).\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics_hasWeight_InstanceVariable]')
    statistic: Annotated[List[CdiStatistic], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:statistic', description='The Statistic value objects of a Statistics or CategoryStatistics bundle, embedded (D60 (3)); one or more, a plain array (mBB #203).\n\nSource definition: The value of the identified type of statistic. May be repeated to provide unweighted or weighted values and different computation bases. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics-statistic]')
    appliesTo: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='cdif:appliesTo', description='CDIF addition (not in canonical DDI-CDI): the InstanceVariable(s) this Statistics bundle summarizes — the per-bundle "what these numbers describe" link. When a Statistics node sits inside a StatisticsCollection that indexes more than one variable, cdif:appliesTo disambiguates which variable each bundle describes. Value is an object reference to an InstanceVariable.')


class CdiComponentPosition(rt.CdifNode):
    """Source definition: Indexes the components in a data structure using integers with a position indicated by incrementing upward from 0 or 1. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ComponentPosition]"""

    CLASS: ClassVar[str] = 'cdi:ComponentPosition'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:ComponentPosition',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    indexes: rt.IdRef = Field(alias='cdif:indexes', description='The variable at this position of a key: an @id reference to a represented or instance variable.')
    value: StrictInt = Field('1', alias='cdif:value', description='Source definition: Index value of the member in an ordered array. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ComponentPosition-value]')

    @model_validator(mode='after')
    def _rule_rangeComponentPositionValue(self):
        """[violation] Every value of cdif:value on cdi:ComponentPosition must be at least 1 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:value'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 1.0)):
            rt.report('rangeComponentPositionValue', 'violation', 'Every value of cdif:value on cdi:ComponentPosition must be at least 1 (D66).')
        return self


class CdiDescriptorVariable(rt.CdifNode):
    """A presentational variable found only in long-format datasets. Its values reference the variables whose values populate the row: a descriptor variable answers "which represented variable's value is in this row's value column?". Referenced from cdif:isDefinedByDescriptorVariable on a variable descriptor component.
    
    Source definition: Variable that provides codes for variable identification in the context of a data structure. Variable playing the role of a variable descriptor component. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DescriptorVariable]
    """

    CLASS: ClassVar[str] = 'cdi:DescriptorVariable'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:DescriptorVariable',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasValuesFrom: CdiDescriptorValueDomain = Field(alias='cdif:hasValuesFrom', description='Source definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DescriptorVariable_takesSubstantiveValuesFrom_DescriptorValueDomain]')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: Human understandable name (linguistic signifier, word, phrase, or mnemonic). May follow ISO/IEC 11179-5 naming principles, and have context provided to specify usage. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-name]')
    physicalDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:physicalDataType', description='Identifier or name for the data type concept. A single value wherever it appears — on a variable(cdi:InstanceVariable) and on a physical mapping alike. The value may be a plain string (e.g. "xsd:decimal")or a cdifConceptOrTerm.\n\nSource definition: The base datatype of the physical representation. An integer instance variable might, for example, be stored as a floating point number. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) Inherited 5.7: "datatype: An atomic property that contains either a single string that is the main datatype of the values of the cell or a datatype description object. If the value of this property is a string, it MUST be the name of one of the built-in datatypes defined in section 5.11.1 Built-in Datatypes and this value is normalized to an object whose base property is the original string value. If it is an object then it describes a more specialized datatype. If a cell contains a sequence (i.e. the separator property is specified and not null) then this property specifies the datatype of each value within that sequence. See 5.11 Datatypes and Parsing Cells in [tabular-data-model] for more details. The normalized value of this property becomes the datatype annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-physicalDataType]')
    role: Optional[Literal['UnitIdentifier', 'Measure', 'Attribute', 'Dimension', 'Descriptor', 'ReferenceVariable']] = Field(None, alias='cdif:role', description='Specifies the role this variable plays in a data structure. UnitIdentifier names the unit a row describes; Measure holds observed/derived values; Attribute qualifies an observation; Dimension addresses a cell in a multi-dimensional cube; Descriptor names the variable that a Reference column records values for (long format); ReferenceVariable holds those recorded values. Enumeration: {UnitIdentifier, Measure, Attribute, Dimension, Descriptor, ReferenceVariable}\n\nSource definition: Role of the variable when no reusable data structure is available or necessary. The role can be any of the types of data structure components supported, e.g. identifier, measure, dimension, attribute, etc. (that means the data structure is not reused across physical data sets) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-role]')
    simpleUnitOfMeasure: Optional[NonEmpty] = Field(None, alias='cdif:simpleUnitOfMeasure', description='Unit expressed as a simple string when no controlled-vocabulary entry is available or needed.\n\nSource definition: The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system) or needed (as in the case of broad agreement within the community of use [i.e., ISO country codes, currencies, etc. in SDMX]) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-simpleUnitOfMeasure]')
    function: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:function', description='Immutable characteristic of the variable such as geographic designator, weight, temporal designation, etc. type: array of string or cdifConceptOrTerm\n\nSource definition: Immutable characteristic of the variable such as geographic designator, weight, temporal designation, etc. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-function]')
    platformType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:platformType', description='The application or technical system context in which the variable has been realized, typically a statistical processing package or processing environment.type: string or cdifConceptOrTerm\n\nSource definition: Describes the application or technical system context in which the variable has been realized. Typically a statistical processing package or other processing environment. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-platformType]')
    source: Optional[Union[rt.IdRef, NonEmpty]] = Field(None, alias='cdif:source', description='Reference capturing provenance information for this InstanceVariable, either a string citation or object reference to the source resource.\n\nSource definition: Reference capturing provenance information of the instance variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-source]')
    isDescribedByStatisticsCollection: Optional[Union[CdiStatisticsCollection, rt.IdRef]] = Field(None, alias='cdif:isDescribedByStatisticsCollection', description='A StatisticsCollection holding summary / category statistics for this InstanceVariable. type: cdif:StatisticsCollection or object reference\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable_isDescribedBy_StatisticsCollection]')
    describedUnitOfMeasure: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:describedUnitOfMeasure', description='Source definition: The unit in which the data values are measured (kg, pound, euro), expressed as a value from a controlled system of entries (i.e., QDT). Supports the provision of an identifier for the entry in the authoritative source (a URI, etc.), and the specific vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-describedUnitOfMeasure]')
    qualifies: Optional[rt.IdRef] = Field(None, alias='cdif:qualifies', description='Other components that this attribute qualifies.')
    takesSentinelValuesFrom: Optional[Annotated[List[Union[CdiSentinelValueDomain, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:takesSentinelValuesFrom', description='Sentinel (missing / not-applicable) values for this variable.\n\nSource definition: A represented variable may have more than one sets of sentinel value domains, one for each type of software platform on which related instance variables might be instantiated. All of the sentinel value domains must have sentinel conceptual domains that correspond exactly. This allows codes for missing values to be explicitly matched across platforms. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain]')
    takesSubstantiveValuesFrom: Optional[Union[CdiSubstantiveValueDomain, rt.IdRef]] = Field(None, alias='cdif:takesSubstantiveValuesFrom', description='The set of valid, meaningful values for this variable.\n\nSource definition: The substantive representation (substantive value domain) of the variable. This is equivalent to the relationship "Measures" in the Generic Statistical Information Model (GSIM) although GSIM makes no distinction between substantive and sentinel values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain]')
    isDefinedByRepresentedVariable: Optional[rt.IdRef] = Field(None, alias='cdif:isDefinedByRepresentedVariable')
    usesConcept: Optional[Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesConcept', description='Source definition: The uses association is intended to describe specific relationships between Concepts and several of its sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept_uses_Concept]')
    displayLabel: Optional[Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-displayLabel]')

    @model_validator(mode='after')
    def _rule_R_DD_02(self):
        """[violation] R-DD-02: When an instance variable points to its represented variable, the represented-variable properties live there and are not repeated."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'cdif:isDefinedByRepresentedVariable')))) or (not bool(rt.get(n, 'cdif:takesSubstantiveValuesFrom')) and not bool(rt.get(n, 'cdif:takesSentinelValuesFrom')) and not bool(rt.get(n, 'cdif:hasIntendedDataType')) and not bool(rt.get(n, 'cdif:describedUnitOfMeasure')) and not bool(rt.get(n, 'cdif:unitOfMeasureKind')) and not bool(rt.get(n, 'cdif:measures')) and not bool(rt.get(n, 'cdif:externalDefinition')) and not bool(rt.get(n, 'cdif:usesConcept')) and not bool(rt.get(n, 'cdif:definition')))):
            rt.report('R-DD-02', 'violation', 'R-DD-02: When an instance variable points to its represented variable, the represented-variable properties live there and are not repeated.')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_03(self):
        """[violation] R-DD-03: An attribute variable says which variable it qualifies."""
        n = rt.raw(self)
        if not ((not (rt.some(rt.get(n, 'cdif:role'), lambda v1: rt.has_value(v1, ('Attribute',))))) or (bool(rt.get(n, 'cdif:qualifies')))):
            rt.report('R-DD-03', 'violation', 'R-DD-03: An attribute variable says which variable it qualifies.')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_04(self):
        """[warning] R-DD-04: qualifies is used only on attribute variables."""
        n = rt.raw(self)
        if not ((not (not (rt.some(rt.get(n, 'cdif:role'), lambda v1: rt.has_value(v1, ('Attribute',)))))) or (not bool(rt.get(n, 'cdif:qualifies')))):
            rt.report('R-DD-04', 'warning', 'R-DD-04: qualifies is used only on attribute variables.')
        return self

    @model_validator(mode='after')
    def _rule_recDDInstanceVariablePhysicalDataType(self):
        """[warning] cdif:physicalDataType is recommended on cdi:InstanceVariable in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:physicalDataType'))):
            rt.report('recDDInstanceVariablePhysicalDataType', 'warning', 'cdif:physicalDataType is recommended on cdi:InstanceVariable in cdifDataDescription: a record without it gets a warning (D56).')
        return self


class CdiInstanceVariable(rt.CdifNode):
    """Source definition: Use of a represented variable within a data set. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable]"""

    CLASS: ClassVar[str] = 'cdi:InstanceVariable'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:InstanceVariable',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    physicalDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:physicalDataType', description='Identifier or name for the data type concept. A single value wherever it appears — on a variable(cdi:InstanceVariable) and on a physical mapping alike. The value may be a plain string (e.g. "xsd:decimal")or a cdifConceptOrTerm.\n\nSource definition: The base datatype of the physical representation. An integer instance variable might, for example, be stored as a floating point number. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) Inherited 5.7: "datatype: An atomic property that contains either a single string that is the main datatype of the values of the cell or a datatype description object. If the value of this property is a string, it MUST be the name of one of the built-in datatypes defined in section 5.11.1 Built-in Datatypes and this value is normalized to an object whose base property is the original string value. If it is an object then it describes a more specialized datatype. If a cell contains a sequence (i.e. the separator property is specified and not null) then this property specifies the datatype of each value within that sequence. See 5.11 Datatypes and Parsing Cells in [tabular-data-model] for more details. The normalized value of this property becomes the datatype annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-physicalDataType]')
    role: Optional[Literal['UnitIdentifier', 'Measure', 'Attribute', 'Dimension', 'Descriptor', 'ReferenceVariable']] = Field(None, alias='cdif:role', description='Specifies the role this variable plays in a data structure. UnitIdentifier names the unit a row describes; Measure holds observed/derived values; Attribute qualifies an observation; Dimension addresses a cell in a multi-dimensional cube; Descriptor names the variable that a Reference column records values for (long format); ReferenceVariable holds those recorded values. Enumeration: {UnitIdentifier, Measure, Attribute, Dimension, Descriptor, ReferenceVariable}\n\nSource definition: Role of the variable when no reusable data structure is available or necessary. The role can be any of the types of data structure components supported, e.g. identifier, measure, dimension, attribute, etc. (that means the data structure is not reused across physical data sets) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-role]')
    simpleUnitOfMeasure: Optional[NonEmpty] = Field(None, alias='cdif:simpleUnitOfMeasure', description='Unit expressed as a simple string when no controlled-vocabulary entry is available or needed.\n\nSource definition: The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system) or needed (as in the case of broad agreement within the community of use [i.e., ISO country codes, currencies, etc. in SDMX]) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-simpleUnitOfMeasure]\n\nProfile note (cdifDataDescription): The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system)or needed (as in the case of broad agreement within the community of use [i.e., ISOcountry codes, currencies, etc. in SDMX]). Use cdif:describedUnitOfMeasure if there is a unit of measure definition from a published vocabulary that can be cited.  type: string')
    function: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:function', description='Immutable characteristic of the variable such as geographic designator, weight, temporal designation, etc. type: array of string or cdifConceptOrTerm\n\nSource definition: Immutable characteristic of the variable such as geographic designator, weight, temporal designation, etc. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-function]')
    platformType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:platformType', description='The application or technical system context in which the variable has been realized, typically a statistical processing package or processing environment.type: string or cdifConceptOrTerm\n\nSource definition: Describes the application or technical system context in which the variable has been realized. Typically a statistical processing package or other processing environment. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-platformType]')
    source: Optional[Union[rt.IdRef, NonEmpty]] = Field(None, alias='cdif:source', description='Reference capturing provenance information for this InstanceVariable, either a string citation or object reference to the source resource.\n\nSource definition: Reference capturing provenance information of the instance variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-source]')
    isDescribedByStatisticsCollection: Optional[Union[CdiStatisticsCollection, rt.IdRef]] = Field(None, alias='cdif:isDescribedByStatisticsCollection', description='A StatisticsCollection holding summary / category statistics for this InstanceVariable. type: cdif:StatisticsCollection or object reference\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable_isDescribedBy_StatisticsCollection]')
    describedUnitOfMeasure: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:describedUnitOfMeasure', description='Source definition: The unit in which the data values are measured (kg, pound, euro), expressed as a value from a controlled system of entries (i.e., QDT). Supports the provision of an identifier for the entry in the authoritative source (a URI, etc.), and the specific vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-describedUnitOfMeasure]\n\nProfile note (cdifDataDescription): The unit in which the data values are measured, expressed as a controlled-vocabulary entry. For a plain-string unit, use cdif:simpleUnitOfMeasure instead. type: cdifConceptOrTerm')
    qualifies: Optional[rt.IdRef] = Field(None, alias='cdif:qualifies', description='Other components that this attribute qualifies.')
    takesSentinelValuesFrom: Optional[Annotated[List[Union[CdiSentinelValueDomain, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:takesSentinelValuesFrom', description='Sentinel (missing / not-applicable) values for this variable.\n\nSource definition: A represented variable may have more than one sets of sentinel value domains, one for each type of software platform on which related instance variables might be instantiated. All of the sentinel value domains must have sentinel conceptual domains that correspond exactly. This allows codes for missing values to be explicitly matched across platforms. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain]\n\nProfile note (cdifDataDescription): an enumerated domain that specifies possible sentinel values used by a variable. Sentinel values are special values used to indicate various invalid conditions for a variable, e.g. below detection, missing value.  type: array of SentinelValueDomain or object reference to a SentinelValue Domain')
    takesSubstantiveValuesFrom: Optional[Union[CdiSubstantiveValueDomain, rt.IdRef]] = Field(None, alias='cdif:takesSubstantiveValuesFrom', description='The set of valid, meaningful values for this variable.\n\nSource definition: The substantive representation (substantive value domain) of the variable. This is equivalent to the relationship "Measures" in the Generic Statistical Information Model (GSIM) although GSIM makes no distinction between substantive and sentinel values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain]\n\nProfile note (cdifDataDescription): Specification of the set of valid, meaningful values for a variable. Might be an enumeration/controlled vocabulary, a numeric limit, or constraints on strings - e.g. length, regular expressions. Array of SubstantiveValueDomain or object reference to SubstantiveValueDomain')
    isDefinedByRepresentedVariable: Optional[rt.IdRef] = Field(None, alias='cdif:isDefinedByRepresentedVariable')
    usesConcept: Optional[Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesConcept', description='Source definition: The uses association is intended to describe specific relationships between Concepts and several of its sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept_uses_Concept]')
    displayLabel: Optional[Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-displayLabel]')

    @model_validator(mode='before')
    @classmethod
    def _cotype_CdifVariableMeasured(cls, d):
        """Co-type cdif:VariableMeasured (D18, D58): a node also typed so satisfies its model."""
        if isinstance(d, dict) and rt.type_contains(d, ('schema:PropertyValue',)):
            CdifVariableMeasured.model_validate(d)
        return d

    @model_validator(mode='after')
    def _rule_R_DD_02(self):
        """[violation] R-DD-02: When an instance variable points to its represented variable, the represented-variable properties live there and are not repeated."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'cdif:isDefinedByRepresentedVariable')))) or (not bool(rt.get(n, 'cdif:takesSubstantiveValuesFrom')) and not bool(rt.get(n, 'cdif:takesSentinelValuesFrom')) and not bool(rt.get(n, 'cdif:hasIntendedDataType')) and not bool(rt.get(n, 'cdif:describedUnitOfMeasure')) and not bool(rt.get(n, 'cdif:unitOfMeasureKind')) and not bool(rt.get(n, 'cdif:measures')) and not bool(rt.get(n, 'cdif:externalDefinition')) and not bool(rt.get(n, 'cdif:usesConcept')) and not bool(rt.get(n, 'cdif:definition')))):
            rt.report('R-DD-02', 'violation', 'R-DD-02: When an instance variable points to its represented variable, the represented-variable properties live there and are not repeated.')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_03(self):
        """[violation] R-DD-03: An attribute variable says which variable it qualifies."""
        n = rt.raw(self)
        if not ((not (rt.some(rt.get(n, 'cdif:role'), lambda v1: rt.has_value(v1, ('Attribute',))))) or (bool(rt.get(n, 'cdif:qualifies')))):
            rt.report('R-DD-03', 'violation', 'R-DD-03: An attribute variable says which variable it qualifies.')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_04(self):
        """[warning] R-DD-04: qualifies is used only on attribute variables."""
        n = rt.raw(self)
        if not ((not (not (rt.some(rt.get(n, 'cdif:role'), lambda v1: rt.has_value(v1, ('Attribute',)))))) or (not bool(rt.get(n, 'cdif:qualifies')))):
            rt.report('R-DD-04', 'warning', 'R-DD-04: qualifies is used only on attribute variables.')
        return self

    @model_validator(mode='after')
    def _rule_recDDInstanceVariablePhysicalDataType(self):
        """[warning] cdif:physicalDataType is recommended on cdi:InstanceVariable in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:physicalDataType'))):
            rt.report('recDDInstanceVariablePhysicalDataType', 'warning', 'cdif:physicalDataType is recommended on cdi:InstanceVariable in cdifDataDescription: a record without it gets a warning (D56).')
        return self


class CdiSentinelValueDomain(rt.CdifNode):
    """The value domain of a variable's sentinel values: codes that stand for missing, not applicable or otherwise special values rather than for substantive data. It has the same shape as cdi:SubstantiveValueDomain (both specialize the abstract cdi:ValueDomain, D17); the two are distinguished by their @type, cdi:SentinelValueDomain or cdi:SubstantiveValueDomain (D11).
    
    Source definition: Value domain for a sentinel conceptual domain. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/SentinelValueDomain]
    """

    CLASS: ClassVar[str] = 'cdi:SentinelValueDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:SentinelValueDomain',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:ValueDomain',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    takesValuesFrom: Optional[Union[CdifEnumerationDomain, rt.IdRef]] = Field(None, alias='cdif:takesValuesFrom', description='value is a cdif:EnumerationDomain or an object reference to an EnumerationDomain. The enumeration domain is  wrapper for a cdif codelist object.\n\nSource definition: Any subtype of an enumeration domain enumerating the set of valid values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/SubstantiveValueDomain_takesValuesFrom_EnumerationDomain]')
    displayLabel: Optional[NonEmpty] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueDomain-displayLabel]')
    recommendedDataType: Optional[Annotated[List[Literal['xsd:anyURI', 'xsd:base64Binary', 'xsd:boolean', 'xsd:byte', 'xsd:date', 'xsd:dateTime', 'xsd:decimal', 'xsd:double', 'xsd:float', 'xsd:gDay', 'xsd:gMonth', 'xsd:gMonthDay', 'xsd:gYear', 'xsd:gYearMonth', 'xsd:hexBinary', 'xsd:int', 'xsd:integer', 'xsd:language', 'xsd:long', 'xsd:Name', 'xsd:NCName', 'xsd:NMTOKEN', 'xsd:negativeInteger', 'xsd:nonNegativeInteger', 'xsd:nonPositiveInteger', 'xsd:normalizedString', 'xsd:positiveInteger', 'xsd:short', 'xsd:string', 'xsd:time', 'xsd:token', 'xsd:unsignedByte', 'xsd:unsignedInt', 'xsd:unsignedLong', 'xsd:unsignedShort']], AfterValidator(rt.unique)]] = Field(None, alias='cdif:recommendedDataType', description='The data type(s) that are recommended for use with this domain. type: array of xsdDataTypes.\n\nSource definition: The data types that are recommended for use with this domain. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueDomain-recommendedDataType]')
    isDescribedBy: Optional[Union[CdiValueAndConceptDescription, rt.IdRef]] = Field(None, alias='cdif:isDescribedBy', description='A cdif:ValueAndConceptDescription object or reference to a ValueAndConceptDescription. This is a formal description (ranges, patterns, classification level, expressions) of the values this domain admits.\n\nSource definition: A formal description of the set of valid values - for described value domains. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/SubstantiveValueDomain_isDescribedBy_ValueAndConceptDescription]')

    @model_validator(mode='after')
    def _rule_R_DD_07(self):
        """[violation] R-DD-07: A sentinel value domain names its codes or a recommended data type."""
        n = rt.raw(self)
        if not ((rt.present(n, 'cdif:takesValuesFrom')) or (rt.present(n, 'cdif:recommendedDataType'))):
            rt.report('R-DD-07', 'violation', 'R-DD-07: A sentinel value domain names its codes or a recommended data type.')
        return self

    @model_validator(mode='after')
    def _rule_recDDSentinelValueDomainDisplayLabel(self):
        """[warning] cdif:displayLabel is recommended on cdi:SentinelValueDomain in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:displayLabel'))):
            rt.report('recDDSentinelValueDomainDisplayLabel', 'warning', 'cdif:displayLabel is recommended on cdi:SentinelValueDomain in cdifDataDescription: a record without it gets a warning (D56).')
        return self


class CdiStatistic(rt.CdifNode):
    """Source definition: The value of the statistic expressed as a decimal, float and/or double. Indicates whether it is weighted value and the computation base. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistic]"""

    CLASS: ClassVar[str] = 'cdi:Statistic'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:Statistic',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    computationBase: Optional[Literal['MissingOnly', 'Total', 'ValidOnly']] = Field(None, alias='cdif:computationBase', description='Source definition: Defines the cases included in determining the statistic. The options are total = all cases, valid and missing (invalid); validOnly = Only valid values, missing (invalid) are not included in the calculation; missingOnly = Only missing (invalid) cases included in the calculation. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistic-computationBase]')
    content: Optional[Decimal] = Field(None, alias='cdif:content', description='Source definition: The value of the statistic expressed as a real number. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistic-content]')
    isWeighted: StrictBool = Field(False, alias='cdif:isWeighted', description='Source definition: Set to True if the statistic is weighted. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistic-isWeighted]')
    typeOfNumericValue: Optional[NonEmpty] = Field(None, alias='cdif:typeOfNumericValue', description='Source definition: Indicate the type of numeric value as decimal, float, double. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistic-typeOfNumericValue]')


class CdiStatistics(rt.CdifNode):
    """A named bundle of one or more Statistic value objects for an instance variable, optionally weighted, optionally broken down by Category.
    
    Source definition: Statistics related to an instance variable within a data set. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics]
    """

    CLASS: ClassVar[str] = 'cdi:Statistics'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:Statistics',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    typeOfStatistic: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:typeOfStatistic', description='Controlled-vocabulary entry naming the kind of statistic. Inline CDIF concept or object reference\n\nSource definition: Type of summary statistics (e.g. count, mean, mode, median, etc.) or category statistics for the associated instance variable [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics-typeOfStatistic]')
    statistic: Annotated[List[CdiStatistic], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:statistic', description='The Statistic value objects of a Statistics or CategoryStatistics bundle, embedded (D60 (3)); one or more, a plain array (mBB #203).\n\nSource definition: The value of the identified type of statistic. May be repeated to provide unweighted or weighted values and different computation bases. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics-statistic]')
    hasWeight: Optional[rt.IdRef] = Field(None, alias='cdif:hasWeight', description='The InstanceVariable whose values were used as weights (an @id-reference).\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Statistics_hasWeight_InstanceVariable]')
    appliesTo: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='cdif:appliesTo', description='CDIF addition (not in canonical DDI-CDI): the InstanceVariable(s) this Statistics bundle summarizes — the per-bundle "what these numbers describe" link. When a Statistics node sits inside a StatisticsCollection that indexes more than one variable, cdif:appliesTo disambiguates which variable each bundle describes. Value is an object reference to an InstanceVariable.')


class CdiStatisticsCollection(rt.CdifNode):
    """Groups one or more Statistics nodes for an instance variable. A typical use is a dataset-level collection holding row-count / mean / stddev Statistics for each measured variable.
    
    Source definition: Collection of summary and category statistics for an instance variable [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/StatisticsCollection]
    """

    CLASS: ClassVar[str] = 'cdi:StatisticsCollection'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:StatisticsCollection',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasStatistics: Annotated[List[Union[CdiStatistics, rt.IdRef, CdiCategoryStatistics]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:hasStatistics', description='Statistics and CategoryStatistics nodes carried by this collection, each inline or an @id reference (mBB #203).')
    hasWeight: Optional[rt.IdRef] = Field(None, alias='cdif:hasWeight', description='The InstanceVariable whose values were used as weights (an @id-reference).\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/StatisticsCollection_hasWeight_InstanceVariable]')
    indexedBy: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='cdif:indexedBy', description='CDIF addition (not in canonical DDI-CDI): the InstanceVariable(s) the contained Statistics index— the collection-level coordinate space. Array of object references.')


class CdiSubstantiveValueDomain(rt.CdifNode):
    """The substantive (meaningful-value) domain of a represented variable. It has the same shape as cdi:SentinelValueDomain; the two are distinguished by their @type (D11). May be an enumerated codelist or a value space described by cdi:ValueAndConceptDescription.
    
    Source definition: Value domain for a substantive conceptual domain. Typically a description and/or enumeration of allowed values of interest. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/SubstantiveValueDomain]
    """

    CLASS: ClassVar[str] = 'cdi:SubstantiveValueDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:SubstantiveValueDomain',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:ValueDomain',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    takesValuesFrom: Optional[Union[CdifEnumerationDomain, rt.IdRef]] = Field(None, alias='cdif:takesValuesFrom', description='value is a cdif:EnumerationDomain or an object reference to an EnumerationDomain. The enumeration domain is  wrapper for a cdif codelist object.\n\nSource definition: Any subtype of an enumeration domain enumerating the set of valid values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/SubstantiveValueDomain_takesValuesFrom_EnumerationDomain]')
    displayLabel: Optional[NonEmpty] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueDomain-displayLabel]')
    recommendedDataType: Optional[Annotated[List[Literal['xsd:anyURI', 'xsd:base64Binary', 'xsd:boolean', 'xsd:byte', 'xsd:date', 'xsd:dateTime', 'xsd:decimal', 'xsd:double', 'xsd:float', 'xsd:gDay', 'xsd:gMonth', 'xsd:gMonthDay', 'xsd:gYear', 'xsd:gYearMonth', 'xsd:hexBinary', 'xsd:int', 'xsd:integer', 'xsd:language', 'xsd:long', 'xsd:Name', 'xsd:NCName', 'xsd:NMTOKEN', 'xsd:negativeInteger', 'xsd:nonNegativeInteger', 'xsd:nonPositiveInteger', 'xsd:normalizedString', 'xsd:positiveInteger', 'xsd:short', 'xsd:string', 'xsd:time', 'xsd:token', 'xsd:unsignedByte', 'xsd:unsignedInt', 'xsd:unsignedLong', 'xsd:unsignedShort']], AfterValidator(rt.unique)]] = Field(None, alias='cdif:recommendedDataType', description='The data type(s) that are recommended for use with this domain. type: array of xsdDataTypes.\n\nSource definition: The data types that are recommended for use with this domain. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueDomain-recommendedDataType]')
    isDescribedBy: Optional[Union[CdiValueAndConceptDescription, rt.IdRef]] = Field(None, alias='cdif:isDescribedBy', description='A cdif:ValueAndConceptDescription object or reference to a ValueAndConceptDescription. This is a formal description (ranges, patterns, classification level, expressions) of the values this domain admits.\n\nSource definition: A formal description of the set of valid values - for described value domains. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/SubstantiveValueDomain_isDescribedBy_ValueAndConceptDescription]')

    @model_validator(mode='after')
    def _rule_R_DD_06(self):
        """[violation] R-DD-06: A substantive value domain names its codes or a recommended data type."""
        n = rt.raw(self)
        if not ((rt.present(n, 'cdif:takesValuesFrom')) or (rt.present(n, 'cdif:recommendedDataType'))):
            rt.report('R-DD-06', 'violation', 'R-DD-06: A substantive value domain names its codes or a recommended data type.')
        return self

    @model_validator(mode='after')
    def _rule_recDDSubstantiveValueDomainDisplayLabel(self):
        """[warning] cdif:displayLabel is recommended on cdi:SubstantiveValueDomain in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:displayLabel'))):
            rt.report('recDDSubstantiveValueDomainDisplayLabel', 'warning', 'cdif:displayLabel is recommended on cdi:SubstantiveValueDomain in cdifDataDescription: a record without it gets a warning (D56).')
        return self


class CdiTabularTextDataSet(rt.CdifNode):
    """Source definition: Information describing the physical aspects of a data set which is encoded using a text-based method and which has an essentially tabular structure. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet]"""

    CLASS: ClassVar[str] = 'cdi:TabularTextDataSet'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:TabularTextDataSet',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    arrayBase: StrictInt = Field('1', alias='cdif:arrayBase', description='Source definition: The starting value for the numbering of cells, rows, columns, etc. when they constitute an ordered sequence (an array). Note that in DDI, this is typically either 0 or 1. In related W3C work (Model for Tabular Data and Metadata on the Web), they appear to standardize on 1 (see https://www.w3.org/TR/tabular-data-model/ 4.3 [Columns] and 4.4 [Rows]: "number - the position of the column amongst the columns for the associated table, starting from 1.") [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-arrayBase]')
    commentPrefix: Optional[NonEmpty] = Field(None, alias='cdif:commentPrefix', description='Source definition: A string used to indicate that an input line is a comment, a string which precedes a comment in the data file. From https://www.w3.org/TR/tabular-metadata/ 5.9 Dialect commentPrefix: \'An atomic property that sets the comment prefix flag to the single provided value, which MUST be a string. The default is "#".\' [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-commentPrefix]')
    delimiter: Optional[NonEmpty] = Field(None, alias='cdif:delimiter', description='Source definition: The Delimiting character in the data. Must be used if isDelimited is True. "The separator between cells, set by the delimiter property of a dialect description. The default is ,. See the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-data-model/#encoding). From the "CSV Dialect" specification (https://specs.frictionlessdata.io/csv-dialect/#specification): "delimiter: specifies a one-character string to use as the field separator. Default = ,." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-delimiter]')
    escapeCharacter: Optional[NonEmpty] = Field(None, alias='cdif:escapeCharacter', description='Source definition: "The string that is used to escape the quote character within escaped cells, or null" see https://www.w3.org/TR/tabular-data-model/#encoding. From https://www.w3.org/TR/tabular-metadata/ 5.9 Dialect "doubleQuote: A boolean atomic property that, if true, sets the escape character flag to ". If false, to \\. The default is true." From http://specs.frictionlessdata.io/csv-dialect/ "doubleQuote: controls the handling of quotes inside fields. If true, two consecutive quotes should be interpreted as one. Default = true". [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-escapeCharacter]')
    hasHeader: StrictBool = Field(True, alias='cdif:hasHeader', description='Source definition: True if the file contains a header containing column names. From https://www.w3.org/TR/tabular-metadata/ 5.9 Dialect "header: A boolean atomic property that, if true, sets the header row count flag to 1, and if false to 0, unless headerRowCount is provided, in which case the value provided for the header property is ignored. The default is true." From http://specs.frictionlessdata.io/csv-dialect/ "header: indicates whether the file includes a header row. If true the first row in the file is a header row, not data. Default = true". [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-hasHeader]')
    headerIsCaseSensitive: StrictBool = Field(False, alias='cdif:headerIsCaseSensitive', description='Source definition: If True, the case of the labels in the header is significant. From the "CSV Dialect" specification (http://specs.frictionlessdata.io/csv-dialect/): "caseSensitiveHeader: indicates that case in the header is meaningful. For example, columns CAT and Cat should not be equated. Default = false." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-headerIsCaseSensitive]')
    headerRowCount: StrictInt = Field('1', alias='cdif:headerRowCount', description='Source definition: The number of lines in the header From https://www.w3.org/TR/tabular-metadata/ 5.9 Dialect "headerRowCount: A numeric atomic property that sets the header row count flag to the single provided value, which MUST be a non-negative integer. The default is 1." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-headerRowCount]')
    isDelimited: StrictBool = Field(True, alias='cdif:isDelimited', description='Source definition: Indicates whether the data are in a delimited format. If "true," the format is delimited, and the isFixedWidth property must be set to "false." If not set to "true," the property isFixedWitdh must be set to "true." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-isDelimited]')
    isFixedWidth: StrictBool = Field(False, alias='cdif:isFixedWidth', description='Source definition: Set to true if the file is fixed-width. If true, isDelimited must be set to false. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-isFixedWidth]')
    lineTerminator: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='cdif:lineTerminator', description='Source definition: The strings that can be used at the end of a row, set by the lineTerminators property of a dialect description. The default is [CRLF, LF]. See the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-data-model/#encoding) 5.9 Dialect "lineTerminators: An atomic property that sets the line terminators flag to either an array containing the single provided string value, or the provided array. The default is [\'rn\', \'n\']." Also, from the "CSV Dialect" specification (http://specs.frictionlessdata.io/csv-dialect/): "lineTerminator: specifies the character sequence which should terminate rows. Default = rn." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-lineTerminator]')
    nullSequence: Optional[NonEmpty] = Field(None, alias='cdif:nullSequence', description='character string that flags a null value for this variable. type: string\n\nSource definition: A string indicating a null value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 4.3: "null: the string or strings which cause the value of cells having string value matching any of these values to be null." From the same source, Inherited 5.7: "null: An atomic property giving the string or strings used for null values within the data. If the string value of the cell is equal to any one of these values, the cell value is null. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the null property is the empty string \'\'. The value of this property becomes the null annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-nullSequence]')
    quoteCharacter: NonEmpty = Field('"', alias='cdif:quoteCharacter', description='Source definition: "The string that is used around escaped cells, or null, set by the quoteChar property of a dialect description. The default is ".". See W3C Recommendation "Model for Tabular Data and Metadata on the Web", https://www.w3.org/TR/tabular-data-model/#parsing. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.9 Dialect: "quoteChar: An atomic property that sets the quote character flag to the single provided value, which MUST be a string or null. If the value is null, the escape character flag is also set to null. The default is \'"\'." From the CSV Dialect specification (http://specs.frictionlessdata.io/csv-dialect/): "quoteChar: specifies a one-character string to use as the quoting character. Default = "." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-quoteCharacter]')
    skipBlankRows: StrictBool = Field(False, alias='cdif:skipBlankRows', description='Source definition: If the value is True, blank rows are ignored. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.9 Dialect: "skipBlankRows: A boolean atomic property that sets the skip blank rows flag to the single provided boolean value. The default is false." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-skipBlankRows]')
    skipDataColumns: StrictInt = Field('0', alias='cdif:skipDataColumns', description='Source definition: The number of columns to skip at the beginning of the row. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.9 Dialect: "skipColumns: A numeric atomic property that sets the skip columns flag to the single provided numeric value, which MUST be a non-negative integer. The default is 0." A value other than 0 will mean that the source numbers of columns will be different from their numbers. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-skipDataColumns]')
    skipInitialSpace: Optional[StrictBool] = Field(None, alias='cdif:skipInitialSpace', description='Source definition: If the value is True, skip whitespace at the beginning of a line or following a delimiter. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.9 Dialect: "skipInitialSpace: A boolean atomic property that, if true, sets the trim flag to \'start\' and if false, to false. If the trim property is provided, the skipInitialSpace property is ignored. The default is false." From the CSV Dialect specification (http://specs.frictionlessdata.io/csv-dialect/): "skipInitialSpace: specifies how to interpret whitespace which immediately follows a delimiter; if false, it means that whitespace immediately after a delimiter should be treated as part of the following field. Default = true." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-skipInitialSpace]')
    skipRows: StrictInt = Field('0', alias='cdif:skipRows', description='Source definition: Number of input rows to skip preceding the header or data. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.9 Dialect: "skipRows: A numeric atomic property that sets the skip rows flag to the single provided numeric value, which MUST be a non-negative integer. The default is 0." A value greater than 0 will mean that the source numbers of rows will be different from their numbers. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-skipRows]')
    tableDirection: Optional[Literal['Auto', 'Ltr', 'Rtl']] = Field(None, alias='cdif:tableDirection', description='Source definition: Indicates the direction in which columns are arranged in each row. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.3.2: "tableDirection: An atomic property that MUST have a single string value that is one of \'rtl\', \'ltr\', or \'auto\'. Indicates whether the tables in the group should be displayed with the first column on the right, on the left, or based on the first character in the table that has a specific direction. The value of this property becomes the value of the table direction annotation for all the tables in the table group. See Bidirectional Tables in [tabular-data-model] for details. The default value for this property is \'auto\'." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-tableDirection]')
    textDirection: Optional[Literal['Auto', 'Inherit', 'Ltr', 'Rtl']] = Field(None, alias='cdif:textDirection', description='Source definition: Indicates the reading order of text within cells. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) Inherited 5.7: "textDirection: An atomic property that MUST have a single string value that is one of \'ltr\', \'rtl\', \'auto\' or \'inherit\' (the default). Indicates whether the text within cells should be displayed as left-to-right text (ltr), as right-to-left text (rtl), according to the content of the cell (auto) or in the direction inherited from the table direction annotation of the table. The value of this property determines the text direction annotation for the column, and the text direction annotation for the cells within that column: if the value is inherit then the value of the text direction annotation is the value of the table direction annotation on the table, otherwise it is the value of this property. See Bidirectional Tables in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-textDirection]')
    treatConsecutiveDelimitersAsOne: StrictBool = Field(False, alias='cdif:treatConsecutiveDelimitersAsOne', description='Source definition: If the value is True, consecutive (adjacent) delimiters are treated as a single delimiter; if the value is False consecutive (adjacent) delimiters indicate a missing value. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-treatConsecutiveDelimitersAsOne]')
    trim: Optional[Literal['Both', 'End', 'Neither', 'Start']] = Field(None, alias='cdif:trim', description='Source definition: Specifies which spaces to remove from a data value (start, end, both, neither) From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.9 Dialect: "trim: An atomic property that, if the boolean true, sets the trim flag to true and if the boolean false to false. If the value provided is a string, sets the trim flag to the provided value, which MUST be one of \'true\', \'false\', \'start\', or \'end\'. The default is true." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TabularTextDataSet-trim]')

    @model_validator(mode='after')
    def _rule_R_DD_14(self):
        """[violation] R-DD-14: A tabular text dataset is either delimited or fixed width."""
        n = rt.raw(self)
        if not (((rt.some(rt.get(n, 'cdif:isDelimited'), lambda v1: rt.has_value(v1, (True,)))) and (not (rt.some(rt.get(n, 'cdif:isFixedWidth'), lambda v2: rt.has_value(v2, (True,)))))) or ((rt.some(rt.get(n, 'cdif:isFixedWidth'), lambda v3: rt.has_value(v3, (True,)))) and (not (rt.some(rt.get(n, 'cdif:isDelimited'), lambda v4: rt.has_value(v4, (True,))))))):
            rt.report('R-DD-14', 'violation', 'R-DD-14: A tabular text dataset is either delimited or fixed width.')
        return self

    @model_validator(mode='after')
    def _rule_rangeTabularTextDataSetArrayBase(self):
        """[violation] Every value of cdif:arrayBase on cdi:TabularTextDataSet must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:arrayBase'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangeTabularTextDataSetArrayBase', 'violation', 'Every value of cdif:arrayBase on cdi:TabularTextDataSet must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangeTabularTextDataSetHeaderRowCount(self):
        """[violation] Every value of cdif:headerRowCount on cdi:TabularTextDataSet must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:headerRowCount'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangeTabularTextDataSetHeaderRowCount', 'violation', 'Every value of cdif:headerRowCount on cdi:TabularTextDataSet must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangeTabularTextDataSetSkipDataColumns(self):
        """[violation] Every value of cdif:skipDataColumns on cdi:TabularTextDataSet must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:skipDataColumns'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangeTabularTextDataSetSkipDataColumns', 'violation', 'Every value of cdif:skipDataColumns on cdi:TabularTextDataSet must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangeTabularTextDataSetSkipRows(self):
        """[violation] Every value of cdif:skipRows on cdi:TabularTextDataSet must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:skipRows'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangeTabularTextDataSetSkipRows', 'violation', 'Every value of cdif:skipRows on cdi:TabularTextDataSet must be at least 0 (D66).')
        return self


class CdiValueAndConceptDescription(rt.CdifNode):
    """A Formal description of a set of values.
    
    Source definition: Formal description of a set of values. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription]
    """

    CLASS: ClassVar[str] = 'cdi:ValueAndConceptDescription'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:ValueAndConceptDescription',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    classificationLevel: Optional[Literal['Continuous', 'Interval', 'Nominal', 'Ordinal', 'Ratio']] = Field(None, alias='cdif:classificationLevel', description='Indicates the type of relationship, nominal, ordinal, interval, ratio, or continuous. Use where appropriate for the representation type. type: Enumeration {Continuous, Interval, Nominal, Ordinal, Ratio}\n\nSource definition: Indicates the type of relationship, nominal, ordinal, interval, ratio, or continuous. Use where appropriate for the representation type. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-classificationLevel]')
    description: Optional[NonEmpty] = Field(None, alias='cdif:description', description='A description of the value restrictions for this domainin human-readable language. type: string\n\nSource definition: A formal description of the set of values in human-readable language. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-description]')
    formatPattern: Optional[NonEmpty] = Field(None, alias='cdif:formatPattern', description="A pattern for a number as described in Unicode Locale Data Markup Language (LDML) (http://www.unicode.org/reports/tr35/tr35.html) Part 3: Numbers (http://www.unicode.org/reports/tr35/tr35-numbers.html#Number_Format_Patterns) and Part 4. Dates (http://www.unicode.org/reports/tr35/tr35-dates.html#Date_Format_Patterns). Examples would be #,##0.### to describe the pattern for a decimal number, or yyyy.MM.ddTHH:mm:ss zzz for a datetime pattern..  type: string\n\nSource definition: A pattern for a number as described in Unicode Locale Data Markup Language (LDML) (http://www.unicode.org/reports/tr35/tr35.html) Part 3: Numbers (http://www.unicode.org/reports/tr35/tr35-numbers.html#Number_Format_Patterns) and Part 4. Dates (http://www.unicode.org/reports/tr35/tr35-dates.html#Date_Format_Patterns) . Examples would be #,##0.### to describe the pattern for a decimal number, or yyyy.MM.dd G 'at' HH:mm:ss zzz for a datetime pattern. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-formatPattern]")
    logicalExpression: Optional[NonEmpty] = Field(None, alias='cdif:logicalExpression', description='A logical expression where the values of "x" making the expression true are the members of the set of valid values. For example, "(all reals x such that x > 0)" describes the real numbers greater than 0. type: string\n\nSource definition: A logical expression where the values of "x" making the expression true are the members of the set of valid values. For example, "(all reals x such that x > 0)" describes the real numbers greater than 0. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-logicalExpression]')
    maximumValueExclusive: Optional[NonEmpty] = Field(None, alias='cdif:maximumValueExclusive', description='A string denoting the maximum possible value (excluding this value). From the W3C  Recommendation "Metadata Vocabulary for Tabular Data" section 5.11.2: "maxExclusive: An atomic property that contains a single number or string that is the maximum valid value (exclusive). The value of this property becomes the maximum exclusive annotation for the described datatype. See Value Constraints in tabular-data-model (https://www.w3.org/TR/tabular-metadata/) for details." type: string\n\nSource definition: A string denoting the maximum possible value (excluding this value). From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "maxExclusive: An atomic property that contains a single number or string that is the maximum valid value (exclusive). The value of this property becomes the maximum exclusive annotation for the described datatype. See Value Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-maximumValueExclusive]')
    maximumValueInclusive: Optional[NonEmpty] = Field(None, alias='cdif:maximumValueInclusive', description='A string denoting the maximum possible value (including this value). From the W3C  Recommendation "Metadata Vocabulary for Tabular Data" section 5.11.2: "maxExclusive: An atomic property that contains a single number or string that is the maximum valid value (exclusive). The value of this property becomes the maximum exclusive annotation for the described datatype. See Value Constraints in tabular-data-model (https://www.w3.org/TR/tabular-metadata/) for details." type: string\n\nSource definition: A string denoting the maximum possible value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "maximum: An atomic property that contains a single number or string that is the maximum valid value (inclusive); equivalent to maxInclusive. The value of this property becomes the maximum annotation for the described datatype. See Value Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-maximumValueInclusive]')
    minimumValueExclusive: Optional[NonEmpty] = Field(None, alias='cdif:minimumValueExclusive', description='A string denoting the minimum possible value (excluding this value) (see above for origin). type: string\n\nSource definition: A string denoting the minimum possible value (excluding this value). From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "minExclusive: An atomic property that contains a single number or string that is the minimum valid value (exclusive). The value of this property becomes the minimum exclusive annotation for the described datatype. See Value Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-minimumValueExclusive]')
    minimumValueInclusive: Optional[NonEmpty] = Field(None, alias='cdif:minimumValueInclusive', description='A string denoting the minimum possible value (including this value) (see above for origin). type: string\n\nSource definition: A string denoting the minimum possible value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "minimum: An atomic property that contains a single number or string that is the minimum valid value (inclusive); equivalent to minInclusive. The value of this property becomes the minimum annotation for the described datatype. See Value Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-minimumValueInclusive]')
    regularExpression: Optional[NonEmpty] = Field(None, alias='cdif:regularExpression', description='A regular expression (https://en.wikipedia.org/wiki/Regular_expression) that defines the valid syntax for valid value strings. type: string\n\nSource definition: A regular expression where strings matching the expression belong to the set of valid values. Use typeOfContent to specify the syntax of the regularExpression found in content. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ValueAndConceptDescription-regularExpression]')


class CdifEnumerationDomain(rt.CdifNode):
    """A wrapper acting as an extension point to allow a cdif Codelist to be documented as enumerated value domain."""

    CLASS: ClassVar[str] = 'cdif:EnumerationDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:EnumerationDomain',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    references: Optional[Union[SkosConceptScheme, rt.IdRef]] = Field(None, alias='cdif:references', description='a CDIF codelist (skos:ConceptScheme) or link to a codelist whose notation values define the allowed values of this enumeration domain.\n\nSource definition: Category set associated with the enumeration. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/EnumerationDomain_references_CategorySet]')
    purpose: Optional[NonEmpty] = Field(None, alias='cdif:purpose', description='Intent or reason for the Enumerated Domain.    type: string\n\nSource definition: Intent or reason for the object/the description of the object. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/EnumerationDomain-purpose]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')

    @model_validator(mode='after')
    def _rule_R_DD_11(self):
        """[violation] R-DD-11: An enumeration domain names the codelist that defines its values or describes them in prose."""
        n = rt.raw(self)
        if not ((rt.present(n, 'cdif:references')) or (rt.present(n, 'schema:description'))):
            rt.report('R-DD-11', 'violation', 'R-DD-11: An enumeration domain names the codelist that defines its values or describes them in prose.')
        return self

    @model_validator(mode='after')
    def _rule_recDDEnumerationDomainName(self):
        """[warning] schema:name is recommended on cdif:EnumerationDomain in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:name'))):
            rt.report('recDDEnumerationDomainName', 'warning', 'schema:name is recommended on cdif:EnumerationDomain in cdifDataDescription: a record without it gets a warning (D56).')
        return self


class CdifLocatorMapping(rt.CdifNode):
    """extends cdif:PhysicalMapping. Locates a variable's value(s) within a structured (hierarchical) dataset such as XML or JSON, via a locator expression (e.g., XPath or JSONPath). DDI-CDI LocatorMapping. Used in place of column-index/text mappings for cdi:StructuredDataSet distributions."""

    CLASS: ClassVar[str] = 'cdif:LocatorMapping'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:LocatorMapping',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    locator: NonEmpty = Field(alias='cdif:locator', description="Expression locating the variable's value(s) in the structured document (XPath, JSONPath, pointer, etc.). type: string\n\nSource definition: Logical expression which resolves to the value(s) whose position within the file is being described. May be a query string, a path expressions, etc. Must be meaningful in the context of the systems which are designed to operate on the type of structure of the file (i.e., an XPath expression for an XML file, SQL for relational data, etc.) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/LocatorMapping-locator]")
    index: Optional[StrictInt] = Field(None, alias='cdif:index', description='Non-negative integer that orders the fields in the data structure (column number). type: integer minimum: 0 description:\n\nSource definition: Index value of the member in an ordered array. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMappingPosition-value]')
    format: Optional[NonEmpty] = Field(None, alias='cdif:format', description='type: string description: A format for number expressed as a string, or date format like YYYY/MM or MM-DD-YY.\n\nSource definition: This defines the format of the physical representation of the value. From https://www.w3.org/TR/tabular-metadata/ 5.11.2 format: "An atomic property that contains either a single string or an object that defines the format of a value of this type, used when parsing a string value as described in Parsing Cells in [tabular-data-model]. The value of this property becomes the format annotation for the described datatype." See https://www.w3.org/TR/tabular-metadata/ Tabular 6.4.2 "Formats for numeric datatypes" this may include decimalChar, groupChar, pattern "By default, numeric values must be in the formats defined in [xmlschema11-2]. It is not uncommon for numbers within tabular data to be formatted for human consumption, which may involve using commas for decimal points, grouping digits in the number using commas, or adding percent signs to the number." See https://www.w3.org/TR/tabular-metadata/ Tabular 6.4. Formats for Booleans " Boolean values may be represented in many ways aside from the standard 1 and 0 or true and false." See https://www.w3.org/TR/tabular-metadata/ 6.4.4. Formats for dates and times "By default, dates and times are assumed to be in the format defined in [xmlschema11-2]. However dates and times are commonly represented in tabular data in other formats." See https://www.w3.org/TR/tabular-metadata/ 6.4.5 Formats for durations "Durations MUST be formatted and interpreted as defined in [xmlschema11-2], using the [ISO8601] format -?PnYnMnDTnHnMnS. For example, the duration P1Y1D is used for a year and a day; the duration PT2H30M for 2 hours and 30 minutes." See https://www.w3.org/TR/tabular-metadata/ 6.4.6 Formats for other types "If the datatype base is not numeric, boolean, a date/time type, or a duration type, the datatype format annotation provides a regular expression for the string values, with syntax and processing defined by [ECMASCRIPT]. If the supplied value is not a valid regular expression, implementations MUST issue a warning and proceed as if no format had been provided." From DDI3.2 ManagedNumericRepresentation@format "A format for number expressed as a string." From DDI3.2 ManagedDateTimeRepresentation_DateFieldFormat "Describes the format of the date field, in formats such as YYYY/MM or MM-DD-YY, etc. If this element is omitted, then the format is assumed to be the XML Schema format corresponding to the type attribute value." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-format]')
    physicalDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:physicalDataType', description='Identifier or name for the data type concept. A single value wherever it appears — on a variable(cdi:InstanceVariable) and on a physical mapping alike. The value may be a plain string (e.g. "xsd:decimal")or a cdifConceptOrTerm.\n\nSource definition: The base datatype of the physical representation. An integer instance variable might, for example, be stored as a floating point number. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) Inherited 5.7: "datatype: An atomic property that contains either a single string that is the main datatype of the values of the cell or a datatype description object. If the value of this property is a string, it MUST be the name of one of the built-in datatypes defined in section 5.11.1 Built-in Datatypes and this value is normalized to an object whose base property is the original string value. If it is an object then it describes a more specialized datatype. If a cell contains a sequence (i.e. the separator property is specified and not null) then this property specifies the datatype of each value within that sequence. See 5.11 Datatypes and Parsing Cells in [tabular-data-model] for more details. The normalized value of this property becomes the datatype annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-physicalDataType]')
    numberPattern: Optional[NonEmpty] = Field(None, alias='cdif:numberPattern', description='Number format pattern for the field. Note that text-format properties (column width, decimal/digit-group separators, display label) are specified in a TextMapping subclass instance. type: string\n\nSource definition: A pattern description of the format of a numeric value. In W3C part of the datatype format From https://www.w3.org/TR/tabular-metadata/ tabular 6.4.2 pattern: "A number format pattern as defined in [UAX35] http://www.unicode.org/reports/tr35/tr35-31/tr35-numbers.html#Number_Format_Patterns. Implementations MUST recognise number format patterns containing the symbols 0, #, the specified decimalChar (or "." if unspecified), the specified groupChar (or "," if unspecified), E, +, % and ‰. Implementations MAY additionally recognise number format patterns containing other special pattern characters defined in [UAX35]. If the supplied value is not a string, or if it contains an invalid number format pattern or uses special pattern characters that the implementation does not recognise, implementations MUST issue a warning and proceed as if the property had not been specified. If the datatype format annotation is a single string, this is interpreted in the same way as if it were an object with a pattern property whose value is that string. If the groupChar is specified, but no pattern is supplied, when parsing the string value of a cell against this format specification, implementations MUST recognise and parse numbers that consist of: an optional + or - sign, … Implementations MAY also recognise numeric values that are in any of the standard-decimal, standard-percent or standard-scientific formats listed in the Unicode Common Locale Data Repository. …" [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-numberPattern]')
    nullSequence: Optional[NonEmpty] = Field(None, alias='cdif:nullSequence', description='character string that flags a null value for this variable. type: string\n\nSource definition: A string indicating a null value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 4.3: "null: the string or strings which cause the value of cells having string value matching any of these values to be null." From the same source, Inherited 5.7: "null: An atomic property giving the string or strings used for null values within the data. If the string value of the cell is equal to any one of these values, the cell value is null. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the null property is the empty string \'\'. The value of this property becomes the null annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-nullSequence]')
    defaultValue: Optional[NonEmpty] = Field(None, alias='cdif:defaultValue', description='A default string indicating the value to substitute for an empty string. type: string\n\nSource definition: A default string indicating the value to substitute for an empty string. From https://www.w3.org/TR/tabular-metadata/ Inherited 5.7 "default - An atomic property holding a single string that is used to create a default value for the cell in cases where the original string value is an empty string. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the default property is the empty string, "". The value of this property becomes the default annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-defaultValue]')
    scale: Optional[StrictInt] = Field(None, alias='cdif:scale', description="type: integer\n\nSource definition: The scale of the number expressed as an integer. A multiplier to be used in combination with the value to determine the measurement. (E.g., a number expressed in 100's with a value of 5 and a scale of 100 would be 500). [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-scale]")
    decimalPositions: Optional[StrictInt] = Field(None, alias='cdif:decimalPositions', description='number of decimal positions in a decimal number value. type: integer\n\nSource definition: The number of decimal positions expressed as an integer. Used when the decimal position is implied (no decimal separator is present) See DDI 3.2 ManagedNumericRepresentation_decimalPositions [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-decimalPositions]')
    minimumLength: Optional[StrictInt] = Field(None, alias='cdif:minimumLength', description='minimum number of characters in a string value. type: integer\n\nSource definition: The smallest possible value for the length of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "minLength: An atomic property that contains a single integer that is the minimum length of the value. The value of this property becomes the minimum length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-minimumLength]')
    maximumLength: Optional[StrictInt] = Field(None, alias='cdif:maximumLength', description='maximum number of characters in a string value. type: integer\n\nSource definition: The largest possible value of the length of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "maxLength: A numeric atomic property that contains a single integer that is the maximum length of the value. The value of this property becomes the maximum length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-maximumLength]')
    isRequired: Optional[StrictBool] = Field(None, alias='cdif:isRequired', description='flag to indicate if value is required. type: boolean\n\nSource definition: If the value of this property is True indicates that a value is required for the referenced instance variable. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.7 Inherited Properties: "required: A boolean atomic property taking a single value which indicates whether the cell value can be null. See Parsing Cells in [tabular-data-model] for more details. The default is false, which means cells can have null values. The value of this property becomes the required annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-isRequired]')
    formatsInstanceVariable: Optional[rt.IdRef] = Field(None, alias='cdif:formatsInstanceVariable', description='Object reference to a variable defined in schema:variableMeasured.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping_formats_InstanceVariable]')

    @model_validator(mode='after')
    def _rule_R_DD_12(self):
        """[violation] R-DD-12: The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and maximum number of characters in a string value)."""
        n = rt.raw(self)
        if not (all(rt.number(v1) is None or rt.number(v2) is None or rt.number(v1) <= rt.number(v2) for v1 in rt.get(n, 'cdif:minimumLength') for v2 in rt.get(n, 'cdif:maximumLength'))):
            rt.report('R-DD-12', 'violation', 'R-DD-12: The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and maximum number of characters in a string value).')
        return self

    @model_validator(mode='after')
    def _rule_recDDPhysicalMappingFormatsInstanceVariable(self):
        """[warning] cdif:formatsInstanceVariable is recommended on cdif:PhysicalMapping in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:formatsInstanceVariable'))):
            rt.report('recDDPhysicalMappingFormatsInstanceVariable', 'warning', 'cdif:formatsInstanceVariable is recommended on cdif:PhysicalMapping in cdifDataDescription: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingIndex(self):
        """[violation] Every value of cdif:index on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:index'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingIndex', 'violation', 'Every value of cdif:index on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingDecimalPositions(self):
        """[violation] Every value of cdif:decimalPositions on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:decimalPositions'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingDecimalPositions', 'violation', 'Every value of cdif:decimalPositions on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingMinimumLength(self):
        """[violation] Every value of cdif:minimumLength on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:minimumLength'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingMinimumLength', 'violation', 'Every value of cdif:minimumLength on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingMaximumLength(self):
        """[violation] Every value of cdif:maximumLength on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:maximumLength'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingMaximumLength', 'violation', 'Every value of cdif:maximumLength on cdif:PhysicalMapping must be at least 0 (D66).')
        return self


class CdifPhysicalMapping(rt.CdifNode):
    """Defines implementation-specific properties for the representation of a variable in a dataset. Uses 2026 DDI-CDI update flat per-column mapping structure."""

    CLASS: ClassVar[str] = 'cdif:PhysicalMapping'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:PhysicalMapping',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    index: Optional[StrictInt] = Field(None, alias='cdif:index', description='Non-negative integer that orders the fields in the data structure (column number). type: integer minimum: 0 description:\n\nSource definition: Index value of the member in an ordered array. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMappingPosition-value]')
    format: Optional[NonEmpty] = Field(None, alias='cdif:format', description='type: string description: A format for number expressed as a string, or date format like YYYY/MM or MM-DD-YY.\n\nSource definition: This defines the format of the physical representation of the value. From https://www.w3.org/TR/tabular-metadata/ 5.11.2 format: "An atomic property that contains either a single string or an object that defines the format of a value of this type, used when parsing a string value as described in Parsing Cells in [tabular-data-model]. The value of this property becomes the format annotation for the described datatype." See https://www.w3.org/TR/tabular-metadata/ Tabular 6.4.2 "Formats for numeric datatypes" this may include decimalChar, groupChar, pattern "By default, numeric values must be in the formats defined in [xmlschema11-2]. It is not uncommon for numbers within tabular data to be formatted for human consumption, which may involve using commas for decimal points, grouping digits in the number using commas, or adding percent signs to the number." See https://www.w3.org/TR/tabular-metadata/ Tabular 6.4. Formats for Booleans " Boolean values may be represented in many ways aside from the standard 1 and 0 or true and false." See https://www.w3.org/TR/tabular-metadata/ 6.4.4. Formats for dates and times "By default, dates and times are assumed to be in the format defined in [xmlschema11-2]. However dates and times are commonly represented in tabular data in other formats." See https://www.w3.org/TR/tabular-metadata/ 6.4.5 Formats for durations "Durations MUST be formatted and interpreted as defined in [xmlschema11-2], using the [ISO8601] format -?PnYnMnDTnHnMnS. For example, the duration P1Y1D is used for a year and a day; the duration PT2H30M for 2 hours and 30 minutes." See https://www.w3.org/TR/tabular-metadata/ 6.4.6 Formats for other types "If the datatype base is not numeric, boolean, a date/time type, or a duration type, the datatype format annotation provides a regular expression for the string values, with syntax and processing defined by [ECMASCRIPT]. If the supplied value is not a valid regular expression, implementations MUST issue a warning and proceed as if no format had been provided." From DDI3.2 ManagedNumericRepresentation@format "A format for number expressed as a string." From DDI3.2 ManagedDateTimeRepresentation_DateFieldFormat "Describes the format of the date field, in formats such as YYYY/MM or MM-DD-YY, etc. If this element is omitted, then the format is assumed to be the XML Schema format corresponding to the type attribute value." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-format]')
    physicalDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:physicalDataType', description='Identifier or name for the data type concept. A single value wherever it appears — on a variable(cdi:InstanceVariable) and on a physical mapping alike. The value may be a plain string (e.g. "xsd:decimal")or a cdifConceptOrTerm.\n\nSource definition: The base datatype of the physical representation. An integer instance variable might, for example, be stored as a floating point number. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) Inherited 5.7: "datatype: An atomic property that contains either a single string that is the main datatype of the values of the cell or a datatype description object. If the value of this property is a string, it MUST be the name of one of the built-in datatypes defined in section 5.11.1 Built-in Datatypes and this value is normalized to an object whose base property is the original string value. If it is an object then it describes a more specialized datatype. If a cell contains a sequence (i.e. the separator property is specified and not null) then this property specifies the datatype of each value within that sequence. See 5.11 Datatypes and Parsing Cells in [tabular-data-model] for more details. The normalized value of this property becomes the datatype annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-physicalDataType]')
    numberPattern: Optional[NonEmpty] = Field(None, alias='cdif:numberPattern', description='Number format pattern for the field. Note that text-format properties (column width, decimal/digit-group separators, display label) are specified in a TextMapping subclass instance. type: string\n\nSource definition: A pattern description of the format of a numeric value. In W3C part of the datatype format From https://www.w3.org/TR/tabular-metadata/ tabular 6.4.2 pattern: "A number format pattern as defined in [UAX35] http://www.unicode.org/reports/tr35/tr35-31/tr35-numbers.html#Number_Format_Patterns. Implementations MUST recognise number format patterns containing the symbols 0, #, the specified decimalChar (or "." if unspecified), the specified groupChar (or "," if unspecified), E, +, % and ‰. Implementations MAY additionally recognise number format patterns containing other special pattern characters defined in [UAX35]. If the supplied value is not a string, or if it contains an invalid number format pattern or uses special pattern characters that the implementation does not recognise, implementations MUST issue a warning and proceed as if the property had not been specified. If the datatype format annotation is a single string, this is interpreted in the same way as if it were an object with a pattern property whose value is that string. If the groupChar is specified, but no pattern is supplied, when parsing the string value of a cell against this format specification, implementations MUST recognise and parse numbers that consist of: an optional + or - sign, … Implementations MAY also recognise numeric values that are in any of the standard-decimal, standard-percent or standard-scientific formats listed in the Unicode Common Locale Data Repository. …" [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-numberPattern]')
    nullSequence: Optional[NonEmpty] = Field(None, alias='cdif:nullSequence', description='character string that flags a null value for this variable. type: string\n\nSource definition: A string indicating a null value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 4.3: "null: the string or strings which cause the value of cells having string value matching any of these values to be null." From the same source, Inherited 5.7: "null: An atomic property giving the string or strings used for null values within the data. If the string value of the cell is equal to any one of these values, the cell value is null. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the null property is the empty string \'\'. The value of this property becomes the null annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-nullSequence]')
    defaultValue: Optional[NonEmpty] = Field(None, alias='cdif:defaultValue', description='A default string indicating the value to substitute for an empty string. type: string\n\nSource definition: A default string indicating the value to substitute for an empty string. From https://www.w3.org/TR/tabular-metadata/ Inherited 5.7 "default - An atomic property holding a single string that is used to create a default value for the cell in cases where the original string value is an empty string. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the default property is the empty string, "". The value of this property becomes the default annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-defaultValue]')
    scale: Optional[StrictInt] = Field(None, alias='cdif:scale', description="type: integer\n\nSource definition: The scale of the number expressed as an integer. A multiplier to be used in combination with the value to determine the measurement. (E.g., a number expressed in 100's with a value of 5 and a scale of 100 would be 500). [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-scale]")
    decimalPositions: Optional[StrictInt] = Field(None, alias='cdif:decimalPositions', description='number of decimal positions in a decimal number value. type: integer\n\nSource definition: The number of decimal positions expressed as an integer. Used when the decimal position is implied (no decimal separator is present) See DDI 3.2 ManagedNumericRepresentation_decimalPositions [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-decimalPositions]')
    minimumLength: Optional[StrictInt] = Field(None, alias='cdif:minimumLength', description='minimum number of characters in a string value. type: integer\n\nSource definition: The smallest possible value for the length of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "minLength: An atomic property that contains a single integer that is the minimum length of the value. The value of this property becomes the minimum length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-minimumLength]')
    maximumLength: Optional[StrictInt] = Field(None, alias='cdif:maximumLength', description='maximum number of characters in a string value. type: integer\n\nSource definition: The largest possible value of the length of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "maxLength: A numeric atomic property that contains a single integer that is the maximum length of the value. The value of this property becomes the maximum length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-maximumLength]')
    isRequired: Optional[StrictBool] = Field(None, alias='cdif:isRequired', description='flag to indicate if value is required. type: boolean\n\nSource definition: If the value of this property is True indicates that a value is required for the referenced instance variable. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.7 Inherited Properties: "required: A boolean atomic property taking a single value which indicates whether the cell value can be null. See Parsing Cells in [tabular-data-model] for more details. The default is false, which means cells can have null values. The value of this property becomes the required annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-isRequired]')
    formatsInstanceVariable: Optional[rt.IdRef] = Field(None, alias='cdif:formatsInstanceVariable', description='Object reference to a variable defined in schema:variableMeasured.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping_formats_InstanceVariable]')

    @model_validator(mode='after')
    def _rule_R_DD_12(self):
        """[violation] R-DD-12: The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and maximum number of characters in a string value)."""
        n = rt.raw(self)
        if not (all(rt.number(v1) is None or rt.number(v2) is None or rt.number(v1) <= rt.number(v2) for v1 in rt.get(n, 'cdif:minimumLength') for v2 in rt.get(n, 'cdif:maximumLength'))):
            rt.report('R-DD-12', 'violation', 'R-DD-12: The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and maximum number of characters in a string value).')
        return self

    @model_validator(mode='after')
    def _rule_recDDPhysicalMappingFormatsInstanceVariable(self):
        """[warning] cdif:formatsInstanceVariable is recommended on cdif:PhysicalMapping in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:formatsInstanceVariable'))):
            rt.report('recDDPhysicalMappingFormatsInstanceVariable', 'warning', 'cdif:formatsInstanceVariable is recommended on cdif:PhysicalMapping in cdifDataDescription: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingIndex(self):
        """[violation] Every value of cdif:index on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:index'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingIndex', 'violation', 'Every value of cdif:index on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingDecimalPositions(self):
        """[violation] Every value of cdif:decimalPositions on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:decimalPositions'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingDecimalPositions', 'violation', 'Every value of cdif:decimalPositions on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingMinimumLength(self):
        """[violation] Every value of cdif:minimumLength on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:minimumLength'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingMinimumLength', 'violation', 'Every value of cdif:minimumLength on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingMaximumLength(self):
        """[violation] Every value of cdif:maximumLength on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:maximumLength'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingMaximumLength', 'violation', 'Every value of cdif:maximumLength on cdif:PhysicalMapping must be at least 0 (D66).')
        return self


class CdifPrimaryKey(rt.CdifNode):
    """An ordered set of represented variables whose values uniquely identify a record in the dataset. Array order in cdif:isComposedOf is the key position; no intermediate ComponentPosition wrapper is used."""

    CLASS: ClassVar[str] = 'cdif:PrimaryKey'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:PrimaryKey',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isComposedOf: Annotated[List[CdiComponentPosition], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:isComposedOf')


class CdifTextMapping(rt.CdifNode):
    """Physical mapping for a variable in a delimited or fixed-width text dataset. Extends cdifPhysicalMapping with text-format properties (column width and number formatting)."""

    CLASS: ClassVar[str] = 'cdif:TextMapping'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:TextMapping',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    length: Optional[StrictInt] = Field(None, alias='cdif:length', description='The column width if the tabular text is fixed width (TextMapping.length). type: integer\n\nSource definition: Length in characters of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2 "length: A numeric atomic property that contains a single integer that is the exact length of the value. The value of this property becomes the length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." Corresponds to DDI2.5 var/location/width and DDI 3.2 PhysicalLocation/Width. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TextMapping-length]')
    defaultDecimalSeparator: Optional[NonEmpty] = Field(None, alias='cdif:defaultDecimalSeparator', description='Decimal separator used when not otherwise specified (TextMapping.defaultDecimalSeparator). type: string\n\nSource definition: Default value is "." (period). The character separating the integer part from the fractional part of a decimal or real number. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 6.4.2: "decimalChar: A string whose value is used to represent a decimal point within the number. If the supplied value is not a string, implementations MUST issue a warning and proceed as if the property had not been specified." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TextMapping-defaultDecimalSeparator]')
    defaultDigitGroupSeparator: Optional[NonEmpty] = Field(None, alias='cdif:defaultDigitGroupSeparator', description='Digit-group (thousands) separator (TextMapping.defaultDigitGroupSeparator). type: string\n\nSource definition: Default value is null. A character separating groups of digits (for readability). In W3C part of the datatype format From https://www.w3.org/TR/tabular-metadata/ tabular 6.4.2 groupChar: "A string whose value is used to group digits within the number. If the supplied value is not a string, implementations MUST issue a warning and proceed as if the property had not been specified." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/TextMapping-defaultDigitGroupSeparator]')
    displayLabel: Optional[NonEmpty] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string')
    index: Optional[StrictInt] = Field(None, alias='cdif:index', description='Non-negative integer that orders the fields in the data structure (column number). type: integer minimum: 0 description:\n\nSource definition: Index value of the member in an ordered array. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMappingPosition-value]')
    format: Optional[NonEmpty] = Field(None, alias='cdif:format', description='type: string description: A format for number expressed as a string, or date format like YYYY/MM or MM-DD-YY.\n\nSource definition: This defines the format of the physical representation of the value. From https://www.w3.org/TR/tabular-metadata/ 5.11.2 format: "An atomic property that contains either a single string or an object that defines the format of a value of this type, used when parsing a string value as described in Parsing Cells in [tabular-data-model]. The value of this property becomes the format annotation for the described datatype." See https://www.w3.org/TR/tabular-metadata/ Tabular 6.4.2 "Formats for numeric datatypes" this may include decimalChar, groupChar, pattern "By default, numeric values must be in the formats defined in [xmlschema11-2]. It is not uncommon for numbers within tabular data to be formatted for human consumption, which may involve using commas for decimal points, grouping digits in the number using commas, or adding percent signs to the number." See https://www.w3.org/TR/tabular-metadata/ Tabular 6.4. Formats for Booleans " Boolean values may be represented in many ways aside from the standard 1 and 0 or true and false." See https://www.w3.org/TR/tabular-metadata/ 6.4.4. Formats for dates and times "By default, dates and times are assumed to be in the format defined in [xmlschema11-2]. However dates and times are commonly represented in tabular data in other formats." See https://www.w3.org/TR/tabular-metadata/ 6.4.5 Formats for durations "Durations MUST be formatted and interpreted as defined in [xmlschema11-2], using the [ISO8601] format -?PnYnMnDTnHnMnS. For example, the duration P1Y1D is used for a year and a day; the duration PT2H30M for 2 hours and 30 minutes." See https://www.w3.org/TR/tabular-metadata/ 6.4.6 Formats for other types "If the datatype base is not numeric, boolean, a date/time type, or a duration type, the datatype format annotation provides a regular expression for the string values, with syntax and processing defined by [ECMASCRIPT]. If the supplied value is not a valid regular expression, implementations MUST issue a warning and proceed as if no format had been provided." From DDI3.2 ManagedNumericRepresentation@format "A format for number expressed as a string." From DDI3.2 ManagedDateTimeRepresentation_DateFieldFormat "Describes the format of the date field, in formats such as YYYY/MM or MM-DD-YY, etc. If this element is omitted, then the format is assumed to be the XML Schema format corresponding to the type attribute value." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-format]')
    physicalDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:physicalDataType', description='Identifier or name for the data type concept. A single value wherever it appears — on a variable(cdi:InstanceVariable) and on a physical mapping alike. The value may be a plain string (e.g. "xsd:decimal")or a cdifConceptOrTerm.\n\nSource definition: The base datatype of the physical representation. An integer instance variable might, for example, be stored as a floating point number. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) Inherited 5.7: "datatype: An atomic property that contains either a single string that is the main datatype of the values of the cell or a datatype description object. If the value of this property is a string, it MUST be the name of one of the built-in datatypes defined in section 5.11.1 Built-in Datatypes and this value is normalized to an object whose base property is the original string value. If it is an object then it describes a more specialized datatype. If a cell contains a sequence (i.e. the separator property is specified and not null) then this property specifies the datatype of each value within that sequence. See 5.11 Datatypes and Parsing Cells in [tabular-data-model] for more details. The normalized value of this property becomes the datatype annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable-physicalDataType]')
    numberPattern: Optional[NonEmpty] = Field(None, alias='cdif:numberPattern', description='Number format pattern for the field. Note that text-format properties (column width, decimal/digit-group separators, display label) are specified in a TextMapping subclass instance. type: string\n\nSource definition: A pattern description of the format of a numeric value. In W3C part of the datatype format From https://www.w3.org/TR/tabular-metadata/ tabular 6.4.2 pattern: "A number format pattern as defined in [UAX35] http://www.unicode.org/reports/tr35/tr35-31/tr35-numbers.html#Number_Format_Patterns. Implementations MUST recognise number format patterns containing the symbols 0, #, the specified decimalChar (or "." if unspecified), the specified groupChar (or "," if unspecified), E, +, % and ‰. Implementations MAY additionally recognise number format patterns containing other special pattern characters defined in [UAX35]. If the supplied value is not a string, or if it contains an invalid number format pattern or uses special pattern characters that the implementation does not recognise, implementations MUST issue a warning and proceed as if the property had not been specified. If the datatype format annotation is a single string, this is interpreted in the same way as if it were an object with a pattern property whose value is that string. If the groupChar is specified, but no pattern is supplied, when parsing the string value of a cell against this format specification, implementations MUST recognise and parse numbers that consist of: an optional + or - sign, … Implementations MAY also recognise numeric values that are in any of the standard-decimal, standard-percent or standard-scientific formats listed in the Unicode Common Locale Data Repository. …" [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-numberPattern]')
    nullSequence: Optional[NonEmpty] = Field(None, alias='cdif:nullSequence', description='character string that flags a null value for this variable. type: string\n\nSource definition: A string indicating a null value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 4.3: "null: the string or strings which cause the value of cells having string value matching any of these values to be null." From the same source, Inherited 5.7: "null: An atomic property giving the string or strings used for null values within the data. If the string value of the cell is equal to any one of these values, the cell value is null. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the null property is the empty string \'\'. The value of this property becomes the null annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-nullSequence]')
    defaultValue: Optional[NonEmpty] = Field(None, alias='cdif:defaultValue', description='A default string indicating the value to substitute for an empty string. type: string\n\nSource definition: A default string indicating the value to substitute for an empty string. From https://www.w3.org/TR/tabular-metadata/ Inherited 5.7 "default - An atomic property holding a single string that is used to create a default value for the cell in cases where the original string value is an empty string. See Parsing Cells in [tabular-data-model] for more details. If not specified, the default for the default property is the empty string, "". The value of this property becomes the default annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-defaultValue]')
    scale: Optional[StrictInt] = Field(None, alias='cdif:scale', description="type: integer\n\nSource definition: The scale of the number expressed as an integer. A multiplier to be used in combination with the value to determine the measurement. (E.g., a number expressed in 100's with a value of 5 and a scale of 100 would be 500). [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-scale]")
    decimalPositions: Optional[StrictInt] = Field(None, alias='cdif:decimalPositions', description='number of decimal positions in a decimal number value. type: integer\n\nSource definition: The number of decimal positions expressed as an integer. Used when the decimal position is implied (no decimal separator is present) See DDI 3.2 ManagedNumericRepresentation_decimalPositions [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-decimalPositions]')
    minimumLength: Optional[StrictInt] = Field(None, alias='cdif:minimumLength', description='minimum number of characters in a string value. type: integer\n\nSource definition: The smallest possible value for the length of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "minLength: An atomic property that contains a single integer that is the minimum length of the value. The value of this property becomes the minimum length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-minimumLength]')
    maximumLength: Optional[StrictInt] = Field(None, alias='cdif:maximumLength', description='maximum number of characters in a string value. type: integer\n\nSource definition: The largest possible value of the length of the physical representation of the value. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.11.2: "maxLength: A numeric atomic property that contains a single integer that is the maximum length of the value. The value of this property becomes the maximum length annotation for the described datatype. See Length Constraints in [tabular-data-model] for details." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-maximumLength]')
    isRequired: Optional[StrictBool] = Field(None, alias='cdif:isRequired', description='flag to indicate if value is required. type: boolean\n\nSource definition: If the value of this property is True indicates that a value is required for the referenced instance variable. From the W3C Recommendation "Metadata Vocabulary for Tabular Data" (https://www.w3.org/TR/tabular-metadata/) 5.7 Inherited Properties: "required: A boolean atomic property taking a single value which indicates whether the cell value can be null. See Parsing Cells in [tabular-data-model] for more details. The default is false, which means cells can have null values. The value of this property becomes the required annotation for the described column." [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping-isRequired]')
    formatsInstanceVariable: Optional[rt.IdRef] = Field(None, alias='cdif:formatsInstanceVariable', description='Object reference to a variable defined in schema:variableMeasured.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalMapping_formats_InstanceVariable]')

    @model_validator(mode='after')
    def _rule_R_DD_12(self):
        """[violation] R-DD-12: The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and maximum number of characters in a string value)."""
        n = rt.raw(self)
        if not (all(rt.number(v1) is None or rt.number(v2) is None or rt.number(v1) <= rt.number(v2) for v1 in rt.get(n, 'cdif:minimumLength') for v2 in rt.get(n, 'cdif:maximumLength'))):
            rt.report('R-DD-12', 'violation', 'R-DD-12: The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and maximum number of characters in a string value).')
        return self

    @model_validator(mode='after')
    def _rule_recDDPhysicalMappingFormatsInstanceVariable(self):
        """[warning] cdif:formatsInstanceVariable is recommended on cdif:PhysicalMapping in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'cdif:formatsInstanceVariable'))):
            rt.report('recDDPhysicalMappingFormatsInstanceVariable', 'warning', 'cdif:formatsInstanceVariable is recommended on cdif:PhysicalMapping in cdifDataDescription: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingIndex(self):
        """[violation] Every value of cdif:index on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:index'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingIndex', 'violation', 'Every value of cdif:index on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingDecimalPositions(self):
        """[violation] Every value of cdif:decimalPositions on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:decimalPositions'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingDecimalPositions', 'violation', 'Every value of cdif:decimalPositions on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingMinimumLength(self):
        """[violation] Every value of cdif:minimumLength on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:minimumLength'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingMinimumLength', 'violation', 'Every value of cdif:minimumLength on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangePhysicalMappingMaximumLength(self):
        """[violation] Every value of cdif:maximumLength on cdif:PhysicalMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:maximumLength'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangePhysicalMappingMaximumLength', 'violation', 'Every value of cdif:maximumLength on cdif:PhysicalMapping must be at least 0 (D66).')
        return self

    @model_validator(mode='after')
    def _rule_rangeTextMappingLength(self):
        """[violation] Every value of cdif:length on cdif:TextMapping must be at least 0 (D66)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:length'), lambda v1: rt.number(v1) is None or rt.number(v1) >= 0.0)):
            rt.report('rangeTextMappingLength', 'violation', 'Every value of cdif:length on cdif:TextMapping must be at least 0 (D66).')
        return self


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
    unitCode: Optional[Union[SchemaDefinedTerm, NonEmpty]] = Field(None, alias='schema:unitCode', description='Source definition: The unit of measurement given using the UN/CEFACT Common Code (3 characters) or a URL. Other codes than the UN/CEFACT Common Code may be used with a prefix followed by a colon. [schema.org: https://schema.org/unitCode]')
    minValue: Optional[Decimal] = Field(None, alias='schema:minValue', description='Source definition: The lower value of some characteristic or property. [schema.org: https://schema.org/minValue]')
    maxValue: Optional[Decimal] = Field(None, alias='schema:maxValue', description='Source definition: The upper value of some characteristic or property. [schema.org: https://schema.org/maxValue]')
    url: Optional[Union[CdifLabeledLink, AbsoluteUri]] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')

    @model_validator(mode='after')
    def _rule_recDDVariableMeasuredPropertyID(self):
        """[warning] schema:propertyID is recommended on cdif:VariableMeasured in cdifDataDescription: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:propertyID'))):
            rt.report('recDDVariableMeasuredPropertyID', 'warning', 'schema:propertyID is recommended on cdif:VariableMeasured in cdifDataDescription: a record without it gets a warning (D56).')
        return self


class SchemaDataDownload(rt.CdifNode):
    """file-based access to a resource via URL; the DataDownload object provides a link to get the resource content, along with information about the serialization format and conventions used.
    
    Source definition: All or part of a Dataset in downloadable form. [schema.org: https://schema.org/DataDownload]
    """

    CLASS: ClassVar[str] = 'schema:DataDownload'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DataDownload',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPhysicalMapping: Optional[Annotated[List[Union[CdifPhysicalMapping, CdifTextMapping, CdifLocatorMapping]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:hasPhysicalMapping', description='Distribution-level characterization — properties describing the physical file(s) on schema:distribution (e.g. character set, content size). Per-field physical mappings linking the variable measured to the physical representation in the file - column index, format, physical data type, null sequence, etc. Each item is a cdifPhysicalMapping or one of its specializations (cdifTextMapping for tabular text, cdifLocatorMapping for structured data); the dataset-type branches below tighten the item type. Note on file-size properties. Earlier drafts defined cdif:fileSize / cdif:fileSizeUofM; t\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalDataSet_has_PhysicalMapping]')
    characterSet: Optional[NonEmpty] = Field(None, alias='cdif:characterSet', description='Source definition: Default character set used in the physical data set. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/PhysicalDataSet-characterSet]')

    @model_validator(mode='before')
    @classmethod
    def _cotype_CdiTabularTextDataSet(cls, d):
        """Co-type cdi:TabularTextDataSet (D18, D58): a node also typed so satisfies its model."""
        if isinstance(d, dict) and rt.type_contains(d, ('cdi:TabularTextDataSet',)):
            CdiTabularTextDataSet.model_validate(d)
        return d

    @model_validator(mode='after')
    def _rule_R_DD_13(self):
        """[violation] R-DD-13: A tabular text distribution maps its fields (cdif:hasPhysicalMapping)."""
        n = rt.raw(self)
        if not ((not (rt.type_contains(n, ('cdi:TabularTextDataSet',)))) or (1 <= len(rt.get(n, 'cdif:hasPhysicalMapping')))):
            rt.report('R-DD-13', 'violation', 'R-DD-13: A tabular text distribution maps its fields (cdif:hasPhysicalMapping).')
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
    hasPrimaryKey: Optional[Union[CdifPrimaryKey, rt.IdRef]] = Field(None, alias='cdif:hasPrimaryKey', description='Variables in the structure that uniquely identify a record.')
    statistics: Optional[Annotated[List[Union[CdiStatistics, rt.IdRef, CdiCategoryStatistics, CdiStatisticsCollection]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:statistics', description='summary statistics for the dataset: each entry is a cdi:Statistics bundle, cdi:CategoryStatistics, or a cdi:StatisticsCollection, given inline or as an @id reference to a node declared elsewhere in the document.')
    variableMeasured: Annotated[List[CdiInstanceVariable], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='schema:variableMeasured', description='Source definition: The variableMeasured property can indicate (repeated as necessary) the variables that are measured in some dataset, either described as text or as pairs of identifier and description using PropertyValue, or more explicitly as a StatisticalVariable. [schema.org: https://schema.org/variableMeasured]')

    @model_validator(mode='after')
    def _rule_ruleDDConformance(self):
        """[violation] A record of cdifDataDescription declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5))."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/data_description/2.0', 'cdif:data_description/2.0')))):
            rt.report('ruleDDConformance', 'violation', 'A record of cdifDataDescription declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5)).')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_01(self):
        """[violation] R-DD-01: A record declaring Data Description conformance describes at least one variable."""
        n = rt.raw(self)
        if not ((not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/data_description/2.0', 'cdif:data_description/2.0'))))) or (1 <= len(rt.get(n, 'schema:variableMeasured')))):
            rt.report('R-DD-01', 'violation', 'R-DD-01: A record declaring Data Description conformance describes at least one variable.')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_05(self):
        """[warning] R-DD-05: A qualified variable is one of the same dataset's variables."""
        n = rt.raw(self)
        if not (rt.every([x for v1 in rt.get(n, 'schema:variableMeasured') for x in rt.get(v1, 'cdif:qualifies')], lambda v2: rt.ident(v2) in [rt.ident(y) for y in rt.get(n, 'schema:variableMeasured')])):
            rt.report('R-DD-05', 'warning', "R-DD-05: A qualified variable is one of the same dataset's variables.")
        return self

    @model_validator(mode='after')
    def _rule_R_DD_08(self):
        """[violation] R-DD-08: Statistics attached to the dataset are dataset-level aggregates."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:statistics'), lambda v1: rt.is_ref(v1) or ((not rt.get(v1, 'cdif:appliesTo')) and (not rt.get(v1, 'cdif:indexedBy'))))):
            rt.report('R-DD-08', 'violation', 'R-DD-08: Statistics attached to the dataset are dataset-level aggregates.')
        return self

    @model_validator(mode='after')
    def _rule_R_DD_09(self):
        """[violation] R-DD-09: In a record composing Discovery and Data Description, each variable is typed both ways."""
        n = rt.raw(self)
        if not ((not ({'cdifDiscovery', 'cdifDataDescription'} <= COMPOSED)) or (rt.every(rt.get(n, 'schema:variableMeasured'), lambda v1: (rt.type_contains(v1, ('cdi:InstanceVariable',))) and (rt.type_contains(v1, ('schema:PropertyValue',)))))):
            rt.report('R-DD-09', 'violation', 'R-DD-09: In a record composing Discovery and Data Description, each variable is typed both ways.')
        return self


class CdiDescriptorValueDomain(rt.CdifNode):
    """cdi:DescriptorValueDomain: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdi:DescriptorValueDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:DescriptorValueDomain',)
    IDENTITY: ClassVar[str] = 'optional'


class CdiRepresentedVariable(rt.CdifNode):
    """cdi:RepresentedVariable: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdi:RepresentedVariable'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:RepresentedVariable',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifIdentifier(rt.CdifNode):
    """cdif:Identifier: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:Identifier'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValue',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifLabeledLink(rt.CdifNode):
    """cdif:LabeledLink: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:LabeledLink'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaDefinedTerm(rt.CdifNode):
    """schema:DefinedTerm: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:DefinedTerm'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DefinedTerm',)
    IDENTITY: ClassVar[str] = 'optional'


class SkosConcept(rt.CdifNode):
    """skos:Concept: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'skos:Concept'
    TYPE_VALUES: ClassVar[tuple] = ('skos:Concept',)
    IDENTITY: ClassVar[str] = 'required'


class SkosConceptScheme(rt.CdifNode):
    """skos:ConceptScheme: not selected by cdifDataDescription. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'skos:ConceptScheme'
    TYPE_VALUES: ClassVar[tuple] = ('skos:ConceptScheme',)
    IDENTITY: ClassVar[str] = 'required'


_MODELS = [CdiCategoryStatistics, CdiComponentPosition, CdiDescriptorVariable, CdiInstanceVariable, CdiSentinelValueDomain, CdiStatistic, CdiStatistics, CdiStatisticsCollection, CdiSubstantiveValueDomain, CdiTabularTextDataSet, CdiValueAndConceptDescription, CdifEnumerationDomain, CdifLocatorMapping, CdifPhysicalMapping, CdifPrimaryKey, CdifTextMapping, CdifVariableMeasured, SchemaDataDownload, SchemaDataset, CdiDescriptorValueDomain, CdiRepresentedVariable, CdifIdentifier, CdifLabeledLink, SchemaDefinedTerm, SkosConcept, SkosConceptScheme]
for _m in _MODELS:
    _m.model_rebuild()

Record = SchemaDataset
_TARGETS = {('cdi:DescriptorVariable',): CdiDescriptorVariable, ('cdi:TabularTextDataSet',): CdiTabularTextDataSet, ('cdif:LocatorMapping',): CdifLocatorMapping, ('cdif:PhysicalMapping',): CdifPhysicalMapping, ('cdif:TextMapping',): CdifTextMapping, ('schema:DataDownload',): SchemaDataDownload}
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
