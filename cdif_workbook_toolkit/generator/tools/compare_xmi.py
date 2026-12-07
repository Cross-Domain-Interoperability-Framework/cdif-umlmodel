"""Compares an XMI exported by EA (or Papyrus) with the original test file, by qualified names,
since EA assigns its own ids. Reports, for everything D12 relies on, whether it survived:

  classes, data types and enumerations (with their literals), their generalizations
  properties: multiplicity, type, association, redefinedProperty, aggregation, isOrdered, isReadOnly, default values
  (PackageInformation, SelectionInformation, RuleInformation)
  named dependencies (client, supplier)
  ownedComments: present, and the body text unchanged (whitespace normalized)
and how many of the original xmi:ids the other file kept (EA usually assigns its own).

Reads element-style (canonical) and attribute-style (EA) XMI; ignores xmi:Extension blocks.
Usage: python3 generator/tools/compare_xmi.py out/cdif-model.xmi ea_export.xmi [--report FILE.md]
Exit code 0 if nothing was lost or changed.
"""
import sys, re
import xml.etree.ElementTree as ET

def local(tag): return tag.split('}')[-1]
def xa(e, a):
    for k, v in e.attrib.items():
        if local(k) == a and (k.startswith('{http://www.omg.org/spec/XMI') or k.startswith('{http://schema.omg.org/spec/XMI') or k == a):
            return v
    return None
def xtype(e): return xa(e, 'type') or ''
def name_of(e):
    if e.get('name') is not None: return e.get('name')
    c = e.find('name')
    return c.text if c is not None else None
def refs(e, tag):
    out = []
    if e.get(tag): out += e.get(tag).split()
    for c in e:
        if local(c.tag) == tag:
            r = xa(c, 'idref') or c.get('href') or c.get('{http://www.omg.org/spec/XMI/20131001}idref')
            if r: out.append(r)
    return out
def flag(e, a, default='false'):
    c = [x for x in e if local(x.tag) == a]
    return (e.get(a) or (c[0].get('value') or c[0].text if c else None) or default).strip()
def comment_text(e):
    out = []
    for c in e:
        if local(c.tag) == 'ownedComment':
            b = c.get('body')
            if b is None:
                bb = [x for x in c if local(x.tag) == 'body']
                b = bb[0].text if bb else ''
            out.append(' '.join((b or '').split()))
    return ' | '.join(out)
def value_of(c):
    if c is None: return None
    v = c.get('value')
    if v is None:
        vv = [x for x in c if local(x.tag) == 'value']
        v = vv[0].text if vv else None
    return v
def bound(e, tag, default):
    c = [x for x in e if local(x.tag) == tag]
    if not c: return default
    v = value_of(c[0])
    if v is None or v == '': return '0' if tag == 'lowerValue' else default
    return v.strip()
def norm_prim(ref):
    t = re.split(r'[#/]', ref)[-1]
    t = re.sub(r'^(EAJava_|EAnone_|EAC_)', '', t)
    return {'string': 'String', 'boolean': 'Boolean', 'integer': 'Integer', 'int': 'Integer'}.get(t.lower(), t)

