import re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.comments import Comment

F = 'Arial'
HDR_FILL = PatternFill('solid', fgColor='1F3864')
CALC_FILL = PatternFill('solid', fgColor='E7E6E6')
HDR_CALC_FILL = PatternFill('solid', fgColor='595959')
thin = Side(style='thin', color='BFBFBF')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()
wb.remove(wb.active)

PRIMS = ['String', 'URI', 'Date', 'DateTime', 'Boolean', 'Integer', 'Decimal']
LISTS = {
    'Kind': ['class', 'datatype', 'union', 'enumeration'],
    'YesNo': ['yes', 'no'],
    'TypeMatch': ['contains', 'exact'],
    'Identity': ['optional', 'required', 'forbidden'],
    'Embedding': ['embedded', 'reference', 'either', 'n/a'],
    'JSONShape': ['scalar', 'array', 'scalar-or-array'],
    'Requirement': ['required', 'recommended', 'optional', 'conditional'],
    'RangeCheck': ['in-range', 'extends-range', 'n/a'],
    'Source': ['defined-here', 'refined'],
    'RuleKind': ['conditional', 'at-least-one-of', 'exactly-one-of', 'mutually-exclusive', 'restrict-values', 'consistency'],
    'EnforcedIn': ['schema, shacl', 'shacl', 'schema'],
    'Severity': ['violation', 'warning'],
    'Status': ['from IG', 'agreed', 'decided', 'dropped', 'open'],
    'Primitive': PRIMS,
}
LCOL = {}

def sheet(name, cols, rows, max_row, calc=(), widths=None, notes=None):
    ws = wb.create_sheet(name)
    for c, h in enumerate(cols, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(name=F, bold=True, color='FFFFFF', size=10)
        cell.fill = HDR_CALC_FILL if h in calc else HDR_FILL
        cell.alignment = Alignment(wrap_text=True, vertical='center')
        cell.border = BORDER
        if notes and h in notes:
            cell.comment = Comment(notes[h], 'CDIF')
    for r, row in enumerate(rows, 2):
        for c, v in enumerate(row, 1):
            if v is not None and v != '':
                ws.cell(row=r, column=c, value=v)
    for r in range(2, max_row + 1):
        for c, h in enumerate(cols, 1):
            cell = ws.cell(row=r, column=c)
            cell.font = Font(name=F, size=10)
            cell.alignment = Alignment(wrap_text=True, vertical='top')
            cell.border = BORDER
            cell.number_format = '@' if h not in calc else 'General'
            if h in calc:
                cell.fill = CALC_FILL
    ws.freeze_panes = 'B2' if name != 'README' else None
    ws.auto_filter.ref = f'A1:{ws.cell(row=1, column=len(cols)).column_letter}{max_row}'
    ws.row_dimensions[1].height = 30
    if widths:
        for c, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=1, column=c).column_letter].width = w
    return ws

def col(ws, header):
    for c in ws[1]:
        if c.value == header:
            return c.column_letter
    raise KeyError(header)

def dv_list(ws, header, listname, max_row, allow_blank=True):
    L = LCOL[listname]
    n = len(LISTS[listname]) + 1
    dv = DataValidation(type='list', formula1=f'=Lists!${L}$2:${L}${n}', allow_blank=allow_blank,
                        showErrorMessage=True, errorTitle='Not an allowed value',
                        error=f'Choose a value from the list ({listname}).')
    c = col(ws, header)
    dv.add(f'{c}2:{c}{max_row}')
    ws.add_data_validation(dv)

def flag_check(ws, header, max_row):
    c = col(ws, header)
    ws.conditional_formatting.add(f'{c}2:{c}{max_row}', FormulaRule(
        formula=[f'LEN({c}2)>0'], fill=PatternFill('solid', fgColor='F8CBAD'),
        font=Font(name=F, size=10, color='9C0006')))

def status_fmt(ws, header, max_row):
    c = col(ws, header)
    ws.conditional_formatting.add(f'{c}2:{c}{max_row}', FormulaRule(
        formula=[f'{c}2="open"'], fill=PatternFill('solid', fgColor='FFE699')))

