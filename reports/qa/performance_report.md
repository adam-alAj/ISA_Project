# P9 performance report

## Current execution status (2026-12-06)

Verified on Python 3.12.10, Windows 11. Full matrix, five GUI responsiveness
runs and the dataset are present. See `p9_gate_verification_2026-12-06.md`.

## P6 GUI responsiveness

**PASS.** Five repetitions of `test_p6_department_coverage_responsiveness_through_terminal_stop`,
maximum GUI timer gap 29.93 ms against the 100 ms limit, in every run.
Raw log: `reports/qa/evidence/p9_responsiveness_2026-12-06.txt`.

## Planner runtime and memory (NFR-04/NFR-11)

**PASS.** `reports/qa/performance_matrix.csv` / `.json`: six algorithms × two
modes, five timed repeats each, warm-up excluded, median and IQR, peak traced
memory, machine details. Slowest planner path is IDDFS point-to-point at
0.4113 s median; every coverage path is below 0.53 s. No performance threshold
is claimed; the values are recorded for comparison only.
