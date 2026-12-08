"""D82 group F (align-2.0): SKOS concepts in Codelist and Concept Scheme, as the 2.0 schemas have them. Run after
apply_align20_e_manifest.py.

Review rows: S55 (skos:definition recommended on a Codelist concept), S56 (the SKOS properties of the guide: notes, labels, mapping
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
b.select(CL, 'skos:Concept', 'skos:definition', 'S55: recommended on a concept in Codelist (the 2.0 Codelist schema has it optional; '
         'maintainer, 8 Dec 2026: optional, with a SHACL message that definitions should be included).',
         req='recommended', lo='0', hi='*')

b.save()
print('D82 group F applied')
