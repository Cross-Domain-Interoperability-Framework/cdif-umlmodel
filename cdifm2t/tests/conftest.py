"""Shared fixtures. The model under test is tests/data/cdif-model.xmi (model release CDIF 1.1), or $CDIF_MODEL."""
import os
from pathlib import Path

import pytest

from cdifm2t.resolve import load

DATA = Path(__file__).parent / 'data'
MODEL = Path(os.environ.get('CDIF_MODEL', DATA / 'cdif-model.xmi'))
REFERENCE = Path(os.environ.get('CDIF_REFERENCE', DATA / 'reference_entrypoints'))
SPEC = Path(__file__).parent.parent / 'spec'


@pytest.fixture(scope='session')
def model():
    return load(str(MODEL))
