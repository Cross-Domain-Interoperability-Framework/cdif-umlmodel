"""Index of the 1.1 JSON Schemas: every object node with properties, its class (from @type and path) and per-property facts."""
import json, os, re, sys
SCHEMAS = {'cdifCore': 'cdifCoreStructuredSchema.json', 'cdifDiscovery': 'cdifDiscoveryStructuredSchema.json',
           'cdifDataDescription': 'cdifDataDescriptionStructuredSchema.json', 'cdifDataStructure': 'cdifDataStructureStructuredSchema.json',
           'cdifCodelist': 'CDIFCodelistProfileStructuredSchema.json', 'cdifConceptScheme': 'cdifConceptSchemeStructuredSchema.json',
           'cdifManifest': 'cdifManifestStructuredSchema.json'}
def type_tokens(t):
    """@type constraint -> list of type CURIEs"""
    if not isinstance(t, dict): return []
    out = []
    for k in ('const', 'default'):
        v = t.get(k)
        if isinstance(v, str): out.append(v)
        if isinstance(v, list): out += [x for x in v if isinstance(x, str)]
    c = t.get('contains')
    if isinstance(c, dict):
        if 'const' in c: out.append(c['const'])
        out += [x for x in c.get('enum', []) if isinstance(x, str)]
    for k in ('allOf', 'anyOf'):
        for b in t.get(k, []) or []:
            out += type_tokens(b)
    if isinstance(t.get('items'), dict): out += type_tokens(t['items'])
    return list(dict.fromkeys(out))
def summarize(node, root, depth=0):
    """value alternatives of a property node -> list of tokens"""
    if not isinstance(node, dict) or depth > 6: return []
    if '$ref' in node:
        name = node['$ref'].split('/')[-1]
        tgt = root.get('$defs', {}).get(name, {})
        if set(tgt.get('properties', {}).keys()) == {'@id'}: return ['@id']
        return [f'${name}']
    toks = []
    t = node.get('type')
    if node.get('properties') is not None and set(node['properties'].keys()) <= {'@id'}: toks.append('@id')
    elif node.get('properties'):
        tt = type_tokens(node['properties'].get('@type'))
        toks.append('{' + '|'.join(tt) + '}' if tt else '{object}')
    elif t == 'array' and 'items' in node:
        toks += summarize(node['items'], root, depth + 1)
    elif isinstance(t, str) and t not in ('object', 'array'):
        toks.append(t + (':' + node['format'] if node.get('format') else '') + ('~' + node['pattern'] if V2_READING and node.get('pattern') else ''))
    elif isinstance(t, list):
        toks += [x for x in t if x != 'array']
    if 'enum' in node: toks.append('enum(' + ','.join(map(str, node['enum']))[:60] + ')')
    for k in ('anyOf', 'oneOf', 'allOf'):
        for b in node.get(k, []) or []:
            toks += summarize(b, root, depth + 1)
    return list(dict.fromkeys(toks))
def allows_array(v, root, depth=0):
    """Whether a property node accepts an array, also through a $ref and anyOf / oneOf branches (the 2.0 schemas write
    'a single value or an array' as anyOf, or as a $ref to such a $def, e.g. LangStringOrString)."""
    if not isinstance(v, dict) or depth > 6: return False
    t = v.get('type')
    if t == 'array' or (isinstance(t, list) and 'array' in t): return True
    if '$ref' in v and v['$ref'].startswith('#/$defs/'):
        return allows_array(root.get('$defs', {}).get(v['$ref'].split('/')[-1]), root, depth + 1)
    return any(allows_array(b, root, depth + 1) for k in ('anyOf', 'oneOf') for b in v.get(k, []) or [])
V2_READING = False   # set by align-2.0: an array alternative counts as array (allows_array) and if / not blocks are
                     # not nodes; False keeps the reading the 1.1 comparison was built with
def walk(node, root, path, out, iftype=None):
    if isinstance(node, dict):
        if '@context' in path: return
        props = node.get('properties')
        if isinstance(props, dict) and props and set(props) - {'@id', '@context'}:
            req = list(node.get('required', []) or []); oneof = []
            for br in node.get('allOf', []) or []:
                if isinstance(br, dict) and 'properties' not in br:
                    req += br.get('required', []) or []
                    for alt in br.get('anyOf', []) or []: oneof += alt.get('required', []) or []
            for alt in node.get('anyOf', []) or []:
                if isinstance(alt, dict) and 'properties' not in alt: oneof += alt.get('required', []) or []
            out.append({'path': path, 'types': type_tokens(props.get('@type')) or (iftype or []), 'required': req, 'oneof': oneof,
                        'props': {k: {'array': allows_array(v, root) if V2_READING else
                                               v.get('type') == 'array' or (isinstance(v.get('type'), list) and 'array' in v['type']),
                                      'minItems': v.get('minItems'), 'alts': summarize(v, root)} for k, v in props.items() if isinstance(v, dict)}})
        it = None
        if isinstance(node.get('if'), dict) and 'then' in node:
            it = type_tokens((node['if'].get('properties') or {}).get('@type'))
        for k, v in node.items():
            if V2_READING and k in ('if', 'not'):
                continue             # 2.0: a condition's 'required' tests a property, it does not require it
            walk(v, root, path + [k], out, it if k == 'then' else None)
    elif isinstance(node, list):
        for i, v in enumerate(node): walk(v, root, path + [i], out)
def index(dirpath):
    res = {}
    for prof, f in SCHEMAS.items():
        root = json.load(open(os.path.join(dirpath, f)))
        out = []
        walk(root, root, [], out)
        res[prof] = out
    return res
if __name__ == '__main__':
    idx = index(sys.argv[1])
    for p, nodes in idx.items():
        print(p, len(nodes))
        for n in nodes[:60]:
            keyp = [x for x in n['path'] if isinstance(x, str) and x not in ('properties', 'items', 'anyOf', 'allOf', 'oneOf', 'then', 'if', 'else')]
            print('   ', '/'.join(keyp[-3:])[:50].ljust(50), n['types'][:3], len(n['props']))
