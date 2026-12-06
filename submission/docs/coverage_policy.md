# Coverage policy, denominator and why it is not pathfinding

Point-to-point search answers one question: is there a legal route between two
cells, and which route does this planner return? **Coverage asks a different
question**: how much of the reachable floor can this robot actually clean before
a resource limit stops it? One planner call cannot answer that. Coverage is a
separate controller that repeatedly selects an uncleaned target, plans to it,
executes the returned route action by action, and repeats until no target
remains or a limit is reached.

## 1. The loop

1. Build the **raw cleanable set**: every `FREE`/`DOOR` cell reachable from the
   start by four-neighbour moves on the uninflated occupancy grid.
2. Build the **legal robot-centre mask** by inflating obstacles by the robot
   radius (0.175 m → 2 cells at 0.10 m).
3. Identify **structurally uncoverable** cells: raw cleanable cells that no
   legal, start-reachable centre can place the cleaning disc over.
4. Select the nearest uncleaned, non-excluded cell by Manhattan distance, with
   `(row, column)` as the stable tie-break. The policy is identical for all six
   algorithms.
5. Plan to that target with the selected planner. Search budget: 20,000
   expansions or 2.0 s per call.
6. If no route exists, record the target as `unreachable_for_planner`, exclude
   it, and select again.
7. Execute the route one cardinal step at a time through `Robot.step`; mark the
   cleaning disc and charge energy per newly cleaned cell.
8. Stop on mission completion, battery depletion, lifetime expiry, no reachable
   target, user stop or error.

Search expansion itself never changes robot position, battery, lifetime or
cleaning state. The controller asserts this with a snapshot comparison before
every execution.

## 2. Denominator

Two percentages are always reported together with their counts:

```text
raw_coverage_percent        = 100 × cleaned raw cells / raw cleanable cells
achievable_coverage_percent = 100 × cleaned achievable cells / achievable cells
```

For the shipped department map:

| Quantity | Cells |
|---|---:|
| Raw cleanable (denominator of raw coverage) | 10,178 |
| Structurally uncoverable | 813 |
| Achievable cleanable (denominator of achievable coverage) | 9,365 |

Walls and `UNKNOWN` cells are excluded. A zero denominator is reported as 100%
by the controller's vacuous-completion convention, and the counts make that
visible.

The disc-based metric and the centre-based target policy are not the same set.
A cell can be cleanable by a disc centred on a nearby legal cell whose own
centre is not navigable. Such a cell counts as achievable, but it cannot be
selected as a target. This is why a high-resource mission tops out below 100%.

## 3. Observed ceiling on this map

With 1,000 battery units and 7,200 s lifetime, the controller stops at
`no_reachable_target`:

| Algorithm | Achievable coverage | Raw coverage | Steps | Terminal reason |
|---|---:|---:|---:|---|
| BFS | 96.07% | 88.40% | 4,592 | `no_reachable_target` |
| UCS | 96.07% | 88.40% | 4,592 | `no_reachable_target` |
| Greedy | 96.56% | 88.85% | 4,646 | `no_reachable_target` |
| A* | 96.18% | 88.49% | 4,592 | `no_reachable_target` |
| IDDFS | 91.04% | 83.77% | 4,030 | `no_reachable_target` |
| DFS | 63.75% | 58.66% | 17,612 | `battery_depleted` |

Remaining raw cells were 1,181 for BFS/UCS: 813 structurally uncoverable plus
368 achievable cells that have no selectable robot-centre target. The run is
therefore **partial coverage**, and the report says so. Full completion is
demonstrated on synthetic maps where every achievable cell has a legal target
centre (`tests/coverage/test_p5_gate.py::test_ts08_ts09_full_and_constrained_coverage_for_each_algorithm`).

This is a policy limitation, not a search failure. A future improvement would
allow the target policy to select "clean from an adjacent centre" targets, or
to treat a cleaned-disc cell as satisfied when its cleaning cell is selected.
No such change is claimed in v1.0.

## 4. Why coverage is not pathfinding

- A shortest route is not a cleaning plan. Repeating point-to-point plans
  paints the floor only because the controller chooses new targets; the
  planner contributes route quality and search cost, not coverage.
- Coverage has its own denominator, its own stop reasons and its own fairness
  controls. Ten visits to the same route clean nothing new.
- A planner can be excellent at routing and poor at coverage, and vice versa:
  in the final dataset Greedy reaches the highest achievable percentage while
  BFS and UCS are faster per call but cover slightly less.
- Coverage percentages must never be placed in the same table or chart as
  point-to-point metrics (`docs/metrics.md` §5). The comparison renderer
  rejects mixed populations.

## 5. Fairness controls

Identical across algorithms: map hash, start, robot configuration, target
policy identity, neighbour order, movement model, unit cost model, Manhattan
heuristic, search budgets, seed and snapshot cadence. Only the planner function
changes. The policy ID and configuration participate in the run identity, so a
policy change cannot masquerade as an algorithm difference.

## 6. Honest reporting rules

- Always report numerator and denominator with a percentage.
- Report raw and achievable percentages separately; do not silently substitute one.
- Report the terminal reason. `battery_depleted` at 2.95% is a resource result,
  not a coverage failure of the planner.
- Do not describe partial department-map coverage as "full cleaning".
- Simulated battery/lifetime values are model outputs, not appliance measurements.
