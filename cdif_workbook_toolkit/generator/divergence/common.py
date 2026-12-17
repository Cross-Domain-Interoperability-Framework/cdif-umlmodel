"""Shared parts of the Stage 6 comparisons: the difference record, the kind rules and the reference lookup."""
from __future__ import annotations
import csv, os, re
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))

# D93: profiles stand alone; the comparisons with CDIF 1.1 and the draft compose each profile as 1.1 did (the profile and
# the 1.1 profiles it built on, formerly Profiles: Depends on), so that both sides are composed alike.
CHAIN_1_1: dict[str, list[str]] = {'cdifDiscovery': ['cdifCore'], 'cdifDataDescription': ['cdifCore'],
                                   'cdifDataStructure': ['cdifCore', 'cdifDiscovery', 'cdifDataDescription'],
                                   'cdifManifest': ['cdifCore']}

# Difference kind -> (decision refs used when the workbook row gives none, short meaning). One rule per kind.
KIND_RULES: dict[str, tuple[str, str]] = {
    # draft model -> generated model
    'package.renamed': ('D31, D48', 'vocabulary package renamed or re-prefixed'),
    'package.added': ('D31, D36, D48, D54', 'package new in the generated model'),
    'package.removed': ('D08, D31', 'package not in the generated model'),
    'class.removed': ('D01', 'draft class without successor'),
    'class.replaced': ('D14, D17', 'draft class replaced by another classifier'),
    'class.package': ('D10, D11', 'class in another vocabulary package (package = vocabulary of its @type)'),
    'class.added': ('D01', 'class new in the generated model (IG or schema content, decision)'),
    'class.kind': ('D14, D47', 'class / data type / enumeration / union kind changed'),
    'class.abstract': ('D16, D30', 'isAbstract changed'),
    'class.generalization': ('D16, D17, D52', 'generalization changed'),
    'property.removed': ('D01', 'draft property not in the generated model'),
    'property.added': ('D01', 'property new in the generated model'),
    'property.namespace': ('D10, D29', 'property IRI namespace changed'),
    'property.renamed': ('D13, D29, D41', 'property local name changed'),
    'property.moved': ('D16, D17, D40, D44, D52', 'property declared on another class of the hierarchy or on a context class of the same @type'),
    'property.merged': ('D14, D20', 'parallel draft associations for one property merged into one end'),
    'property.multiplicity': ('D01', 'multiplicity changed'),
    'property.type': ('D14, D46, D47', 'value type changed'),
    'property.ordered': ('D35', 'isOrdered changed'),
    'profile.removed': ('D08', 'profile not in the generated model'),
    'profile.class.added': ('D12, D57, D75', 'class selected (composed) by the profile, not a draft dependency'),
    'profile.class.removed': ('D12, D75', 'draft dependency not selected by the profile'),
    'profile.property': ('D12, D75', '@selected-attributes of the draft against SelectionInformation'),
    # generated model -> 1.1 artifacts
    'schema.key': ('D29, D41', 'JSON key changes (1.1 key -> generated key)'),
    'schema.missing': ('D01', 'property of the composed profile not in the 1.1 JSON Schema'),
    'schema.extra': ('D01', 'property in the 1.1 JSON Schema not in the composed profile'),
    'schema.multiplicity': ('D01', 'required / array differs from the composed multiplicity'),
    'schema.class': ('D01', 'class of the composed profile without a node in the 1.1 JSON Schema'),
    'shacl.missing': ('D01', 'required property of the composed profile without a property shape'),
    'shacl.extra': ('D01', 'property shape for a property not in the composed profile'),
    'shacl.multiplicity': ('D01', 'sh:minCount / sh:maxCount differ from the composed multiplicity'),
}


@dataclass
class Diff:
    area: str            # model | profile | schema | shacl
    kind: str
    subject: str         # what the line is about (class, class property, profile)
    draft: str = ''      # value on the left (draft model or 1.1 artifact)
    generated: str = ''  # value in the generated model
    refs: str = ''
    ref_source: str = '' # row | alias | rule
    where: str = ''      # workbook row(s)
    note: str = ''

    def row(self) -> dict:
        return {'Area': self.area, 'Kind': self.kind, 'Subject': self.subject, 'Before (draft / 1.1)': self.draft,
                'Generated': self.generated, 'Decision refs': self.refs, 'Ref source': self.ref_source,
                'Workbook row': self.where, 'Note': self.note}


CSV_COLUMNS = list(Diff('', '', '').row().keys())


def refs_of(rec) -> str:
    return (rec.raw.get('Decision refs', '') if rec is not None else '').strip()


def classify(d: Diff, rec=None, refs: str = '', source: str = '') -> Diff:
    """Decision refs: explicit (alias), else the workbook row's Decision refs, else the kind rule."""
    if refs:
        d.refs, d.ref_source = refs, source or 'alias'
    elif rec is not None and refs_of(rec):
        d.refs, d.ref_source = refs_of(rec), 'row'
    else:
        d.refs, d.ref_source = KIND_RULES[d.kind][0], 'rule'
    if rec is not None and not d.where:
        d.where = rec.where
    return d


def aliases(path: str | None = None) -> dict[str, dict]:
    with open(path or os.path.join(HERE, 'aliases.csv'), encoding='utf-8', newline='') as fh:
        return {r['Draft classifier']: r for r in csv.DictReader(fh)}


def property_aliases(path: str | None = None) -> dict[tuple[str, str], dict]:
    with open(path or os.path.join(HERE, 'property_aliases.csv'), encoding='utf-8', newline='') as fh:
        return {(r['Draft class'], r['Draft property']): r for r in csv.DictReader(fh)}


def card(lo, hi) -> str:
    lo = '*' if lo in ('*', -1, float('inf')) else str(int(float(lo))) if str(lo) not in ('', 'None') else '0'
    hi = '*' if hi in ('*', -1, float('inf'), '') else str(int(float(hi)))
    return f'{lo}..{hi}'


def norm_local(s: str) -> str:
    """Local name without prefix and underscores, first letter lower: isDefinedBy_RepresentedVariable -> isdefinedbyrepresentedvariable."""
    s = s.split(':', 1)[-1]
    return re.sub(r'[_\-@]', '', s).lower()
