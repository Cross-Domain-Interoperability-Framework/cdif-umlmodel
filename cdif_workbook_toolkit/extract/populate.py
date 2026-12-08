"""Population (1 Dec): IG field tables -> workbook_src CSVs, applying the decisions.
Data Structure rows already in the CSVs are kept; other profiles are added. Ambiguities become open rows."""
import csv, json, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'workbook_src')
sys.path.insert(0, os.path.join(HERE, '..'))
from wb_schema import SHEETS
from ig_map import PROF, CORE, DISC, DD, CL, CS, MF, klass, pname, RENAME
RAW = json.load(open(os.path.join(HERE, 'raw.json')))

def rd(sheet):
    f, cols = SHEETS[sheet]
    return list(csv.DictReader(open(os.path.join(SRC, f), encoding='utf-8')))
def wr(sheet, rows):
    f, cols = SHEETS[sheet]
    with open(os.path.join(SRC, f), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({c: r.get(c, '') for c in cols})
CLASSES, PROPS, CAT, UNIONS = rd('Classes'), rd('Properties'), rd('Property catalogue'), rd('Unions')
PS, NS = rd('Profile selection'), rd('Namespaces')
cls_ix = {c['Class']: c for c in CLASSES}
prop_ix = {(p['Class'], p['Property']): p for p in PROPS}
def add_ig(row, prof):
    ig = [x.strip() for x in row.get('Source IG', '').split(',') if x.strip()]
    if prof not in ig: ig.append(prof)
    row['Source IG'] = ', '.join(ig)

# ------------------------------------------------------------------ classes (decided names: D11, D40, D44, D05, D17, D33)
def C(name, kind='class', types=None, ident='optional', prof='', status='from IG', refs='', issue='', abstract='no', basis='', cotypes='', res=''):
    if name in cls_ix:
        add_ig(cls_ix[name], prof)
        if cls_ix[name]['Status'] == 'open' and status != 'open' and not cls_ix[name]['Issue / divergence']: cls_ix[name]['Status'] = status
        if cotypes: cls_ix[name]['Co-types'] = cotypes
        return
    r = {'Class': name, 'Kind': kind, 'Abstract': abstract, 'Type values': json.dumps(types if types else [name]) if kind == 'class' else '',
         'Type match': 'contains' if kind == 'class' else '', 'Identity': ident if kind == 'class' else '', 'Source IG': prof, 'Basis': basis,
         'Status': status, 'Decision refs': refs, 'Issue / divergence': issue, 'Co-types': cotypes, 'Resolution': res}
    CLASSES.append(r); cls_ix[name] = r
CTX = 'D40, D44'
for n in ['schema:Dataset', 'schema:Action', 'schema:DataDownload', 'schema:DataCatalog', 'schema:MonetaryGrant', 'schema:Organization',
          'schema:Person', 'schema:PropertyValueSpecification', 'schema:WebAPI', 'schema:ContactPoint', 'schema:DefinedTerm',
          'schema:LinkRole', 'spdx:Checksum']:
    C(n, prof=CORE)
cls_ix['schema:DataDownload']['Co-types'] = 'cdi:StructuredDataSet, cdi:TabularTextDataSet, schema:Collection'
C('cdif:Contributor', types=['schema:Role'], prof=CORE, status='decided', refs='D09, D40, D44', res='D09/D44: context class, serialized as schema:Role.')
C('cdif:CatalogRecord', types=['schema:Dataset'], ident='required', prof=CORE, status='open', refs=CTX,
  issue='Core IG: @type "Dataset" plus additionalType dcat:CatalogRecord; the IG examples and the Data Description IG use schema:CreativeWork. Which RDF type?')
C('cdif:LinkEntryPoint', types=['schema:EntryPoint'], prof=CORE, status='decided', refs='D33, D44', res='D33: the Core IG\'s EntryPoint is the link target.')
C('cdif:ActionEntryPoint', types=['schema:EntryPoint'], prof=CORE, status='decided', refs='D33, D44', res='D33: action target; properties from the JSON Schema (the IG gives only the link-target shape).')
add_ig(cls_ix['cdif:LabeledLink'], CORE); add_ig(cls_ix['cdif:Identifier'], CORE)
C('prov:Activity', prof=CORE, status='decided', refs='D21', res='D21: target class of prov:wasGeneratedBy.')
C('common:Resource', kind='datatype', prof=CORE, status='decided', refs='D21', res='D21: reserved class for open ranges (rdfs:Resource), always an @id reference.')
for n, alts in [('cdif:Agent', [('person', 'schema:Person', 'either'), ('organization', 'schema:Organization', 'either')]),
                ('cdif:Distribution', [('dataDownload', 'schema:DataDownload', 'embedded'), ('webAPI', 'schema:WebAPI', 'embedded')])]:
    C(n, kind='union', prof=CORE, status='decided', refs='D14, D17', res='D17: pseudo-union parent replaced by a union class.')
    for a, t, e in alts:
        UNIONS.append({'Union': n, 'Alternative': a, 'Alternative type': t, 'Embedding': e, 'Status': 'decided', 'Notes': 'D17'})
for n in ['schema:GeoCoordinates', 'schema:GeoShape', 'sf:SimpleFeature', 'time:ProperInterval', 'time:TimePosition', 'dqv:QualityMeasurement']:
    C(n, prof=DISC)
C('time:Instant', prof=DISC, status='decided', refs='D05', res='D05: OWL-Time requires an Instant between interval and TimePosition.')
C('schema:Place', prof=DISC, status='open', issue='Not in the Discovery IG field tables; properties from the JSON Schema.')
C('cdif:VariableMeasured', types=['schema:PropertyValue'], prof=DISC, status='open', refs=CTX,
  issue='Context class for PropertyValue at variableMeasured (Core IG table "Polymorphism of PropertyValue"); not in the Discovery IG field tables, properties from that table and the JSON Schema. Relation to cdi:InstanceVariable: D18 co-typing when composed with Data Description.')
for n in ['cdi:Statistics', 'cdi:CategoryStatistics', 'cdi:StatisticsCollection', 'cdi:ValueAndConceptDescription', 'cdi:Category', 'cdi:StructuredDataSet']:
    C(n, prof=DD, refs='D11')
for n in ['cdif:EnumerationDomain', 'cdif:PhysicalMapping', 'cdif:TextMapping', 'cdif:LocatorMapping']:
    C(n, prof=DD, refs='D11')
cls_ix['cdif:TextMapping']['Specializes'] = cls_ix['cdif:LocatorMapping']['Specializes'] = 'cdif:PhysicalMapping'
C('cdif:Key', prof=DD, status='open', refs='D02, D11', issue='D02 follow-up: is cdif:Key the same concept as cdif:PrimaryKey (Data Structure)? Members are InstanceVariables here.')
C('cdi:TabularTextDataSet', prof=DD, status='open', refs='D32', issue='D32 parked: which definition (DDI-CDI, Data Description schema, Manifest schema) the model follows; properties not entered until decided.')
C('schema:Collection', prof=MF, status='decided', refs='D18', res='D18: co-type marking a bundle distribution (Manifest).')
for n in ['cdi:InstanceVariable']: add_ig(cls_ix[n], DD); cls_ix[n]['Status'] = 'from IG'
C('skos:ConceptScheme', prof=CS); add_ig(cls_ix['skos:ConceptScheme'], CL); add_ig(cls_ix['skos:Concept'], CL); add_ig(cls_ix['skos:Concept'], CS)
if cls_ix['skos:Concept']['Status'] == 'open': cls_ix['skos:Concept']['Status'] = 'from IG'; cls_ix['skos:Concept']['Issue / divergence'] = ''
for n in ['schema:MediaObject', 'schema:QuantitativeValue']: C(n, prof=MF)
add_ig(cls_ix['spdx:Checksum'], MF)

# ------------------------------------------------------------------ value types
LINK = {'DataDownload': 'schema:DataDownload', 'WebAPI': 'schema:WebAPI', 'Web API': 'schema:WebAPI', 'EntryPoint': 'cdif:LinkEntryPoint',
        'PropertyValueSpecification': 'schema:PropertyValueSpecification', 'LinkRole': 'schema:LinkRole', 'DefinedTerm': 'schema:DefinedTerm',
        'Defined Term': 'schema:DefinedTerm', 'PropertyValue-(identifier)': 'cdif:Identifier', 'PropertyValue': 'cdif:Identifier',
        'LabeledLink': 'cdif:LabeledLink', 'Labeled Link': 'cdif:LabeledLink', 'MonetaryGrant': 'schema:MonetaryGrant',
        'Organization': 'schema:Organization', 'Person': 'schema:Person', 'ContactPoint': 'schema:ContactPoint', 'Contributor': 'cdif:Contributor',
        'spdx:Checksum': 'spdx:Checksum', 'DataCatalog': 'schema:DataCatalog', 'Action': 'schema:Action', 'Dataset/dcat:CatalogRecord': 'cdif:CatalogRecord',
        'time:TimePosition': 'time:TimePosition', 'CdifCodelistConcept': 'skos:Concept', 'CdifConcept': 'skos:Concept', 'cdifConcept': 'skos:Concept',
        'LanguageTaggedValue': 'common:LanguageTaggedValue'}
SHORT = lambda t: {'String': 'String', 'URI': 'URI', 'Decimal': 'Decimal', 'Boolean': 'Boolean', 'Integer': 'Integer',
                   'common:Resource': 'Resource'}.get(t, t.split(':', 1)[-1])
PRIM = {'String', 'URI', 'Decimal', 'Boolean', 'Integer', 'Date', 'DateTime'}
def union_for(alts, prof, ref):
    """alts: ordered list of value types -> existing or new union class name (D14)."""
    alts = list(dict.fromkeys(alts))
    if set(alts) == {'String', 'common:LanguageTaggedValue'}: return 'cdif:LangStringOrString'
    if set(alts) == {'schema:Person', 'schema:Organization'}: return 'cdif:Agent'
    if set(alts) == {'schema:DataDownload', 'schema:WebAPI'}: return 'cdif:Distribution'
    alts.sort(key=lambda t: (t in PRIM, t == 'common:Resource'))
    name = 'cdif:' + 'Or'.join(SHORT(a) for a in alts)
    if name not in cls_ix:
        C(name, kind='union', prof=prof, status='from IG', refs='D14, D20')
        for a in alts:
            emb = 'n/a' if a in PRIM else 'reference' if a == 'common:Resource' else ('either' if ref else 'embedded')
            UNIONS.append({'Union': name, 'Alternative': SHORT(a)[0].lower() + SHORT(a)[1:], 'Alternative type': a, 'Embedding': emb,
                           'Status': 'from IG', 'Notes': 'Name generated from the alternatives (D14/D20); review.'})
    else:
        add_ig(cls_ix[name], prof)
    return name
def vtype(content, prof):
    c = content
    names = [LINK.get(m, None) for m in re.findall(r'\[([^\]]+)\]\(#', c)]
    unknown = [m for m in re.findall(r'\[([^\]]+)\]\(#', c) if m not in LINK and m not in ('object reference', 'ISO 8601 format')]
    ref = 'object reference' in c.lower() or '@list' in c
    plain = re.sub(r'\[[^\]]+\]\([^)]+\)', ' ', c).lower()
    alts = [n for n in names if n]
    for word, t in [('person', 'schema:Person'), ('organization', 'schema:Organization')]:
        if re.search(rf'\b{word}\b', plain) and t not in alts: alts.append(t)
    if re.search(r'string\s*[.:]\s*(uri|url)', plain) or plain.strip() in ('uri', 'string. uri'): alts.append('URI')
    elif 'mime' in plain or 'iso 8601' in plain or 'typed string' in plain or re.search(r'\bstring\b', plain): alts.append('String')
    if re.search(r'\bnumber\b', plain): alts.append('Decimal')
    if 'boolean' in plain: alts.append('Boolean')
    if 'thing' == plain.strip(): ref = True
    cls_alts = [a for a in alts if a not in PRIM]
    if ref and not cls_alts: alts.append('common:Resource')
    alts = list(dict.fromkeys(alts))
    issue = f'Unrecognised content type(s): {", ".join(unknown)}. ' if unknown else ''
    if not alts: return '', '', ref, issue + 'Value type not stated in the IG. '
    if len(alts) == 1:
        t = alts[0]
        return t, ('n/a' if t in PRIM else 'reference' if t == 'common:Resource' else 'either' if ref else 'embedded'), ref, issue
    return union_for(alts, prof, ref), 'n/a', ref, issue
def card(text, content):
    t = (text or '').lower()
    cond = 'required if' in t
    mn = 1 if ('required' in t and not cond) else 0
    mx = '*' if ('repeatable' in t or 'array' in (content or '').lower() or 'list of' in (content or '').lower()) else 1
    return mn, mx, cond

# ------------------------------------------------------------------ overrides from decisions
O = {
 ('schema:Dataset', 'schema:subjectOf'): dict(vt='cdif:CatalogRecord', emb='embedded', mx=1),
 ('schema:Dataset', 'schema:creator'): dict(vt='cdif:Agent', emb='n/a'),
 ('schema:Dataset', 'prov:wasGeneratedBy'): dict(vt='prov:Activity', emb='embedded', refs='D21'),
 ('schema:Action', 'schema:object'): dict(vt='common:Resource', emb='reference', refs='D21'),
 ('schema:Action', 'schema:target'): dict(vt='cdif:ActionEntryPoint', emb='embedded', refs='D33', status='decided', res='D33: the action target is cdif:ActionEntryPoint (urlTemplate), not the link-target shape the IG names; IG correction.'),
 ('schema:Action', 'schema:queryInput'): dict(refs='D41', note_key='query-input'),
 ('schema:LinkRole', 'schema:target'): dict(vt='cdif:LinkEntryPoint', emb='embedded', refs='D33'),
 ('cdif:Contributor', 'schema:contributor'): dict(vt='cdif:Agent', emb='n/a', refs='D09'),
 ('cdif:CatalogRecord', 'schema:additionalType'): dict(vt='URI', emb='n/a', allowed='dcat:CatalogRecord', closed='no'),
 ('cdif:CatalogRecord', 'dcterms:conformsTo'): dict(mn=1),
 ('schema:DataDownload', 'schema:encodingFormat'): dict(pattern='MIME type'),
 ('cdif:LinkEntryPoint', 'schema:encodingFormat'): dict(pattern='MIME type', refs='D24, D33'),
 ('schema:Dataset', 'schema:dateModified'): dict(pattern='ISO 8601, at least year and month'),
 ('schema:Dataset', 'schema:datePublished'): dict(pattern='ISO 8601'),
 ('cdif:CatalogRecord', 'schema:sdDatePublished'): dict(pattern='ISO 8601'),
 ('time:ProperInterval', 'time:intervalStartedBy'): dict(vt='common:Resource', emb='reference', status='decided', refs='D05', res='D05: era bound as @id reference; IG name startedBy corrected.'),
 ('time:ProperInterval', 'time:intervalFinishedBy'): dict(vt='common:Resource', emb='reference', status='decided', refs='D05', res='D05: era bound as @id reference; IG name finishedBy corrected.'),
 ('time:ProperInterval', 'time:hasBeginning'): dict(vt='time:Instant', emb='embedded', status='decided', refs='D05', res='D05: range time:Instant (position via inTimePosition).'),
 ('time:ProperInterval', 'time:hasEnd'): dict(vt='time:Instant', emb='embedded', status='decided', refs='D05', res='D05: range time:Instant (position via inTimePosition).'),
 ('time:TimePosition', 'time:hasTRS'): dict(vt='common:Resource', emb='reference', default='http://www.opengis.net/def/crs/OGC/0/ChronometricGeologicTime', status='decided', refs='D05', res='D05: IRI reference with default.'),
 ('sf:SimpleFeature', 'geosparql:asWKT'): dict(vt='String', pattern='geosparql:wktLiteral'),
 ('skos:Concept', 'skos:inScheme'): dict(vt='skos:ConceptScheme', emb='reference', mx='*', refs='D21'),
 ('skos:Concept', 'skos:topConceptOf'): dict(vt='skos:ConceptScheme', emb='reference', mx='*', refs='D21'),
 ('skos:Concept', 'skos:broader'): dict(vt='skos:Concept', emb='reference', mx='*', refs='D21'),
 ('skos:Concept', 'skos:narrower'): dict(vt='skos:Concept', emb='either', mx='*'),
 ('skos:ConceptScheme', 'skos:hasTopConcept'): dict(vt='skos:Concept', emb='either', mx='*'),
 ('skos:ConceptScheme', 'schema:creator'): dict(vt='cdif:Agent', emb='n/a', mx='*'),
 ('schema:Dataset', 'schema:hasPart'): dict(vt='schema:CreativeWork', emb='either', mx='*', status='open',
     issue='Manifest: parts are typed for what they are (Dataset, CreativeWork, MediaObject); a union of these, or schema:CreativeWork with an explicit list? (D16: no implicit substitution).'),
}
for k in [('skos:ConceptScheme', p) for p in ('skos:prefLabel', 'skos:definition', 'skos:altLabel', 'skos:note')] + \
         [('skos:Concept', p) for p in ('skos:prefLabel', 'skos:definition', 'skos:altLabel', 'skos:note')]:
    O.setdefault(k, {}).update(vt='cdif:LangStringOrString', emb='n/a', refs='D25')
for k in [('skos:Concept', 'skos:altLabel'), ('skos:Concept', 'skos:note'), ('skos:ConceptScheme', 'skos:altLabel'), ('skos:ConceptScheme', 'skos:note')]:
    O[k]['mx'] = '*'

# ------------------------------------------------------------------ properties from the IGs
ps_rows = {}
def ps_add(prof, cls, prop, req, mn, mx, vt=''):
    key = (prof, cls, prop)
    if key in ps_rows: return
    ps_rows[key] = {'Profile': prof, 'Class': cls, 'Property': prop, 'Included': 'yes', 'Requirement': req, 'Min': mn if prop else '',
                    'Max': mx if prop else '', 'Value type': vt, 'Status': 'from IG'}
def P(cls, prop, prof, vt, emb, mn, mx, status, refs='', issue='', igtext='', res='', pattern='', allowed='', closed='', default='', source='from IG'):
    key = (cls, prop)
    ps_add(prof, cls, '', '', '', '')
    ps_add(prof, cls, prop, 'required' if mn and int(mn) >= 1 else 'optional', mn, mx, '')
    if key in prop_ix:
        p = prop_ix[key]; add_ig(p, prof)
        if p['Status'] in ('decided', 'dropped'): return
        if str(mn) < str(p['Min'] or '0'): p['Min'] = mn
        if mx == '*' or p['Max'] == '*': p['Max'] = '*'
        elif str(mx) > str(p['Max']): p['Max'] = mx
        p['JSON shape'] = 'array' if p['Max'] == '*' else 'scalar'
        if vt and not p['Value type']:
            p['Value type'], p['Embedding'] = vt, emb
        elif vt and p['Value type'] and vt != p['Value type']:
            p['Status'] = 'open'
            p['Issue / divergence'] = (p['Issue / divergence'] + ' ' if p['Issue / divergence'] else '') + f'{prof} IG: value type {vt} (here {p["Value type"]}). Decide the widest type (union) and narrow per profile.'
        p['IG text (as found)'] = (p['IG text (as found)'] + f' | {prof}: ' + igtext)[:900]
        return
    r = {'Class': cls, 'Property': prop, 'Source': 'defined-here', 'Source IG': prof, 'Value type': vt, 'Embedding': emb, 'Min': mn, 'Max': mx,
         'JSON shape': 'array' if mx == '*' else 'scalar', 'Ordered': 'no', 'Allowed values / vocabulary': allowed, 'Vocabulary closed': closed,
         'Pattern / format': pattern, 'Default value': default, 'Range check': 'n/a', 'Status': status, 'Decision refs': refs,
         'IG text (as found)': igtext[:900], 'Issue / divergence': issue.strip(), 'Resolution': res}
    PROPS.append(r); prop_ix[key] = r
seen_id = {}
for r in RAW:
    prof = PROF.get(r['ig'])
    if not prof or prof == 'cdifDataStructure': continue
    k = klass(r)
    if not k: continue
    h3 = r['h3']
    if h3.lower().startswith(('which ', 'propertyvalue (for', 'cdifconcept')) or h3 in ('@type', '/@type', '@value', '@language'): continue
    for cls in (k if isinstance(k, list) else [k]):
        if h3 == '@id':
            if 'required' in (r['card'] or '').lower() and cls in cls_ix: cls_ix[cls]['Identity'] = 'required'
            continue
        prop = pname(h3, cls)
        igtext = '; '.join(x for x in [f'Cardinality: {r["card"]}' if r['card'] else '', f'Content: {r["content"]}' if r['content'] else '',
                                        (r['desc'] or r['other'])[:400]] if x)
        if prof == DD or not r['card']:
            txt = (r['other'] or r['desc'] or '')
            mn = 1 if re.search(r'\(required\)|\brequired\b', txt.lower()) and 'not required' not in txt.lower() else 0
            mx = '*' if re.search(r'\barray\b|ordered list', txt.lower()) else 1
            m = re.search(r'type:\s*(array of )?(string|integer|boolean|number)', txt.lower())
            vt = {'string': 'String', 'integer': 'Integer', 'boolean': 'Boolean', 'number': 'Decimal'}.get(m.group(2)) if m else ''
            emb = 'n/a' if vt else ''
            issue = 'The IG gives no Cardinality/Content fields here; cardinality and type derived from the description text. Review against the JSON Schema. '
            if not vt: issue += 'Value type to be entered. '
            status, cond = 'open', False
        else:
            mn, mx, cond = card(r['card'], r['content'])
            vt, emb, ref, issue = vtype(r['content'], prof)
            status = 'open' if issue else 'from IG'
        o = O.get((cls, prop), {})
        vt, emb = o.get('vt', vt), o.get('emb', emb)
        mn, mx = o.get('mn', mn), o.get('mx', mx)
        if o.get('vt') and issue.startswith(('Value type not', 'Unrecognised')): issue, status = '', 'from IG'
        status = o.get('status', status); issue = o.get('issue', issue)
        if cond: issue = issue  # conditional requirement is carried by the Rules sheet (D22)
        P(cls, prop, prof, vt, emb, mn, mx, status, o.get('refs', ''), issue, igtext, o.get('res', ''), o.get('pattern', ''),
          o.get('allowed', ''), o.get('closed', ''), o.get('default', ''))
        if o.get('note_key'):
            KEYS = {prop: o['note_key']}

# ------------------------------------------------------------------ rows the IGs imply but do not tabulate
X = 'not in the IG field tables; '
for cls, prop, prof, vt, emb, mn, mx, st, refs, issue, res in [
    ('cdif:ActionEntryPoint', 'schema:urlTemplate', CORE, 'String', 'n/a', 1, 1, 'decided', 'D33', '', 'D33.'),
    ('cdif:ActionEntryPoint', 'schema:httpMethod', CORE, 'String', 'n/a', 0, '*', 'decided', 'D33', '', 'D33.'),
    ('cdif:ActionEntryPoint', 'schema:contentType', CORE, 'String', 'n/a', 0, '*', 'decided', 'D33', '', 'D33.'),
    ('cdif:ActionEntryPoint', 'schema:description', CORE, 'String', 'n/a', 0, 1, 'decided', 'D33', '', 'D33.'),
    ('prov:Activity', 'prov:used', CORE, 'cdif:ResourceOrString', 'n/a', 0, '*', 'open', 'D21', 'Core IG: "prov:Activity/prov:used" only; shape from the JSON Schema (string, @id, or an object). Confirm.', ''),
    ('time:Instant', 'time:inTimePosition', DISC, 'time:TimePosition', 'embedded', 1, 1, 'decided', 'D05', '', 'D05.'),
    ('schema:Dataset', 'schema:measurementTechnique', DISC, 'cdif:ConceptOrTermOrString', 'n/a', 0, '*', 'open', '', 'Discovery: ' + X + 'from the JSON Schema.', ''),
    ('schema:Dataset', 'schema:variableMeasured', DISC, 'cdif:VariableMeasured', 'embedded', 0, '*', 'open', 'D18', 'Discovery: ' + X + 'from the JSON Schema. With Data Description composed: co-typed cdi:InstanceVariable (D18, R-DD-09).', ''),
    ('schema:Dataset', 'schema:spatialCoverage', DISC, 'schema:Place', 'embedded', 0, '*', 'open', '', 'Discovery: ' + X + 'from the JSON Schema.', ''),
    ('schema:Dataset', 'schema:temporalCoverage', DISC, 'time:ProperInterval', 'embedded', 0, '*', 'open', '', 'Discovery: ' + X + 'from the JSON Schema.', ''),
    ('schema:Dataset', 'dqv:hasQualityMeasurement', DISC, 'dqv:QualityMeasurement', 'embedded', 0, '*', 'open', '', 'Discovery: ' + X + 'from the JSON Schema.', ''),
    ('schema:Place', 'schema:name', DISC, 'String', 'n/a', 0, 1, 'open', '', X + 'from the JSON Schema.', ''),
    ('schema:Place', 'schema:identifier', DISC, 'cdif:IdentifierOrURI', 'n/a', 0, 1, 'open', '', X + 'from the JSON Schema.', ''),
    ('schema:Place', 'schema:alternateName', DISC, 'cdif:DefinedTermOrString', 'n/a', 0, '*', 'open', '', X + 'from the JSON Schema.', ''),
    ('schema:Place', 'schema:additionalType', DISC, 'cdif:DefinedTermOrString', 'n/a', 0, '*', 'open', '', X + 'from the JSON Schema.', ''),
    ('schema:Place', 'schema:geo', DISC, 'cdif:GeoCoordinatesOrGeoShape', 'n/a', 0, '*', 'open', '', X + 'from the JSON Schema.', ''),
    ('schema:Place', 'geosparql:hasGeometry', DISC, 'sf:SimpleFeature', 'embedded', 0, '*', 'open', '', X + 'from the JSON Schema.', ''),
    ('cdif:VariableMeasured', 'schema:name', DISC, 'String', 'n/a', 1, 1, 'open', 'D44', 'From the Core IG table "Polymorphism of PropertyValue" and the JSON Schema.', ''),
    ('cdif:VariableMeasured', 'schema:description', DISC, 'String', 'n/a', 0, 1, 'open', 'D44', 'From the Core IG table; default "missing" there.', ''),
    ('cdif:VariableMeasured', 'schema:alternateName', DISC, 'String', 'n/a', 0, '*', 'open', 'D44', 'From the Core IG table.', ''),
    ('cdif:VariableMeasured', 'schema:propertyID', DISC, 'cdif:ConceptOrTermOrString', 'n/a', 0, '*', 'open', 'D44', 'Core IG table: string | {@id} | DefinedTerm.', ''),
    ('cdif:VariableMeasured', 'schema:measurementTechnique', DISC, 'cdif:ConceptOrTermOrString', 'n/a', 0, 1, 'open', 'D44', 'From the JSON Schema.', ''),
    ('cdif:VariableMeasured', 'schema:unitText', DISC, 'String', 'n/a', 0, 1, 'open', 'D44', 'From the Core IG table.', ''),
    ('cdif:VariableMeasured', 'schema:unitCode', DISC, 'cdif:ConceptOrTermOrString', 'n/a', 0, 1, 'open', 'D44', 'From the JSON Schema.', ''),
    ('cdif:VariableMeasured', 'schema:minValue', DISC, 'Decimal', 'n/a', 0, 1, 'open', 'D44', 'From the JSON Schema.', ''),
    ('cdif:VariableMeasured', 'schema:maxValue', DISC, 'Decimal', 'n/a', 0, 1, 'open', 'D44', 'From the JSON Schema.', ''),
    ('cdif:VariableMeasured', 'schema:url', DISC, 'cdif:LabeledLinkOrURI', 'n/a', 0, 1, 'open', 'D44', 'Core IG table: string (uri) | LabeledLink.', ''),
    ('cdif:Key', 'cdif:isComposedOf', DD, 'cdi:InstanceVariable', 'reference', 1, '*', 'open', 'D02, D35', 'D02 follow-up: same form as PrimaryKey (ordered @list of references); the DD IG gives a cdi:value position per member.', ''),
    ('schema:DataDownload', 'schema:hasPart', MF, 'schema:MediaObject', 'embedded', 0, '*', 'from IG', 'D18, D22', '', 'Required when @type contains schema:Collection (R-MF-01).'),
    ]:
    P(cls, prop, prof, vt, emb, mn, mx, st, refs, issue, '', res)
for t, alts in [('cdif:GeoCoordinatesOrGeoShape', ['schema:GeoCoordinates', 'schema:GeoShape']), ('cdif:ResourceOrString', ['common:Resource', 'String']),
                ('cdif:LabeledLinkOrURI', ['cdif:LabeledLink', 'URI']), ('cdif:IdentifierOrURI', ['cdif:Identifier', 'URI']),
                ('cdif:DefinedTermOrString', ['schema:DefinedTerm', 'String'])]:
    if t not in cls_ix: union_for(alts, DISC, False)
# DD class-level fixes from decisions
for (c, p), o in {('schema:Dataset', 'schema:variableMeasured'): dict(vt='cdi:InstanceVariable'),
                  ('schema:Dataset', 'cdif:hasPrimaryKey'): dict(vt='cdif:Key', emb='either', mx=1),
                  ('schema:DataDownload', 'cdif:hasPhysicalMapping'): dict(vt=union_for(['cdif:PhysicalMapping', 'cdif:TextMapping', 'cdif:LocatorMapping'], DD, False), emb='n/a', mx='*'),
                  ('schema:Dataset', 'cdif:statistics'): dict(vt=union_for(['cdi:Statistics', 'cdi:CategoryStatistics', 'cdi:StatisticsCollection'], DD, True), emb='n/a', mx='*')}.items():
    if (c, p) in prop_ix:
        r = prop_ix[(c, p)]
        if (c, p) == ('schema:Dataset', 'schema:variableMeasured'):
            continue   # the Universe property keeps Discovery's context class; Data Description narrows (Profile selection)
        r['Value type'], r['Embedding'] = o['vt'], o.get('emb', 'embedded')
        if 'mx' in o: r['Max'] = o['mx']; r['JSON shape'] = 'array' if o['mx'] == '*' else 'scalar'
        r['Issue / divergence'] = r['Issue / divergence'].replace('Value type to be entered. ', '')
ps_rows[(DD, 'schema:Dataset', 'schema:variableMeasured')].update(**{'Value type': 'cdi:InstanceVariable', 'Min': 1, 'Requirement': 'required'})
if prop_ix[('schema:Dataset', 'schema:variableMeasured')]['Value type'] == 'cdif:VariableMeasured':
    vm = prop_ix[('schema:Dataset', 'schema:variableMeasured')]
    vm['Value type'] = union_for(['cdif:VariableMeasured', 'cdi:InstanceVariable'], DISC, False)
    vm['Issue / divergence'] = 'Universe: Discovery\'s PropertyValue shape or Data Description\'s InstanceVariable; each profile narrows to one; composed: both types (D18, R-DD-09). ' + vm['Issue / divergence']
# Codelist narrows prefLabel to plain strings (D25)
ps_rows[(CL, 'skos:Concept', 'skos:prefLabel')]['Value type'] = 'String'

# ------------------------------------------------------------------ value types the DD IG states only in prose (read from its text and the JSON Schema)
C('cdif:VariableRole', kind='enumeration', prof=DD, status='from IG', refs='D23')
C('cdi:CategoryRelationCode', kind='enumeration', prof=DD, status='from IG', refs='D23')
C('cdif:XsdDataType', kind='enumeration', prof=DD, status='decided', refs='D23', res='D23: one enumeration of the xsd type names, used by Data Description and Data Structure.')
C('cdi:Statistic', kind='datatype', prof=DD, status='open', refs='D11', issue='Statistic value object: properties not in the DD IG field tables (JSON Schema: value, type). Enter.')
ENUM_ROWS = [('cdif:VariableRole', l, '') for l in ['UnitIdentifier', 'Measure', 'Attribute', 'Dimension', 'Descriptor', 'ReferenceVariable']] + \
            [('cdi:CategoryRelationCode', l, '') for l in ['Continuous', 'Interval', 'Nominal', 'Ordinal', 'Ratio']] + \
            [('cdif:XsdDataType', x.split(':')[1], x) for x in ['xsd:anyURI', 'xsd:base64Binary', 'xsd:boolean', 'xsd:byte', 'xsd:date', 'xsd:dateTime', 'xsd:decimal', 'xsd:double', 'xsd:float', 'xsd:gDay', 'xsd:gMonth', 'xsd:gMonthDay', 'xsd:gYear', 'xsd:gYearMonth', 'xsd:hexBinary', 'xsd:int', 'xsd:integer', 'xsd:language', 'xsd:long', 'xsd:Name', 'xsd:NCName', 'xsd:NMTOKEN', 'xsd:negativeInteger', 'xsd:nonNegativeInteger', 'xsd:nonPositiveInteger', 'xsd:normalizedString', 'xsd:positiveInteger', 'xsd:short', 'xsd:string', 'xsd:time', 'xsd:token', 'xsd:unsignedByte', 'xsd:unsignedInt', 'xsd:unsignedLong', 'xsd:unsignedShort']]
ENUMS = [{'Enumeration': e, 'Literal': l, 'Value': v, 'Source IG': DD, 'Status': 'from IG'} for e, l, v in ENUM_ROWS]
FILL = {
 ('cdi:InstanceVariable', 'cdif:physicalDataType'): ('cdif:ConceptOrTermOrString', 'n/a'),
 ('cdi:InstanceVariable', 'cdif:role'): ('cdif:VariableRole', 'n/a'),
 ('cdi:InstanceVariable', 'cdif:source'): ('cdif:ResourceOrString', 'n/a'),
 ('cdi:InstanceVariable', 'cdif:isDescribedByStatisticsCollection'): ('cdi:StatisticsCollection', 'either'),
 ('cdi:InstanceVariable', 'cdif:describedUnitOfMeasure'): ('cdif:ConceptOrTerm', 'n/a'),
 ('cdi:InstanceVariable', 'cdif:qualifies'): ('cdi:InstanceVariable', 'reference'),
 ('cdi:InstanceVariable', 'cdif:takesSentinelValuesFrom'): ('cdi:SentinelValueDomain', 'either'),
 ('cdi:InstanceVariable', 'cdif:takesSubstantiveValuesFrom'): ('cdi:SubstantiveValueDomain', 'either'),
 ('cdi:SentinelValueDomain', 'cdif:takesValuesFrom'): ('cdif:EnumerationDomain', 'either'),
 ('cdi:SubstantiveValueDomain', 'cdif:takesValuesFrom'): ('cdif:EnumerationDomain', 'either'),
 ('cdi:SentinelValueDomain', 'cdif:recommendedDataType'): ('cdif:XsdDataType', 'n/a'),
 ('cdi:SubstantiveValueDomain', 'cdif:recommendedDataType'): ('cdif:XsdDataType', 'n/a'),
 ('cdi:SentinelValueDomain', 'cdif:isDescribedBy'): ('cdi:ValueAndConceptDescription', 'either'),
 ('cdi:SubstantiveValueDomain', 'cdif:isDescribedBy'): ('cdi:ValueAndConceptDescription', 'either'),
 ('cdif:EnumerationDomain', 'cdif:identifier'): ('cdif:Identifier', 'embedded'),
 ('cdif:EnumerationDomain', 'cdif:references'): ('skos:ConceptScheme', 'either'),
 ('cdi:ValueAndConceptDescription', 'cdif:classificationLevel'): ('cdi:CategoryRelationCode', 'n/a'),
 ('cdi:Statistics', 'cdif:typeOfStatistic'): ('skos:Concept', 'either'),
 ('cdi:Statistics', 'cdif:statistic'): ('cdi:Statistic', 'embedded'),
 ('cdi:Statistics', 'cdif:hasWeight'): ('cdi:InstanceVariable', 'reference'),
 ('cdi:Statistics', 'cdif:appliesTo'): ('cdi:InstanceVariable', 'reference'),
 ('cdi:Statistics', 'cdif:hasCategoryStatistics'): ('cdi:CategoryStatistics', 'embedded'),
 ('cdi:CategoryStatistics', 'cdif:for'): ('skos:Concept', 'either'),
 ('cdi:CategoryStatistics', 'cdif:typeOfStatistic'): ('skos:Concept', 'either'),
 ('cdi:CategoryStatistics', 'cdif:statistic'): ('cdi:Statistic', 'either'),
 ('cdi:CategoryStatistics', 'cdif:hasWeight'): ('cdi:InstanceVariable', 'reference'),
 ('cdi:StatisticsCollection', 'cdif:hasStatistics'): ('cdi:Statistics', 'either'),
 ('cdi:StatisticsCollection', 'cdif:hasWeight'): ('cdi:InstanceVariable', 'reference'),
 ('cdi:StatisticsCollection', 'cdif:indexedBy'): ('cdi:InstanceVariable', 'reference'),
 ('cdif:PhysicalMapping', 'cdif:physicalDataType'): ('cdif:ConceptOrTermOrString', 'n/a'),
 ('cdif:PhysicalMapping', 'cdif:formatsInstanceVariable'): ('cdi:InstanceVariable', 'reference'),
 ('cdif:TextMapping', 'cdif:displayLabel'): ('String', 'n/a'),
 ('schema:MediaObject', 'schema:size'): ('schema:QuantitativeValue', 'embedded'),
 ('schema:MediaObject', 'schema:about'): ('common:Resource', 'reference'),
 ('schema:MediaObject', 'spdx:checksum'): ('spdx:Checksum', 'embedded'),
}
for k, (vt, emb) in FILL.items():
    r = prop_ix.get(k)
    if r and not r['Value type']:
        r['Value type'], r['Embedding'] = vt, emb
        r['Issue / divergence'] = r['Issue / divergence'].replace('Value type to be entered. ', '') + 'Value type read from the description text (and the JSON Schema). '
        if r['Max'] in (1, '1') and k[1] in ('cdif:appliesTo', 'cdif:hasStatistics'): r['Max'] = '*'; r['JSON shape'] = 'array'
for k in [('cdi:Statistics', 'cdif:statistic')]:
    if k in prop_ix: prop_ix[k]['Ordered'] = 'yes'
# ------------------------------------------------------------------ catalogue, stubs, profile selection
cat_ix = {c['Property']: c for c in CAT}
for p in PROPS:
    if p['Status'] == 'dropped': continue
    c = cat_ix.get(p['Property'])
    if not c:
        c = {'Property': p['Property'], 'Widest type': p['Value type'], 'Min': 0, 'Max': p['Max'], 'Status': 'from IG'}
        CAT.append(c); cat_ix[p['Property']] = c
    else:
        if p['Max'] == '*' or c['Max'] == '*': c['Max'] = '*'
        if p['Value type'] and c['Widest type'] and p['Value type'] != c['Widest type'] and c['Status'] != 'decided':
            types = set(t.strip() for t in (c.get('Notes', '').split('Types: ')[-1].split(' | ') if 'Types: ' in c.get('Notes', '') else [c['Widest type']]))
            types.add(p['Value type'])
            c['Status'] = 'open'; c['Notes'] = 'Types differ across classes. Types: ' + ' | '.join(sorted(types))
c = cat_ix.get('schema:queryInput')
if c: c['Serialized key'] = 'query-input'
for p in PROPS:
    vt = p['Value type']
    if vt and vt not in cls_ix and vt not in PRIM and ':' in vt:
        C(vt, prof=p['Source IG'].split(',')[0], status='open', issue='Referenced as a value type but not described in any IG.')
for c in CLASSES:
    if c['Kind'] == 'union' and c['Class'] not in {u['Union'] for u in UNIONS}:
        c['Status'] = 'open'; c['Issue / divergence'] = 'Union without alternatives.'
ps_ix = {(r['Profile'], r['Class'], r['Property']): r for r in PS}
for k, r in ps_rows.items():
    if k not in ps_ix: PS.append(r); ps_ix[k] = r
for c in CLASSES:   # prefixes
    pass
prop_ix[('schema:Dataset', 'schema:variableMeasured')]['Embedding'] = 'n/a'
# D24: extensions beyond schema.org need a rationale; decided ones get theirs, the rest are open
from schemaorg_info import SchemaOrg
SO = SchemaOrg()
def ualts(t, seen=()):
    al = [u['Alternative type'] for u in UNIONS if u['Union'] == t]
    if not al: return [t]
    out = []
    for a in al: out += ualts(a, seen + (t,)) if a not in seen else [a]
    return out
def rtypes(c):
    r = cls_ix.get(c)
    try: return json.loads(r['Type values']) if r and r['Type values'] else [c]
    except Exception: return [c]
D24 = {'schema:roleName': 'DefinedTerm gives a vocabulary-backed role (D24).', 'schema:serviceType': 'DefinedTerm gives a vocabulary-backed service type (D24).',
       'schema:additionalType': 'DefinedTerm lets a term carry a label and its vocabulary (D24).', 'schema:conditionsOfAccess': 'LabeledLink gives a label and a URL for access conditions (D24).',
       'schema:distribution': 'WebAPI as a distribution of a dataset (D24).', 'schema:relatedLink': 'LinkRole adds the link relationship (D24).',
       'schema:sameAs': 'Identifiers that are not URLs (PropertyValue) and @id references (D24).', 'schema:target': 'LinkRole and Action targets as EntryPoint (D24, D33).',
       'schema:encodingFormat': 'CDIF uses encodingFormat for media types throughout (D24, D33).'}
for c in CAT:
    pr = c['Property']
    if not pr.startswith('schema:') or pr not in SO.props or c.get('Extension rationale'): continue
    al = []
    for a in (ualts(c['Widest type']) if c['Widest type'] else []):
        if a == 'common:Resource': continue
        al += rtypes(a) if a in cls_ix else [a]
    doms = []
    for p in PROPS:
        if p['Property'] == pr and p['Status'] != 'dropped': doms += rtypes(p['Class'])
    ext = list(dict.fromkeys(SO.range_ext(pr, al))) + list(dict.fromkeys(SO.domain_ext(pr, doms)))
    if not ext: continue
    if pr in D24:
        c['Extension rationale'] = D24[pr]
    else:
        c['Status'] = 'open'
        c['Notes'] = ((c.get('Notes') or '') + ' D24: extension beyond schema.org (' + ', '.join(ext) + '); rationale needed, or align with schema.org.').strip()
wr('Enumerations', ENUMS); wr('Classes', CLASSES); wr('Properties', PROPS); wr('Property catalogue', CAT); wr('Unions', UNIONS); wr('Profile selection', PS)
print(len(CLASSES), 'classes;', len(PROPS), 'properties;', len(CAT), 'catalogue;', len(UNIONS), 'union rows;', len(PS), 'selection rows')
