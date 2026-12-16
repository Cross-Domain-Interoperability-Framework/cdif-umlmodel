"""GEN-05: the vendored rule parser is the toolkit's reference implementation, unchanged."""
import hashlib
import os
from pathlib import Path

import pytest

VENDORED = Path(__file__).parent.parent / 'cdifm2t' / '_vendor' / 'rule_grammar.py'
SHA256 = '771a5a782f197fbe84251b19e6224314995b6e80572dc1e6dc680536a2fffbfb'


def test_vendored_copy_unchanged():
    assert hashlib.sha256(VENDORED.read_bytes()).hexdigest() == SHA256


@pytest.mark.skipif('CDIF_TOOLKIT' not in os.environ, reason='set CDIF_TOOLKIT to a toolkit checkout for the parity test')
def test_parity_with_toolkit():
    src = Path(os.environ['CDIF_TOOLKIT']) / 'generator' / 'rule_grammar.py'
    assert src.read_bytes() == VENDORED.read_bytes(), 'toolkit rule_grammar.py changed: re-vendor and update SHA256'
