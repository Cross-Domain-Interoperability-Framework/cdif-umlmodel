"""NF-03, RM-11: the same XMI gives byte-identical output."""
from cdifm2t.__main__ import main

from .conftest import MODEL


def test_two_runs_identical(tmp_path):
    a, b = tmp_path / 'a', tmp_path / 'b'
    assert main(['--model', str(MODEL), '--out', str(a)]) == 0
    assert main(['--model', str(MODEL), '--out', str(b)]) == 0
    fa = sorted(p.relative_to(a) for p in (a / 'scope').rglob('*.json'))
    assert fa == sorted(p.relative_to(b) for p in (b / 'scope').rglob('*.json')) and fa
    for rel in fa:
        assert (a / rel).read_bytes() == (b / rel).read_bytes()


def test_exit_code_invalid_input(tmp_path):                         # NF-02
    bad = tmp_path / 'bad.xmi'
    bad.write_text('<x/>')
    assert main(['--model', str(bad), '--out', str(tmp_path / 'o')]) == 2
