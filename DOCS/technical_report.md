# Smart Vacuum Cleaner: Search, Navigation and Coverage Simulation

**Technical report — version 1.0**
Course: Intelligence Systems
Date: 6 December 2026
Scope: offline Python desktop simulation, 2D visualisation, demo department map

## Abstract

This report documents a simulation that compares six classical search
algorithms — breadth-first search (BFS), depth-first search (DFS),
uniform-cost search (UCS), greedy best-first search, A* and iterative
deepening depth-first search (IDDFS) — on a digitised university department
floor plan, and separates point-to-point route planning from area-coverage
control. A vacuum robot with independent battery and operational-lifetime
budgets executes the routes the planners return; a coverage controller
repeatedly selects the nearest uncleaned cell, invokes the selected planner and
executes each leg. The system is deterministic, stores schema-validated run
records, and renders CSV and PDF reports from those records.

On the demonstration scenario, four planners return the same 93-step route to
the deepest room, but their search effort differs by more than an order of
magnitude (219 expansions for greedy, 633 for A*, 5,171 for BFS and UCS). DFS
returns a route 12.7 times longer and exhausts the battery mid-route; IDDFS
exhausts its 20,000-expansion budget at depth 93. With effectively unlimited
resources, coverage stops at 96.07–96.56% achievable for the complete planners,
not at 100%, because the disc-based coverage metric and the centre-based target
policy do not cover the same set of cells. The report treats these outcomes as
trade-offs and limitations rather than declaring a winning algorithm.

## 1. Problem and objectives

A paper floor plan is not directly searchable. Geometry must be interpreted,
calibrated and discretised before a planner can consume it. A second, easily
conflated problem is cleaning: finding one route from A to B is not the same as
cleaning a floor, because coverage requires a sequence of targets, a cleaning
model and resource accounting.

The project objectives were to:

1. convert a hand-drawn department plan into a validated occupancy grid;
2. model a robot with independent battery and operating-lifetime limits;
3. implement the six required planners behind one interface;
4. visualise exploration, route and cleaning in 2D;
5. define metrics once and produce reproducible comparison reports;
6. demonstrate the behaviour and trade-offs honestly.

## 2. Requirements and scope

The requirements authority is the SRS v1.0 and the Roadmap v1.0. The delivered
system implements the MUST requirements except **AC-06**, which requires a 3D
view. The integrated 3D feature was removed under ADR-0022 after failing visual
acceptance; AC-06 remains an unmet MUST pending instructor acknowledgement and
is not claimed as passed. FR-02 (PDF page import) is a SHOULD and is not
implemented. FR-21 (3D visualisation, SHOULD) is removed with AC-06. All other
MUST requirements are linked to passing tests in
`docs/traceability_matrix.csv`.

Scope boundaries: no automatic floor-plan recognition, no physical robot, no
return-to-dock, no dynamic obstacles, no diagonal movement, no multi-robot
coordination, no 3D view. The map is demo data.

## 3. Method

### 3.1 Map and environment

The plan is digitised with human assistance: the author reads the drawing,
resolves ambiguous dimensions with the owner, writes geometry into a
declarative specification, and rasterises it. The result is a 127 × 120 grid at
0.10 m per cell (12.7 m × 12.0 m). Cells are `FREE`, `OCCUPIED`, `UNKNOWN` or
`DOOR`; cleaning is a separate boolean layer. The robot footprint is a 0.35 m
diameter disc inflated by two cells. Of 10,178 raw cleanable cells reachable
from the start, 813 cannot be cleaned from any legal robot centre, leaving 9,365
achievable cells. Calibration uses one reference segment at 108 px/m; no
independent residual exists, which is a documented limitation.

### 3.2 Robot and resources

Movement is four-neighbour cardinal with fixed order Up, Right, Down, Left. A
step costs `distance / speed` simulated seconds and
`move_energy_units_per_step` energy; cleaning a newly cleaned cell costs
`clean_energy_units_per_cell`. With defaults: 0.35 m diameter, 0.30 m cleaning
width, 0.25 m/s, 100 units, 1,800 s, 0.05 units/step, 0.02 units/cell.

For one action:

