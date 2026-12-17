"""Stage 2: build the CDIFUniverse part of the model from the checked workbook (GENERATOR_PLAN.md).

Run only on a workbook without Stage 1 errors. Element names and ids come from names.py, so they equal the ids
Stage 1 planned and checked. Every element records the workbook rows it comes from (trace).

Decisions implemented here (cited at the place they apply):
  D10, D31, D48, D65, GQ-05  packages and PackageInformation        D19, D47         attribute vs association, aggregation
  D17, D63, GQ-20            generalizations (classes, primitives)  D35, GQ-26       ordered ends
  D36, D63                   patterns and PatternInformation        D38, GQ-16       the id attribute
  D41 (4)                    KeyInformation                         D13, GQ-28       association names
  D15, GQ-17                 catalogue classes, _uses_              D40, GQ-13       _rdfType_ dependencies
  D18, D58                   _coType_ and the supplier prefix rule  D22, D66, GQ-07  RuleInformation with range rules
  D23, GQ-23                 enumerations and literal values        U1-U11, D73      union classes
  GQ-18                      union classes not abstract             GQ-24            redefinition of a narrowed inherited row
  GQ-25                      default values (LiteralString on class-typed ends)
  D77                        opposite end [0..1] of a composite end
"""
from __future__ import annotations
from collections import defaultdict
from .load import Workbook, PRIMITIVES, LEXICAL_PATTERNS, card, INF, local, prefix
from .names import Namer, dep_name, catalogue_class, pattern_attr, range_attr, literal_attr, property_attr
from .model import (Model, Package, Class, DataType, PrimitiveType, Enumeration, EnumerationLiteral, Property,
                    Association, Dependency, Generalization, ValueSpec, HREF, UML_PRIMITIVES, STAR, literal)
from .load import _merge_emb as merge_embedding

INFO_SOURCES = {'PackageInformation': 'Namespaces, D48', 'PatternInformation': 'Patterns, D36', 'KeyInformation': 'Property catalogue: Serialized key, D41 (4)',
                'LiteralInformation': 'Enumerations: Value, D23, D81 (3)',
                'PropertyInformation': 'Properties: Property (vocabulary of a foreign property), D82 (1)',
                'RuleInformation': 'Rules, Profile selection: recommended, Properties: Min value / Max value; D22, D56, D66',
                'SelectionInformation': 'Profile selection, D75'}
AGGREGATION = {'embedded': 'composite', 'reference': 'none', 'either': 'shared'}       # D19


def upper(x: float):
    return STAR if x == INF else int(x)


def rule_text(fields: list[tuple[str, str]]) -> str:
    """D72 GQ-07: one line of key=value fields separated by '; ' in the fixed order; empty fields omitted;
    values containing ';' or '=' in double quotes, a quote written as \\"."""
    out = []
    for k, v in fields:
        if not v:
            continue
        if ';' in v or '=' in v or '"' in v:
            v = '"' + v.replace('"', '\\"') + '"'
        out.append(f'{k}={v}')
    return '; '.join(out)


def _num(s: str) -> str:
    f = float(s)
    return str(int(f)) if f == int(f) else s


