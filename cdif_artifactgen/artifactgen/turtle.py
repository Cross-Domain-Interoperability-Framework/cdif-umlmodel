"""A small deterministic Turtle writer: subjects as IRIs, blank nodes as nested dicts, RDF lists as Python lists.

  I('schema:Dataset') / I('<https://...>')  an IRI (CURIE or full)
  L('text') / L(5) / L(True) / L('x', 'xsd:anyURI')   a literal
  {pred: obj or [obj, ...]}                 a blank node [ ... ]; predicates keep insertion order
  [obj, ...] as an object                   an RDF list ( ... ) -- use Lst([...]) to mark it explicitly
"""
from __future__ import annotations
import json


class I(str):
    pass


class Lst(list):
    pass


class L:
    def __init__(self, v, dt: str = ''):
        self.v, self.dt = v, dt

    def __eq__(self, o):
        return isinstance(o, L) and (self.v, self.dt) == (o.v, o.dt)

    def __hash__(self):
        return hash((repr(self.v), self.dt))

    def ttl(self) -> str:
        if isinstance(self.v, bool):
            return 'true' if self.v else 'false'
        if isinstance(self.v, int):
            return str(self.v)
        if isinstance(self.v, float):
            return repr(self.v) if not self.v.is_integer() else f'{self.v:.1f}'
        s = str(self.v)
        if '\n' in s:
            body = '"""' + s.replace('\\', '\\\\').replace('"""', '\\"\\"\\"') + '"""'
        else:
            body = json.dumps(s, ensure_ascii=False)
        return body + (f'^^{self.dt}' if self.dt else '')


def term(o, ind: int) -> str:
    pad = '    ' * ind
    if isinstance(o, I):
        return str(o)
    if isinstance(o, L):
        return o.ttl()
    if isinstance(o, (Lst, tuple)):
        return '( ' + ' '.join(term(x, ind + 1) for x in o) + ' )'
    if isinstance(o, dict):
        if not o:
            return '[ ]'
        inner = body(o, ind + 1)
        return '[\n' + inner + '\n' + pad + ']'
    raise TypeError(f'not a term: {o!r}')


def body(d: dict, ind: int) -> str:
    pad = '    ' * ind
    lines = []
    for p, objs in d.items():
        if not isinstance(objs, list) or isinstance(objs, Lst):
            objs = [objs]
        lines.append(pad + p + ' ' + (' ,\n' + pad + '    ').join(term(o, ind) for o in objs))
    return ' ;\n'.join(lines)


def subject(s: str, d: dict) -> str:
    return s + '\n' + body(d, 1) + ' .\n'


def document(prefixes: dict[str, str], subjects: list[tuple[str, dict]]) -> str:
    out = [f'@prefix {p}: <{iri}> .' for p, iri in sorted(prefixes.items())] + ['']
    for s, d in subjects:
        out.append(subject(s, d))
    return '\n'.join(out)
