# Divergence from the previous run (REP-06)

Previous output: `generated/` as committed before this run (model release CDIF 2.0, D93 and JS-14, 16 Dec 2026); this run follows D96 (issue cdif-umlmodel#6, 17 Dec 2026): cdi:Statistic is a typed class (@type required, @id optional), no longer an untyped data type

## JS-01 to JS-09: JSON Schema profile schemas

- changed `cdifDataDescription.schema.json`
  - added /$defs/cdi.Statistic/allOf
  - added /$defs/cdi.Statistic/properties/@context
  - added /$defs/cdi.Statistic/properties/@id
  - added /$defs/cdi.Statistic/required

## JS-12: JSON Schema unselected properties reports

- changed `CoreDiscovery.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `DiscoveryDataDescription.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `DiscoveryDataDescriptionStructure.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `cdifComplete.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `cdifCore.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `cdifDataDescription.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `cdifDataStructure.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `cdifDiscovery.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf
- changed `cdifManifest.unselected.schema.json`
  - changed /$defs/closed-cdi.CategoryStatistics/properties/cdif:statistic/anyOf
  - added /$defs/closed-cdi.Statistic/properties/@context
  - added /$defs/closed-cdi.Statistic/properties/@id
  - added /$defs/closed-cdi.Statistic/properties/@type
  - changed /$defs/closed-cdi.Statistics/properties/cdif:statistic/anyOf

## OUT-01: other files

- added `.mypy_cache/.gitignore`
- added `.mypy_cache/3.12/cache.0.db`
- added `.mypy_cache/3.12/cache.1.db`
- added `.mypy_cache/3.12/cache.10.db`
- added `.mypy_cache/3.12/cache.11.db`
- added `.mypy_cache/3.12/cache.12.db`
- added `.mypy_cache/3.12/cache.13.db`
- added `.mypy_cache/3.12/cache.14.db`
- added `.mypy_cache/3.12/cache.15.db`
- added `.mypy_cache/3.12/cache.2.db`
- added `.mypy_cache/3.12/cache.3.db`
- added `.mypy_cache/3.12/cache.4.db`
- added `.mypy_cache/3.12/cache.5.db`
- added `.mypy_cache/3.12/cache.6.db`
- added `.mypy_cache/3.12/cache.7.db`
- added `.mypy_cache/3.12/cache.8.db`
- added `.mypy_cache/3.12/cache.9.db`
- added `.mypy_cache/CACHEDIR.TAG`
- added `.ruff_cache/.gitignore`
- added `.ruff_cache/0.17.7/1629980597605642623`
- added `.ruff_cache/CACHEDIR.TAG`
- added `build/lib/cdif_models/CoreDiscovery.py`
- added `build/lib/cdif_models/DiscoveryDataDescription.py`
- added `build/lib/cdif_models/DiscoveryDataDescriptionStructure.py`
- added `build/lib/cdif_models/__init__.py`
- added `build/lib/cdif_models/_runtime.py`
- added `build/lib/cdif_models/cdifCodelist.py`
- added `build/lib/cdif_models/cdifComplete.py`
- added `build/lib/cdif_models/cdifConceptScheme.py`
- added `build/lib/cdif_models/cdifCore.py`
- added `build/lib/cdif_models/cdifDataDescription.py`
- added `build/lib/cdif_models/cdifDataStructure.py`
- added `build/lib/cdif_models/cdifDiscovery.py`
- added `build/lib/cdif_models/cdifManifest.py`
- added `build/lib/cdif_models/py.typed`
- added `cdif_models.egg-info/PKG-INFO`
- added `cdif_models.egg-info/SOURCES.txt`
- added `cdif_models.egg-info/dependency_links.txt`
- added `cdif_models.egg-info/requires.txt`
- added `cdif_models.egg-info/top_level.txt`
- changed `test-results/cdif_models-install.log`
  - 0 lines removed, 0 added
- changed `test-results/cdif_models-ruff.log`
  - 0 lines removed, 0 added
- changed `test-results/ruff.log`
  - 0 lines removed, 0 added

## PY-01 to PY-19: Pydantic modules

- changed `cdif_models/CoreDiscovery.py`
  - 5 lines removed, 5 added
- changed `cdif_models/DiscoveryDataDescription.py`
  - 5 lines removed, 5 added
- changed `cdif_models/DiscoveryDataDescriptionStructure.py`
  - 5 lines removed, 5 added
- changed `cdif_models/README.md`
  - 0 lines removed, 0 added
- changed `cdif_models/cdifComplete.py`
  - 5 lines removed, 5 added
- changed `cdif_models/cdifCore.py`
  - 5 lines removed, 5 added
- changed `cdif_models/cdifDataDescription.py`
  - 7 lines removed, 9 added
  - class Statistic
- changed `cdif_models/cdifDataStructure.py`
  - 5 lines removed, 5 added
- changed `cdif_models/cdifDiscovery.py`
  - 5 lines removed, 5 added
- changed `cdif_models/cdifManifest.py`
  - 5 lines removed, 5 added

## PY-02: Pydantic runtime

- changed `cdif_models/_runtime.py`
  - 0 lines removed, 0 added

## RM-10: scope manifests

- changed `scope/cdifDataDescription.scope.json`
  - changed /classes/cdi.Statistic/identity
  - changed /classes/cdi.Statistic/kind
  - changed /classes/cdi.Statistic/typeValues

## SH-01 to SH-09: SHACL profile shapes

- changed `cdifDataDescription.shacl.ttl`
  - changed https://w3id.org/cdif/data_description/2.0/shapes#cdi_Statistic: 0 statements removed, 2 added
  - added https://w3id.org/cdif/data_description/2.0/shapes#cdi_Statistic-target

## SH-10: SHACL entry graphs

- changed `CoreDiscovery.entry.shacl.ttl`
  - changed https://w3id.org/cdif/composite/CoreDiscovery/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/CoreDiscovery/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/CoreDiscovery/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `DiscoveryDataDescription.entry.shacl.ttl`
  - changed https://w3id.org/cdif/composite/DiscoveryDataDescription/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/DiscoveryDataDescription/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/DiscoveryDataDescription/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `DiscoveryDataDescriptionStructure.entry.shacl.ttl`
  - changed https://w3id.org/cdif/composite/DiscoveryDataDescriptionStructure/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/DiscoveryDataDescriptionStructure/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/DiscoveryDataDescriptionStructure/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `cdifComplete.entry.shacl.ttl`
  - changed https://w3id.org/cdif/composite/cdifComplete/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/cdifComplete/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/composite/cdifComplete/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `cdifCore.entry.shacl.ttl`
  - changed https://w3id.org/cdif/core/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/core/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `cdifDataDescription.entry.shacl.ttl`
  - changed https://w3id.org/cdif/data_description/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/data_description/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `cdifDataStructure.entry.shacl.ttl`
  - changed https://w3id.org/cdif/data_structure/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/data_structure/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `cdifDiscovery.entry.shacl.ttl`
  - changed https://w3id.org/cdif/discovery/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/discovery/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
- changed `cdifManifest.entry.shacl.ttl`
  - changed https://w3id.org/cdif/manifest/2.0/shapes/entry#closed-cdi_CategoryStatistics: 1 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes/entry#closed-cdi_Statistic: 0 statements removed, 1 added
  - changed https://w3id.org/cdif/manifest/2.0/shapes/entry#closed-cdi_Statistics: 1 statements removed, 1 added
