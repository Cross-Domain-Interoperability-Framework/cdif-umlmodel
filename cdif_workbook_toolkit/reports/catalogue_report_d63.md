# Property catalogue derivation (D63)

Widest type and Max are derived from the class rows by extract/catalogue_widest.py.

## Changed entries (18)

| Property | Before | After |
|---|---|---|
| cdif:hasPrimaryKey | cdif:PrimaryKey 0..1 | unions:KeyOrPrimaryKey 0..1 |
| cdif:isComposedOf | cdi:RepresentedVariable 0..* | unions:RepresentedOrInstanceVariable 0..* |
| cdif:qualifies | unions:ConcreteDataStructureComponent 0..* | unions:ConcreteDataStructureComponentOrInstanceVariable 0..* |
| cdif:references | cdif:PrimaryKey 0..1 | unions:ConceptSchemeOrPrimaryKey 0..1 |
| cdif:takesSubstantiveValuesFrom | cdi:SubstantiveValueDomain 0..* | cdi:SubstantiveValueDomain 0..1 |
| schema:propertyID | String 0..* | unions:ConceptOrTermOrResourceOrString 0..* |
| schema:url | xsd:anyURI 0..1 | unions:LabeledLinkOrURI 0..1 |
| schema:value | String 0..1 | unions:StringOrDecimal 0..1 |
| schema:license | unions:ResourceOrString 0..* | unions:LabeledLinkOrResourceOrString 0..* |
| schema:conditionsOfAccess | String 0..* | unions:LabeledLinkOrString 0..* |
| schema:target | cdif:ActionEntryPoint 0..1 | unions:ActionEntryPointOrLinkEntryPoint 0..1 |
| schema:sameAs | unions:IdentifierOrString 0..* | unions:IdentifierOrResourceOrString 0..* |
| schema:alternateName | String 0..* | unions:DefinedTermOrString 0..* |
| schema:email | String 0..1 | patterns:Email 0..1 |
| cdif:function | String 0..* | unions:ConceptOrTermOrString 0..* |
| cdif:platformType | String 0..1 | unions:ConceptOrTermOrString 0..1 |
| cdif:takesValuesFrom | cdif:EnumerationDomain 0..* | unions:DescriptorValueEntryOrEnumerationDomain 0..* |
| schema:hasPart | schema:CreativeWork 0..* | unions:CreativeWorkOrMediaObject 0..* |

## Unions created (8)

| Union | For |
|---|---|
| unions:KeyOrPrimaryKey | cdif:hasPrimaryKey |
| unions:ConcreteDataStructureComponentOrInstanceVariable | cdif:qualifies |
| unions:ConceptSchemeOrPrimaryKey | cdif:references |
| unions:ConceptOrTermOrResourceOrString | schema:propertyID |
| unions:LabeledLinkOrResourceOrString | schema:license |
| unions:ActionEntryPointOrLinkEntryPoint | schema:target |
| unions:DescriptorValueEntryOrEnumerationDomain | cdif:takesValuesFrom |
| unions:CreativeWorkOrMediaObject | schema:hasPart |

## Rows not conforming (0)

none
