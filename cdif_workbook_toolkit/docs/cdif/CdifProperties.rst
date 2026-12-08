CdifProperties
==============

Properties
----------

definition
~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:RepresentedVariable); review

Natural-language meaning of the variable. Mutually exclusive with ``cdif:externalDefinition``.

hasDataStructureComponent
~~~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:DataStructure); review

The components that make up the data structure. The valid component subtypes depend on the concrete DataStructure subtype — see each subtype below.

hasForeignKey
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:DataStructure); review

Variables whose values identify records in a different dataset.

hasIntendedDataType
~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:RepresentedVariable); review

Intended physical datatype for variable values.

hasPrimaryKey
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:DataStructure); review

Variables in the structure that uniquely identify a record.

name
~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:MeasureComponent); review

Human-understandable name for the component. ISO/IEC 11179-5 naming principles may be followed.

qualifies
~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:AttributeComponent); review

Other components that this attribute qualifies.

semantic
~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:AttributeComponent); review

Qualifies the purpose or use of the component via an external controlled vocabulary.

simpleUnitOfMeasure
~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:RepresentedVariable); review

Unit expressed as a simple string when no controlled-vocabulary entry is available or needed.

takesSentinelValuesFrom
~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:RepresentedVariable); review

Sentinel (missing / not-applicable) values for this variable.

takesSubstantiveValuesFrom
~~~~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:RepresentedVariable); review

The set of valid, meaningful values for this variable.

unitOfMeasureKind
~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the IG (cdi:RepresentedVariable); review

Kind of unit (e.g., "temperature", "salinity"), allowing translation between equivalent units.

appliesTo
~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:Statistics); review

CDIF addition (not in canonical DDI-CDI): the InstanceVariable(s) this Statistics bundle summarizes — the per-bundle "what these numbers describe" link. When a Statistics node sits inside a StatisticsCollection that indexes more than one variable, cdif:appliesTo disambiguates which variable each bundle describes. Value is an object reference to an InstanceVariable.

classificationLevel
~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

Indicates the type of relationship, nominal, ordinal, interval, ratio, or continuous. Use where appropriate for the representation type. type: Enumeration {Continuous, Interval, Nominal, Ordinal, Ratio}

decimalPositions
~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

number of decimal positions in a decimal number value. type: integer

defaultDecimalSeparator
~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:TextMapping); review

Decimal separator used when not otherwise specified (TextMapping.defaultDecimalSeparator). type: string

defaultDigitGroupSeparator
~~~~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:TextMapping); review

Digit-group (thousands) separator (TextMapping.defaultDigitGroupSeparator). type: string

defaultValue
~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

A default string indicating the value to substitute for an empty string. type: string

description
~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A description of the value restrictions for this domainin human-readable language. type: string

displayLabel
~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:SentinelValueDomain); review

A human-readable display label for the value domain. type: string

for
~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:CategoryStatistics); review

The Category this CategoryStatistics is for (inline CDIF Concept or an object reference).

format
~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

type: string description: A format for number expressed as a string, or date format like YYYY/MM or MM-DD-YY.

formatPattern
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A pattern for a number as described in Unicode Locale Data Markup Language (LDML) (http://www.unicode.org/reports/tr35/tr35.html) Part 3: Numbers (http://www.unicode.org/reports/tr35/tr35-numbers.html#Number_Format_Patterns) and Part 4. Dates (http://www.unicode.org/reports/tr35/tr35-dates.html#Date_Format_Patterns). Examples would be #,##0.### to describe the pattern for a decimal number, or yyyy.MM.ddTHH:mm:ss zzz for a datetime pattern..  type: string

formatsInstanceVariable
~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

Object reference to a variable defined in schema:variableMeasured.

function
~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

Immutable characteristic of the variable such as geographic designator, weight, temporal designation, etc. type: array of string or cdifConceptOrTerm

hasCategoryStatistics
~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:Statistics); review

value is an array of **CategoryStatistics** objects that maps a Statistic value object to a category concept in the Statistics bundle. When CategoryStatistics is used in the context of a Statistics bundle, use object references to the Statistic definitions in the bundle.

hasPhysicalMapping
~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (schema:DataDownload); review

Distribution-level characterization — properties describing the physical file(s) on ``schema:distribution`` (e.g. character set, content size). Per-field physical mappings linking the variable measured to the physical representation in the file - column index, format, physical data type, null sequence, etc. Each item is a cdifPhysicalMapping or one of its specializations (cdifTextMapping for tabular text, cdifLocatorMapping for structured data); the dataset-type branches below tighten the item type. **Note on file-size properties.** Earlier drafts defined ``cdif:fileSize`` / ``cdif:fileSizeUofM``; t

hasStatistics
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:StatisticsCollection); review

Array of Statistic value objects carried by this collection (inline or @id-ref).

hasWeight
~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:CategoryStatistics); review

The InstanceVariable whose values were used as weights (an @id-reference).

index
~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

Non-negative integer that orders the fields in the data structure (column number). type: integer minimum: 0 description:

indexedBy
~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:StatisticsCollection); review

CDIF addition (not in canonical DDI-CDI): the InstanceVariable(s) the contained Statistics index— the collection-level coordinate space. Array of object references.

