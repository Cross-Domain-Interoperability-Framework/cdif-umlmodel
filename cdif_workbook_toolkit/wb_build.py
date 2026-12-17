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

from wb_schema import PRIMITIVES
PRIMS = [k for k, v in PRIMITIVES.items() if v['value_type']]   # D46, D72 (list in wb_schema.py)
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

# ---------------------------------------------------------------- data: loaded from workbook_src/*.csv (A1)
import csv, os, json as _j, sys as _sys
HERE = os.path.dirname(os.path.abspath(__file__))
_sys.path.insert(0, HERE)
from wb_schema import SHEETS
SRC = os.environ.get('CDIF_WB_SRC', os.path.join(HERE, 'workbook_src'))
def _num(v):
    return int(v) if isinstance(v, str) and v.isdigit() else v
def load(sheet):
    fname, cols = SHEETS[sheet]
    with open(os.path.join(SRC, fname), encoding='utf-8', newline='') as f:
        rows = [{k: _num(v) if k in ('Min', 'Max') else v for k, v in r.items()} for r in csv.DictReader(f)]
    for r in rows:
        missing = [c for c in cols if c not in r]
        if missing: raise SystemExit(f'{fname}: missing columns {missing}')
    return rows
def as_rows(dicts, cols):
    return [[d.get(c, '') if d.get(c, '') is not None else '' for c in cols] for d in dicts]

D_PROFILES, D_NS, D_CL, D_PR = load('Profiles'), load('Namespaces'), load('Classes'), load('Properties')
D_CAT, D_UN, D_EN, D_PAT = load('Property catalogue'), load('Unions'), load('Enumerations'), load('Patterns')
D_PS, D_RU = load('Profile selection'), load('Rules')
D_COMP = load('Composites')                         # D92

from schemaorg_info import SchemaOrg
SO = SchemaOrg()
from ddicdi_info import DDICDI
DD_SRC = DDICDI()
from vocab_info import Vocabularies                 # D51: pinned files for the other vocabularies
VOC = Vocabularies(D_NS); VOC.init_ns(D_NS)
for _p in VOC.problems: print('WARNING', _p)
def union_alts(t, seen=()):
    alts = [u['Alternative type'] for u in D_UN if u['Union'] == t]
    if not alts: return [t]
    out = []
    for a in alts:
        out += union_alts(a, seen + (t,)) if a not in seen else [a]
    return out
def rdf_types(cls):
    for r in D_CL:
        if r['Class'] == cls:
            try: return _j.loads(r['Type values']) if r['Type values'] else [cls]
            except Exception: return [cls]
    return [cls]
def src_def(curie, owner=None, maps_to=''):
    """Source definition (D26) from the pinned release, with label and link. maps_to: the DDI-CDI term (D29)."""
    if maps_to and maps_to.startswith('cdi:'):
        d, iri = DD_SRC.def_by_local(maps_to.split(',')[0].strip().split(':', 1)[1])
        if iri: return f'{d or "(no definition in source)"} [DDI-CDI 1.1b, provisional; mapped (D29): {iri}]'
    if not isinstance(curie, str) or ':' not in curie: return ''
    pre, loc = curie.split(':', 1)
    if pre == 'schema' and (curie in SO.props or curie in SO.classes):
        d = re.sub(r'\s*(\\n)+\s*', ' ', SO.definition(curie) or '')     # review 2 F50: literal \n of schema.org
        return f'{d or "(no definition in source)"} [schema.org: https://schema.org/{loc}]'
    if pre == 'cdi':
        d, iri = DD_SRC.class_def(loc) if owner is None else DD_SRC.property_def(owner.split(':', 1)[-1], loc)
        if iri: return f'{d or "(no definition in source)"} [DDI-CDI 1.1b, provisional: {iri}]'
    return VOC.src_def(curie)
def class_src_def(cls):
    d = src_def(cls)
    if d: return d
    for t in rdf_types(cls):                      # context classes (D40): the type they serialize as
        if t != cls:
            d = src_def(t)
            if d: return d
    return ''
for r in D_CL:
    r['Source definition'] = class_src_def(r['Class'])
for r in D_PR:
    r['Source definition'] = src_def(r['Property'], r['Class'], r.get('Maps to', ''))
_used = {}
for r in D_PR:
    if r['Status'] != 'dropped': _used.setdefault(r['Property'], []).append(r)
for c in D_CAT:
    prop, users = c['Property'], _used.get(c['Property'], [])
    c['Source definition'] = next((u['Source definition'] for u in users if u['Source definition']), '') or src_def(prop)
    srng = sdom = rext = dext = ''
    if prop.startswith('schema:') and prop in SO.props:
        so = SO.props[prop]
        srng, sdom = ', '.join(so['range']), ', '.join(so['domain'])
        alts = []
        for a_ in (union_alts(c['Widest type']) if c['Widest type'] else []):
            if a_ == 'common:Resource': continue               # an @id reference fits any range
            alts += rdf_types(a_) if any(r['Class'] == a_ for r in D_CL) else [a_]   # D40: context classes by their RDF type
        rext = ', '.join(dict.fromkeys(SO.range_ext(prop, alts))) if alts else ''
        doms = []
        for u in users: doms += rdf_types(u['Class'])
        dext = ', '.join(dict.fromkeys(SO.domain_ext(prop, doms)))
    elif prop.startswith('schema:'):
        srng = sdom = '(not in schema.org)'
    else:
        srng = sdom = 'n/a'
        alts = []
        for a_ in (union_alts(c['Widest type']) if c['Widest type'] else []):
            alts += rdf_types(a_) if any(r['Class'] == a_ for r in D_CL) else [a_]
        doms = []
        for u in users: doms += rdf_types(u['Class'])
        cmp_ = VOC.compare(prop, alts, doms, lambda t: any(r['Class'] == t for r in D_CL) or ':' in t and not t.startswith(('xsd:', 'patterns:', 'geosparql:wkt')),
                           lambda t: next((p_['Base type'] for p_ in D_PAT if p_['Pattern'] == t), 'String')) if prop.split(':')[0] not in ('cdi', 'cdif', 'common') else None
        if cmp_: srng, sdom, rext, dext = cmp_   # D71: pinned vocabularies (review R-042)
    c.update({'Source range': srng, 'Source domain': sdom, 'Range extension': rext, 'Domain extension': dext})

