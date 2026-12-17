"""Build the resolved model from the XMI (spec section 3, RM-02 to RM-11).

Interface specification sections are cited as "IS x.y".
"""
from __future__ import annotations

import re
from typing import Any

from . import text
from ._vendor import rule_grammar as grammar  # GEN-05: vendored reference parser
from .model import Alternative, Classifier, Comment, Composite, Model, Package, Profile, Property, Rule
from .reader import Document, Element, default_value, multiplicity, read

RESERVED = ('unions', 'patterns', 'common')
INFO_TYPES = ('PackageInformation', 'KeyInformation', 'LiteralInformation', 'PatternInformation', 'RuleInformation',
              'SelectionInformation', 'PropertyInformation')
CLASSIFIER_TYPES = ('uml:Class', 'uml:DataType', 'uml:Enumeration', 'uml:PrimitiveType')


class ModelError(ValueError):
    pass


def lower_camel(s: str) -> str:
    return s[:1].lower() + s[1:]


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def load(path: str) -> Model:
    return Resolver(read(path)).resolve()


class Resolver:
    def __init__(self, doc: Document):
        self.doc = doc
        self.errors: list[str] = []
        self.warnings: list[str] = []

    # ------------------------------------------------------------------ entry
    def resolve(self) -> Model:
        doc = self.doc
        self.packages = self._packages()
        mi = self.packages[doc.model.id].info.get('PackageInformation', {})
        self.prefixes: dict[str, str] = {str(p.prefix): str(p.namespace) for p in self.packages.values()
                                         if p.role == 'vocabulary' and p.prefix and p.namespace}
        self.classifiers: dict[str, Classifier] = {}
        self.props: dict[str, Property] = {}
        for el in doc.by_id.values():
            if el.type in CLASSIFIER_TYPES and el.tag == 'packagedElement':
                self.classifiers[el.id] = self._classifier(el)
        self._dependencies()
        for c in self.classifiers.values():
            if c.kind not in ('info',):
                c.own = [self._property(c, a) for a in doc.get(c.id).owned('ownedAttribute')]
                for p in c.own:
                    self.props[p.id] = p
        for c in self.classifiers.values():
            self._finish_classifier(c)
        for c in self.classifiers.values():
            c.properties = self._flatten(c)
        for c in self.classifiers.values():          # second pass: unions must be flattened first
            for p in c.properties:
                p.alternatives = self._alternatives(p)
        self.rules: dict[str, Rule] = {}
        self._rules()
        self.profiles = self._profiles()
        self.composites = self._composites()
        for r in self.rules.values():
            if r.profile:
                self.profiles[r.profile].rules.append(r.id)
        if self.errors:
            raise ModelError(f'{len(self.errors)} model error(s):\n  ' + '\n  '.join(self.errors[:60]))
        return Model(str(doc.path), (str(mi.get('majorVersion')), str(mi.get('minorVersion'))), str(mi.get('title')),
                     self.packages, dict(sorted(self.classifiers.items())), dict(sorted(self.props.items())),
                     dict(sorted(self.rules.items())), self.profiles, dict(sorted(self.prefixes.items())), self.warnings,
                     self.composites)

    # ------------------------------------------------------------------ packages (IS 3)
    def _packages(self) -> dict[str, Package]:
        out: dict[str, Package] = {}

        def visit(el: Element, role_of_children: str | None):
            for c in el.owned('packagedElement'):
                if c.type != 'uml:Package':
                    continue
                name = c.name or c.id
                if name in ('CDIFUniverse', 'CDIFProfiles', 'CDIFComposites'):
                    role = 'container'
                elif role_of_children in ('profile', 'composite'):
                    role = role_of_children
                else:
                    role = 'reserved' if name in RESERVED else 'vocabulary'
                out[c.id] = self._package(c, role)
                visit(c, {'CDIFProfiles': 'profile', 'CDIFComposites': 'composite'}.get(name))
        out[self.doc.model.id] = self._package(self.doc.model, 'model')
        visit(self.doc.model, None)
        return out

    def _package(self, el: Element, role: str) -> Package:
        info: dict[str, dict[str, Any]] = {}
        for c in el.owned('packagedElement'):
            if c.type == 'uml:DataType' and c.name in INFO_TYPES:
                info[c.name] = {str(a.name): default_value(a) for a in c.owned('ownedAttribute')}
        pi = info.get('PackageInformation', {})
        return Package(el.id, el.name or el.id, role, pi.get('rdfNamespacePrefix'), pi.get('rdfNamespaceUri'), info,  # type: ignore[arg-type]
                       self._comment(el))

    def _comment(self, el: Element) -> Comment | None:
        cs = el.owned('ownedComment')
        return text.parse(cs[0].text('body') or '') if cs else None

    def _pkg_of(self, el: Element) -> Package:
        p = el.parent
        while p is not None and p.id not in self.packages:
            p = p.parent
        assert p is not None
        return self.packages[p.id]

    # ------------------------------------------------------------------ classifiers (IS 4)
    def _classifier(self, el: Element) -> Classifier:
        pkg = self._pkg_of(el)
        name = el.name or el.id
        c = Classifier(el.id, name, pkg.id, el.type, 'ordinary', general=el.ref('generalization') or self._general(el),
                       abstract=el.flag('isAbstract'), comment=self._comment(el))
        if pkg.prefix:
            c.curie = f'{pkg.prefix}:{name}'
            c.iri = (pkg.namespace or '') + name
        if el.type == 'uml:DataType' and name in INFO_TYPES:
            c.kind = 'info'
        return c

    def _general(self, el: Element) -> str | None:
        for g in el.owned('generalization'):
            return g.ref('general')
        return None

    def _dependencies(self) -> None:
        for el in self.doc.by_id.values():
            if el.type != 'uml:Dependency':
                continue
            n = el.name or ''
            client, supplier = el.ref('client'), el.ref('supplier')
            if '_rdfType_' in n and client in self.classifiers:
                self.classifiers[client].rdf_types.append(supplier)  # type: ignore[arg-type]
            elif '_coType_' in n and client in self.classifiers:
                self.classifiers[client].co_types.append(supplier)  # type: ignore[arg-type]
            elif '_uses_' in n or '_hasMember_' in n:
                pass
            else:                                   # D93: profiles have no dependencies (no dependsOn)
                self.errors.append(f'{el.id}: dependency name {n!r} is not rdfType, coType, uses or hasMember (IS 6)')

    def _finish_classifier(self, c: Classifier) -> None:
        pkg = self.packages[c.package]
        if c.kind == 'info':
            return
        if c.metaclass == 'uml:Class':
            if pkg.role == 'profile':
                gen = self.classifiers.get(c.general or '')
                if gen and self.packages[gen.package].name == 'unions':
                    c.kind, c.universe = 'profile-union', gen.id
                else:
                    c.kind, c.universe = 'profile-class', c.general
            elif pkg.name == 'unions':
                c.kind = 'union'
            elif c.id == 'common.Resource':
                c.kind = 'reference'
            elif c.abstract and re.fullmatch(r'[A-Z][A-Za-z]*Properties', c.name):
                c.kind = 'catalogue'
            elif c.abstract:
                c.kind = 'abstract'
            elif self._identity(c) == 'forbidden':
                c.kind = 'value'
            else:
                c.kind = 'ordinary'
        elif c.metaclass == 'uml:DataType':
            c.kind = 'langstring' if c.id == 'common.LanguageTaggedValue' else 'datatype'
        elif c.metaclass == 'uml:Enumeration':
            c.kind = 'enumeration'
            li = pkg.info.get('LiteralInformation', {})
            for lit in self.doc.get(c.id).owned('ownedLiteral'):
                ln = lit.name or ''
                c.literals.append((ln, str(li.get(lower_camel(c.name) + cap(ln), ln))))
        elif c.metaclass == 'uml:PrimitiveType':
            c.base = c.general
            if pkg.name == 'patterns':
                c.kind = 'pattern'
                c.pattern = pkg.info.get('PatternInformation', {}).get(lower_camel(c.name))
            elif pkg.name == 'xsd':
                c.kind = 'xsd'
                c.pattern = pkg.info.get('PatternInformation', {}).get(c.name)
            else:
                c.kind = 'primitive'
        if c.kind in ('ordinary', 'value', 'abstract', 'profile-class'):
            c.identity = self._identity(c)  # type: ignore[assignment]
        if c.kind in ('ordinary', 'value'):
            c.type_values = self._type_values(c)

    def _ancestors(self, c: Classifier) -> list[Classifier]:
        out: list[Classifier] = []
        x: Classifier | None = c
        while x is not None:
            out.append(x)
            x = self.classifiers.get(x.general or '')
        return out

    def _identity(self, c: Classifier) -> str:
        """RM-04, IS 4.3: the nearest `id` attribute in the class and its ancestors."""
        for k in self._ancestors(c):
            for a in self.doc.get(k.id).owned('ownedAttribute'):
                if a.name == 'id':
                    return 'required' if multiplicity(a)[0] >= 1 else 'optional'
        return 'forbidden'

    def _type_values(self, c: Classifier) -> list[str]:
        """RM-04, IS 4.2: rdfType suppliers; else none for a value class; else the own CURIE."""
        if c.rdf_types:
            return [self.classifiers[s].curie or s for s in c.rdf_types]
        if c.kind == 'value':
            return []
        return [c.curie] if c.curie else []

    # ------------------------------------------------------------------ properties (IS 5)
    def _property(self, c: Classifier, a: Element) -> Property:
        lo, up = multiplicity(a)
        pkg = self.packages[c.package]
        redef = a.ref('redefinedProperty')
        key, vocab = self._key(c, a.name or '', pkg)
        p = Property(a.id, a.name or '', c.id, key, None, vocab, a.ref('type') or '', lo, up,
                     ordered=a.flag('isOrdered'), association=a.ref('association'), default=default_value(a),
                     redefines=redef, read_only=a.flag('isReadOnly'), comment=self._comment(a))
        if p.association:
            p.embedding = (a.text('aggregation') or 'none')  # type: ignore[assignment]
        if p.key and not p.key.startswith('@') and ':' in p.key:
            pre, _, local = p.key.partition(':')
            p.iri = self.prefixes.get(pre, '') + local if pre in self.prefixes else None
        return p

    def _key(self, c: Classifier, name: str, pkg: Package) -> tuple[str, str | None]:
        """RM-05, IS 5.1: PropertyInformation gives the CURIE; otherwise the class's vocabulary + KeyInformation key."""
        if pkg.role == 'profile' or c.kind in ('union', 'profile-union'):
            return name, None                        # narrowed / union properties: resolved from the redefined one
        pi = pkg.info.get('PropertyInformation', {}).get(lower_camel(c.name) + cap(name))
        if pi:
            return str(pi), str(pi).split(':', 1)[0]
        k = str(pkg.info.get('KeyInformation', {}).get(name, name))
        if k.startswith('@'):
            return k, pkg.prefix
        return f'{pkg.prefix}:{k}', pkg.prefix

    def _flatten(self, c: Classifier) -> list[Property]:
        """RM-03, IS 4.1: inherited + own properties, file order, a redefinition replaces the inherited property."""
        chain = list(reversed(self._ancestors(c)))
        out: list[Property] = []
        for k in chain:
            for p in k.own:
                if p.name == 'id' and k.kind not in ('union', 'profile-union', 'datatype', 'langstring'):
                    continue                          # `id` is written as @id (IS 4.3)
                target = self.props.get(p.redefines or '')
                if c.kind in ('profile-class', 'profile-union') and target is not None:
                    p.key, p.iri, p.vocab = target.key, target.iri, target.vocab
                idx = next((i for i, q in enumerate(out) if q.name == p.name), None)
                if idx is not None:
                    out[idx] = p
                else:
                    out.append(p)
        return out

    def _alternatives(self, p: Property) -> list[Alternative]:
        """RM-05, IS 4.4: union alternatives flattened; [0..0] alternatives of profile unions dropped."""
        t = self.classifiers.get(p.type)
        if t is None or t.kind not in ('union', 'profile-union'):
            return [Alternative(p.type, p.embedding, p.id)]
        out: list[Alternative] = []
        for q in t.properties:
            if q.upper == 0:
                continue
            out.extend(self._alternatives(q))
        seen, uniq = set(), []
        for a in out:
            if a.type not in seen:
                seen.add(a.type)
                uniq.append(a)
        return uniq

    # ------------------------------------------------------------------ rules (IS 7.4, RM-07)
    def _rules(self) -> None:
        for pkg in self.packages.values():
            el = next((c for c in self.doc.get(pkg.id).owned('packagedElement') if c.name == 'RuleInformation'), None)
            if el is None:
                continue
            for a in el.owned('ownedAttribute'):
                line = str(default_value(a) or '')
                try:
                    self.rules[a.id] = self._rule(a, pkg, line)
                except (grammar.GrammarError, KeyError, ValueError) as e:
                    self.errors.append(f'{a.id}: {e}')

    def _rule(self, a: Element, pkg: Package, line: str) -> Rule:
        f = parse_fields(line)
        cls = self._class_by_curie(f['appliesTo'])
        if cls is None:
            raise ValueError(f'appliesTo {f["appliesTo"]} is not a class of the model')
        com = self._comment(a)
        msg = com.plain.get('Definition', '') if com else ''
        if not msg:
            raise ValueError('rule without a Definition (D83 (7))')
        r = Rule(a.id, a.name or '', pkg.id, line, f.get('profile'), cls.id, f['kind'], f['severity'],  # type: ignore[arg-type]
                 message=msg)
        if 'if' in f:
            r.condition = grammar.parse_condition(f['if'])
            r.composed = _find_composed(r.condition)
        if 'then' in f:
            r.effect = grammar.parse_effect(f['then'])
        if 'properties' in f:
            r.groups = grammar.parse_group(f['properties'])
        concrete = [cls.id] if not cls.abstract else []
        r.places = sorted(concrete + [s for s in self._subclasses(cls.id) if not self.classifiers[s].abstract])
        for path_step in _steps(r.condition) + _steps(r.effect) + [x for g in (r.groups or []) for x in g]:
            if not any(p.key == path_step for c in [cls] + [self.classifiers[s] for s in self._subclasses(cls.id)]
                       for p in self._reachable_props(c)) and not any(p.key == path_step for p in self.props.values()):
                raise ValueError(f'path step {path_step} is not a property key of the model')
        return r

    def _reachable_props(self, c: Classifier) -> list[Property]:
        return c.properties

    def _subclasses(self, cid: str) -> list[str]:
        out, todo = [], [cid]
        while todo:
            x = todo.pop()
            for k in self.classifiers.values():
                if k.general == x and k.kind not in ('profile-class', 'profile-union'):
                    out.append(k.id)
                    todo.append(k.id)
        return sorted(out)

    def _class_by_curie(self, curie: str) -> Classifier | None:
        return next((c for c in self.classifiers.values() if c.curie == curie and c.metaclass == 'uml:Class'
                     and c.kind not in ('profile-class', 'profile-union')), None)

    # ------------------------------------------------------------------ profiles (IS 7, RM-06)
    def _profiles(self) -> dict[str, Profile]:
        out: dict[str, Profile] = {}
        for pkg in self.packages.values():
            if pkg.role != 'profile':
                continue
            pi = pkg.info.get('PackageInformation', {})
            sel_el = next((c for c in self.doc.get(pkg.id).owned('packagedElement') if c.name == 'SelectionInformation'), None)
            selection: dict[str, list[str]] = {}
            notes: dict[str, dict[str, str]] = {}
            for a in (sel_el.owned('ownedAttribute') if sel_el else []):
                cls = self.classifiers[a.ref('type') or '']
                ids = []
                for entry in str(default_value(a) or '').split():
                    pre, _, uml_name = entry.partition(':')
                    p = next((q for q in cls.properties if q.name == uml_name and q.vocab == pre), None)
                    if p is None:
                        self.errors.append(f'{a.id}: selected {entry} is not a property of {cls.id} (IS 7.1)')
                    else:
                        ids.append(p.id)
                selection[cls.id] = ids
                com = self._comment(a)
                if com and com.plain.get('Property notes'):
                    notes[cls.id] = _definition_list(com.plain['Property notes'])
            pclasses: dict[str, str] = {}
            punions: dict[str, str] = {}
            narrowed: dict[str, str] = {}
            for c in self.classifiers.values():
                if c.package != pkg.id or c.kind not in ('profile-class', 'profile-union'):
                    continue
                (punions if c.kind == 'profile-union' else pclasses)[c.universe or ''] = c.id
                for q in c.own:
                    if q.redefines:             # keyed by the class it narrows for, which may inherit the property (IS 7.2)
                        narrowed[f'{c.universe}.{q.redefines.rsplit(".", 1)[1]}'] = q.id
            conf = None
            own = sorted((r for r in self.rules.values() if r.profile == pkg.id), key=lambda r: (not r.name.endswith('Conformance'), r.id))
            for r in own:                     # IS 7.3: rule<CODE>Conformance, or a rule of the profile's own that states it
                m = re.fullmatch(r'schema:subjectOf/dcterms:conformsTo has value <([^>]+)>', parse_fields(r.line).get('then', ''))
                if m and not r.condition:
                    conf = m.group(1)
                    break
            out[pkg.id] = Profile(pkg.id, str(pi.get('title') or pkg.name), conf, str(pi.get('profileRoot') or '').split(),
                                  pi.get('repeatableValueForm') or 'array',  # type: ignore[arg-type]
                                  selection, narrowed, pclasses, punions, property_notes=notes, comment=pkg.comment)
        for prof in out.values():
            if not prof.conforms_to:
                self.errors.append(f'{prof.id}: no conformance rule with `has value <IRI>` (IS 7.3)')
        return out

    # ------------------------------------------------------------------ composites (IS 3, IS 6, IS 7.3; D92, D93)
    def _composites(self) -> dict[str, Composite]:
        """One composite per package in CDIFComposites, model order: its PackageInformation (title, entryIri) and its
        members, the suppliers of its `<Composite>_hasMember_<Profile>` Dependencies, in the model's profile order (IS 3:
        generators keep it; the canonical XMI sorts the Dependencies by xmi:id). Its roots are the members' roots in
        member order, each once."""
        out: dict[str, Composite] = {}
        for pkg in self.packages.values():
            if pkg.role != 'composite':
                continue
            pi = pkg.info.get('PackageInformation', {})
            members = []
            for el in self.doc.get(pkg.id).owned('packagedElement'):
                if el.type == 'uml:Dependency' and '_hasMember_' in (el.name or ''):
                    sup = el.ref('supplier') or ''
                    if el.ref('client') != pkg.id or sup not in self.profiles:
                        self.errors.append(f'{el.id}: hasMember must lead from the composite to a profile package (IS 6)')
                    elif sup not in members:
                        members.append(sup)
            rank = list(self.profiles)
            members.sort(key=rank.index)
            if len(members) < 2:
                self.errors.append(f'{pkg.id}: a composite has two or more members (IS 7.3), found {len(members)}')
            if not pi.get('entryIri'):
                self.errors.append(f'{pkg.id}: PackageInformation without entryIri (IS 3)')
            roots: list[str] = []
            for p in members:
                roots += [r for r in self.profiles[p].roots if r not in roots]
            out[pkg.id] = Composite(pkg.id, str(pi.get('title') or pkg.name), str(pi.get('entryIri') or '').rstrip('/'),
                                    members, roots, pkg.comment)
        return out


