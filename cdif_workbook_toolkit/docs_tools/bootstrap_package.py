"""One-time bootstrap (D43) of a profile package's index.rst from its IG: the introduction becomes
Definition; Purpose and scope, Conformance and Validation become subsections of Explanatory notes.
Usage: python bootstrap_package.py IG.md PROFILE_ID OUTDIR"""
import re, sys, os, subprocess
from bootstrap_docs import rename_curies

def md2rst(md):
    md = '\n'.join(l for l in md.split('\n') if not l.startswith('[↑'))
    out = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'rst', '--wrap=none'], input=rename_curies(md),
                         capture_output=True, text=True, check=True).stdout
    return out.replace('.. code:: json', '.. code-block:: json').strip()

def chunks(text):
    """Split the IG Markdown at # and ## headings -> list of (title, body)."""
    out, title, buf, fence = [], None, [], False
    for line in text.split('\n'):
        if line.lstrip().startswith('```'): fence = not fence
        m = None if fence else re.match(r'^(#{1,2}) (.+)', line)
        if m:
            out.append((title, '\n'.join(buf))); title, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    out.append((title, '\n'.join(buf)))
    return out

def main(ig, profile, outdir):
    parts = chunks(open(ig, encoding='utf-8').read())
    intro = parts[1][1] if len(parts) > 1 else ''
    intro = '\n'.join(l for l in intro.split('\n') if not l.startswith('See also'))
    want = [('1. Purpose and scope', 'Purpose and scope'), ('2. Conformance', 'Conformance'), ('Validation', 'Validation')]
    found = {t: b for t, b in parts if t}
    body = f'{profile}\n{"=" * len(profile)}\n\nDefinition\n----------\n\n.. bootstrap: from the IG introduction; review\n\n{md2rst(intro)}\n\n'
    body += 'Explanatory notes\n-----------------\n\n'
    for src, title in want:
        if src in found:
            body += f'{title}\n{"~" * len(title)}\n\n.. bootstrap: from the IG section "{src}"; review\n\n{md2rst(found[src])}\n\n'
    path = os.path.join(outdir, profile, 'index.rst')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(body.rstrip() + '\n')
    print(path)

if __name__ == '__main__':
    main(*sys.argv[1:4])
