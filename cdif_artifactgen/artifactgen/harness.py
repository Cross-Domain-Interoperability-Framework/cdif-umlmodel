"""Validate one record through a profile's entry point with each target (conformance tests 3 to 5).

  JSON Schema   <profile>.entry.schema.json with the profile schemas it references (referencing.Registry); the
                properties no CDIF profile selects are listed by <profile>.unselected.schema.json (D88: a report),
                and so are the properties another CDIF profile selects but the entry point's profiles do not (D91:
                undeclared profile content, a "not" key whose description names the selecting profiles)
  SHACL         <profile>.entry.shacl.ttl plus every shapes graph it owl:imports (mapped to <profile>.shacl.ttl);
                conformance allows sh:Info, the severity of the closed shapes' report (D88, D91)
  Pydantic      the module of each profile of the entry point: the profile alone (D93), or each member of a composite
                (the conjunction of D57, D92; there is no Pydantic entry module, README assumption), with COMPOSED set
                to those profiles (A7)
An entry point is a profile or a composite profile (Composites sheet, D92).
"""
from __future__ import annotations
import contextlib, importlib, json, os, re, sys, warnings
from functools import lru_cache

from generator.divergence.entrypoints import closure

CONTEXT_PREFIXES = None
D91 = re.compile(r'undeclared profile content \(D91\): selected by (.+?), which this entry point')


def context(rm) -> dict:
    ctx = {p: iri for p, iri in sorted(rm.ns.items())}
    return ctx


