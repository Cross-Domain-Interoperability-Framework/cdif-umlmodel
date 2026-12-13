"""GEN-01, GEN-04, RM-12: the tool reads only the XMI and imports nothing of the model generator."""
import ast
from pathlib import Path

PKG = Path(__file__).parent.parent / 'cdifm2t'


def test_no_generator_imports():                                     # GEN-04
    for p in PKG.rglob('*.py'):
        if '_vendor' in p.parts:
            continue
        for node in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
                assert not any(n == 'generator' or n.startswith('generator.') for n in names), f'{p}: imports {names}'


def test_only_reader_parses_xml():                                   # GEN-01, RM-12
    for p in PKG.rglob('*.py'):
        if p.name != 'reader.py' and '_vendor' not in p.parts:
            assert 'lxml' not in p.read_text(encoding='utf-8'), f'{p} parses XML itself'
