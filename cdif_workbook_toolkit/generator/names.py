"""Planned UML names and xmi:ids (D13, D41, D42, D58, D72 GQ-04/10/13/17/28), computed from the workbook before any model is
built, so that Stage 1 can check uniqueness. Stage 2 creates its elements with these same functions, which keeps the checked
names and the written names identical.

Every planned element is (xmi_id, kind, package, name, origin) where origin is the record it comes from (for messages).
"""
from __future__ import annotations
from dataclasses import dataclass
from .load import Workbook, local, prefix, PRIMITIVES

SUFFIXES = {'generalization', 'ownedEnd', 'ownedComment', 'lowerValue', 'upperValue', 'defaultValue', 'specification'}  # D42 (1), GQ-23
RESERVED_NAMES = {'generalization', 'ownedComment'}   # D42 (6) as amended by D74: suffixes added directly below a named element
TOP = ('CDIFModels', 'CDIFUniverse', 'CDIFProfiles', 'CDIFComposites')                                          # D93
PI_ATTRS = ('acronym', 'documentationUri', 'fieldLevelDocumentationUri', 'language', 'majorVersion', 'minorVersion',     # D48 (4),
            'rdfNamespacePrefix', 'rdfNamespaceUri', 'subtitle', 'title', 'xmiNamespacePrefix', 'xmiNamespaceUri')     # D31 (4), D65
PROFILE_PI_ATTRS = PI_ATTRS + ('profileRoot', 'repeatableValueForm')                                                  # D65, D66
COMPOSITE_PI_ATTRS = ('entryIri', 'language', 'majorVersion', 'minorVersion', 'title', 'xmiNamespacePrefix', 'xmiNamespaceUri')  # D93
MODEL_PI_ATTRS = ('title', 'acronym', 'language', 'majorVersion', 'minorVersion', 'xmiNamespacePrefix', 'xmiNamespaceUri')  # D65 (2)                                                                       # D48


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def pattern_attr(p: str) -> str:
    """D72 GQ-10: lowerCamel of the pattern's local name; an all-caps name is lowercased (ORCID -> orcid)."""
    n = local(p)
    return n.lower() if n.isupper() else n[:1].lower() + n[1:]


def literal_attr(enum: str, literal: str) -> str:
    """D81 (3): LiteralInformation attribute of a literal whose serialized value differs from its name:
    lowerCamel of the enumeration's local name + the literal name capitalised (cdif:XsdDataType anyURI -> xsdDataTypeAnyURI)."""
    n = local(enum)
    return n[:1].lower() + n[1:] + cap(literal)


def property_attr(cls: str, prop: str) -> str:
    """D82 (1): PropertyInformation attribute of a class property from another vocabulary: lowerCamel of the class's
    local name + the property's local name capitalised (cdif:CatalogRecord schema:description -> catalogRecordDescription)."""
    n = local(cls)
    return n[:1].lower() + n[1:] + cap(local(prop))


def rule_attr(rule_id: str) -> str:
    """D41 (5), GQ-10: rule + ID without R- and hyphens (R-DS-06 -> ruleDS06, R-CORE-10a -> ruleCORE10a)."""
    rid = rule_id[2:] if rule_id.startswith('R-') else rule_id
    return 'rule' + rid.replace('-', '')


def range_attr(cls: str, prop: str) -> str:
    """D66, GQ-10: range + class + property (rangeGeoCoordinatesLatitude)."""
    return 'range' + local(cls) + cap(local(prop))


def profile_code(wb, profile: str) -> str:
    """The code a profile's rule IDs use (R-CORE-…, R-DISC-…, R-DD-…, R-DS-…, R-CS-…, R-CL-…, R-MF-…): the most frequent
    rule-ID prefix among the profile's rules; a profile without rules uses its ID without 'cdif', upper-cased."""
    from collections import Counter
    c = Counter(r.id.rsplit('-', 1)[0][2:] for r in wb.rules if r.profile == profile and r.id.startswith('R-'))
    return c.most_common(1)[0][0] if c else profile.removeprefix('cdif').upper()


