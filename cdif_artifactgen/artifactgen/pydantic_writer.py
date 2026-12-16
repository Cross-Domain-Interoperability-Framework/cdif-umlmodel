"""Pydantic v2 profile modules (artifact specification, sections 5 to 9): one module per profile, <profile>.py.

Per selected class a model (flattened fields, aliased to the keys; type_ aliased to @type, id to @id), stub models for
reached classes the profile does not select (A3), the rules as model validators (violations raise, warnings warn,
D84 (8)), co-types as validators (D18; A8), and validate(document) for a record: the root classes, the duplicate-@id
check and the A2 targets. Pydantic entry modules (a profile with its dependencies) are left out (README assumption).
"""
from __future__ import annotations
import keyword, re
from pydantic import BaseModel
from generator.load import local, prefix
from generator.rule_grammar import _unquote as unquote
from .resolved import ResolvedModel, RProperty, Alt, INF
from .docs import rst_to_text

RESERVED = set(dir(BaseModel)) | {'type_', 'id', 'TYPE_VALUES', 'IDENTITY', 'CLASS'}


class NotExpressible(Exception):
    pass


def cname(c: str) -> str:
    p, l = c.split(':', 1)
    return p[:1].upper() + p[1:] + l[:1].upper() + l[1:]


def q(s: str) -> str:
    return repr(s)