class UniverseBuilder:
    def __init__(self, wb: Workbook):
        self.wb, self.nm = wb, Namer(wb)
        self.m = Model('CDIFModels', 'CDIFModels')
        self.trace: dict[str, list[str]] = defaultdict(list)       # 'Sheet row N' -> [xmi:id]
        self.pkgs: dict[str, Package] = {}
        versions = {p.raw.get('Version', '') for p in wb.profiles.values()}
        if len(versions) != 1 or not next(iter(versions)):
            raise ValueError(f'Profiles: Version must be one release for the whole model (D48 (4)), found {sorted(versions)}')
        self.major, self.minor = (int(x) for x in next(iter(versions)).split('.')[:2])

    # ------------------------------------------------------------ helpers
    def tref(self, t: str) -> str:
        """Type reference: UML library primitive by href, otherwise the xmi:id of the classifier."""
        if t in UML_PRIMITIVES:
            return HREF + t
        return f'{self.nm.pkg(t)}.{local(t)}'

    def note(self, rec, eid: str):
        self.trace[rec.where].append(eid)
        self.m.index[eid].origin.append(rec.where)

    def prop(self, owner, pid, name, t, lo, hi, **kw) -> Property:
        return self.m.attr(owner, Property(id=pid, name=name, type=self.tref(t) if t else '', lower=int(lo), upper=upper(hi), **kw))

    def info_type(self, pkg: Package, name: str) -> DataType:
        """PackageInformation, PatternInformation, KeyInformation, RuleInformation: one per package, created on demand."""
        did = f'{pkg.id}.{name}'
        if did in self.m.index:
            return self.m.index[did]
        return self.m.add(pkg, DataType(id=did, name=name, origin=[f'generated ({INFO_SOURCES[name]})']))

    def info_attr(self, dt: DataType, name: str, t: str, value, lo=1, hi=1) -> Property:
        p = self.prop(dt, f'{dt.id}.{name}', name, t, lo, hi, is_read_only=True)
        if value not in (None, ''):
            p.default = literal(value, p.type)
        return p

    def association(self, pkg: Package, src_id: str, end: Property, name: str) -> Association:
        """D13, D47: the navigable end is owned by the source classifier; the other end is an unnamed ownedEnd,
        aggregation none, [0..1] where the navigable end is composite, else [0..*] (D77; set the end's aggregation first)."""
        aid = f'{pkg.id}.{name}'
        a = self.m.add(pkg, Association(id=aid, name=name))
        oe = Property(id=f'{aid}.ownedEnd', name='', type=src_id, lower=0, upper=1 if end.aggregation == 'composite' else STAR,
                      association=aid)
        self.m.register(oe); oe.owner = a
        a.owned_end, a.member_ends = oe, [end.id, oe.id]
        end.association = aid
        return a

    # ------------------------------------------------------------ build
    def build(self) -> Model:
        wb, m = self.wb, self.m
        uni = m.add(m, Package(id='CDIFUniverse', name='CDIFUniverse', origin=['D48 (2)']))
        m.add(m, Package(id='CDIFProfiles', name='CDIFProfiles', origin=['D48 (2)']))
        m.add(m, Package(id='CDIFComposites', name='CDIFComposites', origin=['D93']))
        self.model_information()
        owned = {self.nm.pkg(c) for c in wb.classes} | {self.nm.pkg(k) for k in wb.catalogue} | \
                {self.nm.pkg(p) for p in wb.patterns} | {self.nm.pkg(p) for p, v in PRIMITIVES.items() if v['package'] != 'UML'}
        owned |= {wb.namespaces[x].xmi_prefix for x in wb.referenced_prefixes()}     # D84 (4): a prefix a rule or Type value uses
        for ns in wb.namespace_list:                                   # Namespaces order (D48 (2)); GQ-03 skips unused (D84 (4))
            if ns.active and ns.xmi_prefix in owned:
                pkg = m.add(uni, Package(id=ns.xmi_prefix, name=ns.prefix)); self.pkgs[ns.prefix] = pkg
                self.note(ns, pkg.id); self.package_information(pkg, ns)
        self.primitives(); self.patterns(); self.classifiers(); self.attributes(); self.unions()
        self.catalogue(); self.dependencies()
        m.sort()
        return m

    def model_information(self):
        """D65 (2): only CDIFModels of the three containers has a PackageInformation (release identity)."""
        dt = self.m.add(self.m, DataType(id='CDIFModels.PackageInformation', name='PackageInformation', origin=['D65 (2)']))
        for n, t, v in (('title', 'String', 'Cross-Domain Interoperability Framework'), ('acronym', 'String', 'CDIF'),
                        ('language', 'String', 'en'), ('majorVersion', 'Integer', self.major), ('minorVersion', 'Integer', self.minor),
                        ('xmiNamespacePrefix', 'String', 'CDIFModels'), ('xmiNamespaceUri', 'xsd:anyURI', 'https://w3id.org/cdif/xmi/')):
            self.info_attr(dt, n, t, v)

    def package_information(self, pkg: Package, ns):
        """D48 (4), D31 (4), D65 (1), GQ-05: *Uri xsd:anyURI, versions Integer, title/language/xmiNamespace* [1], the rest
        [0..1]; read-only; a default value only where the cell is filled."""
        dt = self.info_type(pkg, 'PackageInformation')
        r = ns.raw
        for n, t, v, lo in (('acronym', 'String', r.get('Acronym'), 0), ('documentationUri', 'xsd:anyURI', r.get('Documentation URI'), 0),
                            ('fieldLevelDocumentationUri', 'xsd:anyURI', r.get('Field-level documentation URI'), 0),
                            ('language', 'String', 'en', 1), ('majorVersion', 'Integer', self.major, 1), ('minorVersion', 'Integer', self.minor, 1),
                            ('rdfNamespacePrefix', 'String', ns.prefix if ns.iri else '', 0), ('rdfNamespaceUri', 'xsd:anyURI', ns.iri, 0),
                            ('subtitle', 'String', r.get('Subtitle'), 0), ('title', 'String', r.get('Title'), 1),
                            ('xmiNamespacePrefix', 'String', ns.xmi_prefix, 1), ('xmiNamespaceUri', 'xsd:anyURI', ns.xmi_iri, 1)):
            self.info_attr(dt, n, t, v, lo, 1)

    def primitives(self):
        """D46, GQ-20: the non-UML primitive types; D63: a lexical type narrows its base type (generalization)."""
        for p, v in PRIMITIVES.items():
            if v['package'] == 'UML':
                continue
            pt = self.m.add(self.pkgs[prefix(p)], PrimitiveType(id=self.tref(p), name=local(p), origin=['wb_schema.PRIMITIVES']))
            if v['base']:
                pt.generalizations.append(Generalization(self.tref(v['base'])))
            if p in LEXICAL_PATTERNS:                                         # D83 (1): the lexical space, for D46 R2
                self.info_attr(self.info_type(self.pkgs[prefix(p)], 'PatternInformation'), pattern_attr(p), 'common:Regex', LEXICAL_PATTERNS[p])

    def patterns(self):
        """D36, D63: one PrimitiveType per pattern, specializing its Base type; the regexes in PatternInformation."""
        for p in self.wb.patterns.values():
            pt = self.m.add(self.pkgs[prefix(p.name)], PrimitiveType(id=self.tref(p.name), name=local(p.name)))
            pt.generalizations.append(Generalization(self.tref(p.base)))
            self.note(p, pt.id)
            dt = self.info_type(self.pkgs['patterns'], 'PatternInformation')
            a = self.info_attr(dt, pattern_attr(p.name), 'common:Regex', p.regex)
            self.note(p, a.id)

    def classifiers(self):
        wb = self.wb
        kinds = {'class': Class, 'datatype': DataType, 'enumeration': Enumeration, 'union': Class}
        for c in wb.class_list:
            if not c.active:
                continue
            e = kinds[c.kind](id=self.tref(c.name), name=local(c.name), is_abstract=c.abstract and c.kind != 'union')  # GQ-18
            self.m.add(self.pkgs[prefix(c.name)], e); self.note(c, e.id)
            if c.specializes:                                          # D17
                e.generalizations.append(Generalization(self.tref(c.specializes)))
            if c.kind == 'enumeration':                                # D23, GQ-23
                for l in wb.enums.get(c.name, []):
                    lit = EnumerationLiteral(id=f'{e.id}.{l.name}', name=l.name)
                    self.m.register(lit); lit.owner = e; e.literals.append(lit); self.note(l, lit.id)
                    if l.value and l.value != l.name:                  # D81 (3): the exact value, not the literal's
                        la = self.info_attr(self.info_type(self.pkgs[prefix(c.name)], 'LiteralInformation'),   # specification
                                            literal_attr(c.name, l.name), 'String', l.value)
                        self.note(l, la.id)
        for c in wb.class_list:                                        # D38, GQ-16: id where Identity differs from the parent's
            if not c.active or c.identity not in ('required', 'optional'):
                continue
            parent = next((a for a in wb.parents(c.name) if a in wb.classes and wb.classes[a].identity in ('required', 'optional')), None)
            if parent and wb.classes[parent].identity == c.identity:
                continue
            e = self.m.get(self.tref(c.name))
            p = self.prop(e, f'{e.id}.id', 'id', 'xsd:anyURI', 1 if c.identity == 'required' else 0, 1)
            if parent:
                p.redefined.append(f'{self.tref(parent)}.id')
            self.note(c, p.id)

    def attributes(self):
        """Properties rows in row order (D48 (5)). D47: primitive, pattern, enumeration, data type -> attribute; class or
        union -> association end, aggregation from Embedding (D19), composite for unions (D47 (3))."""
        wb = self.wb
        for r in wb.property_list:
            if not r.active or r.cls not in wb.classes:
                continue
            owner = self.m.get(self.tref(r.cls)); pkg = self.pkgs[prefix(r.cls)]
            role = local(r.name)
            p = self.prop(owner, f'{owner.id}.{role}', role, r.value_type, card(r.min, 0), card(r.max, INF), is_ordered=r.ordered)
            if r.raw.get('Default value'):                             # GQ-25
                p.default = ValueSpec('LiteralString', r.raw['Default value']) if self.nm.is_assoc(r.value_type) \
                    else literal(r.raw['Default value'], p.type)
            for a in wb.parents(r.cls):                                # GQ-24: an inherited row narrowed by a subclass row
                if (a, r.name) in wb.properties:
                    p.redefined.append(f'{self.tref(a)}.{role}'); break
            self.note(r, p.id)
            if prefix(r.name) != prefix(r.cls):                        # D82 (1): the property's CURIE, stated
                pa = self.info_attr(self.info_type(pkg, 'PropertyInformation'), property_attr(r.cls, r.name), 'String', r.name)
                self.note(r, pa.id)
            if self.nm.is_assoc(r.value_type):
                p.aggregation = 'composite' if wb.type_kind(r.value_type) == 'union' else AGGREGATION[r.embedding]
                a = self.association(pkg, owner.id, p, self.nm.assoc_name(r.cls, role, r.value_type)); self.note(r, a.id)
            if r.min_value or r.max_value:                             # D66
                if r.min_value and r.max_value:
                    pred = f'is between {_num(r.min_value)} and {_num(r.max_value)}'
                else:
                    pred = f'is at least {_num(r.min_value)}' if r.min_value else f'is at most {_num(r.max_value)}'
                dt = self.info_type(pkg, 'RuleInformation')
                ra = self.info_attr(dt, range_attr(r.cls, r.name), 'common:RuleText',
                                    rule_text([('appliesTo', r.cls), ('kind', 'consistency'), ('severity', 'violation'),
                                               ('then', f'every value of {r.name} {pred}')]))
                self.note(r, ra.id)

    def unions(self):
        """U1: each alternative a property [0..1] of the union class; U6: class alternatives are association ends with
        their own aggregation (Unions: Embedding), nested unions composite (D47 (3))."""
        wb, pkg = self.wb, self.pkgs.get('unions')
        for a in wb.union_alt_list:
            if not a.active or a.union not in wb.classes:
                continue
            u = self.m.get(self.tref(a.union))
            p = self.prop(u, f'{u.id}.{a.name}', a.name, a.type, 0, 1); self.note(a, p.id)
            if self.nm.is_assoc(a.type):
                p.aggregation = 'composite' if wb.type_kind(a.type) == 'union' else AGGREGATION.get(a.embedding, 'composite')
                asc = self.association(pkg, u.id, p, self.nm.assoc_name(a.union, a.name, a.type)); self.note(a, asc.id)

    def catalogue(self):
        """D15, GQ-17: an abstract class <Prefix>Properties per vocabulary with one member per catalogue entry, typed by the
        widest type with the catalogue's multiplicity. Class-typed members: aggregation merged from the class rows of the
        property (composite for a union). D41 (4): serialized keys that are not identifiers go to KeyInformation."""
        wb = self.wb
        emb = defaultdict(lambda: None)
        for r in wb.properties.values():
            if wb.type_kind(r.value_type) == 'class':
                emb[r.name] = merge_embedding(emb[r.name], r.embedding)
        for k in wb.catalogue_list:
            if not k.active:
                continue
            pkg = self.pkgs[prefix(k.name)]; cc = catalogue_class(prefix(k.name)); cid = f'{pkg.id}.{cc}'
            owner = self.m.index.get(cid) or self.m.add(pkg, Class(id=cid, name=cc, is_abstract=True, origin=['Property catalogue (D15)']))
            role = local(k.name)
            p = self.prop(owner, f'{cid}.{role}', role, k.widest, card(k.min, 0), card(k.max, INF)); self.note(k, p.id)
            if self.nm.is_assoc(k.widest):
                p.aggregation = 'composite' if wb.type_kind(k.widest) == 'union' else AGGREGATION.get(emb[k.name] or 'either')
                a = self.association(pkg, cid, p, self.nm.assoc_name(f'{prefix(k.name)}:{cc}', role, k.widest)); self.note(k, a.id)
            if k.key:
                ka = self.info_attr(self.info_type(pkg, 'KeyInformation'), role, 'String', k.key); self.note(k, ka.id)

    def dependencies(self):
        wb = self.wb
        for c in wb.class_list:
            if not c.active:
                continue
            pkg = self.pkgs[prefix(c.name)]; cid = self.tref(c.name)
            types = c.type_values or []
            if types and types != [c.name]:                             # D40, GQ-13
                for t in types:
                    d = self.m.add(pkg, Dependency(id=f'{pkg.id}.{dep_name(c.name, "rdfType", t)}', name=dep_name(c.name, 'rdfType', t),
                                                   client=cid, supplier=self.tref(t))); self.note(c, d.id)
            for t in c.co_types:                                        # D18, D58
                d = self.m.add(pkg, Dependency(id=f'{pkg.id}.{dep_name(c.name, "coType", t)}', name=dep_name(c.name, 'coType', t),
                                               client=cid, supplier=self.tref(t))); self.note(c, d.id)
        uses = {}
        for r in wb.property_list:                                      # D15: class-level _uses_ of a foreign catalogue
            if r.active and r.cls in wb.classes and prefix(r.name) != prefix(r.cls):
                uses.setdefault((r.cls, prefix(r.name)), r)
        for (cls, vp), r in sorted(uses.items()):
            pkg = self.pkgs[prefix(cls)]; n = f'{local(cls)}_uses_{catalogue_class(vp)}'
            d = self.m.add(pkg, Dependency(id=f'{pkg.id}.{n}', name=n, client=self.tref(cls),
                                           supplier=f'{self.nm.pkg(vp)}.{catalogue_class(vp)}')); self.note(r, d.id)


def build_universe(wb: Workbook) -> tuple[Model, dict]:
    b = UniverseBuilder(wb)
    return b.build(), dict(b.trace)
