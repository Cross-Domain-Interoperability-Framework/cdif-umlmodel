"""D75 (1) entry points, as a skeleton reference set next to the XMI (out/entrypoints/).

Per profile:
  <profile>.entry.schema.json   JSON Schema 2020-12: allOf of $refs to <p>.schema.json for the profile and every
                                profile it depends on (transitively, D57 order); the referenced files are written by the
                                downstream generators.
  <profile>.entry.shacl.ttl     an owl:Ontology <conformsTo>/shapes/entry that owl:imports <conformsTo>/shapes of the
                                profile and of each dependency.
and entrypoints.json: per profile its roots, conformsTo, dependency closure and file names.
Deterministic: sorted keys, no dates.
"""
from __future__ import annotations
import json, os
from ..load import Workbook


def closure(wb: Workbook, profile: str) -> list[str]:
    return [profile] + wb.deps(profile)


def schema_entry(wb: Workbook, profile: str) -> dict:
    pr = wb.profiles[profile]
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema',
        '$id': f'{profile}.entry.schema.json',
        'title': f'{pr.raw.get("Title", profile)} {pr.raw.get("Version", "")} - entry point'.replace('  ', ' '),
        'description': 'A record valid for this profile is valid for the profile and every profile it depends on '
                       '(conjunction, D57, D75 (1)). Generated reference; the referenced schemas come from the downstream generators.',
        'allOf': [{'$ref': f'{p}.schema.json'} for p in closure(wb, profile)],
    }


def shacl_entry(wb: Workbook, profile: str) -> str:
    def iri(p):
        return wb.profiles[p].raw.get('conformsTo', '').rstrip('/')
    pr = wb.profiles[profile]
    lines = ['@prefix owl: <http://www.w3.org/2002/07/owl#> .', '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .', '',
             f'<{iri(profile)}/shapes/entry> a owl:Ontology ;',
             f'    rdfs:label "{pr.raw.get("Title", profile)} {pr.raw.get("Version", "")} - shapes entry point" ;',
             '    rdfs:comment "Imports the shape graphs of the profile and of every profile it depends on (D57, D75 (1)). '
             'Generated reference; the imported graphs come from the downstream generators." ;']
    imps = [f'    owl:imports <{iri(p)}/shapes>' for p in closure(wb, profile)]
    lines += [x + (' ;' if i < len(imps) - 1 else ' .') for i, x in enumerate(imps)]
    return '\n'.join(lines) + '\n'


def write_entrypoints(wb: Workbook, outdir: str) -> list[str]:
    os.makedirs(outdir, exist_ok=True)
    written, summary = [], {}
    for p, pr in wb.profiles.items():
        js, ttl = f'{p}.entry.schema.json', f'{p}.entry.shacl.ttl'
        with open(os.path.join(outdir, js), 'w', encoding='utf-8') as fh:
            json.dump(schema_entry(wb, p), fh, indent=2, sort_keys=True, ensure_ascii=False)
            fh.write('\n')
        with open(os.path.join(outdir, ttl), 'w', encoding='utf-8') as fh:
            fh.write(shacl_entry(wb, p))
        summary[p] = {'title': pr.raw.get('Title', ''), 'version': pr.raw.get('Version', ''), 'conformsTo': pr.raw.get('conformsTo', ''),
                      'roots': pr.roots, 'dependsOn': closure(wb, p)[1:], 'jsonSchemaEntry': js, 'shaclEntry': ttl,
                      'jsonSchemas': [f'{x}.schema.json' for x in closure(wb, p)],
                      'shapeGraphs': [wb.profiles[x].raw.get('conformsTo', '').rstrip('/') + '/shapes' for x in closure(wb, p)]}
        written += [js, ttl]
    with open(os.path.join(outdir, 'entrypoints.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write('\n')
    return written + ['entrypoints.json']
