"""CDIF profile cdifDataStructure (https://w3id.org/cdif/data_structure/2.0): Pydantic models generated from the resolved workbook model; do not edit.

Open (D82 (3)): properties the profile does not select are kept as extra fields. The profile stands alone (D93);
a record of a composite profile (D92) is validated with the module of each member
(Pydantic entry modules are not generated in this prototype).

Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).
Rules not evaluated on the JSON document (graph only, or needing the entry point):
  R-DS-07 on cdi:LongDataStructure: counting items that may be references (graph only)
  R-DS-08 on cdif:ForeignKey: count of P equals count of Q across nodes (graph only)
  R-DS-10 on cdi:VariableDescriptorComponent: inverse path or this (graph only)
  R-DS-11 on cdi:DimensionalDataStructure: @type or properties of a reference (graph only)
  R-DS-11 on cdi:LongDataStructure: @type or properties of a reference (graph only)
  R-DS-11 on cdi:WideDataStructure: @type or properties of a reference (graph only)
  R-DS-15 on cdif:DescriptorValueEntry: PATH has type X (graph only)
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

PROFILE = 'cdifDataStructure'
CONFORMS_TO = 'https://w3id.org/cdif/data_structure/2.0'
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

AbsoluteUri = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^[a-zA-Z][a-zA-Z0-9+.-]*:[^\\s]*$'), AfterValidator(rt.base_pattern('^\\S*$'))]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]

class CdiAttributeComponent(rt.CdifNode):
    """Role given to a represented variable in the context of a data structure to qualify observations or provide other supplementary information. Permitted in all three concrete DataStructure subtypes.
    
    Source definition: Role given to a represented variable in the context of a data structure to qualify observations or provide other types of supplementary information. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/AttributeComponent]
    """

    CLASS: ClassVar[str] = 'cdi:AttributeComponent'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:AttributeComponent',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructureComponent',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    qualifies: Optional[Annotated[List[Union[CdiAttributeComponent, rt.IdRef, CdiDimensionComponent, CdiIdentifierComponent, CdiMeasureComponent, CdiVariableDescriptorComponent, CdiVariableValueComponent]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:qualifies', description='Other components that this attribute qualifies.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/AttributeComponent_qualifies_DataStructureComponent]')
    semantic: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:semantic', description='Qualifies the purpose or use of the component via an external controlled vocabulary.\n\nSource definition: Qualifies the purpose or use expressed as a paired external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent-semantic]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    isDefinedByRepresentedVariable: Optional[Union[CdiRepresentedVariable, rt.IdRef, CdiInstanceVariable]] = Field(None, alias='cdif:isDefinedByRepresentedVariable', description='Source definition: Data structure component is defined by zero to one represented variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent_isDefinedBy_RepresentedVariable]')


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


class CdiDescriptorValueDomain(rt.CdifNode):
    """The set of permissible values for a variable playing the role of a variable descriptor component. Each entry pairs a code (cdif:value) with the represented variable that the code identifies (cdif:isDefinedBy).
    
    Source definition: Set of permissible values for a variable playing the role of a variable descriptor component. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DescriptorValueDomain]
    """

    CLASS: ClassVar[str] = 'cdi:DescriptorValueDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:DescriptorValueDomain',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    takesValuesFrom: Union[Annotated[rt.ListOf[CdifDescriptorValueEntry], AfterValidator(rt.list_len(1, None))], Annotated[List[CdifDescriptorValueEntry], Field(min_length=1), AfterValidator(rt.unique)]] = Field(alias='cdif:takesValuesFrom', description='value is a cdif:EnumerationDomain or an object reference to an EnumerationDomain. The enumeration domain is  wrapper for a cdif codelist object.')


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
    describedUnitOfMeasure: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:describedUnitOfMeasure', description='Source definition: The unit in which the data values are measured (kg, pound, euro), expressed as a value from a controlled system of entries (i.e., QDT). Supports the provision of an identifier for the entry in the authoritative source (a URI, etc.), and the specific vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-describedUnitOfMeasure]')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: Human understandable name (linguistic signifier, word, phrase, or mnemonic). May follow ISO/IEC 11179-5 naming principles, and have context provided to specify usage. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-name]')
    displayLabel: Optional[Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-displayLabel]')
    definition: Optional[NonEmpty] = Field(None, alias='cdif:definition', description="Natural-language meaning of the variable. Mutually exclusive with cdif:externalDefinition.\n\nSource definition: Natural language statement conveying the meaning of a concept, differentiating it from other concepts. Supports the use of multiple languages and structured text. 'externalDefinition' can't be used if 'definition' is used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-definition]")
    externalDefinition: Optional[CdifLabeledLink] = Field(None, alias='cdif:externalDefinition', description='Source definition: A reference to an external definition of a concept (that is, a concept which is described outside the content of the DDI-CDI metadata description). An example is a SKOS concept. The definition property is assumed to duplicate the external one referenced if externalDefinition is used. Other corresponding properties are assumed to be included unchanged if used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-externalDefinition]')
    descriptiveText: Optional[NonEmpty] = Field(None, alias='cdif:descriptiveText', description='Source definition: A short natural language account of the characteristics of the object. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable-descriptiveText]')
    hasIntendedDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:hasIntendedDataType', description='Intended physical datatype for variable values.\n\nSource definition: The data type intended to be used by this variable. Supports the optional use of an external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-hasIntendedDataType]')
    simpleUnitOfMeasure: Optional[NonEmpty] = Field(None, alias='cdif:simpleUnitOfMeasure', description='Unit expressed as a simple string when no controlled-vocabulary entry is available or needed.\n\nSource definition: The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system) or needed (as in the case of broad agreement within the community of use [i.e., ISO country codes, currencies, etc. in SDMX]) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-simpleUnitOfMeasure]')
    unitOfMeasureKind: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:unitOfMeasureKind', description='Kind of unit (e.g., "temperature", "salinity"), allowing translation between equivalent units.\n\nSource definition: Kind of unit of measure, so that it may be prone to translation to equivalent UOMs. Example values include "acceleration," "temperature," "salinity", etc. This description exists at the conceptual level, indicating a limitation on the type of representations which may be used for the variable as it is made more concrete. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable-unitOfMeasureKind]')
    measures: Optional[Union[CdiUnitType, rt.IdRef]] = Field(None, alias='cdif:measures', description='Source definition: The measures association is intended to describe specific relationships between the ConceptualVariable and UnitType classes, and similar relationships between their sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable_measures_UnitType]')
    takesSubstantiveValuesFrom: Optional[Union[CdiSubstantiveValueDomain, rt.IdRef]] = Field(None, alias='cdif:takesSubstantiveValuesFrom', description='The set of valid, meaningful values for this variable.\n\nSource definition: The substantive representation (substantive value domain) of the variable. This is equivalent to the relationship "Measures" in the Generic Statistical Information Model (GSIM) although GSIM makes no distinction between substantive and sentinel values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain]')
    takesSentinelValuesFrom: Optional[Annotated[List[Union[CdiSentinelValueDomain, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:takesSentinelValuesFrom', description='Sentinel (missing / not-applicable) values for this variable.\n\nSource definition: A represented variable may have more than one sets of sentinel value domains, one for each type of software platform on which related instance variables might be instantiated. All of the sentinel value domains must have sentinel conceptual domains that correspond exactly. This allows codes for missing values to be explicitly matched across platforms. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain]')
    usesConcept: Optional[Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesConcept', description='Source definition: The uses association is intended to describe specific relationships between Concepts and several of its sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept_uses_Concept]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')

    @model_validator(mode='after')
    def _rule_R_DS_09(self):
        """[violation] R-DS-09: A represented variable has a definition or an external definition, not both."""
        n = rt.raw(self)
        if not (sum([(rt.present(n, 'cdif:definition')), (rt.present(n, 'cdif:externalDefinition'))]) <= 1):
            rt.report('R-DS-09', 'violation', 'R-DS-09: A represented variable has a definition or an external definition, not both.')
        return self

    @model_validator(mode='after')
    def _rule_R_DS_12(self):
        """[violation] R-DS-12: In Data Structure a descriptor variable takes its values through cdif:hasValuesFrom; the inherited cdif:takesSubstantiveValuesFrom is not used."""
        n = rt.raw(self)
        if not (not bool(rt.get(n, 'cdif:takesSubstantiveValuesFrom'))):
            rt.report('R-DS-12', 'violation', 'R-DS-12: In Data Structure a descriptor variable takes its values through cdif:hasValuesFrom; the inherited cdif:takesSubstantiveValuesFrom is not used.')
        return self

    @model_validator(mode='after')
    def _rule_recDSRepresentedVariableName(self):
        """[warning] schema:name is recommended on cdi:RepresentedVariable in cdifDataStructure: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:name'))):
            rt.report('recDSRepresentedVariableName', 'warning', 'schema:name is recommended on cdi:RepresentedVariable in cdifDataStructure: a record without it gets a warning (D56).')
        return self


