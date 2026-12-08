"""One-time bootstrap (D43) of the rST documentation for the profiles other than Data Structure.

Sources: the IG Markdown files (class introductions, package sections), extract/raw.json (field descriptions),
the built workbook (membership, Source IG order, Source definition).
Placement rules:
  - class introduction from the first Source IG of the class -> Definition of the universe class file docs/<prefix>/<Local>.rst;
    introductions from other IGs -> class Explanatory notes in the profile file docs/<profile>/<Local>.rst
  - property description, catalogue entry without Source definition -> catalogue Definition (docs/<prefix>/<Prefix>Properties.rst),
    first IG text wins; a class-specific text that differs -> property Explanatory notes in the universe class file
    (first Source IG) or in the profile file (other IGs)
  - IG sections listed in PKG -> profile package index docs/<profile>/index.rst (Definition, Explanatory notes subsections)
Existing files (Data Structure run, or reviewed files) are never rewritten: missing property sections are appended.
Usage: python bootstrap_profiles.py WORKBOOK IG_DIR DOCS_ROOT [REPORT.md]
"""
import os, re, sys, json, collections, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'extract'))
from ig_map import PROF, klass, pname
from bootstrap_docs import md2rst as line2rst, heading
from bootstrap_package import md2rst as pandoc2rst, chunks
from docs_reader import read_docs

ORDER = ['cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure', 'cdifManifest', 'cdifCodelist', 'cdifConceptScheme']
SKIP_PROFILES = {'cdifDataStructure'}                       # bootstrapped earlier
# profile package: (section used as Definition, [sections that become Explanatory notes subsections])
PKG = {
    'cdifCore': ('CDIF Core Classes and Properties', ['JSON-LD @type', 'Object reference', 'URI-shape values in `propertyID` and `additionalType`',
                 'Repeating values', 'Namespace prefixes and JSON validation.', 'Use of dcat:CatalogRecord',
                 'identifier and version identify different things', 'Polymorphism of PropertyValue']),
    'cdifDiscovery': ('Purpose and scope', ['Conformance', 'Validation', 'Object reference']),
    'cdifDataDescription': ('1. Purpose and scope', ['2. Conformance', 'cdif:Codelist', 'cdifConceptOrTerm', 'Validation']),
    'cdifManifest': ('CDIF Manifest Profile — Implementation Guide', ['Conformance', 'Validation']),
    'cdifCodelist': ('Introduction', ['Object Reference', 'Bidirectional Hierarchy', 'Array Convention', 'Validation']),
    'cdifConceptScheme': ('Purpose and scope', ['2. Conformance', '3. Concepts', '4. Validation', 'Object Reference',
                          'Bidirectional Hierarchy', 'Array Convention']),
}
# class introductions under headings klass() does not map (profile, heading) -> class
INTRO = {('cdifCore', 'Base Class DataSet'): 'schema:Dataset', ('cdifCodelist', 'CdifCodelistConcept'): 'skos:Concept',
         ('cdifConceptScheme', 'cdifConcept'): 'skos:Concept', ('cdifCodelist', 'LanguageTaggedValue'): 'common:LanguageTaggedValue',
         ('cdifConceptScheme', 'LanguageTaggedValue'): 'common:LanguageTaggedValue',
         ('cdifCodelist', 'PropertyValue (for schema:identifier)'): 'cdif:Identifier',
         ('cdifConceptScheme', 'PropertyValue (for schema:identifier)'): 'cdif:Identifier'}
NOT_CLASS = {'Optional Properties', 'Required Properties', 'Data Types', 'Object Reference', 'Object reference'}

