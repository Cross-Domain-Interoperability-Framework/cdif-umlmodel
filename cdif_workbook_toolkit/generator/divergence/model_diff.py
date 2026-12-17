"""Draft UML model (review-1.1/inputs/model/cdif-universe.xmi) against the generated model: packages, classes,
properties, profiles. Each difference carries its decision refs (alias table, workbook row, kind rule)."""
from __future__ import annotations
from ..load import Workbook, local, prefix, PRIMITIVES
from .common import Diff, classify, aliases, property_aliases, card, norm_local, CHAIN_1_1
from .draft import Draft

DRAFT_PROFILE = {'CDIFCodelist': 'cdifCodelist', 'CDIFConceptScheme': 'cdifConceptScheme', 'CDIFCore': 'cdifCore',
                 'CDIFDataDescription': 'cdifDataDescription', 'CDIFDataStructure': 'cdifDataStructure',
                 'CDIFDiscovery': 'cdifDiscovery', 'CDIFManifest': 'cdifManifest'}


class ModelDiff:
    def __init__(self, wb: Workbook, draft: Draft, alias_path: str | None = None):
        self.wb, self.d = wb, draft
        self.alias = aliases(alias_path)
        self.palias = property_aliases()
        self.classes = {c: k for c, k in wb.classes.items() if k.active}
        self.props = {k: r for k, r in wb.properties.items() if r.active}
        self.out: list[Diff] = []
        self.cmap: dict[str, str | None] = {}         # draft id -> generated CURIE (None: removed)
        self.unmatched: list[str] = []

    # ------------------------------------------------------------ classes
    def map_classes(self):
        by_local: dict[str, list[str]] = {}
        for c in self.classes:
            by_local.setdefault(local(c), []).append(c)
        for i, dc in sorted(self.d.classes.items()):
            a = self.alias.get(i)
            if a:
                self.cmap[i] = a['Successor'] or None
                continue
            exact = f'{dc.prefix}:{dc.name}'
            if exact in self.classes:
                self.cmap[i] = exact
            elif len(by_local.get(dc.name, [])) == 1:
                self.cmap[i] = by_local[dc.name][0]
            else:
                self.cmap[i] = None
                self.unmatched.append(i)

    def tmap(self, t: str) -> str:
        """Draft type reference -> generated type name."""
        if t.startswith('prim:'):
            return t[5:]
        return self.cmap.get(t) or f'(draft {t})'

    def compare_classes(self):
        seen = set()
        for i, dc in sorted(self.d.classes.items()):
            c = self.cmap[i]
            a = self.alias.get(i)
            if a:
                kind = {'removed': 'class.removed', 'replaced': 'class.replaced', 'primitive': 'class.replaced'}[a['Relation']]
                self.out.append(classify(Diff('model', kind, i, f'{dc.kind} {i}', c or '', note=a['Note']),
                                         self.classes.get(c) if c else None, a['Decision refs'], 'alias'))
                if c:
                    seen.add(c)
                continue
            if c is None:
                self.out.append(classify(Diff('model', 'class.removed', i, f'{dc.kind} {i}', '', note='no successor by name and no alias row')))
                continue
            seen.add(c)
            k = self.classes[c]
            if prefix(c) != dc.prefix:
                self.out.append(classify(Diff('model', 'class.package', c, f'{dc.prefix}:{dc.name}', c), k))
            gk = {'class': 'Class', 'datatype': 'DataType', 'enumeration': 'Enumeration', 'union': 'Class (union)'}[k.kind]
            if gk.split()[0] != dc.kind or k.kind == 'union':
                self.out.append(classify(Diff('model', 'class.kind', c, dc.kind, gk), k))
            if bool(k.abstract) != dc.abstract:
                self.out.append(classify(Diff('model', 'class.abstract', c, str(dc.abstract).lower(), str(bool(k.abstract)).lower()), k))
            dg = sorted(x for x in (self.tmap(g) for g in dc.generals) if x != c)
            gg = [k.specializes] if k.specializes else []
            if dg != gg:
                self.out.append(classify(Diff('model', 'class.generalization', c, ', '.join(dg) or '-', ', '.join(gg) or '-'), k))
        for c, k in sorted(self.classes.items()):
            if c not in seen and c not in PRIMITIVES:
                self.out.append(classify(Diff('model', 'class.added', c, '', f'{k.kind} {c}'), k))

    # ------------------------------------------------------------ properties
    def _candidates(self, c: str) -> list[str]:
        """The class, its ancestors and descendants, and the context classes serialized with its @type (D40, D44)."""
        ctx = sorted(x for x, k in self.classes.items() if x != c and c in (k.type_values or []))
        return [c] + self.wb.parents(c) + self.wb.children(c) + ctx

    def _key11(self) -> dict[tuple[str, str], str]:
        out = {}
        for (c, p), r in self.props.items():
            k = r.raw.get('1.1 key', '').strip()
            if k:
                out[(c, norm_local(k))] = p
        return out

    def find_prop(self, c: str, curies: list[str], k11) -> tuple[str, str] | None:
        cands = self._candidates(c)
        for curie in curies:
            for x in cands:
                if (x, curie) in self.props:
                    return x, curie
        for curie in curies:
            n = norm_local(curie)
            for x in cands:
                for (y, p) in self.props:
                    if y == x and norm_local(p) == n:
                        return x, p
            for x in cands:
                if (x, n) in k11:
                    return x, k11[(x, n)]
        return None

    def compare_properties(self):
        k11 = self._key11()
        matched: dict[tuple[str, str], list] = {}
        for i, dc in sorted(self.d.classes.items()):
            c = self.cmap[i]
            if c is None or c not in self.classes or self.classes[c].kind == 'union':
                a = self.alias.get(i, {})
                for p in dc.props:
                    self.out.append(classify(Diff('model', 'property.removed', f'{i} {p.curie}', f'{card(p.lower, p.upper)} {self.tmap(p.type)}', '',
                                                  note=('properties of a pseudo-union parent stay on its alternatives (D17)' if c else 'class removed')),
                                             self.classes.get(c) if c else None, a.get('Decision refs', ''), 'alias'))
                continue
            for p in dc.props:
                pa = self.palias.get((i, p.curie))
                if pa:
                    if pa['Successor'] and (c, pa['Successor']) in self.props:
                        r = self.props[(c, pa['Successor'])]
                        self.out.append(classify(Diff('model', 'property.renamed', f'{c} {pa["Successor"]}', p.curie, pa['Successor'], note=pa['Note']),
                                                 r, pa['Decision refs'], 'alias'))
                        matched.setdefault((c, pa['Successor']), []).append((i, p, c, True))
                    else:
                        self.out.append(classify(Diff('model', 'property.removed', f'{c} {p.curie}', f'{card(p.lower, p.upper)} {self.tmap(p.type)}', '',
                                                      note=pa['Note']), None, pa['Decision refs'], 'alias'))
                    continue
                hit = self.find_prop(c, [p.curie] + ([p.alt] if p.alt else []), k11)
                if not hit:
                    self.out.append(classify(Diff('model', 'property.removed', f'{c} {p.curie}', f'{card(p.lower, p.upper)} {self.tmap(p.type)}', '',
                                                  note=f'draft {i}'), self.classes[c]))
                    continue
                matched.setdefault(hit, []).append((i, p, c, False))
        for (gc, gp), lst in sorted(matched.items()):
            r = self.props[(gc, gp)]
            subj = f'{gc} {gp}'
            i, p, c, aliased = lst[0]
            if len(lst) > 1:
                self.out.append(classify(Diff('model', 'property.merged', subj, '; '.join(f'{x[1].association or x[1].curie} {card(x[1].lower, x[1].upper)} {self.tmap(x[1].type)}' for x in lst),
                                              f'{card(r.min or 0, r.max or 1)} {r.value_type}'), r))
            if gc != c:
                self.out.append(classify(Diff('model', 'property.moved', subj, f'on {c} (draft {i})', f'on {gc}'), r))
            if not aliased and prefix(gp) != prefix(p.curie):
                self.out.append(classify(Diff('model', 'property.namespace', subj, p.curie, gp), r))
            if not aliased and norm_local(gp) not in (norm_local(p.curie), norm_local(p.alt or p.curie)):
                self.out.append(classify(Diff('model', 'property.renamed', subj, p.curie, gp), r))
            gcard = card(r.min or 0, r.max or 1)
            if len(lst) == 1 and card(p.lower, p.upper) != gcard:
                self.out.append(classify(Diff('model', 'property.multiplicity', subj, card(p.lower, p.upper), gcard), r))
            dt = sorted({self.tmap(x[1].type) for x in lst})
            if len(lst) == 1 and dt != [r.value_type]:
                leaves = set(self.wb.leaves(r.value_type)) if r.value_type in self.wb.unions else set()
                note = 'widened to a union containing the draft type' if dt[0] in leaves else ''
                self.out.append(classify(Diff('model', 'property.type', subj, ', '.join(dt), r.value_type, note=note), r))
        for (c, p), r in sorted(self.props.items()):
            if (c, p) not in matched:
                self.out.append(classify(Diff('model', 'property.added', f'{c} {p}', '', f'{card(r.min or 0, r.max or 1)} {r.value_type}'), r))

    # ------------------------------------------------------------ packages and profiles
    def compare_packages(self):
        ours = {ns.prefix for ns in self.wb.namespaces.values()}
        for name, pre in sorted(self.d.packages.items()):
            if pre not in ours:
                self.out.append(classify(Diff('model', 'package.removed', name, f'{name} ({pre})', '')))
            elif name != pre and pre == 'xsd':
                self.out.append(classify(Diff('model', 'package.renamed', name, name, pre)))
        for pre in sorted(ours - set(self.d.packages.values())):
            self.out.append(classify(Diff('model', 'package.added', pre, '', pre), self.wb.namespaces.get(pre)))

    def composed_classes(self, profile: str) -> set[str]:
        out = set()
        for p in [profile] + CHAIN_1_1.get(profile, []):
            out |= set(self.wb.selected(p))
        return out

    def compare_profiles(self):
        for dp, sel in sorted(self.d.profiles.items()):
            gp = DRAFT_PROFILE.get(dp)
            if gp is None:
                self.out.append(classify(Diff('profile', 'profile.removed', dp, f'{len(sel)} dependencies', '')))
                continue
            mine = self.composed_classes(gp)
            reach = set()
            for p in [gp] + CHAIN_1_1.get(gp, []):
                for c, props in self.wb.selected(p).items():
                    for x in props:
                        u = self.wb.universe_prop(c, x)
                        if u and u.value_type:
                            reach |= set(self.wb.leaves(u.value_type)) | ({u.value_type} if u.value_type in self.wb.unions else set())
            theirs = {}
            for i, attrs in sel.items():
                c = self.cmap.get(i)
                if c:
                    theirs[c] = (i, attrs)
                elif i in self.cmap:
                    self.out.append(classify(Diff('profile', 'profile.class.removed', f'{gp} {i}', i, '', note='draft class has no successor'),
                                             None, self.alias.get(i, {}).get('Decision refs', ''), 'alias'))
            for c in sorted(set(theirs) - mine):
                self.out.append(classify(Diff('profile', 'profile.class.removed', f'{gp} {c}', theirs[c][0], '',
                                              note='not listed in SelectionInformation; reachable as the value type of a selected property'
                                              if c in reach else 'not reachable from the profile'), self.classes.get(c)))
            for c in sorted(mine - set(theirs)):
                self.out.append(classify(Diff('profile', 'profile.class.added', f'{gp} {c}', '', c), self.classes.get(c)))
            for c, (i, attrs) in sorted(theirs.items()):
                if attrs and c in mine:
                    sp = set()
                    for p in [gp] + CHAIN_1_1.get(gp, []):
                        sp |= set(self.wb.selected(p).get(c, []))
                    da = {a if ':' in a else f'{self.d.classes[i].prefix}:{a}' for a in attrs}
                    miss = sorted(a for a in da if not any(norm_local(a) == norm_local(x) for x in sp))
                    self.out.append(classify(Diff('profile', 'profile.property', f'{gp} {c}', ', '.join(sorted(da)), ', '.join(sorted(sp)),
                                                  note=('draft attributes not selected: ' + ', '.join(miss)) if miss else 'all draft attributes selected')))

    def run(self) -> list[Diff]:
        self.map_classes()
        self.compare_packages()
        self.compare_classes()
        self.compare_properties()
        self.compare_profiles()
        return self.out
