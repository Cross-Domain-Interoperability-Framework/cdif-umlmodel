"""out/artifacts/artifact_report.md: the prototype report (what was generated, the assumptions, the findings, the rule and
record matrices, the comparison results). The tables are computed; the assumption and finding texts are fixed here and
cite where they apply."""
from __future__ import annotations
import csv, json, os
from collections import Counter, defaultdict

from .plan import ProfilePlan

ASSUMPTIONS = [
    ('A1', 'Pydantic entry modules', 'Left out (README, section 8 of the specification: proposed, not decided). Each module has '
     '`validate(document, composed=...)`; a record is checked against a profile alone (D93), or against a composite profile '
     'by running the module of each member (D92; the test harness does this).', 'models/*.py, harness.py'),
    ('A2', 'Selected classes that the profile cannot reach', 'Some profiles select classes that only the properties of another '
     'profile lead to (Data Description selects schema:DataDownload, reached only through Core\'s schema:distribution). JSON '
     'Schema reaches nodes by property, so these entries would never apply. The prototype applies them by type wherever a node '
     'of their Type values occurs (`$defs/walk`; Pydantic `_TARGETS`), as SHACL\'s sh:targetClass does. The alternative, '
     'copying the navigation properties of other profiles into the profile artifact, would put content in the artifact that '
     'the profile does not set (D75 (1); profiles stand alone, D93).', 'see the table "Per profile", column gaps'),
    ('A3', 'Classes a selected property reaches that the profile does not select', 'They get a stub entry, shape or model that '
     'checks only their Type values and identity; their properties are open. Unselected root classes (schema:Dataset in Data '
     'Structure) and unselected classes that carry the profile\'s rules get the same stub.', 'every artifact'),
    ('A4', 'Identity forbidden in JSON Schema', '"no @id" (section 5) is written as `"@id": false`, so that JSON Schema rejects '
     'what SHACL rejects with sh:nodeKind sh:BlankNode (interface specification 4.3: "@id not allowed").', 'cdif:Identifier, '
     'cdif:DescriptorValueEntry, cdi:Statistic, common:LanguageTaggedValue'),
    ('A5', 'SHACL rules on untargeted classes', 'A rule on a context, value or datatype class gets its own shape with '
     'sh:targetObjectsOf the properties of the profile that lead to the class (the profile alone, D93), guarded by the '
     'class\'s Type values (or "no rdf:type" for untyped classes). Reaching it only through sh:node from the class shape would '
     'report a warning rule as a violation and lose its message, since a failed sh:node carries the outer shape\'s severity '
     '(finding F8).', 'rules on cdif:Identifier, cdif:VariableMeasured, cdif:CatalogRecord'),
    ('A6', 'References in JSON Schema and Pydantic', 'A `{"@id"}` reference is opaque: where a rule looks into the nodes of a '
     'step that may hold references (`@type contains`, properties of the value), a reference passes; where the step holds '
     'references only, the rule is graph-only and becomes a note (section 7: "the @type of a reference").',
     'R-DD-10, R-DS-11'),
    ('A7', '`profiles A and B composed` (R-DD-09)', 'A profile artifact cannot know the entry point it is used in. JSON Schema: a '
     'note. SHACL: the rule shape is written with `sh:deactivated true`. Pydantic: evaluated against the module variable '
     '`COMPOSED`, which `validate(..., composed=...)` sets (the harness passes the entry point\'s closure).', 'R-DD-09'),
    ('A8', 'Co-types in Pydantic', 'A validator on the client model applies the supplier model when @type contains the '
     'supplier\'s Type value (the effect of a combined model, without generating one class per pair).', 'schema:DataDownload, '
     'cdi:InstanceVariable'),
    ('A9', 'Pydantic types', 'Strict scalar types (StrictStr, StrictInt, StrictBool), so that Pydantic does not coerce what '
     'JSON Schema rejects; regular expressions use the Python engine (the IRI pattern `^(?!_:)` needs look-ahead).', 'models/'),
    ('A10', 'IRI values in rule conditions', '`has value <IRI>` also accepts the IRI compacted with a namespace prefix of the '
     'model (JSON-LD allows `cdif:core/1.1` for `https://w3id.org/cdif/core/1.1` under the cdif prefix).', 'conformance rules'),
    ('A11', 'Documentation', 'Assembled by `generator/comments.py` on the in-memory UML model built from the workbook (never '
     'read from the XMI) and split back into its parts; plain text by stripping the rST markup (section 9).', 'docs.py'),
    ('A12', 'File names', '`<profile>.schema.json` (D75 (1)), `<profile>.shacl.ttl` for the graph `<conformsTo>/shapes`, '
     '`models/<profile>.py` with `models/cdif_runtime.py`. D80 (5) fixes only the entry-point names.', 'out/artifacts/'),
]