# ---------------------------------------------------------------- data
PROFILES = [
    ['cdifCore', 'CDIF Core', '1.1', 'https://w3id.org/cdif/core/1.1', '', 'from IG'],
    ['cdifDiscovery', 'CDIF Discovery', '1.1', 'https://w3id.org/cdif/discovery/1.1', 'cdifCore', 'from IG'],
    ['cdifDataDescription', 'CDIF Data Description', '1.1', 'https://w3id.org/cdif/data_description/1.1', 'cdifCore', 'from IG'],
    ['cdifDataStructure', 'CDIF Data Structure', '1.1', 'https://w3id.org/cdif/data_structure/1.1', 'cdifCore, cdifDiscovery, cdifDataDescription', 'from IG'],
    ['cdifCodelist', 'CDIF Codelist', '1.1', '', '', 'open'],
    ['cdifConceptScheme', 'CDIF Concept Scheme', '1.1', '', '', 'open'],
    ['cdifManifest', 'CDIF Manifest', '1.1', 'https://w3id.org/cdif/manifest/1.1', '', 'from IG'],
]
# D31 (1 Dec): one row per package/vocabulary = PackageInformation (rdfNamespacePrefix, rdfNamespaceUri, xmiNamespacePrefix, xmiNamespaceUri)
def _x(p): return f'https://w3id.org/cdif/{p}/xmi/'
_D = 'decided'
NS = [
    ['schema', 'http://schema.org/', 'schema', _x('schema'), 'schema.org, schemaorg-current-https.jsonld (current release file; pin the version)', _D, 'Core IG: http, not https. D31: the UML model\'s https://schema.org/ is corrected.'],
    ['dcterms', 'http://purl.org/dc/terms/', 'dcterms', _x('dcterms'), '', _D, 'D31: package added (no package in the UML model).'],
    ['dcat', 'http://www.w3.org/ns/dcat#', 'dcat', _x('dcat'), '', _D, ''],
    ['spdx', 'http://spdx.org/rdf/terms#', 'spdx', _x('spdx'), '', _D, ''],
    ['prov', 'http://www.w3.org/ns/prov#', 'prov', _x('prov'), '', _D, 'D31: package added (prov:Activity, D21).'],
    ['xsd', 'http://www.w3.org/2001/XMLSchema#', 'xsd', _x('xsd'), '', _D, 'D31: replaces the XMLSchemaDataTypes prefix of the UML model (XMI namespace moves from .../XMLSchemaDataTypes/xmi/).'],
    ['skos', 'http://www.w3.org/2004/02/skos/core#', 'skos', _x('skos'), '', _D, 'From the @context in the JSON Schemas.'],
    ['time', 'http://www.w3.org/2006/time#', 'time', _x('time'), '', _D, 'D31: row added (package exists in the UML model).'],
    ['dqv', 'http://www.w3.org/ns/dqv#', 'dqv', _x('dqv'), '', _D, 'D31: row added (package exists in the UML model).'],
    ['sf', 'http://www.opengis.net/ont/sf#', 'sf', _x('sf'), '', _D, 'D31: row added (package exists in the UML model).'],
    ['geosparql', 'http://www.opengis.net/ont/geosparql#', 'geosparql', _x('geosparql'), '', _D, 'D31: package added (bound in the Data Description and Discovery contexts).'],
    ['cdi', 'http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/', 'cdi', _x('cdi'), 'DDI-CDI 1.1b XMI (beta; provisional until DDI-CDI 1.1 final)', _D,
     'D31: provisional until DDI publishes the 1.1 namespace; without www as in the DDI-CDI 1.0 ontology file (www discrepancy reported in the DDI-CDI GitHub repo). A different final IRI is handled by the D29 converter. 1.1 artifacts use .../1.0/RDF/.'],
    ['cdif', 'https://w3id.org/cdif/', 'cdif', _x('cdif'), '', _D,
     'D31: unversioned slash namespace, as in the 1.1 SHACL; the UML model\'s https://cdif.codata.org/ns/ is corrected. Versions go in conformance IRIs and owl:versionIRI. Action for the authors: w3id redirect for /cdif/.'],
    ['unions', '', 'unions', _x('unions'), '', _D, 'Reserved package for union classes (D14); no RDF namespace. XMI prefix per D42.'],
    ['patterns', '', 'patterns', _x('patterns'), '', _D, 'Reserved package for pattern primitive types and PatternInformation (D36); no RDF namespace. XMI prefix per D42.'],
    ['common', '', 'common', _x('common'), '', _D, 'Reserved, no RDF namespace: model-level types with a fixed serialization (D21 Resource, D25 LanguageTaggedValue). RDF pair empty (D31).'],
]
DS = 'cdifDataStructure'
DD = 'cdifDataDescription'
CORE = 'cdifCore'
# Class, Kind, Abstract, Specializes, Type values, Type match, Identity, Defined in, Basis, Status, Decision refs, Description, Issue
CL = [
    ['cdi:DataStructure', 'class', 'yes', '', '', '', 'optional', DS, '', 'from IG', '', 'Common base of the wide, long and dimensional data structures.', ''],
    ['cdi:DimensionalDataStructure', 'class', 'no', 'cdi:DataStructure', '["cdi:DimensionalDataStructure"]', 'contains', 'optional', DS, '', 'from IG', '', 'Structure of a multidimensional ("cube") dataset.', ''],
    ['cdi:LongDataStructure', 'class', 'no', 'cdi:DataStructure', '["cdi:LongDataStructure"]', 'contains', 'optional', DS, '', 'from IG', '', 'Structure of a long ("entity-attribute-value") dataset.', ''],
    ['cdi:WideDataStructure', 'class', 'no', 'cdi:DataStructure', '["cdi:WideDataStructure"]', 'contains', 'optional', DS, '', 'from IG', '', 'Structure of a wide (one-row-per-unit) dataset.', ''],
    ['cdif:DataStructureComponent', 'class', 'yes', '', '', '', 'optional', DS, '', 'from IG', '', 'Abstract base for the role-typed components of a data structure.', 'cdif: prefix here, cdi: for the structures. IRI strategy is decision D29.'],
    ['cdif:AttributeComponent', 'class', 'no', 'cdif:DataStructureComponent', '["cdif:AttributeComponent"]', 'contains', 'optional', DS, '', 'from IG', '', 'Qualifies observations or provides supplementary information.', ''],
    ['cdif:DimensionComponent', 'class', 'no', 'cdif:DataStructureComponent', '["cdif:DimensionComponent"]', 'contains', 'optional', DS, '', 'from IG', '', 'Addresses a cell in a multidimensional structure.', ''],
    ['cdif:IdentifierComponent', 'class', 'no', 'cdif:DataStructureComponent', '["cdif:IdentifierComponent"]', 'contains', 'optional', DS, '', 'from IG', '', 'Identifies the unit a record describes.', ''],
    ['cdif:MeasureComponent', 'class', 'no', 'cdif:DataStructureComponent', '["cdif:MeasureComponent"]', 'contains', 'optional', DS, '', 'from IG', '', 'Holds observed or derived values.', ''],
    ['cdif:VariableDescriptorComponent', 'class', 'no', 'cdif:DataStructureComponent', '["cdif:VariableDescriptorComponent"]', 'contains', 'optional', DS, '', 'from IG', '', 'Names the variable whose value a row of a long structure carries.', ''],
    ['cdif:VariableValueComponent', 'class', 'no', 'cdif:DataStructureComponent', '["cdif:VariableValueComponent"]', 'contains', 'optional', DS, '', 'from IG', '', 'Carries the value of the variable named by the descriptor component.', ''],
    ['cdi:DimensionGroup', 'class', 'no', '', '["cdi:DimensionGroup"]', 'contains', 'required', DS, '', 'decided', 'D06, D38', 'Collection of dimension components that can be reused across multiple dimensional data structures (DDI-CDI 1.1b), e.g. Sex, Province and Marital Status.', 'IG: "dimensions that together address a coordinate position … share a notional axis (year/month/day)", which is not the DDI-CDI meaning. @id optional in the IG.'],
    ['cdif:PrimaryKey', 'class', 'no', '', '["cdif:PrimaryKey"]', 'contains', 'optional', DS, '', 'from IG', '', 'Variables that uniquely identify a record.', ''],
    ['cdif:ForeignKey', 'class', 'no', '', '["cdif:ForeignKey"]', 'contains', 'optional', DS, '', 'from IG', '', 'Variables whose values identify records in another dataset.', ''],
    ['cdi:ComponentPosition', 'class', 'no', '', '["cdi:ComponentPosition"]', 'contains', 'optional', DS, '', 'dropped', 'D02', 'Position of one variable within an ordered key.', 'Only in the JSON Schema. The IG describes key members as "objects carrying a reference … position implicit in array order".'],
    ['cdif:RepresentedVariable', 'class', 'no', '', '["cdif:RepresentedVariable"]', 'contains', 'optional', DS, '', 'open', '', 'Logical variable, independent of physical layout.', 'IG: @type contains cdif:RepresentedVariable. JSON Schema: cdi:RepresentedVariable. Also listed under Data Description; which profile defines it?'],
    ['schema:Identifier', 'class', 'no', '', '["schema:PropertyValue"]', 'contains', 'optional', DS, '', 'open', '', 'Identifier of a component or variable in a global context.', 'schema.org has no class Identifier; identifier is a property whose range includes PropertyValue. Class should probably be schema:PropertyValue (shared with Core).'],
    # referenced classes, defined elsewhere
    ['schema:Dataset', 'class', 'no', '', '["schema:Dataset"]', 'contains', 'required', CORE, '', 'from IG', '', 'Referenced; defined by Core.', ''],
    ['schema:DataDownload', 'class', 'no', '', '["schema:DataDownload"]', 'contains', 'optional', CORE, '', 'from IG', '', 'Referenced; defined by Core and extended by this profile.', ''],
    ['schema:DefinedTerm', 'class', 'no', '', '["schema:DefinedTerm"]', 'contains', 'optional', CORE, '', 'from IG', '', 'Referenced; defined by Core.', ''],
    ['skos:Concept', 'class', 'no', '', '["skos:Concept"]', 'contains', 'optional', 'cdifConceptScheme', '', 'open', '', 'Referenced.', 'Which profile defines it? It appears inline in several schemas.'],
    ['cdif:UnitType', 'class', 'no', '', '["cdi:UnitType"]', 'contains', 'optional', DD, '', 'open', '', 'Referenced.', 'Class name cdif:, @type value cdi: (decision D29).'],
    ['cdif:Reference', 'class', 'no', '', '["cdif:Reference"]', 'contains', 'optional', DD, '', 'open', '', 'Reference to an external definition (e.g. a SKOS concept).', 'Only in the JSON Schema; the IG says "object".'],
    ['cdif:DescriptorVariable', 'class', 'no', '', '["cdi:DescriptorVariable"]', 'contains', 'optional', DD, '', 'from IG', '', 'Referenced; defined by Data Description.', ''],
    ['cdi:SubstantiveValueDomain', 'class', 'no', '', '["cdi:SubstantiveValueDomain"]', 'contains', 'optional', DD, '', 'from IG', '', 'Referenced; defined by Data Description.', ''],
    ['cdi:SentinelValueDomain', 'class', 'no', '', '["cdi:SentinelValueDomain"]', 'contains', 'optional', DD, '', 'from IG', '', 'Referenced; defined by Data Description.', ''],
    # unions
    ['cdif:ConceptOrTerm', 'union', '', '', '', '', '', CORE, '', 'from IG', '', 'A SKOS concept or a schema:DefinedTerm.', ''],
    ['cdif:ConceptOrTermOrString', 'union', '', '', '', '', '', CORE, '', 'from IG', '', 'A concept or term, or a plain string label.', ''],
    ['cdif:LangStringOrString', 'union', '', '', '', '', '', CORE, '', 'decided', 'D25', 'A plain string or a language-tagged string (D25).', ''],
    # data types with a fixed JSON-LD serialization
    ['common:LanguageTaggedValue', 'datatype', 'no', '', '', '', 'forbidden', CORE, 'rdf:langString', 'decided', 'D25',
     'An RDF literal with a language tag, serialized as the JSON-LD value object {"@value": text, "@language": BCP 47 tag}.', ''],
]
SEMANTIC_ISSUE = 'IG: "string IRI or cdifConceptOrTerm". JSON Schema: cdifConceptOrTermOrString (any string). Decide whether the string alternative is String or URI.'
IDENT = ('cdi:identifier', 'defined-here', 'schema:Identifier', 'reference', 0, 1, 'scalar', 'no', '', 'from IG', '`@id` reference to a `schema:Identifier`.', '')
SEM = ('cdi:semantic', 'defined-here', 'cdif:ConceptOrTermOrString', 'n/a', 0, '*', 'array', 'no', '', 'open', 'array; each item is either a string IRI or a `cdifConceptOrTerm`.', SEMANTIC_ISSUE)
def ISDEF(mn): return ('cdif:isDefinedBy_RepresentedVariable', 'defined-here', 'cdif:RepresentedVariable', 'either', mn, 1, 'scalar', 'no', '', 'from IG', '`cdif:RepresentedVariable` inline or `@id` reference.', '')
COMP = 'cdi:has_DataStructureComponent'
# (class, property, source, type, embedding, min, max, shape, ordered, rule, status, IG text, issue)
P = [
    ('cdi:DataStructure', COMP, 'defined-here', 'cdif:DataStructureComponent', 'either', 1, '*', 'array', 'no', '', 'open', 'array of `cdif:DataStructureComponent` subtype instances or `@id` references. Required (≥1).', 'JSON Schema: at least one of has_DataStructureComponent, has_PrimaryKey, has_ForeignKey (see R-DS-05).'),
    ('cdi:DataStructure', 'cdi:has_PrimaryKey', 'defined-here', 'cdif:PrimaryKey', 'either', 0, 1, 'scalar', 'no', '', 'from IG', 'inline `cdif:PrimaryKey` or `@id` reference.', ''),
    ('cdi:DataStructure', 'cdi:has_ForeignKey', 'defined-here', 'cdif:ForeignKey', 'either', 0, '*', 'array', 'no', '', 'from IG', 'array of inline `cdif:ForeignKey` or `@id` references.', ''),
    ('cdi:DimensionalDataStructure', COMP, 'refined', 'cdif:DataStructureComponent', 'either', 1, '*', 'array', 'no', 'R-DS-02', 'from IG', 'each item is one of DimensionComponent, MeasureComponent, AttributeComponent.', ''),
    ('cdi:DimensionalDataStructure', 'cdi:uses_DimensionGroup', 'defined-here', 'cdi:DimensionGroup', 'either', 0, '*', 'array', 'no', 'R-DS-06', 'decided', 'cdi:has_DimensionGroup: array of `cdi:DimensionGroup`.', 'IG name has_DimensionGroup; DDI-CDI names the association DimensionalDataStructure_uses_DimensionGroup. IG: embedded only.'),
    ('cdi:LongDataStructure', COMP, 'refined', 'cdif:DataStructureComponent', 'either', 1, '*', 'array', 'no', 'R-DS-03', 'from IG', 'each item is one of IdentifierComponent, VariableDescriptorComponent, VariableValueComponent, AttributeComponent.', ''),
    ('cdi:WideDataStructure', COMP, 'refined', 'cdif:DataStructureComponent', 'either', 1, '*', 'array', 'no', 'R-DS-04', 'from IG', 'each item is one of IdentifierComponent, MeasureComponent, AttributeComponent.', ''),
    ('cdif:AttributeComponent',) + ISDEF(0)[:-1] + ('Optional here, required on Dimension and Identifier components. Candidate for the abstract superclass.',),
    ('cdif:AttributeComponent', 'cdi:qualifies', 'defined-here', 'cdif:DataStructureComponent', 'either', 0, '*', 'array', 'no', '', 'from IG', 'array of inline `cdif:DataStructureComponent` or `@id` references.', ''),
    ('cdif:AttributeComponent',) + IDENT,
    ('cdif:AttributeComponent',) + SEM,
    ('cdif:DimensionComponent',) + ISDEF(1),
    ('cdif:IdentifierComponent',) + ISDEF(1),
    ('cdif:MeasureComponent',) + ISDEF(0),
    ('cdif:MeasureComponent', 'cdif:name', 'defined-here', 'String', 'n/a', 0, '*', 'array', 'no', '', 'from IG', 'array of string', ''),
    ('cdif:MeasureComponent',) + IDENT,
    ('cdif:MeasureComponent',) + SEM,
    ('cdif:VariableDescriptorComponent', 'cdif:isDefinedBy_DescriptorVariable', 'defined-here', 'cdif:DescriptorVariable', 'embedded', 1, 1, 'scalar', 'no', '', 'from IG', 'object — a `cdif:DescriptorVariable`.', ''),
    ('cdif:VariableDescriptorComponent', 'cdi:refersTo', 'defined-here', 'cdif:VariableValueComponent', 'reference', 1, 1, 'scalar', 'no', '', 'decided', 'Optional; `@id` reference to another `cdif:DataStructureComponent`.', 'IG and schema: optional, any component. DDI-CDI 1.1b: VariableDescriptorComponent_refersTo_VariableValueComponent [1].'),
    ('cdif:VariableDescriptorComponent',) + IDENT,
    ('cdif:VariableDescriptorComponent',) + SEM,
    ('cdif:VariableValueComponent',) + ISDEF(0),
    ('cdif:VariableValueComponent',) + SEM,
    ('cdi:DimensionGroup', 'cdi:has_DimensionComponent', 'defined-here', 'cdif:DimensionComponent', 'either', 1, '*', 'array', 'no', '', 'decided', 'Optional; array of `cdif:DimensionComponent` inline or `@id` references.', 'IG optional; DDI-CDI DimensionGroup_has_DimensionComponent requires at least one.'),
    ('cdi:DimensionGroup', 'cdif:name', 'defined-here', 'String', 'n/a', 0, '*', 'array', 'no', '', 'decided', '(not in IG)', 'DDI-CDI DimensionGroup has a name; added so that reusable groups are recognisable.'),
    ('cdif:PrimaryKey', 'cdif:isComposedOf', 'defined-here', 'cdif:RepresentedVariable', 'reference', 1, '*', 'array', 'yes', '', 'decided', 'array of objects, each carrying a reference to a `cdif:RepresentedVariable` and (implicitly via array order) its position in the key.', 'IG: position implicit in array order. JSON Schema: explicit cdi:value on a cdi:ComponentPosition wrapper. If the wrapper stays, Ordered = no.'),
    ('cdif:ForeignKey', 'cdif:isComposedOf', 'defined-here', 'cdif:RepresentedVariable', 'reference', 1, '*', 'array', 'yes', '', 'decided', 'array of objects referencing `cdif:RepresentedVariable`s, in key order.', 'As for PrimaryKey.'),
    ('cdif:ForeignKey', 'cdif:references', 'defined-here', 'cdif:PrimaryKey', 'reference', 1, 1, 'scalar', 'no', '', 'decided', 'cdi:references (required): `@id` reference to a `cdif:PrimaryKey` in a different dataset.', 'Namespace: IG cdi:, JSON Schema cdif:. Cardinality: IG required, JSON Schema optional.'),
    ('cdi:ComponentPosition', 'cdi:indexes', 'defined-here', 'cdif:RepresentedVariable', 'either', 1, 1, 'scalar', 'no', '', 'dropped', '(not in IG)', 'JSON Schema requires only @type, so indexes is optional there. Also accepts InstanceVariable (a subclass of RepresentedVariable).'),
    ('cdi:ComponentPosition', 'cdi:value', 'defined-here', 'Integer', 'n/a', 1, 1, 'scalar', 'no', '', 'dropped', '(not in IG)', '1-based position in the key; minimum 1. Optional in the JSON Schema.'),
    ('cdif:RepresentedVariable', 'cdif:name', 'defined-here', 'String', 'n/a', 0, '*', 'array', 'no', '', 'from IG', 'array of string', ''),
    ('cdif:RepresentedVariable', 'cdif:displayLabel', 'defined-here', 'cdif:LangStringOrString', 'n/a', 0, '*', 'array', 'no', '', 'decided', 'array of string (may be language-tagged)', 'IG allows language tags; the JSON Schema allows plain strings only. If language tags are wanted, use a String/LangString union.'),
    ('cdif:RepresentedVariable', 'cdif:definition', 'defined-here', 'String', 'n/a', 0, 1, 'scalar', 'no', '', 'from IG', 'string', ''),
    ('cdif:RepresentedVariable', 'cdi:externalDefinition', 'defined-here', 'cdif:Reference', 'embedded', 0, 1, 'scalar', 'no', '', 'from IG', 'object — reference to an external (e.g., SKOS) definition.', ''),
    ('cdif:RepresentedVariable', 'cdif:descriptiveText', 'defined-here', 'String', 'n/a', 0, 1, 'scalar', 'no', '', 'from IG', 'string', ''),
    ('cdif:RepresentedVariable',) + IDENT,
    ('cdif:RepresentedVariable', 'cdi:hasIntendedDataType', 'defined-here', 'cdif:ConceptOrTermOrString', 'n/a', 0, 1, 'scalar', 'no', '', 'open', 'one of: string IRI, or `cdifConceptOrTerm` `@id` reference.', 'IG allows only an IRI string or an @id reference. JSON Schema allows any string and inline DefinedTerm/Concept.'),
    ('cdif:RepresentedVariable', 'cdi:describedUnitOfMeasure', 'defined-here', 'cdif:ConceptOrTermOrString', 'n/a', 0, 1, 'scalar', 'no', '', 'open', 'one of: string, `cdifConceptOrTerm` `@id` reference.', 'IG: reference only; JSON Schema: inline objects as well.'),
    ('cdif:RepresentedVariable', 'cdi:simpleUnitOfMeasure', 'defined-here', 'String', 'n/a', 0, 1, 'scalar', 'no', '', 'from IG', 'string', ''),
    ('cdif:RepresentedVariable', 'cdi:unitOfMeasureKind', 'defined-here', 'cdif:ConceptOrTermOrString', 'n/a', 0, 1, 'scalar', 'no', '', 'open', 'one of: string, `cdifConceptOrTerm` `@id` reference.', 'As for describedUnitOfMeasure.'),
    ('cdif:RepresentedVariable', 'cdi:measures', 'defined-here', 'cdif:UnitType', 'either', 0, 1, 'scalar', 'no', '', 'open', 'inline object or `@id` reference to a `cdif:RepresentedVariable`.', 'IG names RepresentedVariable; the JSON Schema has cdi:UnitType, which matches DDI-CDI. Entered as UnitType.'),
    ('cdif:RepresentedVariable', 'cdi:takesSubstantiveValuesFrom', 'defined-here', 'cdi:SubstantiveValueDomain', 'either', 0, 1, 'scalar', 'no', '', 'from IG', 'inline `cdi:SubstantiveValueDomain` or `@id` reference.', ''),
    ('cdif:RepresentedVariable', 'cdi:takesSentinelValuesFrom', 'defined-here', 'cdi:SentinelValueDomain', 'either', 0, '*', 'array', 'no', '', 'from IG', 'array of inline `cdi:SentinelValueDomain` or `@id` references.', ''),
    ('cdif:RepresentedVariable', 'cdif:uses_Concept', 'defined-here', 'skos:Concept', 'either', 0, '*', 'array', 'no', '', 'from IG', 'array of inline objects or `@id` references.', ''),
    ('schema:Identifier', 'schema:propertyID', 'defined-here', 'String', 'n/a', 0, 1, 'scalar', 'no', '', 'from IG', 'string', ''),
    ('schema:Identifier', 'schema:value', 'defined-here', 'String', 'n/a', 0, 1, 'scalar', 'no', '', 'from IG', 'string', ''),
    ('schema:Identifier', 'schema:url', 'defined-here', 'URI', 'n/a', 0, 1, 'scalar', 'no', '', 'decided', 'string', 'Probably URI.'),
    ('schema:DataDownload', 'cdi:isStructuredBy', 'defined-here', 'cdi:DataStructure', 'either', 0, 1, 'scalar', 'no', 'R-DS-01', 'open', 'one of: an inline Dimensional/Long/WideDataStructure, or an `@id` reference. Required on conforming DataDownload items.', 'Added by Data Structure to a Core class. "Required on conforming items" conflicts with the conformance text (at least one item); entered as optional plus rule R-DS-01.'),
]
PROWS = []
D02_RES = ('D02 (29 Nov): the IG form. Key members are @id references to RepresentedVariables in key order; '
           'Ordered = yes, written as {"@list": [...]} (D35). The cdi:ComponentPosition wrapper is dropped. '
           'IG prose to edit: replace "array order is the key position" by the @list form.')
