"""The resolved model (spec section 3): everything the writers need, computed once from the XMI (RM-12).

All objects keep the `xmi:id` they come from (RM-09). Writers read these objects only, never the XMI.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Kind = Literal['union', 'reference', 'catalogue', 'abstract', 'value', 'ordinary', 'langstring', 'datatype',
               'enumeration', 'primitive', 'pattern', 'xsd', 'info', 'profile-class', 'profile-union']
Identity = Literal['required', 'optional', 'forbidden']
Embedding = Literal['composite', 'shared', 'none']


@dataclass
class Comment:
    """RM-08: the rST comment split into its sections (interface spec 8), with a plain-text form of each."""
    rst: str
    sections: dict[str, str] = field(default_factory=dict)        # title -> rST body
    plain: dict[str, str] = field(default_factory=dict)           # title -> plain text (TXT-02)

    def description(self) -> str:
        """Definition, then Source definition, as plain text (JS-08, SH-08, PY-07)."""
        return '\n\n'.join(self.plain[s] for s in ('Definition', 'Source definition') if self.plain.get(s))


@dataclass
class Package:
    id: str
    name: str
    role: Literal['model', 'container', 'vocabulary', 'reserved', 'profile', 'composite']
    prefix: str | None = None              # rdfNamespacePrefix
    namespace: str | None = None           # rdfNamespaceUri
    info: dict[str, dict[str, Any]] = field(default_factory=dict)   # information data type name -> attribute -> value
    comment: Comment | None = None


@dataclass
class Alternative:
    """One flattened alternative of a union-typed property (interface spec 4.4)."""
    type: str                              # classifier xmi:id or 'prim:String' ...
    embedding: Embedding | None            # for class alternatives (5.4); None for literal types
    via: str                               # xmi:id of the union property it comes from


@dataclass
class Property:
    id: str
    name: str
    owner: str                             # xmi:id of the classifier that owns it (after inheritance: where declared)
    key: str                               # serialized JSON key: CURIE or '@keyword' (5.1)
    iri: str | None                        # property IRI (None for '@' keywords)
    vocab: str | None                      # vocabulary prefix of the property
    type: str                              # classifier xmi:id or 'prim:String' / 'prim:Integer' / 'prim:Boolean'
    lower: int
    upper: int | None                      # None = unbounded
    ordered: bool = False
    embedding: Embedding | None = None     # aggregation of the navigable end; None for plain attributes
    association: str | None = None
    default: str | int | bool | None = None
    redefines: str | None = None           # xmi:id of the redefined (Universe) property
    read_only: bool = False
    alternatives: list[Alternative] = field(default_factory=list)   # flattened union alternatives, else [one]
    comment: Comment | None = None

    @property
    def repeatable(self) -> bool:
        return self.upper is None or self.upper > 1


@dataclass
class Classifier:
    id: str
    name: str
    package: str                           # xmi:id of the owning package
    metaclass: str                         # 'uml:Class', ...
    kind: Kind
    curie: str | None = None               # prefix:Name, where the package has a prefix
    iri: str | None = None
    general: str | None = None             # single Generalization (D17)
    abstract: bool = False
    type_values: list[str] = field(default_factory=list)          # CURIEs (4.2)
    identity: Identity = 'forbidden'                              # 4.3
    co_types: list[str] = field(default_factory=list)             # supplier xmi:ids of _coType_ (6)
    rdf_types: list[str] = field(default_factory=list)            # supplier xmi:ids of _rdfType_
    own: list[Property] = field(default_factory=list)             # ownedAttribute, file order
    properties: list[Property] = field(default_factory=list)      # flattened: inherited + own, redefinitions applied (4.1)
    literals: list[tuple[str, str]] = field(default_factory=list) # enumeration: (literal name, serialized value) (4.5)
    pattern: str | None = None             # pattern type regex, or xsd lexical pattern (4.6)
    base: str | None = None                # base type of a pattern / xsd type
    comment: Comment | None = None
    universe: str | None = None            # profile class / union: the Universe classifier it narrows

    def prop(self, key: str) -> Property | None:
        return next((p for p in self.properties if p.key == key), None)


@dataclass
class Rule:
    id: str                                # xmi:id of the RuleInformation attribute
    name: str                              # ruleCORE08 ...
    package: str
    line: str
    profile: str | None                    # profile package xmi:id; None for Universe rules
    applies_to: str                        # classifier xmi:id
    kind: str
    severity: Literal['violation', 'warning']
    condition: Any = None                  # AST of `if` (rule_grammar)
    effect: Any = None                     # AST of `then`
    groups: list[list[str]] | None = None  # `properties` of the group kinds
    message: str = ''                      # plain-text Definition (D83 (7))
    places: list[str] = field(default_factory=list)   # concrete classes the rule is placed on (RT-01, copy-down)
    composed: tuple[str, str] | None = None            # `profiles A and B composed` in the condition (RT-04)


@dataclass
class Profile:
    id: str                                # package xmi:id = profile name (cdifCore ...)
    title: str
    conforms_to: str | None                # conformance IRI from the conformance rule (7.3)
    roots: list[str]                       # profileRoot classifier xmi:ids
    form: Literal['array', 'single-or-array']
    selection: dict[str, list[str]]        # Universe class xmi:id -> selected Universe property xmi:ids
    narrowed: dict[str, str]               # '<Universe class xmi:id>.<property name>' -> profile property xmi:id; equals the
                                           # Universe property xmi:id when the class owns it (see scope.narrowing)
    profile_classes: dict[str, str]        # Universe class xmi:id -> profile class xmi:id
    profile_unions: dict[str, str]         # Universe union xmi:id -> profile union xmi:id
    rules: list[str] = field(default_factory=list)
    property_notes: dict[str, dict[str, str]] = field(default_factory=dict)   # class -> property name -> note
    comment: Comment | None = None

    @property
    def closure(self) -> list[str]:
        """The profiles of the profile's entry point: the profile alone, which stands alone (D93, IS 7.3)."""
        return [self.id]

    @property
    def base(self) -> str:
        """The base IRI of the entry point's SHACL graphs: the conformance IRI (IS 7.3)."""
        return self.conforms_to or ''