class PydanticWriter:
    def __init__(self, rm: ResolvedModel, profile: str, js_writer):
        self.rm, self.p = rm, rm.profiles[profile]
        self.docs = rm.doc()
        self.js = js_writer                                   # reach, gaps and stubs as the JSON Schema writer computed them
        self.plan = js_writer.plan
        self.selected = self.plan.selected
        self.stubs = self.plan.stubs
        self.aliases: dict[str, str] = {}                     # pattern type aliases defined at module level
        self.rule_report: list[dict] = []
        self.graph_only: list[str] = []
        self.trace: list[tuple[str, str, str]] = []

    # ------------------------------------------------------------ types
    def alias(self, name: str, expr: str) -> str:
        self.aliases.setdefault(name, expr)
        return name

    def alt_type(self, a: Alt) -> str:
        rm, f = self.rm, a.form
        if f == 'string':
            return self.alias('NonEmpty', 'Annotated[StrictStr, StringConstraints(min_length=1)]')
        if f == 'integer':
            return 'StrictInt'
        if f == 'boolean':
            return 'StrictBool'
        if f == 'lexical':
            n = 'Xsd' + local(a.type)[:1].upper() + local(a.type)[1:]
            return self.alias(n, f'Annotated[StrictStr, StringConstraints(min_length=1, pattern={rm.lexical(a.type)!r})]')
        if f == 'decimal':
            return self.alias('Decimal', 'Union[StrictInt, StrictFloat]')
        if f == 'wkt':
            return 'rt.WktLiteral'
        if f == 'pattern':
            base = rm.pattern_base(a.type)
            n = local(a.type)
            extra = f', AfterValidator(rt.base_pattern({rm.lexical(base)!r}))' if base.startswith('xsd:') else ''
            return self.alias(n, f'Annotated[StrictStr, StringConstraints(min_length=1, pattern={rm.pattern(a.type)!r}){extra}]')
        if f == 'enum':
            return 'Literal[' + ', '.join(q(v) for v in rm.enum_values(a.type)) + ']'
        if f == 'langString':
            return 'rt.LangString'
        if f == 'reference' or a.embedding == 'reference':
            return 'rt.IdRef'
        if a.embedding == 'either':
            return f'Union[{cname(a.type)}, rt.IdRef]'
        return cname(a.type)

    def value_type(self, alts) -> str:
        ts = []
        for a in alts:
            t = self.alt_type(a)
            for x in (t[6:-1].split(', ') if t.startswith('Union[') and 'Annotated' not in t else [t]):
                if x not in ts:
                    ts.append(x)
        return ts[0] if len(ts) == 1 else 'Union[' + ', '.join(ts) + ']'

    def field_type(self, pr: RProperty) -> str:
        v = self.value_type(pr.alts)
        hi = None if pr.upper == INF else int(pr.upper)
        if pr.ordered:                                 # D35, D85 (B): {"@list"} or a plain array, at least one value
            lo = max(pr.lower, 1)
            lens = ', '.join([f'min_length={lo}'] + ([f'max_length={hi}'] if hi else []))
            return (f'Union[Annotated[rt.ListOf[{v}], AfterValidator(rt.list_len({lo}, {hi}))], '
                    f'Annotated[List[{v}], Field({lens}), AfterValidator(rt.unique)]]')
        if pr.upper > 1:
            lens = ', '.join(x for x in (f'min_length={pr.lower}' if pr.lower else '', f'max_length={hi}' if hi else '') if x)
            arr = f'Annotated[List[{v}], Field({lens}), AfterValidator(rt.unique)]' if lens else f'Annotated[List[{v}], AfterValidator(rt.unique)]'
            if self.p.repeated_value_form == 'single-or-array' and pr.lower <= 1:
                return f'Union[{v}, {arr}]'
            return arr
        return v

    # ------------------------------------------------------------ module
    def build(self) -> str:
        p = self.p
        classes = [self.class_code(c) for c in sorted(self.selected)] + [self.stub_code(c) for c in self.stubs]
        roots = [cname(c) for c in p.roots if self.rm.classes[c].role != 'abstract']
        targets = ', '.join(f'{tuple(self.rm.classes[c].type_values)!r}: {cname(c)}' for c in sorted(self.js.gaps)
                            if self.rm.classes[c].targeted)
        doc = (f'CDIF profile {p.id} ({p.conforms_to}): Pydantic models generated from the resolved workbook model; do not edit.\n\n'
               f'Open (D82 (3)): properties the profile does not select are kept as extra fields. A record of this profile must also\n'
               f'satisfy the profiles it depends on ({", ".join(p.depends_on) or "none"}); validate it with each of their modules\n'
               f'(Pydantic entry modules are not generated in this prototype).\n\n'
               f'Rules evaluated: violations raise ValidationError, warnings issue CdifRuleWarning (D84 (8)).\n'
               f'Rules not evaluated on the JSON document (graph only, or needing the entry point):\n'
               + ('\n'.join(f'  {x}' for x in sorted(set(self.graph_only))) or '  none') + '\n')
        head = [f'"""{doc}"""',
                'from __future__ import annotations',
                'import warnings',
                'from typing import Annotated, ClassVar, List, Literal, Optional, Union',
                'from pydantic import (AfterValidator, Field, StrictBool, StrictFloat, StrictInt, StrictStr, StringConstraints,',
                '                      TypeAdapter, model_validator)',
                'try:',
                '    from . import cdif_runtime as rt',
                'except ImportError:',
                '    import cdif_runtime as rt',
                '',
                f'PROFILE = {p.id!r}',
                f'CONFORMS_TO = {p.conforms_to!r}',
                f'DEPENDS_ON = {tuple(p.depends_on)!r}',
                'COMPOSED: set = {PROFILE}          # profiles composed in the record (rules with "profiles A and B composed", A7)',
                '']
        head += [f'{n} = {e}' for n, e in sorted(self.aliases.items())] + ['', '']
        tail = ['', '', '_MODELS = [' + ', '.join(cname(c) for c in sorted(self.selected)) + (', ' if self.stubs else '')
                + ', '.join(cname(c) for c in self.stubs) + ']',
                'for _m in _MODELS:',
                '    _m.model_rebuild()',
                '',
                f'Record = {roots[0] if len(roots) == 1 else "Union[" + ", ".join(roots) + "]"}',
                f'_TARGETS = {{{targets}}}',
                '_ADAPTER = TypeAdapter(Record)',
                '',
                '',
                'def validate(document: dict, composed: set | None = None):',
                '    """Validate a record of this profile: a root class (D83 (8)), the duplicate-@id check (D83 (4)) and the',
                '    classes selected but not reachable through this profile\'s properties (A2)."""',
                '    global COMPOSED',
                '    COMPOSED = set(composed or ()) | {PROFILE}',
                '    dup = rt.duplicate_ids(document)',
                '    if dup:',
                '        raise ValueError(f"two node objects share an @id: {\', \'.join(dup)}")',
                '    rec = _ADAPTER.validate_python(document)',
                '    rt.apply_targets(document, _TARGETS)',
                '    return rec',
                '']
        return '\n'.join(head) + '\n\n'.join(classes) + '\n'.join(tail)

    def field_names(self, props: dict) -> dict:
        out, used = {}, set()
        for curie, pr in props.items():
            n = local(pr.key).replace('-', '_')
            if n in used or n in RESERVED or keyword.iskeyword(n) or n.startswith('model_'):
                n = f'{prefix(curie)}_{n}'
                if keyword.iskeyword(n) or n in used or n in RESERVED:
                    n += '_'
            used.add(n); out[curie] = n
        return out

    def docstring(self, text: str, ind: str = '    ') -> str:
        text = text.replace('\\', '\\\\').replace('"""', '\\"\\"\\"')
        return f'{ind}"""{text}"""' if '\n' not in text else f'{ind}"""' + text.replace('\n', '\n' + ind) + f'\n{ind}"""'

    def class_code(self, c: str) -> str:
        rm, k, sel = self.rm, self.rm.classes[c], self.selected[c]
        parents = [x for x in k.parents if rm.classes[x].role == 'abstract']
        base = 'rt.CdifModel' if k.role == 'datatype' else 'rt.CdifNode'
        doc = self.docs.text(self.docs.cls(c))
        L = [f'class {cname(c)}({base}):', self.docstring(doc or c), '',
             f'    CLASS: ClassVar[str] = {c!r}']
        if base == 'rt.CdifNode':
            L += [f'    TYPE_VALUES: ClassVar[tuple] = {tuple(k.type_values)!r}', f'    IDENTITY: ClassVar[str] = {k.identity!r}']
        if parents:
            L.append(f'    ABSTRACT_PARENTS: ClassVar[tuple] = {tuple(parents)!r}       # D16: flattened, base classes for documentation')
        if k.type_values:
            L.append("    type_: Union[StrictStr, List[StrictStr]] = Field(alias='@type')")
        if k.identity == 'required':
            L.append("    id: str = Field(alias='@id', min_length=1, pattern=r'^(?!_:)')")
        elif k.identity == 'optional':
            L.append("    id: Optional[str] = Field(None, alias='@id', min_length=1, pattern=r'^(?!_:)')")
        names = self.field_names(sel.props)
        for curie, pr in sel.props.items():
            t = self.field_type(pr)
            desc = self.docs.text(self.docs.prop(pr.owner, pr.curie))
            note = rst_to_text(self.docs.profile_note(self.p.id, c, pr.curie))
            if note:
                desc = (desc + '\n\n' if desc else '') + f'Profile note ({self.p.id}): {note}'
            kw = [f'alias={pr.key!r}']
            if desc:
                kw.append(f'description={desc!r}')
            if pr.required and not pr.default:
                L.append(f'    {names[curie]}: {t} = Field({", ".join(kw)})')
            else:
                dflt = 'None'
                if pr.default:
                    if any(a.form == 'reference' for a in pr.alts):
                        dflt = f'rt.IdRef(**{{"@id": {pr.default!r}}})'
                    elif any(a.form == 'boolean' for a in pr.alts):
                        dflt = repr(pr.default.lower() == 'true')
                    else:
                        dflt = repr(pr.default)
                L.append(f'    {names[curie]}: {t if pr.default else "Optional[" + t + "]"} = Field({dflt}, {", ".join(kw)})')
            self.trace.append((f'{cname(c)}.{names[curie]}', 'field', pr.row.where))
        for ct in k.co_types:                                          # D18; A8
            if ct in self.selected:
                L += ['', '    @model_validator(mode=\'before\')', '    @classmethod', f'    def _cotype_{cname(ct)}(cls, d):',
                      f'        """Co-type {ct} (D18, D58): a node also typed so satisfies its model."""',
                      f'        if isinstance(d, dict) and rt.type_contains(d, {tuple(rm.classes[ct].type_values)!r}):',
                      f'            {cname(ct)}.model_validate(d)', '        return d']
        for r in self.class_rules(c):
            L += self.rule_code(r, c)
        self.trace.append((cname(c), 'class', k.row.where))
        return '\n'.join(L) + '\n'

    def stub_code(self, c: str) -> str:
        k = self.rm.classes[c]
        base = 'rt.CdifModel' if k.role == 'datatype' else 'rt.CdifNode'
        L = [f'class {cname(c)}({base}):',
             self.docstring(f'{c}: not selected by {self.p.id}. Only its Type values and identity are checked here (A3).'),
             '', f'    CLASS: ClassVar[str] = {c!r}']
        if base == 'rt.CdifNode':
            L += [f'    TYPE_VALUES: ClassVar[tuple] = {tuple(k.type_values)!r}', f'    IDENTITY: ClassVar[str] = {k.identity!r}']
        for r in self.class_rules(c):
            L += self.rule_code(r, c)
        self.trace.append((cname(c), 'stub', k.row.where))
        return '\n'.join(L) + '\n'

    # ------------------------------------------------------------ rules
    def class_rules(self, c):
        return self.plan.class_rules(c)

    def rule_code(self, r, c) -> list[str]:
        if r.kind == 'scope':
            self.rule_report.append({'rule': r.id, 'class': c, 'how': 'scope (D90): narrows the SHACL targets of the class; nothing to check on the JSON node'})
            self.graph_only.append(f'{r.id} on {c}: scope (D90): narrows the SHACL targets of the class; nothing to check on the JSON node')
            return []
        t = PyRules(self.rm, c)
        try:
            parts = []
            if r.then_ast is not None:
                parts += [t.effect(e, [c]) for e in r.then_ast[1]]
            if r.group:
                parts.append(t.group(r.kind, r.group, [c]))
            ok = ' and '.join(f'({x})' for x in parts) if len(parts) > 1 else parts[0]
            if r.if_ast is not None:
                ok = f'(not ({t.cond(r.if_ast, [c])})) or ({ok})'
            how = 'evaluated' + (' (profiles composed: uses COMPOSED, A7)' if t.uses_composed else '')
        except NotExpressible as e:
            self.rule_report.append({'rule': r.id, 'class': c, 'how': f'not evaluated: {e}'})
            self.graph_only.append(f'{r.id} on {c}: {e}')
            return []
        self.rule_report.append({'rule': r.id, 'class': c, 'how': how})
        self.trace.append((f'{cname(c)}._rule_{re.sub(r"[^A-Za-z0-9]", "_", r.id)}', f'rule {r.id}', getattr(r.row, 'where', r.id)))
        msg = self.docs.rule_message(r)
        fn = '_rule_' + re.sub(r'[^A-Za-z0-9]', '_', r.id)
        return ['', "    @model_validator(mode='after')", f'    def {fn}(self):',
                f'        """[{r.severity}] {msg.replace(chr(92), chr(92) * 2).replace(chr(34) * 3, "")}"""',
                '        n = rt.raw(self)',
                '        if not (' + ok + '):',
                f'            rt.report({r.id!r}, {r.severity!r}, {msg!r})', '        return self']


