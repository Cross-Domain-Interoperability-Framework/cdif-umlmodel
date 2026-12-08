"""Helpers for the apply_align20_*.py scripts (decision D82: align the model with the CDIF 2.0 schemas, as classified
in align-2.0/report.md and confirmed in align-2.0/align_new_review.csv). Each script loads the sheets, edits rows and
writes them back; every edited row gets Status decided, D82 in Decision refs and a Resolution text citing the review
row (C#, S#, H#, R-*) or 'ALIGN-NEW (8 Dec)' for a 2.0 change confirmed by the maintainer."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SRC = os.path.join(ROOT, 'workbook_src')
sys.path.insert(0, ROOT)
from wb_schema import SHEETS  # noqa: E402

D = 'D82'


class Book:
    def __init__(self):
        self.s = {k: list(csv.DictReader(open(os.path.join(SRC, f), encoding='utf-8'))) for k, (f, _) in SHEETS.items()}

    def save(self):
        import io, time
        for k, (f, cols) in SHEETS.items():
            buf = io.StringIO(newline='')
            w = csv.DictWriter(buf, fieldnames=cols)
            w.writeheader()
            for r in self.s[k]:
                w.writerow({c: r.get(c, '') for c in cols})
            for attempt in range(20):        # Windows: a scanner may hold a file just written by the previous script
                try:
                    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
                        fh.write(buf.getvalue())
                    break
                except OSError:
                    if attempt == 19:
                        raise
                    time.sleep(0.5)

    # ---------------------------------------------------------------- generic
    @staticmethod
    def note(r, txt, col='Resolution'):
        if col == 'Resolution' and 'Decision refs' in r and D not in r.get('Decision refs', ''):
            r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + D
        txt = f'{D}: {txt}'
        if txt not in r.get(col, ''):
            r[col] = (r[col] + ' ' if r.get(col) else '') + txt

    def blank(self, sheet, **kv):
        return {c: '' for c in SHEETS[sheet][1]} | kv

    # ---------------------------------------------------------------- properties
    def prop(self, c, p, must=True):
        r = next((r for r in self.s['Properties'] if r['Class'] == c and r['Property'] == p and r['Status'] != 'dropped'), None)
        if r is None and must:
            raise KeyError(f'no property row {c} {p}')
        return r

    def set_prop(self, c, p, why, **ch):
        r = self.prop(c, p)
        for k, v in ch.items():
            r[k] = v
        r['Status'] = 'decided'
        self.note(r, why)
        return r

    def add_prop(self, c, p, why, ig, vt, emb='n/a', lo='0', hi='1', **kv):
        if self.prop(c, p, must=False):
            return self.set_prop(c, p, why, **{'Value type': vt, 'Embedding': emb, 'Min': lo, 'Max': hi}, **kv)
        shape = 'array' if hi not in ('0', '1') else 'scalar'
        r = self.blank('Properties', Class=c, Property=p, Source='defined-here', **{'Source IG': ig, 'Value type': vt}, Embedding=emb,
                       Min=lo, Max=hi, **{'JSON shape': shape}, Ordered='no', **{'Range check': 'n/a'}, Status='decided')
        r.update(kv)
        self.note(r, why)
        self.s['Properties'].append(r)
        if not any(x['Property'] == p and x['Status'] != 'dropped' for x in self.s['Property catalogue']):
            self.catalogue(p, why)
        return r

    def drop_prop(self, c, p, why):
        r = self.prop(c, p)
        r['Status'] = 'dropped'
        self.note(r, why)
        self.uncatalogue(p, why)
        for s in self.s['Profile selection']:
            if s['Class'] == c and s['Property'] == p and s['Status'] != 'dropped':
                s['Status'] = 'dropped'
                self.note(s, why, col='Notes')

    # ---------------------------------------------------------------- profile selection
    def sel(self, prof, c, p=''):
        return next((s for s in self.s['Profile selection'] if s['Profile'] == prof and s['Class'] == c and s['Property'] == p
                     and s['Status'] != 'dropped'), None)

    def select(self, prof, c, p, why, req='optional', lo='0', hi='1', vt='', included='yes'):
        if p and not self.sel(prof, c):
            self.select(prof, c, '', why)
        s = self.sel(prof, c, p)
        if s is None:
            s = self.blank('Profile selection', Profile=prof, Class=c, Property=p)
            self.s['Profile selection'].append(s)
        s.update({'Included': included, 'Requirement': req if p else '', 'Min': lo if p else '', 'Max': hi if p else '',
                  'Value type': vt, 'Status': 'decided'})
        self.note(s, why, col='Notes')
        return s

    def unselect(self, prof, c, p, why):
        s = self.sel(prof, c, p)
        if s is not None:
            s['Status'] = 'dropped'
            self.note(s, why, col='Notes')

    # ---------------------------------------------------------------- property catalogue
    def catalogue(self, p, why, key=''):
        """Add (or revive) the catalogue entry of p; catalogue_widest.py fills Widest type, Min and Max."""
        r = next((r for r in self.s['Property catalogue'] if r['Property'] == p), None)
        if r is None:
            r = self.blank('Property catalogue', Property=p, **{'Serialized key': key})
            self.s['Property catalogue'].append(r)
        r['Status'] = 'decided'
        self.note(r, why, col='Notes')

    def uncatalogue(self, p, why):
        r = next((r for r in self.s['Property catalogue'] if r['Property'] == p), None)
        if r is not None and not any(x['Property'] == p and x['Status'] != 'dropped' for x in self.s['Properties']):
            r['Status'] = 'dropped'
            self.note(r, why, col='Notes')

    # ---------------------------------------------------------------- classes, unions, rules
    def cls(self, c, must=True):
        r = next((r for r in self.s['Classes'] if r['Class'] == c), None)
        if r is None and must:
            raise KeyError(c)
        return r

    def add_class(self, c, why, **kv):
        r = self.cls(c, must=False)
        if r is None:
            r = self.blank('Classes', Class=c, Kind='class', Abstract='no', Status='decided')
            self.s['Classes'].append(r)
        r.update(kv)
        r['Status'] = 'decided'
        self.note(r, why)
        return r

    def union(self, name, ig, alts, why):
        """Create (or reset) a union with alternatives [(name, type, embedding)]."""
        self.add_class(name, why, Kind='union', Abstract='no', **{'Source IG': ig})
        self.s['Unions'] = [u for u in self.s['Unions'] if u['Union'] != name]
        for a, t, e in alts:
            self.s['Unions'].append(self.blank('Unions', Union=name, Alternative=a, **{'Alternative type': t}, Embedding=e,
                                               Status='decided', Notes=D))

    def rule(self, rid, must=True):
        r = next((r for r in self.s['Rules'] if r['ID'] == rid), None)
        if r is None and must:
            raise KeyError(rid)
        return r

    def add_rule(self, rid, why, **kv):
        r = self.rule(rid, must=False)
        if r is None:
            r = self.blank('Rules', ID=rid)
            self.s['Rules'].append(r)
        r.update(kv)
        r['Status'] = 'decided'
        self.note(r, why)
        return r
