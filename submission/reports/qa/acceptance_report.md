# P9 acceptance report

## Current independent readiness audit (2026-12-06)

The reproducible technical criteria now pass on Python 3.12.10. See
`p9_gate_verification_2026-12-06.md`. AC-06, map approval and the human
records remain open and are carried into the P10 release checklist.

| Criterion | Current status | Evidence |
|---|---|---|
| 100% MUST linked to passing tests | Partial (AC-06 only) | `docs/traceability_matrix.csv`: AC-06 unmet; all other MUST verified |
| AC-01…AC-09 pass with evidence | Partial (AC-06 only) | `reports/qa/p9_gate_verification_2026-12-06.md` |
| Zero open critical/high defects | PASS (P9-UI-01 closed) | responsiveness 5/5 PASS, max gap 29.93 ms |
| Determinism, persistence, offline, error handling | PASS | 105 tests passed; offline test present |
| Real-map performance and target-machine demo | Partial (matrix pass; target machine pending) | `reports/qa/performance_matrix.csv` |
| Human usability review | Human action | `docs/p6_manual_check.md`, `docs/usability_test.md` |
| Clean installation on presentation machine | Human action | `reports/qa/presentation_machine_install_record.md` |

## Current independent readiness audit (2026-12-05)

This audit supersedes the release decision below only where it reports the
current checkout and the fresh command attempt. Historical test transcripts
remain historical evidence; they are not evidence that this checkout passes.

| Criterion | Previous status | Actions and current evidence | Current status / remaining dependency |
|---|---|---|---|
| 100% MUST requirements linked to passing tests | Fail / not demonstrated | Reviewed `docs/traceability_matrix.csv`; AC-06 is explicitly unfulfilled. The current full validation script was invoked and exited before tests because no supported interpreter was found. | **BLOCKED.** Obtain a supported Python 3.11/3.12 runtime, execute the suite, and resolve every failed or unverified MUST mapping. |
| AC-01…AC-09 pass with evidence | Fail / not demonstrated | Reviewed the traceability row and ADR-0022. AC-06 remains a MUST and has no passing test. No instructor disposition is present. | **BLOCKED.** Instructor must provide the disposition recorded in `instructor_ac06_disposition.md`; restore the requirement if it is not accepted as a scope change. Then verify all ACs with evidence. |
| Zero open critical/high defects | Fail | P9-UI-01 remains open. Historical responsiveness runs include gaps above the unchanged 100 ms limit. Instrumentation found short poll/overlay callbacks, but earlier paint measurements were invalid because the simulation page was hidden. No after-fix measurement is available in this checkout. | **BLOCKED.** Reproduce with the simulation page visible on supported Python, capture a valid five-run set and diagnose any outlier before closing the defect. |
| Determinism, persistence, offline, error handling pass | Partial | Reviewed the historical execution report and readiness checklist. Required evidence is incomplete; the current test command could not start. | **NOT VERIFIED.** Run the prescribed tests on the supported environment and attach complete logs, including fault injection and schema compatibility. |
| Real-map performance and target-machine demo verified | Fail / human action | `performance_report.md` states the six-algorithm × two-mode matrix was not run. Current environment does not have a usable supported interpreter. No presentation-machine record is attached. | **BLOCKED.** Run and retain the matrix; presentation-machine operator must complete `presentation_machine_install_record.md`. |
| Human usability review | Pending | The existing `docs/p6_manual_check.md` and `docs/usability_test.md` provide tasks, criteria, and blank result forms; no participant results are recorded. | **HUMAN ACTION.** A participant unfamiliar with the project must perform and record the session. |
| Clean installation on presentation machine | Pending | The repository check command was attempted here and reported `No usable Python 3.11/3.12 interpreter found`. This is not a clean-install pass. | **HUMAN ACTION.** Restore/use a supported Python installation and complete the presentation-machine record using only README steps. |

### Current command result

Executed from the repository root on 2026-12-05:

```text
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1
No usable Python 3.11/3.12 interpreter found. Create the README venv and install requirements.txt.
```

The existing `.venv/pyvenv.cfg` names the base interpreter
`C:\Users\HP\AppData\Local\Programs\Python\Python312\python.exe`; invoking
`.venv\Scripts\python.exe --version` reports that this interpreter is absent.
The check script's supported-version guard therefore stopped before pytest,
coverage, GUI responsiveness repetitions, lint, or type checks. No current
test pass is claimed. The exact console output is reproducible with the
command above; the checkout remains clean apart from this documentation work.

