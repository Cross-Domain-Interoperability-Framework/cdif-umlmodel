"""Stage 1 loader (GENERATOR_PLAN.md): workbook_src/*.csv -> typed records, plus the derived facts the checks and the
later stages need. Reads the CSV files only, never the xlsx (D27). Rows with Status = dropped are loaded (so messages can
name them) but excluded from every derived fact.

Row numbers are workbook row numbers (header = row 1), i.e. what a reader sees in the built xlsx and in the CSV record order.

Derived facts (each cites the decision it implements):
  Universe hierarchy            Specializes (D17), one parent per class
  RDF types                     Type values (D40); context classes carry another class's IRI
  union flattening              nested unions contribute their alternatives (U7, D73)
  primitive narrowing           pattern -> Base type, xsd lexical types -> String (D63)
  conformance                   D63 definition (union membership, narrowing chain)
  profile composition           intersection of the depended-on profiles (D57), parent rows to subclasses (D72 GQ-29)
"""
from __future__ import annotations
import re
import csv, json, os, sys
from dataclasses import dataclass, field

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from wb_schema import SHEETS, PRIMITIVES, LEXICAL_PATTERNS  # noqa: E402

DROPPED = 'dropped'
LEXICAL = {'xsd:anyURI', 'xsd:date', 'xsd:dateTime', 'xsd:gYear', 'xsd:gYearMonth', 'xsd:language'}   # D46, D63: narrow String
NUMERIC = {'Integer', 'xsd:decimal'}
REQ_RANK = {'': 0, 'optional': 0, 'conditional': 0, 'recommended': 1, 'required': 2}
INF = float('inf')


def split_list(s: str) -> list[str]:
    return [x.strip() for x in (s or '').split(',') if x.strip()]


def prefix(curie: str) -> str:
    return curie.split(':', 1)[0] if ':' in curie else ''


def local(curie: str) -> str:
    return curie.split(':', 1)[-1]


def card(x: str, default: float) -> float:
    """'' -> default, '*' -> infinity, digits -> int. Raises ValueError on anything else (reported by the checks)."""
    if x == '':
        return default
    if x == '*':
        return INF
    return int(x)


def fmt_card(lo: float, hi: float) -> str:
    return f"{int(lo)}..{'*' if hi == INF else int(hi)}"


# ---------------------------------------------------------------- records

@dataclass
class Rec:
    sheet: str
    row: int
    raw: dict = field(repr=False)

    @property
    def active(self) -> bool:
        return self.raw.get('Status', '') != DROPPED

    @property
    def where(self) -> str:
        return f'{self.sheet} row {self.row}'


@dataclass
class Profile(Rec):
    id: str = ''
    roots: list = field(default_factory=list)
    depends_on: list = field(default_factory=list)
    repeatable_value_form: str = ''


@dataclass
class Composite(Rec):
    """D92: a composite profile, the conjunction of member profiles (2.0 cdifCompositeProfile); an entry point only."""
    id: str = ''
    members: list = field(default_factory=list)
    iri: str = ''


@dataclass
class Namespace(Rec):
    prefix: str = ''
    iri: str = ''
    xmi_prefix: str = ''
    xmi_iri: str = ''


@dataclass
class Class(Rec):
    name: str = ''             # CURIE
    kind: str = ''             # class | datatype | enumeration | union
    abstract: bool = False
    specializes: str = ''
    type_values: list = None   # None = cell empty; [] never (a parse error leaves it None and records the error)
    type_values_error: str = ''
    co_types: list = field(default_factory=list)
    identity: str = ''         # required | optional | forbidden | ''


@dataclass
class Property(Rec):
    cls: str = ''
    name: str = ''             # CURIE
    source: str = ''
    value_type: str = ''
    embedding: str = ''
    min: str = ''
    max: str = ''
    ordered: bool = False
    min_value: str = ''
    max_value: str = ''


@dataclass
class CatalogueEntry(Rec):
    name: str = ''
    key: str = ''
    widest: str = ''
    min: str = ''
    max: str = ''
    rationale: str = ''