```text
move_time = cell_m / speed
energy    = move_energy + new_cells × clean_energy + idle_s × idle_rate
battery   = max(0, initial − energy)
lifetime  = max(0, initial_seconds − elapsed)
```

Actions are atomic and preflighted. If a step would exceed either budget it is
rejected without changing position, battery, cleaning marks or clock. Battery
and lifetime are independent; the first exhausted limit ends the run and the
reason is recorded. These are simulation assumptions, not appliance
measurements.

### 3.3 Search contract

All planners share a `SearchProblem` (start, goal, neighbours, transition cost,
heuristic, valid-node predicate) and return a `SearchResult` (path, found,
expanded, generated, repeated expansions, peak frontier, path cost, planner
time, termination reason). Counters are frozen: a goal is tested before
expansion; duplicates are counted as generated; IDDFS repeats across depth
iterations are counted as repeated expansions. Tie-breaking is deterministic:
FIFO insertion order for BFS/DFS/IDDFS, `g` then insertion for UCS, `h` then
insertion for greedy, and `f`, then lower `h`, then insertion for A*. Search
budgets are 20,000 expansions and 2.0 s per call.

### 3.4 Coverage

Coverage is a separate controller. It builds the raw cleanable set and the
achievable set, then repeatedly selects the nearest uncleaned cell by Manhattan
distance (ties by row, then column), plans to it, executes the route one step at
a time, and marks the cleaning disc. Failed targets are recorded as
`unreachable_for_planner` and excluded. The target policy is identical for all
six algorithms. Search expansion never changes robot state; the controller
asserts this before every execution.

Two percentages are always reported: raw coverage over 10,178 cells, and
achievable coverage over 9,365 cells.

### 3.5 Metrics and reproduction

Metrics are defined once in `docs/metrics.md`. Planner time excludes UI and
robot movement; simulated travel time is the simulated clock. Run identity is a
SHA-256 over the map hash, full experiment configuration, algorithm, policy and
seed, so identical experiments share an identity while timestamps do not change
it. Point-to-point cases discard one warm-up and persist five measured runs;
coverage cases persist one deterministic mission record. The complete event
stream is stored as a digest-verified JSONL sidecar.

## 4. System design

![Layered architecture](img/architecture.png)

The domain core (`environment`, `robot`, `algorithms`, `coverage`,
`simulation`) imports neither Qt nor Matplotlib. The Qt shell and `MapCanvas`
consume frozen events and snapshots; `analytics` and `reporting` consume stored
records. This separation makes the engine testable headlessly and prevents the
UI from re-implementing movement or metrics.

| Package | Responsibility | Explicit non-responsibility |
|---|---|---|
| `map_processing` | Spec/image loading, calibration, rasterisation, map bundle I/O, preview | Robot legality, mission execution |
| `environment` | Immutable occupancy grid, neighbour order, inflation, connectivity, validation, cleaning layer | UI state, metrics |
| `robot` | State, footprint, atomic move/clean, battery/lifetime budgets, stop reasons | Planning, rendering |
| `algorithms` | Six planners, counters, deterministic tie-breaks, optional trace | Moving the robot, consuming resources |
| `coverage` | Cleanable/achievable accounting, target policy, repeated plan/execute loop | Claiming coverage from one search |
| `simulation` | Versioned event stream, sink, snapshots, executor, replay | Re-implementing movement in the UI |
| `visualization/two_d` | Occupancy and overlay rendering | Metrics or movement rules |
| `app` | Seven-screen shell, orchestration, worker, configuration | Domain rules |
| `analytics` | Metric extraction, comparison guards, run identity, schema validation | Rendering PDFs |
| `reporting` | PDF/CSV rendering from stored records | Rerunning planners or simulations |

Event types and required payload keys form the UI/engine contract:

| Event | Payload |
|---|---|
| `RunStarted` | `run_id`, `algorithm` |
| `TargetSelected` | `target` |
| `SearchStarted` | `target` |
| `SearchFinished` | `found`, counters, `path_length_steps`, `path_cost`, `planner_execution_time_s`, `termination_reason`, sampled `explored` |
| `TargetUnreachable` | `target`, `reason` |
| `MoveExecuted` | `position` |
| `CellsCleaned` | `cells` |
| `ResourceUpdated` | `battery`, `lifetime` |
| `RunStopped` | `reason` |

