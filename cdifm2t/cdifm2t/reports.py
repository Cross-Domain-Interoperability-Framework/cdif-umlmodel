"""Reports (spec section 8): unmapped elements (REP-02), trace (REP-04), divergence from the previous run (REP-06).

The trace reads the files actually written and maps every element back to an `xmi:id` or a decision; an element it
cannot map is written as UNTRACED, which the tests treat as a failure (conformance test 2).
"""
from __future__ import annotations

import ast
import csv
import difflib
import json
import re
from pathlib import Path
from typing import Any

from rdflib import RDF, BNode, Graph, Namespace, URIRef

from .jsonschema.profile import effective, selected
from .model import Classifier, Entry, Model, Profile
from .reader import Document
from .scope import allowed_properties, reach, selected_anywhere

SH = Namespace('http://www.w3.org/ns/shacl#')
OWL = Namespace('http://www.w3.org/2002/07/owl#')
UNTRACED = 'UNTRACED'

# ---------------------------------------------------------------------------------------------------- REP-02

PART_TAGS = ('lowerValue', 'upperValue', 'defaultValue', 'generalization', 'ownedLiteral')


def unmapped(doc: Document, m: Model) -> list[list[str]]:
    """Every XMI element and whether the tool maps it; rows for the elements it does not map, and for Universe classes
    that no phase-1 artifact uses (they appear in the documentation, phase 2)."""
    mapped: set[str] = {doc.model.id} | set(m.packages) | set(m.classifiers) | set(m.properties) | set(m.rules)
    info = {c.id for c in m.classifiers.values() if c.kind == 'info'}
    commented = set(m.packages) | {c.id for c in m.classifiers.values() if c.kind != 'info'} | set(m.properties)
    rows: list[list[str]] = []
    for el in sorted(doc.by_id.values(), key=lambda e: e.id):
        if el.id in mapped:
            continue
        parent = el.parent.id if el.parent else ''
        name = el.name or ''
        reason = ''
        if el.tag == 'ownedAttribute' and parent in info:
            continue                                            # package and profile metadata (IS 3, IS 7)
        if el.tag in PART_TAGS and (parent in mapped or (el.parent is not None and el.parent.parent is not None
                                                         and el.parent.parent.id in info)):
            continue                                            # part of a mapped element
        if el.tag in PART_TAGS and el.parent is not None and el.parent.tag == 'ownedEnd':
            continue                                            # reported with its end
        if el.type == 'uml:Comment':
            if parent in commented:
                continue
            owner = el.parent
            if owner is not None and (owner.id in info or (owner.parent is not None and owner.parent.id in info)):
                reason = 'comment on a metadata data type or attribute (PackageInformation, RuleInformation, ...): read by the tool, not written to phase-1 artifacts'
            else:
                reason = f'comment on a {owner.type if owner else "?"} ({owner.tag if owner else "?"}), which no artifact describes'
        elif el.type == 'uml:Association':
            ends = [r for r in el.refs('memberEnd')]
            if any(e in m.properties for e in ends):
                continue                                            # mapped through its class-owned member end (IS 5)
            reason = 'association without a class-owned end'
        elif el.tag == 'ownedEnd':
            reason = 'association-owned (non-navigable) end, with its multiplicity: no JSON key, no SHACL path (IS 5)'
        elif el.type == 'uml:Dependency':
            if '_rdfType_' in name or '_coType_' in name or '_hasMember_' in name:
                continue                                            # Type values, co-types (IS 6), composite members (IS 7.3, D93)
            reason = '«uses» dependency: documentation only (IS 6; phase 2)'
        else:
            reason = 'not mapped'
        rows.append(['unmapped', el.id, el.type, el.tag, parent, name, reason])
    used = phase1_classes(m)
    for c in m.classifiers.values():
        if c.kind in ('ordinary', 'value', 'datatype', 'abstract') and c.id not in used:
            rows.append(['not in phase-1 artifacts', c.id, c.metaclass, 'packagedElement', c.package, c.name,
                         'Universe class selected by no profile and not reached from a root: documentation only (phase 2)'])
    return rows


def phase1_classes(m: Model) -> set[str]:
    from .jsonschema.profile import entry_classes
    out: set[str] = set()
    for pr in m.profiles.values():
        ids = set(entry_classes(m, pr)) | set(reach(m, pr))
        for cid in list(ids):
            c: Classifier | None = m.classifiers[cid]
            while c is not None and c.general:
                ids.add(c.general)
                c = m.classifiers.get(c.general)
        out |= ids
    return out


