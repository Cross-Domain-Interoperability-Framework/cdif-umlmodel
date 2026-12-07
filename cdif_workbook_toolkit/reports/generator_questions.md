# Generator questions (review 2 Dec, section 4): answers and proposals (5 Dec 2026)

Status: **settled** = answered by a recorded decision; **proposed** = my recommendation, to be recorded as D72 if you agree.
Checked against the workbook of 5 Dec (after D71).

## A. Model and packages

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-01 | PackageInformation on CDIFModels, CDIFUniverse, CDIFProfiles? | settled D65 (2) | Only CDIFModels (release identity); the other two are groupings. |
| GQ-02 | Write `Package::URI`? | proposed | **Never.** PackageInformation (rdfNamespaceUri, xmiNamespaceUri) is the single source; EA drops `URI` on import (D10), so writing it would make the EA round trip differ from the normative XMI. |
| GQ-03 | Empty packages (`dcat`, `csvw` until D32)? | proposed | **Skip packages that own no element.** Their Namespaces rows stay the source for the JSON-LD `@context` prefixes and the docs; the XMI gets a package when it first gets a class, data type or property. |
| GQ-04 | Composition is resolved in the workbook; where is it visible? | proposed | **PackageInformation `dependsOn : String [0..*]`** on each profile package (profile IDs from Profiles: Depends on), so readers and generators see it; the redefinitions in the profile classes are already the merged result (D12, D57). The profile's index page lists it. No UML dependency between packages. |

