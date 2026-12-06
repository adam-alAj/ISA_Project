# Live demonstration script (8–10 minutes)

Follows the SRS §21.1 sequence, with the 3D step removed under ADR-0022. Every
expected value comes from `data/experiments/final/` and `demo/scenario.json`.
Target: **9 minutes** of demonstration plus Q&A.

## Before you start (not counted)

- Application running, department map loaded, window maximised.
- Browser/PDF reader open on `reports/final/comparison_p2p_deepest.pdf` as backup.
- Screen recording running if the recording backup has not already been captured.
- Presentation machine record completed: `reports/qa/presentation_machine_install_record.md`.

## Segment 1 — The problem and the map (0:00–1:30)

| Step | Action | Expected on screen | Say |
|---|---|---|---|
| 1.1 | Project Home | Map version `1.0-draft`, 127 × 120, start `(118, 54)` | "A hand-drawn plan becomes a 127 × 120 grid at 0.10 m per cell — about 12.7 m by 12.0 m." |
| 1.2 | Map Editor | Occupancy grid, legend, validation list | "Walls, free space and doors are separate states. The cleaning layer is kept separate from occupancy." |
| 1.3 | Point at a door and the hall column | 0.9 m openings, 0.5 m column | "Doors are 0.9 m, except the head's office at 1.2 m. The robot is 0.35 m, inflated by 2 cells." |
| 1.4 | Validation list | No blocking issue for the demo start | "This map is draft: the source photo is missing and calibration uses one reference. I will not overclaim it as surveyed." |

## Segment 2 — Configuration and one point-to-point run (1:30–4:30)

| Step | Action | Expected on screen | Say |
|---|---|---|---|
| 2.1 | Robot Configuration | Battery 100, lifetime 1800 s, speed 0.25 m/s | "Battery and lifetime are independent limits; either can end the run. These are simulated units, not watt-hours." |
| 2.2 | Algorithm Setup → BFS, Point to point, Demo goal `Deepest Room` | Start `(118,54)`, goal `(119,110)` in R7b | "The goal is the deepest inner room. Neighbour order and heuristic are fixed across algorithms." |
| 2.3 | Run | Explored cells fill in, frontier diamonds, route line, robot moves | "Search expansion is the light tint; it does not move the robot. Only executing the returned route consumes battery and time." |
| 2.4 | Pause, then Step | One action per click | "Actions are atomic and preflighted; an unaffordable step is rejected without changing state." |
| 2.5 | Wait for finish | `Stopped: Simulation completed (mission_complete)`, 93 steps | "BFS finds a 93-step footprint-safe route. The route is planned once, then executed." |
| 2.6 | Results Dashboard | 93 steps, ~37.2 s simulated, ~10.35 units consumed | "Planner time is separate from simulated travel time. The dashboard reads the engine state, not a copy." |

If time is short, skip 2.4.

## Segment 3 — Trade-offs across planners (4:30–6:00)

| Step | Action | Expected on screen | Say |
|---|---|---|---|
| 3.1 | Run A* on the same goal, same configuration | Same 93-step route, far fewer expanded states | "A* returned the same route with 633 expansions versus BFS's 5,171, because the heuristic focuses the search." |
| 3.2 | Show `reports/final/tables/point_to_point.csv` | Greedy 219 expansions, DFS 1,179 steps, IDDFS budget stop | "Greedy expands fewest states but has no optimality guarantee. DFS's route is 12.7 times longer and drains the battery at step 1,038. IDDFS exhausts the 20,000-expansion budget at depth 93." |
| 3.3 | Point at the stop reasons column | `mission_complete`, `battery_depleted`, `node_budget_exceeded` | "Different termination reasons are results, not crashes. There is no single winner." |

## Segment 4 — Coverage is a separate problem (6:00–7:30)

