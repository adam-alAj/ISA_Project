# Search algorithms: implementation and observed behaviour

All six planners implement one interface: `plan(SearchProblem, SearchOptions) ->
SearchResult`. The contract is frozen (ADR-0015, `docs/search_counters.md`).
Successors are always generated in **Up, Right, Down, Left** order, and every
priority structure has a documented deterministic tie-break, so identical
inputs give identical routes and counters (wall-clock time excluded).

The algorithms are **point-to-point route planners**. They do not move the
robot, consume battery or clean. Coverage calls a planner repeatedly; no
planner alone guarantees floor coverage.

## 1. Common contract

| Field | Meaning |
|---|---|
| `path` | Cell sequence from start to goal, or empty |
| `found` | Whether a route was returned |
| `expanded` | States popped whose successors were generated (goal tested before expansion) |
| `generated` | Successor states produced, including duplicates and later-rejected ones |
| `repeated_expansions` | Expansions after the first expansion of the same state in one call |
| `peak_frontier` | Maximum pending frontier entries, including stale heap entries |
| `path_cost` | Sum of configured transition costs on the returned route |
| `execution_time_s` | Planner-reported duration; excludes UI, rendering and robot movement |
| `termination_reason` | `goal_found`, `no_path`, `node_budget_exceeded`, `time_budget_exceeded`, `depth_limit_exceeded`, `cancelled` |

Search budgets in the app are 20,000 expansions and 2.0 s per planner call.
Start equals goal returns `[start]` with zero counters and `goal_found`.
Invalid endpoints return zero counters. These rules are covered by
`tests/algorithms/test_search.py`.

## 2. Per-algorithm implementation

| Algorithm | Frontier and duplicate policy | Tie-breaking | Complete | Optimal (unit costs) | Time / space |
|---|---|---|---|---|---|
| **BFS** | FIFO `deque`; a state is discovered once when generated | Insertion order | Yes on finite graphs | Yes: minimum steps | O(V+E) time, O(V) space on the grid |
| **DFS** | Explicit LIFO stack; successors pushed in reverse so expansion is U,R,D,L; visited set | Insertion order | Yes on finite graphs | **No** | O(V+E) time, O(V) space; route length is order-sensitive |
| **UCS** | Min-heap on `g`; stale entries discarded when popped with a worse `g`; strict improvements reinsert | `(g, insertion_counter)` | Yes for non-negative costs | Yes: minimum cost | O((V+E) log V) typical |
| **Greedy** | Min-heap on `h`; visited marked at generation | `(h, insertion_counter)` | Yes on finite graphs | **No** | O((V+E) log V) typical; can be lured by a heuristic trap |
| **A\*** | Min-heap on `(f, h, insertion)`; strict-g reopen keeps optimality when a better `g` is found | `f`, then lower `h`, then insertion | Yes with non-negative costs | Yes: admissible Manhattan heuristic | O((V+E) log V) typical |
| **IDDFS** | Depth-limited DFS repeated with limits 0,1,2,…; per-iteration `best_depth` dominance plus `expanded_depth` prevents re-expanding a state at the same or greater depth | Stack/insertion order | Yes on finite graphs | Yes: minimum steps | Tree bound O(b^d); O(bd) frontier space; dominance pruning bounds duplicates in practice |

### 2.1 IDDFS: the tractable variant

The course term "IDFS" is implemented as **iterative deepening DFS** (ADR-0009,
alias `idfs` → `iddfs`). Textbook IDDFS re-expands everything at every depth
bound, which is wasteful on a 15,240-cell grid. This implementation adds:

- `best_depth`: a state reached at a smaller depth wins; deeper arrivals are skipped;
- `expanded_depth`: a state is not re-expanded at the same or greater depth within an iteration;
- `cutoff_possible`: at the depth cutoff, successors are generated to detect whether a deeper iteration could make progress.

This keeps completeness and shortest-step optimality on finite graphs while
removing most path-cycle duplication. It does **not** make IDDFS cheap: the
depth of the demonstration route is 93, so 94 iterations still repeat work.

### 2.2 Determinism and neighbour order

`GridMap.neighbors` always yields Up, Right, Down, Left and filters to
traversable cells. Heap ties use an insertion counter, and A* additionally
prefers lower `h`; this makes BFS, UCS, Greedy, A* and IDDFS reproducible.
`tests/algorithms/test_search.py::test_all_algorithms_repeat_deterministically_three_times`
runs three repetitions per algorithm; 100 seeded random scenarios are checked
by `test_invariant_100_seeded_scenarios`.

