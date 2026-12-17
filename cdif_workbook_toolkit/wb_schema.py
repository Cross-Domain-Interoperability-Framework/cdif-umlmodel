"""Column schema of the CDIF profile workbook (D27/A1): the input columns kept in CSV, per sheet,
and the final column order of each sheet (input + computed). CSV files in workbook_src/ are the source;
wb_build.py builds the xlsx from them, wb_export.py writes an edited xlsx back to CSV."""
SHEETS = {   # sheet name -> (csv file, input columns in final order)
    'Profiles': ('profiles.csv', ['ID', 'Title', 'Version', 'conformsTo', 'Profile root', 'Depends on', 'Status', 'Acronym', 'Subtitle', 'Documentation URI', 'Field-level documentation URI', 'Repeatable value form']),
    'Composites': ('composites.csv', ['ID', 'Title', 'Version', 'Members', 'Entry IRI', 'Status', 'Notes']),   # D92
    'Namespaces': ('namespaces.csv', ['Prefix', 'Title', 'Namespace IRI', 'XMI prefix', 'XMI namespace IRI', 'Source release', 'Source file', 'Status', 'Notes', 'Acronym', 'Subtitle', 'Documentation URI', 'Field-level documentation URI']),
    'Classes': ('classes.csv', ['Class', 'Kind', 'Abstract', 'Specializes', 'Type values', 'Co-types', 'Identity',
                                'Source IG', 'Basis', 'Status', 'Decision refs', 'Schema text (as found)', 'Issue / divergence', 'Resolution']),
    'Properties': ('properties.csv', ['Class', 'Property', 'Source', 'Source IG', 'Value type', 'Embedding', 'Min', 'Max', 'JSON shape',
                                      'Ordered', 'Allowed values / vocabulary', 'Vocabulary closed', 'Pattern / format', 'Default value',
                                      'Basis', 'Maps to', 'Range check', 'Rule refs', 'Status', 'Decision refs', 'IG text (as found)',
                                      'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Min value', 'Max value', '1.1 key']),
    'Property catalogue': ('property_catalogue.csv', ['Property', 'Serialized key', 'Widest type', 'Min', 'Max', 'Extension rationale', 'Status', 'Notes']),
    'Unions': ('unions.csv', ['Union', 'Alternative', 'Alternative type', 'Embedding', 'Status', 'Notes']),
    'Enumerations': ('enumerations.csv', ['Enumeration', 'Literal', 'Value', 'Source IG', 'Status', 'Notes']),
    'Patterns': ('patterns.csv', ['Pattern', 'Base type', 'Regex', 'Source IG', 'Status', 'Notes']),
    'Profile selection': ('profile_selection.csv', ['Profile', 'Class', 'Property', 'Included', 'Requirement', 'Min', 'Max', 'Value type',
                                                    'Condition', 'Status', 'Notes']),
    'Rules': ('rules.csv', ['ID', 'Profile', 'Applies to', 'Kind', 'If', 'Then', 'Properties (group kinds)', 'Severity', 'Status',
                            'Decision refs', 'Description', 'Schema text (as found)', 'Issue / divergence', 'Resolution']),
}
FINAL = {    # final column order of sheets whose computed columns sit between input columns
    'Profiles': SHEETS['Profiles'][1],
    'Classes': ['Class', 'Kind', 'Abstract', 'Specializes', 'Type values', 'Co-types', 'Identity', 'Source IG', 'Basis',
                'Status', 'Decision refs', 'Source definition', 'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Check'],
    'Properties': ['Class', 'Property', 'Source', 'Source IG', 'Value type', 'Embedding', 'Min', 'Max', 'JSON shape', 'Ordered',
                   'Allowed values / vocabulary', 'Vocabulary closed', 'Pattern / format', 'Default value', 'Basis', 'Maps to',
                   'Range check', 'Rule refs', 'Status', 'Decision refs', 'Source definition', 'IG text (as found)',
                   'Schema text (as found)', 'Issue / divergence', 'Resolution', 'Key', 'Check', 'Catalogue link', 'Min value', 'Max value', '1.1 key'],
    'Property catalogue': ['Property', 'Serialized key', 'Widest type', 'Min', 'Max', 'Source definition', 'Source range', 'Source domain',
                           'Range extension', 'Domain extension', 'Extension rationale', 'Used by', 'Status', 'Notes', 'Check'],
}

# D72 (GQ-20): primitive types the generator writes, with their package and the primitive they narrow (D63).
# value_type = usable as a Value type in the workbook; Regex and RuleText type the information data types (D36, D22).
PRIMITIVES = {
    'String': {'package': 'UML', 'base': '', 'value_type': True}, 'Boolean': {'package': 'UML', 'base': '', 'value_type': True},
    'Integer': {'package': 'UML', 'base': '', 'value_type': True},
    'xsd:anyURI': {'package': 'xsd', 'base': 'String', 'value_type': True}, 'xsd:decimal': {'package': 'xsd', 'base': '', 'value_type': True},
    'xsd:date': {'package': 'xsd', 'base': 'String', 'value_type': True}, 'xsd:dateTime': {'package': 'xsd', 'base': 'String', 'value_type': True},
    'xsd:gYear': {'package': 'xsd', 'base': 'String', 'value_type': True}, 'xsd:gYearMonth': {'package': 'xsd', 'base': 'String', 'value_type': True},
    'xsd:language': {'package': 'xsd', 'base': 'String', 'value_type': True},
    'geosparql:wktLiteral': {'package': 'geosparql', 'base': '', 'value_type': True},
    'common:Regex': {'package': 'common', 'base': 'String', 'value_type': False}, 'common:RuleText': {'package': 'common', 'base': 'String', 'value_type': False},
}

# D83 (1), D46 R2: lexical spaces of the string-based xsd types (XML Schema 1.1 Part 2: Datatypes, section 3.3), as
# ECMA 262 regular expressions for JSON Schema pattern and SHACL sh:pattern; instances write these values as plain
# strings. anyURI has an almost unconstrained lexical space: only whitespace is excluded.
_TZ = r'(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?'
_YEAR = r'-?([1-9][0-9]{3,}|0[0-9]{3})'
LEXICAL_PATTERNS = {
    'xsd:anyURI': r'^\S*$',
    'xsd:date': '^' + _YEAR + r'-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])' + _TZ + '$',
    'xsd:dateTime': '^' + _YEAR + r'-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|24:00:00(\.0+)?)' + _TZ + '$',
    'xsd:gYear': '^' + _YEAR + _TZ + '$',
    'xsd:gYearMonth': '^' + _YEAR + r'-(0[1-9]|1[0-2])' + _TZ + '$',
    'xsd:language': r'^[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*$',
}
