"""JSON Schema 2020-12 profile artifacts: <profile>.schema.json (artifact specification, sections 4 to 9).

Open (D82 (3)): a property the profile does not select passes. The root check is the entry point's, and so is the
composition of a composite profile's members (out/entrypoints/, D75 (1), D84 (2), D92; a profile stands alone, D93); the properties no CDIF profile selects are listed by
<profile>.unselected.schema.json, a report for review, not a validity test (D88).

Layout of one file:
  $defs/<prefix>.<Local>     one entry per class the profile selects (flattened, D16), and a stub entry (Type values and
                             identity only) per class a selected property reaches that the profile does not select (A3)
  $defs/idRef, langString, wktLiteral     helpers (section 4)
  $defs/walk                 only where a selected class is not reachable through the profile's own properties (A2)
  root                       anyOf of the root classes' entries (D83 (8): at least one root)
"""
from __future__ import annotations
import json
from .resolved import ResolvedModel, RProperty, RClass, Alt, INF
from .docs import rst_to_text, code_blocks
from generator.rule_grammar import _unquote as unquote

SCHEMA = 'https://json-schema.org/draft/2020-12/schema'
IRI_PATTERN = '^(?!_:)'                     # interface specification 4.3: an IRI, never a blank-node label
NONEMPTY = {'type': 'string', 'minLength': 1}
LISTOBJ = {'type': 'object', 'required': ['@list']}
EMPTY = {'anyOf': [{'type': 'null'}, {'type': 'array', 'maxItems': 0},
                   {'allOf': [LISTOBJ, {'properties': {'@list': {'maxItems': 0}}}]}]}
IDREF_ONLY = {'type': 'object', 'required': ['@id'], 'maxProperties': 1}


def dname(c: str) -> str:
    return c.replace(':', '.')


def ref(c: str) -> dict:
    return {'$ref': f'#/$defs/{dname(c)}'}


# ---------------------------------------------------------------- value quantifiers (section 4: single, array, @list)

def every(s: dict) -> dict:
    return {'if': {'type': 'array'}, 'then': {'items': s},
            'else': {'if': LISTOBJ, 'then': {'properties': {'@list': {'items': s}}}, 'else': s}}


def some(s: dict) -> dict:
    return {'anyOf': [{'type': 'array', 'contains': s}, {'allOf': [LISTOBJ, {'properties': {'@list': {'contains': s}}}]},
                      {'allOf': [{'not': {'type': 'array'}}, {'not': LISTOBJ}, s]}]}


def count(m: int, n, s: dict | None = None) -> dict:
    """Number of values (or of values satisfying s) in m..n; n = None for unbounded."""
    def arr(extra):
        if s is None:
            d = {'minItems': m}
            if n is not None:
                d['maxItems'] = n
        else:
            d = {'contains': s, 'minContains': m}
            if n is not None:
                d['maxContains'] = n
        return {**extra, **d}
    ok1, ok0 = (m <= 1 and (n is None or n >= 1)), m == 0      # a single value counts 1 (if it satisfies s), else 0
    if s is None:
        single = True if ok1 else False
    else:
        single = True if ok1 and ok0 else s if ok1 else {'not': s} if ok0 else False
    return {'if': {'type': 'array'}, 'then': arr({}),
            'else': {'if': LISTOBJ, 'then': {'properties': {'@list': arr({})}}, 'else': single}}


def type_contains(types: list[str]) -> dict:
    return {'required': ['@type'], 'properties': {'@type': {'allOf': [
        {'anyOf': [{'const': t}, {'type': 'array', 'contains': {'const': t}}]} for t in types]}}}


def type_schema(types: tuple) -> dict:
    """Section 4: @type is a string or an array and contains the Type values; further types are allowed (D72 GQ-14)."""
    arr = {'type': 'array', 'items': {'type': 'string'}, 'allOf': [{'contains': {'const': t}} for t in types]}
    if len(types) == 1:
        return {'anyOf': [{'const': types[0]}, arr]}
    return arr