def write_unmapped(doc: Document, m: Model, out: Path) -> Path:
    p = out / 'reports' / 'unmapped.csv'
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['status', 'xmi:id', 'metaclass', 'tag', 'owner', 'name', 'reason'])
        w.writerows(unmapped(doc, m))
    return p


# ---------------------------------------------------------------------------------------------------- REP-04

class Tracer:
    def __init__(self, m: Model, out: Path):
        self.m, self.out = m, out
        self.rows: list[list[str]] = []
        self.by_local: dict[str, list[str]] = {}
        for c in m.classifiers.values():
            self.by_local.setdefault(c.id.replace('.', '_'), []).append(c.id)
        self.by_name = {c.name: c.id for c in m.classifiers.values() if c.kind not in ('info', 'profile-class', 'profile-union', 'catalogue')}
        self.rule_names = {r.name: r.id for r in m.rules.values()}

    def row(self, f: Path, element: str, source: str, note: str = '') -> None:
        self.rows.append([f.relative_to(self.out).as_posix(), element, source, note])     # '/' on every platform (NF-03)

    def prop(self, pr: Profile, cid: str, key: str) -> tuple[str, str]:
        c = self.m.classifiers[cid]
        sel = {p.key: p for p in selected(self.m, pr, cid)} if c.kind != 'abstract' else {}
        if key in sel:
            p = effective(self.m, pr, sel[key].id, cid)
            return p.id, ('narrows ' + sel[key].id if p.id != sel[key].id else '')
        own = next((p for p in c.properties if p.key == key), None)
        if own is not None:
            return own.id, 'inherited'
        for sup in c.co_types:
            q = next((p for p in self.m.classifiers[sup].properties if p.key == key), None)
            if q is not None:
                return q.id, f'co-type {sup}'
        return UNTRACED, ''

    # JSON Schema
    def json_profile(self, pr: Profile) -> None:
        f = self.out / f'{pr.id}.schema.json'
        doc = json.loads(f.read_text())
        self.row(f, '#', pr.id, 'profile package (JS-01)')
        for name, d in doc['$defs'].items():
            ptr = f'#/$defs/{name}'
            if name in self.m.classifiers:
                self.row(f, ptr, name)
                for key in d.get('properties', {}):
                    if key in ('@id', '@type', '@context'):
                        self.row(f, f'{ptr}/properties/{key}', 'IS 4.2, IS 4.3, CTX-03', 'identity, Type values, context')
                    else:
                        src, note = self.prop(pr, name, key)
                        self.row(f, f'{ptr}/properties/{key}', src, note)
            else:
                self.row(f, ptr, {'idRef': 'JS-02', 'typedLiteral': 'JS-02', 'context': 'CTX-03', 'walk': 'JS-14'}.get(name, UNTRACED))

    def json_entry(self, pr: Entry) -> None:
        self.row(self.out / f'{pr.id}.entry.schema.json', '#', pr.id, 'entry point (JS-10, D88)')

    def json_unselected(self, pr: Entry) -> None:
        f = self.out / f'{pr.id}.unselected.schema.json'
        doc = json.loads(f.read_text())
        self.row(f, '#', pr.id, 'unselected properties report (JS-12, IS 7.3, D88)')
        for name in doc['$defs']:
            cid = name[len('closed-'):] if name.startswith('closed-') else None
            self.row(f, f'#/$defs/{name}', cid if cid in self.m.classifiers else
                     {'idRef': 'JS-02', 'typedLiteral': 'JS-02'}.get(name, UNTRACED), 'closed entry (IS 7.3)' if cid else '')

    # SHACL
    def shacl(self, f: Path, pr: Entry) -> None:
        g = Graph().parse(f, format='turtle')
        for s in sorted({s for s in g.subjects() if isinstance(s, URIRef)}, key=str):
            frag = str(s).split('#', 1)[1] if '#' in str(s) else ''
            src, note = self.shape_source(frag, s, g, pr)
            self.row(f, str(s), src, note)
            cid = src if src in self.m.classifiers else None
            closed = frag.startswith('closed')
            if cid is not None:
                for ps in g.objects(s, SH.property):
                    path = g.value(ps, SH.path)
                    if path == RDF.type:
                        self.row(f, f'{s} sh:path rdf:type', 'IS 4.2', 'Type values')
                    elif isinstance(path, URIRef):
                        key = self.curie(str(path))
                        psrc, pnote = (self.closed_prop(self.closed_classes(frag, cid), key) if closed or not isinstance(pr, Profile)
                                       else self.prop(pr, cid, key)) if key else (UNTRACED, '')
                        self.row(f, f'{s} sh:path {key or path}', psrc, pnote)
                    elif isinstance(path, BNode):
                        self.row(f, f'{s} sh:path (list)', 'IS 5.3, SH-04', 'ordered property: list members')

    def closed_classes(self, frag: str, cid: str) -> list[str]:
        tv = frag.split('-', 1)[1]
        shared = [c.id for c in self.m.classifiers.values() if any(t.replace(':', '_') == tv for t in c.type_values)]
        shared += [c.id for c in self.m.classifiers.values() if set(c.co_types) & set(shared)]     # co-type clients (D88)
        return shared if frag.startswith('closed-') and shared else [cid]

    def closed_prop(self, cids: list[str], key: str) -> tuple[str, str]:
        """IS 7.3: a key of a closed shape is allowed by some profile's selection on the class or a co-type."""
        sel = selected_anywhere(self.m)
        for cid in cids:
            p = next((p for p in allowed_properties(self.m, cid, sel) if p.key == key), None)
            if p is not None:
                return p.id, 'closed check: allowed key (IS 7.3)'
        return UNTRACED, ''

    def curie(self, iri: str) -> str | None:
        for p, ns in sorted(self.m.prefixes.items(), key=lambda x: -len(x[1])):
            if iri.startswith(ns):
                return f'{p}:{iri[len(ns):]}'
        return None

    def shape_source(self, frag: str, s: URIRef, g: Graph, pr: Entry) -> tuple[str, str]:
        if not frag:
            if (s, RDF.type, OWL.Ontology) in g:
                return pr.id, 'shapes graph (SH-01)'
            return UNTRACED, ''
        if frag in ('singleRoot',):
            return 'IS 7.3', 'one root node'
        if frag == 'atLeastOneRoot':
            return 'Q-27', 'at least one root node'
        base = re.sub(r'^closed-', '', frag)
        base = re.sub(r'-(target|stub)$', '', base)
        if base in self.by_local:
            return self.by_local[base][0], ('closed shape (IS 7.3)' if frag.startswith('closed') else
                                            'target wrapper (SH-02, D59)' if frag.endswith('-target') else
                                            'stub shape (JS-13, D93)' if frag.endswith('-stub') else 'class shape')
        name = frag.split('-', 1)[0]
        if name in self.rule_names:
            return self.rule_names[name], 'rule shape (RT-08)' + (f', copied down to {frag.split("-", 1)[1]}' if '-' in frag else '')
        if frag.startswith('closed-'):
            tv = frag[len('closed-'):]
            classes = [c.id for c in self.m.classifiers.values() if any(t.replace(':', '_') == tv for t in c.type_values)]
            if classes:
                return classes[0], f'closed shape of a shared Type value ({", ".join(classes)})'
        return UNTRACED, ''

    # Pydantic
    def python(self, f: Path, pr: Entry) -> None:
        tree = ast.parse(f.read_text())
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                cid = self.by_name.get(node.name)
                self.row(f, node.name, cid or UNTRACED)
                for st in node.body:
                    if isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name):
                        key = self.alias(st.value)
                        if key in ('@id', '@type', '@context', '@language', '@value'):
                            self.row(f, f'{node.name}.{st.target.id}', 'IS 4.2, IS 4.3, IS 4.6, PY-04')
                        elif key and cid and isinstance(pr, Profile):
                            src, note = self.prop(pr, cid, key)
                            self.row(f, f'{node.name}.{st.target.id}', src, note)
                        else:
                            self.row(f, f'{node.name}.{st.target.id}', UNTRACED)
                    elif isinstance(st, ast.FunctionDef):
                        rule = re.match(r'_rule_(\w+)', st.name)
                        r = next((r for r in self.m.rules.values() if rule and r.name.lower() == 'rule' + rule.group(1).replace('_', '')), None)
                        if rule:
                            self.row(f, f'{node.name}.{st.name}', r.id if r else UNTRACED, 'rule validator (PY-06)')
                        elif st.name.startswith('_co_type_'):
                            self.row(f, f'{node.name}.{st.name}', 'IS 6, Q-30', 'co-type validator')
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                target = node.targets[0] if isinstance(node, ast.Assign) else node.target
                name = target.id if isinstance(target, ast.Name) else ''
                if name in self.by_name:
                    self.row(f, name, self.by_name[name], 'literal type')
                elif name.startswith('_V'):
                    self.row(f, name, 'PY-04', 'union of value alternatives')
                else:
                    self.row(f, name, {'PROFILE': pr.id, 'CONFORMS_TO': pr.id, 'ENTRY_IRI': pr.id, 'COMPOSITION': 'PY-10', 'ROOTS': 'PY-14',
                                       'PREFIXES': 'CTX-03', 'Root': 'PY-14', '_ROOT': 'PY-14', 'RULES': 'PY-06',
                                       'COMPOSED': 'RT-04', 'CLOSED': 'Q-29, PY-18', 'WALK': 'JS-14'}.get(name, UNTRACED))
            elif isinstance(node, ast.FunctionDef):
                self.row(f, node.name + '()', {'load': 'PY-14', 'validate': 'PY-10'}.get(node.name, UNTRACED))

    @staticmethod
    def alias(v: ast.expr | None) -> str | None:
        if isinstance(v, ast.Call):
            for kw in v.keywords:
                if kw.arg == 'alias' and isinstance(kw.value, ast.Constant):
                    return str(kw.value.value)
        return None

    def run(self, targets: list[str]) -> list[list[str]]:
        for pr in self.m.profiles.values():
            if 'jsonschema' in targets:
                self.json_profile(pr)
                self.json_entry(pr)
                self.json_unselected(pr)
            if 'shacl' in targets:
                self.shacl(self.out / f'{pr.id}.shacl.ttl', pr)
                self.shacl(self.out / f'{pr.id}.entry.shacl.ttl', pr)
            if 'context' in targets:
                f = self.out / f'{pr.id}.context.jsonld'
                for prefix in json.loads(f.read_text())['@context']:
                    pkg = next((p.id for p in self.m.packages.values() if p.prefix == prefix), UNTRACED)
                    self.row(f, prefix, pkg, 'PackageInformation (CTX-01)')
            if 'pydantic' in targets:
                self.python(self.out / 'cdif_models' / f'{pr.id}.py', pr)
            if 'scope' in targets:
                self.row(self.out / 'scope' / f'{pr.id}.scope.json', '#', pr.id, 'RM-10')
        for co in self.m.composites.values():          # D93: the composite profiles' entry points and modules
            if 'jsonschema' in targets:
                self.json_entry(co)
                self.json_unselected(co)
            if 'shacl' in targets:
                self.shacl(self.out / f'{co.id}.entry.shacl.ttl', co)
            if 'pydantic' in targets:
                self.python(self.out / 'cdif_models' / f'{co.id}.py', co)
        return self.rows