# (class, property) -> (decision refs, schema text (as found), resolution)
EXTRA = {
    ('cdif:PrimaryKey', 'cdif:isComposedOf'): ('D02, D35',
        'array (min 1) of cdi:ComponentPosition wrappers; each requires @type, cdi:indexes (@id reference) and cdi:value (integer >= 1).',
        D02_RES),
    ('cdif:ForeignKey', 'cdif:isComposedOf'): ('D02, D35',
        'array (min 1) of cdi:ComponentPosition wrappers; only @type required; cdi:indexes may be a reference, an InstanceVariable or a RepresentedVariable.',
        D02_RES + ' Each member pairs with the member at the same position in the referenced PrimaryKey.'),
    ('cdif:ForeignKey', 'cdif:references'): ('D04, D01',
        'cdif:references, optional; value an @id reference (ObjectReference).',
        'D04 (29 Nov): IG correction. The IG names cdi:references, which DDI-CDI does not define for ForeignKey (only ForeignKeyComponent_references_PrimaryKeyComponent); CDIF-modified properties go in cdif:, as the same IG does for EnumerationDomain. Required, as in the IG. IG prose to edit: l.435 heading cdi:references -> cdif:references. Open: @id of a PrimaryKey referenced from another dataset (D38).'),
    ('cdi:DimensionalDataStructure', 'cdi:uses_DimensionGroup'): ('D06, D19, D29', '(not in any schema)',
        'D06 (29 Nov): IG correction to the DDI-CDI meaning. Renamed from has_DimensionGroup after DDI-CDI; inline or @id reference, so groups can be reused. IG prose to edit: heading and description.'),
    ('cdi:DimensionGroup', 'cdi:has_DimensionComponent'): ('D06', '(not in any schema)', 'D06 (29 Nov): IG correction to the DDI-CDI meaning. Min 1, as in DDI-CDI.'),
    ('cdi:DimensionGroup', 'cdif:name'): ('D06', '(not in any schema)', 'D06 (29 Nov): IG correction to the DDI-CDI meaning. Optional name, as in DDI-CDI. Prefix follows the other CDIF component names.'),
    ('cdif:RepresentedVariable', 'cdif:displayLabel'): ('D25, D01', 'array of string (no language tags)',
        'D25 (30 Nov): LangStringOrString, as the IG allows language tags; schema correction (IG wins, D01).'),
    ('schema:Identifier', 'schema:url'): ('D24', '(see Schema)',
        'D24 (30 Nov): URI, as schema.org declares (rangeIncludes schema:URL); the IG\'s string was too loose. IG correction.'),
    ('cdif:VariableDescriptorComponent', 'cdi:refersTo'): ('D11', '(see Schema)',
        'D11 (30 Nov): narrowed to DDI-CDI: required, target VariableValueComponent, so the class passes the D11 test and keeps cdi:. IG correction (cardinality and target); prose to edit.'),
    ('cdi:ComponentPosition', 'cdi:indexes'): ('D02', '', 'Dropped with cdi:ComponentPosition (D02).'),
    ('cdi:ComponentPosition', 'cdi:value'): ('D02', '', 'Dropped with cdi:ComponentPosition (D02).'),
}
for t in P:
    cls, prop, src, typ, emb, mn, mx, shape, ordered, rule, status, igtext, issue = t
    added = DS
    rc = 'n/a'
    drefs, schema, res = EXTRA.get((cls, prop), ('', '', ''))
    PROWS.append([cls, prop, src, added, typ, emb, mn, mx, shape, ordered, '', '', '', rc, rule, status, drefs, '', igtext, schema, issue, res])

UNIONS = [
    ['cdif:ConceptOrTerm', 'definedTerm', 'schema:DefinedTerm', 'embedded', 'from IG', ''],
    ['cdif:ConceptOrTerm', 'concept', 'skos:Concept', 'either', 'from IG', 'Covers the bare {"@id"} branch of the JSON Schema.'],
    ['cdif:ConceptOrTermOrString', 'conceptOrTerm', 'cdif:ConceptOrTerm', 'n/a', 'from IG', 'Nested union (U7).'],
    ['cdif:ConceptOrTermOrString', 'string', 'String', 'n/a', 'open', 'String or URI? See the issue on cdi:semantic.'],
    ['cdif:LangStringOrString', 'langString', 'common:LanguageTaggedValue', 'embedded', 'decided', 'D25: value object {"@value", "@language"}.'],
    ['cdif:LangStringOrString', 'string', 'String', 'n/a', 'decided', 'D25: plain string.'],
]
RULES = [
    ['R-DS-01', 'schema:Dataset', 'conditional', 'schema:subjectOf/dcterms:conformsTo has value "https://w3id.org/cdif/data_structure/1.1"', 'some item of schema:distribution where (@type contains schema:DataDownload and cdi:isStructuredBy present)', '', 'schema, shacl', 'violation', 'from IG', '', 'A record declaring the profile has at least one DataDownload linked to a data structure.', ''],
    ['R-DS-02', 'cdi:DimensionalDataStructure', 'restrict-values', '', 'cdi:has_DataStructureComponent values restricted to cdif:DimensionComponent, cdif:MeasureComponent, cdif:AttributeComponent', '', 'schema, shacl', 'violation', 'from IG', '', '', ''],
    ['R-DS-03', 'cdi:LongDataStructure', 'restrict-values', '', 'cdi:has_DataStructureComponent values restricted to cdif:IdentifierComponent, cdif:VariableDescriptorComponent, cdif:VariableValueComponent, cdif:AttributeComponent', '', 'schema, shacl', 'violation', 'from IG', '', '', ''],
    ['R-DS-04', 'cdi:WideDataStructure', 'restrict-values', '', 'cdi:has_DataStructureComponent values restricted to cdif:IdentifierComponent, cdif:MeasureComponent, cdif:AttributeComponent', '', 'schema, shacl', 'violation', 'from IG', '', '', ''],
    ['R-DS-05', 'cdi:DataStructure', 'at-least-one-of', '', '', 'cdi:has_DataStructureComponent, cdi:has_PrimaryKey, cdi:has_ForeignKey', 'schema', 'violation', 'open', '', 'Proposed from the JSON Schema.', 'Conflicts with has_DataStructureComponent min 1 in the IG. Keep one of the two.'],
]
CL_EXTRA = {
    'cdif:LangStringOrString': ('LanguageTaggedValue value objects or plain strings, for the SKOS labels and notes (all schemas); cdif:displayLabel plain strings only.',
        'D25 (30 Nov): union class (D14) of a plain string and a language-tagged value; used by the SKOS labels and notes and by cdif:displayLabel.'),
    'common:LanguageTaggedValue': ('$defs LanguageTaggedValue: object with @value (string) and @language (string), in six schemas.',
        'D25 (30 Nov): DataType in the reserved Common package; generators map it to the JSON-LD value object (like Common::Resource, D21). Replaces the LangString primitive.'),
    'cdi:DimensionGroup': ('(not in any schema)', 'D06 (29 Nov): IG correction to the DDI-CDI meaning. Definition replaced; @id required (D38) so a group can be referenced from several structures. IG prose to edit: definition; drop the year/month/day example. Use case to confirm with the CDIF authors; without one, fall back to C\u2032 (out of 1.1).'),
    'cdi:ComponentPosition': ('cdif:PrimaryKey and cdif:ForeignKey wrap each key member in cdi:ComponentPosition (cdi:indexes + cdi:value).',
        'Dropped by D02: keys reference their variables directly, ordered with @list (D35). In DDI-CDI, ComponentPosition orders the components of a structure, not key members; that use is not part of CDIF 1.1.'),
}
CL = [r[:12] + [CL_EXTRA.get(r[0], ('', ''))[0], r[12], CL_EXTRA.get(r[0], ('', ''))[1]] for r in CL]
RULES = [r[:11] + ['', r[11], ''] for r in RULES]
RULES.append(['R-DS-06', 'cdi:DimensionalDataStructure', 'consistency', '', 'every item of cdi:uses_DimensionGroup where (every item of cdi:has_DimensionComponent is a value of cdi:has_DataStructureComponent)', '', 'shacl', 'warning', 'decided', 'D06, D22',
    'Every dimension of a used group also appears in the structure\'s own components.', '(not in any schema)', 'New rule.',
    'D06 (29 Nov): has_DataStructureComponent stays the complete list; a used group only declares a known set. Warning, because the group may be defined in another document.'])
# profile selection
PS = []
defined_here = [c[0] for c in CL if c[7] == DS]
for c in defined_here:
    dropped = any(x[0] == c and x[9] == 'dropped' for x in CL)
    PS.append([DS, c, '', 'no' if dropped else 'yes', '', '', '', '', '', '', 'dropped' if dropped else 'from IG', ''])
PS.append([DS, 'schema:DataDownload', '', 'yes', '', '', '', '', '', '', 'from IG', 'Extended by this profile.'])
for r in PROWS:
    cls, prop, mn, mx, rule = r[0], r[1], r[6], r[7], r[14]
    if prop == 'cdi:isStructuredBy':
        req, cond = 'conditional', 'R-DS-01'
    else:
        req, cond = ('required' if mn and mn >= 1 else 'optional'), ''
    PS.append([DS, cls, prop, 'no' if r[15] == 'dropped' else 'yes', req, mn, mx, cond, '', '', r[15], ''])
# insert Value type (after Max) and Universe type (after Universe max)
PS = [r[:7] + [''] + r[7:10] + [''] + r[10:] for r in PS]

# ---------------------------------------------------------------- D11: class prefixes
# A class keeps the source IRI when every CDIF instance is also a valid instance of the source class
# (checked against the required features in DDI-CDI 1.1b); cdif: only otherwise. Context classes (D40) in cdif.
D11_RENAME = {f'cdif:{n}': f'cdi:{n}' for n in [
    'DataStructureComponent', 'AttributeComponent', 'DimensionComponent', 'IdentifierComponent', 'MeasureComponent',
    'VariableDescriptorComponent', 'VariableValueComponent', 'RepresentedVariable', 'UnitType', 'DescriptorVariable']}
D11_RENAME['schema:Identifier'] = 'cdif:Identifier'
def rn(v):
    if not isinstance(v, str): return v
    for a, b in D11_RENAME.items():
        v = re.sub(re.escape(a) + r'(?![A-Za-z_])', b, v)
    return v
def add_ref(refs, d):
    return d if not refs else (refs if d in refs else refs + ', ' + d)
D11_RES = {'schema:Identifier': 'D09/D40 (30 Nov): context class in cdif; serialized as schema:PropertyValue via Identifier_rdfType_PropertyValue.'}
for r in CL:
    old = r[0]
    if old in D11_RENAME:
        r[0] = D11_RENAME[old]
        r[9] = 'decided' if r[9] != 'dropped' else r[9]
        r[10] = add_ref(r[10], 'D11' if old != 'schema:Identifier' else 'D09, D40')
        r[14] = (r[14] + ' ' if r[14] else '') + D11_RES.get(old,
            'D11 (30 Nov): class IRI cdi: (IG says cdif:). DDI-CDI 1.1b defines the class and requires nothing CDIF lacks, '
            'so every CDIF instance is a valid DDI-CDI instance; CDIF-specific parts are cdif: properties. IG correction.')
    r[3] = rn(r[3]); r[4] = rn(r[4])
import re as _re
PROWS = [[rn(x) if i in (0, 4) else x for i, x in enumerate(r)] for r in PROWS]
PS = [[rn(x) if i in (1, 7) else x for i, x in enumerate(r)] for r in PS]
UNIONS = [[rn(x) if i in (0, 2) else x for i, x in enumerate(r)] for r in UNIONS]
RULES = [[rn(x) if i in (1, 3, 4) else x for i, x in enumerate(r)] for r in RULES]
EXTRA = {(rn(k[0]), k[1]): v for k, v in EXTRA.items()}

# ---------------------------------------------------------------- D29: CDIF's short DDI-CDI property keys -> cdif:
# Class CURIEs stay cdi: (D11); property keys taken from DDI-CDI become cdif:, mapped to the DDI-CDI IRIs.
D29_PROPS = sorted({r[1] for r in PROWS if re.match(r'cdi:[a-z]', r[1])})
def rp(v):
    if not isinstance(v, str): return v
    return re.sub(r'\bcdi:([a-z][A-Za-z_]*)', r'cdif:\1', v)
PROWS = [list(r) for r in PROWS]
for r in PROWS:
    if r[1] in D29_PROPS:
        old = r[1]
        r[1] = rp(old)
        if r[15] in ('from IG', 'agreed'):
            r[15] = 'decided'
        r[16] = add_ref(r[16], 'D29')
        note = f'D29 (1 Dec): key {old} -> {r[1]}; mapped to the DDI-CDI IRI (see Source definition); instances converted by the generated converter.'
        r[21] = (r[21] + ' ' if r[21] else '') + note
PS = [[rp(x) if i == 2 else x for i, x in enumerate(r)] for r in PS]
RULES = [[rp(x) if i in (3, 4) else x for i, x in enumerate(r)] for r in RULES]
D29_MAPPED = {rp(k) for k in D29_PROPS}

