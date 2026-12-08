"""Copy the CDIF 2.0 JSON Schemas and SHACL files from the release repositories' checked-out branch (`updates`) into
align-2.0/inputs/, under the names review-1.1/inputs uses, and record each repository's branch and commit in
inputs/SOURCES.md.

Usage (from cdif_workbook_toolkit/):  python align-2.0/fetch_inputs.py [--repos DIR]
DIR holds the profile-* clones; default: the folder that contains cdif-umlmodel.
"""
import argparse, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# profile -> (repository, JSON Schema file, SHACL file in the repository, SHACL name in inputs/)
FILES = {
    'cdifCore': ('profile-core', 'cdifCoreStructuredSchema.json', 'coreRules.shacl', 'coreRules.shacl'),
    'cdifDiscovery': ('profile-discovery', 'cdifDiscoveryStructuredSchema.json', 'discoveryRules.shacl', 'discoveryRules.shacl'),
    'cdifDataDescription': ('profile-datadescription', 'cdifDataDescriptionStructuredSchema.json', 'dataDescriptionRules.shacl',
                            'dataDescriptionRules.shacl'),
    'cdifDataStructure': ('profile-datastructure', 'cdifDataStructureStructuredSchema.json', 'dataStructureRules.shacl',
                          'dataStructureRules.shacl'),
    'cdifCodelist': ('profile-codelist', 'CDIFCodelistProfileStructuredSchema.json', 'rules.shacl', 'codelistRules.shacl'),
    'cdifConceptScheme': ('profile-conceptscheme', 'cdifConceptSchemeStructuredSchema.json', 'conceptSchemeRules.shacl',
                          'conceptSchemeRules.shacl'),
    'cdifManifest': ('profile-manifest', 'cdifManifestStructuredSchema.json', 'manifestRules.shacl', 'manifestRules.shacl'),
}


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True, check=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repos', default=os.path.abspath(os.path.join(HERE, '..', '..', '..')))
    a = ap.parse_args()
    out = os.path.join(HERE, 'inputs')
    for sub in ('json_schemas', 'shacl'):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    rows = []
    for prof, (repo, schema, shacl, shacl_as) in FILES.items():
        path = os.path.join(a.repos, repo)
        branch = git(path, 'branch', '--show-current')
        if branch != 'updates':
            sys.exit(f'{repo} has {branch} checked out, not updates')
        if git(path, 'status', '--porcelain', '--untracked-files=no'):
            sys.exit(f'{repo} has uncommitted changes')
        shutil.copyfile(os.path.join(path, schema), os.path.join(out, 'json_schemas', schema))
        shutil.copyfile(os.path.join(path, shacl), os.path.join(out, 'shacl', shacl_as))
        rows.append((prof, repo, branch, git(path, 'log', '-1', '--format=%h %ad %s', '--date=short')))
    with open(os.path.join(out, 'SOURCES.md'), 'w', encoding='utf-8') as fh:
        fh.write('# Sources of the 2.0 inputs\n\nCopied by `align-2.0/fetch_inputs.py` from the release repositories.\n\n'
                 '| Profile | Repository | Branch | Commit |\n|---|---|---|---|\n')
        for r in rows:
            fh.write('| ' + ' | '.join(r) + ' |\n')
    for r in rows:
        print(*r)


if __name__ == '__main__':
    main()
