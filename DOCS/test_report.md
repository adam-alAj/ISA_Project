# Test report

Current verification: **2026-12-06**, repository branch `chore/remove-3d`,
Python 3.12.10, PySide6 6.12.0, pytest 9.2.0, Windows 11
(`Windows-11-10.0.26200-SP0`).

## 1. Strategy

| Level | What is covered | Where |
|---|---|---|
| Unit | Grid/neighbour rules, inflation, robot atoms, battery/lifetime, each planner on reference graphs, counters, target policy, metric extraction | `tests/test_p2_environment.py`, `tests/robot/`, `tests/algorithms/`, `tests/coverage/` |
| Property/invariant | 10,000 seeded move attempts; 100 seeded planner scenarios; determinism over three repetitions; bounded event/snapshot memory | `tests/algorithms/test_search.py`, `tests/robot/test_robot.py`, `tests/test_p9_acceptance_hardening.py` |
| Contract | Frozen event schema, replay equivalence, run-record identity/digest, schema validation, comparison incomparability guards | `tests/analytics/`, `tests/test_search_finished_metrics.py`, `tests/test_event_log_thread_safety.py` |
| Integration | Map bundle → engine → coverage → record → CSV/PDF, offline | `tests/analytics/test_app_records.py`, `tests/reporting/` |
| UI | Seven screens, engine/UI number equality, overlay layers, legend/contrast, worker cancellation/close, responsiveness | `tests/ui/` |
| Geometry | Spec rasterisation, v0.2 hall/door preservation, room ordering, reachability | `tests/test_map_v03_geometry.py` |

Synthetic fixtures (`tests/maps/synthetic.py`) provide open rooms, corridors,
wall detours, disconnected regions, narrow passages and the TS-08/TS-09
coverage scenarios. Department-map tests use the shipped map bundle.

## 2. Results

| Command | Result | Evidence |
|---|---|---|
| `python -m pytest -q` | **105 passed** in 81.60 s, exit 0 | this report; reproduce locally |
| `python -m pytest tests --ignore=tests/ui --cov=src.environment --cov=src.robot --cov=src.algorithms --cov=src.coverage --cov=src.analytics --cov-fail-under=85` | **86 passed; 87.89%** targeted coverage, exit 0 | gate is 85% |
| `python -m ruff check src tests scripts` | **All checks passed** | exit 0 |
| Five responsiveness repetitions | **5/5 pass**, max GUI timer gap 29.93 ms (limit 100 ms) | `reports/qa/evidence/p9_responsiveness_2026-12-06.txt` |
| Final dataset integrity | **PASS** — 48 records, 97 files, 24 table rows | `scripts/verify_final_dataset.py` output |

Earlier P9 reports recorded 96 passed / 2 failed because the environment had no
usable interpreter or the responsiveness test measured a hidden page. Those
transcripts remain historical evidence; they are not current results. The
current numbers above were produced by the commands shown, on this checkout.

### 2.1 Responsiveness repetitions

Coverage run at the fastest presentation speed, simulation page visible,
offscreen Qt platform.

| Repetition | Elapsed | UI updates | Update rate | Max GUI timer gap | Stop reason |
|---:|---:|---:|---:|---:|---|
| 1 | 2.969 s | 63 | 21.22 Hz | 23.38 ms | `battery_depleted` |
| 2 | 2.953 s | 63 | 21.34 Hz | 26.69 ms | `battery_depleted` |
| 3 | 3.327 s | 71 | 21.34 Hz | 29.93 ms | `battery_depleted` |
| 4 | 3.011 s | 64 | 21.26 Hz | 28.58 ms | `battery_depleted` |
| 5 | 3.710 s | 79 | 21.30 Hz | 25.77 ms | `battery_depleted` |

Polls stayed below 12.6 ms, overlay updates below 4.6 ms and map paint below
5.1 ms. Full diagnostics are in the evidence file.

## 3. Coverage figures

Targeted statement coverage across `src.environment`, `src.robot`,
`src.algorithms`, `src.coverage` and `src.analytics`: **87.89%** (1,553/1,767
statements). Lowest covered modules in that set are `battery.py` (73%),
`lifetime.py` (74%) and `coverage/controller.py` (85%). The 85% gate is applied
to the targeted set, not to the whole repository; whole-`src` coverage including
UI, map import and reporting helpers is 82% and is not the release criterion.

## 4. Traceability summary

`docs/traceability_matrix.csv` now names the actual test function that covers
each row.

| Group | Total | Verified | Not verified |
|---|---:|---:|---:|
| FR | 28 | 26 | FR-02 not implemented (SHOULD); FR-21 descoped (SHOULD) |
| NFR | 12 | 11 | NFR-09 has manual evidence only (presentation-machine record pending) |
| AC | 9 | 8 | **AC-06 UNMET** (3D descoped, pending instructor disposition) |

All MUST requirements except AC-06 are linked to passing automated tests.
AC-06 is intentionally not marked passed; see
`docs/SRS_v1.1_deviations.md`.

## 5. Defect found and fixed during P10

While generating the final dataset, a long coverage mission was stored with
96.07% coverage as 40.5% and 4,592 steps as 2,212. Cause: run records derived
metrics from the bounded 10,000-event in-memory ring instead of the complete
durable event sink. Fix: `AppController._complete_event_rows` reads the JSONL
sink and falls back to the ring only when no sink exists. Regression test:
`tests/test_run_record_event_sink.py` forces a five-event ring and asserts the
stored metrics match the completed mission. All records in
`data/experiments/final/` were regenerated after the fix.

## 6. Known issues and limitations

| ID | Severity | Status | Impact |
|---|---|---|---|
| KI-SCOPE-01 / KI-P9-02 | Requirements | Open | AC-06 MUST unmet; release cannot claim full SRS compliance |
| KI-P9-03 | Evidence | Open | Human usability session and presentation-machine clean install not performed |
| Map approval | Process | Open | Map is draft; source photo absent; one calibration reference |
| Coverage ceiling | Design | Documented | High-resource coverage stops at ~96% on this map (centre-based targets) |
| IDDFS budget | Design | Documented | Budget exhausted at depth 93; reported, not hidden |
| KI-P6-01 | Low/Medium | Open | Playback slider controls presentation rate, not simulation pacing |
| KI-P6-02 | Low | Open | Single calibration reference gives no residual estimate |
| KI-P6-03 | Low | Open | Some UI strings remain inline for translation |

Resolved defects previously tracked: deque mutation during polling (fixed with
`EventLog.snapshot_events()`), structural coverage counting disconnected
components (ADR-0020), frontier repaint cost (cached), and the run-record
metric truncation described above.

## 7. What automated tests do not prove

- That a fresh user can install the app on a clean machine. That is a human
  clean-install check.
- That the map matches the original paper drawing; the photo is absent.
- That a first-time user understands the UI. That is the usability session.
- That the plan is compliant with an instructor's disposition on AC-06.

These are reported as open, not as passes.
