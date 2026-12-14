"""XMI reader (RM-01) with the input check (GEN-06).

GEN-01: the tool reads exactly this one file. GEN-04: nothing of the model generator's code is imported.

Reads one canonical XMI 2.5.1 / UML 2.5 file (interface specification section 2): every UML attribute is a child
element; a missing element has its UML default. The reader keeps the elements as `Element` objects keyed by `xmi:id`
and resolves `xmi:idref` and the three `PrimitiveTypes.xmi` hrefs. It knows nothing about CDIF conventions; those are
in `resolve`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from lxml import etree

XMI_NS = 'http://www.omg.org/spec/XMI/20131001'
UML_NS = 'http://www.omg.org/spec/UML/20131001'
XMI_ID = f'{{{XMI_NS}}}id'
XMI_TYPE = f'{{{XMI_NS}}}type'
XMI_IDREF = f'{{{XMI_NS}}}idref'
XMI_UUID = f'{{{XMI_NS}}}uuid'

# GEN-06: the UML items of interface spec section 2 (UCMIS items plus the four D81 extension items)
ALLOWED_TYPES = {
    'uml:Package', 'uml:Class', 'uml:DataType', 'uml:Enumeration', 'uml:EnumerationLiteral', 'uml:PrimitiveType',
    'uml:Property', 'uml:Association', 'uml:Generalization', 'uml:Dependency', 'uml:Comment',
    'uml:LiteralInteger', 'uml:LiteralUnlimitedNatural', 'uml:LiteralString', 'uml:LiteralBoolean',
}
ALLOWED_TAGS = {
    'name', 'value', 'lowerValue', 'upperValue', 'type', 'ownedComment', 'annotatedElement', 'body', 'ownedAttribute',
    'association', 'memberEnd', 'packagedElement', 'isReadOnly', 'defaultValue', 'ownedEnd', 'aggregation',
    'generalization', 'general', 'ownedLiteral', 'client', 'supplier', 'redefinedProperty', 'isAbstract', 'isOrdered',
}
PRIMITIVE_HREFS = {'String', 'Integer', 'Boolean'}


class InputError(ValueError):
    """The XMI holds items outside interface spec section 2 (GEN-06)."""


@dataclass
class Element:
    id: str
    type: str                          # 'uml:Class', ...
    tag: str                           # 'packagedElement', 'ownedAttribute', ...
    uuid: str | None
    parent: Element | None
    node: etree._Element = field(repr=False)
    children: list[Element] = field(default_factory=list, repr=False)

    def text(self, tag: str) -> str | None:
        """Text of a child element holding a UML attribute (`name`, `isAbstract`, `body`, ...)."""
        for c in self.node:
            if isinstance(c.tag, str) and c.tag == tag:
                return c.text
        return None

    def ref(self, tag: str) -> str | None:
        """`xmi:idref` of a child reference element, or `prim:<Name>` for a PrimitiveTypes.xmi href."""
        for c in self.node:
            if isinstance(c.tag, str) and c.tag == tag:
                return _ref_of(c)
        return None

    def refs(self, tag: str) -> list[str]:
        return [r for c in self.node if isinstance(c.tag, str) and c.tag == tag for r in [_ref_of(c)] if r]

    def owned(self, tag: str) -> list[Element]:
        return [c for c in self.children if c.tag == tag]

    @property
    def name(self) -> str | None:
        return self.text('name')

    def flag(self, tag: str) -> bool:
        return (self.text(tag) or 'false') == 'true'


def _ref_of(c: etree._Element) -> str | None:
    if c.get(XMI_IDREF):
        return c.get(XMI_IDREF)
    href = c.get('href')
    if href:
        return 'prim:' + href.rsplit('#', 1)[1]
    return None


@dataclass
class Document:
    path: Path
    model: Element
    by_id: dict[str, Element]

    def get(self, xid: str) -> Element:
        return self.by_id[xid]


def read(path: str | Path) -> Document:
    """RM-01, GEN-06: parse the XMI, index elements by `xmi:id`, check the items used."""
    path = Path(path)
    tree = etree.parse(str(path), etree.XMLParser(remove_comments=True, resolve_entities=False, no_network=True))
    root = tree.getroot()
    if root.tag != f'{{{XMI_NS}}}XMI':
        raise InputError(f'{path}: root element is {root.tag}, expected xmi:XMI (XMI 2.5.1)')
    models = [c for c in root if isinstance(c.tag, str) and c.tag == f'{{{UML_NS}}}Model']
    if len(models) != 1:
        raise InputError(f'{path}: expected one uml:Model in namespace {UML_NS}, found {len(models)}')
    problems: list[str] = []
    by_id: dict[str, Element] = {}

    def build(node: etree._Element, parent: Element | None) -> Element | None:
        tag = node.tag if not node.tag.startswith('{') else etree.QName(node).localname
        xtype = node.get(XMI_TYPE)
        xid = node.get(XMI_ID)
        if parent is not None and tag not in ALLOWED_TAGS:
            problems.append(f'unknown element <{tag}> in {parent.id}')
        if xtype and xtype not in ALLOWED_TYPES:
            problems.append(f'{xid or tag}: metaclass {xtype} is outside interface spec section 2')
        href = node.get('href')
        if href and href.rsplit('#', 1)[1] not in PRIMITIVE_HREFS:
            problems.append(f'{parent.id if parent else "?"}: href to {href} (only String, Integer, Boolean are allowed)')
        if xid is None:
            return None
        el = Element(xid, xtype or 'uml:Model', tag, node.get(XMI_UUID), parent, node)
        if xid in by_id:
            problems.append(f'duplicate xmi:id {xid}')
        by_id[xid] = el
        for c in node:
            if isinstance(c.tag, str):
                child = build(c, el)
                if child is not None:
                    el.children.append(child)
        return el

    model = build(models[0], None)
    assert model is not None
    model.type = 'uml:Model'
    for el in by_id.values():                      # dangling references
        for c in el.node:
            if isinstance(c.tag, str) and c.get(XMI_IDREF) and c.get(XMI_IDREF) not in by_id:
                problems.append(f'{el.id}: <{c.tag}> refers to unknown xmi:id {c.get(XMI_IDREF)}')
    if problems:
        raise InputError(f'{path}: {len(problems)} problem(s):\n  ' + '\n  '.join(problems[:50]))
    return Document(path, model, by_id)


def multiplicity(prop: Element) -> tuple[int, int | None]:
    """(lower, upper); upper None = unbounded. Missing lowerValue/upperValue element = 1; element without value = 0."""
    def bound(tag: str) -> int | None:
        for c in prop.children:
            if c.tag == tag:
                v = c.text('value')
                if v is None:
                    return 0
                return None if v == '*' else int(v)
        return 1
    lo = bound('lowerValue')
    return (lo if lo is not None else 0), bound('upperValue')


def default_value(prop: Element) -> str | int | bool | None:
    """The defaultValue literal, typed by its metaclass (LiteralString, LiteralInteger, LiteralBoolean; D81)."""
    for c in prop.children:
        if c.tag == 'defaultValue':
            v = c.text('value')
            if c.type == 'uml:LiteralInteger':
                return int(v) if v is not None else 0
            if c.type == 'uml:LiteralBoolean':
                return (v or 'false') == 'true'
            return v if v is not None else ''
    return None
