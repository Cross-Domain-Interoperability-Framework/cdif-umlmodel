"""D81 (9 Dec), workbook part. Runs after apply_d75.py.

UCMIS conformance, item 6: cdif:Identifier and cdif:DescriptorValueEntry own members typed by classes (aggregation on
data type attributes is not in UCMIS), so they become Kind = class with Identity forbidden (a class without @id is a
value object for the generators). Amends D09, D47, D59. Items 1, 2, 4, 5 extend UCMIS (no workbook change); item 3
(literal values into LiteralInformation) is a generator change only.
"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
SRC = os.environ.get('CDIF_WB_SRC', os.path.join(ROOT, 'workbook_src'))


def rw(sheet, fn):
    f, cols = SHEETS[sheet]; p = os.path.join(SRC, f)
    rows = list(csv.DictReader(open(p, encoding='utf-8', newline='')))
    rows = fn(rows)
    with open(p, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)


def classes(rows):
    hit = 0
    for r in rows:
        if r['Class'] in ('cdif:Identifier', 'cdif:DescriptorValueEntry'):
            assert r['Kind'] == 'datatype' and r['Identity'] == 'forbidden', r['Class']
            r['Kind'] = 'class'
            r['Decision refs'] = ', '.join([x for x in r['Decision refs'].split(', ') if x] + ['D81'])
            note = 'D81 (6): a class without @id (Identity forbidden), not a data type, because it owns class-typed members (UCMIS has no aggregation on data type attributes).'
            r['Resolution'] = (r['Resolution'] + ' ' + note).strip()
            hit += 1
    assert hit == 2, hit
    return rows


if __name__ == '__main__':
    rw('Classes', classes)
    print('D81: cdif:Identifier and cdif:DescriptorValueEntry are classes with Identity forbidden')
