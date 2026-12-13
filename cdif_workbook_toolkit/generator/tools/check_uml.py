"""Checks a UML 2.5 XMI file against the constraints D12 relies on, plus D40 naming.
Reads canonical (element-style) XMI and EA-style (attribute-style) XMI alike.

Constraints checked (UML 2.5.1 names):
  Namespace::members_distinguishable   - no two properties with the same name among a classifier's members
                                         (owned + inherited); inheritance follows Classifier::inherit(),
                                         which drops an inherited member only if an owned member redefines it
  Property::redefined_property_inherited - a redefined property is a feature of an ancestor
  RedefinableElement::redefinition_consistent / Property::isConsistentWith
                                       - type conforms; multiplicity within the redefined one
  Dependency names unique per package (members_distinguishable for the package)
  Property::multiplicity_of_composite  - the opposite of a composite end has upper bound <= 1 (D77)
This is an approximation for a workspace without Eclipse UML2; the authoritative check is the UML2
Diagnostician in Eclipse/Papyrus.

Usage: python3 check_uml.py file.xmi
"""
import sys, collections
import xml.etree.ElementTree as ET

XMI = '{http://www.omg.org/spec/XMI/20131001}'
def xmi_attr(e, a):
    for k, v in e.attrib.items():
        if k.endswith('}' + a) or k == 'xmi:' + a: return v
    return None

def child_text(e, tag):
    v = e.get(tag)
    if v is not None: return v
    c = e.find(tag)
    if c is not None:
        if c.text and c.text.strip(): return c.text.strip()
        return c.get('value')
    return None

def refs(e, tag):
    out = []
    a = e.get(tag)
    if a: out += a.split()
    for c in e.findall(tag):
        r = xmi_attr(c, 'idref') or c.get('href')
        if r: out.append(r)
    return out

def bound(e, tag, default):
    c = e.find(tag)
    if c is None: return default
    v = c.get('value')
    if v is None:
        vv = c.find('value'); v = vv.text if vv is not None else None
    if v is None: return 0 if tag == 'lowerValue' else default
    return float('inf') if v.strip() == '*' else int(v)

def load(fn):
    root = ET.parse(fn).getroot()
    for p in list(root.iter()):
        for c in list(p):
            if c.tag.split('}')[-1] == 'Extension': p.remove(c)
    E = {}; parent = {}
    for p in root.iter():
        for c in p: parent[c] = p
    for e in root.iter():
        i = xmi_attr(e, 'id')
        if i: E[i] = e
    def typ(e): return xmi_attr(e, 'type') or ''
    def owner_id(e):
        p = parent.get(e)
        while p is not None and xmi_attr(p, 'id') is None: p = parent.get(p)
        return xmi_attr(p, 'id') if p is not None else None
    classifiers = {i: e for i, e in E.items() if typ(e) in ('uml:Class', 'uml:DataType')}
    props = {}
    for i, e in E.items():
        if typ(e) == 'uml:Property' and e.tag in ('ownedAttribute',):
            t = refs(e, 'type')
            props[i] = dict(id=i, name=child_text(e, 'name'), owner=owner_id(e),
                            type=t[0] if t else None, lower=bound(e, 'lowerValue', 1),
                            upper=bound(e, 'upperValue', 1), redefines=refs(e, 'redefinedProperty'))
    generals = collections.defaultdict(list)
    for i, e in classifiers.items():
        for g in e.findall('generalization'):
            generals[i] += refs(g, 'general')
    deps = [(owner_id(e), child_text(e, 'name'), i) for i, e in E.items() if typ(e) == 'uml:Dependency']
    names = {i: child_text(e, 'name') for i, e in E.items()}
    return classifiers, props, generals, deps, names

def composite_problems(fn):
    """Property::multiplicity_of_composite: where an association end is composite, the opposite end's upper bound
    is at most 1 (D77)."""
    root = ET.parse(fn).getroot()
    E = {xmi_attr(e, 'id'): e for e in root.iter() if xmi_attr(e, 'id')}
    out = []
    for i, a in E.items():
        if (xmi_attr(a, 'type') or '') != 'uml:Association':
            continue
        ends = refs(a, 'memberEnd')
        for k, m in enumerate(ends):
            e = E.get(m)
            if e is None or child_text(e, 'aggregation') != 'composite':
                continue
            for o in ends[:k] + ends[k + 1:]:
                oe = E.get(o)
                if oe is not None and bound(oe, 'upperValue', 1) > 1:
                    out.append(f"multiplicity_of_composite: {m} is composite, opposite end {o} has an upper bound > 1")
    return out


# UCMIS review version 1.0 item list, extended by the four items D81 adopts (1, 2, 4, 5)
UCMIS_TYPES = {'uml:Model', 'uml:Package', 'uml:Class', 'uml:Property', 'uml:Abstraction', 'uml:Association',
               'uml:Generalization', 'uml:DataType', 'uml:Enumeration', 'uml:EnumerationLiteral', 'uml:LiteralInteger',
               'uml:LiteralString', 'uml:LiteralUnlimitedNatural', 'uml:PrimitiveType', 'uml:Comment'}
D81_EXTENSION = {'uml:Dependency', 'uml:LiteralBoolean'}          # (1) Dependency, (4) LiteralBoolean default