def write_trace(m: Model, out: Path, targets: list[str]) -> tuple[Path, int]:
    rows = Tracer(m, out).run(targets)
    p = out / 'reports' / 'trace.csv'
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['artifact', 'element', 'source', 'note'])
        w.writerows(rows)
    return p, sum(r[2] == UNTRACED for r in rows)


# ---------------------------------------------------------------------------------------------------- REP-06

FAMILIES = [
    (r'\.entry\.schema\.json$', 'JS-10', 'JSON Schema entry points'),
    (r'\.unselected\.schema\.json$', 'JS-12', 'JSON Schema unselected properties reports'),
    (r'\.schema\.json$', 'JS-01 to JS-09', 'JSON Schema profile schemas'),
    (r'\.entry\.shacl\.ttl$', 'SH-10', 'SHACL entry graphs'),
    (r'\.shacl\.ttl$', 'SH-01 to SH-09', 'SHACL profile shapes'),
    (r'\.context\.jsonld$', 'CTX-01', 'JSON-LD contexts'),
    (r'^entrypoints\.json$', 'OUT catalogue', 'entry point index'),
    (r'^composites\.json$', 'OUT catalogue', 'composite profile index'),
    (r'^scope/', 'RM-10', 'scope manifests'),
    (r'^cdif_models/_runtime\.py$', 'PY-02', 'Pydantic runtime'),
    (r'^cdif_models/', 'PY-01 to PY-19', 'Pydantic modules'),
    (r'^pyproject\.toml$', 'PY-17', 'Pydantic package metadata'),
]


