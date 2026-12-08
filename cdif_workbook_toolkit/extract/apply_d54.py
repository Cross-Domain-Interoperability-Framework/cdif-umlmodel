"""D54 (3 Dec): union classes move to the reserved package unions (D14, D48; review R-003). Run last (after apply_d53.py).
Renames every cdif:<Name> union to unions:<Name> in all sheets, including rule texts and notes."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..'))
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
C = rd('Classes')
names = sorted({c['Class'].split(':', 1)[1] for c in C if c['Kind'] == 'union' and c['Class'].startswith('cdif:')}, key=len, reverse=True)
pat = re.compile(r'\bcdif:(' + '|'.join(map(re.escape, names)) + r')\b') if names else None
n = 0
for sheet in SHEETS:
    rows = rd(sheet)
    if not rows or not pat: continue
    for r in rows:
        for k, v in r.items():
            if isinstance(v, str) and pat.search(v):
                r[k] = pat.sub(r'unions:\1', v); n += 1
    if sheet == 'Classes':
        for r in rows:
            if r['Kind'] == 'union' and 'D54' not in r['Decision refs']:
                r['Decision refs'] = (r['Decision refs'] + ', ' if r['Decision refs'] else '') + 'D54'
    wr(sheet, rows)
print('D54 applied:', len(names), 'unions renamed,', n, 'cells changed')
