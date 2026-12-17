"""Stage 4: the CDIFProfiles packages (GENERATOR_PLAN.md), built into the model that Stage 2 created.

D75: a profile package holds its own rows only:
  PackageInformation        D48 (4), D65, D66, D75 (profileRoot = Universe qualified names), D78 (2)
  SelectionInformation      D75 (2), D78 (3): one attribute per selected class, typed by the Universe class, default value
                            the selected property CURIEs, space-separated (subclass expansion GQ-29 included)
  profile unions            D12 (5), D41 (6), D73 U4, D78: a narrowed union, specializing the Universe union, dropped
                            alternatives redefined [0..0]
  profile classes           D75 (3), D12 (2): only where a row narrows; one generalization to the Universe class;
                            redefinitions of the narrowed members only; an association where the member is class- or
                            union-typed (D47, D77)
  RuleInformation           D22, GQ-07, GQ-10: the profile's rules; D56, D78 (4): recommended rows; D78 (5): the conformance
                            rule from Profiles: conformsTo where the profile's own rules do not state it
Profiles stand alone (D93). A composite profile (Composites sheet, D92) is a package in CDIFComposites with a
PackageInformation and a dependency <Composite>_hasMember_<Profile> per member; composition is not materialized
(D75 (1)): the entry points that combine the members are Stage 6.
"""
from __future__ import annotations
from .load import Workbook, card, INF, local, prefix
from .names import Namer, COMPOSITE_PI_ATTRS, selection_attr, rule_attr, rec_attr, profile_code, conformance_attr, profile_unions
from .model import Model, Package, Class, Property, Dependency, Generalization, STAR
from .build_universe import UniverseBuilder, rule_text, AGGREGATION, upper


