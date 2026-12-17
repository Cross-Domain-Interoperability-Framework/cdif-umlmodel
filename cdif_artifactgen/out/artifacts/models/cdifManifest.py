"""CDIF profile cdifManifest (https://w3id.org/cdif/manifest/2.0): Pydantic models generated from the resolved workbook model; do not edit.

Open (D82 (3)): properties the profile does not select are kept as extra fields. The profile stands alone (D93);
a record of a composite profile (D92) is validated with the module of each member
(Pydantic entry modules are not generated in this prototype).

Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).
Rules not evaluated on the JSON document (graph only, or needing the entry point):
  R-MF-07 on schema:CreativeWork: inverse path or this (graph only)
  R-MF-08 on schema:ImageObject: inverse path or this (graph only)
  R-MF-09 on schema:VideoObject: inverse path or this (graph only)
  R-MF-10 on schema:AudioObject: inverse path or this (graph only)
  R-MF-11 on schema:DigitalDocument: inverse path or this (graph only)
  R-MF-12 on schema:SoftwareSourceCode: inverse path or this (graph only)
  R-MF-13 on schema:Map: inverse path or this (graph only)
  R-MF-14 on cdif:DatasetPart: inverse path or this (graph only)
  R-MF-15 on cdif:DatasetPart: scope (D90): narrows the SHACL targets of the class; nothing to check on the JSON node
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
COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)

AbsoluteUri = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^[a-zA-Z][a-zA-Z0-9+.-]*:[^\\s]*$'), AfterValidator(rt.base_pattern('^\\S*$'))]
Decimal = Union[StrictInt, StrictFloat]
HexBinary = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^([0-9A-Fa-f]{2})*$')]
NonEmpty = Annotated[StrictStr, StringConstraints(min_length=1)]
XsdDate = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdDateTime = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\\.[0-9]+)?|24:00:00(\\.0+)?)(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYear = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]
XsdGYearMonth = Annotated[StrictStr, StringConstraints(min_length=1, pattern='^-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?$')]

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
    def _rule_R_MF_03(self):
        """[violation] R-MF-03: A tabular text archive part is either delimited or fixed width, as R-DD-14."""
        n = rt.raw(self)
        if not (((rt.some(rt.get(n, 'cdif:isDelimited'), lambda v1: rt.has_value(v1, (True,)))) and (not (rt.some(rt.get(n, 'cdif:isFixedWidth'), lambda v2: rt.has_value(v2, (True,)))))) or ((rt.some(rt.get(n, 'cdif:isFixedWidth'), lambda v3: rt.has_value(v3, (True,)))) and (not (rt.some(rt.get(n, 'cdif:isDelimited'), lambda v4: rt.has_value(v4, (True,))))))):
            rt.report('R-MF-03', 'violation', 'R-MF-03: A tabular text archive part is either delimited or fixed width, as R-DD-14.')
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


class CdifDatasetPart(rt.CdifNode):
    """A dataset that is one part of a package (schema:hasPart of a Manifest dataset), independently retrievable at its
    own address. It is typed schema:Dataset and needs an @id, a name, an identifier, a licence or conditions of
    access (R-MF-05), and a distribution or a landing page url (R-MF-04, R-MF-06). Unlike the dataset a CDIF document
    describes, it carries no catalog record (schema:subjectOf). The description of a part inside another
    dataset may be lighter: the package's own description and catalog record supply the context. A part
    may have parts of its own (schema:hasPart, at any depth; it is then also typed schema:Collection). A part
    described in a document of its own is given as a reference (@id only). As in CDIF 2.0 (D87 group N item 7).
    
    Source definition: A body of structured information describing some topic(s) of interest. [schema.org: https://schema.org/Dataset]
    """

    CLASS: ClassVar[str] = 'cdif:DatasetPart'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Dataset',)
    IDENTITY: ClassVar[str] = 'required'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')
    name: NonEmpty = Field(alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    identifier: Union[CdifIdentifier, NonEmpty] = Field(alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')

    @model_validator(mode='after')
    def _rule_R_MF_04(self):
        """[violation] R-MF-04: A dataset part needs a landing page (url) or at least one distribution."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:url')) or (rt.present(n, 'schema:distribution'))):
            rt.report('R-MF-04', 'violation', 'R-MF-04: A dataset part needs a landing page (url) or at least one distribution.')
        return self

    @model_validator(mode='after')
    def _rule_R_MF_05(self):
        """[violation] R-MF-05: A dataset part needs a licence or conditions of access."""
        n = rt.raw(self)
        if not ((rt.present(n, 'schema:license')) or (rt.present(n, 'schema:conditionsOfAccess'))):
            rt.report('R-MF-05', 'violation', 'R-MF-05: A dataset part needs a licence or conditions of access.')
        return self

    @model_validator(mode='after')
    def _rule_R_MF_06(self):
        """[violation] R-MF-06: A bundle distribution without schema:contentUrl needs a landing page (schema:url)."""
        n = rt.raw(self)
        if not ((not (not rt.get(n, 'schema:url'))) or (rt.every(rt.get(n, 'schema:distribution'), lambda v1: (not (rt.type_contains(v1, ('schema:Collection',)))) or (bool(rt.get(v1, 'schema:contentUrl')))))):
            rt.report('R-MF-06', 'violation', 'R-MF-06: A bundle distribution without schema:contentUrl needs a landing page (schema:url).')
        return self

    @model_validator(mode='after')
    def _rule_R_MF_17(self):
        """[violation] R-MF-17: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-17', 'violation', 'R-MF-17: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self


class SchemaAudioObject(rt.CdifNode):
    """Source definition: An audio file. [schema.org: https://schema.org/AudioObject]"""

    CLASS: ClassVar[str] = 'schema:AudioObject'
    TYPE_VALUES: ClassVar[tuple] = ('schema:AudioObject',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_21(self):
        """[violation] R-MF-21: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-21', 'violation', 'R-MF-21: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self


class SchemaCreativeWork(rt.CdifNode):
    """Source definition: The most generic kind of creative work, including books, movies, photographs, software programs, etc. [schema.org: https://schema.org/CreativeWork]"""

    CLASS: ClassVar[str] = 'schema:CreativeWork'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_18(self):
        """[violation] R-MF-18: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-18', 'violation', 'R-MF-18: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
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

    @model_validator(mode='before')
    @classmethod
    def _cotype_CdiTabularTextDataSet(cls, d):
        """Co-type cdi:TabularTextDataSet (D18, D58): a node also typed so satisfies its model."""
        if isinstance(d, dict) and rt.type_contains(d, ('cdi:TabularTextDataSet',)):
            CdiTabularTextDataSet.model_validate(d)
        return d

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
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description="Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]\n\nProfile note (cdifManifest): A bundle distribution is marked positively, by including schema:Collection in its @type alongside schema:DataDownload. When that marker is present the distribution MUST carry schema:hasPart enumerating the member files, each a schema:MediaObject. The archive's media type goes in schema:encodingFormat and is not the trigger — an earlier version keyed off application/zip, which meant the rule silently failed to apply to tar, 7z, or any other bundle format.")
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    contentUrl: Optional[AbsoluteUri] = Field(None, alias='schema:contentUrl', description='Source definition: Actual bytes of the media object, for example the image file or video file. [schema.org: https://schema.org/contentUrl]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_ruleMFConformance(self):
        """[violation] A record of cdifManifest declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5))."""
        n = rt.raw(self)
        if not (rt.some([x for v1 in rt.get(n, 'schema:subjectOf') for x in rt.get(v1, 'dcterms:conformsTo')], lambda v2: rt.has_value(v2, ('https://w3id.org/cdif/manifest/2.0', 'cdif:manifest/2.0')))):
            rt.report('ruleMFConformance', 'violation', 'A record of cdifManifest declares conformance to it: its catalog record (schema:subjectOf) has dcterms:conformsTo its conformance IRI (D78 (5)).')
        return self

    @model_validator(mode='after')
    def _rule_R_MF_16(self):
        """[violation] R-MF-16: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-16', 'violation', 'R-MF-16: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self

    @model_validator(mode='after')
    def _rule_recMFDatasetDistribution(self):
        """[warning] schema:distribution is recommended on schema:Dataset in cdifManifest: a record without it gets a warning (D56)."""
        n = rt.raw(self)
        if not (bool(rt.get(n, 'schema:distribution'))):
            rt.report('recMFDatasetDistribution', 'warning', 'schema:distribution is recommended on schema:Dataset in cdifManifest: a record without it gets a warning (D56).')
        return self


class SchemaDigitalDocument(rt.CdifNode):
    """Source definition: An electronic file or document. [schema.org: https://schema.org/DigitalDocument]"""

    CLASS: ClassVar[str] = 'schema:DigitalDocument'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DigitalDocument',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_22(self):
        """[violation] R-MF-22: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-22', 'violation', 'R-MF-22: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self


class SchemaImageObject(rt.CdifNode):
    """Source definition: An image file. [schema.org: https://schema.org/ImageObject]"""

    CLASS: ClassVar[str] = 'schema:ImageObject'
    TYPE_VALUES: ClassVar[tuple] = ('schema:ImageObject',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_19(self):
        """[violation] R-MF-19: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-19', 'violation', 'R-MF-19: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self


class SchemaMap(rt.CdifNode):
    """Source definition: A map. [schema.org: https://schema.org/Map]"""

    CLASS: ClassVar[str] = 'schema:Map'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Map',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_24(self):
        """[violation] R-MF-24: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-24', 'violation', 'R-MF-24: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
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

    @model_validator(mode='before')
    @classmethod
    def _cotype_CdiTabularTextDataSet(cls, d):
        """Co-type cdi:TabularTextDataSet (D18, D58): a node also typed so satisfies its model."""
        if isinstance(d, dict) and rt.type_contains(d, ('cdi:TabularTextDataSet',)):
            CdiTabularTextDataSet.model_validate(d)
        return d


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


class SchemaSoftwareSourceCode(rt.CdifNode):
    """Source definition: Computer programming source code. Example: Full (compile ready) solutions, code snippet samples, scripts, templates. [schema.org: https://schema.org/SoftwareSourceCode]"""

    CLASS: ClassVar[str] = 'schema:SoftwareSourceCode'
    TYPE_VALUES: ClassVar[tuple] = ('schema:SoftwareSourceCode',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_23(self):
        """[violation] R-MF-23: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-23', 'violation', 'R-MF-23: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self


class SchemaVideoObject(rt.CdifNode):
    """Source definition: A video file. [schema.org: https://schema.org/VideoObject]"""

    CLASS: ClassVar[str] = 'schema:VideoObject'
    TYPE_VALUES: ClassVar[tuple] = ('schema:VideoObject',)
    IDENTITY: ClassVar[str] = 'optional'
    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')
    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')
    hasPart: Optional[Annotated[List[Union[CdifDatasetPart, rt.IdRef, SchemaCreativeWork, SchemaImageObject, SchemaVideoObject, SchemaAudioObject, SchemaDigitalDocument, SchemaSoftwareSourceCode, SchemaMap]], AfterValidator(rt.unique)]] = Field(None, alias='schema:hasPart', description='Source definition: Indicates an item or CreativeWork that is part of this item, or CreativeWork (in some sense). [schema.org: https://schema.org/hasPart]')
    name: Optional[NonEmpty] = Field(None, alias='schema:name', description='Source definition: The name of the item. [schema.org: https://schema.org/name]')
    description: Optional[NonEmpty] = Field(None, alias='schema:description', description='Source definition: A description of the item. [schema.org: https://schema.org/description]')
    url: Optional[AbsoluteUri] = Field(None, alias='schema:url', description='Source definition: URL of the item. [schema.org: https://schema.org/url]')
    identifier: Optional[Union[CdifIdentifier, NonEmpty]] = Field(None, alias='schema:identifier', description='Source definition: The identifier property represents any kind of identifier for any kind of Thing, such as ISBNs, GTIN codes, UUIDs etc. Schema.org provides dedicated properties for representing many of these, either as textual strings or as URL (URI) links. See background notes for more details. [schema.org: https://schema.org/identifier]')
    license: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:license', description='Source definition: A license document that applies to this content, typically indicated by URL. [schema.org: https://schema.org/license]')
    conditionsOfAccess: Optional[Annotated[List[Union[CdifLabeledLink, rt.IdRef, NonEmpty]], AfterValidator(rt.unique)]] = Field(None, alias='schema:conditionsOfAccess', description='Source definition: Conditions that affect the availability of, or method(s) of access to, an item. Typically used for real world items such as an ArchiveComponent held by an ArchiveOrganization. This property is not suitable for use as a general Web access control mechanism. It is expressed only in natural language. For example "Available by appointment from the Reading Room" or "Accessible only from logged-in accounts ". [schema.org: https://schema.org/conditionsOfAccess]')
    about: Optional[Annotated[List[rt.IdRef], AfterValidator(rt.unique)]] = Field(None, alias='schema:about', description='Source definition: The subject matter of an object. [schema.org: https://schema.org/about]')
    provider: Optional[Annotated[List[Union[SchemaPerson, rt.IdRef, SchemaOrganization]], AfterValidator(rt.unique)]] = Field(None, alias='schema:provider', description='Source definition: The service provider, service operator, or service performer; the goods producer. Another party (a seller) may offer those services or goods on behalf of the provider. A provider may also serve as the seller. [schema.org: https://schema.org/provider]')
    dateModified: Optional[Union[XsdGYear, XsdGYearMonth, XsdDate, XsdDateTime]] = Field(None, alias='schema:dateModified', description="Source definition: The date on which the CreativeWork was most recently modified or when the item's entry was modified within a DataFeed. [schema.org: https://schema.org/dateModified]")
    distribution: Optional[Annotated[List[Union[SchemaDataDownload, SchemaWebAPI]], AfterValidator(rt.unique)]] = Field(None, alias='schema:distribution', description='Source definition: A downloadable form of this dataset, at a specific location, in a specific format. This property can be repeated if different variations are available. There is no expectation that different downloadable distributions must contain exactly equivalent information (see also DCAT on this point). Different distributions might include or exclude different subsets of the entire dataset, for example. [schema.org: https://schema.org/distribution]')
    encodingFormat: Optional[Annotated[List[NonEmpty], AfterValidator(rt.unique)]] = Field(None, alias='schema:encodingFormat', description='Source definition: Media type typically expressed using a MIME format (see IANA site and MDN reference), e.g. application/zip for a SoftwareApplication binary, audio/mpeg for .mp3 etc. In cases where a CreativeWork has several media type representations, encoding can be used to indicate each MediaObject alongside particular encodingFormat information. Unregistered or niche encoding and file formats can be indicated instead via the most appropriate URL, e.g. defining Web page or a Wikipedia/Wikidata entry. [schema.org: https://schema.org/encodingFormat]')

    @model_validator(mode='after')
    def _rule_R_MF_20(self):
        """[violation] R-MF-20: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0."""
        n = rt.raw(self)
        if not ((not (bool(rt.get(n, 'schema:hasPart')))) or (rt.type_contains(n, ('schema:Collection',)))):
            rt.report('R-MF-20', 'violation', 'R-MF-20: A dataset or part with parts of its own is also typed schema:Collection, as in 2.0.')
        return self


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


class CdifIdentifier(rt.CdifNode):
    """cdif:Identifier: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:Identifier'
    TYPE_VALUES: ClassVar[tuple] = ('schema:PropertyValue',)
    IDENTITY: ClassVar[str] = 'optional'


class CdifLabeledLink(rt.CdifNode):
    """cdif:LabeledLink: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'cdif:LabeledLink'
    TYPE_VALUES: ClassVar[tuple] = ('schema:CreativeWork',)
    IDENTITY: ClassVar[str] = 'optional'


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


class SchemaDefinedTerm(rt.CdifNode):
    """schema:DefinedTerm: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:DefinedTerm'
    TYPE_VALUES: ClassVar[tuple] = ('schema:DefinedTerm',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaOrganization(rt.CdifNode):
    """schema:Organization: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:Organization'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Organization',)
    IDENTITY: ClassVar[str] = 'optional'


class SchemaPerson(rt.CdifNode):
    """schema:Person: not selected by cdifManifest. Only its Type values and identity are checked here (A3)."""

    CLASS: ClassVar[str] = 'schema:Person'
    TYPE_VALUES: ClassVar[tuple] = ('schema:Person',)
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


_MODELS = [CdiTabularTextDataSet, CdifDatasetPart, SchemaAudioObject, SchemaCreativeWork, SchemaDataDownload, SchemaDataset, SchemaDigitalDocument, SchemaImageObject, SchemaMap, SchemaMediaObject, SchemaQuantitativeValue, SchemaSoftwareSourceCode, SchemaVideoObject, SpdxChecksum, CdifCatalogRecord, CdifIdentifier, CdifLabeledLink, CdifLocatorMapping, CdifPhysicalMapping, CdifTextMapping, SchemaDefinedTerm, SchemaOrganization, SchemaPerson, SchemaWebAPI, SkosConcept]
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
