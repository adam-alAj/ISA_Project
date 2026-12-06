# Presentation outline and slide content

Target: 12–15 slides, 10 minutes plus Q&A. The argument is **trade-offs, not a
single winner**. Every number has a source in `data/experiments/final/` or a
named test.

## Slide 1 — Title

Smart Vacuum Cleaner — Intelligent Search, Navigation & Coverage Simulation.
Course: Intelligence Systems. Demo data: department floor plan. One line:
"Six planners, one shared map, separate coverage control, measured trade-offs."

## Slide 2 — Problem

- A paper floor plan is not searchable. Geometry must become a grid.
- Cleaning a floor is not the same as finding one route.
- Battery and operating lifetime are independent limits; either can stop a run.
- Goal: compare classical search algorithms under identical conditions and
  explain their behaviour honestly.

Visual: the hand-drawn plan beside the 127 × 120 grid.

## Slide 3 — Objectives and scope

In scope: occupancy grid, 0.10 m cells, four-neighbour movement, six planners,
separate coverage controller, 2D visualisation, metrics, CSV/PDF reports,
reproducible runs.

Out of scope: automatic floor-plan recognition, physical robot, return-to-dock,
dynamic obstacles, diagonal movement, 3D (removed under ADR-0022).

## Slide 4 — Architecture

![Layered architecture](img/architecture.png)

- UI-free domain core; Qt only in the shell and canvas.
- Search, robot, coverage and simulation share frozen contracts.
- Reporting re-renders stored records; it never reruns a planner.

Talking point: the arrow directions are one-way, which is what makes the engine
testable without a display.

## Slide 5 — Map: human-assisted, calibrated, provisional

| Item | Value |
|---|---|
| Grid | 127 × 120, 0.10 m per cell (12.7 m × 12.0 m) |
| Raw cleanable cells | 10,178 |
| Structurally uncoverable | 813 |
| Achievable cells | 9,365 |
| Inflation | 2 cells (0.35 m robot) |
| Calibration | PPM 108, one reference segment |

Say: "The digitization is human-assisted. The source photo is missing, the map
is a draft, and one reference point gives no independent residual. This is the
main threat to external validity."

## Slide 6 — Robot and resource model

Equations:

```text
distance = steps × cell_m
move_time = distance / speed
energy = steps × move_energy + new_cells × clean_energy + idle_s × idle_rate
battery = max(0, initial − energy)
lifetime_remaining = max(0, initial_seconds − elapsed)
```

Defaults: 0.35 m diameter, 0.30 m cleaning width, 0.25 m/s, 100 units,
1,800 s, 0.05 units/step, 0.02 units/cell.

Say: "Actions are atomic and preflighted. If a step is unaffordable, the robot
stays at the last legal cell. There is no charging or docking."

## Slide 7 — Six planners, one contract

| Algorithm | Frontier | Optimal on unit costs | Memory |
|---|---|---|---|
| BFS | FIFO queue | Yes (steps) | High (all discovered) |
| DFS | LIFO stack | No | Low |
| UCS | Heap on g | Yes (cost) | High |
| Greedy | Heap on h | No | Medium |
| A* | Heap on f, h, insertion | Yes with admissible h | Medium |
| IDDFS | Repeated depth-limited DFS | Yes (steps) | Low frontier, high time |

Say: "Same neighbour order Up, Right, Down, Left; same tie-breaks. Determinism
is tested three times per algorithm."

## Slide 8 — IDDFS: the tractable variant

- Textbook IDDFS repeats exponentially; the course name "IDFS" means IDDFS.
- Added best-depth dominance and per-iteration expanded-depth pruning.
- Still repeats across 94 depth limits on a 93-step route.
- Result: 20,000 expansions, 19,353 repeats, budget exhausted at depth 93.

Say: "This is the honest cost of iterative deepening on a real grid."

## Slide 9 — Point-to-point results (S → R7b)

Table from `reports/final/tables/point_to_point.csv`, median of five runs:

| | BFS | DFS | UCS | Greedy | A* | IDDFS |
|---|---:|---:|---:|---:|---:|---:|
| Steps | 93 | 1,179 | 93 | 93 | 93 | — |
| Expanded | 5,171 | 1,409 | 5,171 | 219 | 633 | 20,000 |
| Planner median (s) | 0.093 | 0.025 | 0.095 | 0.004 | 0.013 | 0.446 |
| Stop reason | complete | battery | complete | complete | complete | budget |

Say: "Four planners find the same 93-step route. Greedy explores least but has
no guarantee. DFS finds a route 12.7× longer and runs out of battery. IDDFS
does not finish inside the budget."

## Slide 10 — Coverage is a second problem

Flow: select nearest uncleaned → plan → execute → mark disc → repeat.

- Denominator: 10,178 raw, 9,365 achievable.
- Target policy identical for all algorithms.
- 813 cells cannot be cleaned from any legal robot centre.

Say: "The planner supplies each leg; the controller supplies coverage."

## Slide 11 — Coverage results and the ceiling

| Profile | BFS | DFS | Greedy | A* | IDDFS |
|---|---:|---:|---:|---:|---:|
| 10 units (battery) | 2.95% | 2.95% | 2.95% | 2.95% | 2.95% |
| 120 s (lifetime) | 8.46% | 8.99% | 8.46% | 8.46% | 8.46% |
| 1000 units / 7200 s | 96.07% | 63.75% | 96.56% | 96.18% | 91.04% |

Say: "Unlimited resources do not give 100%: the policy needs a robot-centre
target, and some disc-cleanable cells have none. DFS's long routes drain even
1,000 units."

## Slide 12 — What the comparison does and does not show

Shows: route quality differences, expansion counts, budget effects, resource
trade-offs, the cost of DFS and IDDFS.

Does not show: a universal winner, performance on other buildings, real battery
life, 3D behaviour, automatic map recognition.

Say: "One map, one start, one goal, one machine. Seconds are machine-dependent;
expansions are the portable number."

## Slide 13 — Quality evidence

- 105 automated tests; targeted core coverage 88% (gate 85%).
- Responsiveness: five repetitions, max GUI timer gap ≤ 42.8 ms (limit 100 ms).
- Offline core workflow, schema-validated records, deterministic replay.
- Known blockers: AC-06 unmet (3D descoped, pending instructor); map not
  formally approved; human usability and clean-install records outstanding.

Say: "The automated gates pass. The human and requirements gates are explicitly
open, and the release notes say so."

## Slide 14 — Limitations and future work

Limitations: draft map and single calibration; coverage policy ceiling;
IDDFS budget; monotone 0.10 m grid; no dynamic obstacles or docking; simulated
resources.

Future work: disc-aware target policy; multi-goal coverage benchmarks; a second
map; map approval and photo archive; restore or formally reclassify AC-06;
usability study.

## Slide 15 — Conclusion

- Six planners on one frozen environment and one shared scenario.
- Coverage separated from pathfinding, with an explicit denominator.
- Deterministic records make every figure reproducible.
- The result is a set of trade-offs, not a champion.

Close with the reproduction command:

```powershell
.\.venv\Scripts\python.exe scripts\run_final_experiments.py
.\.venv\Scripts\python.exe scripts\verify_final_dataset.py
```

## Optional .pptx

No `.pptx` is generated by default. To build one, use these slide headings and
the tables above; the PDF technical report and `reports/final/charts/` supply the
figures. Generating a deck is a presentation-format decision for the team, not
a code deliverable.
