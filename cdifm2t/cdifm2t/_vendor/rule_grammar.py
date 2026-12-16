"""Parser for the rule expressions in Rules: If / Then (D22 grammar of the IG template, extended by D22, D62, D66, D72 GQ-36).

Conditions (If, and the parenthesised part after `where`):
    @type contains X · PATH present · PATH absent · PATH has value V · PATH has type X (D90: some value is typed X)
    · PATH matches pattern "R" · is a literal (D62)
    · profiles A and B composed · not ( C ) · C and C · C or C · ( C )
Effects (Then), joined by `and`:
    PATHS requirement required|forbidden · PATHS cardinality m..n · PATHS values restricted to A, B
    · some item of PATH where ( C ) · every item of PATH where ( C ) · PATH has exactly n item(s) where ( C )
    · every value of PATH [where ( C )] [VALUE-PREDICATE] · count of PATH equals count of PATH · PATH equals PATH
    · PATH disjoint with PATH · PATH unique per language · a condition without top-level `or` (e.g. PATH has value V)
    · PATH less than PATH · PATH at most PATH (D83 (2): every value of the first is below, or not above, every value
      of the second; SHACL sh:lessThan / sh:lessThanOrEquals)
Value predicates: is a value of PATH · matches pattern "R" · not ( P ) · is in scheme <IRI> (D72 GQ-36)
    · is between a and b · is at least a · is at most b (D66) · is an IRI in namespace <IRI> (D83 (5): the value is
      an IRI that starts with the namespace IRI)
Values: "string" · CURIE · number · <IRI> · true | false (D87).
Paths: STEP ( / STEP )* with STEP = CURIE | this | ( inverse of PATH ) | ( one or more of PATH ) (D90: the transitive
    closure, SHACL sh:oneOrMorePath, SPARQL (PATH)+; graph-only, like inverse).

Semantics (D84 (3)):
    · appliesTo is the UML class: the rule goes into that class's schema entry and shape and is copied into every
      subclass's (D16 copy-down); a context class's shape is reached by sh:node, so its rules fire where its nodes occur.
    · each step is resolved against the model; a step through an ordered property reaches the list members or the plain
      values (D85 (B): @list items or array items; SHACL P/rdf:rest*/rdf:first | P).
    · `every value of PATH where ( C )` without a value predicate asserts C for every value; with a value predicate the
      where clause is a filter and the predicate is asserted for the values it keeps.
    · the kind is informative; the meaning comes from If / Then / Properties (at-least-one-of = anyOf required,
      exactly-one-of = oneOf, mutually-exclusive = not both, restrict-values and consistency = Then;
      scope (D90) = Then says which nodes belong to the class: the generators narrow its target to them and do not check
      it as a constraint).
    · `profiles A and B composed` is evaluated when an entry point is generated: true if its composition holds both.
    · a condition used as an effect may not have a top-level `or` (put it in parentheses).

parse_condition / parse_effect return a small AST of tuples; symbols() lists the CURIEs used, by role, so the checks can
resolve them against the workbook. Errors raise GrammarError with the position.
"""
from __future__ import annotations
import re

TOKEN = re.compile(r'''
    (?P<ws>\s+)
  | (?P<string>"(?:[^"\\]|\\.)*")
  | (?P<iri><[^<>\s]+>)
  | (?P<card>\d+\.\.(?:\d+|\*))
  | (?P<number>-?\d+(?:\.\d+)?)
  | (?P<atype>@type)
  | (?P<curie>[A-Za-z][A-Za-z0-9_-]*:[A-Za-z_][A-Za-z0-9_.-]*)
  | (?P<word>[A-Za-z][A-Za-z0-9]*)
  | (?P<punct>[(),/])
''', re.X)


class GrammarError(ValueError):
    pass


