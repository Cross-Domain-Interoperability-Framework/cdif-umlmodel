# Independent review: findings to verify (CDIF decision sheet, interface specification, UML model description)

Files reviewed: /home/claude/review2/input/ (decisions.csv, Interface_specification_for_downstream_generators.md = "spec", UML_model_description.md = "description", cdif-model.xmi = "XMI", rule_grammar.py, entrypoints/).
Severity: high = a generator would produce wrong artifacts, or decisions contradict each other without a record; medium = ambiguity or stale text likely to mislead; low = cosmetic/count/wording.

## Part A – Decision sheet

F01 high – D15's property-vocabulary rule (also D10 note R-038 and D42 (3): "property IRI = catalogue prefix + name") contradicts D82 (1) (PropertyInformation is the source; the _uses_ rule leaves 13 ambiguous, 9 wrong). D82 does not name D15/D10/D42 and they carry no note. Correction: notes on D15, D10, D42 (3); D82 "Amends D10, D15, D42".

F02 high – D49 (1)(2)(4) (redefining ends typed by profile classes; profile unions retype alternatives to profile classes; composed profiles get copies of depended-on classes) and D53 (4) ("In profiles, D49's union extension points the alternatives to the profile classes") are superseded by D75/D78 (1) without record. XMI: cdifManifest.Dataset.distribution typed by Universe unions.Distribution although cdifManifest.DataDownload is a profile class; the 3 profile unions only redefine alternatives to [0..0]. D75 "Amends D12, D65, D69, D72" omits D49/D53.

F03 high – Abstract classes in SHACL: D30 ("base rules as a node reached by sh:node from the subclass shapes, plus a rule rejecting a node typed only with the base class") vs D72 GQ-15 ("no generated rule for abstract classes"; D72 does not list D30, D30 has no note) and D16 (copy features down, never subClassOf/allOf). Spec §4.1 flattens, §4.2 keeps D30's sh:node to base shape and the rejecting rule. XMI: none of 90 rules is such a rejecting rule.

F04 high – cdif:Identifier still a data type in D09 (2), D44 note ("Identifier is a context data type (D09), not a class"), D59 (3); D81 (6) makes it a class, amends D09/D47/D59 but not D44, and none has a note. XMI: cdif.Identifier and cdif.DescriptorValueEntry are uml:Class.

F05 high – Conformance rules compare dcterms:conformsTo with a quoted string (parsed as ('string', ...)), while cdif.CatalogRecord.conformsTo is common.Resource [1..*] (value {"@id"} = IRI). Affected: ruleCORE08, ruleDISC/DD/DS/CL/CS/MFConformance, and the `if` of ruleDD01, ruleDS01. D78 (5) text: then=schema:subjectOf/dcterms:conformsTo has value "<conformsTo>". pyshacl: sh:hasValue "https://w3id.org/cdif/core/1.1" fails on an IRI value. Correction: IRI tokens has value <https://...>.

F06 high – D52 (3) "statistic on Statistics 0..* embedded ordered, CategoryStatistics refines to 0..1" not implemented: XMI cdi.Statistics.statistic is [1..*] ordered; cdi.CategoryStatistics owns only `for`, inherits [1..*]; no later decision changes it.

F07 medium – profileRoot stated four ways: D12 (1) String='Dataset'; D48 note [1..*] profile-class names; D65 (5) [1..*]; D72 GQ-05 [1..*]; D78 (2) one String [1], Universe names space-separated (= XMI and spec). D78 names only D65; D65's note records D75 not D78.

F08 medium – D40's default @type rule ("A class with no rdfType dependency has @type = package prefix + name") not marked as amended by D81 follow-up / D82 (2); XMI cdif.DescriptorValueEntry untyped.

F09 medium – EnumerationLiteral.specification still in D23, D72 GQ-23, D42 note (suffix .specification); D81 (3) removed it; XMI: 58 literals with only name, 35 LiteralInformation attrs.

F10 medium – D47 (2) still says ownedEnd [0..*]; D77 changed to [0..1] when navigable end composite ("Amends D47"); D47 has no note.

