"""RM-01, GEN-06: reading the XMI and rejecting items outside interface spec section 2."""
import pytest

from cdifm2t.reader import InputError, multiplicity, read

from .conftest import MODEL


def test_reads_model():
    d = read(MODEL)
    assert d.model.name == 'CDIFModels'
    assert len(d.by_id) > 7000
    assert d.get('schema.Dataset.name').ref('type') == 'prim:String'


def test_multiplicity_defaults():
    d = read(MODEL)
    assert multiplicity(d.get('schema.Dataset.name')) == (1, 1)
    assert multiplicity(d.get('schema.Dataset.distribution')) == (0, None)


def _mutate(tmp_path, old, new):
    text = MODEL.read_text(encoding='utf-8')
    assert old in text
    p = tmp_path / 'bad.xmi'
    p.write_text(text.replace(old, new, 1), encoding='utf-8')
    return p


@pytest.mark.parametrize('old,new,what', [
    ('xmi:type="uml:Class"', 'xmi:type="uml:Interface"', 'metaclass uml:Interface'),
    ('<isAbstract>', '<isLeaf>true</isLeaf><isAbstract>', 'unknown element <isLeaf>'),
    ('PrimitiveTypes.xmi#String', 'PrimitiveTypes.xmi#Real', 'href to'),
    ('xmi:idref="schema.Dataset"', 'xmi:idref="schema.NoSuchClass"', 'unknown xmi:id'),
])
def test_rejects_items_outside_section_2(tmp_path, old, new, what):
    with pytest.raises(InputError, match=what):
        read(_mutate(tmp_path, old, new))
