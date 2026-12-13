"""What one profile artifact contains, shared by the three writers so that they agree element for element.

  selected   the concrete classes the profile selects (abstract ones contribute through the subclass expansion, D72 GQ-29)
  reach      classes reached from the roots through the profile's own selected properties (and co-types)
  stubs      reached or rule-carrying classes the profile does not select: Type values and identity only (A3)
  gaps       selected or rule-carrying targeted classes not reached through the profile's own properties: applied
             wherever a node of their Type values occurs (A2)
  rule_classes  every concrete class a rule of the artifact applies to after copy-down (D84 (3)), selected or not
"""
from __future__ import annotations
from functools import cached_property


class ProfilePlan:
    def __init__(self, rm, profile: str):
        self.rm, self.p = rm, rm.profiles[profile]
        self.selected = {c: s for c, s in self.p.selection.items() if rm.classes[c].role != 'abstract'}

    @cached_property
    def rules(self):
        return self.rm.rules_for(self.p.id)

    @cached_property
    def rule_classes(self) -> list[str]:
        out = []
        for r in self.rules:
            for c in self.rm.concrete_family(r.applies_to):
                if c not in out:
                    out.append(c)
        return out

    def class_rules(self, c: str):
        """Rules whose appliesTo is c or an ancestor of c (D16 copy-down, D84 (3))."""
        fam = {c} | set(self.rm.classes[c].parents)
        return [r for r in self.rules if r.applies_to in fam]

    @cached_property
    def reach(self) -> set:
        seen, todo = set(), [c for c in self.p.roots if self.rm.classes[c].role != 'abstract']
        while todo:
            c = todo.pop(0)
            if c in seen:
                continue
            seen.add(c)
            if c in self.selected:
                for pr in self.selected[c].props.values():
                    todo += [a.type for a in pr.alts if a.is_node]
                for ct in self.rm.classes[c].co_types:
                    if ct in self.selected:
                        todo.append(ct)
        return seen

    @cached_property
    def gaps(self) -> list[str]:
        out = [c for c in self.selected if c not in self.reach]
        out += [c for c in self.rule_classes if c not in self.reach and c not in self.selected and self.rm.classes[c].targeted]
        return sorted(set(out))

    @cached_property
    def stubs(self) -> list[str]:
        """Classes with an entry of their own that the profile does not select."""
        out = set(self.reach) | set(self.rule_classes)
        for c in self.gaps:                                   # a gap class's own properties reach further classes
            if c in self.selected:
                for pr in self.selected[c].props.values():
                    out |= {a.type for a in pr.alts if a.is_node}
        return sorted(c for c in out - set(self.selected)
                      if c in self.rm.classes and self.rm.classes[c].role not in ('abstract', 'union', 'enumeration', 'reference', 'langString'))

    @cached_property
    def unplaced_rules(self) -> list[tuple[str, str]]:
        """Rule copies on untargeted classes that neither the profile's paths reach nor a type can target (JSON Schema)."""
        return [(r.id, c) for r in self.rules for c in self.rm.concrete_family(r.applies_to)
                if c not in self.reach and c not in self.selected and not self.rm.classes[c].targeted]