def rec_attr(code: str, cls: str, prop: str) -> str:
    """D56: rec + profile code + class + property (recCOREDatasetCreator)."""
    return 'rec' + code + local(cls) + cap(local(prop))


def conformance_attr(code: str) -> str:
    """D78 (5): the conformance rule generated from Profiles: conformsTo (R-CORE-08 for the other profiles)."""
    return 'rule' + code + 'Conformance'


def profile_unions(wb, profile: str) -> dict:
    """D12 (5), D41 (6), D78: per profile, the Universe unions narrowed by its rows -> (kept alternatives, dropped
    alternatives). A row narrows a union when its Value type differs from a union-typed Universe property; an
    alternative is kept when its leaves meet the leaves of the narrowed type. Raises if one profile narrows the same
    union in two different ways (the profile union would need two definitions)."""
    out = {}
    for s in wb.expand(profile):
        if not wb.narrows(s) or not s.value_type:
            continue
        u = wb.universe_prop(s.cls, s.prop)
        if wb.type_kind(u.value_type) != 'union' or s.value_type == u.value_type:
            continue
        want = set(wb.leaves(s.value_type))
        kept = tuple(a.name for a in wb.unions[u.value_type] if set(wb.leaves(a.type)) & want)
        dropped = tuple(a.name for a in wb.unions[u.value_type] if a.name not in kept)
        if u.value_type in out and out[u.value_type] != (kept, dropped):
            raise ValueError(f'{profile} narrows {u.value_type} in two ways: {out[u.value_type]} and {(kept, dropped)}')
        out[u.value_type] = (kept, dropped)
    return out


def selection_attr(cls: str) -> str:
    """D75 (2): lowerCamel of the class name with its capitalised prefix (schema:Dataset -> schemaDataset)."""
    return prefix(cls) + local(cls)


def catalogue_class(pfx: str) -> str:
    """D15, GQ-17: <Prefix>Properties in the vocabulary package."""
    return cap(pfx) + 'Properties'


def supplier_name(client: str, supplier: str) -> str:
    """D58 (2): the supplier's prefix, capitalised, is added when it lies in another package than the client."""
    return local(supplier) if prefix(supplier) == prefix(client) else cap(prefix(supplier)) + local(supplier)


def dep_name(client: str, kind: str, supplier: str) -> str:
    return f'{local(client)}_{kind}_{supplier_name(client, supplier)}'


@dataclass(frozen=True)
class Planned:
    xmi_id: str
    kind: str
    package: str
    name: str
    origin: str


