"""Stage 3: write the in-memory model as canonical XMI (GENERATOR_PLAN.md).

Canonical, element style as DDI-CDI 1.1b (D48 (1)): every metaclass feature is a child element (<name>, <type
xmi:idref>, <lowerValue>), xmi:id / xmi:uuid / xmi:type as attributes. UML 2.5 / XMI 2.5.1, both namespaces
20131001; the UML standard primitive types by href to the OMG PrimitiveTypes library (D46).

Ids (D42): xmi:id as created in the model; unnamed sub-elements get the owner's id plus a suffix
(.generalization, .ownedComment, .lowerValue, .upperValue, .defaultValue, .specification; the association's
.ownedEnd is a model element). xmi:uuid = the XMI namespace IRI of the element's package + '#' + xmi:id; the three
containers use https://w3id.org/cdif/xmi/ (D48 (2), D76 (3)).

Order (D48 (5)): packaged elements as sorted by the model; attributes and ends in workbook row order; features of
an element in one fixed order. Output is deterministic: the same workbook gives a byte-identical file.
"""
from __future__ import annotations
from xml.sax.saxutils import escape, quoteattr
from .model import Model, Package, Property, Association, Dependency, Enumeration, PrimitiveType, DataType, HREF, STAR

UML_NS = 'http://www.omg.org/spec/UML/20131001'
XMI_NS = 'http://www.omg.org/spec/XMI/20131001'
PRIMITIVES_HREF = 'http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#'
CONTAINER_NS = 'https://w3id.org/cdif/xmi/'
INDENT = '  '

UML_TYPE = {'Model': 'uml:Model', 'Package': 'uml:Package', 'Class': 'uml:Class', 'DataType': 'uml:DataType',
            'PrimitiveType': 'uml:PrimitiveType', 'Enumeration': 'uml:Enumeration', 'EnumerationLiteral': 'uml:EnumerationLiteral',
            'Property': 'uml:Property', 'Association': 'uml:Association', 'Dependency': 'uml:Dependency'}