# ---------------------------------------------------------------- D30: DataStructure and DataStructureComponent abstract
D30_CL = {
    'cdi:DataStructure': 'D30 (1 Dec): abstract, as the IG says (DDI-CDI 1.1b: concrete; abstract only narrows, so CDIF instances stay valid DDI-CDI instances). '
        'Instances are typed Wide/Long/Dimensional. The published 1.1 JSON Schema accepts a bare cdi:DataStructure (isStructuredBy, top level): branch dropped, '
        'breaking change explained by D30. SHACL: base rules reached by sh:node from the subclass shapes (D40), no targetClass; a node typed only cdi:DataStructure is rejected.',
    'cdi:DataStructureComponent': 'D30 (1 Dec): abstract, as the IG says (DDI-CDI 1.1b: concrete). Components are typed with one of the six role components. '
        'The published 1.1 JSON Schema accepts a bare cdi:DataStructureComponent as the target of qualifies: dropped, breaking change explained by D30.',
}
for r in CL:
    if r[0] in D30_CL:
        r[2] = 'yes'
        r[9] = 'decided'
        r[10] = add_ref(r[10], 'D30')
        r[14] = (r[14] + ' ' if r[14] else '') + D30_CL[r[0]]
# ---------------------------------------------------------------- D03: component -> variable link
UNIONS += [
    ['cdif:RepresentedOrInstanceVariable', 'representedVariable', 'cdi:RepresentedVariable', 'either', 'decided', 'D03 (1 Dec).'],
    ['cdif:RepresentedOrInstanceVariable', 'instanceVariable', 'cdi:InstanceVariable', 'either', 'decided', 'D03: a component may point straight at a variable listed in variableMeasured (allowed by the 1.1 schema; DDI-CDI-valid, InstanceVariable is a RepresentedVariable there). Needed because D16 has no implicit substitution.'],
]
CL.append(['cdif:RepresentedOrInstanceVariable', 'union', '', '', '', '', '', DS, '', 'decided', 'D03', 'Target of a component\'s variable link: a represented variable or an instance variable (D03).', '', '', 'D03 (1 Dec): new union class (D14); members in Unions, embedding per member.'])
CL.append(['cdi:InstanceVariable', 'class', 'no', '', '["cdi:InstanceVariable"]', 'contains', 'optional', DD, '', 'open', 'D03',
           'Placeholder: variable as described in variableMeasured (Data Description). Completed when Data Description is populated (D27).', '', '', ''])
for r in PROWS:
    if r[1] == 'cdif:isDefinedBy_RepresentedVariable' and r[0].endswith('Component'):
        r[4] = 'cdif:RepresentedOrInstanceVariable'
        r[5] = 'n/a'
        r[15] = 'decided'
        r[16] = add_ref(r[16], 'D03')
        r[21] = (r[21] + ' ' if r[21] else '') + ('D03 (1 Dec): key cdif:isDefinedBy_RepresentedVariable (DDI-CDI name, IG; the 1.1 schema and part of the SHACL use cdif:isDefinedBy_Variable, renamed by the converter). '
            'Range widened to RepresentedVariable or InstanceVariable. D29 mapping to DataStructureComponent_isDefinedBy_RepresentedVariable is exact for this domain only '
            '(the same key is used by InstanceVariable -> RepresentedVariable in Data Description).')
    elif r[1] == 'cdif:isDefinedBy_DescriptorVariable':
        r[15] = 'decided'
        r[16] = add_ref(r[16], 'D03')
        r[21] = (r[21] + ' ' if r[21] else '') + ('D03 (1 Dec): range cdi:DescriptorVariable [1] (the 1.1 schema points to the RepresentedVariable definition: bug). '
            'The general isDefinedBy_RepresentedVariable is not selected on this class (excluded [0..0] if inherited, D12): one link to the variable.')

D30_PR = {
    ('cdi:DataStructure', 'cdif:has_DataStructureComponent'): 'D30 (1 Dec): declared on the abstract base, narrowed per subclass by the Rules rows (component kinds). Status stays open for the R-DS-05 conflict.',
    ('cdi:AttributeComponent', 'cdif:qualifies'): 'D30 (1 Dec): range is the abstract cdi:DataStructureComponent, expanded to the six concrete components when generated (D16).',
    ('schema:DataDownload', 'cdif:isStructuredBy'): 'D30 (1 Dec): range is the abstract cdi:DataStructure, expanded to Wide/Long/Dimensional when generated; the bare cdi:DataStructure branch of the 1.1 schema is dropped. Status stays open for R-DS-01.',
}
for r in PROWS:
    k = (r[0], r[1])
    if k in D30_PR:
        r[16] = add_ref(r[16], 'D30')
        r[21] = (r[21] + ' ' if r[21] else '') + D30_PR[k]
for r in PS:
    if r[1] in D30_CL and r[2] == '':
        r[12] = 'decided'
        r[13] = (r[13] + ' ' if r[13] else '') + 'D30: abstract; selected as the common base of the profile\'s concrete subclasses.'
    elif r[1] == 'cdi:DataStructure' and r[2] == 'cdif:has_DataStructureComponent':
        r[13] = (r[13] + ' ' if r[13] else '') + 'D30: declared on the abstract base, narrowed per subclass. Open for R-DS-05.'

# ---------------------------------------------------------------- D41: no underscores in property keys (camelCase)
_D41_RE = re.compile(r'\b(cdif|cdi):([a-z][A-Za-z]*)_([A-Z][A-Za-z]*)\b')
def d41(v):
    if not isinstance(v, str): return v
    return _D41_RE.sub(lambda m: f'{m.group(1)}:{m.group(2)}{m.group(3)}', v)
D41_OLD = {}
for r in PROWS:
    new = d41(r[1])
    if new != r[1]:
        D41_OLD[new] = r[1]
        r[21] = (r[21] + ' ' if r[21] else '') + (f'D41 (1 Dec): key {r[1]} -> {new} (camelCase, no underscores outside relationship names). '
            'Instances are converted in one step with D29 (cdi:..._X -> cdif:...X); the D29 mapping comes from the recorded DDI-CDI IRI, not from the name.')
        r[16] = add_ref(r[16], 'D41')
        r[1] = new
    r[4] = d41(r[4])
PS = [[d41(x) if i == 2 else x for i, x in enumerate(r)] for r in PS]
D29_MAPPED = {d41(k) for k in D29_MAPPED} | set(D41_OLD)   # also CDIF keys whose DDI-CDI counterpart exists (D03)

# ---------------------------------------------------------------- D44: context-class naming; cdif:Reference -> cdif:LabeledLink
def d44(v):
    return re.sub(r'\bcdif:Reference\b', 'cdif:LabeledLink', v) if isinstance(v, str) else v
for r in CL:
    if r[0] == 'cdif:Reference':
        r[0] = 'cdif:LabeledLink'; r[4] = '["schema:CreativeWork"]'
        r[9] = 'decided'; r[10] = add_ref(r[10], 'D44')
        r[14] = (r[14] + ' ' if r[14] else '') + ('D44 (1 Dec): context class named after the Core IG ("Labeled Link"); one shape, one name '
            '(was cdif:Reference, D21). Serialized as schema:CreativeWork (D40). Also the range of license, conditionsOfAccess, '
            'publishingPrinciples, wasDerivedFrom (Core), entered with Core.')
    r[3] = d44(r[3])
for r in PROWS:
    r[4] = d44(r[4])
UNIONS = [[d44(x) for x in r] for r in UNIONS]

# ---------------------------------------------------------------- D15: property catalogue
# One entry per property CURIE: widest type, widest cardinality, one definition. Class properties only narrow it.
from collections import OrderedDict
_cat = OrderedDict()
for r in PROWS:
    if r[15] == 'dropped': continue
    e = _cat.setdefault(r[1], dict(types=[], maxes=[], defs=[], classes=[]))
    if r[4] and r[4] not in e['types']: e['types'].append(r[4])
    e['maxes'].append(str(r[7])); e['classes'].append(r[0])
    if r[17]: e['defs'].append(r[17])
import json as _j, sys as _sys
_sys.path.insert(0, '/home/claude/ig-template')
from schemaorg_info import SchemaOrg
SO = SchemaOrg()
def union_alts(t, seen=()):
    alts = [u[2] for u in UNIONS if u[0] == t]
    if not alts: return [t]
    out = []
    for a in alts:
        out += union_alts(a, seen + (t,)) if a not in seen else [a]
    return out
def rdf_types(cls):
    for r in CL:
        if r[0] == cls:
            try: return _j.loads(r[4]) if r[4] else [cls]
            except Exception: return [cls]
    return [cls]
from ddicdi_info import DDICDI
DD_SRC = DDICDI()
def src_def(curie, owner=None):
    """Source definition (D26) from the pinned release, with label and link."""
    if not isinstance(curie, str) or ':' not in curie: return ''
    pre, loc = curie.split(':', 1)
    if pre == 'schema' and (curie in SO.props or curie in SO.classes):
        return f'{SO.definition(curie) or "(no definition in source)"} [schema.org: https://schema.org/{loc}]'
    if pre == 'cdif' and owner is not None and curie in D29_MAPPED:
        d, iri = DD_SRC.property_def(owner.split(':', 1)[-1], D41_OLD.get(curie, curie).split(':', 1)[1])
        if iri: return f'{d or "(no definition in source)"} [DDI-CDI 1.1b, provisional; mapped by D29: {iri}]'
    if pre == 'cdi':
        if owner is None:
            d, iri = DD_SRC.class_def(loc)
        else:
            d, iri = DD_SRC.property_def(owner.split(':', 1)[-1], loc)
        if iri: return f'{d or "(no definition in source)"} [DDI-CDI 1.1b, provisional: {iri}]'
    return ''
def class_src_def(row):
    d = src_def(row[0])
    if d: return d
    for t in rdf_types(row[0]):                      # context classes (D40): the type they serialize as
        if t != row[0]:
            d = src_def(t)
            if d: return d
    return ''
CATALOGUE = []
for prop, e in sorted(_cat.items()):
    mx = '*' if '*' in e['maxes'] else str(max(int(m) for m in e['maxes'] if m.isdigit()))
    if len(e['types']) == 1:
        typ, status, note = e['types'][0], 'from IG', ''
    else:
        typ, status = '', 'open'
        note = 'Types differ across classes: ' + ' | '.join(e['types']) + '. Decide the widest type (a union, D14) or align the classes.'
    defin = e['defs'][0] if e['defs'] else ''
    srng = sdom = rext = dext = ''
    if prop.startswith('schema:') and prop in SO.props:
        so = SO.props[prop]
        srng = ', '.join(so['range']); sdom = ', '.join(so['domain'])
        alts = []
        for t in e['types']: alts += union_alts(t)
        rext = ', '.join(dict.fromkeys(SO.range_ext(prop, alts)))
        doms = []
        for c in e['classes']: doms += rdf_types(c)
        dext = ', '.join(dict.fromkeys(SO.domain_ext(prop, doms)))
        if so['superseded']: note = (note + ' ' if note else '') + 'Superseded in schema.org by ' + ', '.join(so['superseded']) + '.'
    elif prop.startswith('schema:'):
        srng = sdom = '(not in schema.org)'
    else:
        srng = sdom = 'n/a'
    CATALOGUE.append([prop, typ, 0, mx if mx == '*' else int(mx), defin, src_def(prop, e['classes'][0]), '', '',
                      srng, sdom, rext, dext, '', '', status, note, ''])
CAT_MAX = 600