class NotExpressible(Exception):
    pass


# ---------------------------------------------------------------- the writer

class JsonSchemaWriter:
    def __init__(self, rm: ResolvedModel, profile: str):
        self.rm, self.p = rm, rm.profiles[profile]
        self.docs = rm.doc()
        self.trace: list[tuple[str, str, str]] = []          # (pointer, kind, origin)
        self.rule_report: list[dict] = []
        from .plan import ProfilePlan
        self.plan = ProfilePlan(rm, profile)
        self.selected, self.reach, self.gaps = self.plan.selected, self.plan.reach, self.plan.gaps

    # ------------------------------------------------------------ build
    def build(self) -> dict:
        p, rm = self.p, self.rm
        defs = {'idRef': {'type': 'object', 'description': 'A reference: an IRI node identifier only (D21, D55).',
                          'properties': {'@id': {'type': 'string', 'minLength': 1, 'pattern': IRI_PATTERN}},
                          'required': ['@id'], 'additionalProperties': False},
                'langString': {'type': 'object', 'description': 'A language-tagged string (D25, D60 (2)): rdf:langString.',
                               'properties': {'@value': dict(NONEMPTY), '@language': {'type': 'string', 'pattern': rm.lexical('xsd:language')}},
                               'required': ['@value', '@language']},
                'wktLiteral': {'type': 'object', 'description': 'A GeoSPARQL WKT literal (D46, D50).',
                               'properties': {'@type': {'const': 'geosparql:wktLiteral'}, '@value': dict(NONEMPTY)},
                               'required': ['@type', '@value']}}
        for h in ('idRef', 'langString', 'wktLiteral'):
            self.trace.append((f'#/$defs/{h}', 'helper', 'artifact specification section 4 (helper)'))
        for c in sorted(self.selected):
            defs[dname(c)] = self.class_def(c)
        for c in self.plan.stubs:
            defs[dname(c)] = self.stub_def(c)
        roots = [c for c in p.roots if rm.classes[c].role != 'abstract']        # unselected roots: their stub entry
        root = {'anyOf': [ref(c) for c in roots]}
        out = {'$schema': SCHEMA, '$id': f'{p.id}.schema.json',
               'title': f'{p.title} {p.version} - profile schema'.strip(),
               'description': self.profile_description(),
               'allOf': [root]}
        if self.gaps:
            defs['walk'] = self.walker()
            out['allOf'].append({'$ref': '#/$defs/walk'})
            self.trace.append(('#/$defs/walk', 'walker', 'assumption A2 (selected classes the profile cannot reach)'))
        out['$defs'] = defs
        return out

    def profile_description(self) -> str:
        p = self.p
        d = self.docs.text(self.docs.package(p.id), with_source=False)
        head = (f'Profile artifact of {p.id} ({p.conforms_to}). Open (D82 (3)): properties the profile does not select pass. '
                f'Validate records through the entry point {p.id}.entry.schema.json, which adds the root check (D75 (1), D84 (2)); '
                f'the profile stands alone (D93), and a composite profile\'s entry point composes it with others (D92); '
                f'{p.id}.unselected.schema.json lists '
                f'the properties no CDIF profile selects, for review, not as a validity test (D88). '
                f'Repeated values: {p.repeated_value_form} (D66). Generated from the resolved workbook model; do not edit.')
        return head + ('\n\n' + d if d else '')

    # ------------------------------------------------------------ classes
    def identity_props(self, k: RClass, props: dict, required: list):
        if k.identity == 'required':
            props['@id'] = {'type': 'string', 'minLength': 1, 'pattern': IRI_PATTERN}
            required.append('@id')
        elif k.identity == 'optional':
            props['@id'] = {'type': 'string', 'minLength': 1, 'pattern': IRI_PATTERN}
        elif k.identity == 'forbidden':
            props['@id'] = False                             # A4: forbidden = not allowed (interface specification 4.3)

    def class_def(self, c: str) -> dict:
        rm, k, sel = self.rm, self.rm.classes[c], self.selected[c]
        props, required, allof = {}, [], []
        if k.type_values:
            props['@type'] = type_schema(k.type_values); required.append('@type')
        self.identity_props(k, props, required)
        for curie, pr in sel.props.items():
            props[pr.key] = self.prop_schema(c, pr)
            if pr.required:
                required.append(pr.key)
            self.trace.append((f'#/$defs/{dname(c)}/properties/{pr.key}', 'property',
                               (pr.narrowed_by.where + ' (narrowing)') if pr.narrowed_by is not None else pr.row.where))
        for ct in k.co_types:                                # D18, D58
            if ct in self.selected:
                allof.append({'if': type_contains(list(rm.classes[ct].type_values)), 'then': ref(ct),
                              'description': f'Co-type {ct} (D18, D58): a node also typed so satisfies its schema.'})
        notes = self.rules_into(c, allof)
        desc = self.class_description(c, notes)
        d = {'$comment': f'class {c} ({k.row.where})', 'type': 'object', 'description': desc, 'properties': props}
        if required:
            d['required'] = required
        if allof:
            d['allOf'] = allof
        self.trace.append((f'#/$defs/{dname(c)}', 'class', k.row.where))
        return d

    def rules_into(self, c: str, allof: list) -> list[str]:
        notes = []
        for r in self.class_rules(c):
            s, how = self.rule_schema(r, c)
            self.rule_report.append({'rule': r.id, 'class': c, 'how': how})
            msg = self.docs.rule_message(r)
            if s is not None:
                allof.append({**s, 'description': f'{msg} [{r.severity}]'})
                notes.append(f'{msg} [{r.severity}, enforced]')
            else:
                notes.append(f'{msg} [{r.severity}, not checked by JSON Schema: {how}]')
            self.trace.append((f'#/$defs/{dname(c)}', f'rule {r.id}', r.row.where if hasattr(r.row, 'where') else r.id))
        return notes

    def class_description(self, c: str, notes: list[str]) -> str:
        parts = [self.docs.text(self.docs.cls(c))]
        sp = self.docs.selection(self.p.id, c)
        pn = rst_to_text('\n\n'.join(sp.get(x, '') for x in ('Definition', 'Explanatory notes') if sp.get(x)))
        if pn and 'the properties' not in pn[:60]:
            parts.append(f'Profile notes ({self.p.id}): {pn}')
        if notes:
            parts.append('Rules (D84 (3)):\n' + '\n'.join(f'- {n}' for n in notes))
        return '\n\n'.join(x for x in parts if x)

    def stub_def(self, c: str) -> dict:
        k, props, required = self.rm.classes[c], {}, []
        if k.type_values:
            props['@type'] = type_schema(k.type_values); required.append('@type')
        self.identity_props(k, props, required)
        allof = []
        notes = self.rules_into(c, allof)
        desc = (f'{c}: not selected by {self.p.id}. Only its Type values and identity are checked here; its properties '
                f'are open (A3).' + ('\n\nRules (D84 (3)):\n' + '\n'.join(f'- {n}' for n in notes) if notes else ''))
        d = {'$comment': f'stub {c} ({k.row.where}; A3)', 'type': 'object', 'description': desc, 'properties': props}
        if required:
            d['required'] = required
        if allof:
            d['allOf'] = allof
        self.trace.append((f'#/$defs/{dname(c)}', 'stub', k.row.where))
        return d

    def walker(self) -> dict:
        """A2: the selected classes this profile cannot reach through its own properties are applied wherever a node of
        their Type values occurs (like sh:targetClass)."""
        cond = []
        for c in sorted(self.gaps):
            k = self.rm.classes[c]
            if k.targeted:
                cond.append({'if': type_contains(list(k.type_values)), 'then': ref(c)})
        return {'description': 'Applies the entries of ' + ', '.join(sorted(self.gaps)) + ' to every node of their Type values '
                               '(assumption A2: selected by this profile, or carrying its rules, but reached by no property '
                               'the profile selects).',
                'anyOf': [{'type': ['string', 'number', 'boolean', 'null']},
                          {'type': 'array', 'items': {'$ref': '#/$defs/walk'}},
                          {'type': 'object', 'allOf': cond, 'additionalProperties': {'$ref': '#/$defs/walk'}}]}

    # ------------------------------------------------------------ properties
    def prop_schema(self, c: str, pr: RProperty) -> dict:
        v = self.value_schema(pr.alts)
        if pr.ordered:                                       # D35, D85 (B): {"@list"} or a plain array, at least one value
            lst = {'type': 'array', 'items': v, 'minItems': max(pr.lower, 1)}
            if pr.upper != INF:
                lst['maxItems'] = int(pr.upper)
            s = {'anyOf': [{'type': 'object', 'properties': {'@list': lst}, 'required': ['@list']},
                           dict(lst, uniqueItems=True)]}                          # D83 (4) for the plain array
        elif pr.upper > 1:
            arr = {'type': 'array', 'items': v, 'uniqueItems': True}          # D83 (4)
            if pr.lower >= 1:
                arr['minItems'] = pr.lower
            if pr.upper != INF:
                arr['maxItems'] = int(pr.upper)
            s = {'anyOf': [v, arr]} if self.p.repeated_value_form == 'single-or-array' and pr.lower <= 1 else arr
        else:
            s = dict(v)
        desc = self.prop_description(c, pr)
        if desc:
            s = {'description': desc, **s}
        if pr.default:                                       # section 6: Defaults
            s['default'] = {'@id': pr.default} if any(a.form == 'reference' for a in pr.alts) else (
                pr.default.lower() == 'true' if any(a.form == 'boolean' for a in pr.alts) else pr.default)
        ex = self.examples(c, pr)
        if ex:
            s['examples'] = ex
        return s

    def prop_description(self, c: str, pr: RProperty) -> str:
        d = self.docs.text(self.docs.prop(pr.owner, pr.curie))
        note = rst_to_text(self.docs.profile_note(self.p.id, c, pr.curie))
        if note:
            d = (d + '\n\n' if d else '') + f'Profile note ({self.p.id}): {note}'
        return d

    def examples(self, c: str, pr: RProperty) -> list:
        """Section 9: examples where an example parses as a value of the property."""
        out = []
        for b in code_blocks(self.docs.prop(pr.owner, pr.curie).get('Examples', '')):
            try:
                j = json.loads(b if b.lstrip().startswith(('{', '[')) else '{' + b + '}')
            except ValueError:
                continue
            if isinstance(j, dict) and pr.key in j:
                out.append(j[pr.key])
        return out

    def value_schema(self, alts: tuple) -> dict:
        ss = []
        for a in alts:
            s = self.alt_schema(a)
            if s not in ss:
                ss.append(s)
        return ss[0] if len(ss) == 1 else {'anyOf': ss}            # unions: anyOf, never oneOf (review 2 F26)

    def alt_schema(self, a: Alt) -> dict:
        rm, f = self.rm, a.form
        if f == 'string':
            return dict(NONEMPTY)
        if f == 'integer':
            return {'type': 'integer'}
        if f == 'boolean':
            return {'type': 'boolean'}
        if f == 'lexical':                                   # D46 R2, D83 (1): plain string in the lexical space
            return {'type': 'string', 'minLength': 1, 'pattern': rm.lexical(a.type)}
        if f == 'decimal':
            return {'type': 'number'}
        if f == 'wkt':
            return {'$ref': '#/$defs/wktLiteral'}
        if f == 'pattern':
            base = rm.pattern_base(a.type)
            s = {'type': 'string', 'minLength': 1, 'pattern': rm.pattern(a.type)}
            if base in rm.wb.patterns or base in ('xsd:anyURI', 'xsd:date', 'xsd:dateTime', 'xsd:gYear', 'xsd:gYearMonth', 'xsd:language'):
                s['allOf'] = [{'pattern': rm.lexical(base)}]
            return s
        if f == 'enum':
            return {'type': 'string', 'enum': rm.enum_values(a.type)}
        if f == 'langString':
            return {'$ref': '#/$defs/langString'}
        if f == 'reference':
            return {'$ref': '#/$defs/idRef'}
        if a.embedding == 'reference':
            return {'$ref': '#/$defs/idRef'}
        if a.embedding == 'either':
            return {'anyOf': [ref(a.type), {'$ref': '#/$defs/idRef'}]}
        return ref(a.type)

    # ------------------------------------------------------------ rules (section 7)
    def class_rules(self, c: str):
        return self.plan.class_rules(c)

    def rule_schema(self, r, c: str):
        """(schema, how) or (None, reason). Warnings are notes (no severities in JSON Schema)."""
        if r.kind == 'scope':
            return None, 'scope (D90): narrows the SHACL targets of the class; nothing to check on the JSON node'
        if r.warning:
            return None, 'warning'
        try:
            t = RuleTranslator(self.rm, self.p, c)
            parts = []
            if r.then_ast is not None:
                parts += [t.effect(e, [c]) for e in r.then_ast[1]]
            if r.group:
                parts.append(t.group(r.kind, r.group, [c]))
            eff = parts[0] if len(parts) == 1 else {'allOf': parts}
            if r.if_ast is not None:
                return {'if': t.cond(r.if_ast, [c]), 'then': eff}, 'enforced'
            return eff, 'enforced'
        except NotExpressible as e:
            return None, str(e)


