"""D83 (9 Dec), workbook part. Runs after apply_d81.py.

(6) Numeric bounds where a source supports them: the number of decimal positions, the minimum and maximum string
length (DD IG: "number of decimal positions", "minimum/maximum number of characters") and the column width of a
fixed-width text file are at least 0; Range rules follow from Properties: Min value (D66).
(2) Comparing two properties where a source states it: schema:minValue at most schema:maxValue on
cdif:VariableMeasured (schema.org: the lower and the upper value of the characteristic), and cdif:minimumLength at
most cdif:maximumLength on cdif:PhysicalMapping (the minimum and maximum number of characters).
Not added: an order of time:hasBeginning and time:hasEnd positions (with the default reference system, millions of
years before present, the beginning has the larger number); dateModified after datePublished (no source states it).
(5) No rule: no implementation guide names an IRI code list (licences, units) for a property.
"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from wb_schema import SHEETS
SRC = os.environ.get('CDIF_WB_SRC', os.path.join(ROOT, 'workbook_src'))


def rw(sheet, fn):
    f, cols = SHEETS[sheet]; p = os.path.join(SRC, f)
    rows = list(csv.DictReader(open(p, encoding='utf-8', newline='')))
    rows = fn(rows, cols)
    with open(p, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)


def add_ref(r, note):
    r['Decision refs'] = ', '.join([x for x in r['Decision refs'].split(', ') if x and x != 'D83'] + ['D83'])
    if note not in r['Resolution']:
        r['Resolution'] = (r['Resolution'] + ' ' + note).strip()


BOUNDS = {('cdif:PhysicalMapping', 'cdif:decimalPositions'): 'a number of decimal positions',
          ('cdif:PhysicalMapping', 'cdif:minimumLength'): 'a number of characters',
          ('cdif:PhysicalMapping', 'cdif:maximumLength'): 'a number of characters',
          ('cdif:TextMapping', 'cdif:length'): 'a column width in characters'}


def properties(rows, cols):
    hit = 0
    for r in rows:
        what = BOUNDS.get((r['Class'], r['Property']))
        if what:
            assert r['Value type'] == 'Integer' and r['Min value'] in ('', '0'), (r['Class'], r['Property'])
            r['Min value'] = '0'
            add_ref(r, f'D83 (6): Min value 0, since the value is {what} (DD IG).')
            hit += 1
    assert hit == len(BOUNDS), hit
    return rows


NEW_RULES = [
    {'ID': 'R-DISC-12', 'Profile': 'cdifDiscovery', 'Applies to': 'cdif:VariableMeasured', 'Kind': 'consistency',
     'Then': 'schema:minValue at most schema:maxValue', 'Severity': 'violation', 'Status': 'decided', 'Decision refs': 'D83',
     'Description': 'The minimum value of a measured variable is not greater than its maximum value (schema.org: minValue '
                    'and maxValue are the lower and the upper value of the characteristic).',
     'Resolution': 'D83 (2): new rule; the grammar predicate at most compares two properties (SHACL sh:lessThanOrEquals).'},
    {'ID': 'R-DD-12', 'Profile': 'cdifDataDescription', 'Applies to': 'cdif:PhysicalMapping', 'Kind': 'consistency',
     'Then': 'cdif:minimumLength at most cdif:maximumLength', 'Severity': 'violation', 'Status': 'decided', 'Decision refs': 'D83',
     'Description': 'The minimum length of a string value is not greater than its maximum length (DD IG: the minimum and '
                    'maximum number of characters in a string value).',
     'Resolution': 'D83 (2): new rule; the grammar predicate at most compares two properties (SHACL sh:lessThanOrEquals).'},
]


def rules(rows, cols):
    ids = {r['ID'] for r in rows}
    for n in NEW_RULES:
        if n['ID'] in ids:
            continue
        r = {c: '' for c in cols}; r.update(n)
        last = max(i for i, x in enumerate(rows) if x['Profile'] == n['Profile'])
        rows.insert(last + 1, r)
    return rows


if __name__ == '__main__':
    rw('Properties', properties)
    rw('Rules', rules)
    print('D83: 4 numeric bounds, 2 comparison rules')
