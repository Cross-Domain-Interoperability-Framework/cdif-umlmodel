"""Raw extraction of IG field tables: (IG, h1, h2, h3, cardinality, content, description, line)."""
import re, sys, json, os
def parse(path):
    h = {1: '', 2: '', 3: ''}; cur = None; out = []
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        m = re.match(r'^(#{1,4})\s+(.*?)\s*(\{#[^}]*\})?$', line)
        if m:
            lvl = len(m.group(1)); t = m.group(2).strip()
            t = re.sub(r'^\*\*(.*)\*\*$', r'\1', t).replace('\\@', '@').strip().rstrip(':').strip("'\"").strip()
            if lvl <= 2:
                h[lvl] = t
                for k in range(lvl + 1, 4): h[k] = ''
                cur = None
            if lvl >= 3:
                h[3] = t
                cur = dict(ig=os.path.basename(path), h1=h[1], h2=h[2], h3=t, card='', content='', desc='', other='', line=n)
                out.append(cur)
            continue
        if cur is None: continue
        s = line.strip()
        m = re.match(r'^-\s*\*\*(Cardinality|Content|Description)[:\*]*\s*\**\s*(.*)', s)
        if m:
            cur[{'Cardinality': 'card', 'Content': 'content', 'Description': 'desc'}[m.group(1)]] = m.group(2).strip()
        elif s and not s.startswith('[↑'):
            cur['other'] = (cur['other'] + ' ' + s).strip()[:600]
    return out
if __name__ == '__main__':
    rows = []
    for f in sorted(os.listdir(sys.argv[1])):
        if f.endswith('.md'): rows += parse(os.path.join(sys.argv[1], f))
    json.dump(rows, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
    print(len(rows))
