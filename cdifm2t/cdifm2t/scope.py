"""Profile scope: the reach closure of the entry points (RM-06, IS 7.3) and the scope manifest (RM-10)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .model import Classifier, Model, Profile, Property

NODE_KINDS = ('ordinary', 'value', 'datatype', 'langstring')     # classifiers that get a closed entry (IS 7.3)


def universe_alternatives(m: Model, p: Property) -> list[str]:
    """Universe types of a property, union alternatives flattened, profile unions ignored (IS 7.3: reach)."""
    t = m.classifiers.get(p.type)
    if t is None or t.kind not in ('union', 'profile-union'):
        return [p.type]
    if t.kind == 'profile-union':
        t = m.classifiers[t.universe or '']
    out: list[str] = []
    for q in t.properties:
        out.extend(universe_alternatives(m, q))
    return list(dict.fromkeys(out))


def universe_property(m: Model, p: Property) -> Property:
    """The Universe property a profile property narrows (follows redefinedProperty)."""
    while p.redefines and p.redefines in m.properties and m.classifiers[p.owner].kind in ('profile-class', 'profile-union'):
        p = m.properties[p.redefines]
    return p


def selected_anywhere(m: Model) -> dict[str, set[str]]:
    """Universe class -> union of the selected property ids over all profiles (selection already subclass-expanded)."""
    out: dict[str, set[str]] = {}
    for pr in m.profiles.values():
        for cls, props in pr.selection.items():
            out.setdefault(cls, set()).update(props)
    return out


def allowed_properties(m: Model, cid: str, sel: dict[str, set[str]]) -> list[Property]:
    """IS 7.3: the union of all profiles' selections for the class plus those of its co-types; a class selected by no
    profile allows its Universe properties. Model order."""
    c = m.classifiers[cid]
    ids: set[str] = set()
    for k in [cid] + c.co_types:
        if k in sel:
            ids |= sel[k]
        else:
            ids |= {p.id for p in m.classifiers[k].properties}
    order = [p for k in [cid] + c.co_types for p in m.classifiers[k].properties]
    seen: set[str] = set()
    out = []
    for p in order:
        if p.id in ids and p.key not in seen:
            seen.add(p.key)
            out.append(p)
    return out


def _selected_in(m: Model, pr: Profile, cid: str) -> set[str] | None:
    """The keys profile `pr` selects on the class, its ancestors and its co-types (with theirs); None if it selects none
    of them (D91)."""
    hit: list[str] = []
    for k in [cid] + m.classifiers[cid].co_types:
        c: Classifier | None = m.classifiers.get(k)
        while c is not None:
            if c.id in pr.selection:
                hit.append(c.id)
            c = m.classifiers.get(c.general or '')
    if not hit:
        return None
    return {m.properties[p].key for a in hit for p in pr.selection[a]}


def undeclared(m: Model, pr: Profile, cid: str) -> dict[str, list[str]]:
    """D91 (IS 7.3): the allowed keys of the class that another CDIF profile selects but no profile of the entry point
    (`pr` and its dependsOn closure) does, each with the profiles that select it. Only for a class the entry point's
    profiles select: a class reached only through undeclared content is reported at its parent's key."""
    mine = [x for q in pr.closure if (x := _selected_in(m, m.profiles[q], cid)) is not None]
    if not mine:
        return {}
    declared = set().union(*mine)
    allowed = {p.key for p in allowed_properties(m, cid, selected_anywhere(m))}
    out: dict[str, list[str]] = {}
    for q in m.profiles.values():
        if q.id not in pr.closure:
            for k in sorted((_selected_in(m, q, cid) or set()) - declared):
                out.setdefault(k, []).append(q.id)
    return {k: sorted(v) for k, v in out.items() if k in allowed}


def selected_by_entry(m: Model, pr: Profile, cid: str) -> bool:
    """A profile of the entry point selects the class (or an ancestor or co-type of it), D91."""
    return any(_selected_in(m, m.profiles[q], cid) is not None for q in pr.closure)