# ---------------------------------------------------------------- sheets
readme = wb.create_sheet('README')
TXT = [
    ('CDIF profile workbook', 'title'),
    ('Structured source for the CDIF Universe and its profiles. Every class and property is defined once (Classes, Properties); profiles only select and narrow (Profile selection). Prose and examples stay in the Markdown implementation guides and refer to these sheets by class, property and rule ID.', None),
    ('Prefilled with the Data Structure profile, transcribed from CDIFDataStructureImplementationGuide.md and compared with cdifDataStructureStructuredSchema.json. Rows marked "open" in Status have an entry in the Issue column.', None),
    ('', None),
    ('Legend', 'h'),
    ('White cells: input. Dropdowns enforce the controlled values.', None),
    ('Grey columns: formulas. Do not edit. "Check" lists problems with the row; red fill means the row needs attention.', None),
    ('Yellow Status: the row is open (divergence or decision needed).', None),
    ('Status values: from IG = transcribed, no divergence · agreed = IG and schema agree after review · decided = a divergence was resolved (see Resolution) · dropped = not part of the model (see Resolution) · open = divergence or decision pending.', None),
    ('Hover over a column header for its meaning.', None),
    ('', None),
    ('Sheets', 'h'),
    ('Profiles: profile IDs, versions and conformsTo IRIs.', None),
    ('Namespaces: every prefix used anywhere in the workbook.', None),
    ('Classes: one row per class or union class in the CDIF Universe, including classes referenced from other profiles.', None),
    ('Properties: one row per property of a class, with the loosest cardinality across all profiles. @type and @id are not rows: they are the Type values and Identity columns in Classes.', None),
    ('Unions: one row per alternative of a union class (see the union rules U1–U11 in the requirements document).', None),
    ('Documentation (D26): each class and property is published as one rST comment: Description (CDIF\'s definition), Source definition (computed from the pinned release in Namespaces: Source release, with a link), and the optional sections Examples and Explanatory notes. IG text, Schema text, Issue / divergence, Resolution and Notes are working material and are never published. Only final source releases; DDI-CDI 1.1b is provisional until 1.1 final.', None),
    ('Classes, Co-types (D18): types an instance of the class may additionally carry; one <Class>_coType_<Supplier> dependency each. Types every instance carries go in Type values (D40 rdfType dependencies); co-typing required in one context is a rule (Rules).', None),
    ('Property catalogue (D15): one row per property CURIE with its widest type, widest maximum and one definition. Every row in Properties must have its property here and may only narrow it. The generator writes one catalogue class per vocabulary (e.g. SchemaProperties) holding these entries; a class property is linked to its entry implicitly when the property is in the class\'s own vocabulary, otherwise by one class-level dependency <Class>_uses_<Vocabulary>Properties per class and foreign vocabulary (column Catalogue link in Properties). The property IRI is the catalogue\'s prefix plus the name. Dependencies between properties are not used: EA drops them on import. For schema: properties the sheet shows schema.org\'s declared range and domain; the build computes where CDIF goes beyond them (Range / Domain extension, D24), and each extension needs a rationale, shown as a CDIF-extension note in the documentation.', None),
    ('Profile selection: per profile, which classes and properties are included, with requirement, narrowed cardinality and narrowed value type. A profile may narrow but never widen the Universe. Each row becomes one {redefines} of the Universe property in the profile class (D12, option b): every profile class specializes its Universe class directly; a profile that depends on another (Profiles: Depends on) takes that profile\'s rows, its own rows override, and the merged rows are redefined against the Universe. No multiple inheritance in profiles. Included = no gives a [0..0] redefinition (excluded); a Universe property without a row is inherited, allowed (open world) but not documented or constrained by the profile.', None),
    ('Rules: constraints that are not a single-property fact (conditions, groups, subtype-specific restrictions).', None),
    ('Value-type scan: every property in the seven JSON Schemas with more than one value branch, reduced to model terms (union, superclass + rule, embedding only), with proposed union names. Read-only input for filling Unions.', None),
    ('Checks: number of rows with problems per sheet.', None),
    ('Lists: controlled values for the dropdowns.', None),
    ('', None),
    ('Conventions', 'h'),
    ('Cardinality: Min is a number; Max is a number or *. Value type: a class or union from Classes, or a primitive from Lists. Embedding: embedded, reference (by @id), either, or n/a for primitives and unions (embedding of union alternatives is set in Unions).', None),
    ('Rule expressions use the grammar of the IG template: @type contains X · X present / absent · X has value V · and / or / ( ) · some item of X where … · every item of X where … ; effects: X requirement required|forbidden · X cardinality m..n · X values restricted to A, B.', None),
    ('XMI identifiers (D42): xmi:id = XMI prefix "." qualified name ("." separated), with fixed suffixes for unnamed elements (.generalization, .ownedEnd, .ownedComment, .lowerValue, .upperValue, .defaultValue), e.g. cdi.DataStructure.hasPrimaryKey; xmi:uuid = XMI namespace IRI + "#" + xmi:id (also the referenceable URI). Every package has a unique XMI prefix: vocabularies and reserved packages in Namespaces, profile packages use the profile ID (cdifCore) with XMI namespace https://w3id.org/cdif/<ID>/xmi/. XMI namespaces are unversioned. RDF IRIs follow D10/D15/D40/D41, not the XMI ids.', None),
    ('Documentation (D43): definitions, examples and explanatory notes are not in this workbook. They live in rST files docs/<XMI prefix>/<Name>.rst, one per class and per catalogue class (e.g. docs/cdi/DataStructure.rst, docs/cdif/CdifProperties.rst): title = name (=); sections Definition, Examples, Explanatory notes (-); Properties (-) with one section per property (~) and its own Definition/Examples/Explanatory notes (^). The generator joins them by qualified name (D42) and inserts Source definition from the pinned release (D26); docs_tools/check_docs.py reports elements without text and text without elements. Source definition stays here as a computed preview.', None),
    ('Naming (D41): UML names are identifiers (^[A-Za-z][A-Za-z0-9]*$); underscores only in relationship names (associations <Source>_<role>_<Target>, dependencies <Client>_rdfType|uses|coType|valuesFrom_<Supplier>, a vocabulary prefix joined without separator, e.g. SchemaPropertyValue). Property keys camelCase (cdif:hasDataStructureComponent). A serialized key that is not an identifier comes from the package\'s KeyInformation data type (schema: queryInput = \'query-input\'). Rule attributes in RuleInformation are named rule + ID without hyphens (ruleDS06).', None),
    ('Extended by D22: not ( … ) · X matches pattern R · X has exactly n items where … · profiles A and B composed · paths P/Q and (inverse of P) · this (the node being checked) · every value of P is a value of Q · count of P equals count of Q · P equals Q · P disjoint with Q · X unique per language. Rules live in the model as RuleInformation attributes of the owning package (D22 A″); Enforced in is computed from the constructs used (path comparisons, inverse, this, unique per language and warnings are SHACL only).', None),
    ('', None),
    ('Workflow', 'h'),
    ('Edit this workbook (LibreOffice, Excel or Google Sheets). For version control, export each data sheet as UTF-8 CSV into the repository; the generator imports the CSVs and re-runs all checks, because CSV does not keep the dropdowns and formulas.', None),
    ('Keep Max and other code-like columns formatted as text so that no value is converted automatically.', None),
    ('Divergences (decision D01): the IG is the source for building the model; the JSON Schema and SHACL review it. For each difference, record the IG wording in "IG text (as found)", the schema wording in "Schema text (as found)" and the difference in "Issue / divergence". Decide it in the row (Status decided or dropped, outcome in "Resolution"), or, for a structural question, through a row in the decision sheet named in "Decision refs". Generated IG field tables carry the outcome; "Resolution" says when the IG prose needs a manual edit.', None),
]
for i, (t, kind) in enumerate(TXT, 1):
    c = readme.cell(row=i, column=1, value=t)
    c.font = Font(name=F, size=14 if kind == 'title' else 10, bold=kind in ('title', 'h'))
    c.alignment = Alignment(wrap_text=True, vertical='top')
readme.column_dimensions['A'].width = 120

ws_p = sheet('Profiles', ['ID', 'Title', 'Version', 'conformsTo', 'Depends on', 'Status'], PROFILES, 30,
             widths=[22, 26, 9, 44, 44, 10])
ws_n = sheet('Namespaces', ['Prefix', 'Namespace IRI', 'XMI prefix', 'XMI namespace IRI', 'Source release', 'Status', 'Notes'], NS, 60, widths=[12, 44, 12, 38, 44, 10, 60],
             notes={'Prefix': 'PackageInformation.rdfNamespacePrefix (D31). Empty Namespace IRI = package without RDF namespace.',
                    'Namespace IRI': 'PackageInformation.rdfNamespaceUri (D31).',
                    'XMI prefix': 'PackageInformation.xmiNamespacePrefix (D31). The aliases rdfPrefix, rdfNamespace, xmiNamespace and uri are not generated.',
                    'XMI namespace IRI': 'PackageInformation.xmiNamespaceUri (D31): the package identity in the XMI, separate from the RDF namespace.',
                   'Source release': 'The published release (file and version) of the vocabulary whose definitions the build copies into Source definition (D26). Only final releases; a beta is marked provisional.'})

