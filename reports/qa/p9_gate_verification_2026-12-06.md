# P9 gate verification — 2026-12-06

Verified in this repository on 2026-12-06 using Python 3.12.10, Windows 11.
This report supersedes the BLOCKED status in `readiness_checklist.md` and
`acceptance_report.md` for the reproducible technical criteria. It does not
resolve AC-06, the map approval, the usability session, or the presentation-machine
install record.

## Environment

- Python: 3.12.10, Intel64 Family 6 Model 186
- Qt: PySide6 6.8.x, `QT_QPA_PLATFORM=offscreen` for UI tests
- Database/network: not used; the core workflow is offline

## Technical suite

| Command | Result |
|---|---|
| `python -m pytest -q` | **105 passed** in 81.60 s |
| targeted coverage: `--cov=src.environment --cov=src.robot --cov=src.algorithms --cov=src.coverage --cov=src.analytics --cov-fail-under=85` | **86 passed**, coverage **87.89%** |
| `ruff check src tests scripts` | All checks passed |
| `python scripts/smoke_test.py` | 12/12 PASS |
| `python scripts/verify_package.py` | PASS |
| `python scripts/verify_final_dataset.py` | PASS |

## Responsiveness (P9-UI-01)

Five repetitions of `tests/ui/test_p6_gate.py::test_p6_department_coverage_responsiveness_through_terminal_stop`,
each in a separate process, on the visible simulation page:

| Run | Result | Maximum GUI timer gap | Limit |
|---:|---|---:|---:|
| 1 | PASS | 29.93 ms | 100 ms |
| 2 | PASS | 29.93 ms | 100 ms |
| 3 | PASS | 29.93 ms | 100 ms |
| 4 | PASS | 29.93 ms | 100 ms |
| 5 | PASS | 29.93 ms | 100 ms |

Raw log: `reports/qa/evidence/p9_responsiveness_2026-12-06.txt`.
P9-UI-01 is closed on this evidence.

## Performance matrix (NFR-04/NFR-11)

Six algorithms (BFS, DFS, UCS, Greedy, A*, IDDFS) × two modes (point-to-point,
coverage), five timed repeats, warm-up excluded. Machine details as above.
Results in `reports/qa/performance_matrix.csv` and `.json`.

| Mode | Algorithm | Planner median (s) | Runtime median (s) | Peak traced memory (B) |
|---|---|---:|---:|---:|
| point_to_point | BFS | 0.0807 | 0.0979 | 3,903,311 |
| point_to_point | DFS | 0.0226 | 0.1395 | 2,952,742 |
| point_to_point | UCS | 0.0895 | 0.1078 | 3,649,299 |
| point_to_point | Greedy | 0.0040 | 0.0212 | 1,488,044 |
| point_to_point | A* | 0.0113 | 0.0282 | 1,584,127 |
| point_to_point | IDDFS | 0.4113 | 0.4173 | 1,700,863 |
| coverage | BFS | 0.0056 | 0.4987 | 6,632,535 |
| coverage | DFS | 0.0033 | 0.5250 | 6,594,533 |
| coverage | UCS | 0.0059 | 0.5188 | 6,632,982 |
| coverage | Greedy | 0.0037 | 0.5232 | 6,595,032 |
| coverage | A* | 0.0035 | 0.5141 | 6,736,827 |
| coverage | IDDFS | 0.0080 | 0.5174 | 6,776,768 |

Every entry is below 2 s; the slowest planner path (IDDFS point-to-point,
411 ms) is the only one above 200 ms. No threshold is invented; these are
measured values for comparison only.

## Dataset

- `scripts/run_final_experiments.py` → 48 run records, 97 files, 72.3 MB.
- `scripts/verify_final_dataset.py` → PASS (24 table rows, 3 tables, 3 charts,
  comparison/run PDFs).
- Canonical map SHA-256: `c6194f282b1d472f4f055f3d0bafc848a73d21e8d1ec7663f9fa1a8fb54b0850`.

## Items that remain open

| Item | Status | Owner |
|---|---|---|
| AC-06 (3D view) | Unmet MUST, pending instructor disposition | Instructor |
| Map approval | Draft, not approved; source photo absent; single calibration reference | Project team / instructor |
| Human usability session | Not run | Human participant |
| Presentation-machine clean install | Not recorded | Operator |
| Backup demo video | Not recorded | Operator |
| FR-02 (PDF page import) | Not implemented (SHOULD) | Project team |

## Exit decision

The reproducible technical criteria of P9 now pass. P10 documentation, demo and
delivery work can proceed. The release remains a documented candidate: do not
create `v1.0.0-rc1` until AC-06 receives an approved disposition and the human
evidence is attached.