class ProfileBuilder:
    def __init__(self, ub: UniverseBuilder):
        self.ub, self.wb, self.m, self.nm = ub, ub.wb, ub.m, ub.nm
        self.trace = ub.trace

    def note(self, rec, eid):
        self.ub.note(rec, eid)

    def build(self) -> Model:
        profiles = self.m.get('CDIFProfiles')
        for pr in self.wb.profile_list:                                  # Profiles order (D48 (2))
            if not pr.active:
                continue
            pkg = self.m.add(profiles, Package(id=pr.id, name=pr.id)); self.note(pr, pkg.id)
            self.package_information(pkg, pr)
            self.selection(pkg, pr)
            self.profile_classes(pkg, pr)
            self.rules(pkg, pr)
        composites = self.m.get('CDIFComposites')
        for co in self.wb.composite_list:                                # D93, after all profile packages exist
            if not co.active:
                continue
            pkg = self.m.add(composites, Package(id=co.id, name=co.id)); self.note(co, pkg.id)
            dt = self.ub.info_type(pkg, 'PackageInformation'); r = co.raw
            vals = {'title': r.get('Title'), 'language': 'en', 'majorVersion': self.ub.major, 'minorVersion': self.ub.minor,
                    'xmiNamespacePrefix': co.id, 'xmiNamespaceUri': f'https://w3id.org/cdif/{co.id}/xmi/', 'entryIri': co.iri}
            for n in COMPOSITE_PI_ATTRS:
                t = {'majorVersion': 'Integer', 'minorVersion': 'Integer', 'xmiNamespaceUri': 'xsd:anyURI', 'entryIri': 'xsd:anyURI'}.get(n, 'String')
                self.ub.info_attr(dt, n, t, vals[n], 1, 1)
            for m in co.members:
                n = f'{co.id}_hasMember_{m}'
                dep = self.m.add(pkg, Dependency(id=f'{co.id}.{n}', name=n, client=co.id, supplier=m))
                self.note(co, dep.id)
        self.m.sort()
        return self.m

    def package_information(self, pkg: Package, pr):
        """D48 (4), D65, D66; no RDF namespace of its own (D12 (1)); profileRoot one string of Universe qualified names,
        space-separated (D75, D78 (2))."""
        dt = self.ub.info_type(pkg, 'PackageInformation'); r = pr.raw
        roots = ' '.join(f'{self.nm.pkg(c)}.{local(c)}' for c in pr.roots)
        for n, t, v, lo in (('acronym', 'String', r.get('Acronym'), 0), ('documentationUri', 'xsd:anyURI', r.get('Documentation URI'), 0),
                            ('fieldLevelDocumentationUri', 'xsd:anyURI', r.get('Field-level documentation URI'), 0),
                            ('language', 'String', 'en', 1), ('majorVersion', 'Integer', self.ub.major, 1), ('minorVersion', 'Integer', self.ub.minor, 1),
                            ('rdfNamespacePrefix', 'String', '', 0), ('rdfNamespaceUri', 'xsd:anyURI', '', 0),
                            ('subtitle', 'String', r.get('Subtitle'), 0), ('title', 'String', r.get('Title'), 1),
                            ('xmiNamespacePrefix', 'String', pr.id, 1), ('xmiNamespaceUri', 'xsd:anyURI', f'https://w3id.org/cdif/{pr.id}/xmi/', 1),
                            ('profileRoot', 'String', roots, 1), ('repeatableValueForm', 'String', pr.repeatable_value_form, 1)):
            self.ub.info_attr(dt, n, t, v, lo, 1)

    def selection(self, pkg: Package, pr):
        sel = self.wb.selected(pr.id)
        if not sel:
            return
        dt = self.ub.info_type(pkg, 'SelectionInformation')
        for c in sorted(sel):
            a = self.ub.info_attr(dt, selection_attr(c), c, ' '.join(sel[c]))
            for s in self.wb.selections:                                 # trace: every own row of this class
                if s.profile == pr.id and s.cls == c:
                    self.note(s, a.id)

    def profile_unions(self, pkg: Package, pr) -> dict:
        """D12 (5), D41 (6), D73 U4 exception, D78: a narrowed union becomes a profile union with the Universe union's name,
        specializing it and redefining each dropped alternative [0..0], so that the narrowed member conforms in UML."""
        wb, out = self.wb, {}
        for un, (kept, dropped) in sorted(profile_unions(wb, pr.id).items()):
            e = self.m.add(pkg, Class(id=f'{pkg.id}.{local(un)}', name=local(un), origin=[f'Profile selection ({pr.id}, narrowed {un})']))
            e.generalizations.append(Generalization(self.ub.tref(un)))
            for alt in dropped:
                a = next(x for x in wb.unions[un] if x.name == alt)
                p = self.ub.prop(e, f'{e.id}.{alt}', alt, a.type, 0, 0)
                p.redefined.append(f'{self.ub.tref(un)}.{alt}')
                if self.nm.is_assoc(a.type):
                    p.aggregation = 'composite' if wb.type_kind(a.type) == 'union' else AGGREGATION.get(a.embedding, 'composite')
                    self.ub.association(pkg, e.id, p, self.nm.assoc_name(un, alt, a.type))
            out[un] = e.id
        return out

    def profile_classes(self, pkg: Package, pr):
        wb = self.wb
        punions = self.profile_unions(pkg, pr)
        rows = [s for s in wb.expand(pr.id) if wb.narrows(s)]
        for c in sorted({s.cls for s in rows}):
            uc = wb.classes[c]
            e = self.m.add(pkg, Class(id=f'{pkg.id}.{local(c)}', name=local(c), is_abstract=uc.abstract))
            e.generalizations.append(Generalization(self.ub.tref(c)))
            e.origin.append(f'Profile selection ({pr.id}, {c})')
        for s in rows:
            u = wb.universe_prop(s.cls, s.prop)
            owner = self.m.get(f'{pkg.id}.{local(s.cls)}')
            t = s.value_type or u.value_type; role = local(s.prop)
            lo, hi = card(s.min, card(u.min, 0)), card(s.max, card(u.max, INF))
            p = self.ub.prop(owner, f'{owner.id}.{role}', role, '', lo, hi, is_ordered=u.ordered)
            if u.value_type in punions:                                   # D78: typed by the profile union
                p.type, t = punions[u.value_type], u.value_type
            else:
                p.type = self.ub.tref(t)
            p.redefined.append(f'{self.ub.tref(u.cls)}.{role}')
            self.note(s, p.id)
            if self.nm.is_assoc(t):
                p.aggregation = 'composite' if wb.type_kind(t) == 'union' else AGGREGATION[u.embedding]
                a = self.ub.association(pkg, owner.id, p, self.nm.assoc_name(s.cls, role, t)); self.note(s, a.id)

    def rules(self, pkg: Package, pr):
        """GQ-07 RuleText; D56 recommended rows as warnings; D78 (5) the conformance rule."""
        wb = self.wb
        rules = [r for r in wb.rule_list if r.active and r.profile == pr.id]
        recs = [s for s in wb.selections if s.profile == pr.id and s.requirement == 'recommended' and s.prop]
        conf = pr.raw.get('conformsTo', '')
        need_conf = conf and not any('conformsTo' in r.then and conf in r.then for r in rules)
        if not (rules or recs or need_conf):
            return
        dt = self.ub.info_type(pkg, 'RuleInformation'); code = profile_code(wb, pr.id)
        if need_conf:
            a = self.ub.info_attr(dt, conformance_attr(code), 'common:RuleText', rule_text(
                [('profile', pr.id), ('appliesTo', pr.roots[0]), ('kind', 'consistency'), ('severity', 'violation'),
                 ('then', f'schema:subjectOf/dcterms:conformsTo has value <{conf}>')]))
            self.note(pr, a.id)
        for r in rules:
            a = self.ub.info_attr(dt, rule_attr(r.id), 'common:RuleText', rule_text(
                [('profile', r.profile), ('appliesTo', r.applies_to), ('kind', r.kind), ('severity', r.severity),
                 ('if', r.if_), ('then', r.then), ('properties', r.group)]))
            self.note(r, a.id)
        for s in recs:
            a = self.ub.info_attr(dt, rec_attr(code, s.cls, s.prop), 'common:RuleText', rule_text(
                [('profile', pr.id), ('appliesTo', s.cls), ('kind', 'consistency'), ('severity', 'warning'), ('then', f'{s.prop} present')]))
            self.note(s, a.id)


def build_model(wb: Workbook) -> tuple[Model, dict]:
    """Stages 2 and 4: the Universe and the profile packages in one model."""
    ub = UniverseBuilder(wb)
    ub.build()
    ProfileBuilder(ub).build()
    return ub.m, dict(ub.trace)
