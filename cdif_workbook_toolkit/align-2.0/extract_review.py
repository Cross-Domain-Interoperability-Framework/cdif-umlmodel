"""Extract the rows of the toolkit-vs-2.0 review workbook (docs/CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx)
into align-2.0/review_rows.csv: one row per reviewed item with a stable ID, the reviewer's response and proposed
action, and a normalized verdict.

IDs: the workbook's own C1..C22 and S1..S56; the rows that agree with 2.0 (sheet 1) A1..A20; section 3 rows
H1..H4 (in sheet order); SHACL-only rows (5i) the rule ID that starts the row (R-CORE-04, R-DS-07, D40, ...). Verdicts: ACCEPT, ACCEPT-PART ("in part",
"modify", "differently"), REJECT, DISCUSS, DONE (DONE, FIXED, "Fixed already"), OPEN ("???" or empty).

Usage (from cdif_workbook_toolkit/):  python align-2.0/extract_review.py [XLSX]
"""
import csv, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, '..', '..', 'docs', 'CDIF_toolkit_mBB_decisions_2026-12-07SMRreview.xlsx')
COLUMNS = ['ID', 'Sheet', 'Topic', 'Toolkit', 'mBB 2.0', 'Response', 'Proposed action', 'Verdict']


def verdict(action: str) -> str:
    a = (action or '').strip().upper()
    if not a or a.startswith('???'):
        return 'OPEN'
    if a.startswith(('DONE', 'FIXED')) or 'FIXED ALREADY' in a:
        return 'DONE'
    if a.startswith('ACCEPT'):
        return 'ACCEPT-PART' if re.search(r'IN PART|MODIFY|DIFFERENTLY|IN PRINCIPLE', a) else 'ACCEPT'
    if a.startswith('REJECT'):
        return 'REJECT'
    if a.startswith('DISCUSS'):
        return 'DISCUSS'
    return 'OPEN'


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out, h = [], 0
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        hdr = [str(c).strip() if c is not None else '' for c in rows[0]]
        if 'Proposed action' not in hdr or ws.title.startswith('0 '):
            continue
        n = 0
        for r in rows[1:]:
            v = {k: (str(c).strip() if c is not None else '') for k, c in zip(hdr, r)}
            if not any(v.values()):
                continue
            n += 1
            if v.get('#'):
                rid = v['#']
            elif ws.title.startswith('1 '):
                rid = f'A{n}'
            elif ws.title.startswith('3 '):
                h += 1
                rid = f'H{h}'
            else:
                rid = re.match(r'(R-[A-Z]+-\d+[a-z]?|D\d+)', v.get('Toolkit rule', '')).group(1)
            topic = v.get('Topic') or v.get('Toolkit change') or v.get('Toolkit rule', '')
            toolkit = v.get('Toolkit') or v.get('Change from the 1.1 SHACL') or v.get('Breaking for 1.1 records?', '')
            out.append({'ID': rid, 'Sheet': ws.title, 'Topic': topic, 'Toolkit': toolkit, 'mBB 2.0': v.get('mBB 2.0', ''),
                        'Response': v.get('Response', ''), 'Proposed action': v.get('Proposed action', ''),
                        'Verdict': verdict(v.get('Proposed action', ''))})
    with open(os.path.join(HERE, 'review_rows.csv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(len(out), 'rows;', dict(Counter(r['Verdict'] for r in out)))


if __name__ == '__main__':
    main()
