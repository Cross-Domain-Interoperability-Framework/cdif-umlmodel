"""Deterministic Turtle text (NF-03): prefixes, IRIs, literals, nested blank nodes."""
from __future__ import annotations

from collections.abc import Iterable

STD = {'owl': 'http://www.w3.org/2002/07/owl#', 'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
       'rdfs': 'http://www.w3.org/2000/01/rdf-schema#', 'sh': 'http://www.w3.org/ns/shacl#',
       'xsd': 'http://www.w3.org/2001/XMLSchema#'}


def iri(x: str) -> str:
    return f'<{x}>'


def lit(s: str) -> str:
    if '\n' in s or '"' in s:
        return '"""' + s.replace('\\', '\\\\').replace('"""', '\\"\\"\\"') + '"""'
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def prefixes(pfx: dict[str, str]) -> str:
    allp = dict(STD)
    allp.update(pfx)
    return ''.join(f'@prefix {p}: <{n}> .\n' for p, n in sorted(allp.items())) + '\n'


def bnode(pairs: Iterable[tuple[str, str]]) -> str:
    return '[ ' + ' ; '.join(f'{p} {o}' for p, o in pairs) + ' ]'


def lst(items: Iterable[str]) -> str:
    return '( ' + ' '.join(items) + ' )'


def subject(s: str, pairs: list[tuple[str, str]]) -> str:
    body = ' ;\n    '.join(f'{p} {o}' for p, o in pairs)
    return f'{s} a sh:NodeShape ;\n    {body} .\n'
