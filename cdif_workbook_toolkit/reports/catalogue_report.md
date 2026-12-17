# Property catalogue derivation (D63)

Widest type and Max are derived from the class rows by extract/catalogue_widest.py.

## Changed entries (4)

| Property | Before | After |
|---|---|---|
| schema:conditionsOfAccess | unions:LabeledLinkOrString 0..* | unions:LabeledLinkOrOfferOrString 0..* |
| schema:contentUrl | xsd:anyURI 0..1 | patterns:AbsoluteUri 0..1 |
| schema:affiliation | schema:Organization 0..1 | schema:Organization 0..* |
| dqv:isMeasurementOf | unions:ConceptOrTermOrString 0..* | unions:ConceptOrTermOrString 0..1 |

## Unions created (0)

| Union | For |
|---|---|

## Generated unions removed (no longer referenced) (0)


## Rows not conforming (0)

none
