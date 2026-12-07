"""D72 (5 Dec, generator questions): drop the Type match column (convention: @type contains). Run after apply_d71.py."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
f, cols = SHEETS['Classes']
rows = list(csv.DictReader(open(os.path.join(SRC, f), encoding='utf-8')))
bad = [r['Class'] for r in rows if r.get('Type match') not in (None, '', 'contains')]
if bad: raise SystemExit(f'Type match other than contains: {bad}')
with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
print('D72 applied: Type match dropped from', f)