F11 medium – RuleText format stale in D22 (1) ("one fixed line (profile, applies-to, kind, severity, expression)") and D56 (2) ("'<class>: <property> present'"); XMI uses D72 GQ-07 key=value form; D78 (4) amends D56 but no note.

F12 medium – D75 (1) / D80 (5) entry-point form (allOf / owl:imports) has no note of D82 (3) closure and D83 (8) singleRoot.

F13 medium – D22 (3) ("path comparisons, inverse, this, unique per language and warnings are SHACL only; Pydantic gets violation-level rules") and D39 ("Pydantic none") contradict D83 (2) (Pydantic validator for less than/at most) and spec §7.4 (warnings to "Pydantic warnings").

F14 medium – D25 lists skos scopeNote, changeNote, editorialNote, historyNote; XMI has 0 occurrences; no decision drops them.

F15 medium – XMI documentation contradicts decisions: (a) package comments cdifDiscovery, cdifManifest, cdifDataDescription, cdifDataStructure, cdifCore carry catalog-record examples D59 (1) says are corrected (e.g. "@type": ["schema:CreativeWork","dcat:CatalogRecord"], conformsTo as plain string, additionalType as plain string); (b) cdifCore mentions SHACL shapes cdifd:PropertyIDUriShouldBeIRIShape replaced by R-CORE-10a–e (D62 (3)); (c) cdi.Statistics.statistic says "In line Statistic instance or object reference." vs D60 (3) embedded only; (d) cdifCore mentions PropertyValue for additionalProperty (removed D08/D09); (e) cdifDiscovery describes "discoveryRules.shacl ... usable standalone" vs D75 (1).

F16 medium – Records declaring several profiles outside one dependency closure (D57 (1), R-DD-09 Discovery + Data Description) are rejected by every closed entry point: DD's closed-schema.Dataset lacks schema:spatialCoverage; Discovery's lacks cdif:hasPrimaryKey and closed-schema.DataDownload lacks cdif:hasPhysicalMapping.

F17 medium – Co-types: inheritance by subclasses (e.g. cdi:DescriptorVariable under InstanceVariable_coType_CdifVariableMeasured) and unselected supplier undecided; in DD entry closed-cdi.InstanceVariable admits schema:name etc. but closed-cdi.DescriptorVariable does not.

F18 low – D81 "Why it matters" lists amendments not made (D72 GQ-23/GQ-25; D48 (4), D76 (2) integer defaults) although (4)(5) were decided as UCMIS extensions; "16 redefinitions: profile classes and profile unions" includes the Universe cdi.DescriptorVariable.name.

F19 low – D82, D83 "Your decision" holds only option letters.

F20 low – D72 GQ-07 quotes values with ';' or '=' only; XMI and spec also quote values with '"' (ruleDD03).

F21 low – Stale references: union names with cdif: after D54 (D03, D16 note, D30 note, D52 (3)); D03 "([0..0] if inherited, D12)"; D57 (1) "Included = no ... is a conflict" (D75 (4) dropped); D64 (1) "(D12: each profile class redefines for itself)"; D38 "no schema or IG uses it today"; D11 lists a cdif Codelist class (absent); D23 "csvw enumerations are kept" (grep -ci csvw = 0); D22 last note 52 rules vs 61 rule<ID> attributes.

## Part B – Interface specification

F22 high – Spec §4.2 gives schema:Dataset sh:targetClass schema:Dataset; catalog records are typed schema:Dataset (CatalogRecord_rdfType_SchemaDataset), so the Dataset shape and the 18 rules with appliesTo=schema:Dataset (incl. ruleCORE01, 02, 08) hit every record. D59 (1): "the profile root Dataset shape excludes record nodes (... not additionalType dcat:CatalogRecord)". The spec's claim that leaving CatalogRecord untargeted prevents this is false.

F23 high – appliesTo is not a target CURIE: 9 rules name classes that are not RDF types (cdif:Identifier: ruleCORE06, 10a, recCOREIdentifierPropertyID, recDSIdentifierPropertyID; cdif:VariableMeasured: ruleCORE10b, ruleDISC12, recDISCVariableMeasuredPropertyID; cdif:CatalogRecord: ruleCORE11; abstract cdi:DataStructure: ruleDS11). Subclass application unspecified. Paths through ordered isComposedOf need rdf:rest*/rdf:first. Spec §7.4 says "rules need no name resolution".