class Namer:
    def __init__(self, wb: Workbook):
        self.wb = wb

    def pkg(self, curie_or_prefix: str) -> str:
        """XMI prefix of the package a CURIE (or a bare prefix) belongs to (D42 (4))."""
        p = prefix(curie_or_prefix) if ':' in curie_or_prefix else curie_or_prefix
        ns = self.wb.namespaces.get(p)
        return ns.xmi_prefix if ns and ns.xmi_prefix else p

    def is_assoc(self, t: str) -> bool:
        """D47: class- or union-typed properties are associations; primitives, patterns, enumerations, data types attributes."""
        return self.wb.type_kind(t) in ('class', 'union')

    def assoc_name(self, src: str, role: str, tgt: str) -> str:
        """D13, GQ-28: <Source>_<role>_<Target>, local names."""
        return f'{local(src)}_{role}_{local(tgt)}'

    def plan(self) -> list[Planned]:
        wb, out = self.wb, []
        add = lambda i, k, p, n, o: out.append(Planned(i, k, p, n, o))
        lit_pkgs: set[str] = set()
        for t in TOP:
            add(t, 'package', '', t, 'D48')
        add('CDIFModels.PackageInformation', 'datatype', 'CDIFModels', 'PackageInformation', 'D65 (2)')
        for a in MODEL_PI_ATTRS:
            add(f'CDIFModels.PackageInformation.{a}', 'attribute', 'CDIFModels', a, 'D65 (2)')

        # packages that own something (GQ-03): classes, catalogue entries, patterns, primitives
        owned = {self.pkg(c) for c in wb.classes} | {self.pkg(k) for k in wb.catalogue} | {self.pkg(p) for p in wb.patterns}
        owned |= {self.pkg(p) for p, v in PRIMITIVES.items() if v['package'] != 'UML'}
        owned |= {wb.namespaces[x].xmi_prefix for x in wb.referenced_prefixes()}         # D84 (4): amends GQ-03
        for ns in wb.namespaces.values():
            if ns.xmi_prefix in owned:
                add(ns.xmi_prefix, 'package', 'CDIFUniverse', ns.prefix, ns.where)
                add(f'{ns.xmi_prefix}.PackageInformation', 'datatype', ns.xmi_prefix, 'PackageInformation', ns.where)
                for a in PI_ATTRS:
                    add(f'{ns.xmi_prefix}.PackageInformation.{a}', 'attribute', ns.xmi_prefix, a, ns.where)
        for p, v in PRIMITIVES.items():
            if v['package'] != 'UML':
                add(f'{self.pkg(p)}.{local(p)}', 'primitive', self.pkg(p), local(p), 'wb_schema.PRIMITIVES')

        # patterns (D36) and PatternInformation
        for p in wb.patterns.values():
            add(f'{self.pkg(p.name)}.{local(p.name)}', 'primitive', self.pkg(p.name), local(p.name), p.where)
            add(f'patterns.PatternInformation.{pattern_attr(p.name)}', 'attribute', 'patterns', pattern_attr(p.name), p.where)
        if wb.patterns:
            add('patterns.PatternInformation', 'datatype', 'patterns', 'PatternInformation', 'Patterns')
        from wb_schema import LEXICAL_PATTERNS                                                                  # D83 (1)
        for t in LEXICAL_PATTERNS:
            add(f'{self.pkg(t)}.PatternInformation.{pattern_attr(t)}', 'attribute', self.pkg(t), pattern_attr(t), 'wb_schema.LEXICAL_PATTERNS')
        for pk in sorted({self.pkg(t) for t in LEXICAL_PATTERNS}):
            add(f'{pk}.PatternInformation', 'datatype', pk, 'PatternInformation', 'wb_schema.LEXICAL_PATTERNS')

        # classes, attributes / ends, associations, dependencies
        for c in wb.classes.values():
            pk = self.pkg(c.name); cid = f'{pk}.{local(c.name)}'
            add(cid, c.kind, pk, local(c.name), c.where)
            if c.kind == 'enumeration':
                for l in wb.enums.get(c.name, []):
                    add(f'{cid}.{l.name}', 'literal', pk, l.name, l.where)
                    if l.value and l.value != l.name:                                                   # D81 (3)
                        la = literal_attr(c.name, l.name)
                        add(f'{pk}.LiteralInformation.{la}', 'attribute', pk, la, l.where)
                        if pk not in lit_pkgs:
                            lit_pkgs.add(pk); add(f'{pk}.LiteralInformation', 'datatype', pk, 'LiteralInformation', 'Enumerations')
            if c.kind == 'union':
                for a in wb.unions.get(c.name, []):
                    add(f'{cid}.{a.name}', 'end' if self.is_assoc(a.type) else 'attribute', pk, a.name, a.where)
                    if self.is_assoc(a.type):
                        n = self.assoc_name(c.name, a.name, a.type)
                        add(f'{pk}.{n}', 'association', pk, n, a.where)
            if c.identity in ('required', 'optional'):                                                # GQ-16: declared where
                parent = next((a for a in wb.parents(c.name) if a in wb.classes and wb.classes[a].identity in ('required', 'optional')), None)
                if not parent or wb.classes[parent].identity != c.identity:                           # it differs from the parent
                    add(f'{cid}.id', 'attribute', pk, 'id', c.where)
            types = c.type_values or []
            if types and types != [c.name]:                                                           # GQ-13
                for t in types:
                    n = dep_name(c.name, 'rdfType', t); add(f'{pk}.{n}', 'dependency', pk, n, c.where)
            for t in c.co_types:                                                                      # D18, D58 (1)
                n = dep_name(c.name, 'coType', t); add(f'{pk}.{n}', 'dependency', pk, n, c.where)
        for p in wb.properties.values():
            if p.cls not in wb.classes:
                continue
            pk = self.pkg(p.cls); role = local(p.name)
            add(f'{pk}.{local(p.cls)}.{role}', 'end' if self.is_assoc(p.value_type) else 'attribute', pk, role, p.where)
            if self.is_assoc(p.value_type):
                n = self.assoc_name(p.cls, role, p.value_type); add(f'{pk}.{n}', 'association', pk, n, p.where)
        uses = {}
        for p in wb.properties.values():                                                              # D15 class-level _uses_
            if p.cls in wb.classes and prefix(p.name) != prefix(p.cls):
                uses.setdefault((p.cls, prefix(p.name)), p)
        for (cls, vp), p in sorted(uses.items()):
            pk = self.pkg(cls); n = f'{local(cls)}_uses_{catalogue_class(vp)}'
            add(f'{pk}.{n}', 'dependency', pk, n, p.where)
        prop_pkgs: set[str] = set()                                                                    # D82 (1)
        for p in wb.properties.values():
            if p.cls in wb.classes and prefix(p.name) != prefix(p.cls):
                pk = self.pkg(p.cls); a = property_attr(p.cls, p.name)
                if pk not in prop_pkgs:
                    prop_pkgs.add(pk); add(f'{pk}.PropertyInformation', 'datatype', pk, 'PropertyInformation', 'Properties')
                add(f'{pk}.PropertyInformation.{a}', 'attribute', pk, a, p.where)

        # catalogue classes (D15, GQ-17) and KeyInformation (D41 (4))
        for pfx in sorted({prefix(k) for k in wb.catalogue}):
            pk = self.pkg(pfx); cc = catalogue_class(pfx)
            add(f'{pk}.{cc}', 'class', pk, cc, 'Property catalogue')
        for k in wb.catalogue.values():
            pk = self.pkg(k.name); cc = catalogue_class(prefix(k.name)); role = local(k.name)
            add(f'{pk}.{cc}.{role}', 'end' if self.is_assoc(k.widest) else 'attribute', pk, role, k.where)
            if self.is_assoc(k.widest):
                n = self.assoc_name(f'{prefix(k.name)}:{cc}', role, k.widest); add(f'{pk}.{n}', 'association', pk, n, k.where)
            if k.key:
                add(f'{pk}.KeyInformation.{role}', 'attribute', pk, role, k.where)
        for pfx in sorted({prefix(k.name) for k in wb.catalogue.values() if k.key}):
            add(f'{self.pkg(pfx)}.KeyInformation', 'datatype', self.pkg(pfx), 'KeyInformation', 'Property catalogue')

        # range rules (D66) live with the class's package
        rng = set()
        for p in wb.properties.values():
            if (p.min_value or p.max_value) and p.cls in wb.classes:
                pk = self.pkg(p.cls); a = range_attr(p.cls, p.name)
                add(f'{pk}.RuleInformation.{a}', 'attribute', pk, a, p.where); rng.add(pk)
        for pk in sorted(rng):
            add(f'{pk}.RuleInformation', 'datatype', pk, 'RuleInformation', 'Properties: Min value / Max value')

        # profile packages (D12, D42 (4), D65, D72 GQ-04, D75): own rows only; SelectionInformation for membership;
        # a profile class and its redefinitions only where a row narrows
        for pr in wb.profiles.values():
            add(pr.id, 'package', 'CDIFProfiles', pr.id, pr.where)
            add(f'{pr.id}.PackageInformation', 'datatype', pr.id, 'PackageInformation', pr.where)
            for a in PROFILE_PI_ATTRS:
                add(f'{pr.id}.PackageInformation.{a}', 'attribute', pr.id, a, pr.where)
            sel = wb.selected(pr.id)
            if sel:
                add(f'{pr.id}.SelectionInformation', 'datatype', pr.id, 'SelectionInformation', pr.where)
            for c in sorted(sel):
                a = selection_attr(c); add(f'{pr.id}.SelectionInformation.{a}', 'selection', pr.id, a, f'Profile selection ({pr.id}, {c})')
            narrowing = [s for s in wb.expand(pr.id) if wb.narrows(s)]
            for c in sorted({s.cls for s in narrowing}):
                if c in wb.classes:
                    add(f'{pr.id}.{local(c)}', 'class', pr.id, local(c), f'Profile selection ({pr.id}, {c})')
            punions = profile_unions(wb, pr.id)
            for un, (kept, dropped) in sorted(punions.items()):                          # D12 (5), D78
                add(f'{pr.id}.{local(un)}', 'union', pr.id, local(un), f'Profile selection ({pr.id}, narrowed {un})')
                for alt in dropped:
                    a = next(x for x in wb.unions[un] if x.name == alt)
                    add(f'{pr.id}.{local(un)}.{alt}', 'redefined end' if self.is_assoc(a.type) else 'redefined attribute', pr.id, alt, a.where)
                    if self.is_assoc(a.type):
                        n = self.assoc_name(un, alt, a.type); add(f'{pr.id}.{n}', 'association', pr.id, n, a.where)
            for s in narrowing:
                if s.cls not in wb.classes:
                    continue
                u = wb.universe_prop(s.cls, s.prop); role = local(s.prop)
                t = u.value_type if u.value_type in punions else (s.value_type or u.value_type)   # member typed by the profile union
                kind = 'redefined end' if self.is_assoc(t) else 'redefined attribute'
                add(f'{pr.id}.{local(s.cls)}.{role}', kind, pr.id, role, s.where)
                if self.is_assoc(t):
                    n = self.assoc_name(s.cls, role, t); add(f'{pr.id}.{n}', 'association', pr.id, n, s.where)
            rules = [r for r in wb.rules if r.profile == pr.id]
            recs = [s for s in wb.selections if s.profile == pr.id and s.requirement == 'recommended' and s.prop]
            code = profile_code(wb, pr.id)
            if not any('conformsTo' in r.then and pr.raw.get('conformsTo', '') in r.then for r in rules) and pr.raw.get('conformsTo'):
                a = conformance_attr(code); add(f'{pr.id}.RuleInformation.{a}', 'attribute', pr.id, a, pr.where)
            for r in rules:
                add(f'{pr.id}.RuleInformation.{rule_attr(r.id)}', 'attribute', pr.id, rule_attr(r.id), r.where)
            for s in recs:
                a = rec_attr(code, s.cls, s.prop); add(f'{pr.id}.RuleInformation.{a}', 'attribute', pr.id, a, s.where)
            if rules or recs or pr.raw.get('conformsTo'):
                add(f'{pr.id}.RuleInformation', 'datatype', pr.id, 'RuleInformation', pr.where)
        for co in wb.composites.values():                                # D93: composite packages
            add(co.id, 'package', 'CDIFComposites', co.id, co.where)
            add(f'{co.id}.PackageInformation', 'datatype', co.id, 'PackageInformation', co.where)
            for a in COMPOSITE_PI_ATTRS:
                add(f'{co.id}.PackageInformation.{a}', 'attribute', co.id, a, co.where)
            for m in co.members:
                n = f'{co.id}_hasMember_{m}'; add(f'{co.id}.{n}', 'dependency', co.id, n, co.where)
        return out