PRO_COLS = ['ID', 'Title', 'Version', 'conformsTo', 'Status', 'Profile root', 'Acronym', 'Subtitle', 'Documentation URI', 'Field-level documentation URI', 'Repeatable value form']
PROFILES = as_rows(D_PROFILES, PRO_COLS)
NS = as_rows(D_NS, SHEETS['Namespaces'][1])
CL_COLS = ['Class', 'Kind', 'Abstract', 'Specializes', 'Type values', 'Type match', 'Co-types', 'Identity', 'Source IG', 'Basis', 'Status',
           'Decision refs', 'Description', 'Source definition', 'Examples', 'Explanatory notes', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check']
CL = as_rows(D_CL, CL_COLS)
PR_COLS = ['Class', 'Property', 'Source', 'Source IG', 'Value type', 'Embedding', 'Min', 'Max', 'JSON shape', 'Ordered',
           'Allowed values / vocabulary', 'Pattern / format', 'Basis', 'Range check', 'Rule refs', 'Status', 'Decision refs',
           'Description', 'Source definition', 'Examples', 'Explanatory notes', 'IG text (as found)', 'Schema text (as found)', 'Issue / divergence',
           'Resolution', 'Key', 'Check', 'Catalogue link', 'Vocabulary closed', 'Default value', 'Maps to', 'Min value', 'Max value', '1.1 key']
PROWS = as_rows(D_PR, PR_COLS)
CAT_COLS = ['Property', 'Widest type', 'Min', 'Max', 'Definition', 'Source definition', 'Examples', 'Explanatory notes',
            'Source range', 'Source domain', 'Range extension', 'Domain extension', 'Extension rationale', 'Used by', 'Status', 'Notes', 'Check', 'Serialized key']
CATALOGUE = as_rows(D_CAT, CAT_COLS)
UNIONS = as_rows(D_UN, ['Union', 'Alternative', 'Alternative type', 'Embedding', 'Status', 'Notes', 'Check'])
PS = as_rows(D_PS, ['Profile', 'Class', 'Property', 'Included', 'Requirement', 'Min', 'Max', 'Value type', 'Condition', 'Universe min', 'Universe max', 'Universe type', 'Status', 'Notes', 'Check'])
RULES = as_rows(D_RU, ['ID', 'Profile', 'Applies to', 'Kind', 'If', 'Then', 'Properties (group kinds)', 'Enforced in', 'Severity', 'Status', 'Decision refs', 'Description', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check'])
ENUMS = as_rows(D_EN, ['Enumeration', 'Literal', 'Value', 'Source IG', 'Status', 'Notes', 'Check'])
PATTERNS = as_rows(D_PAT, ['Pattern', 'Base type', 'Regex', 'Source IG', 'Status', 'Notes', 'Check'])
CAT_MAX = 600
EN_MAX, PAT_MAX = 600, 200

# ---------------------------------------------------------------- sheets
readme = wb.create_sheet('README')
TXT = [
    ('CDIF profile workbook', 'title'),
    ('Structured source for the CDIF Universe and its profiles. Every class and property is defined once (Classes, Properties); profiles only select and narrow (Profile selection). Definitions, examples and explanatory notes are rST files under docs/ (D43); the IG field tables are regenerated from the model (D01).', None),
    ('All seven profiles are entered, transcribed from the implementation guides and compared with their JSON Schemas (and SHACL). Rows marked "open" in Status have an entry in the Issue column. Definitions and examples are not here but in the rST files (D43).', None),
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
    ('Unions: one row per alternative of a union class. Union rules (requirements document CDIF_UMLModel_Requirements_v2_unions, section 6, as amended by the decisions; D73): U1 Alternatives: each property of a union class is one alternative, typed by a class, a primitive type or another union, multiplicity [0..1]. U2 Choice: in every value exactly one alternative is present (membership of the unions package; no separate constraint). U3 Transparency: a union class does not appear in instance data: no wrapper object, no RDF class, no @type. U4 No inheritance: union classes neither specialize nor are specialized, except that a profile union specializes the Universe union it narrows (D12 (5)). U5 Names: alternatives are named after their type (definedTerm, concept, string); used in the model and generated code only. U6 Embedding: each alternative has its own aggregation kind (D19, D47). U7 Nesting: an alternative typed by another union contributes all its alternatives; generators flatten. U8 Distinguishability: after flattening, class alternatives have distinct @type values; several lexically constrained string alternatives (pattern and xsd lexical types) may coexist, String never together with another string-typed alternative; a string and a number are always distinguishable (D46, D63). U9 Multiplicity: a union-typed property with upper bound > 1 holds an array whose items are each one alternative. U10 Profiles: a profile may narrow a union to some of its alternatives, never add alternatives (D12, D14). U11 Traceability: a union taken from an external specification is traced through the Property catalogue entry it types (Source definition, Source range, Range extension, D24, D63, D71), not by a dependency (EA drops property-level dependencies; D73).', None),
    ('Enumerations (D23): one row per literal of an enumeration (the enumeration itself is a row in Classes, Kind enumeration); Value holds the exact serialized value when it is not a valid name.', None),
    ('Patterns (D36): one row per pattern primitive type in the reserved package patterns, with its base type and regular expression; a pattern can be used as Value type. Conformance (D63): a pattern conforms to its base type, the xsd lexical types to String; a union conforms if all its alternatives do; a type conforms to a union that has it as an alternative.', None),
    ('Documentation (D26): each class and property is published as one rST comment (D26, D43): Definition (CDIF\'s definition, from the rST file in docs/), Source definition (computed from the pinned release in Namespaces: Source release, with a link), and the optional sections Examples and Explanatory notes. IG text, Schema text, Issue / divergence, Resolution and Notes are working material and are never published. Only final source releases; DDI-CDI 1.1b is provisional until 1.1 final.', None),
    ('Classes, Co-types (D18): types an instance of the class may additionally carry; one <Class>_coType_<Supplier> dependency each. Types every instance carries go in Type values (D40 rdfType dependencies); co-typing required in one context is a rule (Rules).', None),
    ('Property catalogue (D15): one row per property CURIE with its widest type, widest maximum and one definition. Every row in Properties must have its property here and may only narrow it. The generator writes one catalogue class per vocabulary (e.g. SchemaProperties) holding these entries; a class property is linked to its entry implicitly when the property is in the class\'s own vocabulary, otherwise by one class-level dependency <Class>_uses_<Vocabulary>Properties per class and foreign vocabulary (column Catalogue link in Properties). The property IRI is the catalogue\'s prefix plus the name. Dependencies between properties are not used: EA drops them on import. For schema: properties the sheet shows schema.org\'s declared range and domain; the build computes where CDIF goes beyond them (Range / Domain extension, D24), and each extension needs a rationale, shown as a CDIF-extension note in the documentation.', None),
    ('Profile selection: per profile, which classes and properties it includes, with requirement, narrowed cardinality and narrowed value type. A profile may narrow but never widen the Universe (D12, D75). A profile package holds only its own rows: the selected classes and properties go into its data type SelectionInformation (one attribute per class, typed by the Universe class, default value the property CURIEs); a profile class that specializes its Universe class and redefines a member exists only where a row narrows (higher Min, lower Max, narrower Value type). Parent-class rows apply to the subclasses (GQ-29). Each profile stands alone (D93); a composite profile (sheet Composites) is composed at validation time as a conjunction of its members through a generated entry point (JSON Schema allOf, SHACL owl:imports); the composition check (C11, D57) guarantees the conjunction is satisfiable. A Universe property without a row is not part of the profile (open world); to forbid it, write a rule \'P requirement forbidden\' (Included = no is not used, D75 (4)).', None),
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
    ('Generator conventions (D72): @type contains the Type values, further types allowed (Type match column dropped); a composite becomes a package in CDIFComposites with a Dependency <Composite>_hasMember_<Profile> per member (D93); RuleInformation values are one line of key=value fields separated by "; " (profile, appliesTo, kind, severity, if, then, properties); the attribute name id is written as @id; catalogue classes <Prefix>Properties are abstract; union classes are not abstract; selection rows on a parent class apply to its subclasses unless overridden; closed vocabularies are rules (every value of P is in scheme <IRI>). Details: reports/generator_questions.md.', None),
    ('Naming (D41): UML names are identifiers (^[A-Za-z][A-Za-z0-9]*$); underscores only in relationship names (associations <Source>_<role>_<Target>, dependencies <Client>_rdfType|uses|coType|valuesFrom_<Supplier>, the supplier\'s vocabulary prefix (capitalised, no separator) added whenever the supplier is in another package than the client, e.g. Identifier_rdfType_SchemaPropertyValue, InstanceVariable_coType_CdifVariableMeasured, except catalogue classes, which already start with it (InstanceVariable_uses_SchemaProperties), D58). Property keys camelCase (cdif:hasDataStructureComponent). A serialized key that is not an identifier comes from the package\'s KeyInformation data type (schema: queryInput = \'query-input\'). Rule attributes in RuleInformation are named rule + ID without hyphens (ruleDS06).', None),
    ('Extended by D22: not ( … ) · X matches pattern R · X has exactly n items where … · profiles A and B composed · paths P/Q and (inverse of P) · this (the node being checked) · every value of P is a value of Q · count of P equals count of Q · P equals Q · P disjoint with Q · X unique per language · is a literal (in where: the value is a literal, not a node or IRI; D62). · every value of P is between a and b / is at least a / is at most b (D66; generated from Min value / Max value in Properties). Rules live in the model as RuleInformation attributes of the owning package (D22 A″); Enforced in is computed from the constructs used (path comparisons, inverse, this, unique per language and warnings are SHACL only).', None),
    ('', None),
    ('Workflow', 'h'),
    ('Source: the CSV files in workbook_src/ (one per input sheet; computed columns are not stored). Build: python wb_build.py writes this workbook from them and runs all checks (recalculate in LibreOffice or Excel to see them). After editing this workbook (LibreOffice, Excel or Google Sheets): python wb_export.py CDIF_profile_workbook.xlsx workbook_src writes the input columns back; commit the CSVs. Edits in grey (computed) columns are lost by design.', None),
    ('Keep Max and other code-like columns formatted as text so that no value is converted automatically.', None),
    ('Divergences (decision D01): the IG is the source for building the model; the JSON Schema and SHACL review it. For each difference, record the IG wording in "IG text (as found)", the schema wording in "Schema text (as found)" and the difference in "Issue / divergence". Decide it in the row (Status decided or dropped, outcome in "Resolution"), or, for a structural question, through a row in the decision sheet named in "Decision refs". Generated IG field tables carry the outcome; "Resolution" says when the IG prose needs a manual edit.', None),
]
for i, (t, kind) in enumerate(TXT, 1):
    c = readme.cell(row=i, column=1, value=t)
    c.font = Font(name=F, size=14 if kind == 'title' else 10, bold=kind in ('title', 'h'))
    c.alignment = Alignment(wrap_text=True, vertical='top')
readme.column_dimensions['A'].width = 120

ws_p = sheet('Profiles', PRO_COLS, PROFILES, 30,
             widths=[22, 26, 9, 44, 10, 40, 10, 30, 40, 40, 18], notes={'Repeatable value form': 'D66: array (default) or single-or-array: how properties with max > 1 may be written in JSON in this profile (Codelist and Concept Scheme IGs: single value or array). PackageInformation repeatableValueForm of the profile package; JSON Schema anyOf [item, array]; SHACL and RDF unaffected.', 'Profile root': 'D12, D65: the profile\'s entry classes as CURIEs, comma-separated (one or more); PackageInformation profileRoot [1..*], written as the Universe class\'s qualified name (schema.Dataset, D75); one entry point each for JSON Schema and SHACL.', 'Acronym': 'D65: PackageInformation.acronym; optional.', 'Subtitle': 'D65: PackageInformation.subtitle; optional.', 'Documentation URI': 'D65: PackageInformation.documentationUri (for a profile: the IG); optional.', 'Field-level documentation URI': 'D65: PackageInformation.fieldLevelDocumentationUri; optional.'})
ws_comp = sheet('Composites', SHEETS['Composites'][1], as_rows(D_COMP, SHEETS['Composites'][1]), 20, widths=[34, 44, 9, 60, 60, 10, 60],
                notes={'Members': 'D92, D93: the member profiles (IDs, comma-separated, two or more). A record of the composite declares each member\'s conformsTo. A package in CDIFComposites with a Dependency <Composite>_hasMember_<Profile> per member; the entry points compose the members (allOf; owl:imports) and C11 checks that their rows are compatible.',
                       'Entry IRI': 'D92: the base IRI of the composite\'s SHACL entry graph (<Entry IRI>/shapes/entry); awaits confirmation by the CDIF authors.'})
ws_n = sheet('Namespaces', ['Prefix', 'Title', 'Namespace IRI', 'XMI prefix', 'XMI namespace IRI', 'Source release', 'Source file', 'Status', 'Notes', 'Acronym', 'Subtitle', 'Documentation URI', 'Field-level documentation URI'], NS, 60, widths=[12, 34, 44, 12, 38, 44, 30, 10, 60, 10, 30, 40, 40],
             notes={'Prefix': 'PackageInformation.rdfNamespacePrefix (D31) and the UML package name (D48). Empty Namespace IRI = package without RDF namespace.', 'Acronym': 'D65: PackageInformation.acronym; optional.', 'Subtitle': 'D65: PackageInformation.subtitle; optional.', 'Documentation URI': 'D65: PackageInformation.documentationUri; optional.', 'Field-level documentation URI': 'D65: PackageInformation.fieldLevelDocumentationUri; optional.',
                    'Title': 'PackageInformation.title (D48): the long name of the vocabulary or reserved package.',
                    'Source file': 'D51: the pinned vocabulary file in sources/vocab/ from which the build takes the Source definition (vocab_info.py); schema.org and DDI-CDI have their own loaders.',
                    'Namespace IRI': 'PackageInformation.rdfNamespaceUri (D31).',
                    'XMI prefix': 'PackageInformation.xmiNamespacePrefix (D31). The aliases rdfPrefix, rdfNamespace, xmiNamespace and uri are not generated.',
                    'XMI namespace IRI': 'PackageInformation.xmiNamespaceUri (D31): the package identity in the XMI, separate from the RDF namespace.',
                   'Source release': 'The published release (file and version) of the vocabulary whose definitions the build copies into Source definition (D26). Only final releases; a beta is marked provisional.'})

CLASS_MAX, PROP_MAX, UN_MAX, PS_MAX, RULE_MAX = 400, 800, 300, 1500, 300
cl_cols = ['Class', 'Kind', 'Abstract', 'Specializes', 'Type values', 'Type match', 'Co-types', 'Identity', 'Source IG', 'Basis', 'Status', 'Decision refs', 'Description', 'Source definition', 'Examples', 'Explanatory notes', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check']
cl_notes = {
    'Class': 'CURIE, e.g. cdi:WideDataStructure. Prefix must be in Namespaces.',
    'Kind': 'class, datatype, union (see Unions) or enumeration.',
    'Abstract': 'yes = never instantiated directly; no Type values.',
    'Specializes': 'Superclass (CURIE). Unions have none (rule U4).',
    'Source definition': 'Computed by the build (D26) from the pinned release in Namespaces: Source release, with the link to the original. Published on the same page as the CDIF definition. Recomputed on each build.',
    'Examples': 'Published as the section Examples (D26).',
    'Explanatory notes': 'Published as the section Explanatory notes (D26): CDIF deviations from the source, usage notes. Working notes go in Notes / Issue, which are never published.',
    'Co-types': 'Classes (CURIEs, comma-separated) whose type an instance of this class may additionally carry (D18). The generator writes one dependency <Class>_coType_<Supplier> per entry: SHACL applies both shapes, JSON Schema adds if/then on @type, Pydantic gets a combined model. A type that every instance carries goes in Type values instead (D40).',
    'Type values': 'The @type value(s) an instance carries, as a JSON array.',
    'Identity': '@id on instances: optional, required or forbidden.',
    'Source IG': 'Provenance (D45): the IG(s) describing this class, as profile IDs, comma-separated. Not membership: which profiles use the class is only in Profile selection.',
    'Basis': 'External class this one corresponds to (schema.org, DCAT, DDI-CDI); documentation only. The class @type comes from Type values (D40 rdfType dependencies); no dependency is generated from Basis.',
    'Schema text (as found)': 'What the JSON Schema (and SHACL) say, kept for review. Not used for generation.',
    'Resolution': 'What was decided for the divergence, with the D-row if any, and whether the IG prose needs a manual edit. Required when Status = decided or dropped.',
}
ws_c = sheet('Classes', cl_cols, CL, CLASS_MAX, calc=('Source definition', 'Check'),
             widths=[32, 10, 9, 28, 34, 10, 30, 10, 20, 18, 10, 10, 44, 50, 36, 44, 44, 54, 54, 40], notes=cl_notes)
pr_cols = ['Class', 'Property', 'Source', 'Source IG', 'Value type', 'Embedding', 'Min', 'Max', 'JSON shape', 'Ordered',
           'Allowed values / vocabulary', 'Pattern / format', 'Basis', 'Range check', 'Rule refs', 'Status', 'Decision refs',
           'Description', 'Source definition', 'Examples', 'Explanatory notes', 'IG text (as found)', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Key', 'Check', 'Catalogue link',
           'Vocabulary closed', 'Default value', 'Maps to', 'Min value', 'Max value', '1.1 key']
pr_notes = {
    '1.1 key': 'R-010: the JSON key this property had in the published 1.1 schemas, when it differs from today\'s key (e.g. cdi:has_PrimaryKey for cdif:hasPrimaryKey). Input for the generated instance converter (D29, D41). Empty = unchanged or new.',
    'Min value': 'D66: inclusive lower bound of a numeric value (e.g. -90 for latitude); generated as a range rule in RuleInformation: JSON Schema minimum, sh:minInclusive, Pydantic ge.',
    'Max value': 'D66: inclusive upper bound of a numeric value; JSON Schema maximum, sh:maxInclusive, Pydantic le.',
    'Vocabulary closed': 'D37: yes = the values must come from the vocabulary in Allowed values (a <Class>_valuesFrom_<Scheme> dependency is generated; SHACL sh:in from the scheme). no or empty = the vocabulary is only recommended (documented).',
    'Default value': 'Default value of the property (UML defaultValue), e.g. the TRS of time:hasTRS (D05).',
    'Maps to': 'D29/D41: the DDI-CDI term (cdi:<association name> or cdi:<Class>-<attribute>) a cdif: property maps to; drives the SSSOM mapping and the Source definition. Empty = CDIF\'s own property.',
    'Source': 'defined-here, or refined = narrows the same property inherited from a superclass.',
    'Source IG': 'Provenance (D45): the IG(s) describing this property on this class, as profile IDs, comma-separated. Not membership (see Profile selection).',
    'Value type': 'Class or union from Classes, or a primitive from Lists.',
    'Embedding': 'embedded, reference (@id), either; n/a for primitives and unions.',
    'Min': 'Loosest minimum across all profiles.',
    'Max': 'Loosest maximum across all profiles: a number or *.',
    'JSON shape': 'scalar, array, or scalar-or-array.',
    'Basis': 'External property this reuses; documentation only. The property IRI comes from the Property catalogue (D15); EA drops property-level dependencies, so none is generated.',
    'Range check': 'Superseded by the Property catalogue columns Range / Domain extension (D24); kept as n/a.',
    'IG text (as found)': 'Original wording from the guide, kept for review. Not used for generation.',
    'Source definition': 'Computed by the build (D26) from the pinned release in Namespaces: Source release, with the link to the original. Published on the same page as the CDIF definition. Recomputed on each build.',
    'Examples': 'Published as the section Examples (D26).',
    'Explanatory notes': 'Published as the section Explanatory notes (D26): CDIF deviations from the source, usage notes. Working notes go in Notes / Issue, which are never published.',
    'Key': 'Formula: Class|Property, used by Profile selection.',
    'Catalogue link': 'Formula (D15): "implicit" when the property is in the class\'s own vocabulary; otherwise the name of the class-level dependency the generator writes, <Class>_uses_<Vocabulary>Properties.',
    'Schema text (as found)': 'What the JSON Schema (and SHACL) say, kept for review. Not used for generation.',
    'Resolution': 'What was decided for the divergence, with the D-row if any, and whether the IG prose needs a manual edit. Required when Status = decided or dropped.',
}
ws_pr = sheet('Properties', pr_cols, PROWS, PROP_MAX, calc=('Source definition', 'Key', 'Check', 'Catalogue link'),
              widths=[28, 32, 12, 18, 28, 10, 6, 6, 11, 8, 20, 16, 16, 12, 10, 9, 10, 30, 50, 36, 44, 44, 44, 54, 54, 30, 40, 40, 10, 20, 40, 9, 9, 30], notes=pr_notes)
ws_cat = sheet('Property catalogue', ['Property', 'Widest type', 'Min', 'Max', 'Definition', 'Source definition', 'Examples', 'Explanatory notes',
                'Source range', 'Source domain', 'Range extension', 'Domain extension', 'Extension rationale', 'Used by', 'Status', 'Notes', 'Check', 'Serialized key'],
                CATALOGUE, CAT_MAX, calc=('Source definition', 'Range extension', 'Domain extension', 'Used by', 'Check'),
                widths=[34, 30, 6, 6, 44, 50, 36, 44, 30, 30, 26, 26, 44, 8, 10, 50, 44, 18],
                notes={'Serialized key': 'D41: the JSON key / local name when it is not a valid UML name (e.g. query-input for queryInput); generated into the vocabulary package\'s KeyInformation. Empty = the property name.',
                       'Property': 'CURIE; one row per property. Its prefix gives the vocabulary, i.e. the catalogue class (e.g. schema: -> SchemaProperties) and the property IRI (D15).',
                       'Widest type': 'Derived (D63) by extract/catalogue_widest.py: the union of the value types of all class rows, members folded into a member they conform to; an existing union with the same alternatives is reused, otherwise one is generated and named from its alternatives. Do not edit by hand.',
                       'Min': 'Always 0 in the catalogue; classes and profiles narrow.',
                       'Max': 'Derived (D63): the widest maximum of the class rows. Do not edit by hand.',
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
ws_en = sheet('Enumerations', ['Enumeration', 'Literal', 'Value', 'Source IG', 'Status', 'Notes', 'Check'], ENUMS, EN_MAX, calc=('Check',),
              widths=[30, 24, 24, 20, 10, 50, 44],
              notes={'Enumeration': 'D23: the enumeration (Classes, Kind enumeration).',
                     'Literal': 'UML literal name: an identifier (D41).',
                     'Value': 'The exact serialized value, when it differs from the literal name (e.g. "\\r\\n", "true"); kept in the literal\'s specification.'})
ws_pat = sheet('Patterns', ['Pattern', 'Base type', 'Regex', 'Source IG', 'Status', 'Notes', 'Check'], PATTERNS, PAT_MAX, calc=('Check',),
               widths=[24, 14, 60, 20, 10, 50, 44],
               notes={'Pattern': 'D36: a primitive type in the reserved package patterns, e.g. patterns:Orcid; usable as Value type.',
                      'Base type': 'D63: the primitive this pattern narrows (String or an xsd lexical type, e.g. xsd:anyURI for HttpUrl); generated as a Generalization between PrimitiveTypes and used for catalogue conformance.',
                      'Regex': 'The regular expression (XSD/ECMAScript-compatible subset); generated into PatternInformation, JSON Schema pattern, sh:pattern, a constrained str in Pydantic.'})
ps_cols = ['Profile', 'Class', 'Property', 'Included', 'Requirement', 'Min', 'Max', 'Value type', 'Condition', 'Universe min', 'Universe max', 'Universe type', 'Status', 'Notes', 'Check', 'Declared in']
ws_ps = sheet('Profile selection', ps_cols, PS, PS_MAX, calc=('Universe min', 'Universe max', 'Universe type', 'Check', 'Declared in'),
              widths=[20, 30, 34, 9, 12, 6, 6, 26, 11, 9, 9, 26, 10, 30, 44, 26],
              notes={'Property': 'Leave empty for the row that includes the class itself.',
                     'Min': 'Narrowed minimum in this profile (≥ Universe min).',
                     'Max': 'Narrowed maximum in this profile (≤ Universe max).',
                     'Value type': 'Narrowed value type in this profile; empty = as in the Universe. Must be the Universe type, a subclass of it, or (for a union) a union with a subset of its alternatives, or a single alternative of it (D14). The generator checks conformance; a narrowing row creates the profile class and its redefinition (D12, D75).',
                     'Universe type': 'Formula: the value type in Properties, for comparison.',
                     'Declared in': 'Formula (D52): the class whose Properties row declares the property: the class itself, its superclass or the superclass of that (inherited properties, D16/D17).',
                     'Condition': 'Rule ID, when Requirement = conditional.'})
ru_cols = ['ID', 'Profile', 'Applies to', 'Kind', 'If', 'Then', 'Properties (group kinds)', 'Enforced in', 'Severity', 'Status', 'Decision refs', 'Description', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check']
ws_r = sheet('Rules', ru_cols, RULES, RULE_MAX, calc=('Enforced in', 'Check'), notes={k: pr_notes[k] for k in ('Schema text (as found)', 'Resolution')}, widths=[11, 18, 28, 15, 36, 50, 36, 18, 10, 9, 12, 40, 36, 50, 40, 34],
             )
ws_r['H1'].comment = Comment('Computed (D22): shacl if the rule is a warning or uses a path comparison, inverse, this or unique per language; otherwise schema, shacl, pydantic.', 'CDIF')
ws_r['B1'].comment = Comment('Profile that owns the rule (D22: RuleInformation in that profile package); empty = Universe.', 'CDIF')
import json as _json
KIND = {'union': 'union', 'superclass + restrict-values rule': 'superclass + rule',
        'single type': 'no union: one type', 'reference only': 'no union: reference only', 'needs review': 'needs review'}
SCAN = [[KIND[r['kind']], r['property'], r['owners'], r['profiles'], r['alternatives'], r['embedding'], r['shape'],
         r['union'], r['named'], r['notes']] for r in _json.load(open(os.path.join(HERE, 'union_scan.json')))]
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
for h, l in [('Kind', 'Kind'), ('Abstract', 'YesNo'), ('Identity', 'Identity'), ('Status', 'Status')]:
    dv_list(ws_c, h, l, CLASS_MAX)
for h, l in [('Source', 'Source'), ('Embedding', 'Embedding'), ('JSON shape', 'JSONShape'), ('Ordered', 'YesNo'), ('Range check', 'RangeCheck'), ('Status', 'Status')]:
    dv_list(ws_pr, h, l, PROP_MAX)
for h, l in [('Embedding', 'Embedding'), ('Status', 'Status')]:
    dv_list(ws_u, h, l, UN_MAX)
for h, l in [('Included', 'YesNo'), ('Requirement', 'Requirement'), ('Status', 'Status')]:
    dv_list(ws_ps, h, l, PS_MAX)
for h, l in [('Kind', 'RuleKind'), ('Severity', 'Severity'), ('Status', 'Status')]:
    dv_list(ws_r, h, l, RULE_MAX)
dv_list(ws_p, 'Status', 'Status', 30); dv_list(ws_comp, 'Status', 'Status', 20); dv_list(ws_n, 'Status', 'Status', 60); dv_list(ws_cat, 'Status', 'Status', CAT_MAX)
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
        f'&IF(AND(B{r}="class",C{r}<>"yes",E{r}="",NOT(AND(LEFT(A{r},7)="common:",H{r}="required"))),"type values missing; ","")'
        f'&IF(AND(C{r}="yes",E{r}<>""),"abstract class with type values; ","")'
        f'&IF(AND(B{r}="union",D{r}<>""),"union must not specialize (U4); ","")'
        f'&IF(AND(B{r}="union",COUNTIF(Unions!$A$2:$A${UN_MAX},A{r})=0),"union has no alternatives; ","")'
        f'&IF(AND(G{r}<>"",B{r}<>"class"),"co-types only on classes; ","")'
        f'&IF(AND(G{r}<>"",SUMPRODUCT(--($A$2:$A${CLASS_MAX}<>""),--ISNUMBER(SEARCH(","&$A$2:$A${CLASS_MAX}&",",","&SUBSTITUTE(G{r}," ","")&",")))<LEN(G{r})-LEN(SUBSTITUTE(G{r},",",""))+1),"co-type not in Classes; ","")'
        f'&IF(AND(G{r}<>"",G{r}=A{r}),"co-type is the class itself; ","")'
        f'&IF(I{r}="","source IG missing; ","")'
        f'&IF(AND(OR(K{r}="decided",K{r}="dropped"),S{r}=""),"decided without a resolution; ",""))')

def is_union(ref):                                     # value-like: no embedding (unions, enumerations, Common data types)
    return f'(COUNTIFS({CLA},{ref},{CLB},"union")+COUNTIFS({CLA},{ref},{CLB},"enumeration"))>0'
PATA = f'Patterns!$A$2:$A${PAT_MAX}'
def is_prim(ref):
    return f'(COUNTIF({PR},{ref})+COUNTIF({PATA},{ref}))>0'
VC = col(ws_pr, 'Vocabulary closed')
for r in range(2, PROP_MAX + 1):
    ws_pr[f'Z{r}'] = f'=IF(B{r}="","",A{r}&"|"&B{r})'
    ws_pr[f'AA{r}'] = (f'=IF(B{r}="","",'
        f'IF(COUNTIF({CLA},A{r})=0,"class not in Classes; ","")'
        f'&IF(COUNTIF($Z$2:$Z${PROP_MAX},Z{r})>1,"duplicate property; ","")'
        f'&IF({prefix_bad(f"B{r}")},"prefix not in Namespaces; ","")'
        f'&IF(COUNTIF({CLA},E{r})+COUNTIF({PR},E{r})+COUNTIF({PATA},E{r})=0,"value type not defined; ","")'
        f'&IF(AND({VC}{r}="yes",K{r}=""),"closed vocabulary without a vocabulary; ","")'
        f'&IF(AND(OR({is_prim(f"E{r}")},{is_union(f"E{r}")}),F{r}<>"n/a"),"embedding must be n/a for primitives and unions; ","")'
        f'&IF(AND(OR(F{r}="reference",F{r}="either"),IFERROR(INDEX(Classes!$H$2:$H${CLASS_MAX},MATCH(E{r},Classes!$A$2:$A${CLASS_MAX},0)),"")="forbidden"),"reference to a class whose identity is forbidden (D71); ","")'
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
        f'&IF(B{r}="",IF(O{r}="open","","widest type missing; "),IF(COUNTIF({CLA},B{r})+COUNTIF({PR},B{r})+COUNTIF({PATA},B{r})=0,"widest type not defined; ",""))'
        f'&IF(D{r}="","max missing; ","")'
        f'&IF(AND(I{r}="(not in schema.org)",R{r}=""),"schema: property not in schema.org; ","")'
        f'&IF(AND(OR(K{r}<>"",L{r}<>""),M{r}="",O{r}<>"open"),"extension without rationale; ","")'
        f'&IF(AND(O{r}="open",P{r}=""),"open without a note; ",""))')

STRINGISH = ['String', 'xsd:anyURI', 'xsd:date', 'xsd:dateTime', 'xsd:gYear', 'xsd:gYearMonth', 'xsd:language']
for r in range(2, UN_MAX + 1):     # U8 / D46: lexically constrained string alternatives may coexist; String overlaps all of them
    nstr = f'COUNTIFS($A$2:$A${UN_MAX},A{r},$C$2:$C${UN_MAX},"String")'
    cnt = f'IF({nstr}>0,{nstr}+' + '+'.join(f'COUNTIFS($A$2:$A${UN_MAX},A{r},$C$2:$C${UN_MAX},"{s}")' for s in STRINGISH[1:]) + f'+SUMPRODUCT(($A$2:$A${UN_MAX}=A{r})*(LEFT($C$2:$C${UN_MAX},9)="patterns:")),0)'
    ws_u[f'G{r}'] = (f'=IF(A{r}="","",'
        f'IF(COUNTIFS({CLA},A{r},{CLB},"union")=0,"union not in Classes as kind union; ","")'
        f'&IF(COUNTIFS($A$2:$A${UN_MAX},A{r},$B$2:$B${UN_MAX},B{r})>1,"duplicate alternative name; ","")'
        f'&IF(COUNTIF({CLA},C{r})+COUNTIF({PR},C{r})+COUNTIF({PATA},C{r})=0,"type not defined; ","")'
        f'&IF(COUNTIFS($A$2:$A${UN_MAX},A{r},$C$2:$C${UN_MAX},C{r})>1,"same type twice; ","")'
        f'&IF({cnt}>1,"String together with another string-typed alternative (U8); ","")'
        f'&IF(AND(OR({is_prim(f"C{r}")},{is_union(f"C{r}")}),D{r}<>"n/a"),"embedding must be n/a for primitives and nested unions; ","")'
        f'&IF(AND(OR(D{r}="reference",D{r}="either"),IFERROR(INDEX(Classes!$H$2:$H${CLASS_MAX},MATCH(C{r},Classes!$A$2:$A${CLASS_MAX},0)),"")="forbidden"),"reference to a class whose identity is forbidden (D71); ","")'
        f'&IF(AND(NOT({is_prim(f"C{r}")}),NOT({is_union(f"C{r}")}),OR(D{r}="",D{r}="n/a")),"embedding missing; ",""))')

PK = f'Properties!$Z$2:$Z${PROP_MAX}'

for r in range(2, PS_MAX + 1):
    _p1 = f'IFERROR(INDEX(Classes!$D$2:$D${CLASS_MAX},MATCH(B{r},{CLA},0)),"")'
    _p2 = f'IFERROR(INDEX(Classes!$D$2:$D${CLASS_MAX},MATCH({_p1},{CLA},0)),"")'
    ws_ps[f'P{r}'] = (f'=IF(C{r}="","",IF(ISNUMBER(MATCH(B{r}&"|"&C{r},{PK},0)),B{r},'
                      f'IF(ISNUMBER(MATCH({_p1}&"|"&C{r},{PK},0)),{_p1},IF(ISNUMBER(MATCH({_p2}&"|"&C{r},{PK},0)),{_p2},"?"))))')
    ws_ps[f'J{r}'] = f'=IF(C{r}="","",IFERROR(INDEX(Properties!$G$2:$G${PROP_MAX},MATCH(P{r}&"|"&C{r},{PK},0)),"?"))'
    ws_ps[f'K{r}'] = f'=IF(C{r}="","",IFERROR(INDEX(Properties!$H$2:$H${PROP_MAX},MATCH(P{r}&"|"&C{r},{PK},0)),"?"))'
    ws_ps[f'L{r}'] = f'=IF(C{r}="","",IFERROR(INDEX(Properties!$E$2:$E${PROP_MAX},MATCH(P{r}&"|"&C{r},{PK},0)),"?"))'
    ws_ps[f'O{r}'] = (f'=IF(B{r}="","",'
        f'IF(COUNTIF(Profiles!$A$2:$A$30,A{r})=0,"unknown profile; ","")'
        f'&IF(COUNTIFS($A$2:$A${PS_MAX},A{r},$B$2:$B${PS_MAX},B{r},$C$2:$C${PS_MAX},C{r})>1,"duplicate row; ","")'
        f'&IF(D{r}="","included missing; ","")'
        f'&IF(C{r}="",IF(COUNTIF({CLA},B{r})=0,"class not in Classes; ","")&IF(H{r}<>"","value type on a class row; ",""),'
            f'IF(P{r}="?","property not in Properties (class or its superclasses); ",'
            f'IF(D{r}="no","",'
              f'IF(COUNTIFS($A$2:$A${PS_MAX},A{r},$B$2:$B${PS_MAX},B{r},$C$2:$C${PS_MAX},"",$D$2:$D${PS_MAX},"yes")=0,"class not selected in this profile; ","")'
              f'&IF(OR(E{r}="",F{r}="",G{r}=""),"requirement or cardinality missing; ",'
                f'IF(N(F{r})<N(J{r}),"min below Universe (widening); ","")'
                f'&IF(AND(K{r}<>"*",OR(G{r}="*",N(G{r})>N(K{r}))),"max above Universe (widening); ","")'
                f'&IF(AND(G{r}<>"*",N(G{r})<N(F{r})),"min > max; ","")'
                f'&IF(AND(E{r}="required",N(F{r})<1),"required needs min ≥ 1; ","")'
                f'&IF(AND(E{r}<>"required",N(F{r})>0),"min > 0 needs requirement required; ","")'
                f'&IF(AND(E{r}="conditional",I{r}=""),"condition missing; ",""))'
              f'&IF(AND(H{r}<>"",H{r}<>L{r},COUNTIF({CLA},H{r})=0,COUNTIF(Unions!$A$2:$A${UN_MAX},H{r})=0,COUNTIF({PR},H{r})=0,COUNTIF({PATA},H{r})=0),"value type not in Classes or Unions; ","")'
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

dv_list(ws_pr, 'Vocabulary closed', 'YesNo', PROP_MAX)
dv_list(ws_en, 'Status', 'Status', EN_MAX); dv_list(ws_pat, 'Status', 'Status', PAT_MAX)
for r in range(2, EN_MAX + 1):
    ws_en[f'G{r}'] = (f'=IF(A{r}="","",'
        f'IF(COUNTIFS({CLA},A{r},{CLB},"enumeration")=0,"enumeration not in Classes as kind enumeration; ","")'
        f'&IF(B{r}="","literal missing; ","")'
        f'&IF(COUNTIFS($A$2:$A${EN_MAX},A{r},$B$2:$B${EN_MAX},B{r})>1,"duplicate literal; ","")'
        f'&IF(AND(C{r}<>"",COUNTIFS($A$2:$A${EN_MAX},A{r},$C$2:$C${EN_MAX},C{r})>1),"duplicate value; ","")'
        f'&IF(OR(ISNUMBER(SEARCH(" ",B{r})),ISNUMBER(SEARCH("_",B{r})),ISNUMBER(SEARCH("-",B{r})),ISNUMBER(SEARCH(":",B{r}))),"literal is not an identifier (D41); ",""))')
for r in range(2, PAT_MAX + 1):
    ws_pat[f'G{r}'] = (f'=IF(A{r}="","",'
        f'IF(LEFT(A{r},9)<>"patterns:","pattern must be in the patterns package (patterns:...); ","")'
        f'&IF(COUNTIF($A$2:$A${PAT_MAX},A{r})>1,"duplicate pattern; ","")'
        f'&IF(B{r}="","base type missing; ","")'
        f'&IF(C{r}="","regex missing; ",""))')
# Checks sheet
ws_k['A1'] = 'Sheet'; ws_k['B1'] = 'Rows with problems'; ws_k['C1'] = 'Rows'; ws_k['D1'] = 'Open rows'
for c in 'ABCD':
    ws_k[f'{c}1'].font = Font(name=F, bold=True, color='FFFFFF', size=10); ws_k[f'{c}1'].fill = HDR_FILL
CHK = [('Classes', 'T', 'A', 'K', CLASS_MAX), ('Properties', 'AA', 'B', 'P', PROP_MAX), ('Unions', 'G', 'A', 'E', UN_MAX),
       ("'Profile selection'", 'O', 'B', 'M', PS_MAX), ('Rules', 'P', 'A', 'J', RULE_MAX),
       ("'Property catalogue'", 'Q', 'A', 'O', CAT_MAX), ('Enumerations', 'G', 'A', 'E', EN_MAX), ('Patterns', 'G', 'A', 'E', PAT_MAX)]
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

for ws, h, mx in [(ws_c, 'Check', CLASS_MAX), (ws_pr, 'Check', PROP_MAX), (ws_u, 'Check', UN_MAX), (ws_ps, 'Check', PS_MAX), (ws_r, 'Check', RULE_MAX), (ws_cat, 'Check', CAT_MAX), (ws_en, 'Check', EN_MAX), (ws_pat, 'Check', PAT_MAX)]:
    flag_check(ws, h, mx)
for ws, mx in [(ws_c, CLASS_MAX), (ws_pr, PROP_MAX), (ws_u, UN_MAX), (ws_ps, PS_MAX), (ws_r, RULE_MAX), (ws_p, 30), (ws_comp, 20), (ws_n, 60), (ws_cat, CAT_MAX), (ws_en, EN_MAX), (ws_pat, PAT_MAX)]:
    status_fmt(ws, 'Status', mx)

# ---------------------------------------------------------------- final column layout (D43 drops, new A2 columns placed)
from openpyxl.utils import get_column_letter
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.worksheet.cell_range import MultiCellRange
from wb_schema import FINAL
_maps = {}
for sname, final in FINAL.items():
    ws = wb[sname]
    hdr = [c.value for c in ws[1]]
    unknown = [h for h in final if h not in hdr]
    if unknown: raise SystemExit(f'{sname}: final layout names unknown columns {unknown}')
    _maps[sname] = {get_column_letter(i + 1): (get_column_letter(final.index(h) + 1) if h in final else None) for i, h in enumerate(hdr)}
_REF = re.compile(r"(?:(?:'([^']+)'|([A-Za-z]+))!)?(\$?)([A-Z]{1,3})(\$?)(\d+)(?::(\$?)([A-Z]{1,3})(\$?)(\d+))?")
def _remap(formula, here):
    parts = formula.split('"')
    for i in range(0, len(parts), 2):
        def sub(mo):
            sheet = mo.group(1) or mo.group(2) or here
            if sheet not in _maps: return mo.group(0)
            mp = _maps[sheet]
            new = mp.get(mo.group(4), mo.group(4))
            new2 = mp.get(mo.group(8), mo.group(8)) if mo.group(8) else None
            if new is None or (mo.group(8) and new2 is None):
                raise SystemExit(f'formula in {here} refers to a dropped column of {sheet}: {formula[:100]}')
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
    for dv in ws.data_validations.dataValidation:
        if dv.formula1 and ws.title in _maps and not str(dv.formula1).startswith('=') and '!' not in str(dv.formula1):
            dv.formula1 = _remap('=' + str(dv.formula1), ws.title)[1:]
def _remap_range(rng, sname):
    m = _maps[sname]
    return ' '.join(re.sub(r'([A-Z]{1,3})(\d+)', lambda mo: (m.get(mo.group(1)) or mo.group(1)) + mo.group(2), part)
                    for part in rng.split() if all(m.get(L) is not None for L in re.findall(r'([A-Z]{1,3})\d+', part)))
for sname, m in _maps.items():
    ws = wb[sname]
    widths = {m[L]: ws.column_dimensions[L].width for L in m if m[L] and L in ws.column_dimensions}
    for dv in ws.data_validations.dataValidation:
        dv.sqref = MultiCellRange(_remap_range(str(dv.sqref), sname))
    ws.data_validations.dataValidation = [dv for dv in ws.data_validations.dataValidation if str(dv.sqref)]
    old = ws.conditional_formatting
    ws.conditional_formatting = ConditionalFormattingList()
    for cf in old:
        rng = _remap_range(str(cf.sqref), sname)
        if not rng: continue
        for rule in cf.rules:
            rule.formula = [_remap(f'={f}', sname)[1:] for f in rule.formula]
            ws.conditional_formatting.add(rng, rule)
    from openpyxl.utils import column_index_from_string
    cells = {}
    for (r, c), cell in list(ws._cells.items()):
        new = m.get(get_column_letter(c))
        if new is None: continue
        nc = column_index_from_string(new)
        cell.column = nc
        cells[(r, nc)] = cell
    ws._cells = cells
    for L in list(ws.column_dimensions.keys()):
        del ws.column_dimensions[L]
    for L, w in widths.items():
        if w: ws.column_dimensions[L].width = w
    ws.auto_filter.ref = f'A1:{get_column_letter(len(FINAL[sname]))}{ws.max_row}'

wb.save(os.environ.get('CDIF_WB_OUT', os.path.join(HERE, 'CDIF_profile_workbook.xlsx')))
print('saved')