def rows(ws):
    h = [c.value for c in ws[1]]
    return [dict(zip(h, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]

def clean_md(md):
    lines = [l for l in md.split('\n') if not l.startswith('[↑') and not re.fullmatch(r'\s*\d{4}-\d{2}-\d{2}\s*', l)]
    md = '\n'.join(lines).strip()
    md = re.sub(r'\[([^\]]+)\]\(#[^)]*\)', r'\1', md)                       # in-page anchors
    md = re.sub(r'^####\s', '##### ', md, flags=re.M)
    md = re.sub(r'^###\s', '#### ', md, flags=re.M)                         # inner headings -> ^ level in index.rst
    items = [l for l in md.split('\n') if l.strip()]
    if len(items) == 1 and re.match(r'^-\s*\S', items[0]):                   # a single bullet is a paragraph
        md = re.sub(r'^-\s*', '', items[0])
    return md

def to_rst(md):
    md = clean_md(md)
    return pandoc2rst(md).replace('.. code::', '.. code-block::') if md else ''

def intros(igdir):
    """(profile, class) -> rST introduction text: text between a class heading and its first sub-heading."""
    out, unplaced = {}, []
    for f, prof in PROF.items():
        if prof in SKIP_PROFILES: continue
        h, buf, n0 = {1: '', 2: '', 3: ''}, [], 0
        def flush(level):
            text = '\n'.join(buf).strip()
            title = h.get(min(level, 3), '')
            if not text or not title: return
            cls = INTRO.get((prof, title))
            if cls is None and level == 2 and title not in NOT_CLASS:
                c = klass({'ig': f, 'h1': h[1], 'h2': title, 'h3': '', 'line': n0})
                cls = c[0] if isinstance(c, list) else c
            if cls is None:
                if level == 2 and title not in NOT_CLASS and title not in PKG.get(prof, ('', []))[1] + [PKG.get(prof, ('',))[0]]: unplaced.append((prof, title))
                return
            rst = to_rst(text)
            if rst: out.setdefault((prof, cls), rst)
        level, fence = 0, False
        for n, line in enumerate(open(os.path.join(igdir, f), encoding='utf-8'), 1):
            if line.lstrip().startswith('```'): fence = not fence
            m = None if fence else re.match(r'^(#{1,4})\s+(.*?)\s*(\{#[^}]*\})?$', line.rstrip('\n'))
            if m:
                flush(level); buf = []
                lvl = len(m.group(1)); t = re.sub(r'^\*\*(.*)\*\*$', r'\1', m.group(2)).replace('\\@', '@').strip().rstrip(':').strip('"\'')
                if lvl <= 2:
                    h[lvl] = t
                    for k in range(lvl + 1, 4): h[k] = ''
                else:
                    h[3] = t
                level, n0 = lvl, n
                continue
            buf.append(line.rstrip('\n'))
        flush(level)
    return out, unplaced

def field_descs(raw, props):
    """(class, property) -> {profile: rST text}; also the unplaced entries."""
    out, unplaced = collections.defaultdict(dict), []
    for r in raw:
        prof = PROF.get(r['ig'])
        h3 = r['h3'].lstrip('/')
        if not prof or h3.startswith('@') or (prof, h3) in INTRO: continue
        text = r['desc'] or re.sub(r'^-\s*', '', r['other'])
        if not text: continue
        c = klass(r)
        for cls in (c if isinstance(c, list) else [c]):
            p = pname(r['h3'], cls) if cls else None
            if not cls or (cls, p) not in props:
                unplaced.append((prof, r['h2'] or r['h1'], r['h3'], cls, p)); continue
            t = line2rst(text)
            prev = out[(cls, p)].get(prof)
            out[(cls, p)][prof] = t if not prev or prev == t else prev + '\n\n' + t
    return out, unplaced

class Doc:
    """In-memory content of one class / catalogue file: class parts and property parts, each (text, bootstrap note)."""
    def __init__(self, title): self.title, self.parts, self.props = title, {}, collections.OrderedDict()
    def render(self, prop_part_only=False):
        out = '' if prop_part_only else heading(self.title, '=')
        if not prop_part_only:
            for part in ('Definition', 'Examples', 'Explanatory notes'):
                if part in self.parts: out += sec(part, '-', *self.parts[part])
            if self.props: out += heading('Properties', '-')
        for name, parts in self.props.items():
            out += heading(name, '~')
            for part in ('Definition', 'Examples', 'Explanatory notes'):
                if part in parts: out += sec(part, '^', *parts[part])
        return out

def sec(title, ch, text, note):
    return heading(title, ch) + (f'.. bootstrap: {note}\n\n' if note else '') + text.strip() + '\n\n'

def main(wbpath, igdir, root, report=None):
    wb = openpyxl.load_workbook(wbpath, data_only=True)
    C = {r['Class']: r for r in rows(wb['Classes']) if r['Status'] != 'dropped'}
    P = {(r['Class'], r['Property']): r for r in rows(wb['Properties']) if r['Status'] != 'dropped'}
    K = {r['Property']: r for r in rows(wb['Property catalogue'])}
    PS = [r for r in rows(wb['Profile selection']) if r['Included'] == 'yes']
    in_ps = {(r['Profile'], r['Class'], r['Property'] or '') for r in PS}
    existing = read_docs(root)
    raw = json.load(open(os.path.join(HERE, '..', 'extract', 'raw.json'), encoding='utf-8'))
    cintro, un_c = intros(igdir)
    pdesc, un_p = field_descs(raw, P)
    def igs(s): return [x.strip() for x in str(s or '').split(',') if x.strip()]
    def ordered(profs, first): return [p for p in first if p in profs] + [p for p in ORDER if p in profs and p not in first]
    files, notes = {}, []                                                # path -> Doc
    def doc(dirname, local):
        path = os.path.join(root, dirname, f'{local}.rst')
        return files.setdefault(path, Doc(local))
    def qid(dirname, local): return f'{dirname}.{local}'
    # ---- classes
    for cls, crow in C.items():
        profs = [p for (p, c) in cintro if c == cls]
        if not profs: continue
        order = ordered(profs, igs(crow['Source IG']))
        pre, local = cls.split(':', 1)
        first = order[0]
        if first not in SKIP_PROFILES and not existing.get(qid(pre, local), {}).get('Definition'):
            note = f'from the {first} IG introduction; review' + ('; the class also has a Source definition' if crow.get('Source definition') else '')
            doc(pre, local).parts['Definition'] = (cintro[(first, cls)], note)
        for p in order[1:]:
            if p in SKIP_PROFILES: continue
            if cintro[(p, cls)] == cintro[(first, cls)]: continue
            if (p, cls, '') not in in_ps: notes.append(f'{p}: introduction of {cls} not placed, the class is not selected in the profile'); continue
            doc(p, local).parts['Explanatory notes'] = (cintro[(p, cls)], f'from the {p} IG introduction; profile-specific; review')
    # ---- properties and catalogue
    catdef = {}
    for k, r in K.items():
        pre, loc = k.split(':', 1)
        e = existing.get(f'{pre}.{pre[0].upper() + pre[1:]}Properties.{loc}', {}).get('Definition')
        if e: catdef[k] = e
    for (cls, prop), by in sorted(pdesc.items()):
        order = ordered(list(by), igs(P[(cls, prop)]['Source IG']))
        first = order[0]
        pre, local = cls.split(':', 1)
        ppre, ploc = prop.split(':', 1)
        if not (K.get(prop) or {}).get('Source definition') and prop not in catdef:
            catdef[prop] = by[first]
            cat = doc(ppre, ppre[0].upper() + ppre[1:] + 'Properties')
            cat.props[ploc] = {'Definition': (by[first], f'from the {first} IG ({cls}); review')}
        base = catdef.get(prop)
        if by[first] != base and first not in SKIP_PROFILES and not existing.get(f'{pre}.{local}.{ploc}'):
            doc(pre, local).props.setdefault(ploc, {})['Explanatory notes'] = (
                by[first], f'class-specific text from the {first} IG; merge into the catalogue definition or keep as a note')
        for p in order[1:]:
            if p in SKIP_PROFILES or by[p] in (by[first], base): continue
            if (p, cls, prop) not in in_ps: notes.append(f'{p}: text for {cls} {prop} not placed, the property is not selected in the profile'); continue
            doc(p, local).props.setdefault(ploc, {})['Explanatory notes'] = (by[p], f'profile-specific text from the {p} IG; review')
    # ---- profile class elements need a selection row for the class itself
    for path, d in files.items():
        dirname = os.path.basename(os.path.dirname(path))
        if dirname in PKG:
            cls = [c for c in C if c.split(':', 1)[1] == d.title and (dirname, c, '') in in_ps]
            if len(cls) != 1: notes.append(f'{path}: {len(cls)} selected classes with the local name {d.title} in {dirname}')
    # ---- package index files
    for prof, (intro, sections) in PKG.items():
        path = os.path.join(root, prof, 'index.rst')
        if os.path.exists(path): notes.append(f'{path} exists, not rewritten'); continue
        parts = chunks(open(os.path.join(igdir, [f for f, p in PROF.items() if p == prof][0]), encoding='utf-8').read())
        found = collections.defaultdict(list)
        for t, b in parts:
            if t: found[t].append(b)
        body = heading(prof, '=')
        if intro in found:
            body += sec('Definition', '-', to_rst(found[intro][0]), f'from the IG section "{intro}"; review')
        body += heading('Explanatory notes', '-')
        for s in sections:
            if s not in found: notes.append(f'{prof}: IG section "{s}" not found'); continue
            title = re.sub(r'^\d+\.\s*', '', s).rstrip('.').replace('`', '')
            text = to_rst('\n\n'.join(found[s]))
            if text: body += sec(title, '~', text, f'from the IG section "{s}"; review')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(body.rstrip() + '\n')
        files.pop(path, None)
        print(path)
    # ---- write class, catalogue and profile files (append to existing ones)
    for path, d in sorted(files.items()):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path):
            if d.title.endswith('Properties') and not d.parts:
                d.props = collections.OrderedDict(sorted(d.props.items()))
            open(path, 'w', encoding='utf-8').write(d.render().rstrip() + '\n'); print(path); continue
        text = open(path, encoding='utf-8').read()
        missing = [k for k in d.parts if not re.search(rf'^{re.escape(k)}\n-+$', text, re.M)]
        if missing: notes.append(f'{path}: existing file lacks {", ".join(missing)}; not inserted (append-only)')
        new = collections.OrderedDict((k, v) for k, v in sorted(d.props.items()) if not re.search(rf'^{re.escape(k)}\n~+$', text, re.M))
        if not new: continue
        d.props = new
        add = ('' if re.search(r'^Properties\n-+$', text, re.M) else '\n' + heading('Properties', '-').rstrip() + '\n')
        open(path, 'w', encoding='utf-8').write(text.rstrip() + '\n' + add + '\n' + d.render(True).rstrip() + '\n')
        print(path, '(appended', len(new), 'properties)')
    lines = ['# Documentation bootstrap: other profiles', '']
    lines += ['## Not placed', ''] + [f'- {n}' for n in notes]
    lines += ['', '## IG class sections without a model class', ''] + [f'- {p}: "{t}"' for p, t in un_c]
    lines += ['', '## IG field descriptions without a workbook row', ''] + [f'- {p}: {h} / {h3} -> {c} {pp}' for p, h, h3, c, pp in un_p if p not in SKIP_PROFILES]
    if report: open(report, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    else: print('\n'.join(lines))

if __name__ == '__main__':
    main(*sys.argv[1:5])
