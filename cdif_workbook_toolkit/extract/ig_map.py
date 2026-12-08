"""IG heading -> workbook class and IG key -> decided property name (shared by populate.py and the docs bootstrap)."""
import re
PROF = {'CDIFCoreImplementationGuide.md': 'cdifCore', 'CDIFDiscoveryImplementationGuide.md': 'cdifDiscovery',
        'CDIFDataDescriptionImplementationGuide.md': 'cdifDataDescription', 'CDIFCodelistImplementationGuide.md': 'cdifCodelist',
        'CDIFConceptSchemeImplementationGuide.md': 'cdifConceptScheme', 'CDIFManifestImplementationGuide.md': 'cdifManifest',
        'CDIFDataStructureImplementationGuide.md': 'cdifDataStructure'}
CORE, DISC, DD, CL, CS, MF = 'cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifCodelist', 'cdifConceptScheme', 'cdifManifest'
# ------------------------------------------------------------------ heading -> class
def klass(r):
    ig, h1, h2, ln = PROF.get(r['ig']), r['h1'], r['h2'], r['line']
    if ig == CORE:
        if h2 == '' and h1.startswith(('Required Properties', 'Optional Dataset')): return 'schema:Dataset'
        return {'Action': 'schema:Action', 'Data Download': 'schema:DataDownload', 'DataCatalog': 'schema:DataCatalog',
                'MonetaryGrant': 'schema:MonetaryGrant', 'Organization': 'schema:Organization', 'Person': 'schema:Person',
                'PropertyValueSpecification': 'schema:PropertyValueSpecification', 'Web API': 'schema:WebAPI',
                'ContactPoint': 'schema:ContactPoint', 'Contributor': 'cdif:Contributor', 'dcat:CatalogRecord': 'cdif:CatalogRecord',
                'Defined Term': 'schema:DefinedTerm', 'EntryPoint': 'cdif:LinkEntryPoint', 'Labeled Link': 'cdif:LabeledLink',
                'LinkRole': 'schema:LinkRole', 'PropertyValue-(identifier)': 'cdif:Identifier', 'spdx:Checksum': 'spdx:Checksum'}.get(h2)
    if ig == DISC:
        return {'dqv:QualityMeasurement': 'dqv:QualityMeasurement', 'GeoCoordinates': 'schema:GeoCoordinates', 'GeoShape': 'schema:GeoShape',
                'PropertyValueSpecification': 'schema:PropertyValueSpecification', 'sf:SimpleFeature': 'sf:SimpleFeature',
                'time:Proper Interval': 'time:ProperInterval', 'time:TimePosition': 'time:TimePosition', 'Defined Term': 'schema:DefinedTerm'}.get(h2)
    if ig == DD:
        if h1.startswith('Properties added to schema:DataDownload'): return 'schema:DataDownload'
        m = {'schema:Dataset': 'schema:Dataset', 'cdif:InstanceVariable': 'cdi:InstanceVariable', 'cdif:EnumerationDomain': 'cdif:EnumerationDomain',
             'cdif:ValueAndConceptDescription': 'cdi:ValueAndConceptDescription', 'cdi:Statistics': 'cdi:Statistics',
             'cdi:CategoryStatistics': 'cdi:CategoryStatistics', 'cdi:StatisticsCollection': 'cdi:StatisticsCollection',
             'cdif:PhysicalMapping': 'cdif:PhysicalMapping', 'cdif:TextMapping': 'cdif:TextMapping', 'cdif:LocatorMapping': 'cdif:LocatorMapping'}
        if h2.startswith('cdi:SentinelValueDomain'): return ['cdi:SentinelValueDomain', 'cdi:SubstantiveValueDomain']
        return m.get(h2)
    if ig in (CL, CS):
        if h2 == 'ConceptScheme': return 'skos:ConceptScheme'
        if h2 == 'Optional Properties': return 'skos:ConceptScheme' if r['h3'].startswith(('schema:', 'skos:definition', 'skos:altLabel', 'skos:note')) and \
            ln < (187 if ig == CL else 211) else 'skos:Concept'
        if h2 == 'Required Properties': return 'skos:Concept'
        return None
    if ig == MF:
        return {'schema:Dataset': 'schema:Dataset', 'MediaObject': 'schema:MediaObject', 'schema:QuantitativeValue': 'schema:QuantitativeValue',
                'spdx:Checksum': 'spdx:Checksum'}.get(h2)

# ------------------------------------------------------------------ property names (D05, D29, D41)
RENAME = {'time:startedBy': 'time:intervalStartedBy', 'time:finishedBy': 'time:intervalFinishedBy', 'dqv:ismeasurementOf': 'dqv:isMeasurementOf',
          'conformsTo': 'dcterms:conformsTo', 'cdi:Statistic': 'cdif:statistic', 'query-input': 'schema:queryInput'}
def pname(h3, cls):
    h = re.sub(r'\s+', '', h3).lstrip('/')
    if h in RENAME: return RENAME[h]
    if ':' not in h: h = 'schema:' + h
    pre, loc = h.split(':', 1)
    if pre in ('cdi', 'cdif') and loc[:1].islower():                      # D29 + D41
        return 'cdif:' + re.sub(r'_([A-Za-z])', lambda m: m.group(1).upper(), loc)
    return h

