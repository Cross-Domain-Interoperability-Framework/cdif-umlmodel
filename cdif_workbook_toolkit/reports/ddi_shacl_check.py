"""Check the toolkit's cdi: classes against the DDI-CDI SHACL shapes.

Writes nothing; prints the numbers used in DDI-CDI_SHACL_validation_2026-12-07.md.

    pip install rdflib pyshacl
    python ddi_shacl_check.py path/to/ddi-cdi.shacl.ttl
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, URIRef

SRC = Path(__file__).resolve().parent.parent / "workbook_src"
SH = Namespace("http://www.w3.org/ns/shacl#")
CDI10 = "http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/"
# toolkit literal type -> XSD datatype local name
LITERALS = {"String": "string", "Integer": "integer", "Boolean": "boolean",
            "xsd:decimal": "decimal", "xsd:anyURI": "anyURI"}


def table(name):
    with open(SRC / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


ns = {r["Prefix"]: r["Namespace IRI"] for r in table("namespaces.csv")}
classes = {r["Class"]: r for r in table("classes.csv")}
props = table("properties.csv")
unions = {}
for r in table("unions.csv"):
    unions.setdefault(r["Union"], []).append(r["Alternative type"])

published = Graph().parse(sys.argv[1], format="turtle")
relaxed = Graph()
for triple in published:
    if triple[1] not in (SH.closed, SH.ignoredProperties):
        relaxed.add(triple)


def iri(curie):
    prefix, local = curie.split(":", 1)
    return URIRef(ns[prefix] + local)


def short(term):
    return str(term).replace(CDI10, "cdi:").replace(ns["cdif"], "cdif:")


def lineage(name):
    out = []
    while name in classes and name not in out:
        out.append(name)
        name = classes[name]["Specializes"].split(",")[0].strip()
    return out


def validate_node(shapes, cls, cdi_base):
    """One node typed as cls (plus co-types) carrying every toolkit property."""
    data, node = Graph(), URIRef("urn:test:node")
    data.add((node, RDF.type, URIRef(cdi_base + cls[4:])))
    for co_type in re.findall(r"[A-Za-z]+:[A-Za-z0-9_]+", classes[cls]["Co-types"]):
        data.add((node, RDF.type, iri(co_type)))
    for row in props:
        if row["Class"] in lineage(cls):
            data.add((node, iri(row["Property"]), Literal("x")))
    _, report, _ = validate(data, shacl_graph=shapes, inference="none")
    results = []
    for res in report.subjects(RDF.type, SH.ValidationResult):
        component = short(report.value(res, SH.sourceConstraintComponent)).split("#")[1]
        component = component.replace("ConstraintComponent", "")
        path = report.value(res, SH.resultPath)
        if isinstance(path, BNode):
            path = "inverse of " + short(report.value(path, SH.inversePath))
        else:
            path = short(path)
        if component == "In":
            path += " = " + short(report.value(res, SH.value))
        results.append((component, path))
    return sorted(results)


concrete = [c for c, r in classes.items()
            if c.startswith("cdi:") and r["Abstract"] != "yes" and r["Kind"] != "enumeration"]

print(f"## Validation of {len(concrete)} concrete cdi: classes and datatypes\n")
runs = (("closed removed, cdi: = 1.0", relaxed, CDI10),
        ("as published, cdi: = 1.0", published, CDI10),
        ("closed removed, cdi: = toolkit namespace " + ns["cdi"], relaxed, ns["cdi"]))
outcome = {}
for label, shapes, base in runs:
    outcome[label] = {c: validate_node(shapes, c, base) for c in concrete}
    passing = [c for c, res in outcome[label].items() if not res]
    components = Counter(comp for res in outcome[label].values() for comp, _ in res)
    print(f"{label}: {len(passing)} pass, {len(concrete) - len(passing)} fail; results {dict(components)}")
    if label.startswith("as published"):
        print("  passing:", [c[4:] for c in passing])

print("\n## Per class, closed removed (toolkit properties / results)\n")
for cls in concrete:
    count = len({r["Property"] for r in props if r["Class"] in lineage(cls)})
    print(f"{cls[4:]:28} {count:3}  {outcome[runs[0][0]][cls] or 'pass'}")

print("\n## Toolkit rows that map to each failed requirement (searched on every class)\n")
for path in sorted({p for res in outcome[runs[0][0]].values() for c, p in res if c == "MinCount"}):
    local = path.split("cdi:")[-1]
    rows = [f"{r['Class']} {r['Property']}" for r in props
            if local in re.findall(r"cdi:([A-Za-z0-9_\-]+)", r["Maps to"])]
    print(f"{path}: {rows or 'none'}")


def property_shapes(local):
    return list(published.subjects(SH.path, URIRef(CDI10 + local)))


def mapped(row):
    return re.findall(r"cdi:([A-Za-z0-9_\-]+)", row["Maps to"])


# Cardinality: toolkit Max against the DDI sh:maxCount, per concrete class and inherited property
tally, unmapped = Counter(), set()
for cls in concrete:
    declared = {}
    for shape in published.subjects(SH.targetClass, URIRef(CDI10 + cls[4:])):
        for p in published.objects(shape, SH.property):
            path = published.value(p, SH.path)
            if not isinstance(path, BNode):
                declared[str(path).replace(CDI10, "")] = published.value(p, SH.maxCount)
    for row in props:
        if row["Class"] not in lineage(cls):
            continue
        if not mapped(row):
            tally["no DDI mapping"] += 1
            unmapped.add(row["Property"])
            continue
        hit = [t for t in mapped(row) if t in declared]
        if not hit:
            tally["mapped path not in the class shape"] += 1
            continue
        maximum = declared[hit[0]]
        over = maximum is not None and (row["Max"] == "*" or int(row["Max"]) > int(maximum))
        tally["exceeds DDI maximum" if over else "within DDI maximum"] += 1
print("\n## Cardinality under DDI names (class/property pairs)\n")
print(dict(tally))
print("distinct unmapped properties:", len(unmapped), sorted(unmapped))


def leaves(value_type):
    if value_type not in unions:
        return [value_type]
    return [leaf for alternative in unions[value_type] for leaf in leaves(alternative)]


def expected(shape):
    """What a DDI property shape accepts as a value."""
    datatype = published.value(shape, SH.datatype)
    if datatype:
        return "literal", (str(datatype).split("#")[1],)
    node = published.value(shape, SH.node)
    if node is None:
        return "unconstrained", ()
    for q in published.objects(node, SH.property):
        if published.value(q, SH.path) == RDF.type:
            allowed = published.items(published.value(q, SH["in"]))
            return "node", tuple(str(x).replace(CDI10, "") for x in allowed)
    return "enumeration", ()


verdicts, rejected, seen = Counter(), [], set()
cdi_rows = [r for r in props if r["Class"].startswith("cdi:")]
for row in cdi_rows:
    if not mapped(row) or (row["Class"], row["Property"]) in seen:
        continue
    seen.add((row["Class"], row["Property"]))
    wanted = {expected(s) for s in property_shapes(mapped(row)[0])}
    if len(wanted) != 1:
        verdicts["no single DDI constraint"] += 1
        print("check by hand:", row["Class"], row["Property"], wanted)
        continue
    kind, allowed = wanted.pop()
    if kind in ("enumeration", "unconstrained"):
        verdicts[kind] += 1
        continue
    accepted = [t for t in leaves(row["Value type"])
                if (LITERALS.get(t) == allowed[0] if kind == "literal"
                    else t.startswith("cdi:") and t[4:] in allowed)]
    verdict = ("all accepted" if len(accepted) == len(leaves(row["Value type"]))
               else "some accepted" if accepted else "none accepted")
    verdicts[verdict] += 1
    if verdict != "all accepted":
        shown = "|".join(allowed[:3]) + ("|..." if len(allowed) > 3 else "")
        rejected.append(f"| {row['Class'][4:]} | `{row['Property']}` | `{row['Value type']}` | {shown} |")
print("\n## Value types under DDI names\n")
print(f"{len(cdi_rows)} property rows on cdi: classes;", dict(verdicts))
print("\n".join(rejected))
