"""Rule translation (spec section 6A, RT-01 to RT-12): rule AST -> JSON Schema subschema, SHACL rule shape, coverage.

AST shapes are those of the vendored rule_grammar (GEN-05). Paths are resolved against the model like properties
(IS 7.4): each step is a key; a step through an ordered property reaches the list members.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .model import Model, Rule
from .shacl import turtle as t

# ---------------------------------------------------------------------------------------------------- paths


@dataclass
class Step:
    key: str
    ordered: bool = False
    inverse: bool = False
    reference: bool = False          # the step's values may be {"@id"} references (RT-07)
    literal: bool = False            # the step's values are literals
    one_or_more: bool = False        # ( one or more of P ): the transitive closure (D90)


@dataclass
class Path:
    steps: list[Step]
    this: bool = False

    @property
    def simple(self) -> bool:
        return not self.this and not any(s.inverse or s.one_or_more for s in self.steps)


class Untranslatable(Exception):
    """A construct the target cannot express (RT-10)."""


def resolve_path(m: Model, classes: list[str], ast: Any) -> tuple[Path, list[str]]:
    """Resolve ('path', [steps]) from the given classes; returns the path and the classes its values may be."""
    assert ast[0] == 'path'
    steps: list[Step] = []
    current = list(classes)
    this = False
    for st in ast[1]:
        if st[0] == 'this':
            this = True
            continue
        if st[0] == 'inverse':
            inner, _ = resolve_path(m, [], st[1])
            for s in inner.steps:
                steps.append(Step(s.key, inverse=True, reference=True, one_or_more=s.one_or_more))
            current = []
            continue
        if st[0] == 'oneOrMore':                       # D90: one step, repeated
            inner, current = resolve_path(m, current, st[1])
            if len(inner.steps) != 1 or inner.this:
                raise Untranslatable('one or more of a path of several steps')
            inner.steps[0].one_or_more = True
            steps += inner.steps
            continue
        key = st[1]
        props = [p for c in current for p in m.classifiers[c].properties if p.key == key] if current else []
        if not props:
            props = [p for p in m.properties.values() if p.key == key]
        if not props:
            raise ValueError(f'path step {key} not found')
        nxt, ref, lit = [], False, False
        for p in props:
            for a in p.alternatives:
                k = m.classifiers[a.type].kind if a.type in m.classifiers else 'primitive'
                if k in ('ordinary', 'value', 'datatype', 'abstract'):
                    nxt.append(a.type)
                    nxt += m.subclasses(a.type)
                    ref = ref or a.embedding in ('shared', 'none')
                elif k == 'reference':
                    ref = True
                else:
                    lit = True
        steps.append(Step(key, ordered=any(p.ordered for p in props), reference=ref, literal=lit))
        current = sorted(set(nxt))
    return Path(steps, this), current


# ---------------------------------------------------------------------------------------------------- JSON Schema

RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'
REFERENCE_DEF = 'idRef'            # {"@id"}-only object (RT-07), the shared helper of JS-02
REFERENCE_SCHEMA = {'type': 'object', 'required': ['@id'], 'propertyNames': {'const': '@id'}}
LITERAL = {'anyOf': [{'type': ['string', 'number', 'boolean']}, {'type': 'object', 'required': ['@value']}]}


class JsonRules:
    """RT templates for JSON Schema."""

    def __init__(self, m: Model):
        self.m = m

    def forms(self, curie_or_iri: str) -> list[str]:
        """A CURIE and its expanded IRI (RT-05)."""
        m = self.m
        if curie_or_iri.startswith('http'):
            out = [curie_or_iri]
            for p, n in m.prefixes.items():
                if curie_or_iri.startswith(n):
                    out.append(p + ':' + curie_or_iri[len(n):])
            return out
        return [curie_or_iri, m.expand(curie_or_iri)] if curie_or_iri.split(':')[0] in m.prefixes else [curie_or_iri]

    # value-level pieces
    def through(self, s: dict[str, Any], step: Step) -> dict[str, Any]:
        return {'anyOf': [{'$ref': f'#/$defs/{REFERENCE_DEF}'}, s]} if step.reference else s

    def each(self, step: Step, s: dict[str, Any]) -> dict[str, Any]:
        if step.ordered:                               # IS 5.3: {"@list"} or a plain array
            return {'properties': {step.key: {'if': {'type': 'array'}, 'then': {'items': s},
                                              'else': {'properties': {'@list': {'items': s}}}}}}
        return {'properties': {step.key: {'if': {'type': 'array'}, 'then': {'items': s}, 'else': s}}}

    def some(self, step: Step, s: dict[str, Any]) -> dict[str, Any]:
        if step.ordered:
            return {'required': [step.key], 'properties': {step.key: {'if': {'type': 'array'}, 'then': {'contains': s},
                                                                      'else': {'required': ['@list'], 'properties': {'@list': {'contains': s}}}}}}
        return {'required': [step.key], 'properties': {step.key: {'if': {'type': 'array'}, 'then': {'contains': s}, 'else': s}}}

    def present(self, step: Step) -> dict[str, Any]:
        if step.ordered:
            return {'required': [step.key], 'properties': {step.key: {'if': {'type': 'array'}, 'then': {'minItems': 1},
                                                                      'else': {'properties': {'@list': {'minItems': 1}}}}}}
        return {'required': [step.key], 'properties': {step.key: {'if': {'type': 'array'}, 'then': {'minItems': 1}}}}

    def along(self, path: Path, final: dict[str, Any] | None, quant: str, last: str = 'value') -> dict[str, Any]:
        """Apply a check at the end of a path: `some` (existential) or `each` (universal) at every step; non-final
        steps step into nodes and let references through (RT-07). `last='present'` checks presence of the last step."""
        if not path.simple:
            raise Untranslatable('inverse path, one or more of, or this')
        steps = path.steps
        if last == 'present':
            inner: dict[str, Any] = self.present(steps[-1])
            rest = steps[:-1]
        else:
            assert final is not None
            inner = (self.some if quant == 'some' else self.each)(steps[-1], final)
            rest = steps[:-1]
        for st in reversed(rest):
            inner = (self.some if quant == 'some' else self.each)(st, self.through(inner, st))
        return inner

    def type_contains(self, x: str) -> dict[str, Any]:
        f = self.forms(x)
        return {'required': ['@type'], 'properties': {'@type': {'if': {'type': 'array'}, 'then': {'contains': {'enum': f}},
                                                               'else': {'enum': f}}}}

    def value_eq(self, value: tuple[str, str], step: Step) -> dict[str, Any]:
        kind, v = value
        if kind in ('iri', 'curie') and not step.literal:
            iri_v = v[1:-1] if kind == 'iri' else v
            return {'type': 'object', 'required': ['@id'], 'properties': {'@id': {'enum': self.forms(iri_v)}}}
        if kind == 'number':
            n = float(v)
            c: Any = int(n) if n.is_integer() else n
        elif kind == 'boolean':                                          # RT-05: a JSON boolean, not a string (D87)
            c = v == 'true'
        else:
            c = v[1:-1].replace('\\"', '"') if kind == 'string' else v
        return {'anyOf': [{'const': c}, {'type': 'object', 'required': ['@value'], 'properties': {'@value': {'const': c}}}]}

    @staticmethod
    def on_value(c: dict[str, Any]) -> dict[str, Any]:
        return {'if': {'type': 'object'}, 'then': {'properties': {'@value': c}}, 'else': c}

    # grammar
    def cond(self, ast: Any, cls: list[str]) -> dict[str, Any]:
        k = ast[0]
        if k == 'and':
            return {'allOf': [self.cond(ast[1], cls), self.cond(ast[2], cls)]}
        if k == 'or':
            return {'anyOf': [self.cond(ast[1], cls), self.cond(ast[2], cls)]}
        if k == 'not':
            return {'not': self.cond(ast[1], cls)}
        if k == 'literal':
            return LITERAL
        if k == 'typeContains':
            return self.type_contains(ast[1])
        if k == 'composed':
            return {}                                  # decided at placement (RT-04)
        path, _ = resolve_path(self.m, cls, ast[1])
        if k == 'present':
            return self.along(path, None, 'some', last='present')
        if k == 'absent':
            return {'not': self.along(path, None, 'some', last='present')}
        if k == 'hasValue':
            return self.along(path, self.value_eq(ast[2], path.steps[-1]), 'some')
        if k == 'matches':
            return self.along(path, self.on_value({'pattern': _unq(ast[2])}), 'each')
        raise Untranslatable(k)                        # hasType: graph-only (D90)

    def pred(self, ast: Any) -> dict[str, Any]:
        k = ast[0]
        if k == 'not':
            return {'not': self.pred(ast[1])}
        if k == 'matches':
            return self.on_value({'pattern': _unq(ast[1])})
        if k == 'between':
            return self.on_value({'minimum': _num(ast[1]), 'maximum': _num(ast[2])})
        if k == 'atLeast':
            return self.on_value({'minimum': _num(ast[1])})
        if k == 'atMost':
            return self.on_value({'maximum': _num(ast[1])})
        if k == 'inNamespace':
            pat = '^' + _re_escape(ast[1][1:-1])
            return {'if': {'type': 'object'}, 'then': {'properties': {'@id': {'pattern': pat}}, 'required': ['@id']}, 'else': {'pattern': pat}}
        raise Untranslatable(k)                        # valueOf, inScheme

    def effect(self, ast: Any, cls: list[str]) -> dict[str, Any]:
        k = ast[0]
        if k == 'effects':
            parts = [self.effect(e, cls) for e in ast[1]]
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if k == 'holds':
            return self.cond(ast[1], cls)
        if k == 'requirement':
            parts = []
            for p in ast[1]:
                path, _ = resolve_path(self.m, cls, p)
                pres = self.along(path, None, 'some', last='present')
                parts.append(pres if ast[2] == 'required' else {'not': pres})
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if k == 'cardinality':
            lo_s, hi_s = ast[2].split('..')
            lo, hi = int(lo_s), (None if hi_s == '*' else int(hi_s))
            parts = []
            for p in ast[1]:
                path, _ = resolve_path(self.m, cls, p)
                if len(path.steps) != 1 or not path.simple:
                    raise Untranslatable('cardinality on a long path')
                st = path.steps[0]
                arr: dict[str, Any] = {'minItems': lo} if lo else {}
                if hi is not None:
                    arr['maxItems'] = hi
                single: dict[str, Any] | bool = {} if lo <= 1 and (hi is None or hi >= 1) else False
                s: dict[str, Any] = {'properties': {st.key: {'if': {'type': 'array'}, 'then': arr, 'else': single}}}
                if lo >= 1:
                    s['required'] = [st.key]
                parts.append(s)
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if k == 'restrictedTo':
            parts = []
            for p in ast[1]:
                path, _ = resolve_path(self.m, cls, p)
                allowed = {'anyOf': [self.type_contains(self._tv(c)) for c in ast[2]]}
                parts.append(self.along(path, self.through(allowed, path.steps[-1]), 'each'))
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if k == 'items':
            path, nxt = resolve_path(self.m, cls, ast[2])
            c = self.through(self.cond(ast[3], nxt), path.steps[-1])
            return self.along(path, c, 'some' if ast[1] == 'some' else 'each')
        if k == 'exactly':
            path, nxt = resolve_path(self.m, cls, ast[1])
            if len(path.steps) != 1 or not path.simple:
                raise Untranslatable('exactly on a long path')
            st, n, c = path.steps[0], ast[2], self.cond(ast[3], nxt)
            arr = {'contains': c, 'minContains': n, 'maxContains': n}
            if st.ordered:
                body: dict[str, Any] = {'if': {'type': 'array'}, 'then': arr, 'else': {'properties': {'@list': arr}}}
            else:
                body = {'if': {'type': 'array'}, 'then': arr, 'else': c if n == 1 else ({'not': c} if n == 0 else False)}
            out: dict[str, Any] = {'properties': {st.key: body}}
            if n >= 1:
                out['required'] = [st.key]
            return out
        if k == 'values':
            path, nxt = resolve_path(self.m, cls, ast[1])
            filt, pr = ast[2], ast[3]
            if pr is None:
                return self.along(path, self.through(self.cond(filt, nxt), path.steps[-1]), 'each')
            p = self.pred(pr)
            return self.along(path, {'if': self.cond(filt, nxt), 'then': p} if filt is not None else p, 'each')
        raise Untranslatable(k)           # countEquals, equals, disjoint, lessThan, atMostPath, uniqueLang

    def _tv(self, curie: str) -> str:
        c = self.m.classifier_by_curie(curie)
        return c.type_values[0] if c and c.type_values else curie

    def group(self, r: Rule, cls: list[str]) -> dict[str, Any]:
        def pres(curie: str) -> dict[str, Any]:
            path, _ = resolve_path(self.m, cls, ('path', [('prop', curie)]))
            return self.present(path.steps[0])
        groups = r.groups or []
        gs = [pres(g[0]) if len(g) == 1 else {'anyOf': [pres(x) for x in g]} for g in groups]
        if r.kind == 'at-least-one-of':
            return {'anyOf': [pres(x) for g in groups for x in g]}
        if r.kind == 'exactly-one-of':
            return {'oneOf': gs}
        if r.kind == 'mutually-exclusive':
            pairs = [{'allOf': [gs[i], gs[j]]} for i in range(len(gs)) for j in range(i + 1, len(gs))]
            return {'not': pairs[0] if len(pairs) == 1 else {'anyOf': pairs}}
        raise Untranslatable(r.kind)

    def rule(self, r: Rule, place: str) -> dict[str, Any]:
        """The rule's subschema for a class entry (RT-01, RT-02); raises Untranslatable (RT-10)."""
        cls = [place]
        if r.groups is not None:
            body = self.group(r, cls)
        else:
            body = self.effect(r.effect, cls)
        if r.condition is not None and r.condition[0] != 'composed':
            return {'if': self.cond(r.condition, cls), 'then': body}
        return body


