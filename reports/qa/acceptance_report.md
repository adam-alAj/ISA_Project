# P9 acceptance report

Date: 2026-11-15. Evidence: raw transcripts under `reports/qa/evidence/`.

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