F24 high – dcat namespace not in XMI (grep 'http://www.w3.org/ns/dcat#' = 0; rdfNamespacePrefix values: cdi, cdif, dcterms, dqv, geosparql, prov, schema, sf, skos, spdx, time, xsd), but rules use dcat:CatalogRecord (ruleCORE09, ruleCORE11). D72 GQ-03 "Namespaces rows stay the source for @context prefixes" contradicts spec "reads one file".

F25 high – common:LanguageTaggedValue is an rdf:langString literal (D25, D60 (2)), but the spec maps it as a structured DataType with sh:node; §5.1 would prefix @value/@language with an undefined common prefix. pyshacl: sh:or ([xsd:string] [sh:node value/language]) rejects "Schneehoehe"@de.

F26 high – Unions: "sh:xone where U1 needs it" and U8 fail for references: 9 value-typing unions have >=2 reference-capable alternatives (Agent, AgentOrContributor, AnyAction, ConcreteDataStructure, ConcreteDataStructureComponent, PackagePart, RepresentedOrInstanceVariable, RepresentedOrInstanceVariableRef, StatisticsOrCategoryStatisticsOrStatisticsCollection); an IRI satisfies all; pyshacl sh:xone violation for schema:creator <orcid>.

F27 high – Pattern types on xsd:anyURI (patterns.HttpUrl): spec "the base datatype + sh:pattern" gives sh:datatype xsd:anyURI, which rejects the plain string value (D46 R2); pyshacl DatatypeConstraintComponent on schema:url "https://example.org/landing".

F28 high – D82 (3) "unselected classes are validated by their Universe definition" lost: the spec keeps only key closure; no artifact validates types, multiplicities, rules of reached but unselected classes (Codelist/ConceptScheme: CatalogRecord, Identifier, Person, Organization; DD: skos:Concept, ConceptScheme, RepresentedVariable; Manifest: PhysicalMapping etc.; Core: prov:Entity).

F29 medium – Spec "a value typed by an abstract class = anyOf of its concrete subclasses" contradicts D16 ("An end typed by a class accepts exactly that class") and D53 (no implicit expansion); no XMI property is typed by an abstract class.

F30 medium – Profile-class properties: key, IRI and documentation unspecified (profile packages have no rdfNamespacePrefix/KeyInformation/PropertyInformation; cdifManifest.DataDownload.name Definition "Narrowed in cdifManifest: [1..1] String ..."; D43 (8) says Definition comes from the Universe class).

F31 medium – common:Resource (concrete class, id [1..1], no rdfType dependency, common has no prefix) falls under §4.2 rule 3 and gets an undefined Type value; D55 "no @type and no features".

F32 medium – time:TimePosition.hasTRS is common.Resource [1..1] with a LiteralString default; §5.5 "value assumed when absent" makes no sense for a required property, and a string default is not a valid {"@id"} value.

F33 medium – Ordered properties: SHACL only "follows rdf:rest*/rdf:first" (plain array passes SHACL, fails JSON Schema; min/max placement unstated); skos.ConceptScheme.creator ordered while Codelist/ConceptScheme are single-or-array (D66 vs D35).

F34 medium – Rule semantics underspecified: (a) `every value of P where (C)` without predicate parses C as filter (ruleCORE10a, ruleDD10, ruleDS11 check nothing if read as filter); (b) ruleCORE11 kind restrict-values with a has-value expression; group kinds' semantics undefined; (c) `profiles A and B composed` (ruleDD09) evaluation undefined; (d) no JSON Schema form for inverse paths, this, unique per language, is a value of, equals/disjoint, @type of {"@id"}; (e) the 7 Universe range rules are not among a profile's inputs in §7.

F35 medium – Selection entries use prefix + UML name (cdifCore.SelectionInformation.schemaAction lists schema:queryInput), while §5.1 gives the key schema:query-input; matching rule unstated.

