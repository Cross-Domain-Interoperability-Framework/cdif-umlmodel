"""GEN-05: the vendored rule parser is the toolkit's reference implementation, unchanged."""
import hashlib
import os
from pathlib import Path

import pytest

from cdifm2t._vendor import rule_grammar as grammar

VENDORED = Path(__file__).parent.parent / 'cdifm2t' / '_vendor' / 'rule_grammar.py'
SHA256 = '60c1b4b57a223a36c618c23e41fb37d1863dd83a5e27c33a2fa2b199ffa9be0e'


def test_vendored_copy_unchanged():
    assert hashlib.sha256(VENDORED.read_bytes()).hexdigest() == SHA256


@pytest.mark.skipif('CDIF_TOOLKIT' not in os.environ, reason='set CDIF_TOOLKIT to a toolkit checkout for the parity test')
def test_parity_with_toolkit():
    src = Path(os.environ['CDIF_TOOLKIT']) / 'generator' / 'rule_grammar.py'
    assert src.read_bytes() == VENDORED.read_bytes(), 'toolkit rule_grammar.py changed: re-vendor and update SHA256'


def test_one_or_more_and_has_type():                                # D90: the new path step and condition
    c = grammar.parse_condition('(inverse of (one or more of schema:hasPart)) has type schema:DataDownload')
    assert c == ('hasType', ('path', [('inverse', ('path', [('oneOrMore', ('path', [('prop', 'schema:hasPart')]))]))]),
                 'schema:DataDownload')
    assert grammar.parse_condition('(one or more of schema:hasPart) / schema:name present') == \
        ('present', ('path', [('oneOrMore', ('path', [('prop', 'schema:hasPart')])), ('prop', 'schema:name')]))