| Step | Action | Expected on screen | Say |
|---|---|---|---|
| 4.1 | Robot Configuration → Low battery preset (10 units) | Battery 10, lifetime 1800 | "Coverage at 2.95% shows the resource limit doing its job, not a planner failing." |
| 4.2 | Algorithm Setup → Coverage, BFS; Run | Cleaning tint grows, target changes, HUD coverage rises | "The controller selects the nearest uncleaned cell, plans, executes, repeats. The planner only supplies each leg." |
| 4.3 | Finish | `Stopped: Battery depleted (battery_depleted)`, ~89 steps, 2.95% achievable | "Raw denominator is 10,178 cells; achievable is 9,365 because 813 cells cannot be reached by any legal robot centre." |
| 4.4 | Set lifetime 120 s, battery 1000; Run | `lifetime_expired` around 300 steps, 8.46% | "The same mission, stopped by the other independent limit." |

## Segment 5 — The coverage ceiling, honestly (7:30–8:30)

| Step | Action | Expected on screen | Say |
|---|---|---|---|
| 5.1 | Set battery 1000, lifetime 7200, A*, Coverage; Run | Long run; ends `no_reachable_target` | "With resources effectively unlimited, coverage stops at 96.18% achievable, not 100%." |
| 5.2 | Point at remaining cells | 813 structural + targets with no legal centre | "The metric is disc-based, but targets must be legal robot centres. Cells cleanable only from a non-navigable centre can never be selected. That is a documented policy limitation, not a search failure." |
| 5.3 | Optional | `coverage_by_profile.png` | "BFS and UCS reach 96.07%, Greedy 96.56%, A* 96.18%, IDDFS 91.04%, DFS 63.75% and a depleted battery." |

If the room is impatient, 5.2 is the one sentence to keep.

## Segment 6 — Reports and close (8:30–9:00)

| Step | Action | Expected on screen | Say |
|---|---|---|---|
| 6.1 | Report Export → export CSV | File saved | "Exports re-render stored records; they do not rerun the simulation." |
| 6.2 | Open `comparison_p2p_deepest.pdf` | Table and charts | "Every number is reproducible with one script from a clean checkout." |
| 6.3 | Close | — | "The system demonstrates six planners, a separate coverage loop and honest resource limits. It does not claim floor-plan recognition, 3D visualisation, or real battery prediction." |

## Q&A cheat-sheet

**Why is coverage not search?**
Search answers "is there a route between A and B". Coverage repeatedly chooses a
new uncleaned target, plans and executes. One shortest path does not clean a
floor; ten trips along it clean nothing new. Coverage has its own denominator,
stop reasons and fairness controls.

**Why does IDDFS repeat work?**
Iterative deepening reruns depth-limited DFS with limits 0,1,2,… so it must
revisit shallow states. This implementation prunes a state reached at the same
or greater depth, but at depth 93 it still expanded 20,000 states (19,353
repeats) and hit the budget. That is the memory-for-time trade-off, not a bug.

**Why is Greedy not optimal?**
Greedy orders the frontier by `h` only; it commits to whatever looks closest.
On a trap it returns a longer route (`test_greedy_trap_against_astar`). In this
map it happens to match the optimal 93-step route with 219 expansions — one
example, not a guarantee.

**Is the battery model real?**
No. Capacity is 100 abstract units, movement 0.05 units/step, cleaning 0.02
units/cell, and speed 0.25 m/s: documented assumptions. Simulated battery life
does not predict a commercial vacuum.

**Why does full coverage stop at ~96%?**
The coverage percentage counts cells a cleaning disc can reach; the target
policy must pick a legal robot-centre cell. 813 cells are structurally
uncoverable and a further 368 are achievable but have no selectable centre
target on this map. Full completion is demonstrated on synthetic maps where
that mismatch does not exist.

**What about the 3D view?**
Removed under ADR-0022 after the integrated scene failed visual acceptance.
AC-06 remains an unmet MUST pending instructor acknowledgement; we do not claim
it as passed.

**Where are the numbers from?**
`data/experiments/final/` (48 schema-validated records), tables in
`reports/final/tables/`, verified by `scripts/verify_final_dataset.py`.

## Failure fallbacks

| Failure | Fallback |
|---|---|
| App will not start | Show screenshots in `docs/img/` and the recorded video |
| Map fails to load | Use `docs/img/p6_e2e/` screenshots; explain the loader error verbatim |
| A run is slower than expected | Skip segment 3.1; keep 2.3 and 4.2 |
| Projector crops the window | Reduce window size to 1280 × 800; the layout is responsive |
| Question you cannot answer | State what is recorded and offer the report section; do not improvise a number |
