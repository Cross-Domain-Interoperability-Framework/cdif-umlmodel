"""One-time migration (1 Dec): the current workbook (built from Python literals) -> workbook_src/*.csv."""
import csv, re, openpyxl
from wb_schema import SHEETS
wb = openpyxl.load_workbook('CDIF_profile_workbook.xlsx', data_only=True)
ROOT = {'cdifCodelist': 'skos:ConceptScheme', 'cdifConceptScheme': 'skos:ConceptScheme'}
for sname, (fname, cols) in SHEETS.items():
    rows = []
    if sname in wb.sheetnames:
        ws = wb[sname]; h = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not r[0]: continue
            d = dict(zip(h, r))
            if sname == 'Properties':
                m = re.search(r'mapped by D29: \S*/RDF/([^\]\s]+)\]', d.get('Source definition') or '')
                d['Maps to'] = f'cdi:{m.group(1)}' if m else ''
            if sname == 'Profiles':
                d['Profile root'] = ROOT.get(d['ID'], 'schema:Dataset')
                if d['ID'] == 'cdifCodelist' and not d.get('conformsTo'):
                    d['conformsTo'] = 'https://w3id.org/cdif/codelist/1.1'
            rows.append(['' if d.get(c) is None else d.get(c) for c in cols])
    with open(f'workbook_src/{fname}', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    print(fname, len(rows))