def load(fn):
    root = ET.parse(fn).getroot()
    for ext in list(root.iter()):
        for c in list(ext):
            if local(c.tag) == 'Extension': ext.remove(c)
    ids, qn = {}, {}
    def walk(e, path):
        n = name_of(e)
        i = xa(e, 'id')
        t = xtype(e)
        here = path
        if t in ('uml:Model', 'uml:Package', 'uml:Class', 'uml:DataType', 'uml:Property', 'uml:Association',
                 'uml:Dependency', 'uml:PrimitiveType', 'uml:Enumeration', 'uml:EnumerationLiteral') and n:
            here = path + [n]
        if i:
            ids[i] = e; qn[i] = '::'.join(here[1:]) if len(here) > 1 else (here[0] if here else i)
        for c in e: walk(c, here)
    walk(root, [])
    def q(ref):
        if ref in qn: return qn[ref]
        return 'prim:' + norm_prim(ref)
    facts = {}
    for i, e in ids.items():
        t = xtype(e)
        if t in ('uml:Class', 'uml:DataType', 'uml:Enumeration', 'uml:PrimitiveType') and local(e.tag) in ('packagedElement', 'ownedType'):
            gens = sorted(q(g) for ge in e if local(ge.tag) == 'generalization' for g in refs(ge, 'general'))
            facts[('classifier', qn[i])] = dict(kind=t, generals=gens, abstract=flag(e, 'isAbstract'),
                                                literals=sorted(name_of(x) or '' for x in e if local(x.tag) == 'ownedLiteral'),
                                                comment=comment_text(e))
        elif t in ('uml:Package', 'uml:Model') and i in qn:
            facts[('package', qn[i])] = dict(comment=comment_text(e))
        elif t == 'uml:Property' and local(e.tag) == 'ownedAttribute' and name_of(e):
            ty = refs(e, 'type')
            d = dict(lower=bound(e, 'lowerValue', '1'), upper=bound(e, 'upperValue', '1'),
                     type=q(ty[0]) if ty else None, association=bool(refs(e, 'association')),
                     redefines=sorted(q(r) for r in refs(e, 'redefinedProperty')),
                     readOnly=(e.get('isReadOnly') or (e.find('isReadOnly').text if e.find('isReadOnly') is not None else 'false')) == 'true',
                     aggregation=flag(e, 'aggregation', 'none'), ordered=flag(e, 'isOrdered'),
                     comment=comment_text(e))
            dv = [x for x in e if local(x.tag) == 'defaultValue']
            if dv: d['default'] = value_of(dv[0])
            facts[('property', qn[i])] = d
        elif t == 'uml:Property' and local(e.tag) == 'ownedEnd':
            parent_assoc = [k for k, v in ids.items() if e in list(v)]
            an = qn.get(parent_assoc[0]) if parent_assoc else '?'
            facts[('assocEnd', an)] = dict(lower=bound(e, 'lowerValue', '1'), upper=bound(e, 'upperValue', '1'),
                readOnly=(e.get('isReadOnly') or (e.find('isReadOnly').text if e.find('isReadOnly') is not None else 'false')) == 'true')
        elif t == 'uml:Dependency':
            facts[('dependency', qn[i])] = dict(client=sorted(q(r) for r in refs(e, 'client')),
                                                supplier=sorted(q(r) for r in refs(e, 'supplier')))
    return facts

def ids_of(fn):
    return {xa(e, 'id') for e in ET.parse(fn).getroot().iter() if xa(e, 'id')}

def main(orig, other, report=None):
    a, b = load(orig), load(other)
    ia, ib = ids_of(orig), ids_of(other)
    # EA may put the model under an extra root package: align by the longest common suffix
    def strip(facts):
        return {(k, n): v for (k, n), v in facts.items()}
    bn = {n.split('::', 1)[-1] if n.count('::') else n: (k, n) for (k, n) in b}
    lost, changed, ok = [], [], 0
    for (k, n), va in sorted(a.items()):
        key = (k, n) if (k, n) in b else None
        if key is None:
            cand = [x for x in b if x[0] == k and (x[1] == n or x[1].endswith('::' + n))]
            key = cand[0] if cand else None
        if key is None:
            lost.append(f'{k} {n}'); continue
        vb = b[key]
        diffs = []
        for f, x in va.items():
            y = vb.get(f)
            if isinstance(x, list) and isinstance(y, list):
                y2 = [s.split('::', 1)[-1] if s not in x and s.split('::', 1)[-1] in x else s for s in y]
                y = sorted(z if z in x else next((w for w in x if z.endswith('::' + w)), z) for z in y2)
            elif isinstance(y, str) and isinstance(x, str) and x != y and y.endswith('::' + x):
                y = x
            if x != y: diffs.append(f'{f}: {x!r} -> {y!r}')
        if diffs: changed.append(f'{k} {n}: ' + '; '.join(diffs))
        else: ok += 1
    head = f'{orig} vs {other}: {ok} unchanged, {len(changed)} changed, {len(lost)} missing; xmi:ids kept {len(ia & ib)} of {len(ia)}'
    print(head)
    for x in changed: print('  CHANGED', x)
    for x in lost: print('  MISSING', x)
    if report:
        kinds = {}
        for x in changed + lost:
            kinds[x.split(' ', 1)[0]] = kinds.get(x.split(' ', 1)[0], 0) + 1
        with open(report, 'w', encoding='utf-8') as fh:
            fh.write('# XMI round trip comparison\n\n' + head + '\n\n')
            fh.write('| Element kind | changed or missing |\n|---|---|\n' + ''.join(f'| {k} | {n} |\n' for k, n in sorted(kinds.items())) + '\n')
            fh.write('## Changed\n\n' + ''.join(f'- {x}\n' for x in changed) + '\n## Missing\n\n' + ''.join(f'- {x}\n' for x in lost))
    return not (changed or lost)

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if x != '--report']
    rep = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
    if rep:
        args.remove(rep)
    sys.exit(0 if main(args[0], args[1], rep) else 1)
