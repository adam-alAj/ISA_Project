# P6 GUI responsiveness investigation

Date: 2026-11-15. Input transcript:
`reports/qa/evidence/p6_performance_failure_2026-11-15.txt` (SHA-256
`53AD2AAD02767E6144082870851B0733BEAB2FA578B5304F55E02F6E25C27E5D`).
Follow-up transcript: `reports/qa/evidence/p6_repetition_failures_2026-11-15.txt`
(SHA-256 `9CB74C35B15AD777E2C453343D41FAEDD4470522E4CD4DD688E0FDF3A11E5D72`).

## Observed failure

The follow-up transcript records 95/95 uninstrumented tests passing and 79
core coverage tests passing at 87.81% (85% minimum). It then records five
focused GUI repetitions, of which three passed and two failed the unchanged
100 ms maximum timer-gap gate.

The uninstrumented full suite reported 93 passed and one failed. Department
coverage ended normally with `battery_depleted` after 8.538 s; it produced 177
poll updates at 20.73 Hz. The measured maximum GUI timer gap was 189.67 ms,
against the unchanged `<100 ms` gate. This differential run shows pytest-cov
overhead is not the sole cause.

## Execution path and likely hot path

`MainWindow._start_run()` starts `SimulationWorker` and a GUI `QTimer`. The
worker runs `AppController.run()` and `SimulationEngine.run_coverage()`;
`MainWindow._poll_run()` executes on the GUI thread, reads the newest events and
state, then calls `MapCanvas.set_overlay()`.

Before this change, `set_overlay()` replaced the frontier set and requested a
viewport repaint on every poll. Each `MapCanvas.drawForeground()` then looped
over every frontier cell and issued a separate `QPainter.drawPolygon()` call.
The frontier is capped at 2,000 cells. Repeating those Python/Qt calls for each
map repaint is the strongest source-level candidate for a long GUI callback.
The supplied run did not measure `_poll_run()`, `set_overlay()`, or paint
durations individually, so this is a likely cause, not a proven timing
correlation.

## Change made

- `MapCanvas` now caches frontier diamonds in a transparent `QImage` and draws
  that image once per foreground paint. It updates the cache only for added or
  removed frontier cells.
- `set_overlay()` requests a repaint only when visible state changed; unchanged
  cleaned/explored/frontier/path/robot state no longer schedules a redundant
  map repaint.
- The worker yields a 1 ms scheduling window every 32 expanded trace events.
  The pasted run showed callback times below 44 ms alongside timer gaps above
  100 ms, so GUI scheduling under CPU-bound search is also addressed.
- A regression test checks that frontier pixels appear in the cache and are
  cleared when the frontier cell is removed.
- The responsiveness test now records maximum `_poll_run()`, `set_overlay()`,
  and complete `paintEvent()` durations in addition to the required GUI timer gap.
  Its `<100 ms` assertion and simulation semantics are unchanged.
- `scripts/run_all_checks.ps1` and `.sh` repeat the focused responsiveness test
  five times in separate pytest processes after the full suite and coverage
  pass, writing each result under `reports/qa/evidence/`.

## Verification status

The user's run is the **before** measurement: 189.67 ms max gap. No **after**
measurement is claimed. The current execution shell cannot launch the user's
Python 3.12 virtual environment, and Computer Use runtime initialization also
failed, so the modified code and new regression test have not been executed
here. The source changes pass static diff review only; they require the focused
test, five repetitions, and full validation command in the local Python
environment before this issue can be closed.

| Run | Elapsed | UI updates | Rate | Max GUI gap | Max poll | Max overlay | Max map paint | Result |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Before original | 8.538 s | 177 | 20.73 Hz | 189.67 ms | n/a | n/a | n/a | FAIL |
| Before candidate, repeat 1 | 14.102 s | 286 | 20.28 Hz | 164.97 ms | 35.66 ms | 32.94 ms | invalid 0.00 ms | FAIL |
| Before candidate, repeat 2 | n/a | n/a | n/a | 64.81 ms | 24.83 ms | 24.53 ms | invalid 0.00 ms | PASS |
| Before candidate, repeat 3 | n/a | n/a | n/a | 67.99 ms | 29.67 ms | 29.37 ms | invalid 0.00 ms | PASS |
| Before candidate, repeat 4 | n/a | n/a | n/a | 91.64 ms | 21.30 ms | 20.98 ms | invalid 0.00 ms | PASS |
| Before candidate, repeat 5 | n/a | n/a | n/a | 107.56 ms | 43.84 ms | 43.50 ms | invalid 0.00 ms | FAIL |
| After 1 | pending | | | | | | | |
| After 2 | pending | | | | | | | |
| After 3 | pending | | | | | | | |
| After 4 | pending | | | | | | | |
| After 5 | pending | | | | | | | |

