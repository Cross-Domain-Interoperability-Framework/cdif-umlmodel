# Profile composition (D57)

Rows that appear in more than one depended-on profile with different values, the merged (intersected) row, and conflicts.

## cdifDiscovery (depends on cdifCore)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| – | | | no differing rows | |

## cdifDataDescription (depends on cdifCore)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| – | | | no differing rows | |

## cdifDataStructure (depends on cdifCore, cdifDiscovery, cdifDataDescription)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| cdi:CategoryStatistics cdif:statistic | cdifDataDescription, cdifDataDescription | 1..1 cdi:Statistic ; 1..* cdi:Statistic | 1..1 cdi:Statistic |  |
| schema:Dataset schema:variableMeasured | cdifDiscovery, cdifDataDescription | 0..* cdif:VariableMeasured ; 1..* cdi:InstanceVariable | 1..* cdi:InstanceVariable (+cdif:VariableMeasured) |  |

## cdifManifest (depends on cdifCore)

| Property | From | Rows | Merged | Note |
|---|---|---|---|---|
| – | | | no differing rows | |

Conflicts: 0