# ---------------------------------------------------------------------- helpers
def parse_fields(line: str) -> dict[str, str]:
    """IS 7.4: `key=value` fields separated by `; `; a quoted value may hold `;`, `=` and `\\"`."""
    out: dict[str, str] = {}
    i = 0
    while i < len(line):
        m = re.match(r'(\w+)=', line[i:])
        if not m:
            raise ValueError(f'rule text: expected key= at {i}: {line[i:i + 30]!r}')
        k = m.group(1)
        i += m.end()
        if line[i:i + 1] == '"':
            j, buf = i + 1, []
            while j < len(line):
                if line[j] == '\\' and line[j + 1:j + 2] == '"':     # only \" is an escape (IS 7.4)
                    buf.append('"'); j += 2; continue
                if line[j] == '"':
                    break
                buf.append(line[j]); j += 1
            v, i = ''.join(buf), j + 1
        else:
            j = line.find('; ', i)
            j = len(line) if j < 0 else j
            v, i = line[i:j], j
        out[k] = v
        if line[i:i + 2] == '; ':
            i += 2
    for k in ('appliesTo', 'kind', 'severity'):
        if k not in out:
            raise ValueError(f'rule text without {k}')
    return out


def _steps(ast: Any) -> list[str]:
    """CURIEs used as path steps in an AST."""
    out: list[str] = []
    if isinstance(ast, tuple) and ast and isinstance(ast[0], str):
        if ast[0] == 'prop':
            return [ast[1]]
        for x in ast[1:]:
            out += _steps(x)
    elif isinstance(ast, list):
        for x in ast:
            out += _steps(x)
    return out


def _find_composed(ast: Any) -> tuple[str, str] | None:
    if isinstance(ast, tuple) and ast and ast[0] == 'composed':
        return (ast[1], ast[2])
    if isinstance(ast, (tuple, list)):
        for x in (ast[1:] if isinstance(ast, tuple) else ast):
            r = _find_composed(x)
            if r:
                return r
    return None


def _definition_list(txt: str) -> dict[str, str]:
    out = {}
    for line in txt.splitlines():
        if ': ' in line:
            k, v = line.split(': ', 1)
            out[k.strip()] = v.strip()
    return out
