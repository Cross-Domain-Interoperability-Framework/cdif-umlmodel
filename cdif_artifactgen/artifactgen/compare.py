"""Comparison of the generated artifacts (conformance tests 1 and 6) and the reports.

Three comparisons, all read from the written files (not from the writers' memory):

  A. Artifacts against the resolved model. The multiplicity facts of each generated profile artifact (JSON Schema:
     required, minItems, maxItems, array / single / @list; SHACL: sh:minCount, sh:maxCount on the plain path or on the
     list-member path) must equal the workbook: each profile's artifact alone equals the profile's rows (profiles stand
     alone, D93), and the artifacts of a composite's members, composed as a conjunction, equal the members composed in
     the workbook (Workbook.compose, D57, D92). A difference is a generator error.
  B. Artifacts against CDIF 1.1. The same facts go through the 1.1 comparison of generator/divergence/artifacts.py (the
     checker the bundle provides), each profile composed as 1.1 composed it (common.CHAIN_1_1, D93) on both sides, and
     every resulting difference must be a line of out/divergence.csv (same area,
     kind, subject, before and generated value). An unlisted difference is a generator error or a missing decision
     (artifact specification, section 11, test 6).
  C. Coverage (test 1): every selected class and property, every rule, every enumeration value of a used enumeration
     appears in each target; every element of each artifact traces to a workbook row or a decision.
"""
from __future__ import annotations
import csv, json, os, re
from collections import Counter, defaultdict
import rdflib

from generator.load import INF, local
from generator.divergence.artifacts import Artifacts, Composed
from generator.divergence.common import Diff, KIND_RULES, CHAIN_1_1
from .resolved import ResolvedModel

SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
RDFS = rdflib.RDFS


# ---------------------------------------------------------------- facts from the files

def json_facts(rm: ResolvedModel, path: str) -> dict:
    """{class: {key: (min, max)}} of the selected-class entries of a profile schema."""
    with open(path, encoding='utf-8') as fh:
        js = json.load(fh)
    out = {}
    for name, d in js['$defs'].items():
        cm = d.get('$comment', '')
        if not cm.startswith('class '):
            continue
        c = cm.split()[1]
        req = set(d.get('required', []))
        f = {}
        for k, s in d.get('properties', {}).items():
            if k.startswith('@'):
                continue
            arr = None
            if s.get('type') == 'array':
                arr = s
            elif 'anyOf' in s and any(isinstance(x, dict) and x.get('type') == 'array' and 'items' in x for x in s['anyOf']):
                arr = next(x for x in s['anyOf'] if isinstance(x, dict) and x.get('type') == 'array')
            elif s.get('type') == 'object' and s.get('required') == ['@list']:
                arr = s['properties']['@list']
            if arr is not None:                      # an optional ordered property has minItems 1 when given (D85)
                lo = arr.get('minItems', 1) if k in req else 0
                hi = arr.get('maxItems', INF)
            else:
                lo, hi = (1 if k in req else 0), 1
            f[k] = (lo, hi)
        out[c] = f
    return out


def shacl_facts(rm: ResolvedModel, path: str) -> dict:
    g = rdflib.Graph().parse(path, format='turtle')
    key_of = {}
    for (c, p), r in rm.wb.properties.items():
        key_of[rm.iri(p)] = rm.key(p)
    out = {}
    for s in g.subjects(rdflib.RDF.type, SH.NodeShape):
        lab = str(g.value(s, RDFS.label) or '')
        if not re.fullmatch(r'[a-z]+:[A-Za-z]+', lab) or not str(s).split('#')[-1] == lab.replace(':', '_'):
            continue
        f = {}
        for ps in g.objects(s, SH.property):
            p = g.value(ps, SH.path)
            mn, mx = g.value(ps, SH.minCount), g.value(ps, SH.maxCount)
            if isinstance(p, rdflib.URIRef):
                if p == rdflib.RDF.type:
                    continue
                k = key_of.get(str(p), str(p))
                f[k] = (int(mn) if mn is not None else 0, int(mx) if mx is not None else INF)   # D85 (B): decides
            else:                                            # list members ( P [ sh:zeroOrMorePath rdf:rest ] rdf:first )
                first = g.value(p, rdflib.RDF.first)
                k = key_of.get(str(first), str(first))
                if k not in f:                               # D85 (B): the plain path carries the multiplicity
                    f[k] = (int(mn) if mn is not None else 0, int(mx) if mx is not None else INF)
        out[lab] = f
    return out


def composed_facts(per_profile: dict, profiles: list) -> dict:
    """The facts of the artifacts of `profiles` as a conjunction (D57): present if any artifact has it, the highest
    minimum, the lowest maximum."""
    out: dict = {}
    for p in profiles:
        for c, f in per_profile[p].items():
            for k, (lo, hi) in f.items():
                cur = out.setdefault(c, {}).get(k)
                out[c][k] = (lo, hi) if cur is None else (max(cur[0], lo), min(cur[1], hi))
    return out


