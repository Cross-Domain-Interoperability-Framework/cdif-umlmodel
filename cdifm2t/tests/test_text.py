"""RM-08, TXT-01 to TXT-03: rST comments and their plain-text form."""
from cdifm2t import text

RST = """Definition
==========

A ``literal``, *emphasis*, **strong** and `a link <https://example.org/x>`__ and https://example.org/y.

- first
- second

term
   its definition

.. a comment

Source definition
=================

::

   {"@id": "x"}
"""


def test_sections():
    c = text.parse(RST)
    assert list(c.plain) == ['Definition', 'Source definition']


def test_plain_text_rules():                                         # TXT-02
    c = text.parse(RST)
    d = c.plain['Definition']
    assert 'A literal, emphasis, strong and a link (https://example.org/x) and https://example.org/y.' in d
    assert '- first\n- second' in d
    assert 'term: its definition' in d
    assert 'a comment' not in d
    assert c.plain['Source definition'] == '{"@id": "x"}'
    assert c.description() == d + '\n\n{"@id": "x"}'


def test_single_section_comment():
    assert text.parse('Definition\n==========\n\nOnly this.').plain == {'Definition': 'Only this.'}


def test_no_trailing_whitespace(model):                             # TXT-03
    for c in model.classifiers.values():
        if c.comment:
            for v in c.comment.plain.values():
                assert all(line == line.rstrip() for line in v.splitlines())


def test_backslash_escape_not_kept_as_null(model):
    """TXT-02: an rST backslash escape (`\\*`) gives the character, without docutils' internal null byte."""
    d = model.classifiers['schema.FindAction'].comment.description()
    assert '\x00' not in d and 'Related actions: * SearchAction' in d
    assert not any('\x00' in (c.comment.description() if c.comment else '') for c in model.classifiers.values())
