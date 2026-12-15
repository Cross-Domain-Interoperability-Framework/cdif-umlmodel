# Pydantic notes (PY-04, RT-09)

## cdifCodelist

- graph-only: ruleCL02 on Concept: inverse path (profile=cdifCodelist; appliesTo=skos:Concept; kind=consistency; severity=violation; then=(inverse of skos:broader) equals skos:narrower)

## cdifConceptScheme

- graph-only: ruleCS02 on Concept: inverse path (profile=cdifConceptScheme; appliesTo=skos:Concept; kind=consistency; severity=violation; then=(inverse of skos:broader) equals skos:narrower)

## cdifCore

- graph-only: ruleCORE15 on DataDownload: inverse path (profile=cdifCore; appliesTo=schema:DataDownload; kind=conditional; severity=violation; if=not (@type contains schema:Collection) and (inverse of schema:result) absent; then=schema:contentUrl present)

## cdifDataDescription

- graph-only: ruleDD05 on Dataset: is a value of (profile=cdifDataDescription; appliesTo=schema:Dataset; kind=consistency; severity=warning; then=every value of schema:variableMeasured/cdif:qualifies is a value of schema:variableMeasured)

## cdifDataStructure

- graph-only: ruleDS06 on DimensionalDataStructure: is a value of (profile=cdifDataStructure; appliesTo=cdi:DimensionalDataStructure; kind=consistency; severity=warning; then=every value of cdif:usesDimensionGroup/cdif:hasDimensionComponent is a value of cdif:hasDataStructureComponent)
- graph-only: ruleDS10 on VariableDescriptorComponent: is a value of (profile=cdifDataStructure; appliesTo=cdi:VariableDescriptorComponent; kind=consistency; severity=warning; then=every value of cdif:refersTo is a value of (inverse of cdif:hasDataStructureComponent)/cdif:hasDataStructureComponent)

## cdifDiscovery

- none

## cdifManifest

- none