isDescribedBy
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:SentinelValueDomain); review

A **cdif:ValueAndConceptDescription** object or reference to a ValueAndConceptDescription. This is a formal description (ranges, patterns, classification level, expressions) of the values this domain admits.

isDescribedByStatisticsCollection
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

A StatisticsCollection holding summary / category statistics for this InstanceVariable. type: **cdif:StatisticsCollection** or object reference

isRequired
~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

flag to indicate if value is required. type: boolean

length
~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:TextMapping); review

The column width if the tabular text is fixed width (TextMapping.length). type: integer

locator
~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:LocatorMapping); review

Expression locating the variable's value(s) in the structured document (XPath, JSONPath, pointer, etc.). type: string

logicalExpression
~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A logical expression where the values of "x" making the expression true are the members of the set of valid values. For example, "(all reals x such that x > 0)" describes the real numbers greater than 0. type: string

maximumLength
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

maximum number of characters in a string value. type: integer

maximumValueExclusive
~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A string denoting the maximum possible value (excluding this value). From the W3C  Recommendation "Metadata Vocabulary for Tabular Data" section 5.11.2: "maxExclusive: An atomic property that contains a single number or string that is the maximum valid value (exclusive). The value of this property becomes the maximum exclusive annotation for the described datatype. See Value Constraints in `tabular-data-model <https://www.w3.org/TR/tabular-metadata/>`__ for details." type: string

maximumValueInclusive
~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A string denoting the maximum possible value (including this value). From the W3C  Recommendation "Metadata Vocabulary for Tabular Data" section 5.11.2: "maxExclusive: An atomic property that contains a single number or string that is the maximum valid value (exclusive). The value of this property becomes the maximum exclusive annotation for the described datatype. See Value Constraints in `tabular-data-model <https://www.w3.org/TR/tabular-metadata/>`__ for details." type: string

minimumLength
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

minimum number of characters in a string value. type: integer

minimumValueExclusive
~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A string denoting the minimum possible value (excluding this value) (see above for origin). type: string

minimumValueInclusive
~~~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A string denoting the minimum possible value (including this value) (see above for origin). type: string

nullSequence
~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

character string that flags a null value for this variable. type: string

numberPattern
~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

Number format pattern for the field. Note that text-format properties (column width, decimal/digit-group separators, display label) are specified in a TextMapping subclass instance. type: string

physicalDataType
~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

Identifier or name for the data type concept. A single value wherever it appears — on a variable(``cdi:InstanceVariable``) and on a physical mapping alike. The value may be a plain string (e.g. ``"xsd:decimal"``)or a cdifConceptOrTerm.

platformType
~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

The application or technical system context in which the variable has been realized, typically a statistical processing package or processing environment.type: string or cdifConceptOrTerm

purpose
~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:EnumerationDomain); review

Intent or reason for the Enumerated Domain.    type: string

recommendedDataType
~~~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:SentinelValueDomain); review

The data type(s) that are recommended for use with this domain. type: array of xsdDataTypes.

references
~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:EnumerationDomain); review

a CDIF codelist (skos:ConceptScheme) or link to a codelist whose notation values define the allowed values of this enumeration domain.

regularExpression
~~~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:ValueAndConceptDescription); review

A `regular expression <https://en.wikipedia.org/wiki/Regular_expression>`__ that defines the valid syntax for valid value strings. type: string

role
~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

Specifies the role this variable plays in a data structure. UnitIdentifier names the unit a row describes; Measure holds observed/derived values; Attribute qualifies an observation; Dimension addresses a cell in a multi-dimensional cube; Descriptor names the variable that a Reference column records values for (long format); ReferenceVariable holds those recorded values. Enumeration: {UnitIdentifier, Measure, Attribute, Dimension, Descriptor, ReferenceVariable}

scale
~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdif:PhysicalMapping); review

type: integer

source
~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

Reference capturing provenance information for this InstanceVariable, either a string citation or object reference to the source resource.

statistic
~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:CategoryStatistics); review

Per-category Statistic value objects. In line Statistic instance or object reference.

statistics
~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (schema:Dataset); review

summary statistics for the dataset: each entry is a **cdi:Statistics** bundle, **cdi:CategoryStatistics**, or a **cdi:StatisticsCollection**, given inline or as an ``@id`` reference to a node declared elsewhere in the document.

takesValuesFrom
~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:SentinelValueDomain); review

value is a **cdif:EnumerationDomain** or an object reference to an EnumerationDomain. The enumeration domain is  wrapper for a cdif codelist object.

typeOfStatistic
~~~~~~~~~~~~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:CategoryStatistics); review

Controlled-vocabulary entry naming the kind of statistic. Inline CDIF concept or object reference

uses
~~~~

Definition
^^^^^^^^^^

.. bootstrap: from the cdifDataDescription IG (cdi:InstanceVariable); review

Essentially the same as schema:propertyID. Specify the concept that this variable measures or represents. When the dataset's distribution carries cdif:isStructuredBy (CDIF Data Structure profile), cdif:uses references the RepresentedVariable that supplies the represented-variable-level properties below, which are then NOT duplicated on the InstanceVariable. type: string or cdifConceptOrTerm'