### 2.3 Heuristic

`h = Manhattan distance × minimum traversable step cost`. With unit transition
costs this is exact lower-bound distance, hence admissible and consistent for
the four-neighbour model. If weighted transitions are configured, the scale
uses the minimum step cost so admissibility is preserved. A* and Greedy are the
only consumers.

## 3. Observed behaviour on the department map

Source: `data/experiments/final/`, case `p2p_deepest`, start `(118,54)`, goal
`(119,110)` (inner room R7b), seed 17, median of five measured runs after one
discarded warm-up. Table: `reports/final/tables/point_to_point.csv`.

| Algorithm | Planned steps | Executed steps | Expanded | Generated | Repeated | Peak frontier | Planner median | Terminal reason |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| BFS | 93 | 93 | 5,171 | 20,309 | 0 | 87 | 0.093 s | `mission_complete` |
| DFS | 1,179 | 1,038 | 1,409 | 5,194 | 0 | 1,170 | 0.025 s | `battery_depleted` |
| UCS | 93 | 93 | 5,171 | 20,309 | 0 | 87 | 0.095 s | `mission_complete` |
| Greedy | 93 | 93 | 219 | 836 | 0 | 132 | 0.004 s | `mission_complete` |
| A* | 93 | 93 | 633 | 2,473 | 0 | 148 | 0.013 s | `mission_complete` |
| IDDFS | — | 0 | 20,000 | 90,612 | 19,353 | 50 | 0.446 s | `node_budget_exceeded` |

What this shows, and what it does not:

- Four planners return the same 93-step footprint-safe route. Greedy reaches it
  with 219 expansions versus BFS's 5,171, but Greedy has no optimality
  guarantee; on a heuristic trap it returns a longer route
  (`test_greedy_trap_against_astar`).
- DFS's route is 12.7× longer. With 100 battery units it exhausts the battery
  at step 1,038 and stops correctly at the last valid cell. This is expected
  DFS behaviour, not a defect.
- IDDFS does not finish within the 20,000-expansion budget for this depth.
  It reports the budget reason rather than a false "no path". The budget is
  recorded in every run record.
- One map, one goal and one machine cannot rank the algorithms. Planner time is
  machine dependent; expansion counts are the portable comparison.

### 3.1 Observed coverage behaviour

Coverage results differ from point-to-point results because the controller
chooses ~2,400 targets. Source:
`reports/final/tables/coverage.csv`.

| Profile | BFS | DFS | UCS | Greedy | A* | IDDFS |
|---|---:|---:|---:|---:|---:|---:|
| 10 battery units | 2.95% | 2.95% | 2.95% | 2.95% | 2.95% | 2.95% |
| 120 s lifetime | 8.46% | 8.99% | 8.46% | 8.46% | 8.46% | 8.46% |
| 1000 units / 7200 s | **96.07%** | 63.75%* | **96.07%** | **96.56%** | **96.18%** | 91.04% |

\* DFS ended `battery_depleted` after 17,612 steps: its long routes consume the
1,000-unit budget. All other high-resource runs ended `no_reachable_target` at
the coverage ceiling described in `docs/coverage_policy.md`, not at 100%.

IDDFS's high-resource coverage run expanded 7,985,627 states (7,788,083 of them
repeats) and took 284 s of planner time. That is the cost of 2,416 repeated
deepening searches on a 93-deep map, and it is why the demonstration uses
BFS/A* for the live coverage run.

## 4. Complexity notes for the academic explanation

- Grid size is bounded (15,240 cells), so all complete planners terminate;
  the interesting differences are frontier growth and route quality.
- BFS and UCS coincide on unit costs; the experiment shows identical counters.
  Weighted-cost tests separate them (`test_seeded_bfs_and_weighted_oracles`).
- Greedy explores fewest states here but can be arbitrarily suboptimal; A* is
  the compromise with an admissible heuristic.
- DFS is a traversal strategy, not a route optimiser; its route length and
  resource use are consequences of neighbour order.
- IDDFS trades memory for time and repeats excursions by design; the dominance
  pruning makes it tractable, but not competitive with A* on this map.

Run `python scripts/run_final_experiments.py` to regenerate every number in
this page. No figure here is hand-entered from a different run.
