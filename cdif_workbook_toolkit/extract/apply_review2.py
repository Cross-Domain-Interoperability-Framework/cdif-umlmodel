"""Corrections from the second independent review (9 Dec), workbook part. Runs after apply_d83.py.

They follow existing decisions; open design points are D84.
F05 (D21, D78 (5)): dcterms:conformsTo is common:Resource (an IRI), so the conformance conditions compare with an
    IRI token <...>, not a string (R-CORE-08, R-DD-01, R-DS-01; the generated rule<CODE>Conformance in build_profiles).
F48 (D26, D83 (7)): rule descriptions become messages, so they lose pipeline text and IG line numbers.
F52 (D75, D82 (3)): a selected class selects the Universe-required properties it needs: cdif:DescriptorValueEntry
    (Data Structure) value and isDefinedBy; cdi:DescriptorVariable (Data Description) name and hasValuesFrom.
F46: unions:ResourceOrURI is used by no property: dropped.
"""
import csv, os, re, sys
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


def add_ref(r, ref, note):
    r['Decision refs'] = ', '.join([x for x in r['Decision refs'].split(', ') if x and x != ref] + [ref])
    if note not in r.get('Resolution', ''):
        r['Resolution'] = (r.get('Resolution', '') + ' ' + note).strip()


IRI_VALUE = re.compile(r'(conformsTo has value )"(https?://[^"]+)"')


def rules(rows, cols):
    for r in rows:
        for k in ('If', 'Then'):
            new = IRI_VALUE.sub(r'\1<\2>', r[k])
            if new != r[k]:
                r[k] = new; add_ref(r, 'D84', 'Review 2 (F05): conformsTo is an IRI (common:Resource), so the value is an IRI token.')
        d = r['Description']
        d2 = re.sub(r'\s*\((?:[A-Za-z ]+IG l\.[\d\-, ]+)(?:; ([^)]*))?\)', lambda m: f' ({m.group(1)})' if m.group(1) else '', d)
        d2 = d2.replace(' The same rule for the other profiles is generated from the Profiles sheet (conformsTo).', '')
        if d2 != d:
            r['Description'] = d2.strip()
            add_ref(r, 'D84', 'Review 2 (F48): description without pipeline text, since it is the rule message (D83 (7)).')
    return rows


NEED = {('cdifDataStructure', 'cdif:DescriptorValueEntry'): [('cdif:value', '1', '1'), ('cdif:isDefinedBy', '1', '1')],
        ('cdifDataDescription', 'cdi:DescriptorVariable'): [('cdif:name', '1', '*'), ('cdif:hasValuesFrom', '1', '1')]}


def selection(rows, cols):
    have = {(r['Profile'], r['Class'], r['Property']) for r in rows}
    for (prof, cls), props in NEED.items():
        same = [i for i, r in enumerate(rows) if r['Profile'] == prof and r['Class'] == cls]
        idx = max(same) if same else max(i for i, r in enumerate(rows) if r['Profile'] == prof)
        for p, lo, hi in reversed(props):
            if (prof, cls, p) in have:
                continue
            r = {c: '' for c in cols}
            r.update({'Profile': prof, 'Class': cls, 'Property': p, 'Included': 'yes', 'Requirement': 'required', 'Min': lo, 'Max': hi,
                      'Status': 'decided', 'Notes': 'Review 2 (F52): required in the Universe; selected so that the closed entry point admits it.'})
            rows.insert(idx + 1, r)
    return rows


def unions(rows, cols):
    for r in rows:
        if r.get('Union') == 'unions:ResourceOrURI' and r.get('Status') != 'dropped':
            r['Status'] = 'dropped'
            r['Notes'] = (r.get('Notes', '') + ' Review 2 (F46): no property is typed by it.').strip()
    return rows


def classes(rows, cols):
    for r in rows:
        if r['Class'] == 'unions:ResourceOrURI' and r['Status'] != 'dropped':
            r['Status'] = 'dropped'; add_ref(r, 'D84', 'Review 2 (F46): no property is typed by it; dropped.')
    return rows


if __name__ == '__main__':
    rw('Rules', rules)
    rw('Profile selection', selection)
    rw('Unions', unions)
    rw('Classes', classes)
    print('Review 2 corrections applied')


# F14 (D25): the four SKOS documentation properties D25 lists, used on skos:Concept by the 1.1 Data Description and
# Data Structure schemas; Universe only (no profile selects them; the closed entry points admit them through
# skos:Concept's Universe properties).
NOTES = ['skos:scopeNote', 'skos:changeNote', 'skos:editorialNote', 'skos:historyNote']


def properties_notes(rows, cols):
    have = {(r['Class'], r['Property']) for r in rows}
    idx = max(i for i, r in enumerate(rows) if r['Class'] == 'skos:Concept')
    tpl = next(r for r in rows if r['Class'] == 'skos:Concept' and r['Property'] == 'skos:note')
    for p in reversed(NOTES):
        if ('skos:Concept', p) in have:
            continue
        r = {c: '' for c in cols}
        for k in ('Source', 'Value type', 'Embedding', 'Min', 'Max', 'JSON shape', 'Ordered', 'Range check'):
            r[k] = tpl[k]
        r.update({'Class': 'skos:Concept', 'Property': p, 'Source IG': 'cdifDataDescription, cdifDataStructure', 'Status': 'decided',
                  'Decision refs': 'D25, D84', 'Schema text (as found)': 'cdifDataDescription, cdifDataStructure: string | LanguageTaggedValue | array',
                  'Resolution': 'Review 2 (F14): D25 lists the property; added as LangStringOrString [0..*].'})
        rows.insert(idx + 1, r)
    return rows


def catalogue_notes(rows, cols):
    have = {r['Property'] for r in rows}
    idx = max(i for i, r in enumerate(rows) if r['Property'].startswith('skos:'))
    for p in reversed(NOTES):
        if p in have:
            continue
        r = {c: '' for c in cols}
        r.update({'Property': p, 'Widest type': 'unions:LangStringOrString', 'Min': '0', 'Max': '*', 'Status': 'decided',
                  'Notes': 'Review 2 (F14), D25.'})
        rows.insert(idx + 1, r)
    return rows


if __name__ == '__main__':
    rw('Properties', properties_notes)
    rw('Property catalogue', catalogue_notes)
    print('F14: four SKOS note properties added')
