"""Rule AST -> the data form the Pydantic runtime interprets (PY-06, RT-09).

Paths are resolved against the model at generation time, so the runtime needs no model: a path becomes
('path', this, ((key, ordered), ...)); CURIE and IRI values become all their forms (RT-05). Inverse paths and
`is a value of` (valueOf), `one or more of` and `has type` (D90) stay graph-only (RT-09): the construct raises
GraphOnly.
"""
from __future__ import annotations

from typing import Any

from ..model import Model, Rule
from ..rules import JsonRules, _num, _unq, resolve_path


class GraphOnly(Exception):
    """A construct only SHACL can check on the RDF graph."""


class Compiler:
    def __init__(self, m: Model):
        self.m = m
        self.forms = JsonRules(m).forms

    def path(self, ast: Any, cls: list[str]) -> tuple[tuple[Any, ...], list[str], Any]:
        p, nxt = resolve_path(self.m, cls, ast)
        if any(s.inverse for s in p.steps):
            raise GraphOnly('inverse path')
        if any(s.one_or_more for s in p.steps):
            raise GraphOnly('one or more of')                           # D90
        return ('path', p.this, tuple((s.key, s.ordered) for s in p.steps)), nxt, p

    def tv_forms(self, curie: str) -> tuple[str, ...]:
        c = self.m.classifier_by_curie(curie)
        tv = c.type_values[0] if c and c.type_values else curie
        return tuple(self.forms(tv))

    def value(self, v: tuple[str, str], literal: bool) -> tuple[Any, ...]:
        kind, x = v
        if kind in ('iri', 'curie') and not literal:
            return ('id', tuple(self.forms(x[1:-1] if kind == 'iri' else x)))
        if kind == 'number':
            return ('lit', _num(float(x)))
        if kind == 'string':
            return ('lit', x[1:-1].replace('\\"', '"'))
        if kind == 'boolean':                                            # RT-05: a JSON boolean, not a string (D87)
            return ('lit', x == 'true')
        return ('lit', x)

    def cond(self, ast: Any, cls: list[str]) -> tuple[Any, ...]:
        k = ast[0]
        if k in ('and', 'or'):
            return (k, self.cond(ast[1], cls), self.cond(ast[2], cls))
        if k == 'not':
            return ('not', self.cond(ast[1], cls))
        if k == 'literal':
            return ('literal',)
        if k == 'typeContains':
            return ('type', tuple(self.forms(ast[1])))
        if k == 'composed':
            return ('true',)
        path, _, p = self.path(ast[1], cls)
        if k in ('present', 'absent'):
            return (k, path)
        if k == 'hasValue':
            last = p.steps[-1]
            return ('hasValue', path, self.value(ast[2], last.literal and not last.reference))
        if k == 'matches':
            return ('matches', path, _unq(ast[2]))
        if k == 'hasType':
            raise GraphOnly('has type')                                 # D90
        raise ValueError(k)

    def pred(self, ast: Any) -> tuple[Any, ...]:
        k = ast[0]
        if k == 'not':
            return ('not', self.pred(ast[1]))
        if k == 'matches':
            return ('matches', _unq(ast[1]))
        if k == 'between':
            return ('between', _num(ast[1]), _num(ast[2]))
        if k in ('atLeast', 'atMost'):
            return (k, _num(ast[1]))
        if k == 'inNamespace':
            return ('inNamespace', tuple(self.forms(ast[1][1:-1])))
        if k == 'inScheme':
            return ('inScheme', tuple(self.forms(ast[1][1:-1] if ast[1].startswith('<') else ast[1])))
        if k == 'valueOf':
            raise GraphOnly('is a value of')
        raise ValueError(k)

    def effect(self, ast: Any, cls: list[str], dropped: list[str]) -> tuple[Any, ...]:
        k = ast[0]
        if k == 'effects':
            parts = []
            for e in ast[1]:
                try:
                    parts.append(self.effect(e, cls, dropped))
                except GraphOnly as g:
                    dropped.append(str(g))
            if not parts:
                raise GraphOnly(', '.join(dropped))
            return parts[0] if len(parts) == 1 else ('all', tuple(parts))
        if k == 'holds':
            return ('holds', self.cond(ast[1], cls))
        if k == 'requirement':
            return ('requirement', tuple(self.path(p, cls)[0] for p in ast[1]), ast[2] == 'required')
        if k == 'cardinality':
            lo, hi = ast[2].split('..')
            return ('cardinality', tuple(self.path(p, cls)[0] for p in ast[1]), int(lo), None if hi == '*' else int(hi))
        if k == 'restrictedTo':
            forms = tuple(f for c in ast[2] for f in self.tv_forms(c))
            return ('restrictedTo', tuple(self.path(p, cls)[0] for p in ast[1]), forms)
        if k == 'items':
            path, nxt, _ = self.path(ast[2], cls)
            return ('items', 'some' if ast[1] == 'some' else 'every', path, self.cond(ast[3], nxt))
        if k == 'exactly':
            path, nxt, _ = self.path(ast[1], cls)
            return ('exactly', path, ast[2], self.cond(ast[3], nxt))
        if k == 'values':
            path, nxt, _ = self.path(ast[1], cls)
            return ('values', path, None if ast[2] is None else self.cond(ast[2], nxt),
                    None if ast[3] is None else self.pred(ast[3]))
        if k == 'countEquals':
            return ('countEquals', self.path(ast[1], cls)[0], self.path(ast[2], cls)[0])
        if k in ('equals', 'disjoint', 'lessThan', 'atMostPath'):
            return ('compare', k, self.path(ast[1], cls)[0], self.path(ast[2], cls)[0])
        if k == 'uniqueLang':
            return ('uniqueLang', self.path(ast[1], cls)[0])
        raise ValueError(k)

    def rule(self, r: Rule, place: str) -> tuple[tuple[Any, ...], list[str]]:
        """('rule', name, severity, message, condition, body) and the graph-only parts left out."""
        cls = [place]
        dropped: list[str] = []
        if r.groups is not None:
            body: tuple[Any, ...] = ('group', r.kind, tuple(tuple(g) for g in r.groups))
        else:
            body = self.effect(r.effect, cls, dropped)
        c = None if r.condition is None or r.condition[0] == 'composed' else self.cond(r.condition, cls)
        return ('rule', r.name, r.severity, r.message, c, body), dropped
