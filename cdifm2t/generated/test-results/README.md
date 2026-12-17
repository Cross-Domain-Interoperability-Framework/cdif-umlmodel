# `generated/test-results/` – test and check logs

Logs of the checks run on 17 Dec 2026 against the repository and the output in `generated/` (model release CDIF 2.0,
toolkit branch `toolkit-align-2.0-issue8`, with D93, JS-14, D94 and D95). All passed.

| File | Content | Result |
| --- | --- | --- |
| `pytest.log` | full pytest output, run with `CDIF_TOOLKIT` set so the toolkit tests ran too (rule grammar parity, comparison with 1.1) | 504 passed, 0 failed, 0 skipped |
| `pytest-junit.xml` | the same run as JUnit XML, for CI tools and test viewers | |
| `ruff.log` | `ruff check .` on the tool | clean |
| `mypy.log` | `mypy cdifm2t` on the tool | clean |
| `cdif_models-mypy-strict.log` | `mypy --strict` on the generated Pydantic package (PY-09) | clean |
| `cdif_models-ruff.log` | ruff on the generated package with its own rule set (PY-09) | clean |
| `cdif_models-install.log` | the package installed with pip into a fresh virtual environment, then the 38 test records validated through `validate_entry` at each of their entry points | 47 of 47 checks as expected |
