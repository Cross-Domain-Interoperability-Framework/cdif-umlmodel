"""Comments: rST sections and their plain-text form (RM-08, TXT-01 to TXT-03)."""
from __future__ import annotations

import re

from docutils import nodes
from docutils.core import publish_doctree

from .model import Comment

_SETTINGS = {'report_level': 5, 'halt_level': 5, 'file_insertion_enabled': False, 'raw_enabled': False}


def parse(rst: str) -> Comment:
    """TXT-01: parse with docutils and take the sections of interface spec 8 by title."""
    doc = publish_doctree(rst, settings_overrides=_SETTINGS)
    c = Comment(rst)
    # A comment with a single section is promoted to the document title by docutils.
    if doc.get('title') and not any(isinstance(n, nodes.section) for n in doc.children):
        title = doc['title']
        body = [n for n in doc.children if not isinstance(n, nodes.title) and not isinstance(n, nodes.subtitle)]
        c.plain[title] = _blocks(body)
        c.sections[title] = _section_source(rst, title)
        return c
    for sec in doc.findall(nodes.section):
        if not isinstance(sec.parent, nodes.document):
            continue
        title = sec[0].astext()
        c.plain[title] = _blocks(list(sec.children[1:]))
        c.sections[title] = _section_source(rst, title)
    return c


def _section_source(rst: str, title: str) -> str:
    m = re.search(r'^' + re.escape(title) + r'\n[=\-~^]{3,}\n(.*?)(?=^[^\n]+\n[=\-~^]{3,}\n|\Z)', rst, re.DOTALL | re.MULTILINE)
    return m.group(1).strip() if m else ''


def plain(rst: str) -> str:
    """The whole comment as plain text."""
    return _blocks(publish_doctree(rst, settings_overrides=_SETTINGS).children)


def _blocks(children: list) -> str:
    """TXT-02: block-level conversion; blocks separated by one blank line."""
    out: list[str] = []
    for n in children:
        if isinstance(n, (nodes.comment, nodes.system_message, nodes.target, nodes.substitution_definition)):
            continue
        if isinstance(n, nodes.paragraph):
            out.append(_inline(n))
        elif isinstance(n, nodes.literal_block):
            out.append(n.astext())
        elif isinstance(n, (nodes.bullet_list, nodes.enumerated_list)):
            out.append('\n'.join('- ' + _blocks(list(item.children)).replace('\n', ' ') for item in n.children))
        elif isinstance(n, nodes.definition_list):
            lines = []
            for item in n.children:
                term = next((_inline(x) for x in item.children if isinstance(x, nodes.term)), '')
                defs = next((_blocks(list(x.children)) for x in item.children if isinstance(x, nodes.definition)), '')
                lines.append(f'{term}: {defs}'.replace('\n', ' '))
            out.append('\n'.join(lines))
        elif isinstance(n, nodes.table):
            rows = []
            for row in n.findall(nodes.row):
                rows.append(' | '.join(_blocks(list(e.children)).replace('\n', ' ') for e in row.children))
            out.append('\n'.join(rows))
        elif isinstance(n, nodes.section):
            out.append(n[0].astext() + '\n\n' + _blocks(list(n.children[1:])))
        elif isinstance(n, (nodes.title, nodes.subtitle)):
            continue
        elif isinstance(n, nodes.Element):
            out.append(_blocks(list(n.children)))
        else:
            out.append(n.astext())
    return '\n\n'.join(b.rstrip() for b in out if b and b.strip())


def _inline(n: nodes.Node) -> str:
    """Inline markup: literal, emphasis, strong -> their text; reference -> text ( URI) when the text differs."""
    parts: list[str] = []
    for c in n.children:
        if isinstance(c, nodes.reference):
            t, uri = c.astext(), c.get('refuri')
            parts.append(t if not uri or uri == t else f'{t} ({uri})')
        elif isinstance(c, nodes.Text):
            parts.append(c.astext())                   # astext() removes docutils' null-escapes of backslash escapes
        elif isinstance(c, (nodes.target, nodes.system_message, nodes.problematic)):
            parts.append(c.astext() if isinstance(c, nodes.problematic) else '')
        else:
            parts.append(_inline(c) if isinstance(c, nodes.Element) and c.children else c.astext())
    return re.sub(r'\s+', ' ', ''.join(parts)).strip()