@dataclass
class Composite:
    """A composite profile (IS 3, IS 6, IS 7.3; D92, D93): a package in CDIFComposites whose `_hasMember_`
    Dependencies name its member profiles. A record of the composite satisfies every member (conjunction)."""
    id: str                                # package xmi:id = composite name (CoreDiscovery ...)
    title: str
    entry_iri: str                         # PackageInformation.entryIri: base of the SHACL entry graph
    members: list[str]                     # member profile xmi:ids, in Dependency order
    roots: list[str]                       # the members' profileRoot classes, in member order, each once
    comment: Comment | None = None

    @property
    def closure(self) -> list[str]:
        """The profiles of the composite's entry point: its members (D93)."""
        return list(self.members)

    @property
    def base(self) -> str:
        return self.entry_iri


Entry = Profile | Composite
"""An entry point: a profile, which stands alone, or a composite of profiles (D93)."""


@dataclass
class Model:
    source: str
    release: tuple[str, str]               # (majorVersion, minorVersion) of CDIFModels.PackageInformation (GEN-07)
    title: str
    packages: dict[str, Package]
    classifiers: dict[str, Classifier]
    properties: dict[str, Property]
    rules: dict[str, Rule]
    profiles: dict[str, Profile]           # model order
    prefixes: dict[str, str]               # prefix -> namespace, from PackageInformation (CTX-01)
    warnings: list[str] = field(default_factory=list)
    composites: dict[str, Composite] = field(default_factory=dict)   # model order (D93)

    def entries(self) -> list[Entry]:
        """Every entry point: the profiles, then the composites, in model order."""
        return [*self.profiles.values(), *self.composites.values()]

    def classifier_by_curie(self, curie: str) -> Classifier | None:
        return next((c for c in self.classifiers.values() if c.curie == curie and c.kind not in ('profile-class', 'profile-union')), None)

    def subclasses(self, cid: str) -> list[str]:
        """All classifiers below cid (Universe only), sorted by xmi:id."""
        out, todo = [], [cid]
        while todo:
            x = todo.pop()
            for c in self.classifiers.values():
                if c.general == x and c.kind not in ('profile-class', 'profile-union'):
                    out.append(c.id)
                    todo.append(c.id)
        return sorted(out)

    def expand(self, curie: str) -> str:
        p, _, local = curie.partition(':')
        return self.prefixes[p] + local