@dataclass
class UnionAlt(Rec):
    union: str = ''
    name: str = ''
    type: str = ''
    embedding: str = ''


@dataclass
class EnumLiteral(Rec):
    enum: str = ''
    name: str = ''
    value: str = ''


@dataclass
class Pattern(Rec):
    name: str = ''
    base: str = ''
    regex: str = ''


@dataclass
class Selection(Rec):
    profile: str = ''
    cls: str = ''
    prop: str = ''             # '' = class row
    included: str = ''
    requirement: str = ''
    min: str = ''
    max: str = ''
    value_type: str = ''


@dataclass
class Rule(Rec):
    id: str = ''
    profile: str = ''
    applies_to: str = ''
    kind: str = ''
    if_: str = ''
    then: str = ''
    group: str = ''
    severity: str = ''


# ---------------------------------------------------------------- loading

def _read(src: str, sheet: str) -> list[dict]:
    fname, cols = SHEETS[sheet]
    with open(os.path.join(src, fname), encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for c in cols:
            r[c] = (r.get(c) or '').strip()
    return rows


def _bool(s: str) -> bool:
    return s.strip().lower() == 'yes'


class Workbook:
    """All sheets as records, with lookups and the derived facts."""

    def __init__(self, src: str | None = None):
        self.src = os.path.abspath(src or os.environ.get('CDIF_WB_SRC') or os.path.join(ROOT, 'workbook_src'))
        rd = lambda s: list(enumerate(_read(self.src, s), start=2))

        self.profile_list = [Profile('Profiles', n, r, id=r['ID'], roots=split_list(r['Profile root']),
                                     depends_on=split_list(r['Depends on']), repeatable_value_form=r['Repeatable value form'])
                             for n, r in rd('Profiles')]
        self.composite_list = [Composite('Composites', n, r, id=r['ID'], members=split_list(r['Members']), iri=r['Entry IRI'])
                               for n, r in rd('Composites')]
        self.namespace_list = [Namespace('Namespaces', n, r, prefix=r['Prefix'], iri=r['Namespace IRI'], xmi_prefix=r['XMI prefix'],
                                         xmi_iri=r['XMI namespace IRI']) for n, r in rd('Namespaces')]
        self.class_list = []
        for n, r in rd('Classes'):
            c = Class('Classes', n, r, name=r['Class'], kind=r['Kind'], abstract=_bool(r['Abstract']), specializes=r['Specializes'],
                      co_types=split_list(r['Co-types']), identity=r['Identity'])
            if r['Type values']:
                try:
                    tv = json.loads(r['Type values'])
                    if not (isinstance(tv, list) and tv and all(isinstance(x, str) for x in tv)):
                        raise ValueError('not a non-empty JSON list of strings')
                    c.type_values = tv
                except ValueError as e:
                    c.type_values_error = str(e)
            self.class_list.append(c)
        self.property_list = [Property('Properties', n, r, cls=r['Class'], name=r['Property'], source=r['Source'], value_type=r['Value type'],
                                       embedding=r['Embedding'], min=r['Min'], max=r['Max'], ordered=_bool(r['Ordered']),
                                       min_value=r['Min value'], max_value=r['Max value']) for n, r in rd('Properties')]
        self.catalogue_list = [CatalogueEntry('Property catalogue', n, r, name=r['Property'], key=r['Serialized key'], widest=r['Widest type'],
                                              min=r['Min'], max=r['Max'], rationale=r['Extension rationale'])
                               for n, r in rd('Property catalogue')]
        self.union_alt_list = [UnionAlt('Unions', n, r, union=r['Union'], name=r['Alternative'], type=r['Alternative type'], embedding=r['Embedding'])
                               for n, r in rd('Unions')]
        self.literal_list = [EnumLiteral('Enumerations', n, r, enum=r['Enumeration'], name=r['Literal'], value=r['Value'])
                             for n, r in rd('Enumerations')]
        self.pattern_list = [Pattern('Patterns', n, r, name=r['Pattern'], base=r['Base type'] or 'String', regex=r['Regex'])
                             for n, r in rd('Patterns')]
        self.selection_list = [Selection('Profile selection', n, r, profile=r['Profile'], cls=r['Class'], prop=r['Property'], included=r['Included'],
                                         requirement=r['Requirement'], min=r['Min'], max=r['Max'], value_type=r['Value type'])
                               for n, r in rd('Profile selection')]
        self.rule_list = [Rule('Rules', n, r, id=r['ID'], profile=r['Profile'], applies_to=r['Applies to'], kind=r['Kind'], if_=r['If'],
                               then=r['Then'], group=r['Properties (group kinds)'], severity=r['Severity']) for n, r in rd('Rules')]

        # lookups over active rows (first occurrence wins; duplicates are reported by the checks)
        act = lambda lst: [x for x in lst if x.active]
        self.profiles = {}
        for p in act(self.profile_list): self.profiles.setdefault(p.id, p)
        self.composites = {}
        for c in act(self.composite_list): self.composites.setdefault(c.id, c)
        self.namespaces = {}
        for ns in act(self.namespace_list): self.namespaces.setdefault(ns.prefix, ns)
        self.classes = {}
        for c in act(self.class_list): self.classes.setdefault(c.name, c)
        self.properties = {}
        for p in act(self.property_list): self.properties.setdefault((p.cls, p.name), p)
        self.catalogue = {}
        for k in act(self.catalogue_list): self.catalogue.setdefault(k.name, k)
        self.unions = {}
        for a in act(self.union_alt_list): self.unions.setdefault(a.union, []).append(a)
        self.enums = {}
        for l in act(self.literal_list): self.enums.setdefault(l.enum, []).append(l)
        self.patterns = {}
        for p in act(self.pattern_list): self.patterns.setdefault(p.name, p)
        self.selections = act(self.selection_list)
        self.rules = act(self.rule_list)
        self.dropped_classes = {c.name for c in self.class_list if not c.active}

    # ------------------------------------------------------------ types

    def type_kind(self, t: str) -> str | None:
        """primitive | pattern | class | datatype | enumeration | union | None (undefined)."""
        if t in PRIMITIVES:
            return 'primitive'
        if t in self.patterns:
            return 'pattern'
        c = self.classes.get(t)
        return c.kind if c else None

    def is_value_type(self, t: str) -> bool:
        """Usable as a Value type (D46, D72 GQ-20): value-type primitives, patterns and active classifiers."""
        k = self.type_kind(t)
        return k is not None and (k != 'primitive' or PRIMITIVES[t]['value_type'])

    def narrowing_chain(self, t: str) -> list[str]:
        """t and every primitive it narrows (D63): pattern -> Base type, lexical xsd type -> String."""
        out, seen = [t], {t}
        while True:
            nxt = self.patterns[t].base if t in self.patterns else ('String' if t in LEXICAL else None)
            if not nxt or nxt in seen:
                return out
            out.append(nxt); seen.add(nxt); t = nxt

    def is_stringlike(self, t: str) -> bool:
        return 'String' in self.narrowing_chain(t) or self.type_kind(t) == 'enumeration'

    def union_cycle(self, u: str, path: tuple = ()) -> tuple | None:
        """A cycle of unions reachable from u (U7 needs acyclic nesting), or None."""
        if u in path:
            return path[path.index(u):] + (u,)
        for a in self.unions.get(u, []):
            if a.type in self.unions:
                cyc = self.union_cycle(a.type, path + (u,))
                if cyc:
                    return cyc
        return None

    def leaves(self, t: str, emb: str = 'n/a', _seen: tuple = ()) -> dict[str, str]:
        """U7 flattening: leaf type -> embedding (merged: the same leaf reached embedded and by reference = either)."""
        if t in self.unions and t not in _seen:
            out: dict[str, str] = {}
            for a in self.unions[t]:
                for l, e in self.leaves(a.type, a.embedding or 'n/a', _seen + (t,)).items():
                    out[l] = _merge_emb(out.get(l), e)
            return out
        return {t: emb}

    def conforms(self, t: str, w: str) -> bool:
        """D63: every leaf of t equals, or narrows to, a leaf of w."""
        W = set(self.leaves(w))
        return all(set(self.narrowing_chain(l)) & W for l in self.leaves(t))

    def rdf_types(self, c: str) -> list[str]:
        """D40: the @type values of instances of class c; [] for classes that have none (unions, abstract classes,
        enumerations, untyped data types such as LanguageTaggedValue, common:Resource)."""
        k = self.classes.get(c)
        return list(k.type_values) if k and k.type_values else []

    # ------------------------------------------------------------ hierarchy (D17)

    def parents(self, c: str) -> list[str]:
        out, seen = [], {c}
        while c in self.classes and self.classes[c].specializes:
            c = self.classes[c].specializes
            if c in seen:
                break
            out.append(c); seen.add(c)
        return out

    def hierarchy_cycle(self, c: str) -> bool:
        seen = {c}
        while c in self.classes and self.classes[c].specializes:
            c = self.classes[c].specializes
            if c in seen:
                return True
            seen.add(c)
        return False

    def children(self, c: str) -> list[str]:
        """All Universe descendants of c, breadth first; safe on a Specializes cycle (reported by C05)."""
        out, todo = [], [c]
        while todo:
            cur = todo.pop(0)
            for x in sorted(x for x, k in self.classes.items() if k.specializes == cur):
                if x != c and x not in out:
                    out.append(x); todo.append(x)
        return out

    def referenced_prefixes(self) -> set[str]:
        """D84 (4), amending D72 GQ-03: prefixes a rule (If, Then, Properties) or a Type value uses. A vocabulary package
        is written when it owns an element or when one of these uses its prefix (dcat:CatalogRecord in ruleCORE09/11)."""
        out = set()
        rules = self.rules.values() if isinstance(self.rules, dict) else self.rules
        for r in rules:
            for t in (r.if_, r.then, r.group):
                out |= set(re.findall(r'(?<![\w/#<"])([a-z][A-Za-z0-9]*):[A-Za-z_]', t or ''))
        for c in self.classes.values():
            out |= {v.split(':', 1)[0] for v in (c.type_values or []) + (c.co_types or []) if ':' in v}
        return out & set(self.namespaces)

    def universe_prop(self, cls: str, prop: str) -> Property | None:
        """The Universe row that defines prop for cls: its own row or the nearest ancestor's (D17 inheritance)."""
        for c in [cls] + self.parents(cls):
            if (c, prop) in self.properties:
                return self.properties[(c, prop)]
        return None

    def class_props(self, cls: str) -> dict[str, Property]:
        """All properties of cls, own rows overriding inherited ones."""
        out = {}
        for c in reversed([cls] + self.parents(cls)):
            for (k, p), r in self.properties.items():
                if k == c:
                    out[p] = r
        return out

    # ------------------------------------------------------------ profiles (D57)

    def deps(self, p: str, _seen: list | None = None) -> list[str]:
        seen = [] if _seen is None else _seen
        for d in self.profiles[p].depends_on if p in self.profiles else []:
            if d not in seen:
                seen.append(d)
                self.deps(d, seen)
        return seen

    def expand(self, profile: str) -> list[Selection]:
        """D72 (GQ-29): a profile's property rows on a class apply to its Universe subclasses unless the subclass has its own row."""
        own = [s for s in self.selections if s.profile == profile and s.prop]
        keys = {(s.cls, s.prop) for s in own}
        out = list(own)
        for s in own:
            for ch in self.children(s.cls):
                if (ch, s.prop) not in keys:
                    c = Selection(s.sheet, s.row, s.raw, profile=s.profile, cls=ch, prop=s.prop, included=s.included,
                                  requirement=s.requirement, min=s.min, max=s.max, value_type=s.value_type)
                    out.append(c); keys.add((ch, s.prop))
        return out

    def narrows(self, s: Selection) -> bool:
        """D75 (3): a property row narrows its Universe property (higher Min, lower Max or another Value type)."""
        u = self.universe_prop(s.cls, s.prop) if s.prop else None
        if not u or s.included == 'no':
            return False
        try:
            ulo, uhi = card(u.min, 0), card(u.max, INF)
            return card(s.min, ulo) > ulo or card(s.max, uhi) < uhi or bool(s.value_type and s.value_type != u.value_type)
        except ValueError:
            return False

    def selected(self, profile: str) -> dict[str, list[str]]:
        """D75 (2): SelectionInformation content of a profile package: class -> selected property CURIEs (own rows and the
        subclass expansion, GQ-29). A class row without property rows gives an empty list."""
        out: dict[str, list[str]] = {}
        for s in self.selections:
            if s.profile == profile and not s.prop and s.included != 'no':
                out.setdefault(s.cls, [])
        for s in self.expand(profile):
            if s.included != 'no':
                lst = out.setdefault(s.cls, [])
                if s.prop not in lst:
                    lst.append(s.prop)
        return out

    def effective(self, s: Selection) -> dict:
        """A selection row filled from its Universe row: types (flattened), min, max, requirement rank."""
        u = self.universe_prop(s.cls, s.prop)
        t = s.value_type or (u.value_type if u else '')
        lo = card(s.min, card(u.min, 0) if u else 0)
        hi = card(s.max, card(u.max, INF) if u else INF)
        if s.included == 'no':
            lo, hi = 0, 0
        return {'types': set(self.leaves(t)) if t else set(), 'min': lo, 'max': hi, 'req': REQ_RANK.get(s.requirement, 0),
                'src': s.profile, 'row': s}

    def _cotypes(self, t: str) -> set[str]:
        return set(self.classes[t].co_types) if t in self.classes else set()

    def meet(self, A: set, B: set) -> set:
        out = set()
        for a in A:
            for b in B:
                if a == b:
                    out.add(a)
                elif b in self._cotypes(a):
                    out.add(f'{a} (+{b})')
                elif a in self._cotypes(b):
                    out.add(f'{b} (+{a})')
        return out

    def compose(self, profile: str) -> tuple[dict, list]:
        """D57: merge the rows of every depended-on profile by intersection, then check the profile's own rows lie within.
        Returns ({(class, property): merged}, [(key, message, selection rows)])."""
        rows: dict = {}
        for d in self.deps(profile):
            for s in self.expand(d):
                rows.setdefault((s.cls, s.prop), []).append(self.effective(s))
        own = {(s.cls, s.prop): self.effective(s) for s in self.expand(profile)}
        merged, conflicts = {}, []
        for k, es in sorted(rows.items()):
            m = dict(es[0]); m['types'] = set(es[0]['types'])
            for e in es[1:]:
                mt = self.meet(m['types'], e['types']) if m['types'] and e['types'] else (m['types'] or e['types'])
                if m['types'] and e['types'] and not mt:
                    conflicts.append((k, f"types {' | '.join(sorted(m['types']))} ({m['src']}) and {' | '.join(sorted(e['types']))} ({e['src']}) have nothing in common",
                                      [x['row'] for x in es]))
                m['types'] = mt
                m['min'], m['max'], m['req'] = max(m['min'], e['min']), min(m['max'], e['max']), max(m['req'], e['req'])
            if m['min'] > m['max']:
                conflicts.append((k, f"merged cardinality {fmt_card(m['min'], m['max'])} is empty", [x['row'] for x in es]))
            if k in own:
                o = own[k]
                if o['min'] < m['min'] or o['max'] > m['max'] or (o['types'] and m['types'] and not self.meet(o['types'], m['types'])):
                    conflicts.append((k, f"own row {fmt_card(o['min'], o['max'])} {' | '.join(sorted(o['types']))} widens or leaves the merged "
                                         f"{fmt_card(m['min'], m['max'])} {' | '.join(sorted(m['types']))}", [o['row']]))
            merged[k] = m
        for k, o in own.items():
            if k not in merged:
                merged[k] = o
        return merged, conflicts


def _merge_emb(a: str | None, b: str) -> str:
    if not a or a == b:
        return b
    if 'n/a' in (a, b):
        return a if b == 'n/a' else b
    return 'either'


def load(src: str | None = None) -> Workbook:
    return Workbook(src)
