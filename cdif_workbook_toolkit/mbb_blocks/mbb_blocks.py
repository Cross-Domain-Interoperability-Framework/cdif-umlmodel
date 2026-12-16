"""Map the workbook's classes and properties to the metadataBuildingBlocks (mBB) blocks where they are specified.

Reads workbook_src/classes.csv, properties.csv and property_catalogue.csv, and every _sources/**/schema.yaml of an mBB
tag (read with `git show`, so no checkout is needed; _sources/jsonforms is skipped). Writes mbb_blocks.csv next to this
script, one row per place found:

- a class row (Property empty) for each schema node that has a `@type` with the class's Type value (const or enum),
  at the top of a block or deeper (Match `type`; nodes under an `if` or `not` are conditions and are skipped). A Type
  value several workbook classes share (schema:Dataset for schema:Dataset and cdif:CatalogRecord) goes to the class
  that is a value type of the property leading to the node (schema:subjectOf -> cdif:CatalogRecord; where the property
  leads to several, the one it takes on the class of the nearest typed node above), else to the
  class whose name occurs in the block path or pointer, else to the class whose own CURIE it is; a class without
  properties (a type anchor such as schema:Role) yields to the one sharing class that has them (cdif:Contributor);
- a class row for a block without `@type` whose folder name is the class name (cdifTabularTextDataSet for
  cdi:TabularTextDataSet; Match `name`), and for a profile block without `@type` at its top, whose top node adds
  properties to the profile's root classes (profiles.csv Profile root; Match `root`);
- a property row for each of those nodes (of the class or of a subclass) whose `properties` declare the property's
  JSON key, directly or in an allOf / anyOf / oneOf branch of the node.

A class or property with no place gets one row with Match `none`. Block is the folder under _sources; Pointer is
the JSON pointer of the node in its schema.yaml (empty for the top); Role is `profile` for blocks under profiles/.

Usage (from cdif_workbook_toolkit/):  python mbb_blocks/mbb_blocks.py [--mbb DIR] [--tag TAG]
"""
import argparse, csv, json, os, re, subprocess
from collections import defaultdict

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), 'workbook_src')


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True, encoding='utf-8', check=True).stdout


def consts(n, out):
    """Type values in a @type schema: const and enum strings, anywhere below it."""
    if isinstance(n, dict):
        for k, v in n.items():
            if k == 'const' and isinstance(v, str):
                out.add(v)
            elif k == 'enum' and isinstance(v, list):
                out.update(x for x in v if isinstance(x, str))
            else:
                consts(v, out)
    elif isinstance(n, list):
        for x in n:
            consts(x, out)


def node_keys(n):
    """JSON keys a node declares: its properties and those of its allOf / anyOf / oneOf branches."""
    keys = set(n.get('properties', {}) or {})
    for k in ('allOf', 'anyOf', 'oneOf'):
        for b in n.get(k) or []:
            if isinstance(b, dict):
                keys |= set(b.get('properties', {}) or {})
    return keys


def typed_nodes(n, ptr=''):
    """(pointer, type values, keys) of every node whose properties include @type."""
    if isinstance(n, dict):
        p = n.get('properties')
        if '/if' in ptr + '/' and re.search(r'/(if|not)(/|$)', ptr):
            return
        if isinstance(p, dict) and '@type' in p:
            ts = set()
            consts(p['@type'], ts)
            if ts:
                yield ptr, ts, node_keys(n)
        for k, v in n.items():
            yield from typed_nodes(v, f'{ptr}/{k.replace("~", "~0").replace("/", "~1")}')
    elif isinstance(n, list):
        for i, x in enumerate(n):
            yield from typed_nodes(x, f'{ptr}/{i}')


