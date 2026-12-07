"""Reader for the draft UML model (review-1.1/inputs/model/cdif-universe.xmi, canonical element style).

Classifiers keyed by their xmi:id (package prefix '.' name); property CURIEs as the draft's generators would derive them
(report 06 section 1.1): a prefixed name as written, an unprefixed one in the namespace of the owning class's package;
the name of an association end is the middle part of the association name <Source>_<role>_<Target>.
Profiles: the classes each CDIFProfiles package depends on, with the @selected-attributes notes.
"""
from __future__ import annotations
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

X = '{http://www.omg.org/spec/XMI/20131001}'
PRIM = {'String': 'String', 'Integer': 'Integer', 'Boolean': 'Boolean', 'Real': 'xsd:decimal'}
PKG_PREFIX = {'XMLSchemaDataTypes': 'xsd'}


@dataclass
class DProp:
    owner: str            # draft classifier id
    curie: str
    lower: str
    upper: str
    type: str             # draft classifier id or 'prim:<UML name>'
    association: str = ''
    xmi_id: str = ''
    alt: str = ''         # association ends: the role with the target name kept (has_DataStructureComponent)


@dataclass
class DClass:
    id: str
    name: str
    prefix: str
    kind: str
    abstract: bool
    generals: list[str] = field(default_factory=list)
    props: list[DProp] = field(default_factory=list)


@dataclass
class Draft:
    classes: dict[str, DClass]
    packages: dict[str, str]                       # package name -> RDF prefix (xmi:id of the vocabulary packages)
    profiles: dict[str, dict[str, list[str]]]      # profile package name -> {draft class id: selected attributes or []}


def _name(e) -> str | None:
    c = e.find('name')
    return c.text if c is not None else e.get('name')


def _bound(e, tag, default) -> str:
    c = e.find(tag)
    if c is None:
        return default
    v = c.find('value')
    return (v.text if v is not None and v.text is not None else ('0' if tag == 'lowerValue' else default)).strip()


def _flag(e, tag) -> bool:
    c = e.find(tag)
    return (e.get(tag) or (c.text if c is not None else 'false')) == 'true'


def role_of(assoc_name: str, src: str, tgt: str) -> str:
    """Middle part of <Source>_<role>_<Target>."""
    s = assoc_name
    if s.startswith(src + '_'):
        s = s[len(src) + 1:]
    if s.endswith('_' + tgt):
        s = s[:-len(tgt) - 1]
    return s


def read(path: str) -> Draft:
    root = ET.parse(path).getroot()
    ids = {e.get(X + 'id'): e for e in root.iter() if e.get(X + 'id')}
    classes: dict[str, DClass] = {}
    packages: dict[str, str] = {}
    for p in root.iter('packagedElement'):
        if p.get(X + 'type') == 'uml:Package' and '.' not in p.get(X + 'id') and p.get(X + 'id') not in ('CDIFUniverse', 'CDIFProfiles'):
            packages[_name(p)] = PKG_PREFIX.get(p.get(X + 'id'), p.get(X + 'id'))
    for e in root.iter('packagedElement'):
        t = e.get(X + 'type')
        if t not in ('uml:Class', 'uml:DataType', 'uml:Enumeration'):
            continue
        i = e.get(X + 'id')
        if i.endswith('.PackageInformation'):
            continue
        pre = i.split('.', 1)[0]
        c = DClass(i, _name(e), PKG_PREFIX.get(pre, pre), t.split(':')[1], _flag(e, 'isAbstract'),
                   [g.find('general').get(X + 'idref') for g in e.findall('generalization') if g.find('general') is not None])
        for a in e.findall('ownedAttribute'):
            ty = a.find('type')
            tref = (ty.get(X + 'idref') or 'prim:' + PRIM.get(re.split(r'[#/]', ty.get('href', ''))[-1],
                                                               re.split(r'[#/]', ty.get('href', ''))[-1])) if ty is not None else ''
            assoc = a.find('association')
            aid = assoc.get(X + 'idref') if assoc is not None else ''
            nm, alt = _name(a), ''
            if not nm and aid:
                tgt = ids.get(tref)
                an = _name(ids[aid]) or ''
                nm = role_of(an, c.name, _name(tgt) if tgt is not None else tref.split('.')[-1])
                alt = role_of(an, c.name, '\x00')
            if not nm:
                continue
            curie = nm if ':' in nm else f'{c.prefix}:{nm}'
            if alt and alt != nm:
                alt = alt if ':' in alt else f'{c.prefix}:{alt}'
            else:
                alt = ''
            c.props.append(DProp(i, curie, _bound(a, 'lowerValue', '1'), _bound(a, 'upperValue', '1'), tref,
                                 _name(ids[aid]) if aid else '', a.get(X + 'id'), alt))
        classes[i] = c
    profiles: dict[str, dict[str, list[str]]] = {}
    for p in root.iter('packagedElement'):
        if p.get(X + 'type') != 'uml:Package' or not p.get(X + 'id', '').startswith('profiles.'):
            continue
        sel = profiles.setdefault(_name(p), {})
        for d in p.findall('packagedElement'):
            if d.get(X + 'type') != 'uml:Dependency':
                continue
            sup = d.find('supplier').get(X + 'idref')
            body = d.find('ownedComment/body')
            attrs = []
            if body is not None and body.text and '@selected-attributes:' in body.text:
                attrs = [x.strip() for x in body.text.split(':', 1)[1].split(',') if x.strip()]
            sel[sup] = attrs
    return Draft(classes, packages, profiles)