# ---------------------------------------------------------------------------------------------------- SHACL


@dataclass
class ShaclRule:
    name: str
    target: str                           # target pairs text, e.g. 'sh:targetClass schema:Dataset'
    body: list[tuple[str, str]] = field(default_factory=list)


class ShaclRules:
    """RT templates for SHACL. Constraint builders return (predicate, object) pairs for a node shape."""

    def __init__(self, m: Model, sm: str = ''):
        self.m = m
        self.sm: list[tuple[str, str]] = []      # severity/message pairs injected into top-level property shapes (RT-03)

    def spath(self, path: Path) -> str:
        """SHACL property path; an ordered step reaches the members; an inverse step is sh:inversePath."""
        parts = []
        for s in path.steps:
            if s.ordered and not s.inverse:            # IS 5.3: list members or plain values
                p = t.bnode([('sh:alternativePath', t.lst([t.lst([s.key, '[ sh:zeroOrMorePath rdf:rest ]', 'rdf:first']), s.key]))])
            else:
                p = s.key
            if s.one_or_more:                          # D90
                p = t.bnode([('sh:oneOrMorePath', p)])
            if s.inverse:
                p = t.bnode([('sh:inversePath', p)])
            parts.append(p)
        return parts[0] if len(parts) == 1 else t.lst(parts)

    def qpath(self, path: Path) -> str:
        """SPARQL property path with full IRIs (no prefix declarations needed)."""
        rest_first = f'/<{RDF}rest>*/<{RDF}first>'
        out = []
        for s in path.steps:
            k = f'<{self.m.expand(s.key)}>'
            p = f'({k}{rest_first}|{k})' if s.ordered and not s.inverse else k
            if s.one_or_more:                          # D90
                p = f'({p})+'
            out.append(('^' if s.inverse else '') + p)
        return '/'.join(out)

    def prop(self, path: Path, pairs: list[tuple[str, str]], top: bool) -> tuple[str, str]:
        return ('sh:property', t.bnode((self.sm if top else []) + [('sh:path', self.spath(path))] + pairs))

    def term(self, value: tuple[str, str], literal: bool) -> str:
        kind, v = value
        if kind == 'iri':
            return v
        if kind == 'curie':
            return v if not literal else t.lit(v)
        if kind == 'string':
            return t.lit(v[1:-1].replace('\\"', '"'))
        return v                                                         # number, or boolean true / false: Turtle literals (RT-05)

    def node(self, pairs: list[tuple[str, str]]) -> str:
        return t.bnode(pairs)

    def cond(self, ast: Any, cls: list[str], top: bool) -> list[tuple[str, str]]:
        k = ast[0]
        if k == 'and':
            return [('sh:and', t.lst([self.node(self.cond(ast[1], cls, False)), self.node(self.cond(ast[2], cls, False))]))]
        if k == 'or':
            return [('sh:or', t.lst([self.node(self.cond(ast[1], cls, False)), self.node(self.cond(ast[2], cls, False))]))]
        if k == 'not':
            return [('sh:not', self.node(self.cond(ast[1], cls, False)))]
        if k == 'literal':
            return [('sh:nodeKind', 'sh:Literal')]
        if k == 'typeContains':
            return [('sh:property', t.bnode([('sh:path', 'rdf:type'), ('sh:hasValue', ast[1])]))]
        if k == 'composed':
            return []
        path, _ = resolve_path(self.m, cls, ast[1])
        if path.this:
            raise Untranslatable('this')
        if k == 'present':
            return [self.prop(path, [('sh:minCount', '1')], top)]
        if k == 'absent':
            return [self.prop(path, [('sh:maxCount', '0')], top)]
        if k == 'hasValue':
            return [self.prop(path, [('sh:hasValue', self.term(ast[2], path.steps[-1].literal and not path.steps[-1].reference))], top)]
        if k == 'matches':
            return [self.prop(path, [('sh:pattern', t.lit(_unq(ast[2])))], top)]
        if k == 'hasType':                             # D90: some value is typed X
            return [self.prop(path, [('sh:qualifiedValueShape', t.bnode([('sh:class', ast[2])])), ('sh:qualifiedMinCount', '1')], top)]
        raise Untranslatable(k)

    def sparql_cond(self, ast: Any, cls: list[str]) -> str:
        """A condition as SPARQL filters on ?this (D90: a scope rule narrows a SPARQL target)."""
        if ast[0] == 'and':
            return self.sparql_cond(ast[1], cls) + ' ' + self.sparql_cond(ast[2], cls)
        if ast[0] == 'not':
            return f'FILTER NOT EXISTS {{ {self.sparql_pattern(ast[1], cls)} }}'
        return f'FILTER EXISTS {{ {self.sparql_pattern(ast, cls)} }}'

    def sparql_pattern(self, ast: Any, cls: list[str]) -> str:
        k = ast[0]
        if k == 'typeContains':
            return f'?this a <{self.m.expand(ast[1])}> .'
        if k in ('present', 'hasType'):
            path, _ = resolve_path(self.m, cls, ast[1])
            typed = f' ?v a <{self.m.expand(ast[2])}> .' if k == 'hasType' else ''
            return f'?this {self.qpath(path)} ?v .{typed}'
        raise Untranslatable(f'{k} in a scope')

    def pred(self, ast: Any) -> list[tuple[str, str]]:
        k = ast[0]
        if k == 'not':
            return [('sh:not', self.node(self.pred(ast[1])))]
        if k == 'matches':
            return [('sh:pattern', t.lit(_unq(ast[1])))]
        if k == 'between':
            return [('sh:minInclusive', _lit_num(ast[1])), ('sh:maxInclusive', _lit_num(ast[2]))]
        if k == 'atLeast':
            return [('sh:minInclusive', _lit_num(ast[1]))]
        if k == 'atMost':
            return [('sh:maxInclusive', _lit_num(ast[1]))]
        if k == 'inScheme':
            return [('sh:node', t.bnode([('sh:property', t.bnode([('sh:path', 'skos:inScheme'), ('sh:hasValue', ast[1])]))]))]
        if k == 'inNamespace':
            return [('sh:nodeKind', 'sh:IRI'), ('sh:pattern', t.lit('^' + _re_escape(ast[1][1:-1])))]
        raise Untranslatable(k)                        # valueOf needs SPARQL (handled by the effect)

    def sparql(self, select: str, msg: str) -> tuple[str, str]:
        return ('sh:sparql', t.bnode([('a', 'sh:SPARQLConstraint'), ('sh:message', t.lit(msg)), ('sh:select', '"""' + select + '"""')]))

    def effect(self, ast: Any, cls: list[str], msg: str, top: bool = True) -> list[tuple[str, str]]:
        k = ast[0]
        if k == 'effects':
            out: list[tuple[str, str]] = []
            for e in ast[1]:
                out += self.effect(e, cls, msg, top)
            return out
        if k == 'holds':
            return self.cond(ast[1], cls, top)
        if k in ('requirement', 'cardinality', 'restrictedTo'):
            out = []
            for p in ast[1]:
                path, _ = resolve_path(self.m, cls, p)
                if k == 'requirement':
                    pairs = [('sh:minCount', '1')] if ast[2] == 'required' else [('sh:maxCount', '0')]
                elif k == 'cardinality':
                    lo, hi = ast[2].split('..')
                    pairs = ([('sh:minCount', lo)] if lo != '0' else []) + ([('sh:maxCount', hi)] if hi != '*' else [])
                else:
                    pairs = [('sh:or', t.lst(t.bnode([('sh:class', self._tv(c))]) for c in ast[2]))]
                out.append(self.prop(path, pairs, top))
            return out
        if k == 'items':
            path, nxt = resolve_path(self.m, cls, ast[2])
            c = self.node(self.cond(ast[3], nxt, False))
            if ast[1] == 'some':
                return [self.prop(path, [('sh:qualifiedMinCount', '1'), ('sh:qualifiedValueShape', c)], top)]
            return [self.prop(path, [('sh:node', c)], top)]
        if k == 'exactly':
            path, nxt = resolve_path(self.m, cls, ast[1])
            n = str(ast[2])
            return [self.prop(path, [('sh:qualifiedMinCount', n), ('sh:qualifiedMaxCount', n),
                                     ('sh:qualifiedValueShape', self.node(self.cond(ast[3], nxt, False)))], top)]
        if k == 'values':
            path, nxt = resolve_path(self.m, cls, ast[1])
            filt, pr = ast[2], ast[3]
            if pr is not None and pr[0] == 'valueOf':
                if filt is not None:
                    raise Untranslatable('valueOf with a filter')
                other, _ = resolve_path(self.m, cls, pr[1])
                return [self.sparql(f'SELECT $this ?value WHERE {{ $this {self.qpath(path)} ?value . '
                                    f'FILTER NOT EXISTS {{ $this {self.qpath(other)} ?value }} }}', msg)]
            if pr is None:
                return [self.prop(path, [('sh:node', self.node(self.cond(filt, nxt, False)))], top)]
            if filt is None:
                return [self.prop(path, self.pred(pr), top)]
            return [self.prop(path, [('sh:node', self.node([('sh:or', t.lst([self.node([('sh:not', self.node(self.cond(filt, nxt, False)))]),
                                                                              self.node(self.pred(pr))]))]))], top)]
        if k == 'countEquals':
            a, _ = resolve_path(self.m, cls, ast[1])
            b, _ = resolve_path(self.m, cls, ast[2])
            return [self.sparql(f'SELECT $this WHERE {{ OPTIONAL {{ $this {self.qpath(a)} ?a }} OPTIONAL {{ $this {self.qpath(b)} ?b }} }} '
                                'GROUP BY $this HAVING (COUNT(DISTINCT ?a) != COUNT(DISTINCT ?b))', msg)]
        if k in ('equals', 'disjoint', 'lessThan', 'atMostPath'):
            a, _ = resolve_path(self.m, cls, ast[1])
            b, _ = resolve_path(self.m, cls, ast[2])
            if b.this or a.this:
                if k == 'disjoint':
                    other = a if b.this else b
                    return [self.sparql(f'SELECT $this WHERE {{ $this {self.qpath(other)} $this . }}', msg)]
                raise Untranslatable(f'{k} with this')
            param = {'equals': 'sh:equals', 'disjoint': 'sh:disjoint', 'lessThan': 'sh:lessThan', 'atMostPath': 'sh:lessThanOrEquals'}[k]
            if len(b.steps) == 1 and not b.steps[0].inverse and not b.steps[0].ordered:
                return [self.prop(a, [(param, b.steps[0].key)], top)]
            op = {'equals': '!=', 'disjoint': '=', 'lessThan': '>=', 'atMostPath': '>'}[k]
            if k == 'equals':
                return [self.sparql(f'SELECT $this ?value WHERE {{ {{ $this {self.qpath(a)} ?value FILTER NOT EXISTS {{ $this {self.qpath(b)} ?value }} }} '
                                    f'UNION {{ $this {self.qpath(b)} ?value FILTER NOT EXISTS {{ $this {self.qpath(a)} ?value }} }} }}', msg)]
            return [self.sparql(f'SELECT $this ?value WHERE {{ $this {self.qpath(a)} ?value . $this {self.qpath(b)} ?other . '
                                f'FILTER (?value {op} ?other) }}', msg)]
        if k == 'uniqueLang':
            path, _ = resolve_path(self.m, cls, ast[1])
            return [self.prop(path, [('sh:uniqueLang', 'true')], top)]
        raise Untranslatable(k)

    def _tv(self, curie: str) -> str:
        c = self.m.classifier_by_curie(curie)
        return c.type_values[0] if c and c.type_values else curie

    def group(self, r: Rule, cls: list[str]) -> list[tuple[str, str]]:
        def pres(curie: str) -> str:
            return t.bnode([('sh:property', t.bnode([('sh:path', curie), ('sh:minCount', '1')]))])
        groups = r.groups or []
        gs = [pres(g[0]) if len(g) == 1 else t.bnode([('sh:or', t.lst(pres(x) for x in g))]) for g in groups]
        if r.kind == 'at-least-one-of':
            return [('sh:or', t.lst(pres(x) for g in groups for x in g))]
        if r.kind == 'exactly-one-of':
            return [('sh:xone', t.lst(gs))]
        if r.kind == 'mutually-exclusive':
            pairs = [t.bnode([('sh:and', t.lst([gs[i], gs[j]]))]) for i in range(len(gs)) for j in range(i + 1, len(gs))]
            return [('sh:not', pairs[0] if len(pairs) == 1 else t.bnode([('sh:or', t.lst(pairs))]))]
        raise Untranslatable(r.kind)

    def rule(self, r: Rule, place: str, severity: str) -> list[tuple[str, str]]:
        """Constraint pairs of the rule shape on one class (RT-02, RT-03)."""
        sev = 'sh:Warning' if severity == 'warning' else 'sh:Violation'
        self.sm = [('sh:severity', sev), ('sh:message', t.lit(r.message))]
        cls = [place]
        if r.groups is not None:
            body = self.group(r, cls)
        else:
            cond_needed = r.condition is not None and r.condition[0] != 'composed'
            body = self.effect(r.effect, cls, r.message, top=not cond_needed)
            if cond_needed:
                if any(p == 'sh:sparql' for p, _ in body):
                    raise Untranslatable('conditional SPARQL rule')
                body = [('sh:or', t.lst([t.bnode([('sh:not', t.bnode(self.cond(r.condition, cls, False)))]), t.bnode(body)]))]
        return body


# ---------------------------------------------------------------------------------------------------- helpers

def _unq(s: str) -> str:
    return s[1:-1].replace('\\"', '"') if s.startswith('"') else s


def _num(x: float) -> int | float:
    return int(x) if float(x).is_integer() else float(x)


def _lit_num(x: float) -> str:
    return str(_num(x))


def _re_escape(s: str) -> str:
    out = []
    for ch in s:
        out.append('\\' + ch if ch in '.^$*+?()[]{}|\\' else ch)
    return ''.join(out)
