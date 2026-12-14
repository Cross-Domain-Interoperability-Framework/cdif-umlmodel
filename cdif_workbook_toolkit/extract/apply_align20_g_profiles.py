"""D87 group G (align-2.0): profile versions, conformance URIs and rules. Run after apply_align20_f_skos.py.

Review rows: S8 (conformance URIs /2.0), R-DS-07 and C17 (long structure: violation, exactly one identifier component),
S41 and C20 (R-DISC-03 dropped).
"""
from align20 import Book

b = Book()
for p in b.s['Profiles']:
    old = p['conformsTo']
    p['Version'] = '2.0'
    p['conformsTo'] = old.rsplit('/', 1)[0] + '/2.0'
    p['Status'] = 'decided'
for rid in ('R-CORE-08', 'R-DD-01', 'R-DS-01'):
    r = b.rule(rid)
    for k in ('If', 'Then'):
        r[k] = r[k].replace('/1.1"', '/2.0"').replace('/1.1>', '/2.0>')
    b.note(r, 'S8 (review REJECT): conformance URI /2.0.')
r = b.rule('R-DS-07')
r['Then'] = ('cdif:hasDataStructureComponent has exactly 1 item where (@type contains cdi:IdentifierComponent) and ' + r['Then'])
r['Severity'] = 'violation'
r['Description'] = 'A long structure has exactly one identifier, one variable descriptor and one variable value component.'
b.note(r, 'R-DS-07, C17 (review REJECT of D68): a violation, with exactly one identifier component, as in 2.0.')
r = b.rule('R-DISC-03')
r['Status'] = 'dropped'
b.note(r, 'S41, C20 (review REJECT): an interval may mix an era bound and a numeric bound, as in 2.0.')

b.save()
print('D87 group G applied')