FINDINGS = [
    ('F1', 'The SHACL list head did not check the list form (closed by D85 (B))', 'Section 6 gave an ordered property two '
     'property shapes: the plain path with sh:maxCount 1 and the member path, so SHACL accepted a plain array that JSON '
     'Schema rejected (D35). D85 (B, 16 Dec 2026): an ordered property accepts `{"@list"}` or a plain array, at least one '
     'value; the plain path now takes a non-empty list head (`sh:property [ sh:path rdf:first ; sh:minCount 1 ]`) or a '
     'member, and the three artifacts agree.', 'records "creator without @list", "creator: empty @list"'),
    ('F2', 'SHACL cannot reject an empty or untargeted record', 'An empty graph conforms (no node is targeted). Test 3 '
     '("the empty record is rejected") holds for JSON Schema and Pydantic only; the specification states it for every entry '
     'point. Section 8 already leaves "at least one root" to JSON Schema and the conformance rule.', 'test_3_empty_record_rejected'),
    ('F3', 'Reach in JSON Schema is not specified for classes outside the profile\'s own paths', 'Section 5 says a context class '
     'is "reached through the property that leads to it", but not how a profile artifact reaches an ordinary class that only a '
     'other profile\'s property leads to. Seven class entries in three profiles are affected; the prototype assumes A2.',
     'Discovery, Data Description, Data Structure'),
    ('F4', 'Rules on classes the profile does not select', 'Section 7 places a rule "into the schema entry … of its appliesTo '
     'class". Data Structure has two rules on schema:Dataset (R-DS-01, ruleDSConformance) but does not select schema:Dataset, '
     'so its artifact has no such entry. Before the fix in this prototype (A3: a stub entry carrying the rules) R-DS-01 was '
     'silently absent from all three targets; the counter-example "R-DS-01 no structure on the distribution" now covers it.',
     'cdifDataStructure'),
    ('F5', 'Data Structure roots other than schema:Dataset could not pass the entry point (closed by D93)', 'Profiles: '
     'cdifDataStructure lists cdi:WideDataStructure, cdi:LongDataStructure and cdi:DimensionalDataStructure as roots, but its '
     'entry point also applied Core (D57), whose root is schema:Dataset, so a standalone structure record was rejected through '
     'Core. D93 (16 Dec 2026): profiles stand alone, and the entry point of cdifDataStructure applies that profile only; '
     'composition with Core belongs to the composite profiles (D92), whose roots are their members\' roots.', 'cdifDataStructure'),
    ('F6', '`profiles A and B composed` needs the entry point', 'The existing entry points (generator/divergence/entrypoints.py) '
     'carry only the root check and the report of unselected properties (D88), so R-DD-09 has no target that evaluates it in JSON Schema and SHACL. '
     'Options: write such rules into the entry points, or read the condition as "the record declares conformance to both" '
     '(schema:subjectOf/dcterms:conformsTo), which a profile artifact can check.', 'R-DD-09 (A7)'),
    ('F7', 'Test 6 is only as fine as out/divergence.csv', 'The divergence list records classes, keys, requirement and counts. '
     'Value forms (patterns, unions, references, enumerations), the @type form, rules and documentation also differ from 1.1, '
     'but no reference list exists for them, so test 6 cannot check them. A facet list per construct would be needed.',
     'artifact_divergence.md'),
    ('F8', 'Rule severity and message in SHACL', 'A SHACL result carries the severity and message of the shape that declares the '
     'failing constraint. (a) Section 7 says a context or value class\'s rules "fire where its nodes occur" because its shape '
     'is reached by sh:node; a failed sh:node is reported with the outer shape\'s severity, so a warning rule placed in the '
     'class shape would surface as a violation without its text (hence A5). (b) Within a rule shape, a constraint in a nested '
     'property shape reports that property shape\'s default severity (violation) and message: the prototype first wrote '
     '`recCOREPersonContactPoint` that way, and it reported a violation. Every rule body is now wrapped in sh:and (or sh:or for '
     'the guards), so results come from the rule shape. The specification could state both.', 'SHACL rule shapes'),
    ('F9', 'The resolved model as an interface', 'Workable as a typed view (artifactgen/resolved.py, about 300 lines) with three '
     'gaps in the current Workbook API: (a) documentation exists only on the UML element tree (A11); (b) `Workbook.effective` '
     'drops the embedding, so the narrowed alternatives\' embedding is re-derived from the Universe union; (c) rule path steps '
     'need resolution across classes (a step after a union reaches several classes). The generated rules (recommended, range, '
     'conformance) are built in build_profiles.py and build_universe.py as RuleText strings; the interface re-creates them '
     'from the rows instead of parsing the strings back. A round-trip reader (D86 c) would have to produce the same view.',
     'resolved.py'),
    ('F10', 'No complete example records', 'The implementation guides and docs/ hold fragments, not complete compacted records, '
     'so test 4 ("examples that are complete records validate") has no input; the prototype\'s test records are written by '
     'hand (artifactgen/tests/records.py). No Examples block parses as a property value, so no JSON Schema `examples` are '
     'emitted (section 9).', 'tests/records.py'),
]


