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
- graph-only: ruleDS15 on DescriptorValueEntry: has type (profile=cdifDataStructure; appliesTo=cdif:DescriptorValueEntry; kind=consistency; severity=violation; then=( cdif:isDefinedBy has type cdi:InstanceVariable or cdif:isDefinedBy has type cdi:RepresentedVariable ))

## cdifDiscovery

- none

## cdifManifest

- graph-only: ruleMF14 on DatasetPart: inverse path (profile=cdifManifest; appliesTo=cdif:DatasetPart; kind=consistency; severity=violation; then=(inverse of schema:hasPart) present)
- graph-only: ruleMF10 on AudioObject: inverse path (profile=cdifManifest; appliesTo=schema:AudioObject; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
- graph-only: ruleMF07 on CreativeWork: inverse path (profile=cdifManifest; appliesTo=schema:CreativeWork; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
- graph-only: ruleMF11 on DigitalDocument: inverse path (profile=cdifManifest; appliesTo=schema:DigitalDocument; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
- graph-only: ruleMF08 on ImageObject: inverse path (profile=cdifManifest; appliesTo=schema:ImageObject; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
- graph-only: ruleMF13 on Map: inverse path (profile=cdifManifest; appliesTo=schema:Map; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
- graph-only: ruleMF12 on SoftwareSourceCode: inverse path (profile=cdifManifest; appliesTo=schema:SoftwareSourceCode; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
- graph-only: ruleMF09 on VideoObject: inverse path (profile=cdifManifest; appliesTo=schema:VideoObject; kind=conditional; severity=violation; if=(inverse of schema:hasPart) present; then=(schema:url present or schema:distribution present))
