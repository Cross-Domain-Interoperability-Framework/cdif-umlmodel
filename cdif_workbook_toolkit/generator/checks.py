"""Stage 1 checks (GENERATOR_PLAN.md). Every finding names the sheet, the row, the check and the decision it enforces.
Errors stop the generator; warnings are listed in the report.

Check codes:
  C01 names are identifiers (D41 (1))              C11 profile composition (D57)
  C02 prefixes in Namespaces (D10, D31, D42 (4))   C12 redefinition conformance per profile (D12 (7))
  C03 every Value type defined (D46, D72 GQ-20)    C13 references to identity-forbidden classes (D71)
  C04 sheet integrity (D27: values, duplicates)    C14 rules parse and resolve (D22, D56, D62, D66, D72 GQ-36)
  C05 hierarchy, co-types, Type values (D17 D18 D40) C15 member names distinguishable (D13, D41 (3))
  C06 U1 union alternatives (D73)                  C16 relationship names unique per package (D13, D41 (2), D58)
  C07 U4 no inheritance of unions (D73)            C17 xmi:id unique, no suffix names (D42)
  C08 U7 acyclic union nesting (D73)               C18 range values (D66)
  C09 U8 distinguishability (D73, D46, D63)        C19 profiles: roots, dependencies, value form (D65, D66)
  C10 catalogue conformance and max (D15, D63)     C20 required Universe properties selected (D84)
  C21 composites: members and IRIs (D92)           W01 open rows; W02 D32 pending
"""
from __future__ import annotations
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from .load import Workbook, PRIMITIVES, LEXICAL, NUMERIC, INF, card, fmt_card, local, prefix
from .names import Namer, RESERVED_NAMES
from . import rule_grammar as G

IDENT = re.compile(r'^[A-Za-z][A-Za-z0-9]*$')
CURIE = re.compile(r'^[A-Za-z][A-Za-z0-9_-]*:[A-Za-z_][A-Za-z0-9_.-]*$')

TITLES = {
    'C01': ('Names are identifiers', 'D41 (1)'), 'C02': ('Prefixes declared in Namespaces', 'D10, D31, D42 (4)'),
    'C03': ('Every value type defined', 'D46, D72 GQ-20'), 'C04': ('Sheet integrity', 'D27'),
    'C05': ('Hierarchy, co-types, Type values', 'D17, D18, D40, D81, D82'), 'C06': ('U1 union alternatives', 'D73 U1, U5'),
    'C07': ('U4 no inheritance of unions', 'D73 U4'), 'C08': ('U7 acyclic union nesting', 'D73 U7'),
    'C09': ('U8 distinguishability', 'D73 U8, D46, D63, D74'), 'C10': ('Catalogue conformance and max', 'D15, D63'),
    'C11': ('Profile composition', 'D57, D72 GQ-29'), 'C12': ('Selection rows resolve and only narrow', 'D12 (7), D75'),
    'C13': ('References to identity-forbidden classes', 'D71'), 'C14': ('Rules parse and resolve', 'D22, D56, D62, D66, D72'),
    'C15': ('Member names distinguishable', 'D13, D41 (3)'), 'C16': ('Relationship names unique per package', 'D13, D41 (2), D58'),
    'C17': ('xmi:id unique, no suffix names', 'D42, D74'), 'C18': ('Range values', 'D66'),
    'C19': ('Profiles: roots, dependencies, value form', 'D57, D65, D66'),
    'C20': ('Profiles: required Universe properties selected', 'D57, D84 (review 2 F52)'),
    'C21': ('Composites: members and IRIs', 'D92'),
    'W01': ('Open rows', 'D01'), 'W02': ('Pending decision', 'D32'),
}


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str        # error | warning
    where: str
    message: str

    def __str__(self):
        return f'{self.severity.upper()} {self.code} [{TITLES[self.code][1]}] {self.where}: {self.message}'


