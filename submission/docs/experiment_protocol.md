# Experiment protocol

This page defines how every published number was produced and how to reproduce
it. The metric formulas are frozen in `docs/metrics.md`; this document covers
the experiment design, fairness controls, timing rules and the exact commands.

## 1. Populations

Two mission modes exist and are **never mixed**:

- **Point-to-point**: one planner call from S to a chosen goal, then execution
  of the returned route.
- **Coverage**: the repeated target/plan/execute loop. It has its own
  denominator, stop reasons and resource profiles.

Within coverage, resource profiles are separate cases: a 10-unit battery run
and a 120-second lifetime run answer different questions and are not averaged.

## 2. Fixed configuration

| Setting | Value |
|---|---|
| Map | `data/maps/department_v1`, 127 × 120, cell 0.10 m, metadata version `1.0-draft` |
| Map SHA-256 (canonical grid) | recorded per run and in `data/experiments/final/final_manifest.json` |
| Start | `(118, 54)` |
| Point-to-point goal | `(119, 110)` — inner room R7b (`deepest_room`) |
| Seed | 17 |
| Neighbour order | Up, Right, Down, Left |
| Movement | Four-neighbour cardinal, one cell per step |
| Cost model | Unit transition cost |
| Heuristic | Manhattan × minimum step cost |
| Search budget | 20,000 expansions and 2.0 s per planner call |
| Robot | diameter 0.35 m, cleaning width 0.30 m, speed 0.25 m/s, 0.05 units/step, 0.02 units/cell, 0.001 units/s idle |
| Coverage policy | `nearest_uncleaned_manhattan_v1`; ties by row, then column |

Resource profiles:

| Case | Battery units | Lifetime (s) | Question |
|---|---:|---:|---|
| `p2p_deepest` | 100 | 1,800 | Route quality and planner cost to the deepest room |
| `coverage_battery_limited` | 10 | 1,800 | Partial coverage ended by battery |
| `coverage_lifetime_limited` | 1,000 | 120 | Partial coverage ended by operational lifetime |
| `coverage_high_resource` | 1,000 | 7,200 | Coverage ceiling when resources are not the limit |

## 3. Fairness controls

The same map hash, start, robot configuration, policy identity, neighbour
order, cost model, heuristic, budgets and seed are used for all algorithms
within a case. The run identity hashes this configuration, so records from
different configurations cannot be silently combined. The comparison renderer
raises `IncomparableRuns` when map, robot, policy, cost, heuristic, neighbour
order or mode differ; this is tested by
`tests/analytics/test_p8_analytics.py::test_comparability_checks_cost_heuristic_neighbor_and_robot`.

## 4. Timing protocol

- **Planner time** is the planner-reported duration. It excludes UI, rendering,
  event playback and robot movement. It is measured in-process with
  `perf_counter`.
- **Point-to-point** cases discard one warm-up call per case/algorithm and
  persist **five measured repetitions**. Reported values are median and
  inclusive-quartile IQR (`Q3 − Q1`).
- **Coverage** cases are deterministic single missions. The stored planner time
  is the controller's sum over all target calls; it is labelled as a single
  mission total and is **not** presented as a five-repetition median.
- **Simulated travel time** is the simulated clock, not wall-clock.
- Machine context (CPU, OS, Python) is stored with the dataset. Planner time is
  machine dependent; expansion counts are the portable comparison.

Wall-clock values in this repository were measured on Windows 11
(`Windows-11-10.0.26200-SP0`), Python 3.12.10, Intel64 Family 6 Model 186.
A different machine will produce different seconds, not different counters.

## 5. Metric definitions used in tables

| Column | Definition |
|---|---|
| `path_length_steps` | Cardinal transitions in the returned route (planned) |
| `executed_steps` | `MoveExecuted` events (what the robot actually did) |
| `path_cost` | Sum of configured transition costs on the returned route |
| `expanded` / `generated` | Frozen counter semantics (`docs/search_counters.md`) |
| `repeated_expansions` | Expansions after a state's first expansion in the same call |
| `peak_frontier` | Maximum pending entries; for coverage, maximum over calls |
| `search_time_s` | Planner time only |
| `simulated_travel_time_s` | Simulated clock between `RunStarted` and `RunStopped` |
| `achievable_coverage_percent` | Cleaned achievable cells ÷ achievable cells × 100 |
| `raw_coverage_percent` | Cleaned raw cleanable cells ÷ raw cleanable cells × 100 |
| `battery_consumed_units` | `initial − remaining` in abstract units |
| `lifetime_consumed_s` | Simulated seconds consumed |
| `stop_reason` | Engine terminal reason |

Percentages are always stored with numerator and denominator counts.

## 6. Reproduce every table

From a clean checkout with the README environment:

```powershell
.\.venv\Scripts\python.exe scripts\run_final_experiments.py
```

This deletes and rebuilds `data/experiments/final/`, then writes:

```text
data/experiments/final/    run_*.json, run_*.events.jsonl, runs.csv, final_manifest.json
reports/final/tables/      all_cases.csv, point_to_point.csv, coverage.csv
reports/final/charts/      p2p_expanded.png, p2p_planner_time.png, coverage_by_profile.png
reports/final/             comparison_p2p_deepest.pdf, run_coverage_*.pdf
```

Verify integrity:

```powershell
.\.venv\Scripts\python.exe scripts\verify_final_dataset.py
```

The verifier recomputes each file's SHA-256 against
`final_manifest.json`, reloads every run record (which re-checks the stable run
identity and the event sidecar digest/count), and fails if any table value
disagrees with its source record.

Because file names include a UTC timestamp, a rerun produces new names but the
same `run_id`s for identical configurations. Timestamps and measured wall-clock
time are metadata and are excluded from run identity.

## 7. Threats to validity

- **Single map, single start, single goal.** Results describe this department
  layout, not indoor navigation in general.
- **Wall-clock variance.** A 0.004 s median can move by tens of percent between
  machines; do not compare seconds across hardware without repeating the run.
- **Coverage ceiling.** The centre-based target policy cannot reach every
  disc-cleanable cell, so high-resource coverage stops at 96.07% (BFS/UCS) on
  this map. This is a policy property, not a planner ranking.
- **DFS resource use.** Long DFS routes can exhaust the battery mid-route; that
  is an observable outcome of the movement model, not a search failure.
- **IDDFS budget.** The 20,000-expansion budget is exhausted on the 93-deep
  point-to-point case; results for IDDFS are limited by that budget.
- **Simulated resources.** Battery and lifetime are model outputs.