class XmiWriter:
    def __init__(self, model: Model, namespaces: dict[str, str]):
        """namespaces: xmi prefix (first id segment) -> XMI namespace IRI (Namespaces: XMI namespace IRI; profiles)."""
        self.m, self.ns, self.out = model, namespaces, []

    # ------------------------------------------------------------ primitives of the output
    def uuid(self, xid: str) -> str:
        head = xid.split('.', 1)[0]
        base = self.ns.get(head, CONTAINER_NS) if '.' in xid or head in self.ns else CONTAINER_NS
        return base + '#' + xid

    def open(self, d: int, tag: str, xid: str, kind: str):
        self.out.append(f'{INDENT * d}<{tag} xmi:id={quoteattr(xid)} xmi:uuid={quoteattr(self.uuid(xid))} xmi:type="{kind}">')

    def close(self, d: int, tag: str):
        self.out.append(f'{INDENT * d}</{tag}>')

    def leaf(self, d: int, tag: str, text):
        self.out.append(f'{INDENT * d}<{tag}>{escape(str(text))}</{tag}>')

    def ref(self, d: int, tag: str, target: str, kind_if_href: str = 'uml:PrimitiveType'):
        if target.startswith(HREF):
            self.out.append(f'{INDENT * d}<{tag} href="{PRIMITIVES_HREF}{target[len(HREF):]}" xmi:type="{kind_if_href}"/>')
        else:
            if target not in self.m.index:
                raise KeyError(f'unresolved reference {target} ({tag})')
            self.out.append(f'{INDENT * d}<{tag} xmi:idref={quoteattr(target)}/>')

    def value_spec(self, d: int, tag: str, xid: str, kind: str, value):
        """lowerValue / upperValue / defaultValue / specification. A LiteralInteger 0 is written without value
        (its default), as in DDI-CDI."""
        if kind == 'LiteralInteger' and value == 0:
            self.out.append(f'{INDENT * d}<{tag} xmi:id={quoteattr(xid)} xmi:uuid={quoteattr(self.uuid(xid))} xmi:type="uml:{kind}"/>')
            return
        self.open(d, tag, xid, 'uml:' + kind)
        if kind == 'LiteralBoolean':
            value = 'true' if value else 'false'
        self.leaf(d + 1, 'value', value)
        self.close(d, tag)

    def comment(self, d: int, e):
        if not e.comment:
            return
        cid = e.id + '.ownedComment'
        self.open(d, 'ownedComment', cid, 'uml:Comment')
        self.ref(d + 1, 'annotatedElement', e.id)
        self.leaf(d + 1, 'body', e.comment)
        self.close(d, 'ownedComment')

    # ------------------------------------------------------------ elements
    def property(self, d: int, tag: str, p: Property):
        self.open(d, tag, p.id, 'uml:Property')
        self.comment(d + 1, p)
        self.value_spec(d + 1, 'lowerValue', p.id + '.lowerValue', 'LiteralInteger', p.lower)
        self.value_spec(d + 1, 'upperValue', p.id + '.upperValue', 'LiteralUnlimitedNatural', '*' if p.upper == STAR else p.upper)
        if p.name:
            self.leaf(d + 1, 'name', p.name)
        if p.is_read_only:
            self.leaf(d + 1, 'isReadOnly', 'true')
        if p.is_ordered:
            self.leaf(d + 1, 'isOrdered', 'true')
        if not p.is_unique:
            self.leaf(d + 1, 'isUnique', 'false')
        if p.aggregation != 'none':
            self.leaf(d + 1, 'aggregation', p.aggregation)
        if p.association:
            self.ref(d + 1, 'association', p.association)
        for r in p.redefined:
            self.ref(d + 1, 'redefinedProperty', r)
        if p.default is not None:
            self.value_spec(d + 1, 'defaultValue', p.id + '.defaultValue', p.default.kind, p.default.value)
        if p.type:
            self.ref(d + 1, 'type', p.type)
        self.close(d, tag)

    def classifier(self, d: int, e):
        self.open(d, 'packagedElement', e.id, UML_TYPE[e.kind])
        self.comment(d + 1, e)
        self.leaf(d + 1, 'name', e.name)
        if getattr(e, 'is_abstract', False):
            self.leaf(d + 1, 'isAbstract', 'true')
        for g in e.generalizations:
            gid = e.id + '.generalization'
            self.open(d + 1, 'generalization', gid, 'uml:Generalization')
            self.ref(d + 2, 'general', g.general)
            self.close(d + 1, 'generalization')
        for a in e.attributes:
            self.property(d + 1, 'ownedAttribute', a)
        if isinstance(e, Enumeration):
            for l in e.literals:
                self.open(d + 1, 'ownedLiteral', l.id, 'uml:EnumerationLiteral')
                self.comment(d + 2, l)
                self.leaf(d + 2, 'name', l.name)
                if l.specification is not None:
                    self.value_spec(d + 2, 'specification', l.id + '.specification', l.specification.kind, l.specification.value)
                self.close(d + 1, 'ownedLiteral')
        self.close(d, 'packagedElement')

    def association(self, d: int, a: Association):
        self.open(d, 'packagedElement', a.id, 'uml:Association')
        self.comment(d + 1, a)
        self.leaf(d + 1, 'name', a.name)
        for m in a.member_ends:
            self.ref(d + 1, 'memberEnd', m)
        self.property(d + 1, 'ownedEnd', a.owned_end)
        self.close(d, 'packagedElement')

    def dependency(self, d: int, x: Dependency):
        self.open(d, 'packagedElement', x.id, 'uml:Dependency')
        self.comment(d + 1, x)
        self.leaf(d + 1, 'name', x.name)
        self.ref(d + 1, 'client', x.client)
        self.ref(d + 1, 'supplier', x.supplier)
        self.close(d, 'packagedElement')

    def package(self, d: int, p: Package, tag: str = 'packagedElement'):
        if tag == 'uml:Model':                                         # the root: its type is the tag
            self.out.append(f'{INDENT * d}<uml:Model xmi:id={quoteattr(p.id)} xmi:uuid={quoteattr(self.uuid(p.id))}>')
        else:
            self.open(d, tag, p.id, UML_TYPE[p.kind])
        self.comment(d + 1, p)
        self.leaf(d + 1, 'name', p.name)
        for e in p.members:
            if isinstance(e, Package):
                self.package(d + 1, e)
            elif isinstance(e, Association):
                self.association(d + 1, e)
            elif isinstance(e, Dependency):
                self.dependency(d + 1, e)
            else:
                self.classifier(d + 1, e)
        self.close(d, tag)

    def write(self) -> str:
        self.out = ['<?xml version="1.0" encoding="UTF-8"?>',
                    '<!-- Generated by the CDIF model generator (generator/) from workbook_src; do not edit (D27). -->',
                    f'<xmi:XMI xmlns:uml="{UML_NS}" xmlns:xmi="{XMI_NS}">']
        self.package(1, self.m, 'uml:Model')
        self.out.append('</xmi:XMI>')
        return '\n'.join(self.out) + '\n'


def write_xmi(model: Model, wb, path: str) -> str:
    ns = {n.xmi_prefix: n.xmi_iri for n in wb.namespaces.values()}
    ns.update({p.id: f'https://w3id.org/cdif/{p.id}/xmi/' for p in wb.profiles.values()})    # D42 (4)
    text = XmiWriter(model, ns).write()
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    return text
