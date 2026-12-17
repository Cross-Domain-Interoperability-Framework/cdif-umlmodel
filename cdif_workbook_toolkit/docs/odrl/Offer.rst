Offer
=====

Definition
----------

A Policy that proposes Rules usually targeting an Asset from an assigner (ODRL Information Model 2.2, https://www.w3.org/TR/odrl-model/#policy-offer).

Explanatory notes
-----------------

In CDIF an offer is a value of ``schema:conditionsOfAccess`` of a dataset (CDIF 2.0, CDIF Access; D94): the conditions of access stated as a machine-actionable ODRL policy. The model declares no properties of its own for it yet (open world): only its ``@type`` (``odrl:Offer``) is checked. The conditions may also be given as a labelled link or a string (``unions:LabeledLinkOrOfferOrString``).