Each event carries a monotonic `seq`, simulated time `t_sim` and
`schema_version = 1`. The in-memory ring is bounded at 10,000 events; the
JSONL sink holds the complete stream and is the replay source.

The UI runs six planner/simulation workflows on a worker thread, polls events at
10 Hz, and caches map tiles and frontier overlays. In five repetitions of a
terminal-state coverage run, the largest GUI timer gap was 29.93 ms against a
100 ms limit.

## 5. Algorithms

| Algorithm | Strategy | Complete | Optimal on unit costs | Dominant cost |
|---|---|---|---|---|
| BFS | FIFO frontier | Yes | Yes (steps) | Frontier memory |
| DFS | LIFO stack | Yes | No | Long routes |
| UCS | Heap on `g` | Yes | Yes (cost) | Frontier memory |
| Greedy | Heap on `h` | Yes | No | Suboptimal routes |
| A* | Heap on `f = g + h` | Yes | Yes with admissible `h` | Heuristic quality |
| IDDFS | Repeated depth-limited DFS | Yes | Yes (steps) | Time, repeated work |

IDDFS uses best-depth dominance: a state reached at a smaller depth wins, and a
state is not re-expanded at the same or greater depth within an iteration. This
preserves completeness and shortest-step optimality on finite graphs while
removing most path-cycle duplication. It does not remove the cost of repeated
depth limits.

## 6. Experiments

Configuration: department map v1 (SHA-256 recorded in
`data/experiments/final/final_manifest.json`), start `(118,54)`, goal
`(119,110)` in room R7b, seed 17, unit transition costs, Manhattan heuristic,
20,000-expansion / 2.0 s budgets. Four cases:

- point-to-point to R7b with 100 battery units and 1,800 s (five runs each);
- coverage with 10 units (battery-limited);
- coverage with 1,000 units and 120 s (lifetime-limited);
- coverage with 1,000 units and 7,200 s (resource-unconstrained).

Machine: Windows 11, Python 3.12.10, Intel64 Family 6 Model 186. Wall-clock
values are machine dependent; expansion counts are portable.

Fairness controls held constant for every row in a case: map SHA-256, start,
robot configuration, target-policy identity and configuration, neighbour order,
movement model, unit transition costs, Manhattan heuristic, expansion/time
budgets, seed and snapshot cadence. The comparison layer rejects records whose
map, robot, policy, cost model, heuristic, neighbour order or mode differ, so a
misconfigured table cannot be published silently.

Statistical treatment is deliberately simple and declared: point-to-point rows
report the median of five measured planner durations and the inclusive-quartile
IQR (`Q3 − Q1`) after one discarded warm-up; coverage rows report one
deterministic mission total. Coverage percentages always appear with their
numerator and denominator. No significance test is claimed, because five
samples on one machine do not support inference about other hardware.

## 7. Results

### 7.1 Point-to-point to the deepest room

![Expanded states](charts/p2p_expanded.png)

| Algorithm | Planned steps | Executed | Expanded | Generated | Repeated | Peak frontier | Median planner time | Terminal reason |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| BFS | 93 | 93 | 5,171 | 20,309 | 0 | 87 | 0.093 s | `mission_complete` |
| DFS | 1,179 | 1,038 | 1,409 | 5,194 | 0 | 1,170 | 0.025 s | `battery_depleted` |
| UCS | 93 | 93 | 5,171 | 20,309 | 0 | 87 | 0.095 s | `mission_complete` |
| Greedy | 93 | 93 | 219 | 836 | 0 | 132 | 0.004 s | `mission_complete` |
| A* | 93 | 93 | 633 | 2,473 | 0 | 148 | 0.013 s | `mission_complete` |
| IDDFS | — | 0 | 20,000 | 90,612 | 19,353 | 50 | 0.446 s | `node_budget_exceeded` |

![Planner time](charts/p2p_planner_time.png)

Four planners find the same footprint-safe route. Greedy expands 23.6 times
fewer states than BFS, but has no optimality guarantee. A* expands 8.2 times
fewer than BFS while preserving optimality under an admissible heuristic. DFS
trades route quality for low frontier memory: its route is 12.7 times longer,
and 100 battery units run out at step 1,038. IDDFS does not finish inside the
budget, which is reported explicitly rather than as "no path".