def tokenize(text: str) -> list[tuple[str, str, int]]:
    out, i = [], 0
    while i < len(text):
        m = TOKEN.match(text, i)
        if not m:
            raise GrammarError(f'unexpected character {text[i]!r} at {i}')
        if m.lastgroup != 'ws':
            out.append((m.lastgroup, m.group(), i))
        i = m.end()
    return out


class Parser:
    def __init__(self, text: str):
        self.text, self.toks, self.i = text, tokenize(text), 0

    # -- token helpers
    def peek(self, k: int = 0):
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else ('eof', '', len(self.text))

    def at(self, *words: str) -> bool:
        return all(self.peek(k)[0] in ('word', 'punct') and self.peek(k)[1] == w for k, w in enumerate(words))

    def take(self, kind: str | None = None, value: str | None = None):
        t = self.peek()
        if (kind and t[0] != kind) or (value is not None and t[1] != value):
            want = value or kind
            raise GrammarError(f'expected {want!r} at {t[2]}, found {t[1] or "end of text"!r}')
        self.i += 1
        return t

    def words(self, *ws: str):
        for w in ws:
            self.take(value=w)

    def done(self):
        if self.peek()[0] != 'eof':
            t = self.peek()
            raise GrammarError(f'unexpected {t[1]!r} at {t[2]}')

    # -- paths
    def path(self):
        steps = [self.step()]
        while self.at('/'):
            self.take(); steps.append(self.step())
        return ('path', steps)

    def step(self):
        t = self.peek()
        if t[0] == 'curie':
            self.take(); return ('prop', t[1])
        if self.at('this'):
            self.take(); return ('this',)
        if self.at('(', 'inverse', 'of'):
            self.words('(', 'inverse', 'of'); p = self.path(); self.take(value=')'); return ('inverse', p)
        if self.at('(', 'one', 'or', 'more', 'of'):                                           # D90
            self.words('(', 'one', 'or', 'more', 'of'); p = self.path(); self.take(value=')'); return ('oneOrMore', p)
        raise GrammarError(f'expected a property path at {t[2]}, found {t[1] or "end of text"!r}')

    def at_path(self) -> bool:
        return self.peek()[0] == 'curie' or self.at('this') or self.at('(', 'inverse') or self.at('(', 'one', 'or', 'more')

    def value(self):
        t = self.peek()
        if t[0] in ('string', 'curie', 'number', 'iri'):
            self.take(); return (t[0], t[1])
        if t[0] == 'word' and t[1] in ('true', 'false'):                 # D87: boolean literals (TabularTextDataSet, R-DD-14)
            self.take(); return ('boolean', t[1])
        raise GrammarError(f'expected a value at {t[2]}, found {t[1] or "end of text"!r}')

    def number(self):
        return float(self.take('number')[1])

    # -- conditions
    def condition(self):
        left = self.cond_and()
        while self.at('or'):
            self.take(); left = ('or', left, self.cond_and())
        return left

    def cond_and(self):
        left = self.cond_atom()
        while self.at('and'):
            self.take(); left = ('and', left, self.cond_atom())
        return left

    def cond_atom(self):
        if self.at('not'):
            self.take(); self.take(value='('); c = self.condition(); self.take(value=')'); return ('not', c)
        if self.at('(') and not self.at('(', 'inverse') and not self.at('(', 'one', 'or', 'more'):
            self.take(); c = self.condition(); self.take(value=')'); return c
        if self.at('profiles'):
            self.take(); a = self.take('word')[1]; self.take(value='and'); b = self.take('word')[1]; self.take(value='composed')
            return ('composed', a, b)
        if self.at('is', 'a', 'literal'):
            self.words('is', 'a', 'literal'); return ('literal',)
        if self.peek()[0] == 'atype':
            self.take(); self.take(value='contains'); return ('typeContains', self.take('curie')[1])
        p = self.path()
        return self.path_predicate(p)

    def path_predicate(self, p):
        if self.at('present'):
            self.take(); return ('present', p)
        if self.at('absent'):
            self.take(); return ('absent', p)
        if self.at('has', 'value'):
            self.words('has', 'value'); return ('hasValue', p, self.value())
        if self.at('has', 'type'):                                                           # D90
            self.words('has', 'type'); return ('hasType', p, self.take('curie')[1])
        if self.at('matches', 'pattern'):
            self.words('matches', 'pattern'); return ('matches', p, self.take('string')[1])
        t = self.peek()
        raise GrammarError(f'expected present, absent, has value, has type or matches pattern at {t[2]}, found {t[1] or "end of text"!r}')

    def where(self):
        self.take(value='where'); self.take(value='('); c = self.condition(); self.take(value=')'); return c

    # -- effects
    def effects(self):
        out = [self.effect()]
        while self.at('and'):
            self.take(); out.append(self.effect())
        return ('effects', out)

    def effect(self):
        if self.at('some', 'item', 'of') or self.at('every', 'item', 'of'):
            q = self.take()[1]; self.words('item', 'of'); p = self.path(); return ('items', q, p, self.where())
        if self.at('every', 'value', 'of'):
            self.words('every', 'value', 'of'); p = self.path()
            filt = self.where() if self.at('where') else None
            pred = self.value_predicate() if self.at_value_predicate() else None
            if filt is None and pred is None:
                raise GrammarError(f'every value of …: a where clause or a value predicate is needed at {self.peek()[2]}')
            return ('values', p, filt, pred)
        if self.at('count', 'of'):
            self.words('count', 'of'); a = self.path(); self.words('equals', 'count', 'of'); return ('countEquals', a, self.path())
        if self.at('not') or (self.at('(') and not self.at('(', 'inverse') and not self.at('(', 'one', 'or', 'more')) or self.at('profiles') or self.peek()[0] == 'atype' or self.at('is', 'a', 'literal'):
            return ('holds', self.cond_atom())
        paths = [self.path()]
        while self.at(','):
            self.take(); paths.append(self.path())
        if self.at('requirement'):
            self.take(); r = self.take('word')[1]
            if r not in ('required', 'forbidden'):
                raise GrammarError(f'requirement must be required or forbidden, found {r!r}')
            return ('requirement', paths, r)
        if self.at('cardinality'):
            self.take(); c = self.take('card')[1]; lo, hi = c.split('..')
            if hi != '*' and int(hi) < int(lo):
                raise GrammarError(f'empty cardinality {c}')
            return ('cardinality', paths, c)
        if self.at('values', 'restricted', 'to'):
            self.words('values', 'restricted', 'to'); vs = [self.take('curie')[1]]
            while self.at(','):
                self.take(); vs.append(self.take('curie')[1])
            return ('restrictedTo', paths, vs)
        if len(paths) > 1:
            raise GrammarError(f'a list of properties needs requirement, cardinality or values restricted to at {self.peek()[2]}')
        p = paths[0]
        if self.at('has', 'exactly'):
            self.words('has', 'exactly'); n = int(self.take('number')[1])
            if not (self.at('items') or self.at('item')):
                raise GrammarError(f'expected items at {self.peek()[2]}')
            self.take(); return ('exactly', p, n, self.where())
        if self.at('equals'):
            self.take(); return ('equals', p, self.path())
        if self.at('disjoint', 'with'):
            self.words('disjoint', 'with'); return ('disjoint', p, self.path())
        if self.at('less', 'than'):                                                          # D83 (2)
            self.words('less', 'than'); return ('lessThan', p, self.path())
        if self.at('at', 'most'):
            self.words('at', 'most'); return ('atMostPath', p, self.path())
        if self.at('unique', 'per', 'language'):
            self.words('unique', 'per', 'language'); return ('uniqueLang', p)
        return ('holds', self.path_predicate(p))

    def at_value_predicate(self) -> bool:
        return self.at('is') or self.at('matches') or self.at('not')

    def value_predicate(self):
        if self.at('not'):
            self.take(); self.take(value='('); p = self.value_predicate(); self.take(value=')'); return ('not', p)
        if self.at('matches', 'pattern'):
            self.words('matches', 'pattern'); return ('matches', self.take('string')[1])
        if self.at('is', 'a', 'value', 'of'):
            self.words('is', 'a', 'value', 'of'); return ('valueOf', self.path())
        if self.at('is', 'in', 'scheme'):
            self.words('is', 'in', 'scheme'); return ('inScheme', self.take('iri')[1])
        if self.at('is', 'an', 'IRI', 'in', 'namespace'):                                     # D83 (5)
            self.words('is', 'an', 'IRI', 'in', 'namespace'); return ('inNamespace', self.take('iri')[1])
        if self.at('is', 'between'):
            self.words('is', 'between'); a = self.number(); self.take(value='and'); b = self.number()
            if b < a:
                raise GrammarError(f'empty range {a} .. {b}')
            return ('between', a, b)
        if self.at('is', 'at', 'least'):
            self.words('is', 'at', 'least'); return ('atLeast', self.number())
        if self.at('is', 'at', 'most'):
            self.words('is', 'at', 'most'); return ('atMost', self.number())
        t = self.peek()
        raise GrammarError(f'expected a value predicate at {t[2]}, found {t[1] or "end of text"!r}')


