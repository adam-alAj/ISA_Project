# P9 traceability audit

Date: 2026-11-15. Sources: `docs/traceability_matrix.csv`, `docs/task_board.csv`,
source/test inventory, and the supplied transcript in
`reports/qa/evidence/pasted_full_test_run_2026-11-15.txt`.

## Summary

The matrix contains 49 FR/NFR/AC rows and one P5 gate row. Two fresh runs were
provided: a coverage run had six UI worker failures; the subsequent
non-coverage run had 93 passes and one P6 responsiveness failure (189.67 ms
max GUI gap). Previously stale `Not Started` rows now read `Not Verified (P9
suite: 88/94 passed; gate failed)`; that text records the first run, so it
should be updated after the post-fix run. AC-05 and AC-06 retain their explicit
statuses. No overall MUST compliance percentage is claimed.

## Code and test links by area

| Requirement area | Code | Observed tests/evidence | Current status |
|---|---|---|---|
| FR-01…07: map import, scale, editing, occupancy and endpoints | `src/map_processing/`, `src/environment/` | `tests/test_p2_environment.py`, `tests/test_map_v03_geometry.py` passed in supplied run | Core tests passed; individual FR-to-test assertions still need explicit mapping. |
| FR-10, FR-12, NFR-01, NFR-03: planners and determinism | `src/algorithms/` | `tests/algorithms/test_search.py` passed | Synthetic correctness, weighted paths, tie behavior and greedy trap are covered; three-run deterministic acceptance evidence not supplied. |
| FR-08, FR-16…19: robot resources and stop rules | `src/robot/`, `src/simulation/` | `tests/robot/test_robot.py`, `tests/test_search_finished_metrics.py` passed | Core checks passed; integrated AC linkage pending. |
| FR-15, TS-08/09: coverage behavior | `src/coverage/`, `src/simulation/coverage.py` | `tests/coverage/test_coverage.py`, `tests/coverage/test_p5_gate.py` passed (13 tests) | Complete/partial coverage tests passed; P9 edge matrix pending. |
| FR-11, FR-13, FR-20, AC-05: desktop UI | `src/app/`, `src/visualization/` | `tests/ui/`; latest no-coverage run has one measured responsiveness failure; historical P6 gate report | Current UI gate fails; P9-UI-01 open. |
| FR-22…25, P8 analytics/reporting | `src/analytics/`, `src/reporting/`, `schemas/` | `tests/analytics/` and `tests/reporting/` passed (11 tests) | Artifacts and tests exist; no completed P8 gate report. |
| NFR-08, NFR-12, AC-09: fault handling/offline workflow | `src/app/`, `src/map_processing/` | No full fault-injection/socket-block evidence in transcript | Not demonstrated. |

## Unimplemented or unverified requirements

- **AC-06 (MUST):** 3D removed under ADR-0022; formal instructor
  acknowledgement remains pending. It is not passed.
- **All MUST rows:** the full acceptance condition requires individual
  requirement-to-test mapping and passing results. The six failing UI tests
  and absent full acceptance report prevent certification.
- **P9 edge-case matrix, repeated determinism, schema compatibility, truncated
  or wrong-shape input, read-only folder and socket-block offline test:** no
  evidence in the supplied transcript.
- **NFR-04/NFR-11:** no current six-algorithm × two-mode real-map runtime/memory
  table. The 88% figure is code coverage, not performance.
- **P9.13/P9.16:** the fresh UI responsiveness/worker tests fail; human
  usability results remain blank.
- **Target-machine install/demo and AC-01…AC-09/TS-01…TS-09 individual
  acceptance:** incomplete.

The P8 deliverables and tests are present. Its 20 task-board rows now read
`In Review (P9 verification pending)` because the previous `Not Started`
statuses conflicted with repository artifacts. This is not a P8 pass; reconcile
each task after the split full-suite and coverage runs and publish a P8 gate
report.
