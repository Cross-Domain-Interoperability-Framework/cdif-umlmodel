# Composite profile composition (D57, D93)

Rows that appear in more than one member profile with different values, the merged (intersected) row, and conflicts.

## CoreDiscovery (members cdifCore, cdifDiscovery)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| – | | | no differing rows | |

## DiscoveryDataDescription (members cdifCore, cdifDiscovery, cdifDataDescription)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| schema:Dataset schema:variableMeasured | cdifDiscovery, cdifDataDescription | 0..* cdif:VariableMeasured ; 1..* cdi:InstanceVariable | 1..* cdi:InstanceVariable (+cdif:VariableMeasured) |  |

## DiscoveryDataDescriptionStructure (members cdifCore, cdifDiscovery, cdifDataDescription, cdifDataStructure)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| schema:Dataset schema:variableMeasured | cdifDiscovery, cdifDataDescription | 0..* cdif:VariableMeasured ; 1..* cdi:InstanceVariable | 1..* cdi:InstanceVariable (+cdif:VariableMeasured) |  |

## cdifComplete (members cdifCore, cdifDiscovery, cdifDataDescription, cdifDataStructure, cdifManifest)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| schema:Dataset schema:variableMeasured | cdifDiscovery, cdifDataDescription | 0..* cdif:VariableMeasured ; 1..* cdi:InstanceVariable | 1..* cdi:InstanceVariable (+cdif:VariableMeasured) |  |

Conflicts: 0