def md(rows, cols):
    out = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    for r in rows:
        out.append('| ' + ' | '.join(str(r.get(c, '')).replace('|', '\\|').replace('\n', ' ') for c in cols) + ' |')
    return out


def record_matrix(rm, outdir):
    from .harness import Harness
    from .tests import records as R
    h = Harness(rm, outdir)

    def oc(ok, w):
        return 'reject' if not ok else ('warn' if w else 'accept')
    rows = []
    for p in list(rm.profiles) + list(rm.wb.composites):           # D92: the composites' records too
        res = h.check(p, R.valid(p))
        got = (oc(res['json'], []), oc(res['shacl'], res['shacl_warnings']), oc(res['pydantic'], res['pydantic_warnings']))
        rows.append({'Profile': p, 'Record': 'valid record', 'Expected J/S/P': 'accept / accept / accept',
                     'Got J/S/P': ' / '.join(got), 'OK': 'yes' if got == ('accept',) * 3 else 'NO', 'Note': ''})
    for p, name, fn, exp, note in R.MUTATIONS:
        res = h.check(p, R.mutated(p, fn))
        got = (oc(res['json'], []), oc(res['shacl'], res['shacl_warnings']), oc(res['pydantic'], res['pydantic_warnings']))
        e = (exp['json'], exp['shacl'], exp['pydantic'])
        rows.append({'Profile': p, 'Record': name, 'Expected J/S/P': ' / '.join(e), 'Got J/S/P': ' / '.join(got),
                     'OK': 'yes' if got == e else 'NO', 'Note': note})
    return rows