class Checker:
    def __init__(self, wb: Workbook):
        self.wb = wb
        self.out: list[Finding] = []

    def err(self, code, rec, msg):
        self.out.append(Finding(code, 'error', rec if isinstance(rec, str) else rec.where, msg))

    def warn(self, code, rec, msg):
        self.out.append(Finding(code, 'warning', rec if isinstance(rec, str) else rec.where, msg))

    def run(self) -> list[Finding]:
        for name in sorted(n for n in dir(self) if re.fullmatch(r'c\d\d_\w+|w\d\d_\w+', n)):
            getattr(self, name)()
        return self.out

    # ------------------------------------------------------------ C01
    def c01_identifiers(self):
        wb = self.wb
        for c in wb.classes.values():
            if not IDENT.match(local(c.name)):
                self.err('C01', c, f'class name {local(c.name)!r} is not an identifier')
        for p in wb.properties.values():
            if not IDENT.match(local(p.name)):
                self.err('C01', p, f'property name {local(p.name)!r} is not an identifier (a non-identifier key goes to Serialized key)')
        for k in wb.catalogue.values():
            if not IDENT.match(local(k.name)):
                self.err('C01', k, f'property name {local(k.name)!r} is not an identifier')
        for alts in wb.unions.values():
            for a in alts:
                if not IDENT.match(a.name):
                    self.err('C01', a, f'alternative name {a.name!r} is not an identifier')
        for lits in wb.enums.values():
            for l in lits:
                if not IDENT.match(l.name):
                    self.err('C01', l, f'literal name {l.name!r} is not an identifier (put the exact value in Value)')
        for p in wb.patterns.values():
            if not IDENT.match(local(p.name)):
                self.err('C01', p, f'pattern name {local(p.name)!r} is not an identifier')
        for pr in wb.profiles.values():
            if not IDENT.match(pr.id):
                self.err('C01', pr, f'profile ID {pr.id!r} is not an identifier')
        for ns in wb.namespaces.values():
            for v, what in ((ns.prefix, 'prefix'), (ns.xmi_prefix, 'XMI prefix')):
                if not IDENT.match(v):
                    self.err('C01', ns, f'{what} {v!r} is not an identifier')

    # ------------------------------------------------------------ C02
    def _curies(self):
        """(record, column, CURIE) for every CURIE-valued cell."""
        wb = self.wb
        for c in wb.classes.values():
            yield c, 'Class', c.name
            if c.specializes: yield c, 'Specializes', c.specializes
            for t in c.type_values or []: yield c, 'Type values', t
            for t in c.co_types: yield c, 'Co-types', t
        for p in wb.properties.values():
            yield p, 'Class', p.cls; yield p, 'Property', p.name
            if p.value_type and p.value_type not in PRIMITIVES or ':' in p.value_type: yield p, 'Value type', p.value_type
        for k in wb.catalogue.values():
            yield k, 'Property', k.name
            if ':' in k.widest: yield k, 'Widest type', k.widest
        for alts in wb.unions.values():
            for a in alts:
                yield a, 'Union', a.union
                if ':' in a.type: yield a, 'Alternative type', a.type
        for lits in wb.enums.values():
            for l in lits: yield l, 'Enumeration', l.enum
        for p in wb.patterns.values():
            yield p, 'Pattern', p.name
        for s in wb.selections:
            yield s, 'Class', s.cls
            if s.prop: yield s, 'Property', s.prop
            if ':' in s.value_type: yield s, 'Value type', s.value_type
        for pr in wb.profiles.values():
            for r in pr.roots: yield pr, 'Profile root', r
        for r in wb.rules:
            if r.applies_to: yield r, 'Applies to', r.applies_to

    def c02_prefixes(self):
        for rec, col, v in self._curies():
            if not CURIE.match(v):
                self.err('C02', rec, f'{col}: {v!r} is not a CURIE')
            elif prefix(v) not in self.wb.namespaces:
                self.err('C02', rec, f'{col}: prefix {prefix(v)!r} of {v} is not in Namespaces')
        xp = Counter(ns.xmi_prefix for ns in self.wb.namespaces.values()) + Counter(list(self.wb.profiles))
        for v, n in xp.items():
            if n > 1:
                self.err('C02', 'Namespaces / Profiles', f'XMI prefix {v!r} used {n} times (D42 (4): unique per package)')

    # ------------------------------------------------------------ C03
    def _type_ok(self, rec, col, t, allow_empty=False):
        if not t:
            if not allow_empty:
                self.err('C03', rec, f'{col} is empty')
            return
        if t in self.wb.dropped_classes:
            self.err('C03', rec, f'{col} {t} is a dropped class')
        elif not self.wb.is_value_type(t):
            self.err('C03', rec, f'{col} {t} is not defined (not a primitive, pattern or active class)')

    def c03_value_types(self):
        wb = self.wb
        for p in wb.properties.values(): self._type_ok(p, 'Value type', p.value_type)
        for k in wb.catalogue.values(): self._type_ok(k, 'Widest type', k.widest)
        for alts in wb.unions.values():
            for a in alts: self._type_ok(a, 'Alternative type', a.type)
        for s in wb.selections: self._type_ok(s, 'Value type', s.value_type, allow_empty=True)
        for p in wb.patterns.values():
            if p.base not in PRIMITIVES or wb.is_stringlike(p.base) is False:
                self.err('C03', p, f'Base type {p.base} is not String or an xsd lexical type (D63)')
        for u in wb.unions:
            if wb.type_kind(u) != 'union':
                self.err('C03', wb.unions[u][0], f'{u} has alternatives but is not a class of Kind union')
        for e in wb.enums:
            if wb.type_kind(e) != 'enumeration':
                self.err('C03', wb.enums[e][0], f'{e} has literals but is not a class of Kind enumeration')
        for c in wb.classes.values():
            if c.kind == 'union' and not wb.unions.get(c.name):
                self.err('C03', c, f'union {c.name} has no alternatives')
            if c.kind == 'enumeration' and not wb.enums.get(c.name):
                self.err('C03', c, f'enumeration {c.name} has no literals')

    # ------------------------------------------------------------ C04
    def c04_integrity(self):
        wb = self.wb
        V = {'Kind': {'class', 'datatype', 'enumeration', 'union'}, 'Identity': {'', 'required', 'optional', 'forbidden'},
             'Embedding': {'n/a', 'embedded', 'reference', 'either'}, 'Included': {'yes', 'no'},
             'Requirement': {'', 'optional', 'required', 'recommended', 'conditional'}, 'Severity': {'violation', 'warning'},
             'Kind (rule)': {'at-least-one-of', 'mutually-exclusive', 'conditional', 'consistency', 'restrict-values', 'scope'}}
        dup = lambda lst, key, what: [self.err('C04', x, f'duplicate {what} {key(x)}') for x in lst
                                      if [key(y) for y in lst].count(key(x)) > 1 and lst.index(next(y for y in lst if key(y) == key(x))) != lst.index(x)]
        act = lambda l: [x for x in l if x.active]
        dup(act(wb.class_list), lambda c: c.name, 'class')
        dup(act(wb.property_list), lambda p: (p.cls, p.name), 'property row')
        dup(act(wb.catalogue_list), lambda k: k.name, 'catalogue entry')
        dup(act(wb.union_alt_list), lambda a: (a.union, a.name), 'alternative')
        dup(act(wb.literal_list), lambda l: (l.enum, l.name), 'literal')
        dup(act(wb.pattern_list), lambda p: p.name, 'pattern')
        dup(act(wb.selection_list), lambda s: (s.profile, s.cls, s.prop), 'selection row')
        dup(act(wb.rule_list), lambda r: r.id, 'rule ID')
        dup(act(wb.profile_list), lambda p: p.id, 'profile')
        dup(act(wb.namespace_list), lambda n: n.prefix, 'prefix')
        for c in wb.classes.values():
            if c.kind not in V['Kind']: self.err('C04', c, f'Kind {c.kind!r} not in {sorted(V["Kind"])}')
            if c.identity not in V['Identity']: self.err('C04', c, f'Identity {c.identity!r} not allowed')
            if c.kind == 'class' and not c.identity: self.err('C04', c, 'Identity is empty (D38: required, optional or forbidden)')
        for p in wb.properties.values():
            if p.embedding not in V['Embedding']: self.err('C04', p, f'Embedding {p.embedding!r} not allowed')
            elif wb.type_kind(p.value_type) in ('class', 'union') and p.embedding == 'n/a' and wb.type_kind(p.value_type) == 'class':
                self.err('C04', p, f'class-typed property needs Embedding embedded, reference or either (D19), found n/a')
            elif wb.type_kind(p.value_type) in ('primitive', 'pattern', 'enumeration') and p.embedding != 'n/a':
                self.err('C04', p, f'Embedding {p.embedding} on a {wb.type_kind(p.value_type)}-typed property (D19: n/a)')
            try:
                lo, hi = card(p.min, -1), card(p.max, -1)
                if lo < 0 or hi < 0: self.err('C04', p, 'Min and Max must be filled')
                elif lo > hi: self.err('C04', p, f'Min {p.min} > Max {p.max}')
                elif p.ordered and hi <= 1: self.err('C04', p, 'Ordered = yes needs Max > 1 (D35)')
            except ValueError:
                self.err('C04', p, f'Min {p.min!r} / Max {p.max!r} not a number or *')
        for k in wb.catalogue.values():
            try:
                if card(k.max, -1) < 0: self.err('C04', k, 'Max is empty')
            except ValueError:
                self.err('C04', k, f'Max {k.max!r} not a number or *')
        for a in act(wb.union_alt_list):
            if a.embedding not in V['Embedding']: self.err('C04', a, f'Embedding {a.embedding!r} not allowed')
        for s in wb.selections:
            if s.included not in V['Included']: self.err('C04', s, f'Included {s.included!r} not yes/no')
            elif s.included == 'no': self.err('C04', s, 'Included = no is not used (D75 (4)): leave the property out, or forbid it by a rule')
            if s.requirement not in V['Requirement']: self.err('C04', s, f'Requirement {s.requirement!r} not allowed')
            try:
                lo, hi = card(s.min, 0), card(s.max, INF)
                if lo > hi: self.err('C04', s, f'Min {s.min} > Max {s.max}')
                if s.requirement == 'required' and s.min != '' and lo < 1: self.err('C04', s, 'Requirement required with Min 0')
                if s.requirement in ('optional', 'recommended') and lo >= 1: self.err('C04', s, f'Requirement {s.requirement} with Min {s.min}')
            except ValueError:
                self.err('C04', s, f'Min {s.min!r} / Max {s.max!r} not a number or *')
            if s.profile not in wb.profiles: self.err('C04', s, f'profile {s.profile!r} not in Profiles')
        for r in wb.rules:
            if r.kind not in V['Kind (rule)']: self.err('C04', r, f'Kind {r.kind!r} not allowed')
            if r.severity not in V['Severity']: self.err('C04', r, f'Severity {r.severity!r} not violation/warning')

    # ------------------------------------------------------------ C05
    def c05_hierarchy(self):
        wb = self.wb
        for c in wb.classes.values():
            if c.specializes:
                sup = wb.classes.get(c.specializes)
                if not sup: self.err('C05', c, f'Specializes {c.specializes} is not an active class')
                elif sup.kind != c.kind: self.err('C05', c, f'{c.kind} specializes {sup.kind} {sup.name}')
                if wb.hierarchy_cycle(c.name): self.err('C05', c, 'Specializes forms a cycle')
            if c.abstract and c.type_values: self.err('C05', c, 'abstract class with Type values (abstract classes never appear as @type, GQ-15)')
            if c.kind == 'class' and c.identity == 'forbidden' and c.type_values == [c.name]:     # D82 (2)
                self.err('C05', c, 'value class (Identity forbidden) typed by its own name: in the XMI it would read as untyped (D82 (2)); '
                                   'type it through another class or leave Type values empty')
            if c.type_values_error: self.err('C05', c, f'Type values: {c.type_values_error}')
            for t in c.type_values or []:
                if t not in wb.classes: self.err('C05', c, f'Type value {t} is not an active class (D40: needs a class or type anchor row, D65 (4))')
                elif t != c.name and wb.classes[t].type_values and wb.classes[t].type_values != [t]:
                    self.err('C05', c, f'Type value {t} is itself a context class; point to the anchor class')
            if c.kind == 'class' and not c.abstract and c.type_values is None and c.name != 'common:Resource' \
                    and c.identity != 'forbidden':                         # D81: a value class may be untyped
                self.err('C05', c, 'concrete class without Type values (D40; only value classes, Identity forbidden, may have none, D81)')
            for t in c.co_types:
                if t not in wb.classes or wb.classes[t].kind != 'class': self.err('C05', c, f'co-type {t} is not an active class (D18)')

    # ------------------------------------------------------------ C06 - C09 unions
    def c06_union_alternatives(self):
        wb = self.wb
        for u, alts in wb.unions.items():
            names = Counter(a.name for a in alts)
            for n, k in names.items():
                if k > 1: self.err('C06', alts[0], f'{u}: alternative name {n!r} used {k} times (U5)')
            for a in alts:
                k = wb.type_kind(a.type)
                if k == 'primitive' and not PRIMITIVES[a.type]['value_type']:
                    self.err('C06', a, f'{u}: alternative {a.name} typed by {a.type}, not a value type (U1)')
                if k in ('class',) and a.embedding == 'n/a':
                    self.err('C06', a, f'{u}: class alternative {a.name} needs Embedding embedded, reference or either (U6)')
                if k in ('primitive', 'pattern', 'enumeration') and a.embedding not in ('n/a', ''):
                    self.err('C06', a, f'{u}: value alternative {a.name} has Embedding {a.embedding} (U6: n/a)')

    def c07_union_inheritance(self):
        wb = self.wb
        for c in wb.classes.values():
            if c.kind == 'union' and c.specializes:
                self.err('C07', c, f'union {c.name} specializes {c.specializes} (U4; only profile unions specialize, generated)')
            if c.specializes in wb.classes and wb.classes[c.specializes].kind == 'union':
                self.err('C07', c, f'{c.name} specializes the union {c.specializes} (U4)')
            if c.kind == 'union' and (c.type_values or c.co_types or c.identity):
                self.err('C07', c, f'union {c.name} has Type values, Co-types or Identity (U3: transparent)')

    def c08_union_nesting(self):
        reported = set()
        for u in self.wb.unions:
            cyc = self.wb.union_cycle(u)
            if cyc and frozenset(cyc) not in reported:
                reported.add(frozenset(cyc))
                self.err('C08', self.wb.unions[u][0], 'union nesting cycle ' + ' -> '.join(cyc) + ' (U7)')

    def value_unions(self) -> set[str]:
        """Unions that type a value (D74 (1)): used by a Properties row, a union alternative or a Profile selection row,
        and every union nested in one of them (U7)."""
        wb = self.wb
        roots = {p.value_type for p in wb.properties.values()} | {s.value_type for s in wb.selections} | \
                {a.type for alts in wb.unions.values() for a in alts}
        out, todo = set(), [t for t in roots if t in wb.unions]
        while todo:
            u = todo.pop()
            if u not in out:
                out.add(u); todo += [a.type for a in wb.unions[u] if a.type in wb.unions]
        return out

    def c09_distinguishable(self):
        wb = self.wb
        used = self.value_unions()
        self.info_catalogue_only = sorted(u for u in wb.unions if u not in used)
        for u, alts in wb.unions.items():
            if wb.union_cycle(u) or u not in used:
                continue
            L = wb.leaves(u)
            strings = [t for t in L if wb.type_kind(t) in ('primitive', 'pattern', 'enumeration') and wb.is_stringlike(t)]
            if 'String' in strings and len(strings) > 1:
                self.err('C09', alts[0], f'{u}: String together with other string-typed alternatives {", ".join(sorted(set(strings) - {"String"}))} (U8)')
            nums = [t for t in L if t in NUMERIC]
            if len(nums) > 1:
                self.err('C09', alts[0], f'{u}: several numeric alternatives {", ".join(sorted(nums))} (U8)')
            if sum(1 for t in L if t == 'Boolean') > 1:
                self.err('C09', alts[0], f'{u}: Boolean twice (U8)')
            by_type = defaultdict(list)
            for t in L:
                if wb.type_kind(t) in ('class', 'datatype'):
                    for rt in wb.rdf_types(t):
                        by_type[rt].append(t)
            for rt, ts in by_type.items():
                if len(set(ts)) > 1:
                    self.err('C09', alts[0], f'{u}: alternatives {", ".join(sorted(set(ts)))} share @type {rt} (U8)')
            untyped = [t for t in L if wb.type_kind(t) in ('class', 'datatype') and not wb.rdf_types(t)
                       and t != 'common:Resource']
            if len(untyped) > 1:
                self.err('C09', alts[0], f'{u}: several untyped object alternatives {", ".join(sorted(untyped))} (U8)')

    # ------------------------------------------------------------ C10
    def c10_catalogue(self):
        wb = self.wb
        for p in wb.properties.values():
            k = wb.catalogue.get(p.name)
            if not k:
                self.err('C10', p, f'{p.name} has no Property catalogue entry (D15)'); continue
            if p.value_type and k.widest and wb.is_value_type(p.value_type) and wb.is_value_type(k.widest) and not wb.conforms(p.value_type, k.widest):
                self.err('C10', p, f'{p.cls} {p.name}: {p.value_type} does not conform to the catalogue widest type {k.widest} (D63)')
            try:
                if card(p.max, 0) > card(k.max, INF):
                    self.err('C10', p, f'{p.cls} {p.name}: Max {p.max} exceeds the catalogue Max {k.max} (D15)')
            except ValueError:
                pass
        used = {p.name for p in wb.properties.values()}
        for k in wb.catalogue.values():
            if k.name not in used:
                self.warn('C10', k, f'catalogue entry {k.name} is used by no class row')

    # ------------------------------------------------------------ C11, C12, C19 profiles
    def c11_composition(self):
        wb = self.wb
        for pr in wb.profiles.values():
            for d in pr.depends_on:
                if d not in wb.profiles: self.err('C11', pr, f'Depends on {d} is not a profile')
            if pr.id in wb.deps(pr.id): self.err('C11', pr, 'Depends on forms a cycle'); continue
            _, conflicts = wb.compose(pr.id)
            for (c, p), msg, rows in conflicts:
                self.err('C11', rows[-1], f'{pr.id}: {c} {p}: {msg}')

    def c12_redefinition(self):
        wb = self.wb
        for s in wb.selections:
            if s.cls not in wb.classes:
                self.err('C12', s, f'class {s.cls} is not an active class'); continue
            if not s.prop:
                continue
            u = wb.universe_prop(s.cls, s.prop)
            if not u:
                self.err('C12', s, f'{s.cls} has no Universe property {s.prop} (own or inherited)'); continue
            if s.value_type and wb.is_value_type(s.value_type) and wb.is_value_type(u.value_type) and not wb.conforms(s.value_type, u.value_type):
                self.err('C12', s, f'{s.profile}: {s.cls} {s.prop}: {s.value_type} does not narrow the Universe type {u.value_type}')
            try:
                ulo, uhi = card(u.min, 0), card(u.max, INF)
                lo, hi = card(s.min, ulo), card(s.max, uhi)
                if s.included == 'no':
                    if ulo > 0: self.err('C12', s, f'{s.profile}: excludes {s.cls} {s.prop}, but the Universe requires it ({fmt_card(ulo, uhi)})')
                elif lo < ulo or hi > uhi:
                    self.err('C12', s, f'{s.profile}: {s.cls} {s.prop} {fmt_card(lo, hi)} widens the Universe {fmt_card(ulo, uhi)}')
            except ValueError:
                pass

    def c20_required_selected(self):
        """Review 2 (F52): a profile that selects a class selects every property the Universe requires of it (own or
        inherited, Min > 0); otherwise a closed record of that profile cannot hold a required value."""
        wb = self.wb
        for prof in wb.profiles:
            comp: dict[str, set] = {}
            for d in dict.fromkeys(wb.deps(prof) + [prof]):      # D57: a profile selects what its dependencies select
                for c, ps in wb.selected(d).items():
                    comp.setdefault(c, set()).update(ps)
            for cls in wb.selected(prof):
                props = comp[cls]
                if cls not in wb.classes:
                    continue
                for name, u in wb.class_props(cls).items():
                    try:
                        need = card(u.min, 0) > 0
                    except ValueError:
                        need = False
                    if need and name not in props:
                        self.err('C20', f'Profile selection {prof} {cls}',
                                 f'{prof}: selects {cls} but not {name}, which the Universe requires ({u.min}..{u.max})')

    def c19_profiles(self):
        wb = self.wb
        for pr in wb.profiles.values():
            if not pr.roots: self.err('C19', pr, 'Profile root is empty (D65: [1..*])')
            for r in pr.roots:
                if r not in wb.classes: self.err('C19', pr, f'root {r} is not an active class')
                elif not any(s.profile == pr.id and s.cls == r and s.included != 'no' for s in wb.selections) and \
                        not any(s.profile in wb.deps(pr.id) and s.cls == r for s in wb.selections):
                    self.err('C19', pr, f'root {r} is not selected in the profile')
            if pr.repeatable_value_form not in ('array', 'single-or-array'):
                self.err('C19', pr, f'Repeatable value form {pr.repeatable_value_form!r} not array / single-or-array (D66)')

    # ------------------------------------------------------------ C21 composites (D92)
    def c21_composites(self):
        wb = self.wb
        ids = Counter(c.id for c in wb.composite_list if c.active)
        for c in wb.composites.values():
            if not IDENT.match(c.id): self.err('C21', c, f'ID {c.id!r} is not an identifier')
            if ids[c.id] > 1 or c.id in wb.profiles: self.err('C21', c, f'ID {c.id} is not unique among profiles and composites')
            if len(c.members) < 2: self.err('C21', c, 'a composite has two or more Members')
            for m in c.members:
                if m not in wb.profiles: self.err('C21', c, f'member {m} is not a profile'); continue
                for d in wb.deps(m):        # a record of the composite declares every member's conformsTo
                    if d not in c.members: self.err('C21', c, f'member {m} depends on {d}, which is not a member')
            if not c.iri.startswith('https://'): self.err('C21', c, 'Entry IRI is not an https IRI')

    # ------------------------------------------------------------ C13
    def c13_identity_forbidden(self):
        wb = self.wb
        forb = {c for c, k in wb.classes.items() if k.identity == 'forbidden'}

        def check(rec, t, emb, what):
            for leaf, e in wb.leaves(t, emb or 'n/a').items():
                if leaf in forb and e in ('reference', 'either'):
                    self.err('C13', rec, f'{what}: {leaf} has Identity forbidden but is reachable by reference ({e})')
        for p in wb.properties.values():
            if not wb.union_cycle(p.value_type): check(p, p.value_type, p.embedding, f'{p.cls} {p.name}')
        for u, alts in wb.unions.items():
            for a in alts:
                if a.type in forb and a.embedding in ('reference', 'either'):
                    self.err('C13', a, f'{u}.{a.name}: {a.type} has Identity forbidden but Embedding {a.embedding}')

    # ------------------------------------------------------------ C14
    def c14_rules(self):
        wb = self.wb
        props = set(wb.catalogue) | {p.name for p in wb.properties.values()}
        for r in wb.rules:
            if r.profile and r.profile not in wb.profiles: self.err('C14', r, f'Profile {r.profile} not in Profiles')
            if r.applies_to not in wb.classes: self.err('C14', r, f'Applies to {r.applies_to!r} is not an active class')
            asts = []
            try:
                if r.kind in ('at-least-one-of', 'mutually-exclusive'):
                    if not r.group: self.err('C14', r, f'{r.kind} needs Properties (group kinds)')
                    else:
                        g = G.parse_group(r.group)
                        if r.kind == 'mutually-exclusive' and len(g) < 2: self.err('C14', r, 'mutually-exclusive needs two groups')
                        asts.append(('group', [('prop', x) for alts in g for x in alts]))
                    if r.if_ or r.then: self.err('C14', r, f'{r.kind} uses Properties (group kinds) only, not If / Then')
                elif r.kind == 'conditional':
                    if not (r.if_ and r.then): self.err('C14', r, 'conditional needs If and Then')
                elif r.kind in ('consistency', 'restrict-values', 'scope'):   # D90: scope narrows the class's target
                    if not r.then: self.err('C14', r, f'{r.kind} needs Then')
                    if r.if_: self.err('C14', r, f'{r.kind} has an If (use Kind conditional)')
                if r.if_: asts.append(G.parse_condition(r.if_))
                if r.then: asts.append(G.parse_effect(r.then))
            except G.GrammarError as e:
                self.err('C14', r, f'does not parse: {e}'); continue
            sym = G.symbols(asts)
            for p in sorted(sym['property']):
                if p not in props: self.err('C14', r, f'property {p} is not in the Property catalogue')
            for c in sorted(sym['class']):
                if c not in wb.classes: self.err('C14', r, f'class {c} is not an active class')
            for p in sorted(sym['profile']):
                if p not in wb.profiles: self.err('C14', r, f'profile {p} is not in Profiles')
            for rx in G.patterns_in(asts):
                try: re.compile(rx)
                except re.error as e: self.err('C14', r, f'pattern {rx!r} does not compile: {e}')
        for p in wb.patterns.values():
            try: re.compile(p.regex)
            except re.error as e: self.err('C14', p, f'Regex does not compile: {e}')

    # ------------------------------------------------------------ C15
    def c15_members(self):
        wb = self.wb
        for c in wb.classes:
            if wb.hierarchy_cycle(c):
                continue
            seen: dict[str, str] = {}
            for k in [c] + wb.parents(c):
                for (cls, p), r in wb.properties.items():
                    if cls != k: continue
                    n = local(p)
                    if n in seen and seen[n] != p:
                        self.err('C15', r, f'{c}: members {seen[n]} and {p} share the name {n!r} (members_distinguishable)')
                    seen.setdefault(n, p)
            if wb.classes[c].identity in ('required', 'optional') and 'id' in seen:
                self.err('C15', wb.classes[c], f'{c}: a property named id collides with the reserved id attribute (GQ-16)')
        by_cat = defaultdict(dict)
        for k in wb.catalogue.values():
            pk = prefix(k.name); n = local(k.name)
            if n in by_cat[pk]: self.err('C15', k, f'catalogue {pk}: {by_cat[pk][n]} and {k.name} share the name {n!r}')
            by_cat[pk][n] = k.name

    # ------------------------------------------------------------ C16, C17
    def c16_c17_names(self):
        plan = Namer(self.wb).plan()
        ids = Counter(e.xmi_id for e in plan)
        for i, n in sorted(ids.items()):
            if n > 1:
                origins = sorted({e.origin for e in plan if e.xmi_id == i})
                kinds = {e.kind for e in plan if e.xmi_id == i}
                code = 'C16' if kinds & {'association', 'dependency'} else 'C17'
                self.err(code, origins[0], f'xmi:id {i} planned {n} times ({"; ".join(origins)})')
        for origin, name, kind in sorted({(e.origin, e.name, e.kind) for e in plan if e.name in RESERVED_NAMES}):
            self.err('C17', origin, f'{kind} named {name!r}, a reserved xmi:id suffix (D42 (6), D74)')
        self.plan = plan

    # ------------------------------------------------------------ C18
    def c18_ranges(self):
        wb = self.wb
        for p in wb.properties.values():
            if not (p.min_value or p.max_value): continue
            try:
                lo = float(p.min_value) if p.min_value else None
                hi = float(p.max_value) if p.max_value else None
            except ValueError:
                self.err('C18', p, f'Min value {p.min_value!r} / Max value {p.max_value!r} not numeric'); continue
            if lo is not None and hi is not None and lo > hi: self.err('C18', p, f'Min value {lo} > Max value {hi}')
            if not (set(wb.leaves(p.value_type)) & NUMERIC):
                self.err('C18', p, f'range on {p.value_type}, which has no numeric alternative')

    # ------------------------------------------------------------ warnings
    def w01_open(self):
        lists = [self.wb.class_list, self.wb.property_list, self.wb.catalogue_list, self.wb.union_alt_list, self.wb.selection_list, self.wb.rule_list]
        for lst in lists:
            for r in lst:
                if r.raw.get('Status') == 'open':
                    name = getattr(r, 'name', '') or getattr(r, 'id', '')
                    self.warn('W01', r, f'Status open: {getattr(r, "cls", "")} {name}'.replace('  ', ' '))

    def w02_d32(self):
        c = self.wb.classes.get('cdi:TabularTextDataSet')
        if c and c.raw.get('Status') == 'open':
            n = sum(1 for p in self.wb.property_list if p.cls == c.name)
            self.warn('W02', c, f'TabularTextDataSet pending D32: generated as a class without properties ({n} property rows) until decided')


def run(wb: Workbook) -> tuple[list[Finding], Checker]:
    ch = Checker(wb)
    return ch.run(), ch
