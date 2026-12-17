"""D94 (align-2.0, 17 Dec 2026): follow the 2.0 changes of 16 Dec (metadataBuildingBlocks, releases of 16 Dec), as
found by align-2.0/compare.py. Run after apply_align20_o_standalone.py. Maintainer, 17 Dec 2026.

Item 1: every URI value has a scheme (mBB 27ffbf33ea, pattern ^[a-zA-Z][a-zA-Z0-9+.-]*:[^\\s]*$ at every format: uri
        site): new pattern type patterns:AbsoluteUri on the properties and union alternatives typed xsd:anyURI.
        xsd:anyURI itself keeps its lexical space (whitespace excluded only), so other anyURI values are unchanged.
Item 2: schema:conditionsOfAccess of a dataset (Core) may be an ODRL Offer (mBB ae2c2959d2, 0fc96f3a85); modelled for
        now as an open class odrl:Offer (its @type only, no properties), like dcat:Role.
Item 3: a labelled link requires schema:url (mBB bf82f1186a). Its @type must contain schema:CreativeWork, as the model
        already has it (Type values); 2.0's SHACL warning CDIFLabeledLinkTypeShape is covered by the model's violation.
Item 4: schema:affiliation of a person is repeatable (mBB fcbc9d3fff).
Item 5: dqv:isMeasurementOf is a single value (mBB 14162c570e).
Item 6: time:hasTRS follows item 1 (its URI alternative).
"""
import align20
from align20 import Book

align20.D = 'D94'
b = Book()
WHEN = 'maintainer, 17 Dec 2026: follow 2.0.'

# ---------------------------------------------------------------- items 1 and 6
why = ('Item 1: a URI value has a scheme, as at every format: uri site of 2.0 (mBB 27ffbf33ea, pattern '
       r'^[a-zA-Z][a-zA-Z0-9+.-]*:[^\s]*$); ' + WHEN)
pat = next((p for p in b.s['Patterns'] if p['Pattern'] == 'patterns:AbsoluteUri'), None)
if pat is None:
    pat = b.blank('Patterns', Pattern='patterns:AbsoluteUri')
    b.s['Patterns'].append(pat)
pat.update({'Base type': 'xsd:anyURI', 'Regex': r'^[a-zA-Z][a-zA-Z0-9+.-]*:[^\s]*$', 'Source IG': 'cdifCore',
            'Status': 'decided', 'Notes': 'D94: a URI with a scheme (RFC 3986 scheme ":" then no whitespace), as at every '
            'format: uri site of 2.0 (mBB 27ffbf33ea). Used where the model had xsd:anyURI for a value (a url, contentUrl, '
            'a URI alternative); xsd:anyURI keeps its own lexical space.'})
for r in b.s['Properties']:
    if r['Status'] != 'dropped' and r['Value type'] == 'xsd:anyURI':
        b.set_prop(r['Class'], r['Property'], why, **{'Value type': 'patterns:AbsoluteUri'})
for u in b.s['Unions']:
    if u['Status'] != 'dropped' and u['Alternative type'] == 'xsd:anyURI':
        u['Alternative type'] = 'patterns:AbsoluteUri'
        u['Status'] = 'decided'
        b.note(u, why + ' (item 6: time:hasTRS, dcterms:relation, schema:url of a variable)', col='Notes')

# ---------------------------------------------------------------- item 2
why = ('Item 2: schema:conditionsOfAccess of a dataset may be an ODRL Offer (mBB ae2c2959d2, 0fc96f3a85); modelled for '
       'now as an open class (its @type only, like dcat:Role); maintainer, 17 Dec 2026.')
ns = next((n for n in b.s['Namespaces'] if n['Prefix'] == 'odrl'), None)
if ns is None:
    ns = b.blank('Namespaces', Prefix='odrl')
    b.s['Namespaces'].append(ns)
ns.update({'Title': 'ODRL Information Model 2.2', 'Namespace IRI': 'http://www.w3.org/ns/odrl/2/', 'XMI prefix': 'odrl',
           'XMI namespace IRI': 'https://w3id.org/cdif/odrl/xmi/',
           'Source release': 'ODRL 2.2; W3C Recommendation 2018-02-15 (https://www.w3.org/TR/odrl-model/)',
           'Status': 'decided', 'Notes': 'D94: package added for odrl:Offer (CDIF 2.0 conditionsOfAccess); no source file '
           'pinned (no odrl property is modelled yet); the definition is in docs/odrl.'})
b.add_class('odrl:Offer', why, Kind='class', Abstract='no', **{'Type values': '["odrl:Offer"]', 'Identity': 'optional',
            'Source IG': 'cdifCore'})
b.union('unions:LabeledLinkOrOfferOrString', 'cdifCore',
        [('labeledLink', 'cdif:LabeledLink', 'either'), ('offer', 'odrl:Offer', 'embedded'), ('string', 'String', 'n/a')], why)
b.set_prop('schema:Dataset', 'schema:conditionsOfAccess', why, **{'Value type': 'unions:LabeledLinkOrOfferOrString'})

# ---------------------------------------------------------------- item 3
why = 'Item 3: a labelled link requires schema:url, as in 2.0 (mBB bf82f1186a); ' + WHEN
b.set_prop('cdif:LabeledLink', 'schema:url', why, Min='1')
b.select('cdifCore', 'cdif:LabeledLink', 'schema:url', why, req='required', lo='1', hi='1')

# ---------------------------------------------------------------- item 4
why = 'Item 4: schema:affiliation of a person is repeatable, as in 2.0 (mBB fcbc9d3fff); ' + WHEN
b.set_prop('schema:Person', 'schema:affiliation', why, Max='*', **{'JSON shape': 'array'})
b.select('cdifCore', 'schema:Person', 'schema:affiliation', why, req='optional', lo='0', hi='*')

# ---------------------------------------------------------------- item 5
why = 'Item 5: dqv:isMeasurementOf is a single value, as in 2.0 (mBB 14162c570e); ' + WHEN
b.set_prop('dqv:QualityMeasurement', 'dqv:isMeasurementOf', why, Max='1', **{'JSON shape': 'scalar'})
b.select('cdifDiscovery', 'dqv:QualityMeasurement', 'dqv:isMeasurementOf', why, req='required', lo='1', hi='1')

b.save()
print('D94 applied')
