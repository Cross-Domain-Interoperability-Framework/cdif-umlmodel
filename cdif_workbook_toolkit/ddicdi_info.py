"""DDI-CDI source definitions for the workbook (D26), read from the pinned DDI-CDI XMI.
Class definitions, attribute and association definitions, with the RDF IRI as link."""
import os, re
import xml.etree.ElementTree as ET

SRC = os.environ.get('DDICDI_XMI', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'ddi-cdi-1.1b.xmi'))
RDF = 'http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/'  # D31: provisional until DDI publishes the 1.1 namespace
XMI = '{http://www.omg.org/spec/XMI/20131001}'

def _definition(body):
    """The definition part of a DDI-CDI comment: text before 'Examples' / 'Explanatory notes' headings."""
    if not body: return ''
    body = re.split(r'\n\s*(Examples|Explanatory notes)\s*\n=+', body)[0]
    body = re.sub(r'^\s*Definition\s*\n=+\s*', '', body)
    return re.sub(r'\s+', ' ', body).strip()

class DDICDI:
    def __init__(self, path=SRC):
        root = ET.parse(path).getroot()
        self.byid = {e.get(XMI + 'id'): e for e in root.iter() if e.get(XMI + 'id')}
        self.cls, self.assoc = {}, {}
        for e in root.iter():
            t = e.get(XMI + 'type')
            if e.tag == 'packagedElement' and t in ('uml:Class', 'uml:DataType', 'uml:Enumeration'):
                self.cls[e.findtext('name')] = e
            elif e.tag == 'packagedElement' and t == 'uml:Association':
                self.assoc[e.findtext('name')] = e

    @staticmethod
    def _comment(e):
        c = e.find('ownedComment')
        return _definition(c.findtext('body')) if c is not None else ''

    def _assoc_def(self, e):
        d = self._comment(e)
        if d: return d
        for m in e.findall('memberEnd'):                 # the navigable end's comment
            end = self.byid.get(m.get(XMI + 'idref'))
            if end is not None and self._comment(end): return self._comment(end)
        return ''

    def parents(self, name):
        out, todo = [], [name]
        while todo:
            n = todo.pop(0)
            e = self.cls.get(n)
            if e is None or n in out: continue
            out.append(n)
            for g in e.findall('generalization'):
                ge = g.find('general')
                if ge is not None and ge.get(XMI + 'idref') in self.byid:
                    todo.append(self.byid[ge.get(XMI + 'idref')].findtext('name'))
        return out

    def class_def(self, name):
        e = self.cls.get(name)
        return (self._comment(e), RDF + name) if e is not None else ('', '')

    def property_def(self, cls_name, key):
        """key: CDIF's short name (attribute name, 'role' or 'role_Target'). Returns (definition, IRI)."""
        chain = self.parents(cls_name) if cls_name in self.cls else []
        for c in chain:                                   # attribute, own or inherited
            for a in self.cls[c].findall('ownedAttribute'):
                if a.find('association') is None and a.findtext('name') == key:
                    return self._comment(a), f'{RDF}{c}-{key}'
        for c in chain:                                   # association, own or inherited
            for n, e in self.assoc.items():
                if n == f'{c}_{key}' or n.startswith(f'{c}_{key}_'):
                    return self._assoc_def(e), RDF + n
        hits = [n for n in self.assoc if n.endswith('_' + key) or f'_{key}_' in n]
        if len(hits) == 1:
            return self._assoc_def(self.assoc[hits[0]]), RDF + hits[0]
        return '', ''

    def def_by_local(self, local):
        """Definition of a DDI-CDI RDF term by its local name: association name or <Class>-<attribute>."""
        if local in self.assoc:
            return self._assoc_def(self.assoc[local]), RDF + local
        if '-' in local:
            c, a = local.split('-', 1)
            for cc in (self.parents(c) if c in self.cls else []):
                for at in self.cls[cc].findall('ownedAttribute'):
                    if at.find('association') is None and at.findtext('name') == a:
                        return self._comment(at), RDF + local
        if local in self.cls:
            return self.class_def(local)
        return '', ''