CLASS_MAX, PROP_MAX, UN_MAX, PS_MAX, RULE_MAX = 400, 800, 300, 1500, 300
cl_cols = ['Class', 'Kind', 'Abstract', 'Specializes', 'Type values', 'Type match', 'Co-types', 'Identity', 'Source IG', 'Basis', 'Status', 'Decision refs', 'Description', 'Source definition', 'Examples', 'Explanatory notes', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check']
cl_notes = {
    'Class': 'CURIE, e.g. cdi:WideDataStructure. Prefix must be in Namespaces.',
    'Kind': 'class, union (see Unions) or enumeration.',
    'Abstract': 'yes = never instantiated directly; no Type values.',
    'Specializes': 'Superclass (CURIE). Unions have none (rule U4).',
    'Source definition': 'Computed by the build (D26) from the pinned release in Namespaces: Source release, with the link to the original. Published on the same page as the CDIF definition. Recomputed on each build.',
    'Examples': 'Published as the section Examples (D26).',
    'Explanatory notes': 'Published as the section Explanatory notes (D26): CDIF deviations from the source, usage notes. Working notes go in Notes / Issue, which are never published.',
    'Co-types': 'Classes (CURIEs, comma-separated) whose type an instance of this class may additionally carry (D18). The generator writes one dependency <Class>_coType_<Supplier> per entry: SHACL applies both shapes, JSON Schema adds if/then on @type, Pydantic gets a combined model. A type that every instance carries goes in Type values instead (D40).',
    'Type values': 'The @type value(s) an instance carries, as a JSON array.',
    'Type match': 'contains = @type may hold further values; exact = only these.',
    'Identity': '@id on instances: optional, required or forbidden.',
    'Source IG': 'Provenance (D45): the IG(s) describing this class, as profile IDs, comma-separated. Not membership: which profiles use the class is only in Profile selection.',
    'Basis': 'External class this one corresponds to (schema.org, DCAT, DDI-CDI); becomes a dependency in the model.',
    'Schema text (as found)': 'What the JSON Schema (and SHACL) say, kept for review. Not used for generation.',
    'Resolution': 'What was decided for the divergence, with the D-row if any, and whether the IG prose needs a manual edit. Required when Status = decided or dropped.',
}
CL = [r[:6] + [''] + r[6:] for r in CL]
CL = [r[:13] + [class_src_def([r[0], '', '', '', r[4]]), '', ''] + r[13:] for r in CL]
ws_c = sheet('Classes', cl_cols, CL, CLASS_MAX, calc=('Source definition', 'Check'),
             widths=[32, 10, 9, 28, 34, 10, 30, 10, 20, 18, 10, 10, 44, 50, 36, 44, 44, 54, 54, 40], notes=cl_notes)
pr_cols = ['Class', 'Property', 'Source', 'Source IG', 'Value type', 'Embedding', 'Min', 'Max', 'JSON shape', 'Ordered',
           'Allowed values / vocabulary', 'Pattern / format', 'Basis', 'Range check', 'Rule refs', 'Status', 'Decision refs',
           'Description', 'Source definition', 'Examples', 'Explanatory notes', 'IG text (as found)', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Key', 'Check', 'Catalogue link']
pr_notes = {
    'Source': 'defined-here, or refined = narrows the same property inherited from a superclass.',
    'Source IG': 'Provenance (D45): the IG(s) describing this property on this class, as profile IDs, comma-separated. Not membership (see Profile selection).',
    'Value type': 'Class or union from Classes, or a primitive from Lists.',
    'Embedding': 'embedded, reference (@id), either; n/a for primitives and unions.',
    'Min': 'Loosest minimum across all profiles.',
    'Max': 'Loosest maximum across all profiles: a number or *.',
    'JSON shape': 'scalar, array, or scalar-or-array.',
    'Basis': 'External property this reuses; becomes a dependency in the model.',
    'Range check': 'in-range / extends-range compared with schema:rangeIncludes of Basis; extends-range needs a decision ref.',
    'IG text (as found)': 'Original wording from the guide, kept for review. Not used for generation.',
    'Source definition': 'Computed by the build (D26) from the pinned release in Namespaces: Source release, with the link to the original. Published on the same page as the CDIF definition. Recomputed on each build.',
    'Examples': 'Published as the section Examples (D26).',
    'Explanatory notes': 'Published as the section Explanatory notes (D26): CDIF deviations from the source, usage notes. Working notes go in Notes / Issue, which are never published.',
    'Key': 'Formula: Class|Property, used by Profile selection.',
    'Catalogue link': 'Formula (D15): "implicit" when the property is in the class\'s own vocabulary; otherwise the name of the class-level dependency the generator writes, <Class>_uses_<Vocabulary>Properties.',
    'Schema text (as found)': 'What the JSON Schema (and SHACL) say, kept for review. Not used for generation.',
    'Resolution': 'What was decided for the divergence, with the D-row if any, and whether the IG prose needs a manual edit. Required when Status = decided or dropped.',
}
PROWS = [r[:18] + [src_def(r[1], r[0]), '', ''] + r[18:] for r in PROWS]
ws_pr = sheet('Properties', pr_cols, PROWS, PROP_MAX, calc=('Source definition', 'Key', 'Check', 'Catalogue link'),
              widths=[28, 32, 12, 18, 28, 10, 6, 6, 11, 8, 20, 16, 16, 12, 10, 9, 10, 30, 50, 36, 44, 44, 44, 54, 54, 30, 40, 40], notes=pr_notes)
ws_cat = sheet('Property catalogue', ['Property', 'Widest type', 'Min', 'Max', 'Definition', 'Source definition', 'Examples', 'Explanatory notes',
                'Source range', 'Source domain', 'Range extension', 'Domain extension', 'Extension rationale', 'Used by', 'Status', 'Notes', 'Check'],
                CATALOGUE, CAT_MAX, calc=('Source definition', 'Range extension', 'Domain extension', 'Used by', 'Check'),
                widths=[34, 30, 6, 6, 44, 50, 36, 44, 30, 30, 26, 26, 44, 8, 10, 50, 44],
                notes={'Property': 'CURIE; one row per property. Its prefix gives the vocabulary, i.e. the catalogue class (e.g. schema: -> SchemaProperties) and the property IRI (D15).',
                       'Widest type': 'The widest value type over all classes that use the property (a class, primitive or union, D14). Class properties may only narrow it.',
                       'Min': 'Always 0 in the catalogue; classes and profiles narrow.',
                       'Max': 'Widest maximum; class properties must not exceed it.',
                       'Definition': 'CDIF\'s own definition of the property, if any; generated into the catalogue entry and the rST page. Leave empty to adopt the source definition.',
                       'Source definition': 'Computed by the build (D26) from the pinned release, with the link to the original.',
                       'Examples': 'Published as the section Examples (D26).',
                       'Explanatory notes': 'Published as the section Explanatory notes (D26), e.g. the CDIF deviation from the source.',
                       'Used by': 'Formula: number of rows in Properties that use this property.',
                       'Source range': 'schema:rangeIncludes as published by schema.org (file schemaorg-current-https.jsonld); n/a for other vocabularies.',
                       'Source domain': 'schema:domainIncludes as published by schema.org.',
                       'Range extension': 'Computed by the build (D24): alternatives of the widest type (unions expanded, D14) outside the source range and its subclasses. Primitives compared as String = Text, URI = URL, etc. Recomputed on each build.',
                       'Domain extension': 'Computed by the build (D24): RDF types of the classes using the property (Classes: Type values) outside the source domain and its subclasses; empty when the domain is Thing.',
                       'Extension rationale': 'Why CDIF extends schema.org here; required when Range or Domain extension is not empty. Shown as a CDIF-extension note in the documentation.'})
un_cols = ['Union', 'Alternative', 'Alternative type', 'Embedding', 'Status', 'Notes', 'Check']
ws_u = sheet('Unions', un_cols, UNIONS, UN_MAX, calc=('Check',), widths=[30, 18, 28, 11, 10, 50, 44],
             notes={'Alternative': 'Name of the alternative property (rule U5), e.g. definedTerm, string.',
                    'Alternative type': 'Class, union (nested, U7) or primitive.'})
ps_cols = ['Profile', 'Class', 'Property', 'Included', 'Requirement', 'Min', 'Max', 'Value type', 'Condition', 'Universe min', 'Universe max', 'Universe type', 'Status', 'Notes', 'Check']
ws_ps = sheet('Profile selection', ps_cols, PS, PS_MAX, calc=('Universe min', 'Universe max', 'Universe type', 'Check'),
              widths=[20, 30, 34, 9, 12, 6, 6, 26, 11, 9, 9, 26, 10, 30, 44],
              notes={'Property': 'Leave empty for the row that includes the class itself.',
                     'Min': 'Narrowed minimum in this profile (≥ Universe min).',
                     'Max': 'Narrowed maximum in this profile (≤ Universe max).',
                     'Value type': 'Narrowed value type in this profile; empty = as in the Universe. Must be the Universe type, a subclass of it, or (for a union) a union with a subset of its alternatives. The generator checks conformance and creates the narrowed union class in the profile package (D12).',
                     'Universe type': 'Formula: the value type in Properties, for comparison.',
                     'Condition': 'Rule ID, when Requirement = conditional.'})
# ---------------------------------------------------------------- D22 (1 Dec): complete rule set, A'' + extended grammar
# Columns: ID, Profile, Applies to, Kind, If, Then, Properties (group kinds), Enforced in (computed), Severity, Status,
#          Decision refs, Description, Schema text (as found), Issue / divergence, Resolution
CORE_, DISC_, DD_, DS_, CS_, CL_, MF_ = 'cdifCore', 'cdifDiscovery', 'cdifDataDescription', 'cdifDataStructure', 'cdifConceptScheme', 'cdifCodelist', 'cdifManifest'
def R(i, prof, cls, kind, cond, then, props, sev, status, refs, desc, schema='', issue='', res=''):
    return [i, prof, cls, kind, cond, then, props, '', sev, status, refs, desc, schema, issue, res]
V, W = 'violation', 'warning'
RULES = [
 R('R-CORE-01', CORE_, 'schema:Dataset', 'at-least-one-of', '', '', 'schema:url, schema:distribution', V, 'from IG', 'D22', 'A dataset needs a landing page (url) or at least one distribution.', 'anyOf required url | distribution'),
 R('R-CORE-02', CORE_, 'schema:Dataset', 'at-least-one-of', '', '', 'schema:license, schema:conditionsOfAccess', V, 'from IG', 'D22', 'A dataset needs a licence or conditions of access.', 'anyOf required license | conditionsOfAccess'),
 R('R-CORE-03', CORE_, 'schema:Person', 'at-least-one-of', '', '', 'schema:name, schema:identifier', V, 'from IG', 'D22', 'A person needs a name or an identifier.'),
 R('R-CORE-04', CORE_, 'schema:Organization', 'at-least-one-of', '', '', 'schema:name, schema:identifier', V, 'from IG', 'D22', 'An organization needs a name or an identifier.', '',
   'SHACL (CDIFOrganizationShape) also accepts an @id IRI alone; IG and JSON Schema do not. Under D01 the IG decides: SHACL is corrected on regeneration.'),
 R('R-CORE-05', CORE_, 'schema:DefinedTerm', 'at-least-one-of', '', '', 'schema:name, schema:identifier, schema:termCode', V, 'from IG', 'D22', 'A defined term needs a name, an identifier or a term code.'),
 R('R-CORE-06', CORE_, 'cdif:Identifier', 'at-least-one-of', '', '', 'schema:value, schema:url', V, 'from IG', 'D09, D22', 'An identifier needs a value or a url.'),
 R('R-CORE-07', CORE_, 'schema:MonetaryGrant', 'at-least-one-of', '', '', 'schema:funder, schema:identifier, schema:name', V, 'from IG', 'D22', 'A grant needs a funder, an identifier or a name.', '',
   'SHACL (fundingShape) also accepts schema:description; IG and JSON Schema do not. Under D01 the IG decides: SHACL is corrected on regeneration.'),
 R('R-CORE-08', CORE_, 'schema:Dataset', 'consistency', '', 'schema:subjectOf/dcterms:conformsTo has value "https://w3id.org/cdif/core/1.1"', '', V, 'from IG', 'D22',
   'The catalog record declares conformance to CDIF Core. The same rule for the other profiles is generated from the Profiles sheet (conformsTo).', '',
   'SHACL (CDIFCatalogRecordShape) has this only as a warning; IG and JSON Schema require it. Under D01 the IG decides: violation.'),
 R('R-CORE-09', CORE_, 'schema:Dataset', 'consistency', '', 'every item of schema:subjectOf where (not (schema:additionalType has value dcat:CatalogRecord) or schema:about present)', '', V, 'open', 'D22',
   'schema:subjectOf sits only on the documented resource, never on a catalog record.', '',
   'Only in SHACL (CDIFSubjectOfPlacementShape), not in the IG or the JSON Schema. Adopt?'),
 R('R-CORE-10', CORE_, 'schema:Dataset', 'consistency', '', 'every value of schema:propertyID, schema:additionalType where (it is a string) does not match pattern "^[A-Za-z][A-Za-z0-9+.-]*:\\S+$"', '', W, 'from IG', 'D22',
   'A URI- or CURIE-like value of propertyID or additionalType is written as {"@id": ...}, not as a string.', '',
   'The Core IG (l.73-80) names two SHACL shapes for this (PropertyIDUriShouldBeIRIShape, AdditionalTypeUriShouldBeIRIShape); neither is in the 1.1 SHACL files.'),
 R('R-DISC-01', DISC_, 'schema:Place', 'at-least-one-of', '', '', 'schema:name, schema:identifier, schema:geo, geosparql:hasGeometry', V, 'agreed', 'D22', 'A place needs a name, an identifier, a geo location or a geometry.', 'anyOf required name | identifier | geo | hasGeometry',
   'SHACL (spatialExtentProperty) calls it "Recommended" in its message. The JSON Schema requires it; the IG has no choice statement. Under D01: violation, as in the schema.'),
 R('R-DISC-02', DISC_, 'schema:GeoShape', 'at-least-one-of', '', '', 'schema:box, schema:line', V, 'from IG', 'D22', 'A GeoShape needs a box or a line.'),
 R('R-DISC-03', DISC_, 'time:ProperInterval', 'mutually-exclusive', '', '', '(time:intervalStartedBy or time:intervalFinishedBy), (time:hasBeginning or time:hasEnd)', V, 'decided', 'D05, D22', 'An interval is bounded either by eras or by numeric positions, not both.'),
 R('R-DISC-04', DISC_, 'time:ProperInterval', 'at-least-one-of', '', '', 'time:intervalStartedBy, time:intervalFinishedBy, time:hasBeginning, time:hasEnd', V, 'decided', 'D05, D22', 'An interval has at least one bound.'),
 R('R-DD-01', DD_, 'schema:Dataset', 'conditional', 'schema:subjectOf/dcterms:conformsTo has value "https://w3id.org/cdif/data_description/1.1"', 'schema:variableMeasured cardinality 1..*', '', V, 'from IG', 'D22',
   'A record declaring Data Description conformance describes at least one variable.', 'if variableMeasured present then conformsTo contains data_description/1.1',
   'The JSON Schema has the rule the other way round (variableMeasured present -> must declare Data Description conformance), which would hit Discovery records using variableMeasured. IG and SHACL go from conformance to variableMeasured; under D01 that direction.'),
 R('R-DD-02', DD_, 'cdi:InstanceVariable', 'conditional', 'cdif:isDefinedBy_RepresentedVariable present',
   'cdif:takesSubstantiveValuesFrom, cdif:takesSentinelValuesFrom, cdif:hasIntendedDataType, cdif:describedUnitOfMeasure, cdif:unitOfMeasureKind, cdif:measures, cdif:externalDefinition, cdif:uses_Concept, cdif:definition requirement forbidden', '', V, 'agreed', 'D22',
   'When an instance variable points to its represented variable, the represented-variable properties live there and are not repeated.', 'if isDefinedBy_RepresentedVariable then the nine properties false'),
 R('R-DD-03', DD_, 'cdi:InstanceVariable', 'conditional', 'cdif:role has value "Attribute"', 'cdif:qualifies requirement required', '', V, 'open', 'D22',
   'An attribute variable says which variable it qualifies.', '', 'Only in SHACL (QualifiesRequiredForAttributeShape), not in the IG or the JSON Schema. Adopt?'),
 R('R-DD-04', DD_, 'cdi:InstanceVariable', 'conditional', 'not (cdif:role has value "Attribute")', 'cdif:qualifies requirement forbidden', '', W, 'open', 'D22',
   'qualifies is used only on attribute variables.', '', 'Only in SHACL (QualifiesNotAllowedWithoutAttributeShape). Adopt?'),
 R('R-DD-05', DD_, 'schema:Dataset', 'consistency', '', 'every value of schema:variableMeasured/cdif:qualifies is a value of schema:variableMeasured', '', W, 'open', 'D22',
   'A qualified variable is one of the same dataset\'s variables.', '', 'Only in SHACL (QualifiesCoherenceShape, sh:sparql). Adopt?'),
 R('R-DD-06', DD_, 'cdi:SubstantiveValueDomain', 'at-least-one-of', '', '', 'cdif:takesValuesFrom, cdif:recommendedDataType', V, 'agreed', 'D22', 'A substantive value domain names its codes or a recommended data type.', 'anyOf required takesValuesFrom | recommendedDataType'),
 R('R-DD-07', DD_, 'cdi:SentinelValueDomain', 'at-least-one-of', '', '', 'cdif:takesValuesFrom, cdif:recommendedDataType', V, 'agreed', 'D22', 'A sentinel value domain names its codes or a recommended data type.', 'anyOf required takesValuesFrom | recommendedDataType'),
 R('R-DD-08', DD_, 'schema:Dataset', 'consistency', '', 'every item of cdif:statistics where (cdif:appliesTo absent and cdif:indexedBy absent)', '', V, 'open', 'D22',
   'Statistics attached to the dataset are dataset-level aggregates.', '', 'Only in SHACL (datasetScopeStatisticsShape). Adopt?'),
 R('R-DD-09', DD_, 'schema:Dataset', 'conditional', 'profiles cdifDiscovery and cdifDataDescription composed', 'every item of schema:variableMeasured where (@type contains cdi:InstanceVariable and @type contains schema:PropertyValue)', '', V, 'decided', 'D18, D22',
   'In a record composing Discovery and Data Description, each variable is typed both ways.'),
 R('R-DS-01', DS_, 'schema:Dataset', 'conditional', 'schema:subjectOf/dcterms:conformsTo has value "https://w3id.org/cdif/data_structure/1.1"', 'some item of schema:distribution where (@type contains schema:DataDownload and cdif:isStructuredBy present)', '', V, 'from IG', 'D22',
   'A record declaring the profile has at least one DataDownload linked to a data structure.'),
 R('R-DS-02', DS_, 'cdi:DimensionalDataStructure', 'restrict-values', '', 'cdif:has_DataStructureComponent values restricted to cdi:DimensionComponent, cdi:MeasureComponent, cdi:AttributeComponent', '', V, 'from IG', 'D22', 'Component kinds of a dimensional structure (DDI-CDI class definition).', '', '',
   ''),
 R('R-DS-03', DS_, 'cdi:LongDataStructure', 'restrict-values', '', 'cdif:has_DataStructureComponent values restricted to cdi:IdentifierComponent, cdi:VariableDescriptorComponent, cdi:VariableValueComponent, cdi:AttributeComponent', '', V, 'from IG', 'D22', 'Component kinds of a long structure (DDI-CDI class definition).'),
 R('R-DS-04', DS_, 'cdi:WideDataStructure', 'restrict-values', '', 'cdif:has_DataStructureComponent values restricted to cdi:IdentifierComponent, cdi:MeasureComponent, cdi:AttributeComponent', '', V, 'from IG', 'D22', 'Component kinds of a wide structure (DDI-CDI class definition).'),
 R('R-DS-05', DS_, 'cdi:DataStructure', 'at-least-one-of', '', '', 'cdif:has_DataStructureComponent, cdif:has_PrimaryKey, cdif:has_ForeignKey', V, 'open', 'D22',
   'Proposed from the JSON Schema.', 'anyOf required has_DataStructureComponent | has_ForeignKey | has_PrimaryKey',
   'Conflicts with has_DataStructureComponent 1..* in the IG (SHACL inlineStructureShape follows the schema). Proposal: follow the IG and drop this rule.'),
 R('R-DS-06', DS_, 'cdi:DimensionalDataStructure', 'consistency', '', 'every value of cdif:uses_DimensionGroup/cdif:has_DimensionComponent is a value of cdif:has_DataStructureComponent', '', W, 'decided', 'D06, D22',
   'Every dimension of a used DimensionGroup also appears in the structure\'s components.'),
 R('R-DS-07', DS_, 'cdi:LongDataStructure', 'consistency', '', 'cdif:has_DataStructureComponent has exactly 1 item where (@type contains cdi:VariableDescriptorComponent) and cdif:has_DataStructureComponent has exactly 1 item where (@type contains cdi:VariableValueComponent)', '', V, 'open', 'D22',
   'A long structure has exactly one variable descriptor and one variable value component.', '',
   'Only in Review Report 1 (from the meaning of long data in DDI-CDI), not in the CDIF IG, schema or SHACL. Keep or drop?'),
 R('R-DS-08', DS_, 'cdif:ForeignKey', 'consistency', '', 'count of cdif:isComposedOf equals count of cdif:references/cdif:isComposedOf', '', W, 'decided', 'D02, D04, D22',
   'A foreign key has as many members as the primary key it references.', '', 'A primary key in another dataset can be checked only by SHACL with both graphs loaded.'),
 R('R-DS-09', DS_, 'cdi:RepresentedVariable', 'mutually-exclusive', '', '', 'cdif:definition, cdif:externalDefinition', V, 'from IG', 'D22', 'A represented variable has a definition or an external definition, not both.', '', 'Stated in IG prose only (l.470, l.755); not in schema or SHACL.'),
 R('R-DS-10', DS_, 'cdi:VariableDescriptorComponent', 'consistency', '', 'every value of cdif:refersTo is a value of (inverse of cdif:has_DataStructureComponent)/cdif:has_DataStructureComponent', '', W, 'open', 'D11, D22',
   'The value component a descriptor refers to belongs to the same structure.', '', 'Not in the sources; proposed with D22 (follows from D11, refersTo [1]). Without it refersTo may point into another structure.'),
 R('R-CS-01', CS_, 'skos:ConceptScheme', 'at-least-one-of', '', '', 'schema:license, schema:conditionsOfAccess', V, 'from IG', 'D22', 'A concept scheme or codelist needs a licence or conditions of access (Codelist inherits it).'),
 R('R-CS-02', CS_, 'skos:Concept', 'consistency', '', '(inverse of skos:broader) equals skos:narrower', '', V, 'from IG', 'D22',
   'broader and narrower are both written out and agree (SKOS: narrower owl:inverseOf broader).', 'narrower items require broader',
   'Needs the D22 grammar extensions (inverse of, equals); SHACL Core: [sh:path [sh:inversePath skos:broader]; sh:equals skos:narrower]. The JSON Schema checks only that an inline child has some broader.'),
 R('R-CS-03', CS_, 'skos:Concept', 'consistency', '', 'skos:broader disjoint with this', '', V, 'open', 'D22',
   'A concept is not its own broader concept.', '', 'Only in SHACL (conceptBroaderNotSelfShape, sh:sparql). CDIF addition: SKOS does not declare broader irreflexive. Needs "this" (D22). Adopt?'),
 R('R-CS-04', CS_, 'skos:Concept', 'consistency', '', 'skos:prefLabel unique per language', '', W, 'decided', 'D25, D22', 'At most one prefLabel per language (SKOS integrity condition S14).'),
 R('R-MF-01', MF_, 'schema:DataDownload', 'conditional', '@type contains schema:Collection', 'schema:hasPart cardinality 1..*', '', V, 'from IG', 'D18, D22', 'A bundle distribution lists its member files.'),
 R('R-MF-02', MF_, 'schema:DataDownload', 'consistency', '', 'every item of schema:hasPart where (@type contains schema:MediaObject and not (@type contains schema:DataDownload))', '', V, 'from IG', 'D22',
   'A file inside an archive is a MediaObject and not independently retrievable.'),
]
for r in RULES:
    if r[0] in ('R-DS-02', 'R-DS-03', 'R-DS-04'):
        r[13] = 'JSON Schema can check the kinds of inline components only (an @id reference shows no type); SHACL checks all.'
RULES = [[d41(x) if i in (4, 5, 6, 11) else x for i, x in enumerate(r)] for r in RULES]
RULE_RES = 'D22 (1 Dec): adopted as written in the extended grammar.'
for r in RULES:
    if r[9] in ('decided',) and not r[14]:
        r[14] = RULE_RES

ru_cols = ['ID', 'Profile', 'Applies to', 'Kind', 'If', 'Then', 'Properties (group kinds)', 'Enforced in', 'Severity', 'Status', 'Decision refs', 'Description', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check']
ws_r = sheet('Rules', ru_cols, RULES, RULE_MAX, calc=('Enforced in', 'Check'), notes={k: pr_notes[k] for k in ('Schema text (as found)', 'Resolution')}, widths=[11, 18, 28, 15, 36, 50, 36, 18, 10, 9, 12, 40, 36, 50, 40, 34],
             )
ws_r['H1'].comment = Comment('Computed (D22): shacl if the rule is a warning or uses a path comparison, inverse, this or unique per language; otherwise schema, shacl, pydantic.', 'CDIF')
ws_r['B1'].comment = Comment('Profile that owns the rule (D22: RuleInformation in that profile package); empty = Universe.', 'CDIF')
import json as _json
KIND = {'union': 'union', 'superclass + restrict-values rule': 'superclass + rule',
        'single type': 'no union: one type', 'reference only': 'no union: reference only', 'needs review': 'needs review'}
SCAN = [[KIND[r['kind']], r['property'], r['owners'], r['profiles'], r['alternatives'], r['embedding'], r['shape'],
         r['union'], r['named'], r['notes']] for r in _json.load(open('/home/claude/ig-template/union_scan.json'))]
ws_s = sheet('Value-type scan', ['Result', 'Property', 'Owner class(es)', 'Profiles (schemas)', 'Alternatives after reduction',
             'Embedding', 'JSON shape', 'Proposed union', 'Named def in schema', 'Notes'], SCAN, len(SCAN) + 1,
             widths=[20, 30, 36, 40, 52, 10, 15, 34, 26, 60],
             notes={'Result': 'union: genuine alternatives remain. superclass + rule: all alternatives share a superclass. no union: the extra schema branches were only @id references or array/scalar variants. needs review: anonymous object branches.',
                    'Alternatives after reduction': 'Schema branches with @id-only references, array/scalar duplicates and constraint-only branches removed.',
                    'Embedding': 'either = the schema also accepts a bare {"@id"} reference.',
                    'Owner class(es)': '(inferred) = the schema adds the property without an @type on the owner; owner derived from the path.',
                    'Notes': 'INCONSISTENT = the same class has different value types in different schemas.'})
ws_k = wb.create_sheet('Checks')
ws_l = wb.create_sheet('Lists')

for c, (name, vals) in enumerate(LISTS.items(), 1):
    L = ws_l.cell(row=1, column=c).column_letter
    LCOL[name] = L
    h = ws_l.cell(row=1, column=c, value=name)
    h.font = Font(name=F, bold=True, color='FFFFFF', size=10); h.fill = HDR_FILL
    for r, v in enumerate(vals, 2):
        ws_l.cell(row=r, column=c, value=v).font = Font(name=F, size=10)
    ws_l.column_dimensions[L].width = 18
PR = f'Lists!${LCOL["Primitive"]}$2:${LCOL["Primitive"]}${len(PRIMS)+1}'

# ---------------------------------------------------------------- validations
for h, l in [('Kind', 'Kind'), ('Abstract', 'YesNo'), ('Type match', 'TypeMatch'), ('Identity', 'Identity'), ('Status', 'Status')]:
    dv_list(ws_c, h, l, CLASS_MAX)
for h, l in [('Source', 'Source'), ('Embedding', 'Embedding'), ('JSON shape', 'JSONShape'), ('Ordered', 'YesNo'), ('Range check', 'RangeCheck'), ('Status', 'Status')]:
    dv_list(ws_pr, h, l, PROP_MAX)
for h, l in [('Embedding', 'Embedding'), ('Status', 'Status')]:
    dv_list(ws_u, h, l, UN_MAX)
for h, l in [('Included', 'YesNo'), ('Requirement', 'Requirement'), ('Status', 'Status')]:
    dv_list(ws_ps, h, l, PS_MAX)
for h, l in [('Kind', 'RuleKind'), ('Severity', 'Severity'), ('Status', 'Status')]:
    dv_list(ws_r, h, l, RULE_MAX)
dv_list(ws_p, 'Status', 'Status', 30); dv_list(ws_n, 'Status', 'Status', 60); dv_list(ws_cat, 'Status', 'Status', CAT_MAX)
for ws, mx in [(ws_ps, PS_MAX)]:
    dv = DataValidation(type='list', formula1="=Profiles!$A$2:$A$30", allow_blank=True, showErrorMessage=True,
                        errorTitle='Unknown profile', error='Choose a profile ID from the Profiles sheet.')
    c = col(ws, 'Profile'); dv.add(f'{c}2:{c}{mx}'); ws.add_data_validation(dv)
# Source IG (D45) may list several IGs: no dropdown; the generator checks the IDs.
for ws, mx in [(ws_pr, PROP_MAX), (ws_ps, PS_MAX)]:
    mi, ma = col(ws, 'Min'), col(ws, 'Max')
    d1 = DataValidation(type='whole', operator='greaterThanOrEqual', formula1='0', allow_blank=True,
                        showErrorMessage=True, error='Min must be a whole number ≥ 0.')
    d1.add(f'{mi}2:{mi}{mx}'); ws.add_data_validation(d1)
    d2 = DataValidation(type='custom', formula1=f'OR({ma}2="*",AND(ISNUMBER({ma}2),{ma}2>=1))', allow_blank=True,
                        showErrorMessage=True, error='Max must be * or a whole number ≥ 1.')
    d2.add(f'{ma}2:{ma}{mx}'); ws.add_data_validation(d2)
    for r in range(2, mx + 1):
        ws[f'{mi}{r}'].number_format = '0'
        ws[f'{ma}{r}'].number_format = 'General'

# ---------------------------------------------------------------- formulas
CLA = f'Classes!$A$2:$A${CLASS_MAX}'
CATA = f"'Property catalogue'!$A$2:$A${CAT_MAX}"
CATD = f"'Property catalogue'!$D$2:$D${CAT_MAX}"
CLB = f'Classes!$B$2:$B${CLASS_MAX}'
NSA = 'Namespaces!$A$2:$A$60'
def prefix_bad(ref):
    return f'ISNA(MATCH(LEFT({ref},FIND(":",{ref}&":")-1),{NSA},0))'

for r in range(2, CLASS_MAX + 1):
    ws_c[f'T{r}'] = (f'=IF(A{r}="","",'
        f'IF(COUNTIF($A$2:$A${CLASS_MAX},A{r})>1,"duplicate class; ","")'
        f'&IF({prefix_bad(f"A{r}")},"prefix not in Namespaces; ","")'
        f'&IF(B{r}="","kind missing; ","")'
        f'&IF(AND(D{r}<>"",COUNTIF($A$2:$A${CLASS_MAX},D{r})=0),"superclass not in Classes; ","")'
        f'&IF(AND(B{r}="class",C{r}<>"yes",E{r}=""),"type values missing; ","")'
        f'&IF(AND(C{r}="yes",E{r}<>""),"abstract class with type values; ","")'
        f'&IF(AND(B{r}="union",D{r}<>""),"union must not specialize (U4); ","")'
        f'&IF(AND(B{r}="union",COUNTIF(Unions!$A$2:$A${UN_MAX},A{r})=0),"union has no alternatives; ","")'
        f'&IF(AND(G{r}<>"",B{r}<>"class"),"co-types only on classes; ","")'
        f'&IF(AND(G{r}<>"",ISERROR(FIND(",",G{r})),COUNTIF($A$2:$A${CLASS_MAX},G{r})=0),"co-type not in Classes; ","")'
        f'&IF(AND(G{r}<>"",G{r}=A{r}),"co-type is the class itself; ","")'
        f'&IF(I{r}="","defined-in profile missing; ","")'
        f'&IF(AND(OR(K{r}="decided",K{r}="dropped"),S{r}=""),"decided without a resolution; ",""))')

def is_union(ref):
    return f'COUNTIFS({CLA},{ref},{CLB},"union")>0'
def is_prim(ref):
    return f'COUNTIF({PR},{ref})>0'
for r in range(2, PROP_MAX + 1):
    ws_pr[f'Z{r}'] = f'=IF(B{r}="","",A{r}&"|"&B{r})'
    ws_pr[f'AA{r}'] = (f'=IF(B{r}="","",'
        f'IF(COUNTIF({CLA},A{r})=0,"class not in Classes; ","")'
        f'&IF(COUNTIF($Z$2:$Z${PROP_MAX},Z{r})>1,"duplicate property; ","")'
        f'&IF({prefix_bad(f"B{r}")},"prefix not in Namespaces; ","")'
        f'&IF(COUNTIF({CLA},E{r})+COUNTIF({PR},E{r})=0,"value type not defined; ","")'
        f'&IF(AND(OR({is_prim(f"E{r}")},{is_union(f"E{r}")}),F{r}<>"n/a"),"embedding must be n/a for primitives and unions; ","")'
        f'&IF(AND(NOT({is_prim(f"E{r}")}),NOT({is_union(f"E{r}")}),OR(F{r}="",F{r}="n/a")),"embedding missing; ","")'
        f'&IF(OR(G{r}="",H{r}=""),"cardinality missing; ",IF(AND(H{r}<>"*",N(H{r})<N(G{r})),"min > max; ",""))'
        f'&IF(AND(H{r}="*",I{r}="scalar"),"max * needs array shape; ","")'
        f'&IF(AND(H{r}=1,I{r}="array"),"array shape with max 1; ","")'
        f'&IF(AND(J{r}="yes",H{r}=1),"ordered with max 1; ","")'
        f'&IF(AND(C{r}="refined",COUNTIFS($B$2:$B${PROP_MAX},B{r},$C$2:$C${PROP_MAX},"defined-here")=0),"refined property has no definition to refine; ","")'
        f'&IF(AND(N{r}="extends-range",Q{r}=""),"extends-range needs a decision ref; ","")'
        f'&IF(AND(O{r}<>"",COUNTIF(Rules!$A$2:$A${RULE_MAX},O{r})=0),"rule not in Rules; ","")'
        f'&IF(AND(P{r}="open",X{r}=""),"open without an issue; ","")'
        f'&IF(AND(OR(P{r}="decided",P{r}="dropped"),Y{r}=""),"decided without a resolution; ","")'
        f'&IF(P{r}="dropped","",IF(ISNA(MATCH(B{r},{CATA},0)),"property not in Property catalogue; ",'
            f'IF(AND(H{r}<>"",INDEX({CATD},MATCH(B{r},{CATA},0))<>"*",OR(H{r}="*",N(H{r})>N(INDEX({CATD},MATCH(B{r},{CATA},0))))),"max above catalogue max; ",""))))')
    ws_pr[f'AB{r}'] = (f'=IF(OR(B{r}="",ISERROR(FIND(":",A{r})),ISERROR(FIND(":",B{r}))),"",'
        f'IF(LEFT(B{r},FIND(":",B{r}))=LEFT(A{r},FIND(":",A{r})),"implicit",'
        f'MID(A{r},FIND(":",A{r})+1,99)&"_uses_"&UPPER(LEFT(B{r},1))&MID(B{r},2,FIND(":",B{r})-2)&"Properties"))')

for r in range(2, CAT_MAX + 1):
    ws_cat[f'N{r}'] = f'=IF(A{r}="","",COUNTIF(Properties!$B$2:$B${PROP_MAX},A{r}))'
    ws_cat[f'Q{r}'] = (f'=IF(A{r}="","",'
        f'IF(COUNTIF($A$2:$A${CAT_MAX},A{r})>1,"duplicate property; ","")'
        f'&IF({prefix_bad(f"A{r}")},"prefix not in Namespaces; ","")'
        f'&IF(N{r}=0,"not used by any class; ","")'
        f'&IF(B{r}="",IF(O{r}="open","","widest type missing; "),IF(COUNTIF({CLA},B{r})+COUNTIF({PR},B{r})=0,"widest type not defined; ",""))'
        f'&IF(D{r}="","max missing; ","")'
        f'&IF(I{r}="(not in schema.org)","schema: property not in schema.org; ","")'
        f'&IF(AND(OR(K{r}<>"",L{r}<>""),M{r}=""),"extension without rationale; ","")'
        f'&IF(AND(O{r}="open",P{r}=""),"open without a note; ",""))')

STRINGISH = ['String', 'URI', 'Date', 'DateTime']
for r in range(2, UN_MAX + 1):
    cnt = '+'.join(f'COUNTIFS($A$2:$A${UN_MAX},A{r},$C$2:$C${UN_MAX},"{s}")' for s in STRINGISH)
    ws_u[f'G{r}'] = (f'=IF(A{r}="","",'
        f'IF(COUNTIFS({CLA},A{r},{CLB},"union")=0,"union not in Classes as kind union; ","")'
        f'&IF(COUNTIFS($A$2:$A${UN_MAX},A{r},$B$2:$B${UN_MAX},B{r})>1,"duplicate alternative name; ","")'
        f'&IF(COUNTIF({CLA},C{r})+COUNTIF({PR},C{r})=0,"type not defined; ","")'
        f'&IF(COUNTIFS($A$2:$A${UN_MAX},A{r},$C$2:$C${UN_MAX},C{r})>1,"same type twice; ","")'
        f'&IF({cnt}>1,"more than one string-typed alternative (U8); ","")'
        f'&IF(AND(OR({is_prim(f"C{r}")},{is_union(f"C{r}")}),D{r}<>"n/a"),"embedding must be n/a for primitives and nested unions; ","")'
        f'&IF(AND(NOT({is_prim(f"C{r}")}),NOT({is_union(f"C{r}")}),OR(D{r}="",D{r}="n/a")),"embedding missing; ",""))')

PK = f'Properties!$Z$2:$Z${PROP_MAX}'

for r in range(2, PS_MAX + 1):
    ws_ps[f'J{r}'] = f'=IF(C{r}="","",IFERROR(INDEX(Properties!$G$2:$G${PROP_MAX},MATCH(B{r}&"|"&C{r},{PK},0)),"?"))'
    ws_ps[f'K{r}'] = f'=IF(C{r}="","",IFERROR(INDEX(Properties!$H$2:$H${PROP_MAX},MATCH(B{r}&"|"&C{r},{PK},0)),"?"))'
    ws_ps[f'L{r}'] = f'=IF(C{r}="","",IFERROR(INDEX(Properties!$E$2:$E${PROP_MAX},MATCH(B{r}&"|"&C{r},{PK},0)),"?"))'
    ws_ps[f'O{r}'] = (f'=IF(B{r}="","",'
        f'IF(COUNTIF(Profiles!$A$2:$A$30,A{r})=0,"unknown profile; ","")'
        f'&IF(COUNTIFS($A$2:$A${PS_MAX},A{r},$B$2:$B${PS_MAX},B{r},$C$2:$C${PS_MAX},C{r})>1,"duplicate row; ","")'
        f'&IF(D{r}="","included missing; ","")'
        f'&IF(C{r}="",IF(COUNTIF({CLA},B{r})=0,"class not in Classes; ","")&IF(H{r}<>"","value type on a class row; ",""),'
            f'IF(ISNA(MATCH(B{r}&"|"&C{r},{PK},0)),"property not in Properties; ",'
            f'IF(D{r}="no","",'
              f'IF(COUNTIFS($A$2:$A${PS_MAX},A{r},$B$2:$B${PS_MAX},B{r},$C$2:$C${PS_MAX},"",$D$2:$D${PS_MAX},"yes")=0,"class not selected in this profile; ","")'
              f'&IF(OR(E{r}="",F{r}="",G{r}=""),"requirement or cardinality missing; ",'
                f'IF(N(F{r})<N(J{r}),"min below Universe (widening); ","")'
                f'&IF(AND(K{r}<>"*",OR(G{r}="*",N(G{r})>N(K{r}))),"max above Universe (widening); ","")'
                f'&IF(AND(G{r}<>"*",N(G{r})<N(F{r})),"min > max; ","")'
                f'&IF(AND(E{r}="required",N(F{r})<1),"required needs min ≥ 1; ","")'
                f'&IF(AND(E{r}<>"required",N(F{r})>0),"min > 0 needs requirement required; ","")'
                f'&IF(AND(E{r}="conditional",I{r}=""),"condition missing; ",""))'
              f'&IF(AND(H{r}<>"",H{r}<>L{r},COUNTIF({CLA},H{r})=0,COUNTIF(Unions!$A$2:$A${UN_MAX},H{r})=0),"value type not in Classes or Unions; ","")'
              f'&IF(AND(I{r}<>"",COUNTIF(Rules!$A$2:$A${RULE_MAX},I{r})=0),"rule not in Rules; ",""))'
        f')))')

for r in range(2, RULE_MAX + 1):
    _x = f'E{r}&" "&F{r}&" "&G{r}'
    ws_r[f'H{r}'] = (f'=IF(A{r}="","",IF(OR(I{r}="warning",ISNUMBER(SEARCH("is a value of",{_x})),ISNUMBER(SEARCH("count of",{_x})),'
        f'ISNUMBER(SEARCH(" equals ",{_x})),ISNUMBER(SEARCH("disjoint with",{_x})),ISNUMBER(SEARCH("inverse of",{_x})),'
        f'ISNUMBER(SEARCH(" this",{_x})),ISNUMBER(SEARCH("unique per language",{_x}))),"shacl","schema, shacl, pydantic"))')
    ws_r[f'P{r}'] = (f'=IF(A{r}="","",'
        f'IF(COUNTIF($A$2:$A${RULE_MAX},A{r})>1,"duplicate rule ID; ","")'
        f'&IF(AND(B{r}<>"",COUNTIF(Profiles!$A$2:$A$30,B{r})=0),"unknown profile; ","")'
        f'&IF(AND(COUNTIF({CLA},C{r})=0,OR(B{r}="",COUNTIF(\'Profile selection\'!$A$2:$A${PS_MAX},B{r})>0)),"applies-to class not in Classes; ","")'
        f'&IF(D{r}="","kind missing; ","")'
        f'&IF(AND(OR(D{r}="conditional",D{r}="restrict-values",D{r}="consistency"),F{r}=""),"then missing; ","")'
        f'&IF(AND(OR(D{r}="at-least-one-of",D{r}="exactly-one-of",D{r}="mutually-exclusive"),G{r}=""),"properties missing; ","")'
        f'&IF(AND(D{r}="conditional",E{r}=""),"if missing; ","")'
        f'&IF(I{r}="","severity missing; ","")'
        f'&IF(AND(OR(J{r}="decided",J{r}="dropped"),O{r}=""),"decided without a resolution; ",""))')

# Checks sheet
ws_k['A1'] = 'Sheet'; ws_k['B1'] = 'Rows with problems'; ws_k['C1'] = 'Rows'; ws_k['D1'] = 'Open rows'
for c in 'ABCD':
    ws_k[f'{c}1'].font = Font(name=F, bold=True, color='FFFFFF', size=10); ws_k[f'{c}1'].fill = HDR_FILL
CHK = [('Classes', 'T', 'A', 'K', CLASS_MAX), ('Properties', 'AA', 'B', 'P', PROP_MAX), ('Unions', 'G', 'A', 'E', UN_MAX),
       ("'Profile selection'", 'O', 'B', 'M', PS_MAX), ('Rules', 'P', 'A', 'J', RULE_MAX),
       ("'Property catalogue'", 'Q', 'A', 'O', CAT_MAX)]
for i, (s, cc, kc, sc, mx) in enumerate(CHK, 2):
    ws_k[f'A{i}'] = s.strip("'")
    ws_k[f'B{i}'] = f'=SUMPRODUCT(--(LEN({s}!${cc}$2:${cc}${mx})>0))'
    ws_k[f'C{i}'] = f'=COUNTA({s}!${kc}$2:${kc}${mx})'
    ws_k[f'D{i}'] = f'=COUNTIF({s}!${sc}$2:${sc}${mx},"open")'
n = len(CHK) + 2
ws_k[f'A{n}'] = 'Total'
for c in 'BCD':
    ws_k[f'{c}{n}'] = f'=SUM({c}2:{c}{n-1})'
for row in ws_k.iter_rows(min_row=2, max_row=n):
    for cell in row:
        cell.font = Font(name=F, size=10, bold=(cell.row == n))
ws_k.column_dimensions['A'].width = 20
for c in 'BCD':
    ws_k.column_dimensions[c].width = 18

for ws, h, mx in [(ws_c, 'Check', CLASS_MAX), (ws_pr, 'Check', PROP_MAX), (ws_u, 'Check', UN_MAX), (ws_ps, 'Check', PS_MAX), (ws_r, 'Check', RULE_MAX), (ws_cat, 'Check', CAT_MAX)]:
    flag_check(ws, h, mx)
for ws, mx in [(ws_c, CLASS_MAX), (ws_pr, PROP_MAX), (ws_u, UN_MAX), (ws_ps, PS_MAX), (ws_r, RULE_MAX), (ws_p, 30), (ws_n, 60), (ws_cat, CAT_MAX)]:
    status_fmt(ws, 'Status', mx)

# ---------------------------------------------------------------- D43: definitions live in rST files, not in the workbook
from openpyxl.utils import get_column_letter, column_index_from_string
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.worksheet.cell_range import MultiCellRange
D43_DROP = {'Classes': ['Description', 'Examples', 'Explanatory notes'],
            'Properties': ['Description', 'Examples', 'Explanatory notes'],
            'Property catalogue': ['Definition', 'Examples', 'Explanatory notes']}
_maps = {}
for sname, heads in D43_DROP.items():
    ws = wb[sname]
    hdr = [c.value for c in ws[1]]
    drop = sorted(hdr.index(h) + 1 for h in heads)
    m, k = {}, 0
    for i in range(1, len(hdr) + 1):
        if i in drop: m[get_column_letter(i)] = None; k += 1
        else: m[get_column_letter(i)] = get_column_letter(i - k)
    _maps[sname] = (m, drop)
_REF = re.compile(r"(?:(?:'([^']+)'|([A-Za-z]+))!)?(\$?)([A-Z]{1,3})(\$?)(\d+)(?::(\$?)([A-Z]{1,3})(\$?)(\d+))?")
def _remap(formula, here):
    parts = formula.split('"')
    for i in range(0, len(parts), 2):
        def sub(mo):
            sheet = mo.group(1) or mo.group(2) or here
            if sheet not in _maps: return mo.group(0)
            mp = _maps[sheet][0]
            new = mp.get(mo.group(4), mo.group(4))
            new2 = mp.get(mo.group(8), mo.group(8)) if mo.group(8) else None
            if new is None or (mo.group(8) and new2 is None):
                raise ValueError(f'formula in {here} refers to a dropped column of {sheet}: {formula[:80]}')
            pre = mo.group(0)[:mo.group(0).index('!') + 1] if '!' in mo.group(0).split(':')[0] else ''
            tail = f':{mo.group(7)}{new2}{mo.group(9)}{mo.group(10)}' if mo.group(8) else ''
            return f'{pre}{mo.group(3)}{new}{mo.group(5)}{mo.group(6)}{tail}'
        parts[i] = _REF.sub(sub, parts[i])
    return '"'.join(parts)
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith('='):
                c.value = _remap(c.value, ws.title)
def _remap_range(rng, sname):
    m = _maps[sname][0]
    return re.sub(r'([A-Z]{1,3})(\d+)', lambda mo: (m.get(mo.group(1)) or mo.group(1)) + mo.group(2), rng)
for sname, (m, drop) in _maps.items():
    ws = wb[sname]
    widths = {m[L]: ws.column_dimensions[L].width for L in m if m[L]}
    for dv in ws.data_validations.dataValidation:
        dv.sqref = MultiCellRange(_remap_range(str(dv.sqref), sname))
    old = ws.conditional_formatting
    ws.conditional_formatting = ConditionalFormattingList()
    for cf in old:
        for rule in cf.rules:
            rule.formula = [_remap(f'={f}', sname)[1:] for f in rule.formula]
            ws.conditional_formatting.add(_remap_range(str(cf.sqref), sname), rule)
    for i in reversed(drop):
        ws.delete_cols(i)
    for L, w in widths.items():
        ws.column_dimensions[L].width = w
    for L in [get_column_letter(i) for i in range(len(m) - len(drop) + 1, len(m) + 1)]:
        if L in ws.column_dimensions: del ws.column_dimensions[L]
    ws.auto_filter.ref = f'A1:{get_column_letter(ws.max_column)}{ws.max_row}'

wb.save('/home/claude/ig-template/CDIF_profile_workbook.xlsx')
print('saved')
