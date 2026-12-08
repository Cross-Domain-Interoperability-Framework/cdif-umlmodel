"""D55 (3 Dec): common:Resource is a class (D21, D47), referenced by @id only (review R-004). Run after apply_d54.py."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..'))
from wb_schema import SHEETS
f, cols = SHEETS['Classes']
C = list(csv.DictReader(open(os.path.join(SRC, f), encoding='utf-8')))
for c in C:
    if c['Class'] == 'common:Resource':
        c.update({'Kind': 'class', 'Abstract': 'no', 'Identity': 'required', 'Type values': '', 'Type match': '', 'Status': 'decided'})
        c['Decision refs'] = 'D21, D47, D55'
        c['Resolution'] = ('D21/D55: reserved class for open ranges (rdfs:Resource): an instance is only an @id reference, carries no @type '
                           'and no features; every property typed by it has Embedding reference (aggregation none), giving {"@id": "…"}.')
with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({k: r.get(k, '') for k in cols}) for r in C]
print('D55 applied')
