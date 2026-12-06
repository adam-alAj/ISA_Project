# User guide

A step-by-step guide to the desktop application. It assumes the environment
created by the [README](../README.md#install-windows-powershell) and a launch
with `python main.py`. All screenshots are from the shipped UI.

## 1. The seven screens

The sidebar contains, in order: **Project Home**, **Map Editor**, **Robot
Configuration**, **Algorithm Setup**, **2D Simulation**, **Results Dashboard**
and **Report Export**. There is no 3D screen: that feature is removed under
ADR-0022.

Keyboard shortcuts: `Ctrl+R` run, `Space` pause/resume, `Ctrl+T` single step,
`Ctrl+0` reset. The theme toggle sits in the status bar.

## 2. Project Home — load a map

![Project home](img/project_home.png)

1. Click **Load department map v1**. The prepared map is
   `data/maps/department_v1` (127 × 120 cells, 0.10 m per cell, start
   `(118, 54)`).
2. The overview shows map version, dimensions, start and run state.
3. **Recent experiments and runs** lists saved configurations and completed run
   records; double-click to reopen one.
4. **Load experiment JSON…** restores a configuration saved earlier (map,
   start/goal, algorithm, mode and robot settings).

To use another prepared map, click **Open map folder…** and pick a map bundle
directory that contains `map.json` and the grid.

## 3. Map Editor — choose start and goal

![Map editor](img/map_editor.png)

1. **Pick start**, then click a free cell. The robot footprint must fit: cells
   too close to a wall are rejected with a validation message.
2. **Pick goal**, then click the destination (point-to-point mode only).
3. **Paint cells** writes the selected state (`FREE`, `OCCUPIED`, `DOOR`,
   `UNKNOWN`); **Undo**/**Redo** step through edits.
4. The validation list reports unreachable rooms, invalid start/goal, missing
   openings and narrow passages. Click an item to jump to the cell.
5. The **Import & calibration** tab loads a floor-plan image and computes scale
   from two clicked reference points and a known distance. A single reference
   gives no residual, so the UI shows `n/a`.

## 4. Robot Configuration — independent limits

![Robot configuration](img/robot_configuration.png)

Set battery capacity (abstract units), operational lifetime (seconds), speed,
diameter and cleaning width, plus movement and cleaning energy coefficients.
Press **Apply configuration**. The summary shows the estimated maximum move
steps, lifetime in minutes and cleaning width.

Presets: **Default**, **Low battery** (15 units) and **Short lifetime**
(90 s). Battery and lifetime are independent: the run ends when either limit is
reached and the reason is recorded. There is no return-to-dock behaviour in
v1.0.

## 5. Algorithm Setup — planner and mission mode

![Algorithm setup](img/algorithm_setup.png)

1. Choose one of **BFS, DFS, UCS, GREEDY, ASTAR, IDDFS**. The heuristic (Manhattan
   distance × minimum step cost) and neighbour order (Up → Right → Down → Left)
   are fixed for a fair comparison.
2. Choose **Point to point** or **Coverage**. Coverage ignores the goal and uses
   the nearest-uncleaned policy.
3. **Demo goal** fills in a prepared start/goal pair from
   `docs/map_spec/demo_goals.csv` and jumps to the simulation screen.

## 6. 2D Simulation — run and watch

![2D simulation](img/2d_simulation.png)

1. Press **Run**. The simulation executes on a worker thread; the window stays
   responsive.
2. The map shows occupancy, explored cells, the current frontier, the planned
   route and cleaned cells, with the robot marker at its current cell.
3. The HUD reports battery remaining, elapsed simulated time, lifetime
   remaining, coverage, current target, steps and status. The battery bar turns
   amber below 35% and red below 15%.
4. **Pause**, **Resume**, **Step** and **Show latest state** inspect the run.
   **Stop** cancels at the next safe action boundary; the robot stays at its
   last legal cell. **Reset** returns the robot to the start.
5. Playback speed changes the presentation refresh rate only. It does **not**
   change simulation timing, planner timing or metrics.
6. When the run ends, the feedback line states the reason, for example
   `Stopped: Battery depleted (battery_depleted)`.

![Stop state and overlays](img/p6_e2e/09_coverage_layers_and_stop_reason.png)

## 7. Results Dashboard — read the numbers

![Results dashboard](img/results_dashboard.png)

Coverage runs show: algorithm, mode, achievable coverage, raw coverage, steps,
energy used, battery remaining, simulated time, lifetime remaining, stop
reason, planner wall time and remaining cells. Point-to-point runs show found,
planned path steps, planner wall time, steps, battery, simulated time, lifetime
and stop reason.

How to read them honestly:

- **Achievable coverage** excludes 813 structurally uncoverable cells;
  **raw coverage** keeps them in the denominator. Both are shown.
- A high-resource coverage run on this map stops at `no_reachable_target`
  around 96% achievable coverage. That is the centre-target policy ceiling, not
  a claim of full cleaning (`docs/coverage_policy.md`).
- **Planner wall time** excludes rendering and robot movement; **simulated
  time** is the simulated clock.
- Battery and lifetime are simulated model values.

## 8. Report Export

![Report export](img/report_export.png)

- **Save experiment configuration as JSON…** stores map data, start/goal,
  algorithm, mode and robot settings.
- **Export current run as CSV…** writes one row of frozen metric columns for
  the selected run.
- Completed runs are also stored automatically as versioned JSON records with a
  JSONL event sidecar in the experiments directory.

## 9. Inspecting the 2D route and coverage view

The simulation canvas overlays four layers on the occupancy map:

| Layer | Appearance | Meaning |
|---|---|---|
| Explored | light tint | Cells expanded during planning |
| Frontier | diamonds | Pending frontier at the latest snapshot |
| Route | line | The route currently being executed |
| Cleaned | solid tint | Cells marked clean by the disc |
| Robot | marker | Current cell |

The legend under the canvas repeats these cues with text and patterns, so the
view remains readable without colour.

## 10. Demonstration recipe

Use `demo/scenario.json`. The recommended sequence is in
`docs/demo_script.md`; expected on-screen values come from
`data/experiments/final/`.

## 11. Troubleshooting

See [README — Troubleshooting](../README.md#troubleshooting) for PySide6
platform-plugin errors, missing display drivers, OpenGL/remote-desktop issues
and slow first paint. If the application opens but the canvas is blank, check
the Qt platform plugin message in the console; the core tests can still verify
the engine with `QT_QPA_PLATFORM=offscreen`.
