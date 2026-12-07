"""D63 (5 Dec, review R-024/R-025): pattern base types. Run after apply_d62.py; then extract/catalogue_widest.py derives the catalogue."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
f, cols = SHEETS['Patterns']
rows = list(csv.DictReader(open(os.path.join(SRC, f), encoding='utf-8')))
for r in rows:
    if not r.get('Base type'): r['Base type'] = {'patterns:HttpUrl': 'xsd:anyURI'}.get(r['Pattern'], 'String')
with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
print('D63 applied')
