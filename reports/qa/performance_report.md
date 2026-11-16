# P9 performance report

## P6 GUI responsiveness

The latest uninstrumented run took 8.538 s, produced 177 UI updates at 20.73 Hz,
and recorded a maximum GUI timer gap of 189.67 ms; the requirement is below
100 ms. The terminal reason was correctly `battery_depleted`. This is a
failure, not a performance pass. Raw transcript and SHA-256 are listed in
`test_execution_report.md`.

The implementation now caches the frontier layer instead of repainting up to
2,000 frontier diamonds for every map redraw. New diagnostics measure poll,
overlay update, and foreground draw durations. No post-change numbers are
available yet. The full validation script repeats the P6 responsiveness test
five times in separate processes and records each log.

## Planner runtime and memory (NFR-04/NFR-11)

NOT RUN. Required matrix: department map v1 (`127 x 120`, 0.10 m/cell); BFS,
DFS, UCS, Greedy, A*, IDDFS; point-to-point and coverage; warm-up excluded; at
least five timed repeats; fixed seed; median and IQR; runtime plus peak memory;
CPU, OS, Python version; budgets referenced to NFR-04/NFR-11. No threshold is
invented without measured data. Profile only the slowest measured path after
this matrix exists.
