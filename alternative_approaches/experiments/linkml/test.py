import json, os, jsonschema, rdflib, pyshacl
HERE = os.path.dirname(os.path.abspath(__file__))
S=json.load(open(os.path.join(HERE, 'out.json-schema')))
V=jsonschema.Draft201909Validator(S)
cdif={"@context":{"schema":"http://schema.org/","dcterms":"http://purl.org/dc/terms/","dcat":"http://www.w3.org/ns/dcat#"},
 "@id":"https://doi.org/10.1/x","@type":"schema:Dataset","schema:name":"Snow depth","schema:identifier":"10.1/x",
 "schema:creator":{"@list":[{"@type":"schema:Person","schema:name":"A"}]},
 "schema:distribution":[{"@type":"schema:DataDownload","schema:contentUrl":"https://e.org/d.csv"}],
 "schema:subjectOf":{"@id":"https://e.org/rec","@type":"schema:Dataset","schema:additionalType":[{"@id":"dcat:CatalogRecord"}],
   "schema:about":{"@id":"https://doi.org/10.1/x"},"dcterms:conformsTo":[{"@id":"https://w3id.org/cdif/core/1.1"}]}}
def show(n,d):
    errs=list(V.iter_errors(d)); print(f'{n}: {"valid" if not errs else str(len(errs))+" errors"}'); [print('   -',e.message[:110]) for e in errs[:4]]
show('1 CDIF JSON-LD record', cdif)
lml={"id":"https://doi.org/10.1/x","type":["schema:Dataset"],"name":"Snow depth","identifier":"10.1/x",
 "creator":[{"type":["schema:Person"],"name":"A"}],"distribution":[{"contentUrl":"https://e.org/d.csv"}],
 "subjectOf":{"id":"https://e.org/rec","conformsTo":["https://w3id.org/cdif/core/1.1"],"about":"https://doi.org/10.1/x"}}
show('2 LinkML-form record', lml)
show('3 LinkML-form, type omitted', {k:v for k,v in lml.items() if k!='type'})
P=S['$defs']['Person']; vP=jsonschema.Draft201909Validator({**S,**P})
print('4 Person with neither name nor identifier:', 'valid (rule not enforced)' if vP.is_valid({"id":"x"}) else 'rejected')
g=rdflib.Graph().parse(data=json.dumps(cdif),format='json-ld')
sh=rdflib.Graph().parse(os.path.join(HERE, 'out.shacl'),format='turtle')
ok,_,txt=pyshacl.validate(g,shacl_graph=sh)
print('5 SHACL on the CDIF record:', 'conforms' if ok else 'fails')
for l in txt.splitlines():
    if 'Message' in l or 'Focus Node' in l or 'Result Path' in l: print('   ',l.strip()[:120])
