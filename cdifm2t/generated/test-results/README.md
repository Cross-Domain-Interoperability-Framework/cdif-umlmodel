# `generated/test-results/` – test and check logs

Logs of the checks run on 15 Dec 2026 against the repository and the output in `generated/` (model release CDIF 2.0,
toolkit branch `toolkit-align-2.0`, D87).

| File | Content | Result |
| --- | --- | --- |
| `pytest.log` | full pytest output, run with `CDIF_TOOLKIT` set so the toolkit tests ran too (rule grammar parity, comparison with 1.1) | 415 passed, 2 failed, 0 skipped |
| `pytest-junit.xml` | the same run as JUnit XML, for CI tools and test viewers | |

The two failures are `test_mypy_strict` and `test_ruff`: mypy and ruff were not installed where this run was made, so
they could not start. The ruff and mypy logs of the 1.1 run (13 Dec 2026), and the pip install check of the generated
package, were removed rather than kept against the new output; they need a re-run where those tools are installed.