class CdiDimensionComponent(rt.CdifNode):
    """Role given to a represented variable that acts as a coordinate axis in a multidimensional structure. Used only in cdi:DimensionalDataStructure. Dimensions are typically categorical (codelist-valued) or quantized continuous variables (e.g., time bins).  The value domain for the represented variable associated with this component defines the dimension space.
    
    Source definition: Role given to a represented variable in the context of a dimensional data structure to identify the universes associated with data points. The variable acts as a field in the compound identifier (the key structure) to disambiguate the cells in the multi-dimensional "cube". [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionComponent]
    """

    CLASS: ClassVar[str] = 'cdi:DimensionComponent'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:DimensionComponent',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructureComponent',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    categoricalAdditivity: StrictBool = Field(False, alias='cdif:categoricalAdditivity', description='Source definition: Indicates whether categories at a specific level can be combined to provide the value for their shared parent category. Value is True if categories can be added together (collapsed) to create higher-level categories. An example would be age categories. Five-year age categories can be collapsed into 10-year age categories. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionComponent-categoricalAdditivity]')
    isDefinedByRepresentedVariable: Union[CdiRepresentedVariable, rt.IdRef, CdiInstanceVariable] = Field(alias='cdif:isDefinedByRepresentedVariable', description='Source definition: Data structure component is defined by zero to one represented variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent_isDefinedBy_RepresentedVariable]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')


class CdiDimensionGroup(rt.CdifNode):
    """A collection of dimension components that can be reused across multiple dimensional data structures (for example Sex, Province, Marital Status). Definition from DDI-CDI 1.1b (D06); the IG's year/month/day example describes another concept and is not used.
    
    Source definition: Collection of dimensions that can be reused across multiple dimensional structures. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionGroup]
    """

    CLASS: ClassVar[str] = 'cdi:DimensionGroup'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:DimensionGroup',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasDimensionComponent: Annotated[List[Union[CdiDimensionComponent, rt.IdRef]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:hasDimensionComponent', description='Source definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionGroup_has_DimensionComponent]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: Human understandable name (linguistic signifier, word, phrase, or mnemonic). May follow ISO/IEC 11179-5 naming principles, and have context provided to specify usage. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionGroup-name]')