## B. Information data types

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-05 | Attribute types, multiplicity, read-only, defaults | proposed | `*Uri` : xsd:anyURI; `majorVersion`, `minorVersion` : Integer; `title`, `language`, `xmiNamespacePrefix`, `xmiNamespaceUri` [1]; `acronym`, `subtitle`, `documentationUri`, `fieldLevelDocumentationUri`, `rdfNamespacePrefix`, `rdfNamespaceUri` [0..1] (empty cell = no attribute value); `profileRoot` [1..*], `dependsOn` [0..*], `repeatableValueForm` [1] (profile packages only); all attributes `isReadOnly = true`; defaults as LiteralString / LiteralInteger matching the type. Rule, pattern and key attributes likewise read-only with a LiteralString default. |
| GQ-06 | Sources of acronym, subtitle, documentation URIs; profileRoot format | settled D65 (1), (3) | New optional columns in Namespaces and Profiles; profileRoot = profile class qualified name (`cdifCore.Dataset`). |
| GQ-07 | RuleText syntax | proposed | **One line of `key=value` fields separated by `; `**, in this order: `profile`, `appliesTo`, `kind`, `severity`, `if`, `then`, `properties`; empty fields omitted; a value containing `;` or `=` is written in double quotes with `\"` for a quote. Example: `profile=cdifDiscovery; appliesTo=schema:GeoShape; kind=at-least-one-of; severity=violation; properties=schema:box, schema:line`. Self-describing, so field order mistakes cannot shift meaning; generators parse it with one regular expression. |
| GQ-08 | Rules and composition; rules without Profile | proposed | Rules are **not copied** into composed profiles. A generator producing a profile's SHACL / JSON Schema collects the rules of the profile and of every profile it depends on (transitively), as D57 does for selection rows. Every rule has a Profile today; a future Universe-level rule (empty Profile) goes to the package of its Applies-to class. |
| GQ-09 | ConceptScheme roots have no subjectOf for the conformance rule | settled D70 (6) | `schema:subjectOf` added to skos:ConceptScheme (both SKOS profiles). |
| GQ-10 | Attribute names in PatternInformation and RuleInformation | proposed | Pattern attribute = the pattern's local name in lowerCamel, an all-caps name lowercased: `iso8601Interval`, `httpUrl`, `email`, `mediaType`, `hexBinary` (`ORCID` → `orcid`). Rule attribute = `rule` + ID without `R-` and hyphens: R-DS-06 → `ruleDS06`, R-CORE-10a → `ruleCORE10a`; recommended rows `rec…` (D56); range rules from Min/Max value (D66) `range` + class + property (`rangeGeoCoordinatesLatitude`). |
| GQ-11 | IRI of a property with a serialized key (`queryInput` / `query-input`) | proposed | **IRI = prefix + serialized key** (`schema:query-input`, as the 1.1 SHACL and schema.org's Actions convention use); the UML name stays `queryInput`, KeyInformation gives the key. Amends D15's "prefix + name" for this case. |

## C. Classes

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-12 | Type anchors | settled D65 (4) | Rows in Classes (schema:PropertyValue, Role, EntryPoint). |
| GQ-13 | Type values and self-dependencies | proposed (confirms D40/D58) | Type values = only the class's own CURIE → no dependency. A list that contains the own CURIE and others → a self-dependency plus one per other type. A list without the own CURIE (context class) → one dependency per listed type, no self-dependency. |
| GQ-14 | Type match has no carrier | proposed | **Drop the column.** All 89 filled values are `contains`; "@type contains the listed types, further types allowed" becomes the fixed convention (README, generators). An `exact` need would come back as a rule. |
| GQ-15 | Rule "reject a node typed only with the abstract base" | proposed | **Not generated.** Ranges over abstract classes are explicit unions of the concrete classes (D16, D53), so a node typed only with the base matches no alternative and fails already; abstract classes never appear as @type. |
| GQ-16 | The `id` attribute | proposed | Type xsd:anyURI; declared on the class whose Identity is required or optional, multiplicity [1] or [0..1]; inherited by subclasses (D17 copy-down) and redeclared with `redefinedProperty` only where a subclass's Identity differs; forbidden → no attribute. The name `id` is reserved: generators write it as the JSON-LD keyword `@id` (no KeyInformation entry needed). common:Resource: `id [1]` only (D55). |
| GQ-17 | Catalogue classes | proposed | `isAbstract = true` (never instantiated); recognized by the name `<Prefix>Properties` in their vocabulary package and as supplier of `_uses_` dependencies (README states this); entries typed by a class or union are associations as in D47 (`SchemaProperties_subjectOf_CatalogRecord`), primitives attributes. |
| GQ-18 | Union classes abstract? | proposed | **`isAbstract = false`**, as D14 calls them ordinary classes: a union value is an instance carrying exactly one alternative; marking them abstract would make generators look for subclasses. Their transparency comes from the unions package (D14). |
| GQ-19 | Basis column | settled (review batch 1b, R-040) | Documentation only; no dependency. |

## D. Primitive types, data types, enumerations

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-20 | Source of the xsd, geosparql and common primitive types | proposed | A fixed list in `wb_schema.py` (today `PRIMS` in wb_build.py): xsd:anyURI, decimal, date, dateTime, gYear, gYearMonth, language (package xsd); geosparql:wktLiteral; common:Regex and common:RuleText (types of PatternInformation and RuleInformation attributes, D36, D22). Documentation: the xsd paraphrases from the pinned XSD file (D51), geosparql from its file; Regex and RuleText get docs files in docs/common. |
| GQ-21 | Generalizations between primitive types | settled D63 (1) | Pattern → its Base type; xsd lexical types → String. |
| GQ-22 | Attributes of LanguageTaggedValue and Resource | settled D60, D55 | Rows for value/language (keys @value/@language); Resource has `id` only. |
| GQ-23 | Enumeration literal Value | proposed | `EnumerationLiteral.specification` = LiteralString with the exact value, only where Value differs from the name; xmi:id suffix `.specification` added to D42 (1)'s suffix list. |

## E. Attributes, associations, ends

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-24 | Universe rows with Source = refined | proposed | Emit `redefinedProperty` to the parent's property (needed for distinguishable member names). No such rows exist after D52; the rule stands for future ones. |
| GQ-25 | Default value on a class-typed end (hasTRS) | proposed | LiteralString with the IRI (as on attributes); the generator writes it as JSON Schema `default` and in the docs. To be confirmed in the UML2 validation run (D28); if UML2 rejects it, the default moves to the docs and a rule. |
| GQ-26 | isUnique on ordered @list ends | proposed | Keep the UML default `isUnique = true`: a variable appears once in a key, a creator once in the list. |
| GQ-27 | Aggregation and isOrdered on profile redefinitions | settled D67 (2), D12 | Copied from the Universe end; profiles narrow type and multiplicity only, not embedding or order. |
| GQ-28 | Association naming and ownership for union alternatives and catalogue entries | proposed (confirms D13, D47) | `<Source>_<role>_<Target>` in the package of the source: `unions.Distribution_dataDownload_DataDownload`, `schema.SchemaProperties_subjectOf_CatalogRecord`; navigable end owned by the source class, unnamed ownedEnd owned by the association. |

## F. Profile packages and redefinitions

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-29 | Rows on abstract Universe parents in a profile | proposed | **Selection rows on a class apply to its Universe subclasses** unless a subclass has its own row for the property: the generator (and compose_check.py) copies them into each concrete profile class before redefining. Keeps D12 flat (no profile-internal generalization). The hand copies made for the action types (D64) are then redundant but harmless. |
| GQ-30 | Expansion of abstract ranges inside profiles | settled D53, D49 | Ranges are explicit unions; a profile retypes an alternative to its profile class where it selects that class. |
| GQ-31 | Precedence among several Depends on | settled D57 | Intersection. |
| GQ-32 | A class row without property rows | proposed | Counts as selection: the profile class is created (with no redefinitions) and union alternatives are retyped to it (D49). |
| GQ-33 | ownedComment of profile classes | proposed (confirms D43 (8)) | The profile's notes only (docs/<profile>/<Class>.rst); the Universe Definition and Source definition stay on the Universe class, which the profile class specializes. |

## G. Named dependencies

| # | Question | Status | Answer |
|---|---|---|---|
| GQ-34 | Prefix rule | settled D58 (2) | |
| GQ-35 | coType supplier | settled D58 (1) | |
| GQ-36 | valuesFrom (D37) | proposed | **Drop the dependency mechanism** (property-level dependencies are lost in EA; a class-level one cannot name the property; a concept scheme is not a model element). A closed vocabulary becomes a rule: `every value of P is in scheme <IRI>` (D22 grammar gains `is in scheme`), generated to SHACL from the scheme's concepts. Unused today. Amends D37. |

## H. Information without an XMI carrier

| # | Item | Status | Carrier |
|---|---|---|---|
| GQ-37 | recommended | settled D56 | warning rule in RuleInformation |
| | single value or array | settled D66 | PackageInformation repeatableValueForm |
| | Type match | proposed GQ-14 | dropped (convention `contains`) |
| | fixed / contained values | settled (R-014) | rule (`has value`, R-CORE-11) |
| | @type alternatives | settled D64 | classes + union |
| | numeric bounds | settled D66 | range rule |
| | Pattern / format free text | proposed | documentation only (one row: LinkEntryPoint encodingFormat "MIME type"); formal formats are pattern types |
| | Profile selection Condition | proposed | not a carrier: the one filled cell names rule R-DS-01, which carries the condition; the column becomes "Rule refs" in meaning (README note) |
| GQ-38 | Union rules U1–U11 | settled D73 | From CDIF_UMLModel_Requirements_v2_unions (section 6), written into the README sheet; U4 notes profile unions, U8 in the D46/D63 wording, U11 traced through the catalogue. |
