# P9 test execution report

Date: 2026-12-06 (current verification). Historical raw transcripts are retained
in `reports/qa/evidence/`.

## Current verification (2026-12-06)

| Command | Result | Evidence |
|---|---|---|
| `python -m pytest -q` | 105 passed in 81.60 s | `reports/qa/p9_gate_verification_2026-12-06.md` |
| targeted coverage (`src.environment`, `src.robot`, `src.algorithms`, `src.coverage`, `src.analytics`, fail-under 85) | 86 passed, 87.89% | same |
| `ruff check src tests scripts` | All checks passed | same |
| `python scripts/smoke_test.py` | 12/12 PASS | same |
| `python scripts/verify_package.py` | PASS | same |
| `python scripts/verify_final_dataset.py` | PASS (48 records, 97 files, 24 rows) | `data/experiments/final/final_manifest.json` |
| Five responsiveness runs | 5/5 PASS, max gap 29.93 ms | `reports/qa/evidence/p9_responsiveness_2026-12-06.txt` |

## Historical records (2026-11-15)

## Runs received

| Run | Mode | Result | Evidence |
|---|---|---|---|
| Earlier full run | pytest-cov enabled | 88 passed, 6 UI timeouts; process ended with live-QThread fatal error. Coverage 88%. | `pasted_full_test_run_2026-11-15.txt`, SHA-256 `C5E1C46C2463C574F6B5A59F2E0D721D79AC27675B548B6DEB690EC3E8B83319` |
| Differential full run | No coverage | 93 passed, 1 failed in 127.30 s. Failure: P6 department coverage GUI responsiveness. | `p6_performance_failure_2026-11-15.txt`, SHA-256 `53AD2AAD02767E6144082870851B0733BEAB2FA578B5304F55E02F6E25C27E5D` |

The no-coverage result shows coverage instrumentation is not the sole cause.
The lone failure is reproducible evidence of a P6 gate issue, not a timeout
threshold problem: 8.538 s run, 177 UI updates (20.73 Hz), 189.67 ms maximum
GUI timer gap, expected `<100 ms`, and correct `battery_depleted` terminal
reason. The modified source has not yet been rerun.

## Current change verification

The revised check scripts run the full suite without coverage, a separate core
coverage pass with `--cov-fail-under=85`, then five independent responsiveness
runs. The script stops on the full-suite failure, so neither the separated
coverage pass nor the five-repeat block has been executed yet. Only PowerShell
and Bash syntax checks have been performed after the source change. See
`p6_responsiveness_investigation.md` for code path, hypothesis, diagnostics and
the after-run table.

No assertion or coverage threshold was weakened. No post-change pass is
claimed.