### 7.2 Coverage

![Coverage by profile](charts/coverage_by_profile.png)

| Profile | BFS | DFS | UCS | Greedy | A* | IDDFS |
|---|---:|---:|---:|---:|---:|---:|
| 10 units — battery-limited | 2.95% | 2.95% | 2.95% | 2.95% | 2.95% | 2.95% |
| 1,000 units, 120 s — lifetime-limited | 8.46% | 8.99% | 8.46% | 8.46% | 8.46% | 8.46% |
| 1,000 units, 7,200 s | 96.07% | 63.75%* | 96.07% | 96.56% | 96.18% | 91.04% |

\* DFS ended `battery_depleted` after 17,612 steps; its long routes consume even
1,000 units.

All other high-resource runs ended `no_reachable_target`, not
`mission_complete`. For BFS and UCS, 4,592 steps cleaned 96.07% of achievable
cells and 88.40% of raw cells; 1,181 raw cells remained: 813 structurally
uncoverable and 368 achievable cells with no selectable robot-centre target.
The 10-unit and 120 s runs demonstrate the independent resource limits: the
same policy and planner stop at 2.95% and 8.46% respectively, with different
terminal reasons.

### 7.3 Where the planners differ in coverage

Coverage amplifies route-length differences. DFS's 17,612 steps and Greedy's
4,646 steps take different routes between similar target sequences. IDDFS's
2,416 planner calls expanded 7,985,627 states, 7.79 million of them repeats, for
a 284 s planner total. BFS and UCS produced identical counters and routes, as
expected on unit costs.

## 8. Discussion

**No single winner.** BFS/UCS are simple and optimal on unit costs but expand
the most states. A* matches their route with 8.2 times fewer expansions, given
the same heuristic. Greedy is cheapest here but can be trapped. DFS and IDDFS
are instructive rather than practical for this task: DFS demonstrates the
consequence of neighbour-order-driven long routes, and IDDFS demonstrates the
memory-for-time trade-off at depth 93.

**Coverage is not pathfinding.** The planner supplies each leg; the controller
supplies coverage. The coverage ceiling is a property of the target policy, not
of the planners: the metric counts disc-cleanable cells, while targets must be
legal robot centres. Reporting 96% as "full cleaning" would be false.

**Resources change the answer.** The same algorithm can stop at 2.95%, 8.46%,
96% or 63.75% depending on which budget binds. Any single coverage number
without its resource profile and terminal reason is uninterpretable.

**Determinism and traceability.** Stable run identities, schema validation and
digest-checked event sidecars make every figure reproducible from stored data.

## 9. Validation

- 105 automated tests pass; 87.89% statement coverage on the targeted core set
  against an 85% gate.
- Determinism: three repetitions per algorithm; 100 seeded scenarios; 10,000
  seeded move attempts preserve invariants.
- Contract: event replay equivalence, run-record identity and sidecar digest,
  comparison incompatibility guards, offline operation.
- Responsiveness: 5/5 runs below 100 ms maximum GUI timer gap (max 29.93 ms).
- Dataset: `scripts/verify_final_dataset.py` passes for 48 records, 97 files and
  24 table rows.

A defect found during this phase — run records computing metrics from the
bounded event ring — was fixed and regression-tested before the final dataset
was generated.

### 7.4 Sanity checks on the results

The following consistency relations were verified against the stored records,
which is a stronger check than visual inspection:

- `path_length_steps = executed_steps` for every completed point-to-point run.
- `path_length_m = path_length_steps × 0.10`; for the 93-step route, 9.3 m.
- `simulated_travel_time_s = executed_steps × 0.4` when no idle time occurs;
  93 steps give 37.2 s.
- `battery_consumed_units = 0.05 × steps + 0.02 × newly cleaned cells`; the
  93-step BFS run consumed 10.35 units, implying 285 newly cleaned cells.
- BFS and UCS have identical counters on unit costs, as the cost model predicts.
- `achievable_denominator_cells = 9,365` and `coverage_denominator_cells =
  10,178` in every coverage record.
- Every `RunStopped` reason is one of the documented enum values.

These relations are enforced by the metric tests and re-checked when the final
dataset is verified.

