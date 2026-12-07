"""Stage 3: structural validation of the written XMI (what a Papyrus-style load needs), without Eclipse.

Checks: well-formed XML; xmi:id unique; xmi:uuid = <XMI namespace of the package>#<xmi:id> (D42 (2)); every
xmi:idref resolves; every href points to the OMG PrimitiveTypes library (D46); every association has two member
ends whose 'association' points back; suffix ids follow D42 (1); no element without xmi:type below the model.
The UML constraints (members_distinguishable, redefinition consistency, dependency names) are checked by
tools/check_uml.py; the authoritative check is the Eclipse UML2 Diagnostician (tools/uml2val/, run in Eclipse/Maven).

Usage: python3 -m generator.validate_xmi out/cdif-model.xmi
"""
from __future__ import annotations
import sys
import xml.etree.ElementTree as ET

XMI = '{http://www.omg.org/spec/XMI/20131001}'
PRIM = 'http://www.omg.org/spec/UML/20131001/PrimitiveTypes.xmi#'
SUFFIXES = ('.generalization', '.ownedComment', '.lowerValue', '.upperValue', '.defaultValue', '.specification', '.ownedEnd')


def validate(path: str) -> list[str]:
    problems = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [f'not well-formed: {e}']
    ids, refs, hrefs = {}, [], []
    for e in root.iter():
        i = e.get(XMI + 'id')
        if i is not None:
            if i in ids:
                problems.append(f'duplicate xmi:id {i}')
            ids[i] = e
            u = e.get(XMI + 'uuid', '')
            if not u.endswith('#' + i):
                problems.append(f'{i}: xmi:uuid {u} does not end with #{i}')
            if e.get(XMI + 'type') is None and not e.tag.endswith('Model'):
                problems.append(f'{i}: no xmi:type')
            parent_suffix = next((s for s in SUFFIXES if i.endswith(s)), None)
            if e.tag in ('lowerValue', 'upperValue', 'defaultValue', 'specification', 'generalization', 'ownedComment', 'ownedEnd') \
                    and parent_suffix != '.' + e.tag:
                problems.append(f'{i}: a {e.tag} must have the id suffix .{e.tag} (D42 (1))')
        r = e.get(XMI + 'idref')
        if r is not None:
            refs.append((e.tag, r))
        h = e.get('href')
        if h is not None:
            hrefs.append(h)
    for tag, r in refs:
        if r not in ids:
            problems.append(f'unresolved xmi:idref {r} ({tag})')
    for h in hrefs:
        if not h.startswith(PRIM) or h[len(PRIM):] not in ('String', 'Integer', 'Boolean'):
            problems.append(f'href outside the UML primitive types: {h}')
    for i, e in ids.items():
        if e.get(XMI + 'type') == 'uml:Association':
            ends = [m.get(XMI + 'idref') for m in e.findall('memberEnd')]
            if len(ends) != 2:
                problems.append(f'{i}: {len(ends)} member ends')
            for m in ends:
                p = ids.get(m)
                a = p.find('association') if p is not None else None
                if a is None or a.get(XMI + 'idref') != i:
                    problems.append(f'{i}: member end {m} does not point back to the association')
    return problems


if __name__ == '__main__':
    ps = validate(sys.argv[1] if len(sys.argv) > 1 else 'out/cdif-model.xmi')
    for p in ps:
        print(p)
    print(f'{len(ps)} problems')
    sys.exit(1 if ps else 0)
