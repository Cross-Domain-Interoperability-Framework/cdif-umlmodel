# `cdifm2t/_vendor/` – vendored code

Code taken unchanged from the CDIF model toolkit. It is excluded from ruff and mypy (see `pyproject.toml`) because it
is not edited here.

| File | Purpose | Requirements |
| --- | --- | --- |
| `__init__.py` | package marker | |
| `rule_grammar.py` | verbatim copy of `generator/rule_grammar.py` from the toolkit, the reference implementation of the rule grammar (IS 7.4). `resolve.py` uses it to parse the `if` / `then` / `properties` fields of every RuleInformation entry | GEN-05, Q-01 |

- Source: CDIF model toolkit, `generator/rule_grammar.py`, as of model release CDIF 2.0 (toolkit branch toolkit-align-2.0, D87 group N, 16 Dec 2026)
- SHA-256: `771a5a782f197fbe84251b19e6224314995b6e80572dc1e6dc680536a2fffbfb`

`tests/test_rule_grammar.py` checks the hash. When the environment variable `CDIF_TOOLKIT` points to a toolkit
release, it also checks that the copy is identical to the toolkit's file (parity test).

**Updating.** When a new toolkit release changes the grammar:
1. Copy the file here.
2. Update the hash in this README and in `tests/test_rule_grammar.py`.
3. Run the full test suite.
