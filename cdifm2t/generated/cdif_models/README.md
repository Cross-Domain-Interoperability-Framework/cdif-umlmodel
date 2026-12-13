# `generated/cdif_models/` – Pydantic package

The Pydantic v2 models of the CDIF 1.1 profiles (spec section 6), package `cdif-models` 1.1.0. Install with
`pip install generated/`; it needs only Python 3.11 or later and Pydantic 2.

```python
from cdif_models import validate_entry, EntryError, CdifRuleWarning
dataset = validate_entry(record, 'cdifDataDescription')   # full entry point; EntryError on failure
from cdif_models import cdifCore
dataset = cdifCore.load(record)                            # one module, open, pydantic.ValidationError on failure
```

| File | Content |
| --- | --- |
| `__init__.py` | package version, `PROFILES`, and the entry functions `validate_entry`, `as_list`, `resolve`, `EntryError`, `CdifRuleWarning` |
| `_runtime.py` | shared runtime (details below), copied unchanged from the tool |
| `cdifCore.py` | module of the profile cdifCore (contents below) |
| `cdifDiscovery.py` | module of cdifDiscovery |
| `cdifManifest.py` | module of cdifManifest |
| `cdifDataDescription.py` | module of cdifDataDescription |
| `cdifDataStructure.py` | module of cdifDataStructure |
| `cdifConceptScheme.py` | module of cdifConceptScheme |
| `cdifCodelist.py` | module of cdifCodelist |
| `py.typed` | marks the package as typed (PEP 561) |

`_runtime.py` holds:
- the value types (`IdRef`, `LangString`, `TypedLiteral`, `ListValue`, `Route`);
- the `@type` discriminator;
- the rule interpreter;
- the record-level, closed and `@context` checks;
- `load` and `validate_entry`.

Each profile module holds:
- the classes, with CURIE aliases on the fields;
- rule validators;
- `Root`, `load()` and `validate()`;
- the data tables `RULES`, `COMPOSED`, `CLOSED`, `ROOTS` and `PREFIXES`.

Its docstring names the rules left to SHACL. Each module is self-contained and imports only Pydantic and `_runtime`.