class PyRules:
    """Rule grammar AST -> a Python expression over the JSON node `n` (section 7, D84 (8))."""

    def __init__(self, rm, cls):
        self.rm, self.cls, self.uses_composed, self.depth = rm, cls, False, 0

    def var(self):
        self.depth += 1
        return f'v{self.depth}'

    def steps(self, path, ctx):
        out, cur = [], ctx
        for st in path[1]:
            if st[0] == 'oneOrMore':
                raise NotExpressible('one or more of PATH (graph only)')
            if st[0] != 'prop':
                raise NotExpressible('inverse path or this (graph only)')
            pr = self.rm.step_prop(cur, st[1])
            if pr is None:
                raise NotExpressible(f'step {st[1]} not resolved')
            out.append((pr.key, pr))
            cur = self.rm.step_targets(pr) or cur
        return out

    refs_possible = staticmethod(lambda pr: any(a.form == 'reference' or (a.form == 'class' and a.embedding in ('reference', 'either')) for a in pr.alts))
    refs_only = staticmethod(lambda pr: all(a.form == 'reference' or (a.form == 'class' and a.embedding == 'reference') for a in pr.alts))

    def values_expr(self, node: str, path, ctx, inspects: bool) -> str:
        """An expression for the list of values at the end of the path; references are opaque (A6): a step into a
        reference yields nothing, and the guard below keeps them out of node-inspecting conditions."""
        st = self.steps(path, ctx)
        expr = f'rt.get({node}, {st[0][0]!r})'
        for key, pr in st[1:]:
            v = self.var()
            expr = f'[x for {v} in {expr} for x in rt.get({v}, {key!r})]'
        last = st[-1][1]
        if inspects and self.refs_only(last):
            raise NotExpressible('@type or properties of a reference (graph only)')
        for key, pr in st[:-1]:
            if self.refs_only(pr):
                raise NotExpressible('path through references (graph only)')
        return expr

    def along(self, node, path, ctx, f, quant, inspects):
        xs = self.values_expr(node, path, ctx, inspects)
        st = self.steps(path, ctx)
        v = self.var()
        inner = f(v)
        if inspects and self.refs_possible(st[-1][1]):
            inner = f'rt.is_ref({v}) or ({inner})'
        return f'rt.{quant}({xs}, lambda {v}: {inner})'

    # conditions ------------------------------------------------------------
    def cond(self, c, ctx, node='n') -> str:
        tag = c[0]
        if tag == 'and':
            return f'({self.cond(c[1], ctx, node)}) and ({self.cond(c[2], ctx, node)})'
        if tag == 'or':
            return f'({self.cond(c[1], ctx, node)}) or ({self.cond(c[2], ctx, node)})'
        if tag == 'not':
            return f'not ({self.cond(c[1], ctx, node)})'
        if tag == 'typeContains':
            return f'rt.type_contains({node}, {tuple(self.rm.type_of(c[1]))!r})'
        if tag == 'literal':
            return f'rt.is_literal({node})'
        if tag == 'composed':
            self.uses_composed = True
            return f'{{{c[1]!r}, {c[2]!r}}} <= COMPOSED'
        if tag == 'hasType':
            raise NotExpressible('PATH has type X (graph only)')
        if tag == 'present':
            return f'bool({self.values_expr(node, c[1], ctx, False)})'
        if tag == 'absent':
            return f'not {self.values_expr(node, c[1], ctx, False)}'
        if tag == 'hasValue':
            forms = self.forms(c[2])
            return self.along(node, c[1], ctx, lambda v: f'rt.has_value({v}, {forms!r})', 'some', False)
        if tag == 'matches':
            rx = unquote(c[2])
            return self.along(node, c[1], ctx, lambda v: f'rt.matches({v}, {rx!r})', 'every', False)
        raise NotExpressible(f'condition {tag}')

    def forms(self, v):
        kind, val = v
        if kind == 'iri':
            iri = val[1:-1]
            return tuple([iri] + [f'{p}:{iri[len(ns):]}' for p, ns in sorted(self.rm.ns.items()) if iri.startswith(ns) and len(iri) > len(ns)])
        if kind == 'curie':
            return (val, self.rm.expand(val))
        if kind == 'string':
            return (unquote(val),)
        if kind == 'boolean':                                            # D87 (R-DD-14)
            return (val == 'true',)
        return (float(val) if '.' in val else int(val),)

    def vpred(self, p, v) -> str:
        tag = p[0]
        if tag == 'not':
            return f'not ({self.vpred(p[1], v)})'
        if tag == 'matches':
            return f'rt.matches({v}, {unquote(p[1])!r})'
        if tag == 'between':
            return f'rt.number({v}) is None or {p[1]} <= rt.number({v}) <= {p[2]}'
        if tag == 'atLeast':
            return f'rt.number({v}) is None or rt.number({v}) >= {p[1]}'
        if tag == 'atMost':
            return f'rt.number({v}) is None or rt.number({v}) <= {p[1]}'
        if tag == 'inNamespace':
            return f'isinstance(rt.raw({v}), dict) and str(rt.raw({v}).get("@id", "")).startswith({p[1][1:-1]!r})'
        raise NotExpressible(f'value predicate {tag} (graph only)')

    # effects ---------------------------------------------------------------
    def effect(self, e, ctx) -> str:
        tag = e[0]
        if tag == 'requirement':
            xs = [f'bool({self.values_expr("n", p, ctx, False)})' for p in e[1]]
            return ' and '.join(xs) if e[2] == 'required' else ' and '.join(f'not {x}' for x in xs)
        if tag == 'cardinality':
            lo, hi = e[2].split('..')
            out = []
            for p in e[1]:
                n = f'len({self.values_expr("n", p, ctx, False)})'
                out.append(f'{lo} <= {n}' + ('' if hi == '*' else f' <= {hi}'))
            return ' and '.join(out)
        if tag == 'restrictedTo':
            ts = [tuple(self.rm.type_of(x)) for x in e[2]]
            return ' and '.join(self.along('n', p, ctx, lambda v: ' or '.join(f'rt.type_contains({v}, {t!r})' for t in ts), 'every', True)
                                for p in e[1])
        if tag == 'items':
            st = self.steps(e[2], ctx)
            ictx = self.rm.step_targets(st[-1][1]) or ctx
            return self.along('n', e[2], ctx, lambda v: self.cond(e[3], ictx, v), e[1], True)
        if tag == 'exactly':
            st = self.steps(e[1], ctx)
            if self.refs_possible(st[-1][1]):
                raise NotExpressible('counting items that may be references (graph only)')
            ictx = self.rm.step_targets(st[-1][1]) or ctx
            v = self.var()
            return f'rt.count({self.values_expr("n", e[1], ctx, True)}, lambda {v}: {self.cond(e[3], ictx, v)}) == {e[2]}'
        if tag == 'values':
            path, filt, pred = e[1], e[2], e[3]
            st = self.steps(path, ctx)
            ictx = self.rm.step_targets(st[-1][1]) or ctx
            if pred is not None and pred[0] == 'valueOf':
                if filt is not None:
                    raise NotExpressible('is a value of with a where clause')
                a = self.values_expr('n', path, ctx, False)
                b = self.values_expr('n', pred[1], ctx, False)
                v = self.var()
                return f'rt.every({a}, lambda {v}: rt.ident({v}) in [rt.ident(y) for y in {b}])'
            if pred is None:
                return self.along('n', path, ctx, lambda v: self.cond(filt, ictx, v), 'every', True)

            def f(v):
                ps = self.vpred(pred, v)
                return f'(not ({self.cond(filt, ictx, v)})) or ({ps})' if filt is not None else ps
            return self.along('n', path, ctx, f, 'every', filt is not None and filt[0] != 'literal')
        if tag in ('lessThan', 'atMostPath'):
            a = self.values_expr('n', e[1], ctx, False)
            b = self.values_expr('n', e[2], ctx, False)
            op = '<' if tag == 'lessThan' else '<='
            x, y = self.var(), self.var()
            return (f'all(rt.number({x}) is None or rt.number({y}) is None or rt.number({x}) {op} rt.number({y}) '
                    f'for {x} in {a} for {y} in {b})')
        if tag == 'uniqueLang':
            return f'rt.unique_lang({self.values_expr("n", e[1], ctx, False)})'
        if tag == 'disjoint' and e[2][1] == [('this',)]:
            v = self.var()
            return f'not any(rt.ident({v}) == rt.ident(n) for {v} in {self.values_expr("n", e[1], ctx, False)}) if "@id" in n else True'
        if tag == 'holds':
            return self.cond(e[1], ctx)
        raise NotExpressible({'countEquals': 'count of P equals count of Q across nodes (graph only)',
                              'equals': 'P equals Q with an inverse path (graph only)', 'disjoint': 'P disjoint with Q'}.get(tag, tag))

    def group(self, kind, groups, ctx) -> str:
        gs = ['(' + ' or '.join(f'rt.present(n, {self.rm.key(x)!r})' for x in g) + ')' for g in groups]
        if kind == 'at-least-one-of':
            return ' or '.join(gs)
        if kind == 'exactly-one-of':
            return f'sum([{", ".join(gs)}]) == 1'
        if kind == 'mutually-exclusive':
            return f'sum([{", ".join(gs)}]) <= 1'
        raise NotExpressible(kind)


def write(rm: ResolvedModel, profile: str, js_writer) -> tuple[str, PydanticWriter]:
    w = PydanticWriter(rm, profile, js_writer)
    code = w.build()
    return code, w
