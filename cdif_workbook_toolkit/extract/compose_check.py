"""D57 composition check: for each profile, merge the rows of the profiles it depends on (transitively) by intersection,
then apply its own rows (which may only narrow). Writes reports/composition_report.md; exit code 1 on conflicts.
Semantics (D57): Min = highest, Max = lowest, Requirement = strictest, value types = those every source allows
(union alternatives expanded; t and u meet if equal, if u is a subclass alternative already, or if one lists the other as co-type);
Included = no anywhere vs a required row elsewhere = conflict; an own row must lie within the merged row."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
C = {c['Class']: c for c in rd('Classes')}; P = {(r['Class'], r['Property']): r for r in rd('Properties')}
U = {}
for u in rd('Unions'): U.setdefault(u['Union'], []).append(u['Alternative type'])
PS = rd('Profile selection'); PR = {p['ID']: p for p in rd('Profiles')}
REQ = {'': 0, 'optional': 0, 'conditional': 0, 'recommended': 1, 'required': 2}
def parents(c):
    out = []
    while c in C and C[c]['Specializes']:
        c = C[c]['Specializes']; out.append(c)
    return out
def universe(cls, prop):
    for c in [cls] + parents(cls):
        if (c, prop) in P: return P[(c, prop)]
def alts(t, seen=()):
    if t in U and t not in seen: return set().union(*[alts(a, seen + (t,)) for a in U[t]])
    return {t}
def cot(t): return {x.strip() for x in C.get(t, {}).get('Co-types', '').split(',') if x.strip()}
def meet(A, B):
    out = set()
    for a in A:
        for b in B:
            if a == b: out.add(a)
            elif b in cot(a): out.add(f'{a} (+{b})')
            elif a in cot(b): out.add(f'{b} (+{a})')
    return out
def n(x): return float('inf') if x in ('*', '') else int(x)
def deps(p, seen=None):
    seen = seen or []
    for d in [x.strip() for x in PR[p]['Depends on'].split(',') if x.strip()]:
        if d not in seen: seen.append(d); deps(d, seen)
    return seen
def eff(s):
    u = universe(s['Class'], s['Property'])
    t = s['Value type'] or (u['Value type'] if u else '')
    mn = s['Min'] if s['Min'] != '' else (u['Min'] if u else '0'); mx = s['Max'] if s['Max'] != '' else (u['Max'] if u else '*')
    if s['Included'] == 'no': mn, mx = '0', '0'
    return {'types': alts(t) if t else set(), 'min': n(mn), 'max': n(mx), 'req': REQ.get(s['Requirement'], 0), 'inc': s['Included'], 'src': s['Profile']}
def fmt(e): return f"{'' if e['min'] == float('inf') else int(e['min'])}..{'*' if e['max'] == float('inf') else int(e['max'])} {' | '.join(sorted(e['types']))}"
def children(c):                     # Universe descendants (Specializes)
    out = [x for x in C if C[x]['Specializes'] == c]
    return out + [y for x in out for y in children(x)]
def expand(prof):                     # D72 (GQ-29): a profile's rows on a class apply to its subclasses unless overridden
    own = [s for s in PS if s['Profile'] == prof and s['Property']]
    keys = {(s['Class'], s['Property']) for s in own}
    out = list(own)
    for s in own:
        for ch in children(s['Class']):
            if (ch, s['Property']) not in keys: out.append(dict(s, Class=ch)); keys.add((ch, s['Property']))
    return out
EXP = {p: expand(p) for p in PR}
lines, conflicts = [], 0
for p in PR:
    ds = deps(p)
    if not ds: continue
    rows = {}
    for d in ds:
        for s in EXP[d]: rows.setdefault((s['Class'], s['Property']), []).append(eff(s))
    own = {(s['Class'], s['Property']): eff(s) for s in EXP[p]}
    out = []
    for k, es in sorted(rows.items()):
        m = dict(es[0]); m['types'] = set(es[0]['types']); note = []
        for e in es[1:]:
            mt = meet(m['types'], e['types'])
            if not mt: note.append(f"CONFLICT types: {' | '.join(sorted(m['types']))} vs {' | '.join(sorted(e['types']))} ({e['src']})")
            m['types'] = mt; m['min'] = max(m['min'], e['min']); m['max'] = min(m['max'], e['max']); m['req'] = max(m['req'], e['req'])
        if m['min'] > m['max']: note.append(f'CONFLICT cardinality {fmt(m)}')
        srcs = ', '.join(e['src'] for e in es)
        if k in own:
            o = own[k]
            if o['min'] < m['min'] or o['max'] > m['max'] or (o['types'] and m['types'] and not meet(o['types'], m['types'])):
                note.append(f"CONFLICT own row {fmt(o)} widens or leaves merged {fmt(m)}")
        if len(es) > 1 and any(fmt(e) != fmt(es[0]) for e in es[1:]) or note:
            out.append(f"| {k[0]} {k[1]} | {srcs} | {' ; '.join(fmt(e) for e in es)} | {fmt(m)} | {'; '.join(note)} |")
            conflicts += sum('CONFLICT' in x for x in note)
    lines.append(f"\n## {p} (depends on {', '.join(ds)})\n")
    lines += ['| Property | From | Rows | Merged | Note |', '|---|---|---|---|---|'] + (out or ['| – | | | no differing rows | |'])
with open(os.path.join(ROOT, 'reports', 'composition_report.md'), 'w', encoding='utf-8') as fh:
    fh.write('# Profile composition (D57)\n\nRows that appear in more than one depended-on profile with different values, the merged (intersected) row, and conflicts.\n' + '\n'.join(lines) + f'\n\nConflicts: {conflicts}\n')
print('conflicts', conflicts); sys.exit(1 if conflicts else 0)
