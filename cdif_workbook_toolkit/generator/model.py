"""Stage 2: an in-memory UML model, just the metaclasses the CDIF model uses (GENERATOR_PLAN.md).

Every element gets its xmi:id (D42) when it is created and is registered in its Model; a duplicate id raises. Types
are referenced by xmi:id, or by HREF + name for the UML standard primitive types (String, Integer, Boolean; D46, D48),
which the XMI writer (Stage 3) writes as href to the OMG PrimitiveTypes library.

Unnamed sub-elements (generalization, ownedEnd, lowerValue, upperValue, defaultValue, specification, ownedComment)
get their ids from the owner's id plus the fixed suffix (D42 (1)); the writer computes them, the model does not
register them, except the association's ownedEnd, which is a Property in its own right.
"""
from __future__ import annotations
from dataclasses import dataclass, field

HREF = 'href:'                                   # prefix of a type reference into the UML primitive types library
UML_PRIMITIVES = {'String', 'Integer', 'Boolean'}
STAR = '*'


class DuplicateId(ValueError):
    pass


@dataclass(eq=False)
class Element:
    id: str
    name: str = ''
    owner: 'Element | None' = field(default=None, repr=False)
    comment: str = ''                            # ownedComment body (Stage 5)
    origin: list = field(default_factory=list, repr=False)   # workbook records this element comes from

    kind = 'Element'


@dataclass
class ValueSpec:
    """LiteralString | LiteralInteger | LiteralBoolean | LiteralUnlimitedNatural (D72 GQ-05, GQ-25)."""
    kind: str
    value: object


def literal(value, type_ref: str) -> ValueSpec:
    """A default value of the right literal kind for a type reference."""
    if type_ref == HREF + 'Integer':
        return ValueSpec('LiteralInteger', int(value))
    if type_ref == HREF + 'Boolean':
        return ValueSpec('LiteralBoolean', str(value).strip().lower() == 'true')
    return ValueSpec('LiteralString', str(value))


@dataclass(eq=False)
class Property(Element):
    type: str = ''                               # xmi:id or HREF + name
    lower: int = 0
    upper: object = 1                            # int or STAR
    is_ordered: bool = False
    is_unique: bool = True
    is_read_only: bool = False
    aggregation: str = 'none'                    # none | shared | composite (D19, D47)
    default: ValueSpec | None = None
    association: str = ''                        # xmi:id of the association, for ends
    redefined: list = field(default_factory=list)  # xmi:ids of redefined properties (D12, GQ-16, GQ-24)

    kind = 'Property'


@dataclass(eq=False)
class Generalization:
    general: str                                 # xmi:id of the general classifier, or HREF + name


@dataclass(eq=False)
class Classifier(Element):
    is_abstract: bool = False
    generalizations: list = field(default_factory=list)   # [Generalization]; at most one (D12 (2), D17)
    attributes: list = field(default_factory=list)        # [Property], workbook row order (D48 (5))


@dataclass(eq=False)
class Class(Classifier):
    kind = 'Class'


@dataclass(eq=False)
class DataType(Classifier):
    kind = 'DataType'


@dataclass(eq=False)
class PrimitiveType(Classifier):
    kind = 'PrimitiveType'


@dataclass(eq=False)
class EnumerationLiteral(Element):
    specification: ValueSpec | None = None       # where the serialized Value differs from the name (GQ-23)
    kind = 'EnumerationLiteral'


@dataclass(eq=False)
class Enumeration(Classifier):
    literals: list = field(default_factory=list)
    kind = 'Enumeration'


@dataclass(eq=False)
class Association(Element):
    member_ends: list = field(default_factory=list)   # [navigable end id (owned by the class), owned end id]
    owned_end: Property | None = None
    kind = 'Association'


@dataclass(eq=False)
class Dependency(Element):
    client: str = ''
    supplier: str = ''
    kind = 'Dependency'


@dataclass(eq=False)
class Package(Element):
    members: list = field(default_factory=list)       # packaged elements, nested packages included
    kind = 'Package'

    ORDER = {'Package': 0, 'Class': 1, 'DataType': 2, 'PrimitiveType': 2, 'Enumeration': 3, 'Association': 4, 'Dependency': 5}

    def sort(self):
        """D48 (5): classes, data types, enumerations, associations, dependencies, each alphabetical; nested packages
        keep their insertion order (Namespaces / Profiles order)."""
        pk = [m for m in self.members if isinstance(m, Package)]
        rest = sorted((m for m in self.members if not isinstance(m, Package)), key=lambda m: (self.ORDER[m.kind], m.name))
        self.members = pk + rest
        for p in pk:
            p.sort()


class Model(Package):
    """The root (CDIFModels, D48 (2)) and the id registry."""
    kind = 'Model'

    def __init__(self, id: str, name: str):
        super().__init__(id=id, name=name)
        self.index: dict[str, Element] = {id: self}

    def register(self, e: Element) -> Element:
        if e.id in self.index:
            raise DuplicateId(f'xmi:id {e.id} created twice ({e.kind} and {self.index[e.id].kind})')
        self.index[e.id] = e
        return e

    def add(self, pkg: Package, e: Element) -> Element:
        self.register(e); e.owner = pkg; pkg.members.append(e)
        return e

    def attr(self, cls: Classifier, p: Property) -> Property:
        self.register(p); p.owner = cls; cls.attributes.append(p)
        return p

    def elements(self):
        return self.index.values()

    def get(self, id: str) -> Element:
        return self.index[id]
