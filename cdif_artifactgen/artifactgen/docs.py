"""Documentation of the resolved model (D26, D79; artifact specification, section 9).

The toolkit assembles documentation per UML element (generator/comments.py, Stage 5), on the in-memory model the
generator builds from the workbook. That model is built here as well (never read from the XMI) and its comment bodies
are split back into the five parts. Finding for the resolved-model interface: documentation is the one part of the
resolved model that is not available without building the UML element tree; see the prototype report.

Parts: Definition, Source definition, Examples, Explanatory notes, Property notes (profile selections).
Plain text for targets that take it: the rST markup is stripped, the wording is kept (section 9).
"""
from __future__ import annotations
import re
from functools import lru_cache
from generator.load import local, prefix
from generator.names import Namer, selection_attr, rule_attr

PARTS = ('Definition', 'Source definition', 'Examples', 'Explanatory notes', 'Property notes')


def split_sections(body: str) -> dict[str, str]:
    out, cur, buf = {}, None, []
    lines = (body or '').split('\n')
    i = 0
    while i < len(lines):
        if i + 1 < len(lines) and lines[i].strip() in PARTS and re.fullmatch(r'=+', lines[i + 1].strip() or 'x'):
            if cur:
                out[cur] = '\n'.join(buf).strip()
            cur, buf = lines[i].strip(), []
            i += 2
            continue
        buf.append(lines[i]); i += 1
    if cur:
        out[cur] = '\n'.join(buf).strip()
    return out


def rst_to_text(s: str) -> str:
    """Strip inline rST markup; keep the words (section 9). Code blocks are dropped from plain text."""
    if not s:
        return ''
    s = re.sub(r'\.\. code-block::[^\n]*\n(\n|[ \t]+[^\n]*\n?)*', '', s + '\n')
    s = re.sub(r'`([^`<]+?)\s*<([^>]+)>`__?', r'\1 (\2)', s)
    s = re.sub(r'``([^`]+)``', r'\1', s)
    s = re.sub(r':\w+:`([^`]+)`', r'\1', s)
    s = re.sub(r'`([^`]+)`_{0,2}', r'\1', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'\1', s)
    s = re.sub(r'(?<![\w\\])\*([^*\s][^*]*?)\*(?!\w)', r'\1', s)
    s = re.sub(r'\\(.)', r'\1', s)
    s = re.sub(r'[ \t]+\n', '\n', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


def code_blocks(s: str) -> list[str]:
    out = []
    for m in re.finditer(r'\.\. code-block::[^\n]*\n\n((?:[ \t]+[^\n]*\n?|\n)+)', (s or '') + '\n'):
        lines = m.group(1).rstrip('\n').split('\n')
        ind = min((len(l) - len(l.lstrip()) for l in lines if l.strip()), default=0)
        out.append('\n'.join(l[ind:] for l in lines).strip())
    return out


class Docs:
    def __init__(self, rm):
        from generator.build_profiles import build_model
        from generator.comments import CommentBuilder
        self.rm, self.wb = rm, rm.wb
        self.model, _ = build_model(self.wb)
        cb = CommentBuilder(self.wb, self.model)
        self.problems = cb.build()
        self.nm = Namer(self.wb)

    @lru_cache(maxsize=None)
    def _parts(self, eid: str) -> dict:
        e = self.model.index.get(eid)
        return split_sections(e.comment) if e is not None else {}

    def cls(self, c: str) -> dict:
        return self._parts(f'{self.nm.pkg(c)}.{local(c)}')

    def prop(self, owner: str, curie: str) -> dict:
        return self._parts(f'{self.nm.pkg(owner)}.{local(owner)}.{local(curie)}')

    def selection(self, profile: str, c: str) -> dict:
        return self._parts(f'{profile}.SelectionInformation.{selection_attr(c)}')

    def profile_note(self, profile: str, c: str, curie: str) -> str:
        """The profile's note on a property: the redefinition's comment where the profile narrows it, else the
        SelectionInformation 'Property notes' entry (D72 GQ-33 as amended by D75; D79)."""
        red = self.model.index.get(f'{profile}.{local(c)}.{local(curie)}')
        if red is not None and red.kind == 'Property' and red.comment and not red.comment.startswith('Definition\n==========\n\nNarrowed in'):
            p = split_sections(red.comment)
            return '\n\n'.join(p[k] for k in ('Definition', 'Examples', 'Explanatory notes') if p.get(k))
        notes = self.selection(profile, c).get('Property notes', '')
        role = local(curie)
        m = re.search(rf'(?m)^{re.escape(role)}\n((?:[ \t]+[^\n]*\n?|\n)+)', notes + '\n')
        if not m:
            return ''
        lines = m.group(1).rstrip().split('\n')
        return '\n'.join(l[3:] if l.startswith('   ') else l for l in lines).strip()

    def package(self, pid: str) -> dict:
        return self._parts(pid)

    def rule_message(self, rule) -> str:
        """D83 (7): the rule's Definition is its message."""
        pkg = rule.profile or self.nm.pkg(rule.applies_to)
        attr = rule_attr(rule.id) if rule.origin == 'workbook' else rule.id
        d = self._parts(f'{pkg}.RuleInformation.{attr}').get('Definition', '')
        return rst_to_text(d) or rule.message

    # plain-text descriptions --------------------------------------------------
    def text(self, parts: dict, with_source: bool = True) -> str:
        d = rst_to_text(parts.get('Definition', ''))
        s = rst_to_text(parts.get('Source definition', '')) if with_source else ''
        return '\n\n'.join(x for x in (d, f'Source definition: {s}' if s else '') if x)