class Harness:
    def __init__(self, rm, outdir: str):
        self.rm, self.out = rm, outdir
        self._js, self._sh, self._un = {}, {}, {}
        md = os.path.join(outdir, 'models')
        if md not in sys.path:
            sys.path.insert(0, md)

    # ------------------------------------------------------------ JSON Schema
    def json_validator(self, profile: str, kind: str = 'entry'):
        cache = self._js if kind == 'entry' else self._un
        if profile not in cache:
            import jsonschema
            from referencing import Registry, Resource
            res = []
            for f in os.listdir(self.out):
                if f.endswith('.schema.json'):
                    with open(os.path.join(self.out, f), encoding='utf-8') as fh:
                        res.append((f, Resource.from_contents(json.load(fh))))
            reg = Registry().with_resources(res)
            with open(os.path.join(self.out, f'{profile}.{kind}.schema.json'), encoding='utf-8') as fh:
                entry = json.load(fh)
            cache[profile] = jsonschema.Draft202012Validator(entry, registry=reg)
        return cache[profile]

    def json(self, profile: str, doc) -> tuple[bool, list[str]]:
        v = self.json_validator(profile)
        errs = [f'{"/".join(map(str, e.absolute_path))}: {e.message[:160]}' for e in v.iter_errors(doc)]
        return not errs, errs

    def unselected(self, profile: str, doc) -> list[tuple[str, str]]:
        """D88: (node path, key) of each property no CDIF profile selects, from <profile>.unselected.schema.json. A report
        for review (a typo or an extension), not a validity test."""
        return [(path, k) for path, k, qs in self.report(profile, doc) if not qs]

    def undeclared(self, profile: str, doc) -> list[tuple[str, str, list[str]]]:
        """D91: (node path, key, selecting profiles) of each property another CDIF profile selects but none of the entry
        point's profiles does (undeclared profile content), from the same report. Not a validity test."""
        return [(path, k, list(qs)) for path, k, qs in self.report(profile, doc) if qs]

    def report(self, profile: str, doc) -> list[tuple[str, str, tuple]]:
        """(node path, key, selecting profiles) of each key <profile>.unselected.schema.json lists: an additionalProperties
        error is a D88 key (no profiles), a "not" key with the D91 description is undeclared profile content. An anyOf
        (several roots, value alternatives) fails through every alternative: the one that needs the fewest keys removed,
        then the fewest D88 keys, and nothing else, is taken. A JSON-LD keyword (@list) is never a property, so an
        alternative that would remove one does not apply."""
        def keys(errs):                  # the keys to remove for errs to pass; None if some other constraint fails
            out = set()
            for e in errs:
                if e.validator == 'additionalProperties':
                    extra = [k for k in e.instance if k not in e.schema.get('properties', {})]
                    if any(k.startswith('@') for k in extra):
                        return None
                    out |= {('/'.join(map(str, e.absolute_path)), k, ()) for k in extra}
                elif e.validator == 'not' and (m := D91.search(e.schema.get('description', ''))):
                    path = list(e.absolute_path)
                    out.add(('/'.join(map(str, path[:-1])), str(path[-1]), tuple(m.group(1).split(', '))))
                elif e.validator == 'anyOf':
                    alts = {}
                    for c in e.context:
                        alts.setdefault(c.relative_schema_path[0], []).append(c)
                    ks = [k for k in map(keys, alts.values()) if k is not None]
                    if not ks:
                        return None
                    out |= min(ks, key=lambda k: (len(k), sum(not x[2] for x in k), sorted(k)))
                else:
                    return None
            return out
        errs = self.json_validator(profile, 'unselected').iter_errors(doc)
        return sorted(set().union(*(keys([e]) or set() for e in errs)))

    # ------------------------------------------------------------ SHACL
    def shapes(self, profile: str):
        if profile not in self._sh:
            import rdflib
            g = rdflib.Graph()
            g.parse(os.path.join(self.out, f'{profile}.entry.shacl.ttl'), format='turtle')
            iri2file = {self.rm.profiles[p].shapes_iri: f'{p}.shacl.ttl' for p in self.rm.profiles}
            for imp in list(g.objects(None, rdflib.OWL.imports)):
                g.parse(os.path.join(self.out, iri2file[str(imp)]), format='turtle')
            self._sh[profile] = g
        return self._sh[profile]

    def rdf(self, doc):
        import rdflib
        d = dict(doc) if isinstance(doc, dict) else doc
        if isinstance(d, dict):
            d = {'@context': context(self.rm), **{k: v for k, v in d.items() if k != '@context'}}
        return rdflib.Graph().parse(data=json.dumps(d), format='json-ld')

    def shacl(self, profile: str, doc, infos: list | None = None) -> tuple[bool, list[str], list[str]]:
        """(conforms ignoring warnings and infos, violation messages, warning messages). The sh:Info results (D88: the
        closed shapes' report of properties no CDIF profile selects; D91: undeclared profile content, with the selecting
        profiles in the message) are appended to `infos` if given."""
        import pyshacl, rdflib
        SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
        data = self.rdf(doc)
        _, rg, _ = pyshacl.validate(data, shacl_graph=self.shapes(profile), advanced=True, allow_warnings=True, allow_infos=True)
        viol, warn = [], []
        for r in rg.subjects(rdflib.RDF.type, SH.ValidationResult):
            sev = rg.value(r, SH.resultSeverity)
            msg = str(rg.value(r, SH.resultMessage) or '')
            src = str(rg.value(r, SH.sourceShape) or '')
            path = rg.value(r, SH.resultPath)
            txt = f'{src.split("#")[-1] if "#" in src else "[bnode]"} {path or ""}: {msg[:160]}'
            if sev == SH.Info:
                if infos is not None:
                    infos.append(txt)
            else:
                (warn if sev == SH.Warning else viol).append(txt)
        return not viol, sorted(viol), sorted(warn)

    # ------------------------------------------------------------ Pydantic
    @lru_cache(maxsize=None)
    def module(self, profile: str):
        return importlib.import_module(profile)

    def pydantic(self, profile: str, doc) -> tuple[bool, list[str], list[str]]:
        chain = closure(self.rm.wb, profile)                            # D93: alone; D92: the members
        errs, warns = [], []
        for p in chain:
            m = self.module(p)
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter('always')
                try:
                    m.validate(json.loads(json.dumps(doc)), composed=set(chain))
                except Exception as e:                                   # ValidationError or ValueError
                    errs.append(f'{p}: {str(e)[:400]}')
                warns += sorted({str(x.message) for x in w if 'CdifRuleWarning' in type(x.message).__name__})
        return not errs, errs, sorted(set(warns))

    # ------------------------------------------------------------ all
    def check(self, profile: str, doc) -> dict:
        j = self.json(profile, doc)
        infos = []
        s = self.shacl(profile, doc, infos)
        p = self.pydantic(profile, doc)
        rep = self.report(profile, doc)
        return {'json': j[0], 'shacl': s[0], 'pydantic': p[0], 'json_errors': j[1], 'shacl_errors': s[1], 'shacl_warnings': s[2],
                'pydantic_errors': p[1], 'pydantic_warnings': p[2], 'shacl_infos': sorted(infos),
                'unselected': [(path, k) for path, k, qs in rep if not qs],
                'undeclared': [(path, k, list(qs)) for path, k, qs in rep if qs]}