class CdiDimensionalDataStructure(rt.CdifNode):
    """Structure of a multidimensional ("cube") dataset, described by dimension, measure and attribute components. Subtype of cdi:DataStructure.
    
    Source definition: Structure of a dimensional data set (organized collection of multidimensional data). It is described by dimension, measure and attribute components. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionalDataStructure]
    """

    CLASS: ClassVar[str] = 'cdi:DimensionalDataStructure'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:DimensionalDataStructure',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructure',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasDataStructureComponent: Annotated[List[Union[CdiAttributeComponent, rt.IdRef, CdiDimensionComponent, CdiIdentifierComponent, CdiMeasureComponent, CdiVariableDescriptorComponent, CdiVariableValueComponent]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:hasDataStructureComponent', description='The components that make up the data structure. The valid component subtypes depend on the concrete DataStructure subtype — see each subtype below.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_DataStructureComponent]')
    usesDimensionGroup: Optional[Annotated[List[Union[CdiDimensionGroup, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesDimensionGroup', description='Source definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DimensionalDataStructure_uses_DimensionGroup]')
    hasPrimaryKey: Optional[Union[CdifPrimaryKey, rt.IdRef]] = Field(None, alias='cdif:hasPrimaryKey', description='Variables in the structure that uniquely identify a record.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_PrimaryKey]')
    hasForeignKey: Optional[Annotated[List[Union[CdifForeignKey, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:hasForeignKey', description='Variables whose values identify records in a different dataset.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_ForeignKey]')

    @model_validator(mode='after')
    def _rule_R_DS_02(self):
        """[violation] R-DS-02: Component kinds of a dimensional structure (DDI-CDI class definition)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:hasDataStructureComponent'), lambda v1: rt.is_ref(v1) or (rt.type_contains(v1, ('cdi:DimensionComponent',)) or rt.type_contains(v1, ('cdi:MeasureComponent',)) or rt.type_contains(v1, ('cdi:AttributeComponent',))))):
            rt.report('R-DS-02', 'violation', 'R-DS-02: Component kinds of a dimensional structure (DDI-CDI class definition).')
        return self

    @model_validator(mode='after')
    def _rule_R_DS_06(self):
        """[warning] R-DS-06: Every dimension of a used DimensionGroup also appears in the structure's components."""
        n = rt.raw(self)
        if not (rt.every([x for v1 in rt.get(n, 'cdif:usesDimensionGroup') for x in rt.get(v1, 'cdif:hasDimensionComponent')], lambda v2: rt.ident(v2) in [rt.ident(y) for y in rt.get(n, 'cdif:hasDataStructureComponent')])):
            rt.report('R-DS-06', 'warning', "R-DS-06: Every dimension of a used DimensionGroup also appears in the structure's components.")
        return self

    @model_validator(mode='after')
    def _rule_R_DS_13(self):
        """[warning] R-DS-13: A dimensional data structure should have at least one cdi:DimensionComponent."""
        n = rt.raw(self)
        if not (rt.some(rt.get(n, 'cdif:hasDataStructureComponent'), lambda v1: rt.is_ref(v1) or (rt.type_contains(v1, ('cdi:DimensionComponent',))))):
            rt.report('R-DS-13', 'warning', 'R-DS-13: A dimensional data structure should have at least one cdi:DimensionComponent.')
        return self

    @model_validator(mode='after')
    def _rule_R_DS_14(self):
        """[violation] R-DS-14: A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure."""
        n = rt.raw(self)
        if not (not (rt.type_contains(n, ('cdi:DataStructure',)))):
            rt.report('R-DS-14', 'violation', 'R-DS-14: A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure.')
        return self


class CdiIdentifierComponent(rt.CdifNode):
    """Role given to a represented variable that identifies the unit (individual) that is the subject of properties specified in the record. Used in cdi:WideDataStructure and cdi:LongDataStructure.
    
    Source definition: Role given to a represented variable in the context of a long or wide data structure to identify the units associated to data points, and in dimensional and key value data structures to provide identifying fields for the instance values. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/IdentifierComponent]
    """

    CLASS: ClassVar[str] = 'cdi:IdentifierComponent'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:IdentifierComponent',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructureComponent',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isDefinedByRepresentedVariable: Union[CdiRepresentedVariable, rt.IdRef, CdiInstanceVariable] = Field(alias='cdif:isDefinedByRepresentedVariable', description='Source definition: Data structure component is defined by zero to one represented variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent_isDefinedBy_RepresentedVariable]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')


class CdiInstanceVariable(rt.CdifNode):
    """Source definition: Use of a represented variable within a data set. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/InstanceVariable]"""

    CLASS: ClassVar[str] = 'cdi:InstanceVariable'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:InstanceVariable',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    describedUnitOfMeasure: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:describedUnitOfMeasure', description='Source definition: The unit in which the data values are measured (kg, pound, euro), expressed as a value from a controlled system of entries (i.e., QDT). Supports the provision of an identifier for the entry in the authoritative source (a URI, etc.), and the specific vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-describedUnitOfMeasure]')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: Human understandable name (linguistic signifier, word, phrase, or mnemonic). May follow ISO/IEC 11179-5 naming principles, and have context provided to specify usage. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-name]')
    displayLabel: Optional[Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-displayLabel]')
    definition: Optional[NonEmpty] = Field(None, alias='cdif:definition', description="Natural-language meaning of the variable. Mutually exclusive with cdif:externalDefinition.\n\nSource definition: Natural language statement conveying the meaning of a concept, differentiating it from other concepts. Supports the use of multiple languages and structured text. 'externalDefinition' can't be used if 'definition' is used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-definition]")
    externalDefinition: Optional[CdifLabeledLink] = Field(None, alias='cdif:externalDefinition', description='Source definition: A reference to an external definition of a concept (that is, a concept which is described outside the content of the DDI-CDI metadata description). An example is a SKOS concept. The definition property is assumed to duplicate the external one referenced if externalDefinition is used. Other corresponding properties are assumed to be included unchanged if used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-externalDefinition]')
    descriptiveText: Optional[NonEmpty] = Field(None, alias='cdif:descriptiveText', description='Source definition: A short natural language account of the characteristics of the object. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable-descriptiveText]')
    hasIntendedDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:hasIntendedDataType', description='Intended physical datatype for variable values.\n\nSource definition: The data type intended to be used by this variable. Supports the optional use of an external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-hasIntendedDataType]')
    simpleUnitOfMeasure: Optional[NonEmpty] = Field(None, alias='cdif:simpleUnitOfMeasure', description='Unit expressed as a simple string when no controlled-vocabulary entry is available or needed.\n\nSource definition: The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system) or needed (as in the case of broad agreement within the community of use [i.e., ISO country codes, currencies, etc. in SDMX]) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-simpleUnitOfMeasure]')
    unitOfMeasureKind: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:unitOfMeasureKind', description='Kind of unit (e.g., "temperature", "salinity"), allowing translation between equivalent units.\n\nSource definition: Kind of unit of measure, so that it may be prone to translation to equivalent UOMs. Example values include "acceleration," "temperature," "salinity", etc. This description exists at the conceptual level, indicating a limitation on the type of representations which may be used for the variable as it is made more concrete. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable-unitOfMeasureKind]')
    measures: Optional[Union[CdiUnitType, rt.IdRef]] = Field(None, alias='cdif:measures', description='Source definition: The measures association is intended to describe specific relationships between the ConceptualVariable and UnitType classes, and similar relationships between their sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable_measures_UnitType]')
    takesSubstantiveValuesFrom: Optional[Union[CdiSubstantiveValueDomain, rt.IdRef]] = Field(None, alias='cdif:takesSubstantiveValuesFrom', description='The set of valid, meaningful values for this variable.\n\nSource definition: The substantive representation (substantive value domain) of the variable. This is equivalent to the relationship "Measures" in the Generic Statistical Information Model (GSIM) although GSIM makes no distinction between substantive and sentinel values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain]')
    takesSentinelValuesFrom: Optional[Annotated[List[Union[CdiSentinelValueDomain, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:takesSentinelValuesFrom', description='Sentinel (missing / not-applicable) values for this variable.\n\nSource definition: A represented variable may have more than one sets of sentinel value domains, one for each type of software platform on which related instance variables might be instantiated. All of the sentinel value domains must have sentinel conceptual domains that correspond exactly. This allows codes for missing values to be explicitly matched across platforms. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain]')
    usesConcept: Optional[Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesConcept', description='Source definition: The uses association is intended to describe specific relationships between Concepts and several of its sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept_uses_Concept]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')

    @model_validator(mode='after')
    def _rule_R_DS_09(self):
        """[violation] R-DS-09: A represented variable has a definition or an external definition, not both."""
        n = rt.raw(self)
        if not (sum([(rt.present(n, 'cdif:definition')), (rt.present(n, 'cdif:externalDefinition'))]) <= 1):
            rt.report('R-DS-09', 'violation', 'R-DS-09: A represented variable has a definition or an external definition, not both.')
        return self

    @model_validator(mode='after')
    def _rule_recDSRepresentedVariableName(self):
        """[warning] schema:name is recommended on cdi:RepresentedVariable in cdifDataStructure: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:name'))):
            rt.report('recDSRepresentedVariableName', 'warning', 'schema:name is recommended on cdi:RepresentedVariable in cdifDataStructure: a record without it gets a warning (D56).')
        return self


class CdiLongDataStructure(rt.CdifNode):
    """Structure of a long ("entity-attribute-value") dataset, described by identifier, measure, attribute, variable-descriptor and variable-value components. Subtype of cdi:DataStructure.
    
    Source definition: Structure of a long dataset (organized collection of long data). It is described by identifier, measure, attribute, variable descriptor and variable value components. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/LongDataStructure]
    """

    CLASS: ClassVar[str] = 'cdi:LongDataStructure'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:LongDataStructure',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructure',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasDataStructureComponent: Annotated[List[Union[CdiAttributeComponent, rt.IdRef, CdiDimensionComponent, CdiIdentifierComponent, CdiMeasureComponent, CdiVariableDescriptorComponent, CdiVariableValueComponent]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:hasDataStructureComponent', description='The components that make up the data structure. The valid component subtypes depend on the concrete DataStructure subtype — see each subtype below.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_DataStructureComponent]')
    hasPrimaryKey: Optional[Union[CdifPrimaryKey, rt.IdRef]] = Field(None, alias='cdif:hasPrimaryKey', description='Variables in the structure that uniquely identify a record.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_PrimaryKey]')
    hasForeignKey: Optional[Annotated[List[Union[CdifForeignKey, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:hasForeignKey', description='Variables whose values identify records in a different dataset.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_ForeignKey]')

    @model_validator(mode='after')
    def _rule_R_DS_03(self):
        """[violation] R-DS-03: Component kinds of a long structure (DDI-CDI class definition)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:hasDataStructureComponent'), lambda v1: rt.is_ref(v1) or (rt.type_contains(v1, ('cdi:IdentifierComponent',)) or rt.type_contains(v1, ('cdi:VariableDescriptorComponent',)) or rt.type_contains(v1, ('cdi:VariableValueComponent',)) or rt.type_contains(v1, ('cdi:AttributeComponent',))))):
            rt.report('R-DS-03', 'violation', 'R-DS-03: Component kinds of a long structure (DDI-CDI class definition).')
        return self

    @model_validator(mode='after')
    def _rule_R_DS_14(self):
        """[violation] R-DS-14: A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure."""
        n = rt.raw(self)
        if not (not (rt.type_contains(n, ('cdi:DataStructure',)))):
            rt.report('R-DS-14', 'violation', 'R-DS-14: A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure.')
        return self


class CdiMeasureComponent(rt.CdifNode):
    """Role given to a represented variable that holds the observed or derived values of the dataset. Permitted in cdi:DimensionalDataStructure and cdi:WideDataStructure. (In cdi:LongDataStructure the measured value is carried by cdi:VariableValueComponent instead.)
    
    Source definition: Role given to a represented variable in the context of a data structure to hold the observed/derived values. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/MeasureComponent]
    """

    CLASS: ClassVar[str] = 'cdi:MeasureComponent'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:MeasureComponent',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructureComponent',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    semantic: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:semantic', description='Qualifies the purpose or use of the component via an external controlled vocabulary.\n\nSource definition: Qualifies the purpose or use expressed as a paired external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent-semantic]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: Human understandable name (linguistic signifier, word, phrase, or mnemonic). May follow ISO/IEC 11179-5 naming principles, and have context provided to specify usage. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/MeasureComponent-name]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    isDefinedByRepresentedVariable: Optional[Union[CdiRepresentedVariable, rt.IdRef, CdiInstanceVariable]] = Field(None, alias='cdif:isDefinedByRepresentedVariable', description='Source definition: Data structure component is defined by zero to one represented variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent_isDefinedBy_RepresentedVariable]')


class CdiRepresentedVariable(rt.CdifNode):
    """A conceptual variable bound to a substantive value domain — logical in the sense that it is not tied to a particular physical data type or column position. Components in a DataStructure reference RepresentedVariables to indicate which logical variable plays which role. RepresentedVariables are the same thing across wide / long / dimensional structures, which is what lets the same dataset be presented in more than one layout.
    
    Source definition: Conceptual variable with a substantive value domain specified. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable]
    """

    CLASS: ClassVar[str] = 'cdi:RepresentedVariable'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:RepresentedVariable',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    displayLabel: Optional[Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-displayLabel]')
    definition: Optional[NonEmpty] = Field(None, alias='cdif:definition', description="Natural-language meaning of the variable. Mutually exclusive with cdif:externalDefinition.\n\nSource definition: Natural language statement conveying the meaning of a concept, differentiating it from other concepts. Supports the use of multiple languages and structured text. 'externalDefinition' can't be used if 'definition' is used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-definition]")
    externalDefinition: Optional[CdifLabeledLink] = Field(None, alias='cdif:externalDefinition', description='Source definition: A reference to an external definition of a concept (that is, a concept which is described outside the content of the DDI-CDI metadata description). An example is a SKOS concept. The definition property is assumed to duplicate the external one referenced if externalDefinition is used. Other corresponding properties are assumed to be included unchanged if used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-externalDefinition]')
    descriptiveText: Optional[NonEmpty] = Field(None, alias='cdif:descriptiveText', description='Source definition: A short natural language account of the characteristics of the object. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable-descriptiveText]')
    hasIntendedDataType: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:hasIntendedDataType', description='Intended physical datatype for variable values.\n\nSource definition: The data type intended to be used by this variable. Supports the optional use of an external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-hasIntendedDataType]')
    describedUnitOfMeasure: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:describedUnitOfMeasure', description='Source definition: The unit in which the data values are measured (kg, pound, euro), expressed as a value from a controlled system of entries (i.e., QDT). Supports the provision of an identifier for the entry in the authoritative source (a URI, etc.), and the specific vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-describedUnitOfMeasure]')
    simpleUnitOfMeasure: Optional[NonEmpty] = Field(None, alias='cdif:simpleUnitOfMeasure', description='Unit expressed as a simple string when no controlled-vocabulary entry is available or needed.\n\nSource definition: The unit in which the data values are measured (kg, pound, euro), expressed as a simple string, in cases where no additional information is available (in the legacy system) or needed (as in the case of broad agreement within the community of use [i.e., ISO country codes, currencies, etc. in SDMX]) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable-simpleUnitOfMeasure]')
    unitOfMeasureKind: Optional[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='cdif:unitOfMeasureKind', description='Kind of unit (e.g., "temperature", "salinity"), allowing translation between equivalent units.\n\nSource definition: Kind of unit of measure, so that it may be prone to translation to equivalent UOMs. Example values include "acceleration," "temperature," "salinity", etc. This description exists at the conceptual level, indicating a limitation on the type of representations which may be used for the variable as it is made more concrete. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable-unitOfMeasureKind]')
    measures: Optional[Union[CdiUnitType, rt.IdRef]] = Field(None, alias='cdif:measures', description='Source definition: The measures association is intended to describe specific relationships between the ConceptualVariable and UnitType classes, and similar relationships between their sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/ConceptualVariable_measures_UnitType]')
    takesSubstantiveValuesFrom: Optional[Union[CdiSubstantiveValueDomain, rt.IdRef]] = Field(None, alias='cdif:takesSubstantiveValuesFrom', description='The set of valid, meaningful values for this variable.\n\nSource definition: The substantive representation (substantive value domain) of the variable. This is equivalent to the relationship "Measures" in the Generic Statistical Information Model (GSIM) although GSIM makes no distinction between substantive and sentinel values. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSubstantiveValuesFrom_SubstantiveValueDomain]')
    takesSentinelValuesFrom: Optional[Annotated[List[Union[CdiSentinelValueDomain, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:takesSentinelValuesFrom', description='Sentinel (missing / not-applicable) values for this variable.\n\nSource definition: A represented variable may have more than one sets of sentinel value domains, one for each type of software platform on which related instance variables might be instantiated. All of the sentinel value domains must have sentinel conceptual domains that correspond exactly. This allows codes for missing values to be explicitly matched across platforms. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/RepresentedVariable_takesSentinelValuesFrom_SentinelValueDomain]')
    usesConcept: Optional[Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesConcept', description='Source definition: The uses association is intended to describe specific relationships between Concepts and several of its sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept_uses_Concept]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: Human understandable name (linguistic signifier, word, phrase, or mnemonic). May follow ISO/IEC 11179-5 naming principles, and have context provided to specify usage. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-name]')

    @model_validator(mode='after')
    def _rule_R_DS_09(self):
        """[violation] R-DS-09: A represented variable has a definition or an external definition, not both."""
        n = rt.raw(self)
        if not (sum([(rt.present(n, 'cdif:definition')), (rt.present(n, 'cdif:externalDefinition'))]) <= 1):
            rt.report('R-DS-09', 'violation', 'R-DS-09: A represented variable has a definition or an external definition, not both.')
        return self

    @model_validator(mode='after')
    def _rule_recDSRepresentedVariableName(self):
        """[warning] schema:name is recommended on cdi:RepresentedVariable in cdifDataStructure: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:name'))):
            rt.report('recDSRepresentedVariableName', 'warning', 'schema:name is recommended on cdi:RepresentedVariable in cdifDataStructure: a record without it gets a warning (D56).')
        return self


class CdiUnitType(rt.CdifNode):
    """A type or class of objects of interest (units). Used as the structured value of cdif:measures on a represented variable's unit description.
    
    Source definition: Unit type is a type or class of objects of interest (units). [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/UnitType]
    """

    CLASS: ClassVar[str] = 'cdi:UnitType'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:UnitType',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    displayLabel: Optional[Annotated[List[Union[rt.LangString, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:displayLabel', description='A human-readable display label for the value domain. type: string\n\nSource definition: A human-readable display label for the object. Supports the use of multiple languages. Repeat for labels with different content, for example, labels with differing length limitations. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-displayLabel]')
    definition: Optional[NonEmpty] = Field(None, alias='cdif:definition', description="Natural-language meaning of the variable. Mutually exclusive with cdif:externalDefinition.\n\nSource definition: Natural language statement conveying the meaning of a concept, differentiating it from other concepts. Supports the use of multiple languages and structured text. 'externalDefinition' can't be used if 'definition' is used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-definition]")
    externalDefinition: Optional[CdifLabeledLink] = Field(None, alias='cdif:externalDefinition', description='Source definition: A reference to an external definition of a concept (that is, a concept which is described outside the content of the DDI-CDI metadata description). An example is a SKOS concept. The definition property is assumed to duplicate the external one referenced if externalDefinition is used. Other corresponding properties are assumed to be included unchanged if used. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept-externalDefinition]')
    descriptiveText: Optional[NonEmpty] = Field(None, alias='cdif:descriptiveText', description='Source definition: A short natural language account of the characteristics of the object. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/UnitType-descriptiveText]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    usesConcept: Optional[Annotated[List[Union[SkosConcept, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:usesConcept', description='Source definition: The uses association is intended to describe specific relationships between Concepts and several of its sub-classes. This is documented in section VII.D.5 of the "DDI-Cross Domain Integration: Detailed Model" document. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/Concept_uses_Concept]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')


class CdiVariableDescriptorComponent(rt.CdifNode):
    """Role given to a represented variable that holds codes identifying which logical variable a given row in a long-format dataset is recording. Used only in cdi:LongDataStructure.
    
    Source definition: Role given to a represented variable in the context of a data structure to provide codes for variable identification. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/VariableDescriptorComponent]
    """

    CLASS: ClassVar[str] = 'cdi:VariableDescriptorComponent'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:VariableDescriptorComponent',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructureComponent',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isDefinedByDescriptorVariable: CdiDescriptorVariable = Field(alias='cdif:isDefinedByDescriptorVariable', description='Source definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/VariableDescriptorComponent_isDefinedBy_DescriptorVariable]')
    refersTo: Optional[rt.IdRef] = Field(None, alias='cdif:refersTo', description='Source definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/VariableDescriptorComponent_refersTo_VariableValueComponent]')
    semantic: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:semantic', description='Qualifies the purpose or use of the component via an external controlled vocabulary.\n\nSource definition: Qualifies the purpose or use expressed as a paired external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent-semantic]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    isDefinedByRepresentedVariable: Optional[Union[CdiRepresentedVariable, rt.IdRef, CdiInstanceVariable]] = Field(None, alias='cdif:isDefinedByRepresentedVariable', description='Source definition: Data structure component is defined by zero to one represented variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent_isDefinedBy_RepresentedVariable]')


class CdiVariableValueComponent(rt.CdifNode):
    """Role given to a represented variable that carries the value of whichever logical variable the row's VariableDescriptorComponent identifies. Used only in cdi:LongDataStructure.
    
    Source definition: Role given to a represented variable in the context of a data structure to record values of multiple variables. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/VariableValueComponent]
    """

    CLASS: ClassVar[str] = 'cdi:VariableValueComponent'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:VariableValueComponent',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructureComponent',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    semantic: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:semantic', description='Qualifies the purpose or use of the component via an external controlled vocabulary.\n\nSource definition: Qualifies the purpose or use expressed as a paired external controlled vocabulary. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent-semantic]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    isDefinedByRepresentedVariable: Optional[Union[CdiRepresentedVariable, rt.IdRef, CdiInstanceVariable]] = Field(None, alias='cdif:isDefinedByRepresentedVariable', description='Source definition: Data structure component is defined by zero to one represented variable. [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructureComponent_isDefinedBy_RepresentedVariable]')


class CdiWideDataStructure(rt.CdifNode):
    """Structure of a wide (one-row-per-unit) dataset, described by identifier, measure and attribute components. Each record represents properties of one unit in the population. Subtype of cdi:DataStructure.
    
    Source definition: Structure of a wide dataset (organized collection of wide data). It is described by identifier, measure and attribute components. [DDI-CDI 1.1b, provisional: http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/WideDataStructure]
    """

    CLASS: ClassVar[str] = 'cdi:WideDataStructure'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:WideDataStructure',)
    IDENTITY: ClassVar[str] = 'optional'
    ABSTRACT_PARENTS: ClassVar[tuple] = ('cdi:DataStructure',)       # D16: flattened, base classes for documentation
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasDataStructureComponent: Annotated[List[Union[CdiAttributeComponent, rt.IdRef, CdiDimensionComponent, CdiIdentifierComponent, CdiMeasureComponent, CdiVariableDescriptorComponent, CdiVariableValueComponent]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:hasDataStructureComponent', description='The components that make up the data structure. The valid component subtypes depend on the concrete DataStructure subtype — see each subtype below.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_DataStructureComponent]')
    hasPrimaryKey: Optional[Union[CdifPrimaryKey, rt.IdRef]] = Field(None, alias='cdif:hasPrimaryKey', description='Variables in the structure that uniquely identify a record.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_PrimaryKey]')
    hasForeignKey: Optional[Annotated[List[Union[CdifForeignKey, rt.IdRef]], AfterValidator(rt.unique)]] = Field(None, alias='cdif:hasForeignKey', description='Variables whose values identify records in a different dataset.\n\nSource definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataStructure_has_ForeignKey]')

    @model_validator(mode='after')
    def _rule_R_DS_04(self):
        """[violation] R-DS-04: Component kinds of a wide structure (DDI-CDI class definition)."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'cdif:hasDataStructureComponent'), lambda v1: rt.is_ref(v1) or (rt.type_contains(v1, ('cdi:IdentifierComponent',)) or rt.type_contains(v1, ('cdi:MeasureComponent',)) or rt.type_contains(v1, ('cdi:AttributeComponent',))))):
            rt.report('R-DS-04', 'violation', 'R-DS-04: Component kinds of a wide structure (DDI-CDI class definition).')
        return self

    @model_validator(mode='after')
    def _rule_R_DS_14(self):
        """[violation] R-DS-14: A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure."""
        n = rt.raw(self)
        if not (not (rt.type_contains(n, ('cdi:DataStructure',)))):
            rt.report('R-DS-14', 'violation', 'R-DS-14: A data structure is typed with its layout (Wide, Long or Dimensional), not with the abstract cdi:DataStructure.')
        return self


