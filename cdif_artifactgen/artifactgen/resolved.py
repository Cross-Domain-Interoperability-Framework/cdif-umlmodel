"""The resolved model (artifact specification, section 3) as a typed, read-only view over the loaded Workbook.

This module is the experiment the bundle README asks for: a stable interface between the workbook resolution
(generator/load.py) and the artifact writers. The writers import nothing from generator/ except through this module.

Everything here is already resolved:
  classes       role (ordinary, context, value, datatype, langString, reference, abstract, union, enumeration),
                Type values (D40), identity (D38, D76 (6)), co-types (D18, D58), flattened properties (D16)
  properties    CURIE, JSON key and IRI (D41 (4)), multiplicity, ordered (D35), the flattened value alternatives with
                their embedding (U7, D19, D47), default (D72 GQ-05)
  profiles      conformsTo, roots, repeated-value form (D66), dependencies (D57), own selection with the subclass
                expansion (D72 GQ-29) and the narrowings in place of the Universe properties (D75 (3), D78)
  rules         workbook rules, recommended rules (D56), range rules (D66), conformance rules (D78 (5)), each parsed by
                the CDIF rule grammar (D22, D84 (3)) and with its message (D83 (7))
  documentation the five parts per element (D26, D79), see docs.py
"""
from __future__ import annotations
import os, re, sys
from dataclasses import dataclass, field
from functools import cached_property

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from generator.load import Workbook, card, INF, local, prefix, PRIMITIVES, LEXICAL, LEXICAL_PATTERNS  # noqa: E402
from generator import rule_grammar as G  # noqa: E402
from generator.names import profile_code, rule_attr, rec_attr, conformance_attr, range_attr  # noqa: E402
from generator.divergence.entrypoints import json_key  # noqa: E402

BACK_LINKS = ('schema:about', 'skos:inScheme', 'skos:topConceptOf')        # D84 (5)


# ---------------------------------------------------------------- value alternatives

@dataclass(frozen=True)
class Alt:
    """One flattened value alternative of a property (U7): a type with its form and, for classes, its embedding."""
    type: str          # CURIE or primitive name
    form: str          # string | integer | boolean | lexical | decimal | wkt | pattern | enum | langString | reference | class | datatype
    embedding: str     # embedded | reference | either | n/a

    @property
    def is_node(self) -> bool:
        return self.form in ('class', 'datatype')


@dataclass
class RProperty:
    curie: str
    key: str                 # JSON key (D41 (4)): CURIE, or a bare @keyword
    iri: str                 # property IRI ('' for @keywords)
    owner: str               # the class whose row defines it (D17 inheritance)
    lower: int
    upper: float             # INF for *
    ordered: bool
    value_type: str          # as written (a union, a class, a primitive ...)
    alts: tuple              # (Alt, ...) after flattening
    default: str = ''
    row: object = field(default=None, repr=False)   # the workbook Properties record
    narrowed_by: object = field(default=None, repr=False)   # the Profile selection row that narrows it, if any
    requirement: str = ''    # required | recommended | optional | conditional | '' (profile view only)

    @property
    def repeatable(self) -> bool:
        return self.upper > 1

    @property
    def required(self) -> bool:
        return self.lower >= 1


@dataclass
class RClass:
    curie: str
    role: str                # see module docstring
    abstract: bool
    type_values: tuple
    identity: str            # required | optional | forbidden | ''
    co_types: tuple
    parents: tuple
    row: object = field(default=None, repr=False)

    @property
    def targeted(self) -> bool:
        """D30, D33, D40: only a class whose Type value is its own CURIE is targeted (sh:targetClass)."""
        return self.role == 'ordinary'

    @property
    def node_kind(self) -> str:
        return {'required': 'IRI', 'optional': 'BlankNodeOrIRI', 'forbidden': 'BlankNode'}.get(self.identity, 'BlankNodeOrIRI')