The original transcript and all subsequent run logs are retained as evidence;
do not mark P9-UI-01 resolved until all five after runs remain below 100 ms and
the complete regression script exits successfully.

## Worker lifecycle regression follow-up

The later full-suite evidence is `reports/qa/evidence/pytest_full.log`: 91
passed, five failed, 373.47 s. The first observed failure is a timeout waiting
for `AppController.coverage_controller` to become non-null. Subsequent coverage
tests also time out waiting for workers, and the point-to-point end-to-end test
times out after 30 s. The retained log does not contain worker stack samples or
setup timing, so it does not prove that all five failures share one root cause.

Code review confirms a cancellation race: coverage setup and controller
publication happen inside `AppController.run()` on the worker thread, while
`MainWindow._stop()` previously had no cancellation request to retain until
that controller existed. `closeEvent()` also blocked the GUI for up to five
seconds and depended on another close attempt after a timeout. The worker's
fixed 1 ms sleep every 32 expansions was introduced without post-change
profiling; it is removed. It now uses the earlier zero-duration cooperative
yield. These are concrete code defects/candidates, but the exact cause of the
373 s run remains unconfirmed until lifecycle timings and fresh tests are
captured.

The working-tree correction adds a cancellation event retained from before
worker start and shared with all six search algorithms and coverage execution.
Coverage cancellation during controller construction is applied immediately
after construction. Stop requests cancel either the active coverage controller
or the retained event. Closing is nonblocking: the close event is ignored while
the worker runs, and the window closes after Qt emits `QThread.finished`. Each
QThread is parented to MainWindow and retained until stopped; a completed
worker is eligible for `deleteLater()` only when a later run replaces it.
Worker start/exit/error and coverage-controller setup duration are logged with
thread context.

Fresh verification is **pending**. The current shell's `.venv` Python launcher
fails with `No Python at C:\Users\HP\AppData\Local\Programs\Python\Python312\python.exe`;
no post-instrumentation pytest run, thread-warning check, or new latency
measurements are claimed. The earlier 91/96 result has been superseded by the
newer user report of 96 passed / 2 failed. Keep the GUI responsiveness defect
open until both named failures are rerun, all five repetitions pass, and logs
show no active-thread warning.

### Required engineering status

**Root cause:** the 373 s failure's precise execution bottleneck is not proven
by the retained log. Source confirms a real lost-cancellation race before
`coverage_controller` publication and a blocking GUI close path. The unmeasured
1 ms worker delay is removed as a regression candidate; this attribution needs
the new setup timing and post-fix run to confirm.

**Lifecycle flow:** before: GUI `_start_run()` → `QThread.start()` → worker
calls `AppController.run()` → expensive coverage setup → controller published
→ simulation → custom result signal → worker return. Stop before publication
had no retained request; close waited synchronously. After: GUI creates and
owns worker → cancellation event exists before start → worker prepares the
controller and shares that event with planners → simulation exits at safe
boundaries → result/error signal → `QThread.finished` → deferred close. The
window retains its worker reference through actual thread exit.

**Code changes:** AppController and CoverageController share cancellation;
SearchOptions and each registered planner support cooperative cancellation;
RouteExecutor stops between movement actions. MainWindow retains early Stop,
does not block the GUI during close, and disposes a previous worker only after
it has stopped. SimulationWorker logs start/error/exit. MapCanvas frontier
cache remains intact and its paint callback runs only on the GUI paint path.

