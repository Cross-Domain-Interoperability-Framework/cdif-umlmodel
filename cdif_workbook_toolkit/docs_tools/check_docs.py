"""Checks the rST documentation against the workbook (D43) and prints example comment bodies.
Usage: python check_docs.py WORKBOOK DOCS_ROOT PROFILE [element ...]"""
import sys, openpyxl
from docs_reader import read_docs, comment_body, DocError

def rows(ws):
    h = [c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]: yield dict(zip(h, r))

def qid(curie):                     # D42: prefix.qualified.name
    return curie.replace(':', '.', 1)

def main(wbpath, root, profile, *show):
    wb = openpyxl.load_workbook(wbpath, data_only=True)
    try:
        docs = read_docs(root)
    except DocError as e:
        print('ERROR', e); return 1
    classes = {r['Class']: r for r in rows(wb['Classes']) if r['Status'] != 'dropped'}
    props = {(r['Class'], r['Property']): r for r in rows(wb['Properties']) if r['Status'] != 'dropped'}
    cat = {r['Property']: r for r in rows(wb['Property catalogue'])}
    expected = {qid(c): ('class', r) for c, r in classes.items()}
    ns = list(rows(wb['Namespaces']))
    for r in ns:
        expected[r['XMI prefix']] = ('package', r)
    for r in rows(wb['Profiles']):
        expected[r['ID']] = ('profile package', r)
    for r in rows(wb['Profile selection']):
        if r['Included'] != 'yes': continue
        local = r['Class'].split(':', 1)[1]
        if not r['Property']:
            expected[f"{r['Profile']}.{local}"] = ('profile class', r)
        else:
            expected[f"{r['Profile']}.{local}.{r['Property'].split(':', 1)[1]}"] = ('profile property', r)
    expected.update({qid(c) + '.' + p.split(':', 1)[1]: ('property', r) for (c, p), r in props.items()})
    for p, r in cat.items():
        pre, loc = p.split(':', 1)
        expected[f'{pre}.{pre[0].upper() + pre[1:]}Properties'] = ('catalogue', None)
        expected[f'{pre}.{pre[0].upper() + pre[1:]}Properties.{loc}'] = ('catalogue entry', r)
    errors = [f'no model element for documentation {k}' for k in docs if k not in expected]
    members = {r['Class'] for r in rows(wb['Profile selection']) if r['Profile'] == profile and r['Included'] == 'yes'}
    sel = {(r['Class'], r['Property']) for r in rows(wb['Profile selection']) if r['Profile'] == profile and r['Included'] == 'yes' and r['Property']}
    members |= {r['Value type'] for (c, p), r in props.items() if (c, p) in sel}   # D45: membership from Profile selection (only the profile's properties)
    alts = {}
    for r in rows(wb['Unions']): alts.setdefault(r['Union'], []).append(r['Alternative type'])
    for u in [m for m in members if m in alts]: members |= set(alts[u])
    if profile == 'all': members = set(classes)            # D71: whole-model coverage
    # D71 (R-045): unions and enumerations get generated definitions (alternatives, literals); adopted classes use their Source definition
    warnings = [f'class without Definition: {qid(c)}' for c, r in classes.items()
                if c in members and r['Kind'] not in ('union', 'enumeration') and not r.get('Source definition') and not docs.get(qid(c), {}).get('Definition')]
    warnings += [f'catalogue entry without Definition or Source definition: {p}' for p, r in cat.items()
                 if any(c for (c, q) in sel if q == p)
                 and not docs.get(f"{p.split(':')[0]}.{p.split(':')[0][0].upper() + p.split(':')[0][1:]}Properties.{p.split(':')[1]}", {}).get('Definition')
                 and not r.get('Source definition')]
    external = lambda r: r.get('Namespace IRI') and not str(r['Namespace IRI']).startswith('https://w3id.org/cdif/')
    warnings += [f'external vocabulary without Source release (its package page links the pinned release): {r["XMI prefix"]}'
                 for r in ns if external(r) and not r.get('Source release')]
    warnings += [f'package without Definition: {r["XMI prefix"]}' for r in ns
                 if not external(r) and not docs.get(r['XMI prefix'], {}).get('Definition')]
    warnings += [f'profile package without Definition: {r["ID"]}' for r in rows(wb['Profiles'])
                 if r['ID'] == profile and not docs.get(r['ID'], {}).get('Definition')]
    for e in errors: print('ERROR', e)
    for w in warnings: print('WARNING', w)
    print(f'{len(docs)} documented elements, {len(errors)} errors, {len(warnings)} warnings')
    for el in show:
        kind, r = expected.get(el, (None, None))
        src = (r or {}).get('Source definition') or ''
        print(f'\n--- ownedComment of {el} ---\n' + comment_body(docs.get(el, {}), src))
    return 1 if errors else 0

if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