def _canon(g: Graph) -> dict[str, frozenset[str]]:
    """Named subject -> its statements, blank nodes written out as their nested content. Exact for the shapes graphs,
    whose blank nodes form trees (property shapes, lists), and fast, unlike general graph isomorphism."""
    memo: dict[BNode, str] = {}

    def term(o: Any, depth: int = 0) -> str:
        if isinstance(o, BNode):
            if o not in memo:
                memo[o] = '[' + ' ; '.join(sorted(f'{p.n3()} {term(x, depth + 1)}' for p, x in g.predicate_objects(o))) + ']' \
                    if depth < 50 else '[...]'
            return memo[o]
        return str(o.n3())
    return {str(s): frozenset(f'{p.n3()} {term(o)}' for p, o in g.predicate_objects(s))
            for s in {s for s in g.subjects() if isinstance(s, URIRef)}}


def _family(rel: str) -> tuple[str, str]:
    for pat, req, title in FAMILIES:
        if re.search(pat, rel):
            return req, title
    return 'OUT-01', 'other files'


def _files(d: Path) -> dict[str, Path]:
    return {p.relative_to(d).as_posix(): p for p in d.rglob('*')
            if p.is_file() and not p.relative_to(d).as_posix().startswith('reports/') and '__pycache__' not in p.parts}