class CdifDescriptorValueEntry(rt.CdifNode):
    """One entry of a descriptor value domain: a code as it appears in the descriptor column (cdif:value) and a reference to the variable it stands for (cdif:isDefinedBy), a cdi:InstanceVariable or cdi:RepresentedVariable defined in the dataset's schema:variableMeasured, never inline. A typed node (@type cdif:DescriptorValueEntry, @id optional), written in the ordered list cdif:takesValuesFrom (D95, issue cdif-umlmodel#8)."""

    CLASS: ClassVar[str] = 'cdif:DescriptorValueEntry'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:DescriptorValueEntry',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    value: NonEmpty = Field(alias='cdif:value')
    isDefinedBy: rt.IdRef = Field(alias='cdif:isDefinedBy')


class CdifForeignKey(rt.CdifNode):
    """A set of represented variables whose values match a primary key in another dataset, expressing a cross-dataset reference."""

    CLASS: ClassVar[str] = 'cdif:ForeignKey'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:ForeignKey',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isComposedOf: Annotated[List[CdiComponentPosition], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:isComposedOf')
    references: rt.IdRef = Field(alias='cdif:references', description='a CDIF codelist (skos:ConceptScheme) or link to a codelist whose notation values define the allowed values of this enumeration domain.')


class CdifIdentifier(rt.CdifNode):
    """Identifier of a component or variable in a global context.
    
    The identifier node may carry an @id (Identity optional, as in CDIF 2.0; group N, 16 Dec 2026).
    
    Source definition: A property-value pair, e.g. representing a feature of a product or place. Use the 'name' property for the name of the property. If there is an additional human-readable version of the value, put that into the 'description' property. Always use specific schema.org properties when a) they exist and b) you can populate them. Using PropertyValue as a substitute will typically not trigger the same effect as using the original, specific property. [schema.org: https://schema.org/PropertyValue]
    """

    CLASS: ClassVar[str] = 'cdif:Identifier'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValue',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    propertyID: Optional[Union[rt.IdRef, NonEmpty]] = Field(None, alias='schema:propertyID', description='Source definition: A commonly used identifier for the characteristic represented by the property, e.g. a manufacturer or a standard code for a property. propertyID can be (1) a prefixed string, mainly meant to be used with standards for product properties; (2) a site-specific, non-prefixed string (e.g. the primary key of the property or the vendor-specific ID of the property), or (3) a URL indicating the type of the property, either pointing to an external vocabulary, or a Web resource that describes the property (e.g. a glossary entry). Standards bodies should promote a standard prefix for the identifiers of properties from their standards. [schema.org: https://schema.org/propertyID]')
    value: Optional[NonEmpty] = Field(None, alias='schema:value', description="Source definition: The value of a QuantitativeValue (including Observation) or property value node. * For QuantitativeValue and MonetaryAmount, the recommended type for values is 'Number'. * For PropertyValue, it can be 'Text', 'Number', 'Boolean', 'StructuredValue' or 'QualitativeValue'. * Use values from 0123456789 (Unicode 'DIGIT ZERO' (U+0030) to 'DIGIT NINE' (U+0039)) rather than superficially similar Unicode symbols. * Use '.' (Unicode 'FULL STOP' (U+002E)) rather than ',' to indicate a decimal point. Avoid using these symbols as a readability separator. [schema.org: https://schema.org/value]")
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')

    @model_validator(mode='after')
    def _rule_recDSIdentifierPropertyID(self):
        """[warning] schema:propertyID is recommended on cdif:Identifier in cdifDataStructure: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:propertyID'))):
            rt.report('recDSIdentifierPropertyID', 'warning', 'schema:propertyID is recommended on cdif:Identifier in cdifDataStructure: a record without it gets a warning (D56).')
        return self


class CdifPrimaryKey(rt.CdifNode):
    """An ordered set of represented variables whose values uniquely identify a record in the dataset. Array order in cdif:isComposedOf is the key position; no intermediate ComponentPosition wrapper is used."""

    CLASS: ClassVar[str] = 'cdif:PrimaryKey'
    TYPE_VALUES: ClassVar[tuple] = ('cdif:PrimaryKey',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isComposedOf: Annotated[List[CdiComponentPosition], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='cdif:isComposedOf')


class SchemaDataDownload(rt.CdifNode):
    """file-based access to a resource via URL; the DataDownload object provides a link to get the resource content, along with information about the serialization format and conventions used.
    
    Source definition: All or part of a Dataset in downloadable form. [schema.org: https://schema.org/DataDownload]
    """

    CLASS: ClassVar[str] = 'schema:DataDownload'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DataDownload',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    isStructuredBy: Optional[Union[CdiDimensionalDataStructure, rt.IdRef, CdiLongDataStructure, CdiWideDataStructure]] = Field(None, alias='cdif:isStructuredBy', description='Source definition: (no definition in source) [DDI-CDI 1.1b, provisional; mapped (D29): http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/DataSet_isStructuredBy_DataStructure]')


class SchemaDataset(rt.CdifNode):
    """A collection of data described by a CDIF metadata record; the root class of the CDIF profiles (profileRoot, D12). CDIF adopts schema:Dataset; see the Source definition.
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'schema:Dataset'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')

    @model_validator(mode='after')
    def _rule_ruleDSConformance(self):
        """[violation] A record of cdifDataStructure declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5))."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/data_structure/2.0', 'cdif:data_structure/2.0')))):
            rt.report('ruleDSConformance', 'violation', 'A record of cdifDataStructure declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5)).')
        return self

    @model_validator(mode='after')
    def _rule_R_DS_01(self):
        """[violation] R-DS-01: A record declaring the profile has at least one DataDownload linked to a data structure."""
        n = rt.raw(self)
        if not ((not (rt.some([x for v2 in rt.get(n, 'schema:subjectOf') for x in rt.get(v2, 'dcterms:conformsTo')], lambda v3: rt.has_value(v3, ('https://w3id.org/cdif/data_structure/2.0', 'cdif:data_structure/2.0'))))) or (rt.some(rt.get(n, 'schema:distribution'), lambda v1: (rt.type_contains(v1, ('schema:DataDownload',))) and (bool(rt.get(v1, 'cdif:isStructuredBy')))))):
            rt.report('R-DS-01', 'violation', 'R-DS-01: A record declaring the profile has at least one DataDownload linked to a data structure.')
        return self


class CdiSentinelValueDomain(rt.CdifNode):
    """cdi:SentinelValueDomain: not selected by cdifDataStructure. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdi:SentinelValueDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:SentinelValueDomain',)
    IDENTITY: ClassVar[str] = 'optional'


class CdiSubstantiveValueDomain(rt.CdifNode):
    """cdi:SubstantiveValueDomain: not selected by cdifDataStructure. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdi:SubstantiveValueDomain'
    TYPE_VALUES: ClassVar[tuple] = ('cdi:SubstantiveValueDomain',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifLabeledLink(rt.CdifNode):
    """cdif:LabeledLink: not selected by cdifDataStructure. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:LabeledLink'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaDefinedTerm(rt.CdifNode):
    """schema:DefinedTerm: not selected by cdifDataStructure. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:DefinedTerm'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DefinedTerm',)
    IDENTITY: ClassVar[str] = 'optional'


class SkosConcept(rt.CdifNode):
    """skos:Concept: not selected by cdifDataStructure. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'skos:Concept'
    TYPE_VALUES: ClassVar[tuple] = ('skos:Concept',)
    IDENTITY: ClassVar[str] = 'required'


_MODELS = [CdiAttributeComponent, CdiComponentPosition, CdiDescriptorValueDomain, CdiDescriptorVariable, CdiDimensionComponent, CdiDimensionGroup, CdiDimensionalDataStructure, CdiIdentifierComponent, CdiInstanceVariable, CdiLongDataStructure, CdiMeasureComponent, CdiRepresentedVariable, CdiUnitType, CdiVariableDescriptorComponent, CdiVariableValueComponent, CdiWideDataStructure, CdifDescriptorValueEntry, CdifForeignKey, CdifIdentifier, CdifPrimaryKey, SchemaDataDownload, SchemaDataset, CdiSentinelValueDomain, CdiSubstantiveValueDomain, CdifLabeledLink, SchemaDefinedTerm, SkosConcept]
for _m in _MODELS:
    _m.model_rebuild()

Record = Union[SchemaDataset, CdiWideDataStructure, CdiLongDataStructure, CdiDimensionalDataStructure]
_TARGETS = {('schema:DataDownload',): SchemaDataDownload}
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
