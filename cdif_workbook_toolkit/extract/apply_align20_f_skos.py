"""D82 group F (align-2.0): SKOS concepts in Codelist and Concept Scheme, as the 2.0 schemas have them. Run after
apply_align20_e_manifest.py.

Review rows: S55 (skos:definition required on a concept), S56 (the SKOS properties of the guide: notes, labels, mapping
relations; language-tagged, single value or array).
"""
from align20 import Book

b = Book()
CL, CS = 'cdifCodelist', 'cdifConceptScheme'
why = 'S56 (review ACCEPT): SKOS property of a concept, as in 2.0.'
PROPS = [(p, 'common:Resource', 'reference') for p in ('skos:broadMatch', 'skos:closeMatch', 'skos:exactMatch', 'skos:narrowMatch',
                                                        'skos:relatedMatch')]
PROPS += [('skos:related', 'skos:Concept', 'either')]
PROPS += [(p, 'unions:LangStringOrString', 'n/a') for p in ('skos:changeNote', 'skos:editorialNote', 'skos:historyNote', 'skos:scopeNote',
                                                            'skos:example', 'skos:hiddenLabel')]
for p, vt, emb in PROPS:
    b.add_prop('skos:Concept', p, why, CS, vt, emb=emb, hi='*')
    for prof in (CL, CS):
        b.select(prof, 'skos:Concept', p, 'S56: optional, 0..* (2.0).', hi='*')
b.select(CL, 'skos:Concept', 'skos:definition', 'S55 (review ACCEPT): required on a concept in Codelist as in Concept Scheme (2.0).',
         req='required', lo='1', hi='*')

b.save()
print('D82 group F applied')
