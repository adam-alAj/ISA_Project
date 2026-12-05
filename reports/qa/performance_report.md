# P9 performance report

## Current execution status (2026-12-05)

The current checkout has not been validated in this environment. Running
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File
scripts/run_all_checks.ps1` stopped before pytest because no Python 3.11/3.12
interpreter was available. The repository virtual environment references a
missing Python 3.12 base interpreter. Do not treat any historical test result
below as a current after-change measurement.

## P6 GUI responsiveness

The latest uninstrumented run took 8.538 s, produced 177 UI updates at 20.73 Hz,
and recorded a maximum GUI timer gap of 189.67 ms; the requirement is below
100 ms. The terminal reason was correctly `battery_depleted`. This is a
failure, not a performance pass. Raw transcript and SHA-256 are listed in
`test_execution_report.md`.

The implementation now caches the frontier layer instead of repainting up to
2,000 frontier diamonds for every map redraw. The responsiveness test now
selects the visible simulation page and asserts that a map paint was measured.
New diagnostics measure poll, overlay update, map paint, and GUI/process CPU
around the largest timer gap. No post-change numbers are available yet. The
full validation script repeats the P6 responsiveness test five times in
separate processes and records each log. P9-UI-01 remains open until all five
runs satisfy the original `<100 ms` maximum GUI timer gap and the full suite
passes.

## Planner runtime and memory (NFR-04/NFR-11)

NOT RUN. Required matrix: department map v1 (`127 x 120`, 0.10 m/cell); BFS,
DFS, UCS, Greedy, A*, IDDFS; point-to-point and coverage; warm-up excluded; at
least five timed repeats; fixed seed; median and IQR; runtime plus peak memory;
CPU, OS, Python version; budgets referenced to NFR-04/NFR-11. No threshold is
invented without measured data. Profile only the slowest measured path after
this matrix exists.
