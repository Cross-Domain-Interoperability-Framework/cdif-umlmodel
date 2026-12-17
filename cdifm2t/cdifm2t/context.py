"""JSON-LD context per profile (CTX-01, CTX-02): prefix definitions only."""
from __future__ import annotations

from typing import Any

from .jsonschema.profile import entry_classes
from .model import Model, Profile


def _curies(ast: Any) -> set[str]:
    out: set[str] = set()
    if isinstance(ast, tuple):
        if ast and ast[0] in ('prop', 'typeContains') and isinstance(ast[1], str) or ast and ast[0] == 'curie':
            out.add(ast[1])
        for x in ast[1:]:
            out |= _curies(x)
    elif isinstance(ast, list):
        for x in ast:
            out |= _curies(x)
    return out


def used_prefixes(m: Model, pr: Profile) -> set[str]:
    """Prefixes of the keys, Type values (of the profile's classes and their value classes) and enumeration values of
    the profile, and of the CURIEs in its rules."""
    curies: set[str] = set()
    for pid in pr.closure:
        p = m.profiles[pid]
        for cid in entry_classes(m, p):
            c = m.classifiers[cid]
            curies |= set(c.type_values) | {q.key for q in c.properties if ':' in q.key}
            for q in c.properties:
                for a in q.alternatives:
                    e = m.classifiers.get(a.type)
                    if e is not None and e.kind == 'enumeration':
                        curies |= {v for _, v in e.literals if ':' in v}
                    elif e is not None:                 # value classes, stubs (JS-13) included
                        curies |= set(e.type_values)
        for rid in p.rules:
            r = m.rules[rid]
            curies |= _curies(r.condition) | _curies(r.effect) | {x for g in (r.groups or []) for x in g}
    return {c.split(':', 1)[0] for c in curies} & set(m.prefixes)


def context(m: Model, pr: Profile) -> dict[str, Any]:
    """CTX-01: one prefix definition per used prefix, sorted (CTX-02); no terms, no @vocab, no type coercion (D46 R2)."""
    namespaces: dict[str, set[str]] = {}
    for pkg in m.packages.values():
        if pkg.prefix and pkg.namespace:
            namespaces.setdefault(pkg.prefix, set()).add(pkg.namespace)
    clash = {p: ns for p, ns in namespaces.items() if len(ns) > 1}
    if clash:
        raise ValueError(f'CTX-02: prefixes mapped to more than one namespace: {clash}')
    return {'@context': {p: m.prefixes[p] for p in sorted(used_prefixes(m, pr))}}
