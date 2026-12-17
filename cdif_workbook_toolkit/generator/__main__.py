"""python3 -m generator [check] [--src DIR] [--out DIR]

Stage 1 (GENERATOR_PLAN.md): load workbook_src/*.csv, run the checks. Stages 2 and 4, only without errors: build the Universe
and the profile packages in memory, write out/model_trace.csv; Stage 5: comments from docs/; Stage 3: write and validate out/cdif-model.xmi;
Stage 6: out/divergence_report.md, out/divergence.csv and out/entrypoints/. Both write out/generator_report.md.
Exit code 1 when a check reports an error (the later stages do not run on such a workbook).
"""
from __future__ import annotations
import argparse, os, sys
from collections import Counter, defaultdict
from .load import load, ROOT, local
from .checks import run, TITLES
from .build_profiles import build_model
from .comments import add_comments, invalid_comments
from .xmi import write_xmi
from .validate_xmi import validate as validate_xmi


def universe_section(wb, model, trace) -> list[str]:
    """Stage 2 part of the report: element counts per Universe package, plan vs build, trace coverage."""
    from .names import Namer
    L = ['', '## Stage 2: Universe model', '']
    if model is None:
        return L + ['Not built: Stage 1 reported errors.', '']
    per = defaultdict(Counter)
    for e in model.elements():
        if e.kind in ('Model',) or e.id.endswith('.ownedEnd'):
            continue
        pk = e.id.split('.')[0] if '.' in e.id else '(packages)'
        kind = e.kind
        if e.kind == 'Property':
            kind = 'association end' if e.association else 'attribute'
            if '.PackageInformation.' in e.id or '.PatternInformation.' in e.id or '.KeyInformation.' in e.id or '.RuleInformation.' in e.id:
                kind = 'information attribute'
        per[pk][kind] += 1
    kinds = ['Package', 'Class', 'DataType', 'PrimitiveType', 'Enumeration', 'EnumerationLiteral', 'attribute', 'association end',
             'Association', 'Dependency', 'information attribute']
    L += ['| Package | ' + ' | '.join(kinds) + ' |', '|---|' + '---|' * len(kinds)]
    for pk in [p for p in per if p != '(packages)'] + ['(packages)']:
        if pk in per:
            L.append(f'| {pk} | ' + ' | '.join(str(per[pk].get(k, '')) for k in kinds) + ' |')
    L.append('| **total** | ' + ' | '.join(str(sum(per[p].get(k, 0) for p in per)) for k in kinds) + ' |')
    plan = {e.xmi_id for e in Namer(wb).plan() if e.package not in ('CDIFProfiles', 'CDIFComposites') and e.package not in wb.profiles and e.package not in wb.composites}
    built = {i for i in model.index if not i.endswith('.ownedEnd')}
    L += ['', f'Planned Universe ids (Stage 1): {len(plan)}; built: {len(built)}; planned but not built: '
              f'{", ".join(sorted(plan - built)) or "none"}; built but not planned: {", ".join(sorted(built - plan)) or "none"}.', '']
    unmapped = []
    for lst in (wb.namespace_list, wb.class_list, wb.property_list, wb.catalogue_list, wb.union_alt_list, wb.literal_list, wb.pattern_list):
        unmapped += [r.where for r in lst if r.active and r.where not in trace]
    L += [f'Workbook rows traced to elements: {len(trace)} (full list: `model_trace.csv`). Active Universe rows without an '
          f'element: {", ".join(unmapped) or "none"}' + (' (vocabularies without classes or properties of their own, D72 GQ-03).' if unmapped else '.'),
          '']
    return L


