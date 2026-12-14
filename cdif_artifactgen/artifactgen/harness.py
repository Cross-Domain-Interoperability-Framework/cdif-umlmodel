"""Validate one record through a profile's entry point with each target (conformance tests 3 to 5).

  JSON Schema   <profile>.entry.schema.json with the profile schemas it references (referencing.Registry)
  SHACL         <profile>.entry.shacl.ttl plus every shapes graph it owl:imports (mapped to <profile>.shacl.ttl)
  Pydantic      the profile module and the module of every profile it depends on (the conjunction of D57; there is no
                Pydantic entry module, README assumption), with COMPOSED set to that closure (A7)
"""
from __future__ import annotations
import contextlib, importlib, json, os, sys, warnings
from functools import lru_cache

CONTEXT_PREFIXES = None


def context(rm) -> dict:
    ctx = {p: iri for p, iri in sorted(rm.ns.items())}
    return ctx


class Harness:
    def __init__(self, rm, outdir: str):
        self.rm, self.out = rm, outdir
        self._js, self._sh = {}, {}
        md = os.path.join(outdir, 'models')
        if md not in sys.path:
            sys.path.insert(0, md)

    # ------------------------------------------------------------ JSON Schema
    def json_validator(self, profile: str):
        if profile not in self._js:
            import jsonschema
            from referencing import Registry, Resource
            res = []
            for f in os.listdir(self.out):
                if f.endswith('.schema.json'):
                    with open(os.path.join(self.out, f), encoding='utf-8') as fh:
                        res.append((f, Resource.from_contents(json.load(fh))))
            reg = Registry().with_resources(res)
            with open(os.path.join(self.out, f'{profile}.entry.schema.json'), encoding='utf-8') as fh:
                entry = json.load(fh)
            self._js[profile] = jsonschema.Draft202012Validator(entry, registry=reg)
        return self._js[profile]

    def json(self, profile: str, doc) -> tuple[bool, list[str]]:
        v = self.json_validator(profile)
        errs = [f'{"/".join(map(str, e.absolute_path))}: {e.message[:160]}' for e in v.iter_errors(doc)]
        return not errs, errs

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

    def shacl(self, profile: str, doc) -> tuple[bool, list[str], list[str]]:
        """(conforms ignoring warnings, violation messages, warning messages)."""
        import pyshacl, rdflib
        SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
        data = self.rdf(doc)
        _, rg, _ = pyshacl.validate(data, shacl_graph=self.shapes(profile), advanced=True, allow_warnings=True)
        viol, warn = [], []
        for r in rg.subjects(rdflib.RDF.type, SH.ValidationResult):
            sev = rg.value(r, SH.resultSeverity)
            msg = str(rg.value(r, SH.resultMessage) or '')
            src = str(rg.value(r, SH.sourceShape) or '')
            path = rg.value(r, SH.resultPath)
            txt = f'{src.split("#")[-1] if "#" in src else "[bnode]"} {path or ""}: {msg[:160]}'
            (warn if sev == SH.Warning else viol).append(txt)
        return not viol, sorted(viol), sorted(warn)

    # ------------------------------------------------------------ Pydantic
    @lru_cache(maxsize=None)
    def module(self, profile: str):
        return importlib.import_module(profile)

    def pydantic(self, profile: str, doc) -> tuple[bool, list[str], list[str]]:
        chain = [profile] + list(self.rm.profiles[profile].depends_on)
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
        s = self.shacl(profile, doc)
        p = self.pydantic(profile, doc)
        return {'json': j[0], 'shacl': s[0], 'pydantic': p[0], 'json_errors': j[1], 'shacl_errors': s[1], 'shacl_warnings': s[2],
                'pydantic_errors': p[1], 'pydantic_warnings': p[2]}