## 10. Limitations

1. **Draft map.** The original photo is absent, the map is not formally
   approved, and calibration rests on one reference segment. Dimensions are
   estimates from the drawing.
2. **Coverage ceiling.** The centre-based target policy cannot reach every
   disc-cleanable cell; ~4% of achievable cells remain on this map.
3. **Single scenario.** One map, start and goal cannot establish general
   algorithm performance.
4. **IDDFS budget.** The 93-deep route exceeds the expansion budget; IDDFS
   results are budget-limited.
5. **Simulated resources.** Battery and lifetime are model outputs, not
   appliance measurements.
6. **Scope noncompliance.** AC-06 (3D) is an unmet MUST; FR-02 (PDF import) is
   not implemented.
7. **Human evidence missing.** The usability session and clean install on the
   presentation machine are not recorded.

## 11. Future work

- Replace the centre-target policy with a disc-aware target selection so that
  achievable coverage can approach 100%, and re-run the protocol.
- Validate on a second map and multiple goals, including weighted transition
  costs, to test the cost/heuristic contract beyond unit costs.
- Add a second calibration reference and archive the original drawing.
- Obtain the instructor's AC-06 disposition; either restore 3D or record an
  approved scope change.
- Run the usability session and record a clean install on the presentation
  machine.

## 12. Reproduction appendix

A reader with the source archive can reproduce every figure:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
python scripts\run_final_experiments.py
python scripts\verify_final_dataset.py
python scripts\markdown_to_pdf.py
```

Expected: 105 passing tests, 48 run records, 97 dataset files, 24 table rows,
and a passing integrity verification. The dataset includes a manifest with the
SHA-256 of every file, the canonical map hash, machine context and the full
per-row table. The report PDF is generated from this Markdown, not edited by
hand.

Data dictionary for the published tables:

| Column | Unit / meaning |
|---|---|
| `case`, `mode`, `algorithm` | Experiment population and planner |
| `found` | Route returned by the planner (point-to-point) |
| `path_length_steps` | Planned cardinal transitions |
| `path_cost` | Sum of configured transition costs |
| `expanded`, `generated`, `repeated_expansions` | Frozen search counters |
| `peak_frontier` | Maximum pending frontier entries |
| `search_time_s` | Planner time only |
| `planner_median_s`, `planner_iqr_s` | Median and IQR of five measured runs (point-to-point) |
| `simulated_travel_time_s` | Simulated mission clock |
| `stop_reason` | Terminal enum value |
| `achievable_coverage_percent` | Cleaned achievable cells / achievable cells |
| `raw_coverage_percent` | Cleaned raw cells / raw cleanable cells |
| `coverage_denominator_cells` | Raw cleanable count (10,178) |
| `coverage_numerator_cells` | Cleaned raw cells |
| `unreachable_cell_count` | Targets with no planner route |
| `structurally_uncoverable_cell_count` | Cells no legal centre can clean (813) |
| `battery_consumed_units` | Initial minus remaining abstract units |
| `lifetime_consumed_s` | Simulated seconds consumed |
| `steps` | Executed cardinal steps |

Known reproduction caveats: file names include a UTC timestamp and therefore
differ on each run, while `run_id` stays stable for identical configurations;
wall-clock columns differ across machines; the map bundle must match the
recorded map hash.

## 13. References

The references below are limited to sources used for the requirements baseline,
the implementation or the report format.

1. S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*.
   https://aima.cs.berkeley.edu/
2. Smart Vacuum Intelligent Search SRS, version 1.0 (project DOCX, requirements authority).
3. Smart Vacuum Project Roadmap, version 1.0 (project DOCX).
4. Python 3.12 documentation. https://docs.python.org/3/
5. Qt for Python (PySide6) documentation. https://doc.qt.io/qtforpython-6/
6. NumPy documentation. https://numpy.org/doc/
7. Matplotlib documentation. https://matplotlib.org/stable/
8. ReportLab documentation. https://docs.reportlab.com/
9. pytest documentation. https://docs.pytest.org/
10. ISO/IEC/IEEE 29148, *Systems and software engineering — Life cycle
    processes — Requirements engineering* (requirements structure reference).

Only sources actually used for the implementation or the requirements baseline
are listed.