def undeclared_message(key: str, profiles: list[str], pr: Profile) -> str:
    """D91: the review message of undeclared profile content (IS 7.3), the same in all three report forms."""
    return (f'{key}: undeclared profile content (D91): selected by {", ".join(profiles)}, which this entry point '
            f'({", ".join(pr.closure)}) does not include. Review: declare the profile, or the key is outside CDIF.')


def reach(m: Model, profile: Profile) -> list[str]:
    """IS 7.3: classes a record can reach from profileRoot, following the Universe types of the allowed properties,
    reference ends included, without subclass expansion, ignoring profile unions. Sorted by xmi:id (RM-11)."""
    sel = selected_anywhere(m)
    seen: set[str] = set()
    todo = list(profile.roots)
    while todo:
        cid = todo.pop()
        if cid in seen or cid not in m.classifiers or m.classifiers[cid].kind not in NODE_KINDS:
            continue
        seen.add(cid)
        for p in allowed_properties(m, cid, sel):
            for t in universe_alternatives(m, p):
                if t in m.classifiers and m.classifiers[t].kind in NODE_KINDS and t not in seen:
                    todo.append(t)
    return sorted(seen)


def narrowing(m: Model, pr: Profile, pid: str, cid: str) -> str | None:
    """The profile property that narrows property `pid` on class `cid` (IS 7.2): declared for the class, or for the
    nearest ancestor it inherits the selection from. Two profile classes may narrow one inherited property differently
    (CDIF 2.0: the variable link of cdi:DataStructureComponent on DimensionComponent and IdentifierComponent), so the
    class decides, not the property; a class that selects the property itself is not narrowed by an ancestor (CDIF 2.0:
    schema:name required on an archive part, schema:MediaObject, optional on its subclass schema:DataDownload)."""
    name = m.properties[pid].name
    c: Classifier | None = m.classifiers.get(cid)
    while c is not None:
        n = pr.narrowed.get(f'{c.id}.{name}')
        if n:
            return n
        if pid in pr.selection.get(c.id, []):
            return None
        c = m.classifiers.get(c.general or '')
    return None


def manifest(m: Model, pr: Profile) -> dict[str, Any]:
    """RM-10: the resolved scope of one profile."""
    def prop_entry(cls: Classifier, pid: str) -> dict[str, Any]:
        p = m.properties[pid]
        n = narrowing(m, pr, pid, cls.id)
        q = m.properties[n] if n else p
        e: dict[str, Any] = {'key': p.key, 'property': p.id, 'min': q.lower, 'max': q.upper if q.upper is not None else '*',
                             'type': q.type}
        if n:
            e['narrowedBy'] = n
        note = pr.property_notes.get(cls.id, {}).get(p.name)
        if note:
            e['propertyNote'] = note
        return e
    classes = {}
    for cid in sorted(pr.selection):
        cls = m.classifiers[cid]
        classes[cid] = {'curie': cls.curie, 'kind': cls.kind, 'typeValues': cls.type_values, 'identity': cls.identity,
                        'properties': [prop_entry(cls, pid) for pid in pr.selection[cid]]}
    return {'profile': pr.id, 'title': pr.title, 'conformsTo': pr.conforms_to, 'modelRelease': '.'.join(m.release),
            'roots': pr.roots, 'repeatableValueForm': pr.form, 'dependsOn': pr.depends_on, 'composition': pr.closure,
            'classes': classes, 'profileClasses': dict(sorted(pr.profile_classes.items())),
            'profileUnions': dict(sorted(pr.profile_unions.items())), 'rules': sorted(m.rules[r].name for r in pr.rules),
            'entryReach': reach(m, pr)}


def write_manifests(m: Model, out: Path) -> list[Path]:
    d = out / 'scope'
    d.mkdir(parents=True, exist_ok=True)
    paths = []
    for pr in m.profiles.values():
        p = d / f'{pr.id}.scope.json'
        p.write_text(json.dumps(manifest(m, pr), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        paths.append(p)
    return paths