def key2curie(rm) -> dict:
    out = {}
    for (c, p) in rm.wb.properties:
        out[rm.key(p)] = p
    return out


# ---------------------------------------------------------------- A and B

class FromArtifacts(Artifacts):
    """The bundle's 1.1 checker, fed with facts read from the generated artifacts instead of the workbook."""

    def __init__(self, wb, facts_json: dict, facts_shacl: dict, rm):
        super().__init__(wb)
        self.rm = rm
        self.fj, self.fs = facts_json, facts_shacl
        self.kc = key2curie(rm)
        self.wcomp = Composed(wb)
        self.mode = 'json'

    def compose(self, prof):                                # overrides the Composed instance attribute
        facts = composed_facts(self.fj if self.mode == 'json' else self.fs, [prof] + CHAIN_1_1.get(prof, []))   # as 1.1 (D93)
        wcomp, classes = self.wcomp(prof)
        out = {}
        for c, f in facts.items():
            for k, (lo, hi) in f.items():
                p = self.kc.get(k, k)
                row = wcomp.get((c, p), {}).get('row')
                out[(c, p)] = {'min': lo, 'max': hi, 'row': row}
        return out, set(facts)

    def run(self):
        self.mode = 'json'
        self.compare_schemas()
        js = list(self.out)
        self.out = []
        self.mode = 'shacl'
        self.compare_shacl()
        sh = list(self.out)
        self.out = js + sh
        return self.out


def run_compare(rm: ResolvedModel, outdir: str, divergence_csv: str | None = None) -> str:
    wb = rm.wb
    fj = {p: json_facts(rm, os.path.join(outdir, f'{p}.schema.json')) for p in rm.profiles}
    fs = {p: shacl_facts(rm, os.path.join(outdir, f'{p}.shacl.ttl')) for p in rm.profiles}

    # A. against the workbook: each profile alone (D93), each composite's members composed (D92) ------------
    kc = key2curie(rm)
    model_diffs = []
    entries = [(p, p, []) for p in rm.profiles] + [(c, '', list(co.members)) for c, co in wb.composites.items()]
    for p, own, members in entries:
        want, _ = wb.compose(own, members)
        want = {(c, k): (int(m['min']), m['max']) for (c, k), m in want.items()
                if m['max'] != 0 and c in rm.classes and rm.classes[c].role != 'abstract'}
        for target, facts in (('JSON Schema', fj), ('SHACL', fs)):
            got = {(c, kc.get(k, k)): v for c, f in composed_facts(facts, members or [p]).items() for k, v in f.items()}
            for key in sorted(set(want) | set(got)):
                if want.get(key) != got.get(key):
                    model_diffs.append({'Profile': p, 'Target': target, 'Class': key[0], 'Property': key[1],
                                        'Workbook (composed)': fmt(want.get(key)), 'Artifact (composed)': fmt(got.get(key))})

    # B. against 1.1 via the bundle's checker -------------------------------------------------------
    fa = FromArtifacts(wb, fj, fs, rm)
    diffs = fa.run()
    listed = {}
    from .resolved import ROOT
    with open(divergence_csv or os.path.join(ROOT, 'out', 'divergence.csv'), encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh):
            if r['Area'] in ('schema', 'shacl'):
                listed[(r['Area'], r['Kind'], r['Subject'], r['Before (draft / 1.1)'], r['Generated'])] = r
    rows, seen = [], set()
    for d in diffs:
        k = (d.area, d.kind, d.subject, d.draft, d.generated)
        hit = listed.get(k)
        seen.add(k)
        rows.append({'Area': d.area, 'Kind': d.kind, 'Subject': d.subject, 'Before (1.1)': d.draft, 'Generated artifact': d.generated,
                     'Listed in out/divergence.csv': 'yes' if hit else 'NO',
                     'Decision refs': hit['Decision refs'] if hit else d.refs,
                     'Ref source': hit['Ref source'] if hit else d.ref_source, 'Workbook row': hit['Workbook row'] if hit else d.where,
                     'Note': hit['Note'] if hit else d.note})
    not_reproduced = [r for k, r in listed.items() if k not in seen]

    # C. coverage ----------------------------------------------------------------------------------
    cov = coverage(rm, outdir)

    write_reports(rm, outdir, model_diffs, rows, not_reproduced, cov, fa.unassigned)
    unl = sum(1 for r in rows if r['Listed in out/divergence.csv'] == 'NO')
    return (f'A. artifacts vs workbook (profiles alone, composites composed): {len(model_diffs)} differences\n'
            f'B. artifacts vs 1.1: {len(rows)} differences, {len(rows) - unl} listed in out/divergence.csv, {unl} unlisted; '
            f'{len(not_reproduced)} listed lines not reproduced\n'
            f'C. coverage problems: {sum(len(v) for v in cov["problems"].values())}')