class RuleTranslator:
    """Rule grammar AST -> JSON Schema on the node (section 7). Raises NotExpressible for graph-only constructs."""

    def __init__(self, rm, profile, cls):
        self.rm, self.p, self.cls = rm, profile, cls

    def steps(self, path, ctx):
        """[(key, RProperty)] for a path of plain property steps; NotExpressible for inverse and this."""
        out, cur = [], ctx
        for st in path[1]:
            if st[0] == 'oneOrMore':
                raise NotExpressible('one or more of PATH (graph only)')
            if st[0] != 'prop':
                raise NotExpressible('inverse path or this (graph only)')
            pr = self.rm.step_prop(cur, st[1])
            if pr is None:
                raise NotExpressible(f'path step {st[1]} not resolved')
            out.append((pr.key, pr))
            cur = self.rm.step_targets(pr) or cur
        return out

    @staticmethod
    def refs_possible(pr) -> bool:
        return any(a.form == 'reference' or (a.form == 'class' and a.embedding in ('reference', 'either')) for a in pr.alts)

    @staticmethod
    def refs_only(pr) -> bool:
        return all(a.form == 'reference' or (a.form == 'class' and a.embedding == 'reference') for a in pr.alts)

    def along(self, path, ctx, final, quant, inspects: bool):
        """Apply `final` (a schema on the end values) along a path; quant = some | every for every step. References are
        opaque to JSON Schema: where a step may hold {"@id"} references and the inner schema looks into nodes, a reference
        passes (A6); where the step holds references only, the construct is graph-only."""
        st = self.steps(path, ctx)

        def build(i):
            key, pr = st[i]
            inner = final if i == len(st) - 1 else build(i + 1)
            looks = inspects or i < len(st) - 1
            if looks and self.refs_only(pr):
                raise NotExpressible('@type or properties of a reference (graph only)')
            if looks and self.refs_possible(pr):
                inner = {'anyOf': [IDREF_ONLY, inner]}
            q = some(inner) if quant == 'some' else every(inner)
            s = {'properties': {key: q}}
            if quant == 'some':
                s['required'] = [key]
            return s
        return build(0)

    # conditions on a node --------------------------------------------------
    def cond(self, c, ctx) -> dict:
        tag = c[0]
        if tag == 'and':
            return {'allOf': [self.cond(c[1], ctx), self.cond(c[2], ctx)]}
        if tag == 'or':
            return {'anyOf': [self.cond(c[1], ctx), self.cond(c[2], ctx)]}
        if tag == 'not':
            return {'not': self.cond(c[1], ctx)}
        if tag == 'typeContains':
            return type_contains(self.rm.type_of(c[1]))
        if tag == 'literal':
            return {'anyOf': [{'not': {'type': 'object'}}, {'type': 'object', 'required': ['@value']}]}
        if tag == 'composed':
            raise NotExpressible('profiles A and B composed: needs the entry point (A7)')
        if tag == 'hasType':
            raise NotExpressible('PATH has type X (graph only)')
        if tag == 'present':
            return self.present(c[1], ctx)
        if tag == 'absent':
            return {'not': self.present(c[1], ctx)}
        if tag == 'hasValue':
            return self.along(c[1], ctx, self.value_eq(c[2]), 'some', False)
        if tag == 'matches':
            return self.along(c[1], ctx, self.vpred(('matches', c[2])), 'every', False)
        raise NotExpressible(f'condition {tag}')

    def present(self, path, ctx):
        st = self.steps(path, ctx)
        if len(st) == 1:
            k = st[0][0]
            return {'required': [k], 'properties': {k: {'not': EMPTY}}}
        last = ('path', path[1][-1:])
        head = ('path', path[1][:-1])
        tail_ctx = self.rm.step_targets(st[-2][1]) or ctx
        return self.along(head, ctx, self.present(last, tail_ctx), 'some', True)

    def value_eq(self, v) -> dict:
        kind, val = v
        if kind == 'iri':
            iri = val[1:-1]
            return {'type': 'object', 'required': ['@id'], 'properties': {'@id': {'enum': self.iri_forms(iri)}}}
        if kind == 'curie':
            return {'type': 'object', 'required': ['@id'], 'properties': {'@id': {'enum': [val, self.rm.expand(val)]}}}
        if kind == 'string':
            s = unquote(val)
            return {'anyOf': [{'const': s}, {'type': 'object', 'required': ['@value'], 'properties': {'@value': {'const': s}}}]}
        if kind == 'boolean':                                            # D87 (R-DD-14)
            b = val == 'true'
            return {'anyOf': [{'const': b}, {'type': 'object', 'required': ['@value'], 'properties': {'@value': {'const': b}}}]}
        return {'const': float(val) if '.' in val else int(val)}

    def iri_forms(self, iri: str) -> list[str]:
        out = [iri]
        for p, ns in sorted(self.rm.ns.items()):
            if iri.startswith(ns) and len(iri) > len(ns):
                out.append(f'{p}:{iri[len(ns):]}')
        return out

    # value predicates -------------------------------------------------------
    def vpred(self, p) -> dict:
        tag = p[0]
        if tag == 'not':
            return {'not': self.vpred(p[1])}
        if tag == 'matches':
            rx = unquote(p[1])
            return {'anyOf': [{'type': 'string', 'pattern': rx},
                              {'type': 'object', 'required': ['@value'], 'properties': {'@value': {'type': 'string', 'pattern': rx}}},
                              {'type': 'object', 'required': ['@id'], 'not': {'required': ['@value']},
                               'properties': {'@id': {'pattern': rx}}}]}
        if tag == 'between':
            return {'minimum': p[1], 'maximum': p[2]}
        if tag == 'atLeast':
            return {'minimum': p[1]}
        if tag == 'atMost':
            return {'maximum': p[1]}
        if tag == 'inNamespace':
            import re
            return {'type': 'object', 'required': ['@id'], 'properties': {'@id': {'pattern': '^' + re.escape(p[1][1:-1])}}}
        if tag in ('valueOf', 'inScheme'):
            raise NotExpressible(f'{tag} (graph only)')
        raise NotExpressible(f'value predicate {tag}')

    # effects ----------------------------------------------------------------
    def effect(self, e, ctx) -> dict:
        tag = e[0]
        if tag == 'requirement':
            parts = []
            for path in e[1]:
                pres = self.present(path, ctx)
                parts.append(pres if e[2] == 'required' else {'not': pres})
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if tag == 'cardinality':
            lo, hi = e[2].split('..')
            lo, hi = int(lo), (None if hi == '*' else int(hi))
            parts = []
            for path in e[1]:
                st = self.steps(path, ctx)
                if len(st) != 1:
                    raise NotExpressible('cardinality over a longer path')
                k = st[0][0]
                s = {'properties': {k: count(lo, hi)}}
                if lo >= 1:
                    s = {'allOf': [self.present(path, ctx), s]}
                parts.append(s)
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if tag == 'restrictedTo':
            alts = [type_contains(self.rm.type_of(x)) for x in e[2]]
            parts = [self.along(path, ctx, {'anyOf': alts}, 'every', True) for path in e[1]]
            return parts[0] if len(parts) == 1 else {'allOf': parts}
        if tag == 'items':
            st = self.steps(e[2], ctx)
            inner_ctx = self.rm.step_targets(st[-1][1]) or ctx
            return self.along(e[2], ctx, self.cond(e[3], inner_ctx), e[1], True)
        if tag == 'exactly':
            st = self.steps(e[1], ctx)
            if len(st) != 1:
                raise NotExpressible('has exactly over a longer path')
            key, pr = st[0]
            if self.refs_possible(pr):
                raise NotExpressible('counting items that may be references (graph only)')
            inner = self.cond(e[3], self.rm.step_targets(pr) or ctx)
            return {'properties': {key: count(e[2], e[2], inner)}, **({'required': [key]} if e[2] >= 1 else {})}
        if tag == 'values':
            path, filt, pred = e[1], e[2], e[3]
            st = self.steps(path, ctx)
            inner_ctx = self.rm.step_targets(st[-1][1]) or ctx
            if pred is None:
                return self.along(path, ctx, self.cond(filt, inner_ctx), 'every', True)
            ps = self.vpred(pred)
            if filt is not None:
                fs = self.cond(filt, inner_ctx)
                ps = {'if': fs, 'then': ps}
            return self.along(path, ctx, ps, 'every', filt is not None and filt[0] != 'literal')
        if tag == 'holds':
            return self.cond(e[1], ctx)
        raise NotExpressible({'countEquals': 'count of P equals count of Q (graph only)', 'equals': 'P equals Q (graph only)',
                              'disjoint': 'P disjoint with Q (graph only)', 'uniqueLang': 'unique per language (no JSON Schema form)',
                              'lessThan': 'comparison of two properties (no JSON Schema form)',
                              'atMostPath': 'comparison of two properties (no JSON Schema form)'}.get(tag, tag))

    def group(self, kind, groups, ctx) -> dict:
        def pres(g):
            ss = [self.present(('path', [('prop', x)]), ctx) for x in g]
            return ss[0] if len(ss) == 1 else {'anyOf': ss}
        gs = [pres(g) for g in groups]
        if kind == 'at-least-one-of':
            return {'anyOf': gs}
        if kind == 'exactly-one-of':
            return {'oneOf': gs}
        if kind == 'mutually-exclusive':
            pairs = [{'not': {'allOf': [gs[i], gs[j]]}} for i in range(len(gs)) for j in range(i + 1, len(gs))]
            return pairs[0] if len(pairs) == 1 else {'allOf': pairs}
        raise NotExpressible(f'group kind {kind}')


def write(rm: ResolvedModel, profile: str) -> tuple[dict, JsonSchemaWriter]:
    w = JsonSchemaWriter(rm, profile)
    return w.build(), w