def parse_condition(text: str):
    p = Parser(text); c = p.condition(); p.done(); return c


def parse_effect(text: str):
    p = Parser(text); e = p.effects(); p.done(); return e


def parse_group(text: str) -> list[list[str]]:
    """Properties (group kinds): 'a, b, c' -> [[a], [b], [c]]; '(a or b), (c or d)' -> [[a, b], [c, d]]."""
    out = []
    for part in _split_top(text):
        part = part.strip()
        if part.startswith('(') and part.endswith(')'):
            alts = [x.strip() for x in part[1:-1].split(' or ')]
        else:
            alts = [part]
        for a in alts:
            if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*:[A-Za-z_][A-Za-z0-9_.-]*', a):
                raise GrammarError(f'not a property CURIE: {a!r}')
        out.append(alts)
    if not out:
        raise GrammarError('empty group')
    return out


def _split_top(text: str) -> list[str]:
    out, depth, cur = [], 0, ''
    for ch in text:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return out


def symbols(node, out: dict | None = None) -> dict[str, set]:
    """CURIEs used in an AST by role: property (path steps), class (@type contains, values restricted to), profile, value."""
    out = out if out is not None else {'property': set(), 'class': set(), 'profile': set(), 'value': set()}
    if isinstance(node, tuple):
        tag = node[0] if node and isinstance(node[0], str) else None
        if tag == 'prop':
            out['property'].add(node[1]); return out
        if tag == 'typeContains':
            out['class'].add(node[1]); return out
        if tag == 'hasType':
            symbols(node[1], out); out['class'].add(node[2]); return out
        if tag == 'restrictedTo':
            for p in node[1]:
                symbols(p, out)
            out['class'].update(node[2]); return out
        if tag == 'composed':
            out['profile'].update(node[1:]); return out
        if tag == 'hasValue':
            symbols(node[1], out)
            if node[2][0] == 'curie':
                out['value'].add(node[2][1])
            return out
        for x in node[1:] if tag else node:
            symbols(x, out)
    elif isinstance(node, list):
        for x in node:
            symbols(x, out)
    return out


def patterns_in(node) -> list[str]:
    """The regex strings used in `matches pattern` (unquoted), for compilation checks."""
    out = []
    if isinstance(node, tuple):
        if node and node[0] == 'matches':
            out.append(_unquote(node[-1]))
        for x in node[1:]:
            out += patterns_in(x)
    elif isinstance(node, list):
        for x in node:
            out += patterns_in(x)
    return out


def _unquote(s: str) -> str:
    return s[1:-1].replace('\\"', '"') if s.startswith('"') else s
