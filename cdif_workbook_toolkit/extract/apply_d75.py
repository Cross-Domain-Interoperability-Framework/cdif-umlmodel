"""D75 (6 Dec), workbook part. Runs after apply_d72.py.

Profile packages hold only their own rows; membership goes into SelectionInformation; exclusion is a rule, not a
[0..0] redefinition. The one Included = no row in use (D69 (5): Data Structure, cdi:DescriptorVariable,
cdif:takesSubstantiveValuesFrom) is dropped and becomes rule R-DS-12.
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


def sel(rows):
    hit = 0
    for r in rows:
        if r['Profile'] == 'cdifDataStructure' and r['Class'] == 'cdi:DescriptorVariable' and r['Property'] == 'cdif:takesSubstantiveValuesFrom':
            r['Status'] = 'dropped'; r['Notes'] = 'D75 (4): exclusion is rule R-DS-12, not a [0..0] redefinition (D69 (5) amended).'; hit += 1
    assert hit == 1, hit
    return rows


def rules(rows):
    if any(r['ID'] == 'R-DS-12' for r in rows):
        return rows
    rows.append({'ID': 'R-DS-12', 'Profile': 'cdifDataStructure', 'Applies to': 'cdi:DescriptorVariable', 'Kind': 'consistency', 'If': '',
                 'Then': 'cdif:takesSubstantiveValuesFrom requirement forbidden', 'Properties (group kinds)': '', 'Severity': 'violation',
                 'Status': 'decided', 'Decision refs': 'D69, D75',
                 'Description': 'In Data Structure a descriptor variable takes its values through cdif:hasValuesFrom; the inherited cdif:takesSubstantiveValuesFrom is not used.',
                 'Schema text (as found)': '', 'Issue / divergence': '', 'Resolution': 'D69 (5), D75 (4).'})
    return rows


rw('Profile selection', sel)
rw('Rules', rules)
print('D75 applied: selection row dropped, R-DS-12 added')