def profiles_section(wb, model, trace) -> list[str]:
    """Stage 4 part of the report: the profile packages as built (D75)."""
    from .names import Namer
    L = ['## Stage 4: profile packages', '']
    if model is None:
        return L + ['Not built: Stage 1 reported errors.', '']
    L += ['| Package | In composites (D93) | SelectionInformation entries | Profile classes | Profile unions (D78) | Redefinitions | Associations | Rules | Recommended | Conformance rule |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for pr in wb.profiles.values():
        pk = model.get(pr.id)
        allc = [e for e in pk.members if e.kind == 'Class']
        unions = [e for e in allc if e.generalizations and e.generalizations[0].general.startswith('unions.')]
        cls = [e for e in allc if e not in unions]
        sel = model.index.get(f'{pr.id}.SelectionInformation')
        ri = model.index.get(f'{pr.id}.RuleInformation')
        names = [a.name for a in ri.attributes] if ri else []
        L.append(f'| {pr.id} | {", ".join(c for c, co in wb.composites.items() if pr.id in co.members) or "–"} | {len(sel.attributes) if sel else 0} | {len(cls)} | '
                 f'{", ".join(u.name for u in unions) or "–"} | {sum(len(c.attributes) for c in allc)} | {sum(1 for e in pk.members if e.kind == "Association")} | '
                 f'{sum(1 for n in names if n.startswith("rule") and not n.endswith("Conformance"))} | {sum(1 for n in names if n.startswith("rec"))} | '
                 f'{next((n for n in names if n.endswith("Conformance")), "in own rules")} |')
    plan = {e.xmi_id for e in Namer(wb).plan()}
    built = {i for i in model.index if not i.endswith('.ownedEnd')}
    unmapped = [r.where for lst in (wb.profile_list, wb.selection_list, wb.rule_list) for r in lst if r.active and r.where not in trace]
    L += ['', f'Planned ids, whole model: {len(plan)}; built: {len(built)}; differences: {len(plan ^ built)}. '
              f'Active Profiles, Profile selection and Rules rows without an element: {", ".join(unmapped) or "none"}.', '']
    return L


def comments_section(model, problems) -> list[str]:
    """Stage 5 part of the report."""
    L = ['## Stage 5: comments', '']
    if model is None:
        return L + ['Not built: Stage 1 reported errors.', '']
    kinds = Counter(); without = []
    for e in model.elements():
        if e.kind == 'Model' or e.id.endswith('.ownedEnd'):
            continue
        kinds[(e.kind, bool(e.comment))] += 1
        if not e.comment and e.kind in ('Class', 'DataType', 'Enumeration', 'PrimitiveType', 'Property', 'Package'):
            without.append(e.id)
    L += ['| Element kind | With comment | Without |', '|---|---|---|']
    for k in sorted({k for k, _ in kinds}):
        L.append(f'| {k} | {kinds[(k, True)]} | {kinds[(k, False)]} |')
    L += ['', 'Associations, dependencies and enumeration literals get a comment only where docs/ has one.', '',
          f'Classes, data types and properties without a comment ({len(without)}; no docs/ text and no definition in the pinned '
          f'source): {", ".join(without) or "none"}.', '',
          f'Problems (docs/ entries without an element, invalid rST): {len(problems)}' + (': ' + '; '.join(problems) if problems else '.'), '']
    return L


def report(wb, findings, checker) -> str:
    errs = [f for f in findings if f.severity == 'error']
    warns = [f for f in findings if f.severity == 'warning']
    L = ['# Generator report – Stage 1 (loader and checks)', '',
         f'Source: `{os.path.relpath(wb.src, ROOT)}` · errors: **{len(errs)}** · warnings: {len(warns)}', '',
         '## Checks', '', '| Code | Check | Decisions | Errors | Warnings |', '|---|---|---|---|---|']
    ce, cw = Counter(f.code for f in errs), Counter(f.code for f in warns)
    for code, (title, dec) in TITLES.items():
        L.append(f'| {code} | {title} | {dec} | {ce.get(code, 0)} | {cw.get(code, 0)} |')
    for head, lst in (('Errors', errs), ('Warnings', warns)):
        L += ['', f'## {head} ({len(lst)})', '']
        L += [f'- **{f.code}** {f.where}: {f.message}' for f in lst] or ['none']

    L += ['', '## Records loaded', '', '| Sheet | Rows | Active |', '|---|---|---|']
    for name, lst in (('Profiles', wb.profile_list), ('Namespaces', wb.namespace_list), ('Classes', wb.class_list),
                      ('Properties', wb.property_list), ('Property catalogue', wb.catalogue_list), ('Unions', wb.union_alt_list),
                      ('Enumerations', wb.literal_list), ('Patterns', wb.pattern_list), ('Profile selection', wb.selection_list),
                      ('Rules', wb.rule_list)):
        L.append(f'| {name} | {len(lst)} | {sum(1 for x in lst if x.active)} |')

    plan = getattr(checker, 'plan', [])
    if plan:
        L += ['', '## Planned elements per package (D42 ids)', '',
              'Counted from the planned names that C16/C17 check; Stage 2 creates exactly these.', '',
              'Columns: *attribute* a property typed by a primitive, pattern, enumeration or data type (drawn inside the class); '
              '*end* the navigable end of an association, i.e. a property typed by a class or union (drawn as a line; its '
              'association is counted under *association*, the unnamed other end is not counted); *redefined attribute* / '
              '*redefined end* a profile class member that narrows a Universe property (D12, D75); *selection* an attribute of a '
              'profile\'s SelectionInformation, one per selected class (D75); *dependency* named UML Dependencies (rdfType, '
              'coType, uses, dependsOn); *literal* enumeration literals; *datatype* the information data types and Universe data '
              'types; *package* includes the model-level packages CDIFModels, CDIFUniverse, CDIFProfiles, CDIFComposites.', '']
        per = defaultdict(Counter)
        for e in plan:
            per[e.package or '(model)'][e.kind] += 1
        kinds = sorted({k for c in per.values() for k in c})
        L += ['| Package | ' + ' | '.join(kinds) + ' |', '|---|' + '---|' * len(kinds)]
        for pk in sorted(per):
            L.append(f'| {pk} | ' + ' | '.join(str(per[pk].get(k, '')) for k in kinds) + ' |')
        L.append(f'| **total** | ' + ' | '.join(str(sum(per[p].get(k, 0) for p in per)) for k in kinds) + ' |')

    cat_only = getattr(checker, 'info_catalogue_only', [])
    L += ['', '## Unions used only as a catalogue widest type (D74 (1))', '',
          'Exempt from U8: they describe the range of a property across classes and never type an instance value.', '',
          ', '.join(cat_only) or 'none', '']

    L += ['## Profile packages (D75)', '',
          'A profile package holds its own rows only. SelectionInformation lists the selected classes and properties; a profile '
          'class exists only where a row narrows its Universe property.', '',
          '| Profile | In composites (D93) | Selected classes | Selected properties | Profile classes | Narrowing redefinitions |', '|---|---|---|---|---|---|']
    for pr in wb.profiles.values():
        sel = wb.selected(pr.id); nar = [s for s in wb.expand(pr.id) if wb.narrows(s)]
        L.append(f'| {pr.id} | {", ".join(c for c, co in wb.composites.items() if pr.id in co.members) or "–"} | {len(sel)} | {sum(len(v) for v in sel.values())} | '
                 f'{len({s.cls for s in nar})} | {"; ".join(f"{s.cls} {s.prop}" for s in nar) or "–"} |')

    L += ['', '## Universe properties outside the profile (D12 (7))', '',
          'Properties of a profile\'s classes that the profile does not select (profiles stand alone, D93): not part of the '
          'profile (open world), not documented by it.', '']
    for pr in wb.profiles.values():
        merged, _ = wb.compose(pr.id)
        classes = sorted({c for c, _ in merged} | {s.cls for s in wb.selections if s.profile == pr.id and not s.prop})
        rows = []
        for c in classes:
            if c not in wb.classes:
                continue
            free = sorted(p for p in wb.class_props(c) if (c, p) not in merged)
            if free:
                rows.append(f'| {c} | {", ".join(free)} |')
        L += [f'### {pr.id}', '', '| Class | Properties |', '|---|---|'] + (rows or ['| – | none |']) + ['']

    L += ['## Rules per profile (D22, D72 GQ-08)', '', '| Profile | Rules | Recommended rows (D56) |', '|---|---|---|']
    for pr in wb.profiles.values():
        L.append(f'| {pr.id} | {sum(1 for r in wb.rules if r.profile == pr.id)} | '
                 f'{sum(1 for s in wb.selections if s.profile == pr.id and s.requirement == "recommended")} |')
    unplaced = [r for r in wb.rules if r.profile not in wb.profiles]
    L += ['', f'Rules the generator could not place: {", ".join(r.id for r in unplaced) or "none"}.', '']
    return '\n'.join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog='python3 -m generator')
    ap.add_argument('command', nargs='?', default='check', choices=['check'])
    ap.add_argument('--src', help='folder with the workbook CSV files (default workbook_src or $CDIF_WB_SRC)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'out'), help='output folder (default out/)')
    a = ap.parse_args(argv)
    wb = load(a.src)
    findings, checker = run(wb)
    os.makedirs(a.out, exist_ok=True)
    errs = sum(1 for f in findings if f.severity == 'error')
    model = trace = None
    comment_problems = []
    if not errs:                                                   # Stage 2 runs only on a checked workbook
        model, trace = build_model(wb)                             # Stages 2 and 4
        comment_problems = add_comments(wb, model)                 # Stage 5
        comment_problems += invalid_comments(model)
        errs += len(comment_problems)
        with open(os.path.join(a.out, 'model_trace.csv'), 'w', encoding='utf-8', newline='') as fh:
            import csv
            w = csv.writer(fh); w.writerow(['Workbook row', 'xmi:id'])
            for row, ids in sorted(trace.items(), key=lambda kv: (kv[0].rsplit(' row ', 1)[0], int(kv[0].rsplit(' ', 1)[1]))):
                for i in ids:
                    w.writerow([row, i])
    xmi_lines = []
    if model is not None:                                          # Stage 3: write and validate the XMI
        xpath = os.path.join(a.out, 'cdif-model.xmi')
        text = write_xmi(model, wb, xpath)
        problems = validate_xmi(xpath)
        import contextlib, io
        from .tools import check_uml
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            uml_problems = check_uml.main(xpath)
        xmi_lines = ['## Stage 3: XMI', '',
                     f'`cdif-model.xmi`: {len(text.encode()):,} bytes, {text.count(chr(10)):,} lines, {len(model.index):,} elements with an xmi:id '
                     f'(plus their suffix elements). UML 2.5 / XMI 2.5.1, canonical element style (D48).', '',
                     f'- Structure (`validate_xmi.py`: ids unique, uuids, idrefs, hrefs, association ends, suffixes): '
                     f'{len(problems)} problems' + (': ' + '; '.join(problems[:20]) if problems else '.'),
                     f'- UML constraints (`tools/check_uml.py`: members_distinguishable, redefinitions, dependency names): '
                     f'{len(uml_problems)} problems' + (': ' + '; '.join(uml_problems[:20]) if uml_problems else '.'),
                     '- Eclipse UML2 Diagnostician (`tools/uml2val/`): to be run in Eclipse or with Maven access.', '']
        errs += len(problems) + len(uml_problems)
        from .divergence.report import run_all                     # Stage 6: divergence report, entry points
        r = run_all(wb, a.out)
        xmi_lines += ['## Stage 6: divergence', '',
                      f'{len(r["diffs"])} differences against the draft UML model and the 1.1 JSON Schemas and SHACL, each with its '
                      f'decision refs: `divergence_report.md`, `divergence.csv`; entry points (D75 (1)): `entrypoints/` '
                      f'({len(r["files"])} files). Draft classifiers without a match: {len(r["unmatched"])}.', '']
        errs += len(r['unmatched'])
    path = os.path.join(a.out, 'generator_report.md')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(report(wb, findings, checker) + '\n'.join(universe_section(wb, model, trace or {}) + profiles_section(wb, model, trace or {}) + comments_section(model, comment_problems) + xmi_lines) + '\n')
    for f in findings:
        print(f)
    print(f'{errs} errors, {sum(1 for f in findings if f.severity == "warning")} warnings; report: {os.path.relpath(path, os.getcwd())}')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