### Root-cause status

- **P9-UI-01:** the acceptance failure is real, but its technical cause is not
  isolated by the retained logs. Earlier runs show timer gaps of 189.67 ms and
  intermittent values up to 494.88 ms. Recorded `_poll_run()` and
  `set_overlay()` durations were short in one diagnostic run, while
  `drawForeground()` measured 0.00 ms because the simulation page was hidden.
  Worker Python CPU competing for the GIL is a plausible hypothesis, not a
  demonstrated root cause. Do not select a deeper optimization until valid
  visible-map measurements identify the blocking interval.
- **AC-06:** this is a requirements disposition dependency, not a code-only
  defect. ADR-0022 records removal of 3D and explicitly leaves the MUST
  unpassed pending instructor acknowledgement. A prepared response form is
  at `reports/qa/instructor_ac06_disposition.md`.
- **Usability and target installation:** both require a human participant or
  presentation machine. The existing usability forms are ready; an install
  execution record is at `reports/qa/presentation_machine_install_record.md`.
- **Runtime validation:** the immediate blocker in this agent environment is
  absence of Python 3.11/3.12. This prevents safely validating the existing
  implementation changes; it does not establish that they fail or pass.

### Exit decision

**P9 remains BLOCKED. P10 prerequisites are not satisfied.** Do not create a
release candidate tag or claim acceptance until the technical suite and
responsiveness criteria pass, AC-06 receives a legitimate disposition, and
the human usability and clean-install evidence is attached.

## Historical report (2026-11-15)

Evidence: raw transcripts under `reports/qa/evidence/`.

## Gate results

| Criterion | Result | Evidence / reason |
|---|---|---|
| 100% MUST linked to a passing test | FAIL / NOT DEMONSTRATED | Latest supplied run is 96 passed / 2 failed, with both remaining failures in P6 GUI responsiveness. Coverage is 87.87%. AC-06 remains pending instructor acknowledgement. |
| AC-01…AC-09 pass with evidence | FAIL / NOT DEMONSTRATED | AC-06 remains unfulfilled; the P6 run has a measured responsiveness failure; individual evidence for every AC is not assembled. |
| Zero open critical/high defects | FAIL | P9-UI-01 remains open because repeated GUI timer gaps exceed 100 ms. Worker lifecycle tests are no longer listed among failures, though a fresh Qt warning scan remains outstanding; AC-06 remains an acceptance blocker. |
| Determinism, persistence, offline and error handling pass | PARTIAL | The no-coverage suite passed 93 tests. Full repeated determinism, offline socket blocking, all fault injection and schema compatibility evidence is still missing. |
| Real-map performance and target-machine demo verified | FAIL / HUMAN ACTION | Latest candidate is not yet verified. The prior run had 164.97 ms and 107.56 ms timer gaps. NFR-04/NFR-11 six-algorithm × two-mode runtime/memory table and target-machine demo remain pending. |

## P6 responsiveness defect

| ID | Severity | Status | Steps / expected vs actual | Regression test |
|---|---|---|---|---|
| P9-UI-01 | High, gate blocker | Candidate applied in working tree; verification pending | Rerun full suite and P6 performance gate after frontier caching, corrected paint measurement, and cooperative worker yields. | `tests/ui/test_desktop_ui.py::test_frontier_overlay_is_cached_and_removed_cells_are_cleared`; `tests/ui/test_p6_gate.py::test_worker_trace_cooperatively_yields_to_gui`; five repetitions of `tests/ui/test_p6_gate.py::test_p6_department_coverage_responsiveness_through_terminal_stop`; each must remain <100 ms. |

The source change caches frontier rendering and avoids scheduling map repaints
when overlays did not change. Profiling output now reports maximum
`_poll_run()`, `set_overlay()` and `drawForeground()` durations. The suspected
hot path has not been confirmed by measured before/after callback timings, and
the fix has not been executed in this session. See
`p6_responsiveness_investigation.md`.

## Other acceptance blockers

- **AC-06:** 3D is descoped under ADR-0022 while AC-06 remains MUST; instructor
  acknowledgement or an approved requirements change is required.
- **P9.15/P9.16:** clean presentation-machine install/demo and human usability
  session remain pending.
- **P9.11:** the required six-algorithm × two-mode real-map runtime and memory
  report is not present.

Do not tag `v1.0.0-rc1` or claim release readiness until the code change is
verified, all P9 MUST/AC checks pass, and human actions are documented.