@dataclass
class RRule:
    id: str                  # R-CORE-01, or the generated attribute name (recCOREDatasetCreator, rangeGeoCoordinatesLatitude, ...)
    origin: str              # workbook | recommended | range | conformance
    profile: str             # '' for Universe rules (range rules)
    applies_to: str
    kind: str
    severity: str            # violation | warning
    if_text: str
    then_text: str
    group_text: str
    message: str
    if_ast: object = None
    then_ast: object = None
    group: list = None
    row: object = field(default=None, repr=False)

    @property
    def warning(self) -> bool:
        return self.severity == 'warning'


@dataclass
class RSelection:
    cls: str
    props: dict              # property CURIE -> RProperty (narrowed where the profile narrows)
    rows: list               # the Profile selection records behind it


@dataclass
class RProfile:
    id: str
    title: str
    version: str
    conforms_to: str
    roots: tuple
    repeated_value_form: str  # array | single-or-array (D66)
    depends_on: tuple         # transitive, D57 order
    selection: dict           # class CURIE -> RSelection (own rows + subclass expansion)
    code: str                 # rule-ID code (CORE, DISC, DD, DS, CL, CS, MF)
    row: object = field(default=None, repr=False)

    @property
    def shapes_iri(self) -> str:
        return self.conforms_to.rstrip('/') + '/shapes'


# ---------------------------------------------------------------- the model