def read(name):
    """Rows of a workbook sheet, without dropped rows (generator/load.py: active)."""
    with open(os.path.join(SRC, name), encoding='utf-8', newline='') as fh:
        return [r for r in csv.DictReader(fh) if r.get('Status', '') != 'dropped']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mbb', default=os.path.abspath(os.path.join(HERE, '..', '..', '..', 'metadataBuildingBlocks')))
    ap.add_argument('--tag', default='snapshot-2026-12-15')
    a = ap.parse_args()

    # mBB: type value -> [(block, pointer, keys)]
    where = defaultdict(list)
    tops = {}                                     # block -> keys of its top node
    nodes = defaultdict(list)                     # block -> [(pointer, type values)] of its typed nodes
    for f in git(a.mbb, 'ls-tree', '-r', '--name-only', a.tag, '_sources').split('\n'):
        if not f.endswith('/schema.yaml') or f.startswith('_sources/jsonforms/'):
            continue
        y = yaml.safe_load(git(a.mbb, 'show', f'{a.tag}:{f}'))
        block = f[len('_sources/'):-len('/schema.yaml')]
        tops[block] = node_keys(y) if isinstance(y, dict) else set()
        for ptr, ts, keys in typed_nodes(y):
            nodes[block].append((ptr, ts))
            for t in ts:
                where[t].append((block, ptr, keys))

    # workbook classes, their Type values and subclasses
    classes = [c for c in read('classes.csv') if c['Kind'] == 'class']
    tv = {c['Class']: json.loads(c['Type values']) if c['Type values'].strip() else [] for c in classes}
    subs, parent = defaultdict(list), {}
    for c in classes:
        if c['Specializes']:
            subs[c['Specializes']].append(c['Class'])
            parent[c['Class']] = c['Specializes']
    sharing = defaultdict(list)
    for c, vs in tv.items():
        for t in vs:
            sharing[t].append(c)

    def local(c):
        return c.split(':', 1)[1].lower()

    # property -> classes it takes as values (unions expanded)
    alts = defaultdict(set)
    for u in read('unions.csv'):
        alts[u['Union']].add(u['Alternative type'])
    def expand(t, seen=()):
        return set().union(*(expand(x, seen + (t,)) for x in alts[t] if x not in seen)) if t in alts else {t}
    has_props = {p['Class'] for p in read('properties.csv')}
    leads, leads_by = defaultdict(set), defaultdict(set)
    for p in read('properties.csv'):
        leads[p['Property']] |= expand(p['Value type'])
        leads_by[(p['Class'], p['Property'])] |= expand(p['Value type'])

    def ancestors(c):
        while c:
            yield c
            c = parent.get(c)

    def led_from_parent(b, ptr, prop, owners):
        """Owners that the property takes as values on the class of the nearest typed node above ptr."""
        above = [(q, ts) for q, ts in nodes[b] if ptr.startswith(q + '/')]
        if not above:
            return []
        ts = max(above, key=lambda x: len(x[0]))[1]
        vt = set()
        for t in ts:
            for pc in sharing.get(t, []):
                for x in ancestors(pc):
                    vt |= leads_by.get((x, prop), set())
        return [c for c in owners if c in vt]

    places = defaultdict(list)                    # class -> [(block, pointer, keys, match)]
    for t, owners in sharing.items():
        for b, ptr, keys in where.get(t, []):
            via = re.findall(r'/properties/([^/]+)', ptr)
            prop = via[-1].replace('~1', '/') if via else ''
            led = [c for c in owners if via and c in leads.get(prop, ())]
            if len(led) > 1:
                led = led_from_parent(b, ptr, prop, owners) or led
            named = [c for c in owners if local(c) in (b + ptr).lower()]
            if len(led) == 1:
                pick = led[0]
            elif named:                           # the longest name wins (catalogrecord over dataset)
                pick = max(named, key=lambda c: len(local(c)))
            else:
                pick = t if t in owners else owners[0]
            real = [c for c in owners if c in has_props]
            if pick not in has_props and len(real) == 1:   # a type anchor yields to the one class with properties
                pick = real[0]
            places[pick].append((b, ptr, keys, 'type'))
    for pr in read('profiles.csv'):               # a profile block's untyped top node: the profile root classes
        b = f'profiles/cdifProfile/{pr["ID"]}'
        if b in tops and not any(q == '' for q, _ in nodes[b]):
            for c in pr['Profile root'].split():
                if c in tv:
                    places[c].append((b, '', tops[b], 'root'))
    for c in tv:                                  # untyped blocks named after the class
        for b, keys in tops.items():
            name = re.sub(r'^(cdif|schema|skos|prov|dqv|spdx|time|sf|cdi)', '', b.rsplit('/', 1)[1].lower())
            if name == local(c) and not any(x[0] == b and x[1] == '' for x in places[c]):
                places[c].append((b, '', keys, 'name'))

    def with_subclasses(c):
        out, todo = [], [c]
        while todo:
            x = todo.pop()
            out.append(x)
            todo += subs.get(x, [])
        return out

    serial = {r['Property']: r['Serialized key'] for r in read('property_catalogue.csv') if r['Serialized key']}

    def key(p):
        pre, name = p.split(':', 1)
        k = serial.get(p, name)
        return k if k.startswith('@') else f'{pre}:{k}'

    rows = []
    for c in classes:
        cl = c['Class']
        for b, ptr, _, m in sorted(places.get(cl, []), key=lambda x: (x[0], x[1])):
            rows.append([cl, '', a.tag, b, ptr, 'profile' if b.startswith('profiles/') else 'base', m])
        if not places.get(cl):
            rows.append([cl, '', a.tag, '', '', '', 'none'])
    for p in read('properties.csv'):
        cl, k = p['Class'], key(p['Property'])
        found = sorted({(b, ptr) for x in with_subclasses(cl) for b, ptr, keys, _ in places.get(x, []) if k in keys})
        for b, ptr in found:
            rows.append([cl, p['Property'], a.tag, b, ptr, 'profile' if b.startswith('profiles/') else 'base', 'key'])
        if not found:
            rows.append([cl, p['Property'], a.tag, '', '', '', 'none'])

    out = os.path.join(HERE, 'mbb_blocks.csv')
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['Class', 'Property', 'mBB tag', 'Block', 'Pointer', 'Role', 'Match'])
        w.writerows(rows)
    ncls = len(classes)
    cls_hit = sum(1 for c in classes if places.get(c['Class']))
    props = read('properties.csv')
    prop_hit = len({(r[0], r[1]) for r in rows if r[1] and r[6] == 'key'})
    print(f'{out}: {len(rows)} rows; classes with a block {cls_hit}/{ncls}; properties with a block {prop_hit}/{len(props)}')


if __name__ == '__main__':
    main()
