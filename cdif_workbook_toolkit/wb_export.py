"""Writes the input columns of an edited workbook back to CSV (A1). Computed columns are ignored.
Usage: python wb_export.py WORKBOOK.xlsx OUTDIR   (OUTDIR is normally workbook_src)"""
import csv, os, sys, openpyxl
from wb_schema import SHEETS

def cell(v):
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v)

def main(path, outdir):
    wb = openpyxl.load_workbook(path, data_only=False)
    os.makedirs(outdir, exist_ok=True)
    for sname, (fname, cols) in SHEETS.items():
        ws = wb[sname]
        hdr = [c.value for c in ws[1]]
        missing = [c for c in cols if c not in hdr]
        if missing: raise SystemExit(f'{sname}: columns missing in the workbook: {missing}')
        idx = [hdr.index(c) for c in cols]
        rows = []
        for r in ws.iter_rows(min_row=2, values_only=True):
            vals = [cell(r[i]) for i in idx]
            if not any(vals): continue
            if any(v.startswith('=') for v in vals):
                raise SystemExit(f'{sname}: a formula in an input column: {vals}')
            rows.append(vals)
        with open(os.path.join(outdir, fname), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(cols); w.writerows(rows)
        print(f'{fname}: {len(rows)} rows')

if __name__ == '__main__':
    main(*sys.argv[1:3])