F36 medium – §8 says comments on information data types are not copied into schemas, but §7.4 uses rule Definitions as messages and Property notes in SelectionInformation are published.

F37 medium – No comment has an "Examples" section (grep -c '^Examples$' = 0), so §10 (6) is vacuous.

F38 low – "UML 2.5.1" (spec §2, description line 5) vs D48 (UML 2.5, namespace 20131001).

F39 low – Information data type wording: PackageInformation has [0..1] attributes without default; two empty selections have no defaultValue element; CDIFUniverse and CDIFProfiles have no PackageInformation; 98 SelectionInformation attributes are class-typed without association; client of cdi.Statistic_uses_CdifProperties is a DataType (§6 says class).

F40 low – §7.1 cites D75 (5) for exclusion; it is D75 (4).

F41 low – §11.1 "13 of 132 foreign properties ambiguous": 4 of the 13 are own-vocabulary properties (Dataset name/identifier/description, EnumerationDomain.identifier).

F42 low – Divergence count 1,131 (spec §10 (4), description §6) vs D80 1,130.

F43 low – §4 classifier table not exclusive (cdif:Identifier matches Ordinary class and Value class; unions and catalogue classes match Value class).

F44 low – sh:in literals or IRIs unstated (xsd:anyURI etc. are plain strings).

F45 low – required @id accepts "_:b0" in JSON Schema but fails sh:nodeKind sh:IRI.

F46 low – unions.ResourceOrURI unused (only its own association's ownedEnd).

F47 low – §10 (2) traceability impossible for closed shapes, singleRoot, idRef/typedLiteral, D59 exclusion.

F48 low – Rule messages contain pipeline text (ruleCORE08 "... generated from the Profiles sheet (conformsTo)"; IG line numbers); D26.

F49 low – rule_grammar.py docstring "any condition" as effect, but top-level `or` rejected ("GrammarError: unexpected 'or' at 19").

F50 low – 16 bodies contain literal "\n\n" from schema.org (e.g. schema.Action); cdifCore comment contains `.. raw:: html`.

F51 high – singleRoot (D83 (8)) never fires on model-conformant records: roots are objects of cdif.CatalogRecord.about [1..1] and skos.Concept.inScheme [1..*]; pyshacl with cdifCore.entry.shacl.ttl: two datasets each with a record whose schema:about points back → conforms=True; empty graph conforms=True; spec §10 (5)/(7) cannot hold.

F52 high – Selected classes miss Universe-required properties so the closed entry rejects well-formed nodes: Data Structure selects cdif:DescriptorValueEntry with no properties although value and isDefinedBy are [1..1]; reference closed-cdif.DescriptorValueEntry has properties {} and additionalProperties false; DD's DescriptorVariable lacks cdif:name [1..*] and cdif:hasValuesFrom [1..1].

F53 medium – cdi:Statistic (DataType) closed in JSON Schema entries but not in SHACL (cdif:statistic has no sh:node).

F54 medium – "Reach" undefined; reference sets follow reference-only ends, add Universe subclasses of targets, ignore profile unions ([0..0] narrowing); with Discovery's narrowing, reach would be 51 classes not 65.

## Part C – UML model description

F55 medium – §5.1 line ~210 uses sh:class (sh:or of sh:class schema:DefinedTerm, sh:class skos:Concept), contrary to D21 and spec §5.4.

F56 low – Stale: line ~100 "91 classes, 4 data types" (XMI 93, 2); line ~103 "59" rules (XMI 61 rule<ID>); dqv "Metric" (no such class); "each vocabulary package" has a catalogue (cdi, sf, xsd none); §3 table lists DataType generalization, DataType isOrdered (unused), ownedEnd name (unnamed); redefinedProperty "16 profile narrowing" includes the Universe one; line ~137 "classifiers by name"; line ~799 "D01–D81".

F57 low – Instance excerpts not allowed by the model: line ~262 record without required @id and conformsTo; lines ~342, 416, 512 single values for repeatable properties; lines ~706–712 entry-point excerpt omits the anyOf of closed root entries.