**Five named regression tests:** all five failed in the latest pre-fix run;
none has been rerun against this working tree. No before/after pass is claimed.
**Concurrency scenarios:** pre-start cancellation and planner cancellation
regression tests were added; natural completion, stop, close, sequential runs,
algorithm/mode switching, and absence of Qt warnings remain unverified after
the fix.

**Performance:** the earlier focused set recorded 64.81, 67.99, and 91.64 ms
passes and 164.97 and 107.56 ms failures. The subsequent 373 s suite timed out
before producing valid post-fix measurements. The `<100 ms` gate is unchanged;
five fresh independent measurements remain required.

**Validation:** latest user-supplied result is 96 passed / 2 failed with 87.87%
coverage (85% gate), before the current diagnostics. Current whole-repo Ruff
check and PowerShell syntax parse pass; test script exit code, fresh coverage,
Qt warning scan, and acceptance are pending because the Python 3.12 base
interpreter referenced by this workspace's venv is absent.

**Remaining risks:** coverage setup duration and the precise cause of the
end-to-end point-to-point timeout remain unmeasured; cancellation and cleanup
changes are not runtime-verified. Keep P9-WORKER-01 and P9-UI-01 open.

### Independent follow-up (2026-12-05)

Source inspection confirms `test_p6_department_coverage_responsiveness_through_terminal_stop`
now selects the simulation page (`window.nav.setCurrentRow(4)`) and requires
at least one measured map paint. This corrects the earlier invalid 0.00 ms
paint measurement setup. It does not establish that the candidate meets the
latency gate. The test and the full validation script were not executable in
this session: `scripts/run_all_checks.ps1` stopped at preflight with
`No usable Python 3.11/3.12 interpreter found`; `.venv` points to a missing
Python 3.12 base interpreter. No post-instrumentation timings are available.
Keep P9-UI-01 open; first restore the supported runtime, then run the full
suite and five independent visible-map repetitions. For any failure, correlate
the valid paint duration and GUI/process CPU samples with the timer gap before
choosing an optimization.

## Intermittent stall investigation (new evidence)

Evidence supplied by the user is retained as
`reports/qa/evidence/p6_intermittent_gil_stalls_2026-11-15.txt` (SHA-256
`F45F079E146B7696746BB5FC713620B4E583C54DB977ED6EC154AF001D712331`). It
reports 96 passed / 2 failed, coverage 87.87%, and five focused gaps of 68.65,
68.77, 388.16, 75.12, and 494.88 ms. The full-run timer gap was 419.21 ms while
polling/overlay maxima were 0.76/0.23 ms. This rules out those measured
callbacks as the direct 400+ ms blocker, but does not by itself prove GIL
contention or identify the code running during the outlier intervals.

Source inspection shows the coverage loop, all planners, target selection,
robot transitions, trace callbacks, and record serialization execute Python
bytecode in the worker thread. They therefore contend for the process GIL with
the GUI thread. NumPy calls may execute native code, but the surrounding
iteration/conversion work is Python. This establishes a plausible contention
path, not a measured root cause. Qt widget updates remain on the GUI thread;
the worker communicates completion through queued Qt signals and shared
thread-safe cancellation state.

One measurement was not exercising what its label implied: both responsiveness
tests left the simulation page hidden, so `max_map_paint_ms=0.00` did not
measure live map painting. The tests now select the simulation page before
measurement. Their timer samples also record GUI-thread CPU and process CPU
consumed during the largest gap. Worker diagnostics record native thread ID,
wall time, thread CPU, GIL switch interval, and persistence CPU/wall time.
Coverage diagnostics split setup CPU/wall time, target/problem preparation,
planner, route, snapshot work, and unattributed worker CPU. These measurements
are intended to distinguish worker CPU contention from GUI work and external
scheduling delays without adding sleeps or changing the latency threshold.

No architectural optimization is justified yet: the workspace Python launcher
still points to a missing base interpreter, so the focused tests and new
diagnostics have not run here. GIL contention is **not confirmed or rejected**;
actual worker/process CPU samples at a failing gap and five post-instrumentation
runs are required before selecting process isolation, chunking, or another
change. Latest supplied results remain 96/98 tests and 87.87% coverage, before
this instrumentation.