class ResolvedModel:
    def __init__(self, wb: Workbook | None = None):
        self.wb = wb or Workbook()
        self.ns = {p: ns.iri for p, ns in self.wb.namespaces.items() if ns.iri}

    # ------------------------------------------------------------ names
    def expand(self, curie: str) -> str:
        p, _, l = curie.partition(':')
        if p in self.ns:
            return self.ns[p] + l
        return curie

    def key(self, curie: str) -> str:
        return json_key(self.wb, curie)

    def iri(self, curie: str) -> str:
        k = self.key(curie)
        return '' if k.startswith('@') else self.expand(k)

    # ------------------------------------------------------------ classes
    @cached_property
    def classes(self) -> dict[str, RClass]:
        out = {}
        for c in self.wb.classes.values():
            out[c.name] = RClass(c.name, self._role(c), c.abstract, tuple(c.type_values or ()), c.identity,
                                 tuple(c.co_types), tuple(self.wb.parents(c.name)), c)
        return out

    def _role(self, c) -> str:
        if c.kind in ('union', 'enumeration'):
            return c.kind
        if c.name == 'common:Resource':
            return 'reference'
        if c.name == 'common:LanguageTaggedValue':
            return 'langString'
        if c.kind == 'datatype':
            return 'datatype'
        if c.abstract:
            return 'abstract'
        if not c.type_values:
            return 'value'                       # D82 (2): untyped value class (cdif:DescriptorValueEntry)
        if list(c.type_values) == [c.name]:
            return 'ordinary'
        return 'context'                         # D40: Type values from another class

    def children(self, c: str) -> list[str]:
        return self.wb.children(c)

    def concrete_family(self, c: str) -> list[str]:
        """c and its Universe descendants that can have instances (rule copy-down, D84 (3))."""
        return [x for x in [c] + self.children(c) if x in self.classes and self.classes[x].role not in ('abstract', 'union', 'enumeration')]

    def type_of(self, c: str) -> list[str]:
        """The @type values a rule's `@type contains X` stands for: X's Type values, else X itself."""
        k = self.classes.get(c)
        return list(k.type_values) if k and k.type_values else [c]

    # ------------------------------------------------------------ types
    def form(self, t: str) -> str:
        if t == 'String':
            return 'string'
        if t == 'Integer':
            return 'integer'
        if t == 'Boolean':
            return 'boolean'
        if t in LEXICAL:
            return 'lexical'
        if t == 'xsd:decimal':
            return 'decimal'
        if t == 'geosparql:wktLiteral':
            return 'wkt'
        if t in self.wb.patterns:
            return 'pattern'
        k = self.classes.get(t)
        if k is None:
            raise ValueError(f'unknown type {t}')
        return {'enumeration': 'enum', 'langString': 'langString', 'reference': 'reference', 'datatype': 'datatype'}.get(k.role, 'class')

    def alts(self, value_type: str, embedding: str, universe: tuple = ()) -> tuple:
        """U7 flattening with embedding per class leaf. `universe` (the Universe property's alternatives) supplies the
        embedding of a narrowed type that names one of them directly (D78)."""
        uemb = {a.type: a.embedding for a in universe}
        out = []
        for t, e in self.wb.leaves(value_type, embedding or 'n/a').items():
            f = self.form(t)
            if f == 'class' and e in ('', 'n/a'):
                e = uemb.get(t, 'embedded')
            if f == 'reference':
                e = 'reference'
            if f == 'datatype':
                e = 'embedded'
            out.append(Alt(t, f, e if f in ('class', 'datatype', 'reference') else 'n/a'))
        return tuple(out)

    def pattern(self, t: str) -> str:
        return self.wb.patterns[t].regex

    def pattern_base(self, t: str) -> str:
        return self.wb.patterns[t].base

    def lexical(self, t: str) -> str:
        return LEXICAL_PATTERNS[t]

    def enum_values(self, t: str) -> list[str]:
        return [l.value or l.name for l in self.wb.enums.get(t, [])]

    # ------------------------------------------------------------ properties
    def _rprop(self, cls: str, curie: str, row) -> RProperty:
        lo, hi = card(row.min, 0), card(row.max, INF)
        return RProperty(curie, self.key(curie), self.iri(curie), row.cls, int(lo), hi, row.ordered, row.value_type,
                         self.alts(row.value_type, row.embedding), row.raw.get('Default value', ''), row)

    def properties(self, cls: str) -> dict[str, RProperty]:
        """D16: own and inherited properties, flattened (ancestors first, workbook row order)."""
        return {p: self._rprop(cls, p, r) for p, r in self.wb.class_props(cls).items()}

    def universe_prop(self, cls: str, curie: str) -> RProperty | None:
        r = self.wb.universe_prop(cls, curie)
        if r is None:                                       # a co-type's property (D18): the node carries both
            for t in self.classes[cls].co_types if cls in self.classes else ():
                r = r or self.wb.universe_prop(t, curie)
        return self._rprop(cls, curie, r) if r is not None else None

    # ------------------------------------------------------------ profiles
    @cached_property
    def profiles(self) -> dict[str, RProfile]:
        out = {}
        for p, pr in self.wb.profiles.items():
            out[p] = RProfile(p, pr.raw.get('Title', p), pr.raw.get('Version', ''), pr.raw.get('conformsTo', ''), tuple(pr.roots),
                              pr.repeatable_value_form or 'array', tuple(self.wb.deps(p)), self._selection(p),
                              profile_code(self.wb, p), pr)
        return out

    def _selection(self, profile: str) -> dict[str, RSelection]:
        wb = self.wb
        sel = wb.selected(profile)
        rows = wb.expand(profile)
        out = {}
        for c in sel:
            props = {}
            for p in sel[c]:
                s = next(x for x in rows if x.cls == c and x.prop == p)
                u = self.universe_prop(c, p)
                e = wb.effective(s)
                lo, hi = max(int(e['min']), u.lower), min(e['max'], u.upper)      # a profile row only narrows (D57, D75 (3))
                vt = s.value_type or u.value_type
                alts = self.alts(vt, '' if s.value_type else u.row.embedding, u.alts) if s.value_type else u.alts
                props[p] = RProperty(u.curie, u.key, u.iri, u.owner, lo, hi, u.ordered, vt, alts, u.default, u.row,
                                     s if wb.narrows(s) else None, s.requirement)
            out[c] = RSelection(c, props, [s for s in wb.selections if s.profile == profile and s.cls == c])
        return out

    # ------------------------------------------------------------ rules
    @cached_property
    def rules(self) -> list[RRule]:
        """All rules with their profile ('' = Universe): workbook rules, D78 (5) conformance, D56 recommended, D66 range."""
        wb, out = self.wb, []
        for p, pr in wb.profiles.items():
            own = [r for r in wb.rules if r.profile == p]
            conf = pr.raw.get('conformsTo', '')
            code = profile_code(wb, p)
            if conf and not any('conformsTo' in r.then and conf in r.then for r in own):
                out.append(self._rule(conformance_attr(code), 'conformance', p, pr.roots[0], 'consistency', 'violation', '',
                                      f'schema:subjectOf/dcterms:conformsTo has value <{conf}>', '',
                                      f'A record of {p} declares conformance to it: its catalog record (schema:subjectOf) has '
                                      f'dcterms:conformsTo {conf} (D78 (5)).', pr))
            for r in own:
                out.append(self._rule(r.id, 'workbook', p, r.applies_to, r.kind, r.severity, r.if_, r.then, r.group,
                                      f'{r.id}: {r.raw.get("Description", "")}'.rstrip(': '), r))
            for s in [s for s in wb.selections if s.profile == p and s.requirement == 'recommended' and s.prop]:
                out.append(self._rule(rec_attr(code, s.cls, s.prop), 'recommended', p, s.cls, 'consistency', 'warning', '',
                                      f'{s.prop} present', '',
                                      f'{s.prop} is recommended on {s.cls} in {p}: a record without it gets a warning (D56).', s))
        for r in wb.properties.values():
            if (r.min_value or r.max_value) and r.cls in wb.classes:
                num = lambda x: str(int(float(x))) if float(x) == int(float(x)) else x
                if r.min_value and r.max_value:
                    pred = f'is between {num(r.min_value)} and {num(r.max_value)}'
                else:
                    pred = f'is at least {num(r.min_value)}' if r.min_value else f'is at most {num(r.max_value)}'
                out.append(self._rule(range_attr(r.cls, r.name), 'range', '', r.cls, 'consistency', 'violation', '',
                                      f'every value of {r.name} {pred}', '',
                                      f'Every value of {r.name} on {r.cls} must be {pred[3:]} (D66).', r))
        return out

    def _rule(self, rid, origin, profile, applies, kind, sev, if_, then, group, msg, row) -> RRule:
        r = RRule(rid, origin, profile, applies, kind, sev, if_, then, group, msg, row=row)
        r.if_ast = G.parse_condition(if_) if if_ else None
        r.then_ast = G.parse_effect(then) if then else None
        r.group = G.parse_group(group) if group else None
        return r

    def rules_for(self, profile: str) -> list[RRule]:
        """Rules a profile artifact carries: its own, plus the Universe rules of the classes it contains (D84 (3))."""
        p = self.profiles[profile]
        fam = {x for c in p.selection for x in [c] + self.wb.parents(c)}
        return [r for r in self.rules if r.profile == profile or (not r.profile and r.applies_to in fam)]

    # ------------------------------------------------------------ paths in rules
    def step_prop(self, cls_candidates: list[str], curie: str) -> RProperty | None:
        """Resolve a rule path step like a property (D84 (3)): on any of the candidate classes or their co-types."""
        for c in cls_candidates:
            if c in self.classes:
                u = self.universe_prop(c, curie)
                if u is not None:
                    return u
        for (c, p), r in self.wb.properties.items():         # fall back: any class defining the CURIE
            if p == curie:
                return self._rprop(c, p, r)
        return None

    def step_targets(self, prop: RProperty) -> list[str]:
        return [a.type for a in prop.alts if a.form in ('class', 'datatype')]

    def doc(self):
        from .docs import Docs
        if not hasattr(self, '_docs'):
            self._docs = Docs(self)
        return self._docs
