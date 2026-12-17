"""CDIF profile cdifCore (https://w3id.org/cdif/core/2.0): Pydantic models generated from the resolved workbook model; do not edit.

Open (D82 (3)): properties the profile does not select are kept as extra fields. The profile stands alone (D93);
a record of a composite profile (D92) is validated with the module of each member
(Pydantic entry modules are not generated in this prototype).

Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).
Rules not evaluated on the JSON document (graph only, or needing the entry point):
  R-CORE-15 on schema:DataDownload: inverse path or this (graph only)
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

PROFILE = 'cdifCore'
CONFORMS_TO = 'https://w3id.org/cdif/core/2.0'
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

AbsoluteUri = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^[a-zA-Z][a-zA-Z0-9+.-]*:[^\\s]*$'), AfterValidator(rt.base_pattern('^\\S*$'))]
Decimal = Union[StrictInt, StrictFloat]
Email = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$')]
HexBinary = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^([0-9A-Fa-f]{2})*$')]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]
XsdDate = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdDateTime = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\\.[0-9]+)?|24:00:00(\\.0+)?)(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYear = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYearMonth = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]

class CdifActionEntryPoint(rt.CdifNode):
    """The target of a schema:Action: the URL template for invoking the action, with HTTP method and content type (D33). Serialized as schema:EntryPoint.
    
    Source definition: An entry point, within some Web-based protocol. [schema.org: https://schema.org/EntryPoint]
    """

    CLASS: ClassVar[str] = 'cdif:ActionEntryPoint'
    TYPE_VALUES: ClassVar[tuple] = ('schema:EntryPoint',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    urlTemplate: NonEmpty = Field(alias='schema:urlTemplate', description='Source definition: An url template (RFC6570) that will be used to construct the target of the execution of the action. [schema.org: https://schema.org/urlTemplate]')
    httpMethod: Optional[Annotated[List[Literal['GET', 'PUT', 'POST', 'PATCH', 'DELETE', 'COPY', 'HEAD', 'OPTIONS', 'PROPFIND']], AfterValidator(rt.unique)]] = Field(None, alias='schema:httpMethod', description='Source definition: An HTTP method that specifies the appropriate HTTP method for a request to an HTTP EntryPoint. Values are capitalized strings as used in HTTP. [schema.org: https://schema.org/httpMethod]')
    contentType: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:contentType', description='Source definition: The supported content type(s) for an EntryPoint response. [schema.org: https://schema.org/contentType]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')


class CdifCatalogRecord(rt.CdifNode):
    """This is the class used to provide information about the metadata record itself.
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'cdif:CatalogRecord'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    additionalType: Annotated[List[rt.IdRef], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    about: rt.IdRef = Field(alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    conformsTo: Annotated[List[rt.IdRef], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='dcterms:conformsTo', description="Identifiers for conformance classes/profiles that the metadata record follows. For CDIF Core this must include 'https://w3id.org/cdif/core/1.1'; a record that also conforms to a higher-level profile (e.g. Discovery) lists that profile's identifier as well.\n\nSource definition: An established standard to which the described resource conforms. [DCMI Metadata Terms 2020-01-20: http://purl.org/dc/terms/conformsTo]")
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    maintainer: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:maintainer', description='Source definition: A maintainer of a Dataset, software package (SoftwareApplication), or other Project. A maintainer is a Person or Organization that manages contributions to, and/or publication of, some (typically complex) artifact. It is common for distributions of software and data to be based on "upstream" sources. When maintainer is applied to a specific version of something e.g. a particular version or packaging of a Dataset, it is always possible that the upstream source has a different maintainer. The isBasedOn property can be used to indicate such relationships between datasets to make the different maintenance roles clear. Similarly in the case of software, a package may have dedicated maintainers working on integration into software distributions such as Ubuntu, as well as upstream maintainers of the underlying work. [schema.org: https://schema.org/maintainer]')
    sdDatePublished: Optional[XsdDate] = Field(None, alias='schema:sdDatePublished', description='Source definition: Indicates the date on which the current structured data was generated / published. Typically used alongside sdPublisher. [schema.org: https://schema.org/sdDatePublished]')
    includedInDataCatalog: Optional[SchemaDataCatalog] = Field(None, alias='schema:includedInDataCatalog', description='Source definition: A data catalog which contains this dataset. [schema.org: https://schema.org/includedInDataCatalog]')

    @model_validator(mode='after')
    def _rule_R_CORE_11(self):
        """[violation] R-CORE-11: A catalog record declares dcat:CatalogRecord in schema:additionalType (as an IRI)."""
        n = rt.raw(self)
        if not (rt.some(rt.get(n, 'schema:additionalType'), lambda v1: rt.has_value(v1, ('dcat:CatalogRecord', 'http://www.w3.org/ns/dcat#CatalogRecord')))):
            rt.report('R-CORE-11', 'violation', 'R-CORE-11: A catalog record declares dcat:CatalogRecord in schema:additionalType (as an IRI).')
        return self


class CdifContributor(rt.CdifNode):
    """For more granularity on how an agent contributed to a resource, use schema:Role. The schema.org documentation does not state that the Role type is an expected data type for the contributor property, but that is addressed in this blog post (http://blog.schema.org/2014/06/introducing-role.html). see also ESIPfed Science on Schema.org roles of people note (https://github.com/ESIPFed/science-on-schema.org/blob/develop/guides/Dataset.md#roles-of-people).
    
    Source definition: Represents additional information about a relationship or property. For example a Role can be used to say that a 'member' role linking some SportsTeam to a player occurred during a particular time period. Or that a Person's 'actor' role in a Movie was for some particular characterName. Such properties can be attached to a Role entity, which is then associated with the main entities using ordinary properties like 'member' or 'actor'. See also blog post. [schema.org: https://schema.org/Role]
    """

    CLASS: ClassVar[str] = 'cdif:Contributor'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Role',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    roleName: Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty] = Field(alias='schema:roleName', description="Source definition: A role played, performed or filled by a person or organization. For example, the team of creators for a comic book might fill the roles named 'inker', 'penciller', and 'letterer'; or an athlete in a SportsTeam might play in the position named 'Quarterback'. [schema.org: https://schema.org/roleName]")
    contributor: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:contributor', description='Source definition: A secondary contributor to the CreativeWork or Event. [schema.org: https://schema.org/contributor]')
    agent: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:agent', description='Source definition: The direct performer or driver of the action (animate or inanimate). E.g. *John* wrote a book. [schema.org: https://schema.org/agent]')
    participant: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:participant', description='Source definition: Other co-agents that participated in the action indirectly. E.g. John wrote a book with *Steve*. [schema.org: https://schema.org/participant]')

    @model_validator(mode='after')
    def _rule_R_CORE_12(self):
        """[violation] R-CORE-12: A Role names its agent with schema:contributor, schema:agent or schema:participant."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:contributor')) or (rt.present(n, 'schema:agent')) or (rt.present(n, 'schema:participant'))):
            rt.report('R-CORE-12', 'violation', 'R-CORE-12: A Role names its agent with schema:contributor, schema:agent or schema:participant.')
        return self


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
    value: Optional[NonEmpty] = Field(None, alias='schema:value', description="Source definition: The value of a QuantitativeValue (including Observation) or property value node. * For QuantitativeValue and MonetaryAmount, the recommended type for values is 'Number'. * For PropertyValue, it can be 'Text', 'Number', 'Boolean', 'StructuredValue' or 'QualitativeValue'. * Use values from 0123456789 (Unicode 'DIGIT ZERO' (U+0030) to 'DIGIT NINE' (U+0039)) rather than superficially similar Unicode symbols. * Use '.' (Unicode 'FULL STOP' (U+002E)) rather than ',' to indicate a decimal point. Avoid using these symbols as a readability separator. [schema.org: https://schema.org/value]")
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    propertyID: Optional[Union[rt.IdRef, NonEmpty]] = Field(None, alias='schema:propertyID', description='Source definition: A commonly used identifier for the characteristic represented by the property, e.g. a manufacturer or a standard code for a property. propertyID can be (1) a prefixed string, mainly meant to be used with standards for product properties; (2) a site-specific, non-prefixed string (e.g. the primary key of the property or the vendor-specific ID of the property), or (3) a URL indicating the type of the property, either pointing to an external vocabulary, or a Web resource that describes the property (e.g. a glossary entry). Standards bodies should promote a standard prefix for the identifiers of properties from their standards. [schema.org: https://schema.org/propertyID]')

    @model_validator(mode='after')
    def _rule_R_CORE_06(self):
        """[violation] R-CORE-06: An identifier needs a value or a url."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:value')) or (rt.present(n, 'schema:url'))):
            rt.report('R-CORE-06', 'violation', 'R-CORE-06: An identifier needs a value or a url.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_10a(self):
        """[violation] R-CORE-10a: A URI- or CURIE-like value of schema:propertyID is written as {"@id": ...}, not as a string."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:propertyID'), lambda v1: (not (rt.is_literal(v1))) or (not (rt.matches(v1, '^[A-Za-z][A-Za-z0-9+.-]*:\\S+$'))))):
            rt.report('R-CORE-10a', 'violation', 'R-CORE-10a: A URI- or CURIE-like value of schema:propertyID is written as {"@id": ...}, not as a string.')
        return self

    @model_validator(mode='after')
    def _rule_recCOREIdentifierPropertyID(self):
        """[warning] schema:propertyID is recommended on cdif:Identifier in cdifCore: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:propertyID'))):
            rt.report('recCOREIdentifierPropertyID', 'warning', 'schema:propertyID is recommended on cdif:Identifier in cdifCore: a record without it gets a warning (D56).')
        return self


class CdifLabeledLink(rt.CdifNode):
    """Source definition: The most generic kind of creative work, including books, movies, photographs, software programs, etc. [schema.org: https://schema.org/CreativeWork]"""

    CLASS: ClassVar[str] = 'cdif:LabeledLink'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    url: AbsoluteUri = Field(alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    hadRole: Optional[Union[DcatRole, SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]] = Field(None, alias='dcat:hadRole', description='The function of an entity or agent with respect to another entity or resource (DCAT 3, https://www.w3.org/TR/vocab-dcat-3/#Property:relationship_hadRole).')
    relation: Optional[Union[rt.IdRef, AbsoluteUri]] = Field(None, alias='dcterms:relation', description='Source definition: A related resource. [DCMI Metadata Terms 2020-01-20: http://purl.org/dc/terms/relation]')


class CdifLinkEntryPoint(rt.CdifNode):
    """Use to document the URL that is the target for invoking an action, or that is the target object of a link relationship.
    
    A link target gives a schema:url, a schema:name, or both: a target known only by a description, such as a cited work with no web address, carries the name alone (mBB #205, rule R-CORE-16).
    
    Source definition: An entry point, within some Web-based protocol. [schema.org: https://schema.org/EntryPoint]
    """

    CLASS: ClassVar[str] = 'cdif:LinkEntryPoint'
    TYPE_VALUES: ClassVar[tuple] = ('schema:EntryPoint',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')

    @model_validator(mode='after')
    def _rule_R_CORE_16(self):
        """[violation] R-CORE-16: A link target needs a url or a name."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:url')) or (rt.present(n, 'schema:name'))):
            rt.report('R-CORE-16', 'violation', 'R-CORE-16: A link target needs a url or a name.')
        return self


class ProvActivity(rt.CdifNode):
    """Source definition: An activity is something that occurs over a period of time and acts upon or with entities; it may include consuming, processing, transforming, modifying, relocating, using, or generating entities. [PROV-O 2013: http://www.w3.org/ns/prov#Activity]"""

    CLASS: ClassVar[str] = 'prov:Activity'
    TYPE_VALUES: ClassVar[tuple] = ('prov:Activity',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    used: Optional[Annotated[List[Union[rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='prov:used', description='Source definition: (definition of the qualified class prov:Usage) Usage is the beginning of utilizing an entity by an activity. Before usage, the activity had not begun to utilize this entity and could not have been affected by the entity. [PROV-O 2013: http://www.w3.org/ns/prov#used]')

    @model_validator(mode='after')
    def _rule_recCOREActivityUsed(self):
        """[warning] prov:used is recommended on prov:Activity in cdifCore: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'prov:used'))):
            rt.report('recCOREActivityUsed', 'warning', 'prov:used is recommended on prov:Activity in cdifCore: a record without it gets a warning (D56).')
        return self


class SchemaAction(rt.CdifNode):
    """Source definition: An action performed by a direct agent and indirect participants upon a direct object. Optionally happens at a location with the help of an inanimate instrument. The execution of the action may produce a result. Specific action sub-type documentation specifies the exact expectation of each argument/role. See also blog post and Actions overview document. [schema.org: https://schema.org/Action]"""

    CLASS: ClassVar[str] = 'schema:Action'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Action',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaAssessAction(rt.CdifNode):
    """Source definition: The act of forming one's opinion, reaction or sentiment. [schema.org: https://schema.org/AssessAction]"""

    CLASS: ClassVar[str] = 'schema:AssessAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:AssessAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaConsumeAction(rt.CdifNode):
    """Source definition: The act of ingesting information/resources/food. [schema.org: https://schema.org/ConsumeAction]"""

    CLASS: ClassVar[str] = 'schema:ConsumeAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:ConsumeAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaContactPoint(rt.CdifNode):
    """Information about how to communicate with a person or organization. CDIF only includes e-mail in its schema.
    
    Source definition: A contact point&#x2014;for example, a Customer Complaints department. [schema.org: https://schema.org/ContactPoint]
    """

    CLASS: ClassVar[str] = 'schema:ContactPoint'
    TYPE_VALUES: ClassVar[tuple] = ('schema:ContactPoint',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    email: Optional[Email] = Field(None, alias='schema:email', description='Source definition: Email address. [schema.org: https://schema.org/email]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')

    @model_validator(mode='after')
    def _rule_R_CORE_13(self):
        """[violation] R-CORE-13: A contact point gives an email address or a contact web page, or both."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:email')) or (rt.present(n, 'schema:url'))):
            rt.report('R-CORE-13', 'violation', 'R-CORE-13: A contact point gives an email address or a contact web page, or both.')
        return self


class SchemaControlAction(rt.CdifNode):
    """Source definition: An agent controls a device or application. [schema.org: https://schema.org/ControlAction]"""

    CLASS: ClassVar[str] = 'schema:ControlAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:ControlAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaCreateAction(rt.CdifNode):
    """Source definition: The act of deliberately creating/producing/generating/building a result out of the agent. [schema.org: https://schema.org/CreateAction]"""

    CLASS: ClassVar[str] = 'schema:CreateAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreateAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaDataCatalog(rt.CdifNode):
    """An accessible collection of data. The data might be metadata (about other resources) or datasets.
    
    Source definition: A collection of datasets. [schema.org: https://schema.org/DataCatalog]
    """

    CLASS: ClassVar[str] = 'schema:DataCatalog'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DataCatalog',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')


class SchemaDataDownload(rt.CdifNode):
    """file-based access to a resource via URL; the DataDownload object provides a link to get the resource content, along with information about the serialization format and conventions used.
    
    Source definition: All or part of a Dataset in downloadable form. [schema.org: https://schema.org/DataDownload]
    """

    CLASS: ClassVar[str] = 'schema:DataDownload'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DataDownload',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    contentUrl: Optional[AbsoluteUri] = Field(None, alias='schema:contentUrl', description='Source definition: Actual bytes of the media object, for example the image file or video file. [schema.org: https://schema.org/contentUrl]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]\n\nProfile note (cdifCore): String to identify this download option in user interface')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]\n\nProfile note (cdifCore): string providing information to document this download option in user interface')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]\n\nProfile note (cdifCore): Identifier for format from a registry')
    checksum: Optional[SpdxChecksum] = Field(None, alias='spdx:checksum', description="Checksum string that is 'footprint' of the described file to enable testing for file modification. Algorithm used is specified by spdx:algorithm property.\n\nSource definition: The checksum property provides a mechanism that can be used to verify that the contents of a File or Package have not changed. [SPDX 2.3: http://spdx.org/rdf/terms#checksum]")
    conformsTo: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='dcterms:conformsTo', description="Identifiers for conformance classes/profiles that the metadata record follows. For CDIF Core this must include 'https://w3id.org/cdif/core/1.1'; a record that also conforms to a higher-level profile (e.g. Discovery) lists that profile's identifier as well.\n\nSource definition: An established standard to which the described resource conforms. [DCMI Metadata Terms 2020-01-20: http://purl.org/dc/terms/conformsTo]")
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    contentSize: Optional[NonEmpty] = Field(None, alias='schema:contentSize', description='Source definition: File size in (mega/kilo)bytes. [schema.org: https://schema.org/contentSize]')
    additionalType: Optional[Annotated[List[Union[SchemaDefinedTerm, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    width: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:width', description='Source definition: The width of the item. [schema.org: https://schema.org/width]')
    height: Optional[SchemaQuantitativeValue] = Field(None, alias='schema:height', description='Source definition: The height of the item. [schema.org: https://schema.org/height]')


class SchemaDataset(rt.CdifNode):
    """A collection of data described by a CDIF metadata record; the root class of the CDIF profiles (profileRoot, D12). CDIF adopts schema:Dataset; see the Source definition.
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'schema:Dataset'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    identifier: Union[CdifIdentifier, NonEmpty] = Field(alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    dateModified: Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime] = Field(alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, OdrlOffer, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    subjectOf: CdifCatalogRecord = Field(alias='schema:subjectOf', description='Source definition: A CreativeWork or Event about this Thing. [schema.org: https://schema.org/subjectOf]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    additionalType: Optional[Annotated[List[Union[SchemaDefinedTerm, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    sameAs: Optional[Annotated[List[Union[CdifIdentifier, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:sameAs', description="Source definition: URL of a reference Web page that unambiguously indicates the item's identity. E.g. the URL of the item's Wikipedia page, Wikidata entry, or official website. [schema.org: https://schema.org/sameAs]")
    version: Optional[Union[NonEmpty, Decimal]] = Field(None, alias='schema:version', description='Source definition: The version of the CreativeWork embodied by a specified resource. [schema.org: https://schema.org/version]')
    inLanguage: Optional[NonEmpty] = Field(None, alias='schema:inLanguage', description='Source definition: The language of the content or performance or used in an action. Please use one of the language codes from the IETF BCP 47 standard. See also availableLanguage. [schema.org: https://schema.org/inLanguage]')
    datePublished: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:datePublished', description='Source definition: Date of first publication or broadcast. For example the date a CreativeWork was broadcast or a Certification was issued. [schema.org: https://schema.org/datePublished]')
    relatedLink: Optional[Annotated[List[SchemaLinkRole], AfterValidator(rt.unique)]] = Field(None, alias='schema:relatedLink', description='Source definition: A link related to this web page, for example to other related web pages. [schema.org: https://schema.org/relatedLink]')
    publishingPrinciples: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:publishingPrinciples', description='Source definition: The publishingPrinciples property indicates (typically via URL) a document describing the editorial principles of an Organization (or individual, e.g. a Person writing a blog) that relate to their activities as a publisher, e.g. ethics or diversity policies. When applied to a CreativeWork (e.g. NewsArticle) the principles are those of the party primarily responsible for the creation of the CreativeWork. While such policies are most typically expressed in natural language, sometimes related information (e.g. indicating a funder) can be expressed using schema.org terminology. [schema.org: https://schema.org/publishingPrinciples]')
    keywords: Optional[Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:keywords', description='Source definition: Keywords or tags used to describe some item. Multiple textual entries in a keywords list are typically delimited by commas, or by repeating the property. [schema.org: https://schema.org/keywords]')
    creator: Optional[Union[Annotated[rt.ListOf[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.list_len(1, None))], Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], Field(min_length=1), AfterValidator(rt.unique)]]] = Field(None, alias='schema:creator', description='Source definition: The creator/author of this CreativeWork. This is the same as the Author property for CreativeWork. [schema.org: https://schema.org/creator]')
    contributor: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization, CdifContributor]], AfterValidator(rt.unique)]] = Field(None, alias='schema:contributor', description='Source definition: A secondary contributor to the CreativeWork or Event. [schema.org: https://schema.org/contributor]')
    publisher: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:publisher', description='Source definition: The publisher of the article in question. [schema.org: https://schema.org/publisher]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    funding: Optional[Annotated[List[SchemaMonetaryGrant], AfterValidator(rt.unique)]] = Field(None, alias='schema:funding', description='Source definition: A Grant that directly or indirectly provide funding or sponsorship for this item. See also ownershipFundingInfo. [schema.org: https://schema.org/funding]')
    wasGeneratedBy: Optional[Annotated[List[ProvActivity], AfterValidator(rt.unique)]] = Field(None, alias='prov:wasGeneratedBy', description='For Discovery profile provide brief information about instruments, software or experimental protocols used, using the value of prov:used either a string or object reference.\n\nSource definition: (definition of the qualified class prov:Generation) Generation is the completion of production of a new entity by an activity. This entity did not exist before generation and becomes available for usage after this generation. [PROV-O 2013: http://www.w3.org/ns/prov#wasGeneratedBy]')
    wasDerivedFrom: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='prov:wasDerivedFrom', description='Brief information about sources of data used in aggregate datasets. String bibliographic citations, URIs as object references, or LabeledLink, implemented as schema:CreativeWork, to provide a title, description and URL.\n\nSource definition: A derivation is a transformation of an entity into another, an update of an entity resulting in a new one, or the construction of a new entity based on a pre-existing entity. [PROV-O 2013: http://www.w3.org/ns/prov#wasDerivedFrom]')

    @model_validator(mode='after')
    def _rule_R_CORE_01(self):
        """[violation] R-CORE-01: A dataset needs a landing page (url) or at least one distribution."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:url')) or (rt.present(n, 'schema:distribution'))):
            rt.report('R-CORE-01', 'violation', 'R-CORE-01: A dataset needs a landing page (url) or at least one distribution.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_02(self):
        """[violation] R-CORE-02: A dataset needs a licence or conditions of access."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:license')) or (rt.present(n, 'schema:conditionsOfAccess'))):
            rt.report('R-CORE-02', 'violation', 'R-CORE-02: A dataset needs a licence or conditions of access.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_08(self):
        """[violation] R-CORE-08: The catalog record declares conformance to CDIF Core."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/core/2.0', 'cdif:core/2.0')))):
            rt.report('R-CORE-08', 'violation', 'R-CORE-08: The catalog record declares conformance to CDIF Core.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_09(self):
        """[violation] R-CORE-09: schema:subjectOf sits only on the documented resource, never on a catalog record."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:subjectOf'), lambda v1: (not (rt.some(rt.get(v1, 'schema:additionalType'), lambda v2: rt.has_value(v2, ('dcat:CatalogRecord', 'http://www.w3.org/ns/dcat#CatalogRecord'))))) or (bool(rt.get(v1, 'schema:about'))))):
            rt.report('R-CORE-09', 'violation', 'R-CORE-09: schema:subjectOf sits only on the documented resource, never on a catalog record.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_10c(self):
        """[violation] R-CORE-10c: A URI- or CURIE-like value of schema:additionalType is written as {"@id": ...}, not as a string."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:additionalType'), lambda v1: (not (rt.is_literal(v1))) or (not (rt.matches(v1, '^[A-Za-z][A-Za-z0-9+.-]*:\\S+$'))))):
            rt.report('R-CORE-10c', 'violation', 'R-CORE-10c: A URI- or CURIE-like value of schema:additionalType is written as {"@id": ...}, not as a string.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_14(self):
        """[violation] R-CORE-14: A bundle distribution without schema:contentUrl needs a dataset landing page (schema:url)."""
        n = rt.raw(self)
        if not ((not (not rt.get(n, 'schema:url'))) or (rt.every(rt.get(n, 'schema:distribution'), lambda v1: (not (rt.type_contains(v1, ('schema:Collection',)))) or (bool(rt.get(v1, 'schema:contentUrl')))))):
            rt.report('R-CORE-14', 'violation', 'R-CORE-14: A bundle distribution without schema:contentUrl needs a dataset landing page (schema:url).')
        return self

    @model_validator(mode='after')
    def _rule_recCOREDatasetDescription(self):
        """[warning] schema:description is recommended on schema:Dataset in cdifCore: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:description'))):
            rt.report('recCOREDatasetDescription', 'warning', 'schema:description is recommended on schema:Dataset in cdifCore: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_recCOREDatasetKeywords(self):
        """[warning] schema:keywords is recommended on schema:Dataset in cdifCore: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:keywords'))):
            rt.report('recCOREDatasetKeywords', 'warning', 'schema:keywords is recommended on schema:Dataset in cdifCore: a record without it gets a warning (D56).')
        return self

    @model_validator(mode='after')
    def _rule_recCOREDatasetCreator(self):
        """[warning] schema:creator is recommended on schema:Dataset in cdifCore: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:creator'))):
            rt.report('recCOREDatasetCreator', 'warning', 'schema:creator is recommended on schema:Dataset in cdifCore: a record without it gets a warning (D56).')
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
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    termCode: Optional[NonEmpty] = Field(None, alias='schema:termCode', description='Source definition: A code that identifies this DefinedTerm within a DefinedTermSet. [schema.org: https://schema.org/termCode]')
    inDefinedTermSet: Optional[Union[rt.IdRef, NonEmpty]] = Field(None, alias='schema:inDefinedTermSet', description='Source definition: A DefinedTermSet that contains this term. [schema.org: https://schema.org/inDefinedTermSet]')
    about: Optional[Union[rt.IdRef, NonEmpty]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')

    @model_validator(mode='after')
    def _rule_R_CORE_05(self):
        """[violation] R-CORE-05: A defined term needs a name, an identifier or a term code."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:name')) or (rt.present(n, 'schema:identifier')) or (rt.present(n, 'schema:termCode'))):
            rt.report('R-CORE-05', 'violation', 'R-CORE-05: A defined term needs a name, an identifier or a term code.')
        return self


class SchemaDeleteAction(rt.CdifNode):
    """Source definition: The act of editing a recipient by removing one of its objects. [schema.org: https://schema.org/DeleteAction]"""

    CLASS: ClassVar[str] = 'schema:DeleteAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DeleteAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaFindAction(rt.CdifNode):
    """Source definition: The act of finding an object. Related actions: * SearchAction: FindAction is generally lead by a SearchAction, but not necessarily. [schema.org: https://schema.org/FindAction]"""

    CLASS: ClassVar[str] = 'schema:FindAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:FindAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaInteractAction(rt.CdifNode):
    """Source definition: The act of interacting with another person or organization. [schema.org: https://schema.org/InteractAction]"""

    CLASS: ClassVar[str] = 'schema:InteractAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:InteractAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaLinkRole(rt.CdifNode):
    """This is the type used for links that have an associated semantic conveyed by the linkRelationship.
    
    Source definition: A Role that represents a Web link, e.g. as expressed via the 'url' property. Its linkRelationship property can indicate URL-based and plain textual link types, e.g. those in IANA link registry or others such as 'amphtml'. This structure provides a placeholder where details from HTML's link element can be represented outside of HTML, e.g. in JSON-LD feeds. [schema.org: https://schema.org/LinkRole]
    """

    CLASS: ClassVar[str] = 'schema:LinkRole'
    TYPE_VALUES: ClassVar[tuple] = ('schema:LinkRole',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    linkRelationship: Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty] = Field(alias='schema:linkRelationship', description='Source definition: Indicates the relationship type of a Web link. [schema.org: https://schema.org/linkRelationship]')
    target: CdifLinkEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')


class SchemaMonetaryGrant(rt.CdifNode):
    """Source definition: A monetary grant. [schema.org: https://schema.org/MonetaryGrant]"""

    CLASS: ClassVar[str] = 'schema:MonetaryGrant'
    TYPE_VALUES: ClassVar[tuple] = ('schema:MonetaryGrant',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    funder: Optional[Union[SchemaPerson, rt.IdRef, SchemaOrganization]] = Field(None, alias='schema:funder', description='Source definition: A person or organization that supports (sponsors) something through some kind of financial contribution. [schema.org: https://schema.org/funder]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')

    @model_validator(mode='after')
    def _rule_R_CORE_07(self):
        """[violation] R-CORE-07: A grant needs a funder, an identifier or a name."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:funder')) or (rt.present(n, 'schema:identifier')) or (rt.present(n, 'schema:name'))):
            rt.report('R-CORE-07', 'violation', 'R-CORE-07: A grant needs a funder, an identifier or a name.')
        return self


class SchemaMoveAction(rt.CdifNode):
    """Source definition: The act of an agent relocating to a place. Related actions: * TransferAction: Unlike TransferAction, the subject of the move is a living Person or Organization rather than an inanimate object. [schema.org: https://schema.org/MoveAction]"""

    CLASS: ClassVar[str] = 'schema:MoveAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:MoveAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaOrganization(rt.CdifNode):
    """Source definition: An organization such as a school, NGO, corporation, club, etc. [schema.org: https://schema.org/Organization]"""

    CLASS: ClassVar[str] = 'schema:Organization'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Organization',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    additionalType: Optional[Annotated[List[Union[SchemaDefinedTerm, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:additionalType', description='Source definition: An additional type for the item, typically used for adding more specific types from external vocabularies in microdata syntax. This is a relationship between something and a class that the thing is in. Typically the value is a URI-identified RDF class, and in this case corresponds to the use of rdf:type in RDF. Text values can be used sparingly, for cases where useful information can be added without their being an appropriate schema to reference. In the case of text values, the class label should follow the schema.org <a href="https://schema.org/docs/styleguide.html">style guide</a>. [schema.org: https://schema.org/additionalType]')
    alternateName: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:alternateName', description='Source definition: An alias for the item. [schema.org: https://schema.org/alternateName]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    sameAs: Optional[Annotated[List[Union[rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:sameAs', description="Source definition: URL of a reference Web page that unambiguously indicates the item's identity. E.g. the URL of the item's Wikipedia page, Wikidata entry, or official website. [schema.org: https://schema.org/sameAs]")

    @model_validator(mode='after')
    def _rule_R_CORE_04(self):
        """[violation] R-CORE-04: An organization needs a name or an identifier."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:name')) or (rt.present(n, 'schema:identifier'))):
            rt.report('R-CORE-04', 'violation', 'R-CORE-04: An organization needs a name or an identifier.')
        return self

    @model_validator(mode='after')
    def _rule_R_CORE_10d(self):
        """[violation] R-CORE-10d: A URI- or CURIE-like value of schema:additionalType is written as {"@id": ...}, not as a string."""
        n = rt.raw(self)
        if not (rt.every(rt.get(n, 'schema:additionalType'), lambda v1: (not (rt.is_literal(v1))) or (not (rt.matches(v1, '^[A-Za-z][A-Za-z0-9+.-]*:\\S+$'))))):
            rt.report('R-CORE-10d', 'violation', 'R-CORE-10d: A URI- or CURIE-like value of schema:additionalType is written as {"@id": ...}, not as a string.')
        return self


class SchemaPerson(rt.CdifNode):
    """Object representing a person.
    
    Source definition: A person (alive, dead, undead, or fictional). [schema.org: https://schema.org/Person]
    """

    CLASS: ClassVar[str] = 'schema:Person'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Person',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    alternateName: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:alternateName', description='Source definition: An alias for the item. [schema.org: https://schema.org/alternateName]')
    affiliation: Optional[Annotated[List[SchemaOrganization], AfterValidator(rt.unique)]] = Field(None, alias='schema:affiliation', description='Source definition: An organization that this person is affiliated with. For example, a school/university, a club, or a team. [schema.org: https://schema.org/affiliation]')
    contactPoint: Optional[SchemaContactPoint] = Field(None, alias='schema:contactPoint', description='Source definition: A contact point for a person or organization. [schema.org: https://schema.org/contactPoint]')
    sameAs: Optional[Annotated[List[Union[rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:sameAs', description="Source definition: URL of a reference Web page that unambiguously indicates the item's identity. E.g. the URL of the item's Wikipedia page, Wikidata entry, or official website. [schema.org: https://schema.org/sameAs]")

    @model_validator(mode='after')
    def _rule_R_CORE_03(self):
        """[violation] R-CORE-03: A person needs a name or an identifier."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:name')) or (rt.present(n, 'schema:identifier'))):
            rt.report('R-CORE-03', 'violation', 'R-CORE-03: A person needs a name or an identifier.')
        return self

    @model_validator(mode='after')
    def _rule_recCOREPersonContactPoint(self):
        """[warning] schema:contactPoint is recommended on schema:Person in cdifCore: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:contactPoint'))):
            rt.report('recCOREPersonContactPoint', 'warning', 'schema:contactPoint is recommended on schema:Person in cdifCore: a record without it gets a warning (D56).')
        return self


class SchemaPlayAction(rt.CdifNode):
    """Source definition: The act of playing/exercising/training/performing for enjoyment, leisure, recreation, competition or exercise. Related actions: * ListenAction: Unlike ListenAction (which is under ConsumeAction), PlayAction refers to performing for an audience or at an event, rather than consuming music. * WatchAction: Unlike WatchAction (which is under ConsumeAction), PlayAction refers to showing/displaying for an audience or at an event, rather than consuming visual content. [schema.org: https://schema.org/PlayAction]"""

    CLASS: ClassVar[str] = 'schema:PlayAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PlayAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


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


class SchemaSearchAction(rt.CdifNode):
    """Source definition: The act of searching for an object. Related actions: * FindAction: SearchAction generally leads to a FindAction, but not necessarily. [schema.org: https://schema.org/SearchAction]"""

    CLASS: ClassVar[str] = 'schema:SearchAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:SearchAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaTransferAction(rt.CdifNode):
    """Source definition: The act of transferring/moving (abstract or concrete) animate or inanimate objects from one place to another. [schema.org: https://schema.org/TransferAction]"""

    CLASS: ClassVar[str] = 'schema:TransferAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:TransferAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaUpdateAction(rt.CdifNode):
    """Source definition: The act of managing by changing/editing the state of the object. [schema.org: https://schema.org/UpdateAction]"""

    CLASS: ClassVar[str] = 'schema:UpdateAction'
    TYPE_VALUES: ClassVar[tuple] = ('schema:UpdateAction',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    target: CdifActionEntryPoint = Field(alias='schema:target', description='Source definition: Indicates a target EntryPoint, or url, for an Action. [schema.org: https://schema.org/target]')
    result: Optional[SchemaDataDownload] = Field(None, alias='schema:result', description='Source definition: The result produced in the action. E.g. John wrote *a book*. [schema.org: https://schema.org/result]')
    object: Optional[SchemaThing] = Field(None, alias='schema:object', description="Source definition: The object upon which the action is carried out, whose state is kept intact or changed. Also known as the semantic roles patient, affected or undergoer (which change their state) or theme (which doesn't). E.g. John read *a book*. [schema.org: https://schema.org/object]")
    query_input: Optional[Annotated[List[SchemaPropertyValueSpecification], AfterValidator(rt.unique)]] = Field(None, alias='schema:query-input', description='set of explanations of the parameters in the URL template for the target EntryPoint.')


class SchemaWebAPI(rt.CdifNode):
    """Provides information to request data through a web accessible service endpoint. This implementation uses the schema.org Action to document url or url template and parameters. At this point, schema is set up for one action-- an HTTP Get that requests data. The url template parameters (in curly brackets '{}') specify query parameters to filter the source data, request particular output formats or other options offered by the interface.
    
    Source definition: An application programming interface accessible over Web/Internet technologies. [schema.org: https://schema.org/WebAPI]
    """

    CLASS: ClassVar[str] = 'schema:WebAPI'
    TYPE_VALUES: ClassVar[tuple] = ('schema:WebAPI',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    serviceType: Annotated[List[Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='schema:serviceType', description="Source definition: The type of service being offered, e.g. veterans' benefits, emergency relief, etc. [schema.org: https://schema.org/serviceType]")
    termsOfService: Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='schema:termsOfService', description='Source definition: Human-readable terms of service documentation. [schema.org: https://schema.org/termsOfService]')
    documentation: Optional[Union[CdifLabeledLink, rt.IdRef, NonEmpty]] = Field(None, alias='schema:documentation', description='Source definition: Further documentation describing the Web API in more detail. [schema.org: https://schema.org/documentation]')
    potentialAction: Annotated[List[Union[SchemaAction, SchemaAssessAction, SchemaConsumeAction, SchemaControlAction, SchemaCreateAction, SchemaDeleteAction, SchemaFindAction, SchemaInteractAction, SchemaMoveAction, SchemaPlayAction, SchemaSearchAction, SchemaTransferAction, SchemaUpdateAction]], Field(min_length=1), AfterValidator(rt.unique)] = Field(alias='schema:potentialAction', description="Source definition: Indicates a potential Action, which describes an idealized action in which this thing would play an 'object' role. [schema.org: https://schema.org/potentialAction]")


class SpdxChecksum(rt.CdifNode):
    """Source definition: A Checksum is value that allows the contents of a file to be authenticated. Even small changes to the content of the file will change its checksum. This class allows the results of a variety of checksum and cryptographic message digest algorithms to be represented. [SPDX 2.3: http://spdx.org/rdf/terms#Checksum]"""

    CLASS: ClassVar[str] = 'spdx:Checksum'
    TYPE_VALUES: ClassVar[tuple] = ('spdx:Checksum',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    algorithm: Union[SchemaDefinedTerm, SkosConcept, rt.IdRef, NonEmpty] = Field(alias='spdx:algorithm', description='Name or identifier for the algorithm used to calculate the checksum.\n\nSource definition: Identifies the algorithm used to produce the subject Checksum. Currently, SHA-1 is the only supported algorithm. It is anticipated that other algorithms will be supported at a later time. [SPDX 2.3: http://spdx.org/rdf/terms#algorithm]')
    checksumValue: HexBinary = Field(alias='spdx:checksumValue', description='the checksum string.\n\nSource definition: The checksumValue property provides a lower case hexidecimal encoded digest value produced using a specific algorithm. [SPDX 2.3: http://spdx.org/rdf/terms#checksumValue]')


class DcatRole(rt.CdifNode):
    """dcat:Role: not selected by cdifCore. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'dcat:Role'
    TYPE_VALUES: ClassVar[tuple] = ('dcat:Role',)
    IDENTITY: ClassVar[str] = 'optional'


class OdrlOffer(rt.CdifNode):
    """odrl:Offer: not selected by cdifCore. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'odrl:Offer'
    TYPE_VALUES: ClassVar[tuple] = ('odrl:Offer',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaQuantitativeValue(rt.CdifNode):
    """schema:QuantitativeValue: not selected by cdifCore. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:QuantitativeValue'
    TYPE_VALUES: ClassVar[tuple] = ('schema:QuantitativeValue',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaThing(rt.CdifNode):
    """schema:Thing: not selected by cdifCore. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:Thing'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Thing',)
    IDENTITY: ClassVar[str] = 'optional'


class SkosConcept(rt.CdifNode):
    """skos:Concept: not selected by cdifCore. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'skos:Concept'
    TYPE_VALUES: ClassVar[tuple] = ('skos:Concept',)
    IDENTITY: ClassVar[str] = 'required'


_MODELS = [CdifActionEntryPoint, CdifCatalogRecord, CdifContributor, CdifIdentifier, CdifLabeledLink, CdifLinkEntryPoint, ProvActivity, SchemaAction, SchemaAssessAction, SchemaConsumeAction, SchemaContactPoint, SchemaControlAction, SchemaCreateAction, SchemaDataCatalog, SchemaDataDownload, SchemaDataset, SchemaDefinedTerm, SchemaDeleteAction, SchemaFindAction, SchemaInteractAction, SchemaLinkRole, SchemaMonetaryGrant, SchemaMoveAction, SchemaOrganization, SchemaPerson, SchemaPlayAction, SchemaPropertyValueSpecification, SchemaSearchAction, SchemaTransferAction, SchemaUpdateAction, SchemaWebAPI, SpdxChecksum, DcatRole, OdrlOffer, SchemaQuantitativeValue, SchemaThing, SkosConcept]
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
