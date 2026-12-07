"""GeoSPARQL geometry (D50, 2 Dec). Run after apply_cotypes_patterns.py.
(1) geosparql:asWKT : geosparql:wktLiteral, written as a JSON-LD value object (D46 amendment).
(2) geosparql:crs dropped: not a GeoSPARQL term; the CRS is the optional IRI at the start of the wktLiteral (default CRS84).
(3) T1: the invented class sf:SimpleFeature is replaced by the sf hierarchy: abstract sf:Geometry owning asWKT, seven concrete
    sf classes specializing it directly, and the union cdif:SimpleFeatureGeometry as the range of geosparql:hasGeometry."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..'))
from wb_schema import SHEETS
def rd(s): return list(csv.DictReader(open(os.path.join(SRC, SHEETS[s][0]), encoding='utf-8')))
def wr(s, rows):
    f, cols = SHEETS[s]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, '') for c in cols}) for r in rows]
def ref(r, d):
    if d not in r.get('Decision refs', ''): r['Decision refs'] = (r['Decision refs'] + ', ' if r.get('Decision refs') else '') + d
P, K, C, U, PS = rd('Properties'), rd('Property catalogue'), rd('Classes'), rd('Unions'), rd('Profile selection')
GEOM, UNION = 'sf:Geometry', 'cdif:SimpleFeatureGeometry'
CONCRETE = [('sf:Point', 'point', 'POINT'), ('sf:LineString', 'lineString', 'LINESTRING'), ('sf:Polygon', 'polygon', 'POLYGON'),
            ('sf:MultiPoint', 'multiPoint', 'MULTIPOINT'), ('sf:MultiLineString', 'multiLineString', 'MULTILINESTRING'),
            ('sf:MultiPolygon', 'multiPolygon', 'MULTIPOLYGON'), ('sf:GeometryCollection', 'geometryCollection', 'GEOMETRYCOLLECTION')]
D50 = 'D50'
# ---- classes
for c in C:
    if c['Class'] == 'sf:SimpleFeature':
        c['Status'] = 'dropped'; ref(c, D50)
        c['Issue / divergence'] = ('The sf vocabulary (http://www.opengis.net/ont/sf#) has no class SimpleFeature: its 17 classes (GeoSPARQL 1.1 '
            'adds Envelope) descend from sf:Geometry, a subclass of geo:Geometry. IG and JSON Schema require @type to be an sf geometry type '
            '(Ocean InfoHub example: sf:Point).')
        c['Resolution'] = f'D50 (T1): replaced by abstract {GEOM} and its concrete subclasses; geosparql:hasGeometry ranges over {UNION}.'
if not any(c['Class'] == GEOM for c in C):
    C.append({'Class': GEOM, 'Kind': 'class', 'Abstract': 'yes', 'Source IG': 'cdifDiscovery', 'Status': 'decided', 'Decision refs': 'D17, D50',
              'Identity': 'optional',
              'Resolution': 'D50: root of the sf hierarchy (sf:Geometry rdfs:subClassOf geo:Geometry, the domain of geosparql:asWKT); abstract, '
                            'so never an @type (D16); owns asWKT for its subclasses (D17: source hierarchy, shared features).'})
    for cls, alt, kw in CONCRETE:
        C.append({'Class': cls, 'Kind': 'class', 'Abstract': 'no', 'Specializes': GEOM, 'Type values': f'["{cls}"]', 'Type match': 'contains',
                  'Identity': 'optional', 'Source IG': 'cdifDiscovery', 'Status': 'decided', 'Decision refs': 'D17, D50',
                  'Resolution': f'D50: concrete sf geometry type (WKT keyword {kw}); specializes sf:Geometry directly '
                                '(the intermediate sf classes Curve, Surface, MultiCurve, MultiSurface have no features of their own).'})
    C.append({'Class': UNION, 'Kind': 'union', 'Abstract': 'no', 'Source IG': 'cdifDiscovery', 'Status': 'decided', 'Decision refs': 'D14, D50',
              'Resolution': 'D50: the sf geometry types allowed as the value of geosparql:hasGeometry.'})
    for cls, alt, kw in CONCRETE:
        U.append({'Union': UNION, 'Alternative': alt, 'Alternative type': cls, 'Embedding': 'embedded', 'Status': 'decided',
                  'Notes': f'D50: WKT keyword {kw}.'})
# ---- properties
for r in P:
    k = (r['Class'], r['Property'])
    if k == ('sf:SimpleFeature', 'geosparql:asWKT'):
        r['Class'] = GEOM; r['Value type'] = 'geosparql:wktLiteral'; r['Pattern / format'] = ''; ref(r, 'D46'); ref(r, D50)
        r['Status'] = 'decided'; r['Issue / divergence'] = 'IG content "typed string"; JSON Schema: value object with @type geosparql:wktLiteral.'
        r['Resolution'] = ('D50 / D46 amendment: PrimitiveType wktLiteral in package geosparql, written as a JSON-LD value object '
                           '{"@type": "geosparql:wktLiteral", "@value": "POINT(-76 -18)"}; SHACL sh:datatype geosparql:wktLiteral. '
                           'The CRS is the optional absolute IRI before the WKT, separated by a space '
                           '("<http://www.opengis.net/def/crs/EPSG/0/4326> POINT(…)"); without it the CRS is CRS84 '
                           '(http://www.opengis.net/def/crs/OGC/1.3/CRS84). Moved from the dropped class sf:SimpleFeature to sf:Geometry. '
                           'IG prose: the geosparql:crs text moves here.')
    if k == ('sf:SimpleFeature', 'geosparql:crs'):
        r['Status'] = 'dropped'; ref(r, D50)
        r['Issue / divergence'] = ('GeoSPARQL 1.1 defines no CRS property (36 object and 18 datatype properties, none for a CRS). The term comes '
                                   'from the Ocean InfoHub pattern ("geosparql:crs": {"@id": "…/CRS84"}), cited by the Discovery JSON Schema.')
        r['Resolution'] = ('D50 (A): dropped; the CRS is stated in the wktLiteral (default CRS84). Records that still carry geosparql:crs stay '
                           'valid where extra properties are allowed, but the term is not modelled. IG correction: remove the field.')
    if k == ('schema:Place', 'geosparql:hasGeometry'):
        r['Value type'] = UNION; r['Embedding'] = 'n/a'; ref(r, D50)
        r['Resolution'] = (r['Resolution'] + ' ' if r['Resolution'] else '') + f'D50: range {UNION} (sf geometry types), replacing sf:SimpleFeature.'
for c in K:
    if c['Property'] == 'geosparql:asWKT': c['Widest type'] = 'geosparql:wktLiteral'
    if c['Property'] == 'geosparql:hasGeometry': c['Widest type'] = UNION
    if c['Property'] == 'geosparql:crs':
        c['Status'] = 'dropped'; c['Notes'] = 'D50: not a GeoSPARQL term; dropped (CRS in the wktLiteral).'
# ---- profile selection (Discovery)
out = []
for s in PS:
    if s['Class'] == 'sf:SimpleFeature':
        if s['Property'] == 'geosparql:crs':
            s['Included'] = 'no'; s['Status'] = 'dropped'; s['Notes'] = 'D50: dropped.'
            out.append(s); continue
        s['Class'] = GEOM
    out.append(s)
    if s['Profile'] == 'cdifDiscovery' and s['Class'] == GEOM and not s['Property']:
        for cls, _, _ in CONCRETE:
            out.append({'Profile': 'cdifDiscovery', 'Class': cls, 'Property': '', 'Included': 'yes', 'Status': 'decided', 'Notes': 'D50'})
PS = out
# ---- rules: WKT keyword matches the sf @type (SHACL warning)
R = rd('Rules')
for i, (cls, alt, kw) in enumerate(CONCRETE, 5):
    rid = f'R-DISC-{i:02d}'
    if any(r['ID'] == rid for r in R): continue
    rx = '^(<[^>]+>\\s+)?' + kw + '(\\s*(Z|M|ZM))?\\s*(\\(|EMPTY)'
    R.append({'ID': rid, 'Profile': 'cdifDiscovery', 'Applies to': cls, 'Kind': 'consistency',
              'Then': f'every value of geosparql:asWKT matches pattern "{rx}"', 'Severity': 'warning', 'Status': 'decided',
              'Decision refs': 'D22, D50',
              'Description': f'The WKT of a {cls} starts with the keyword {kw} (after an optional CRS IRI; Z, M or ZM and EMPTY allowed).',
              'Resolution': 'D50 (2 Dec): SHACL warning. WKT keywords are case-insensitive in Simple Features; the pattern accepts the '
                            'upper-case form used in practice, so a lower-case keyword gives a warning, not a violation.'})
wr('Rules', R)
wr('Properties', P); wr('Property catalogue', K); wr('Classes', C); wr('Unions', U); wr('Profile selection', PS)
print('geo applied')
