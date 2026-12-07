"""One-time bootstrap (D43): write the initial rST documentation files for one profile
from the IG field descriptions, the workbook's text columns and the current UML model.
After this run the files in docs/ are the source; the workbook keeps no definitions.

Usage: python bootstrap_docs.py WORKBOOK IG.md PROFILE OUTDIR
"""
import re, sys, os, collections, openpyxl

D11 = {f'cdif:{n}': f'cdi:{n}' for n in ['DataStructureComponent', 'AttributeComponent', 'DimensionComponent',
       'IdentifierComponent', 'MeasureComponent', 'VariableDescriptorComponent', 'VariableValueComponent',
       'RepresentedVariable', 'UnitType', 'DescriptorVariable']}

def model_key(k):
    """IG key -> decided key: D29 (cdi: -> cdif: for properties), D41 (camelCase)."""
    if not re.match(r'(cdi|cdif):[a-z]', k): return k
    pre, loc = k.split(':', 1)
    loc = re.sub(r'_([A-Z])', r'\1', loc)
    return f'cdif:{loc}'

def rename_curies(t):
    t = re.sub(r'\b(cdif?):([A-Z][A-Za-z]*)\b', lambda m: D11.get(m.group(0), m.group(0)), t)
    return re.sub(r'\b(cdif?):([a-z][A-Za-z_]*)\b', lambda m: model_key(m.group(0)), t)

def md2rst(t):
    t = rename_curies(t)
    t = re.sub(r'(?<!`)`([^`]+)`(?!`)', r'``\1``', t)
    t = re.sub(r'\[([^\]]+)\]\((http[^)]+)\)', r'`\1 <\2>`__', t)
    t = re.sub(r'\[([^\]]+)\]\(#[^)]*\)', r'\1', t)
    return t.strip()

def parse_ig(path):
    cls, cur, prop = {}, None, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        m = re.match(r'^## (\S+:\S+)', line)
        if m:
            cur = D11.get(m.group(1), m.group(1)); prop = None
            cls[cur] = {'desc': '', 'props': {}}
            continue
        m = re.match(r'^### (\S+)', line)
        if m and cur:
            prop = model_key(m.group(1)); continue
        if cur is None or line.startswith('[↑'): continue
        if prop is None and line.startswith('- ') and not cls[cur]['desc']:
            cls[cur]['desc'] = md2rst(line[2:])
        m = re.match(r'^- \*\*Description:\*\*\s*(.*)', line)
        if m and prop and not prop.startswith('@'):
            cls[cur]['props'][prop] = md2rst(m.group(1))
    return cls

def sheet_rows(ws):
    h = [c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]: yield dict(zip(h, r))

def heading(text, ch): return f'{text}\n{ch * len(text)}\n\n'

def section(title, body, ch, note=None):
    if not body: return ''
    out = heading(title, ch)
    if note: out += f'.. bootstrap: {note}\n\n'
    return out + body.strip() + '\n\n'

def main(wbpath, igpath, profile, outdir):
    wb = openpyxl.load_workbook(wbpath, data_only=True)
    members = {r['Class'] for r in sheet_rows(wb['Profile selection'])
               if r['Profile'] == profile and r['Included'] == 'yes'}           # D45: membership from Profile selection
    for r in sheet_rows(wb['Properties']):                                       # plus classes only reached as value types
        if r['Class'] in members and r['Status'] != 'dropped': members.add(r['Value type'])
    classes = [r for r in sheet_rows(wb['Classes']) if r['Class'] in members and r['Status'] != 'dropped']
    props = collections.defaultdict(list)
    for r in sheet_rows(wb['Properties']):
        if r['Status'] != 'dropped': props[r['Class']].append(r)
    cat = {r['Property']: r for r in sheet_rows(wb['Property catalogue'])}
    ig = parse_ig(igpath)
    written, catdefs = [], {}
    # catalogue definitions: workbook Definition, else first IG description of the key
    for c in classes:
        for p in props.get(c['Class'], []):
            k = p['Property']
            d = (cat.get(k) or {}).get('Definition') or ig.get(c['Class'], {}).get('props', {}).get(k)
            if d and k not in catdefs:
                catdefs[k] = (md2rst(d), f"IG ({c['Class']})" if not (cat.get(k) or {}).get('Definition') else 'workbook catalogue')
    for c in classes:
        pre, name = c['Class'].split(':', 1)
        body = heading(name, '=')
        igc = ig.get(c['Class'], {})
        desc = igc.get('desc') or c.get('Description') or ''
        src = 'IG' if igc.get('desc') else 'workbook Description'
        body += section('Definition', md2rst(desc), '-', f'from the {src}; review')
        body += section('Examples', c.get('Examples') or '', '-')
        body += section('Explanatory notes', c.get('Explanatory notes') or '', '-')
        psec = ''
        for p in props.get(c['Class'], []):
            k = p['Property']
            igd = igc.get('props', {}).get(k)
            notes = []
            if igd and catdefs.get(k, ('',))[0] != md2rst(igd):
                notes.append((md2rst(igd), 'class-specific IG text; merge into the catalogue definition or keep as a note'))
            if p.get('Explanatory notes'):
                notes.append((p['Explanatory notes'], 'from the workbook'))
            if notes:
                psec += heading(k.split(':', 1)[1], '~')
                for t, n in notes:
                    psec += section('Explanatory notes', t, '^', n)
        if psec:
            body += heading('Properties', '-') + psec
        path = os.path.join(outdir, pre, f'{name}.rst')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(body.rstrip() + '\n')
        written.append(path)
    # catalogue files, one per vocabulary
    byvoc = collections.defaultdict(list)
    for k, v in sorted(catdefs.items()):
        byvoc[k.split(':', 1)[0]].append((k.split(':', 1)[1], v))
    for pre, items in byvoc.items():
        cname = pre[0].upper() + pre[1:] + 'Properties'
        body = heading(cname, '=') + heading('Properties', '-')
        for name, (d, src) in items:
            body += heading(name, '~') + section('Definition', d, '^', f'from the {src}; review')
        path = os.path.join(outdir, pre, f'{cname}.rst')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # merge: keep sections already present from another profile run
        open(path, 'w', encoding='utf-8').write(body.rstrip() + '\n')
        written.append(path)
    for p in written: print(p)

if __name__ == '__main__':
    main(*sys.argv[1:5])