def _json_paths(a: Any, b: Any, ptr: str = '') -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            p = f'{ptr}/{k}'
            if k not in a:
                out.append(f'added {p}')
            elif k not in b:
                out.append(f'removed {p}')
            else:
                out += _json_paths(a[k], b[k], p)
        return out
    return [] if a == b else [f'changed {ptr or "/"}']


def _detail(rel: str, old: Path, new: Path) -> list[str]:
    if rel.endswith(('.json', '.jsonld')):
        return _json_paths(json.loads(old.read_text()), json.loads(new.read_text()))
    if rel.endswith('.ttl'):
        a, b = _canon(Graph().parse(old, format='turtle')), _canon(Graph().parse(new, format='turtle'))
        if a == b:
            return ['same graph (serialization only)']
        out = []
        for s in sorted(set(a) | set(b)):
            if s not in a:
                out.append(f'added {s}')
            elif s not in b:
                out.append(f'removed {s}')
            elif a[s] != b[s]:
                out.append(f'changed {s}: {len(a[s] - b[s])} statements removed, {len(b[s] - a[s])} added')
        return out
    d = list(difflib.unified_diff(old.read_text().splitlines(), new.read_text().splitlines(), lineterm='', n=0))
    changed = sorted({m.group(1) for line in d if line[:1] in '+-' for m in [re.match(r'[+-]class (\w+)', line)] if m})
    removed = sum(1 for x in d if x.startswith('-') and not x.startswith('---'))
    added = sum(1 for x in d if x.startswith('+') and not x.startswith('+++'))
    return [f'{removed} lines removed, {added} added'] + [f'class {c}' for c in changed]


def divergence_vs_previous(out: Path, previous: Path, limit: int = 40) -> str:
    """REP-06: differences from the previous run's artifacts, grouped by requirement ID."""
    new, old = _files(out), _files(previous)
    groups: dict[tuple[str, str], list[str]] = {}
    for rel in sorted(set(new) | set(old)):
        key = _family(rel)
        if rel not in old:
            groups.setdefault(key, []).append(f'- added `{rel}`')
        elif rel not in new:
            groups.setdefault(key, []).append(f'- removed `{rel}`')
        elif old[rel].read_bytes() != new[rel].read_bytes():
            det = _detail(rel, old[rel], new[rel])
            lines = [f'- changed `{rel}`'] + [f'  - {x}' for x in det[:limit]]
            if len(det) > limit:
                lines.append(f'  - ... {len(det) - limit} more')
            groups.setdefault(key, []).append('\n'.join(lines))
    text = ['# Divergence from the previous run (REP-06)', '', f'Previous output: `{previous}`', '']
    if not groups:
        return '\n'.join(text + ['No differences.', ''])
    for (req, title), items in sorted(groups.items()):
        text += [f'## {req}: {title}', ''] + items + ['']
    return '\n'.join(text)