def ucmis_problems(fn):
    """D81: every XMI element type is in the UCMIS item list or the D81 extension (Dependency, redefinedProperty,
    LiteralInteger/LiteralBoolean default values, defaultValue on Class attributes); in particular no
    EnumerationLiteral.specification and no aggregation on DataType attributes (D81 (3), (6))."""
    root = ET.parse(fn).getroot()
    out = []
    for e in root.iter():
        t = xmi_attr(e, 'type')
        if t and t not in UCMIS_TYPES | D81_EXTENSION and not e.get('href'):
            out.append(f"UCMIS: element type {t} ({xmi_attr(e, 'id')}) is not in UCMIS or the D81 extension")
        if t == 'uml:EnumerationLiteral' and any(c.tag.split('}')[-1] == 'specification' for c in e):
            out.append(f"UCMIS: EnumerationLiteral.specification on {xmi_attr(e, 'id')} (D81 (3): LiteralInformation)")
        if t == 'uml:DataType':
            for a in e:
                if a.tag.split('}')[-1] == 'ownedAttribute' and child_text(a, 'aggregation') not in (None, '', 'none'):
                    out.append(f"UCMIS: aggregation on the DataType attribute {xmi_attr(a, 'id')} (D81 (6))")
    return out


def vocabulary_problems(fn):
    """D82 (1): every attribute of a Universe vocabulary class (not id, not catalogue classes, not reserved packages)
    has its vocabulary stated: an attribute of the package's PropertyInformation named class (lowerCamel) + property
    (capitalised), or a member of the same name in the package's own catalogue class <Prefix>Properties."""
    root = ET.parse(fn).getroot()
    tag = lambda e: e.tag.split('}')[-1]
    universe = next((e for e in root.iter() if tag(e) == 'packagedElement' and child_text(e, 'name') == 'CDIFUniverse'), None)
    if universe is None:
        return []
    out = []
    for pkg in universe:
        if tag(pkg) != 'packagedElement' or child_text(pkg, 'name') in ('unions', 'patterns', 'common'):
            continue
        elems = [e for e in pkg if tag(e) == 'packagedElement']
        cat = next((e for e in elems if xmi_attr(e, 'type') == 'uml:Class' and (child_text(e, 'name') or '').endswith('Properties')
                    and child_text(e, 'isAbstract') == 'true'), None)
        cat_names = {child_text(a, 'name') for a in cat if tag(a) == 'ownedAttribute'} if cat is not None else set()
        pi = next((e for e in elems if xmi_attr(e, 'type') == 'uml:DataType' and child_text(e, 'name') == 'PropertyInformation'), None)
        pi_names = {child_text(a, 'name') for a in pi if tag(a) == 'ownedAttribute'} if pi is not None else set()
        for c in elems:
            if xmi_attr(c, 'type') != 'uml:Class' or c is cat:
                continue
            cn = child_text(c, 'name')
            for a in c:
                n = child_text(a, 'name') if tag(a) == 'ownedAttribute' else None
                if not n or n == 'id':
                    continue
                if cn[:1].lower() + cn[1:] + n[:1].upper() + n[1:] in pi_names:
                    continue
                if n not in cat_names:
                    out.append(f"D82 (1): {xmi_attr(a, 'id')} has no vocabulary: neither PropertyInformation nor the package's catalogue states it")
    return out


def main(fn):
    classifiers, props, generals, deps, names = load(fn)
    owned = collections.defaultdict(list)
    for p in props.values(): owned[p['owner']].append(p['id'])
    def ancestors(c, seen=None):
        seen = seen or set()
        for g in generals.get(c, []):
            if g not in seen: seen.add(g); ancestors(g, seen)
        return seen
    memo = {}
    def members(c):
        if c in memo: return memo[c]
        own = set(owned[c]); redefined = {r for p in own for r in props[p]['redefines']}
        inh = set()
        for g in generals.get(c, []):
            inh |= {m for m in members(g) if m not in redefined}
        memo[c] = own | inh
        return memo[c]
    qn = lambda pid: f"{names.get(props[pid]['owner'])}::{props[pid]['name']} ({pid})"
    problems = []
    for c in classifiers:
        by = collections.defaultdict(list)
        for m in members(c): by[props[m]['name']].append(m)
        for n, ms in by.items():
            if len(ms) > 1:
                problems.append(f"members_distinguishable: {c} has {len(ms)} members named '{n}': "
                                + ', '.join(sorted(ms)))
    for p in props.values():
        for r in p['redefines']:
            if r not in props:
                problems.append(f"{p['id']}: redefined property {r} not found"); continue
            if props[r]['owner'] not in ancestors(p['owner']):
                problems.append(f"redefined_property_inherited: {p['id']} redefines {r}, not a feature of an ancestor")
            rt, t = props[r]['type'], p['type']
            if t != rt and rt not in ancestors(t):
                problems.append(f"isConsistentWith (type): {p['id']} : {t} does not conform to {r} : {rt}")
            if p['lower'] < props[r]['lower'] or p['upper'] > props[r]['upper']:
                fmt = lambda x: '*' if x == float('inf') else str(x)
                problems.append(f"isConsistentWith (multiplicity): {p['id']} [{fmt(p['lower'])}..{fmt(p['upper'])}] "
                                f"not within {r} [{fmt(props[r]['lower'])}..{fmt(props[r]['upper'])}]")
    problems += composite_problems(fn)
    problems += ucmis_problems(fn)
    problems += vocabulary_problems(fn)
    seen = collections.Counter((o, n) for o, n, _ in deps)
    for (o, n), k in seen.items():
        if k > 1: problems.append(f"members_distinguishable: package {o} has {k} dependencies named '{n}'")
    print(f"{fn}: {len(classifiers)} classifiers, {len(props)} properties, "
          f"{sum(len(p['redefines']) for p in props.values())} redefinitions, {len(deps)} dependencies")
    for x in problems: print('  PROBLEM', x)
    print('  OK' if not problems else f'  {len(problems)} problem(s)')
    return problems

if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]: bad += bool(main(f))
    sys.exit(1 if bad else 0)
