"""Shared JSON Schema pieces (JS-01, JS-02, JS-11)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DIALECT = 'https://json-schema.org/draft/2020-12/schema'

# JS-02: shared helpers, as in the reference set
ID_REF = {'additionalProperties': False, 'properties': {'@id': {'type': 'string'}}, 'required': ['@id'], 'type': 'object'}
TYPED_LITERAL = {'additionalProperties': False,
                 'properties': {'@language': {'type': 'string'}, '@type': {'type': 'string'}, '@value': {}},
                 'required': ['@value'], 'type': 'object'}
SCALAR = {'not': {'type': ['object', 'array']}}


def ref(name: str) -> dict[str, str]:
    return {'$ref': f'#/$defs/{name}'}


def dump(doc: dict[str, Any], path: Path) -> None:
    """JS-11: stable key order, 2-space indentation, trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False, sort_keys=True) + '\n', encoding='utf-8')