def fmt(v):
    if v is None:
        return '-'
    lo, hi = v
    return f'{int(lo)}..{"*" if hi == INF else int(hi)}'


# ---------------------------------------------------------------- C. coverage

def coverage(rm: ResolvedModel, outdir: str) -> dict:
    from .plan import ProfilePlan
    probs = defaultdict(list)
    rules_csv = list(csv.DictReader(open(os.path.join(outdir, 'rule_coverage.csv'), encoding='utf-8')))
    trace_csv = list(csv.DictReader(open(os.path.join(outdir, 'artifact_trace.csv'), encoding='utf-8')))
    matrix = defaultdict(dict)                    # (profile, rule, class) -> target -> how
    for r in rules_csv:
        matrix[(r['Profile'], r['Rule'], r['Class'])][r['Target']] = r['How']
    for p in rm.profiles:
        plan = ProfilePlan(rm, p)
        js = json.load(open(os.path.join(outdir, f'{p}.schema.json'), encoding='utf-8'))
        g = rdflib.Graph().parse(os.path.join(outdir, f'{p}.shacl.ttl'), format='turtle')
        py = open(os.path.join(outdir, 'models', f'{p}.py'), encoding='utf-8').read()
        shapes = {str(s).split('#')[-1] for s in g.subjects(rdflib.RDF.type, SH.NodeShape)}
        paths = defaultdict(set)
        for s in g.subjects(rdflib.RDF.type, SH.NodeShape):
            for ps in g.objects(s, SH.property):
                x = g.value(ps, SH.path)
                paths[str(s).split('#')[-1]].add(str(x if isinstance(x, rdflib.URIRef) else g.value(x, rdflib.RDF.first)))
        for c, s in plan.selected.items():
            dn = c.replace(':', '.')
            if dn not in js['$defs']:
                probs['class missing'].append(f'{p} JSON Schema {c}')
            if c.replace(':', '_') not in shapes:
                probs['class missing'].append(f'{p} SHACL {c}')
            cn = c.split(':')[0][:1].upper() + c.split(':')[0][1:] + c.split(':')[1][:1].upper() + c.split(':')[1][1:]
            if f'class {cn}(' not in py:
                probs['class missing'].append(f'{p} Pydantic {c}')
            for prop, pr in s.props.items():
                if pr.key not in js['$defs'].get(dn, {}).get('properties', {}):
                    probs['property missing'].append(f'{p} JSON Schema {c} {prop}')
                if rm.iri(prop) not in paths.get(c.replace(':', '_'), set()):
                    probs['property missing'].append(f'{p} SHACL {c} {prop}')
                if f"alias={pr.key!r}" not in py:
                    probs['property missing'].append(f'{p} Pydantic {c} {prop}')
                for a in pr.alts:
                    if a.form == 'enum':
                        for v in rm.enum_values(a.type):
                            if json.dumps(v) not in json.dumps(js) or repr(v) not in py or f'"{v}"' not in open(os.path.join(outdir, f'{p}.shacl.ttl')).read():
                                probs['enumeration value missing'].append(f'{p} {a.type} {v}')
        for r in plan.rules:
            fam = rm.concrete_family(r.applies_to)
            for target in ('JSON Schema', 'SHACL', 'Pydantic'):
                if not any(target in matrix.get((p, r.id, c), {}) for c in fam):
                    probs['rule missing'].append(f'{p} {target} {r.id}')
    for t in trace_csv:
        if not t['Origin']:
            probs['element without origin'].append(f'{t["Profile"]} {t["Target"]} {t["Element"]}')
    used = {a.type for p in rm.profiles.values() for s in p.selection.values() for pr in s.props.values() for a in pr.alts if a.form == 'enum'}
    unused = sorted(set(c for c, k in rm.classes.items() if k.role == 'enumeration') - used)
    return {'problems': dict(probs), 'matrix': matrix, 'unused_enums': unused, 'rules_csv': rules_csv}


# ---------------------------------------------------------------- reports

def md_table(rows: list[dict], cols: list[str]) -> list[str]:
    out = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    for r in rows:
        out.append('| ' + ' | '.join(str(r.get(c, '')).replace('|', '\\|').replace('\n', ' ') for c in cols) + ' |')
    return out


