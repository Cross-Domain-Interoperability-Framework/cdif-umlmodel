"""Write decisions/decisions.csv from an xlsx export of the Decision Sheet (sheet 'Decisions', columns A-I).

Usage: python3 decisions/decisions_to_csv.py [decisions/CDIF_UML_Model_Decision_Sheet.xlsx]
The CSV is the diffable copy for git; the live Decision Sheet stays the master until the generator is finished.
"""
import csv, os, sys
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'CDIF_UML_Model_Decision_Sheet.xlsx')
ws = load_workbook(src, data_only=True, read_only=True)['Decisions']
rows = [[('' if v is None else str(v)) for v in r[:9]] for r in ws.iter_rows(values_only=True)]
rows = [r for r in rows if any(r)]
with open(os.path.join(HERE, 'decisions.csv'), 'w', encoding='utf-8', newline='') as fh:
    csv.writer(fh).writerows(rows)
print(f'{len(rows) - 1} decisions written to decisions/decisions.csv')
