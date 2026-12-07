"""Reads the rST documentation files (D43) for the model generator.

File layout: docs/<xmiPrefix>/<Name>.rst, one file per class (and per catalogue class);
docs/<xmiPrefix>/index.rst for the package itself (Universe, reserved and profile packages).
In index.rst the three parts may contain subsections (~ and ^); class files stay strict.
'.. literalinclude:: path' (relative to the file, option :language:) is expanded into a code block,
because the ownedComment in the XMI must be self-contained.
  Name            (=)  title, equals the file name
  Definition      (-)  | Examples (-) | Explanatory notes (-)      for the class
  Properties      (-)
    <property>    (~)  one section per property (local name)
      Definition / Examples / Explanatory notes (^)
Lines '.. bootstrap: …' are rST comments: ignored in output, removed once reviewed.

read_docs(root) -> {qualified id (D42): {'Definition': str, 'Examples': str, 'Explanatory notes': str}}
comment_body(sections, source_definition) -> the ownedComment text (D26), DDI-CDI headings.
"""
import os, re, io
from docutils.core import publish_doctree
from docutils.utils import Reporter

PARTS = ('Definition', 'Examples', 'Explanatory notes')
LEVEL = {'=': 0, '-': 1, '~': 2, '^': 3}

class DocError(Exception): pass

def _sections(lines):
    """Split into (level, title, body-lines) using the underline characters of the convention."""
    out, i = [], 0
    cur = None
    while i < len(lines):
        if i + 1 < len(lines) and lines[i].strip() and re.fullmatch(r'([=\-~^])\1*', lines[i + 1].strip() or 'x') \
                and len(lines[i + 1].strip()) >= len(lines[i].strip()):
            cur = [LEVEL[lines[i + 1].strip()[0]], lines[i].strip(), []]
            out.append(cur); i += 2; continue
        if cur is None:
            if lines[i].strip(): raise DocError('text before the title')
        else:
            cur[2].append(lines[i])
        i += 1
    return out

def _clean(body):
    text = '\n'.join(l for l in body if not l.startswith('.. bootstrap:')).strip()
    return re.sub(r'\n{3,}', '\n\n', text)

def _expand_includes(text, base, where):
    out, lines, i = [], text.split('\n'), 0
    while i < len(lines):
        m = re.match(r'\.\. literalinclude::\s*(\S+)', lines[i])
        if not m:
            out.append(lines[i]); i += 1; continue
        lang, i = '', i + 1
        while i < len(lines) and re.match(r'\s+:', lines[i]):
            mm = re.match(r'\s+:language:\s*(\S+)', lines[i])
            if mm: lang = mm.group(1)
            i += 1
        path = os.path.normpath(os.path.join(base, m.group(1)))
        if not os.path.exists(path): raise DocError(f'{where}: literalinclude file not found: {path}')
        out.append(f'.. code-block:: {lang}'.rstrip()); out.append('')
        out.extend('   ' + l if l.strip() else '' for l in open(path, encoding='utf-8').read().rstrip().split('\n'))
    return '\n'.join(out)

def _validate(text, where):
    stream = io.StringIO()
    publish_doctree(text, settings_overrides={'report_level': Reporter.WARNING_LEVEL, 'halt_level': 5,
                                              'warning_stream': stream, 'syntax_highlight': 'none'})
    if stream.getvalue().strip():
        raise DocError(f'{where}: invalid rST: {stream.getvalue().strip().splitlines()[0]}')

def read_file(path, prefix):
    name = os.path.splitext(os.path.basename(path))[0]
    is_pkg = name == 'index'
    title_exp = prefix if is_pkg else name
    secs = _sections(open(path, encoding='utf-8').read().splitlines())
    if not secs or secs[0][0] != 0 or secs[0][1] != title_exp:
        raise DocError(f'{path}: title must be "{title_exp}" underlined with =')
    owner = prefix if is_pkg else f'{prefix}.{name}'
    docs, el, in_props, part, target = {owner: {}}, owner, False, None, None
    raw = {}
    for lvl, title, body in secs[1:]:
        if lvl == 1 and title == 'Properties' and not is_pkg:
            in_props, part = True, None; continue
        if lvl == 1 and title in PARTS and not in_props:
            target, part = owner, title
        elif lvl == 2 and in_props:
            el = f'{owner}.{title}'
            if el in docs: raise DocError(f'{path}: property section "{title}" twice')
            docs[el] = {}; part = None; continue
        elif lvl == 3 and in_props and title in PARTS:
            target, part = el, title
        elif is_pkg and lvl in (2, 3) and part:
            raw[(target, part)].append(''); raw[(target, part)].append(title)
            raw[(target, part)].append(('-' if lvl == 2 else '~') * len(title)); raw[(target, part)].append('')
            raw[(target, part)].extend(body); continue
        else:
            raise DocError(f'{path}: unexpected section "{title}" (level {"=-~^"[lvl]})')
        if (target, part) in raw: raise DocError(f'{path}: section "{part}" twice for {target}')
        raw[(target, part)] = list(body)
    for (target, part), body in raw.items():
        text = _clean(body)
        if text:
            text = _expand_includes(text, os.path.dirname(path), f'{path} / {target} / {part}')
            _validate(text, f'{path} / {target} / {part}')
            docs[target][part] = text
    return docs

def read_docs(root):
    docs = {}
    for prefix in sorted(os.listdir(root)):
        d = os.path.join(root, prefix)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if f.endswith('.rst'):
                docs.update(read_file(os.path.join(d, f), prefix))
    return docs

def comment_body(sections, source_definition=''):
    out = []
    for title, text in (('Definition', sections.get('Definition', '')),
                        ('Source definition', source_definition),
                        ('Examples', sections.get('Examples', '')),
                        ('Explanatory notes', sections.get('Explanatory notes', ''))):
        if text:
            out.append(f'{title}\n{"=" * len(title)}\n\n{text}')
    return '\n\n'.join(out)