def write_reports(rm, outdir, model_diffs, rows, not_reproduced, cov, unassigned):
    cols = ['Area', 'Kind', 'Subject', 'Before (1.1)', 'Generated artifact', 'Listed in out/divergence.csv', 'Decision refs',
            'Ref source', 'Workbook row', 'Note']
    with open(os.path.join(outdir, 'artifact_divergence.csv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
    L = ['# Divergence of the generated artifacts from CDIF 1.1', '',
         'Generated by `python3 -m artifactgen`; every line is also in `artifact_divergence.csv`.', '',
         'The facts are read from the written files: JSON Schema `required`, `minItems`, `maxItems` and the array, single and '
         '`@list` forms; SHACL `sh:minCount` and `sh:maxCount` on the plain path, or on the list-member path for an ordered '
         'property. Profiles stand alone (D93); for this comparison each is composed as 1.1 composed it (the profiles 1.1 '
         'built it on, `generator/divergence/common.CHAIN_1_1`), on both sides, and compared with the published '
         '1.1 files by the checker in `generator/divergence/artifacts.py` (classes, keys, requirement, arrays, counts). '
         'Each difference is then looked up in `out/divergence.csv`, the list of intended differences with their decisions '
         '(artifact specification, section 11, test 6).', '']
    unl = [r for r in rows if r['Listed in out/divergence.csv'] == 'NO']
    L += ['## Result', '',
          f'- Differences found: {len(rows)}; listed in `out/divergence.csv`: {len(rows) - len(unl)}; **unlisted: {len(unl)}**.',
          f'- Lines of `out/divergence.csv` (areas schema and shacl) that the artifacts do not reproduce: {len(not_reproduced)}.',
          f'- Artifacts against the workbook (multiplicity facts; profiles alone, composites composed): {len(model_diffs)} differences.', '']
    L += ['## By kind', '', '| Area | Kind | Meaning | Lines | Listed | Unlisted |', '|---|---|---|---|---|---|']
    cnt = Counter((r['Area'], r['Kind']) for r in rows)
    for (a, k), n in sorted(cnt.items()):
        ul = sum(1 for r in unl if (r['Area'], r['Kind']) == (a, k))
        L.append(f'| {a} | {k} | {KIND_RULES[k][1]} | {n} | {n - ul} | {ul} |')
    L += ['', '## What this comparison does not cover', '',
          '`out/divergence.csv` records differences at the level of classes, keys, requirement and counts. The generated '
          'artifacts also differ from 1.1 in facets that no reference list covers yet, so they are not checked against one:',
          '',
          '- value forms: unions as `anyOf` / `sh:or` of the flattened alternatives (never `oneOf`), the xsd lexical patterns '
          '(D46 R2, D83 (1)) in place of `format`, `minLength: 1` on every string (D83 (3)), `uniqueItems` (D83 (4)), '
          'references as `{"@id"}` objects and `sh:nodeKind sh:IRI` (D21), enumerations as `sh:in` of string literals;',
          '- `@type` as a string or an array that contains the Type values (D72 GQ-14), where 1.1 has closed enums of types;',
          '- rules: the generated forms of section 7 against the hand-written 1.1 constraints;',
          '- documentation texts (D26, D79).',
          '', 'A per-facet reference list would be needed to make these checkable (see the prototype report, finding F7).', '']
    if unassigned:
        L += ['## 1.1 nodes the checker could not assign to a class', '']
        for k, v in sorted(unassigned.items()):
            L.append(f'- {k}: {len(v)} ({", ".join(sorted(set(v))[:6])}{" …" if len(set(v)) > 6 else ""})')
        L.append('')
    if unl:
        L += ['## Unlisted differences', ''] + md_table(unl, cols) + ['']
    if not_reproduced:
        L += ['## Listed lines not reproduced by the artifacts', ''] + md_table(
            [{'Area': r['Area'], 'Kind': r['Kind'], 'Subject': r['Subject'], 'Before': r['Before (draft / 1.1)'], 'Generated': r['Generated']}
             for r in not_reproduced], ['Area', 'Kind', 'Subject', 'Before', 'Generated']) + ['']
    if model_diffs:
        L += ['## Artifacts against the workbook', ''] + md_table(model_diffs, list(model_diffs[0].keys())) + ['']
    L += ['## All differences, by kind', '']
    for (a, k) in sorted(cnt):
        sub = [r for r in rows if (r['Area'], r['Kind']) == (a, k)]
        L += [f'### {a} / {k} ({len(sub)})', '', f'{KIND_RULES[k][1]}.', '']
        L += md_table(sub, ['Subject', 'Before (1.1)', 'Generated artifact', 'Listed in out/divergence.csv', 'Decision refs', 'Note']) + ['']
    with open(os.path.join(outdir, 'artifact_divergence.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L))
    with open(os.path.join(outdir, 'coverage.json'), 'w', encoding='utf-8') as fh:
        json.dump({'problems': cov['problems'], 'unused_enumerations': cov['unused_enums']}, fh, indent=2, sort_keys=True)
