"""D93 (align-2.0, 16 Dec 2026, issue cdif-umlmodel#4): profiles stand alone, as in 2.0; composition belongs to the
composite profiles (sheet Composites, D92). Profiles: Depends on is removed (wb_schema.py no longer lists the column, so
saving drops it). cdifDataStructure names schema:Dataset as a root, which it selected only through its dependencies: it
gets a class row of its own (no properties, as 2.0's cdifDataStructure schema, whose root has none).
Run after apply_align20_n_part_types_check.py. Maintainer, 16 Dec 2026.
"""
import align20
from align20 import Book

align20.D = 'D93'
b = Book()
b.select('cdifDataStructure', 'schema:Dataset', '',
         'Profiles stand alone (D93): the root class is selected by the profile itself; maintainer, 16 Dec 2026.')
b.save()
print('D93 applied: Depends on removed; cdifDataStructure selects schema:Dataset')