def write(rm, outdir: str, summary: str, records: bool = True):
    rules = list(csv.DictReader(open(os.path.join(outdir, 'rule_coverage.csv'), encoding='utf-8')))
    cov = json.load(open(os.path.join(outdir, 'coverage.json'), encoding='utf-8'))
    L = ['# CDIF artifact generator prototype: report', '',
         'Generated by `python3 -m artifactgen` from the resolved workbook model (option D of the direction comparison with D86 '
         'option c; exploratory, nothing here decides D86). Specification: `reports/Artifact_specification_draft.md`.', '',
         '## Summary', '']
    L += ['- ' + x for x in summary.splitlines()]
    L += ['- Conformance tests: `python3 -m pytest -q artifactgen/tests` (section 11 tests 1 to 6, the SHACL graph rules, '
          'determinism, entry points unchanged).', '- Open points the prototype assumes rather than decides: A1 to A12 below; '
          'what it found: F1 to F10.', '']

    # per profile
    L += ['## Per profile', '',
          '| Profile | In composites (D92) | Selected classes | Stubs (A3) | Gaps (A2) | Properties | Rule copies: JSON Schema enforced / note | '
          'SHACL enforced / deactivated | Pydantic evaluated / not |', '|---|---|---|---|---|---|---|---|---|']
    by = defaultdict(Counter)
    for r in rules:
        h = r['How']
        k = {'JSON Schema': 'J+' if h == 'enforced' else 'J-', 'SHACL': 'S+' if h.startswith(('enforced', 'scope')) else 'S-',
             'Pydantic': 'P+' if h.startswith('evaluated') else 'P-'}[r['Target']]
        by[r['Profile']][k] += 1
    for p, pr in rm.profiles.items():
        pl = ProfilePlan(rm, p)
        inc = [c for c, co in rm.wb.composites.items() if p in co.members]
        nprops = sum(len(s.props) for c, s in pl.selected.items())
        b = by[p]
        L.append(f'| {p} | {", ".join(inc) or "–"} | {len(pl.selected)} | {len(pl.stubs)} | {", ".join(pl.gaps) or "–"} | '
                 f'{nprops} | {b["J+"]} / {b["J-"]} | {b["S+"]} / {b["S-"]} | {b["P+"]} / {b["P-"]} |')
    L += ['', 'A rule copy is one rule on one concrete class (rules on a class are copied into its subclasses, D84 (3)). '
          'A JSON Schema note is a warning or a construct JSON Schema cannot express (section 7).', '']

    # rule matrix
    L += ['## Rules per target', '',
          'One line per rule; where its copies differ, the forms are listed. Full detail per class in `rule_coverage.csv`.', '']
    agg = defaultdict(lambda: defaultdict(set))
    meta = {}
    for r in rules:
        agg[(r['Profile'], r['Rule'])][r['Target']].add(r['How'])
    for r in rm.rules:
        meta[r.id] = r
    rows = []
    for (p, rid), t in sorted(agg.items(), key=lambda x: (list(rm.profiles).index(x[0][0]), x[0][1])):
        r = meta[rid]
        short = lambda s: '; '.join(sorted(x.replace(' (targeted)', '').replace('(A7)', '') for x in s))
        rows.append({'Profile': p, 'Rule': rid, 'Origin': r.origin, 'Applies to': r.applies_to, 'Severity': r.severity,
                     'JSON Schema': short(t['JSON Schema']), 'SHACL': short(t['SHACL']), 'Pydantic': short(t['Pydantic'])})
    L += md(rows, ['Profile', 'Rule', 'Origin', 'Applies to', 'Severity', 'JSON Schema', 'SHACL', 'Pydantic']) + ['']

    if records:
        rec = record_matrix(rm, outdir)
        bad = [r for r in rec if r['OK'] != 'yes']
        L += ['## Test records through the entry points (tests 3 to 5)', '',
              f'{len(rec)} records: one valid record per profile and per composite profile (D92), and '
              f'{len(rec) - len(rm.profiles) - len(rm.wb.composites)} counter-examples; the Profile column names the entry point '
              f'(a profile alone, D93, or a composite); '
              f'J/S/P = JSON Schema / SHACL / Pydantic; accept, reject, or warn (accepted with a warning). '
              f'Outcome differing from the expectation: {len(bad)}.', '']
        L += md(rec, ['Profile', 'Record', 'Expected J/S/P', 'Got J/S/P', 'OK', 'Note']) + ['']

    L += ['## Assumptions (no decision covers them)', '']
    L += md([{'ID': a, 'Point': b, 'Assumption': c, 'Where': d} for a, b, c, d in ASSUMPTIONS], ['ID', 'Point', 'Assumption', 'Where'])
    L += ['', 'The README assumptions hold as given, except D85, now decided (B): an ordered property accepts '
          '`{"@list"}` or a plain array, at least one value; CDIF 1.1 throughout, conformsTo IRIs `…/1.1` (D80 (5)); no XMI round-trip reader.', '']
    L += ['## Findings', '']
    L += md([{'ID': a, 'Finding': b, 'Detail': c, 'Where': d} for a, b, c, d in FINDINGS], ['ID', 'Finding', 'Detail', 'Where'])
    L += ['', '## Coverage (test 1)', '',
          f'Problems: {sum(len(v) for v in cov["problems"].values())}. Every artifact element is traced in `artifact_trace.csv` '
          'to a workbook row or to the decision or assumption that adds it (helpers, walk, D59 exclusion, stubs).', '']
    L += ['## Files', '',
          '| File | Content |', '|---|---|',
          '| `<profile>.schema.json` | JSON Schema 2020-12 profile artifact (open) |',
          '| `<profile>.shacl.ttl` | SHACL shapes graph `<conformsTo>/shapes` (open) |',
          '| `models/<profile>.py`, `models/cdif_runtime.py` | Pydantic v2 modules |',
          '| `<composite>.entry.schema.json`, `<composite>.entry.shacl.ttl`, `<composite>.unselected.schema.json`, `composites.json` | the entry points of the composite profiles (D92): the conjunction of their members, from the same module (a profile\'s own entry point applies the profile alone, D93) |',
          '| `<profile>.entry.schema.json`, `<profile>.entry.shacl.ttl`, `entrypoints.json` | the D75 entry points, unchanged from `generator/divergence/entrypoints.py`; open world (D88): the SHACL closed shapes report unselected properties, and (D91) undeclared profile content, as sh:Info |',
          '| `<profile>.unselected.schema.json` | the unselected-properties report (D88), from the same module: its errors list the properties no CDIF profile selects, for review, and (D91) the undeclared profile content: each property another CDIF profile selects but none of the entry point\'s profiles does, the key\'s description naming the selecting profiles; not a validity test |',
          '| `artifact_divergence.md`, `artifact_divergence.csv` | the comparison with 1.1, each difference with its decision refs |',
          '| `rule_coverage.csv` | every rule copy per target and how it is expressed |',
          '| `artifact_trace.csv` | every artifact element and its origin |',
          '| `coverage.json` | coverage problems (empty) |', '']
    with open(os.path.join(outdir, 'artifact_report.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L))
