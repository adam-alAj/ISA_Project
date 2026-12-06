# Architecture

This document describes the implemented v1.0 system. It is a four-layer desktop
simulation: a UI-free domain core, a frozen simulation contract, a Qt desktop
shell, and analytics/reporting built on stored run records. The authoritative
module contracts are the frozen interfaces recorded in `docs/adr/`; this page
explains how they fit together.

![Layered architecture](img/architecture.png)

The PNG is generated from the Mermaid source in §1 by
`python scripts/export_architecture.py`. Edit the Mermaid block and rerun that
script rather than editing the image.

## 1. Layers

```mermaid
flowchart TB
    subgraph Presentation["Presentation layer (Qt, UI thread)"]
        MW["MainWindow<br/>7 screens, worker polling, HUD"]
        AC["AppController<br/>UI-free orchestration + Qt signals"]
        SW["SimulationWorker<br/>QThread execution"]
    end
    subgraph Render["Rendering (Qt only)"]
        MC["MapCanvas<br/>tiled base image, explored/frontier/route/cleaned overlay"]
    end
    subgraph Domain["Domain core (no Qt, no rendering)"]
        MP["map_processing<br/>spec → grid, calibration, I/O"]
        ENV["environment<br/>GridMap, inflation, validation"]
        ROB["robot<br/>state, footprint, battery, lifetime"]
        ALG["algorithms<br/>BFS, DFS, UCS, Greedy, A*, IDDFS"]
        COV["coverage<br/>cleanable cells, target policy, controller"]
        SIM["simulation<br/>event log, snapshots, executor"]
    end
    subgraph Data["Data and reporting"]
        ANA["analytics<br/>metrics, comparison, run records"]
        REP["reporting<br/>PDF/CSV rendering from records"]
        MAP["data/maps/department_v1"]
        EXP["data/experiments/final"]
    end
    MW --> AC
    MW --> MC
    MW --> SW --> AC
    AC --> ENV
    AC --> ROB
    AC --> COV
    AC --> SIM
    AC --> ANA
    COV --> ALG
    COV --> ROB
    COV --> SIM
    ALG --> ENV
    ROB --> ENV
    MP --> MAP
    MAP --> ENV
    ANA --> EXP
    REP --> ANA
    SIM --> ANA
```

Dependency direction is one-way. `src/algorithms`, `src/environment`,
`src/robot`, `src/coverage` and `src/simulation` import neither PySide6 nor
Matplotlib, which `tests/test_p9_acceptance_hardening.py::test_project_skeleton_exists`
and the package import checks enforce.

## 2. Module responsibilities

| Package | Responsibility | Key entry points | Must not do |
|---|---|---|---|
| `src/map_processing` | Load a declarative map spec or image, calibrate scale, rasterize cells, save/load map bundles, generate a preview | `spec_loader`, `rasterizer`, `calibration`, `map_io`, `build_department_map_v03` | Decide robot legality or run missions |
| `src/environment` | Immutable grid state (`FREE=0, OCCUPIED=1, UNKNOWN=2, DOOR=3`), neighbour order U/R/D/L, footprint inflation, connectivity and validation | `GridMap`, `inflation`, `validation`, `cleaning_state` | Store cleaning state inside occupancy |
| `src/robot` | Immutable `RobotState`, footprint mask, atomic `step()`/`clean()`, independent battery and lifetime budgets, stop reasons | `Robot`, `RobotConfig`, `battery`, `lifetime` | Plan routes or render |
| `src/algorithms` | Six planners behind one `SearchProblem`/`SearchResult` contract, canonical counters, deterministic tie-breaking, optional trace | `REGISTRY`, `SearchOptions`, `SearchResult` | Move the robot or consume simulated resources |
| `src/coverage` | Raw reachable cleanable set, structural-uncoverable accounting, nearest-uncleaned target policy, repeated planner/executor loop | `build_cleanable_cells`, `NearestUncleanedPolicy`, `CoverageController` | Claim that a planner alone guarantees coverage |
| `src/simulation` | Versioned event stream (`seq`, `t_sim`, `payload`), bounded ring + durable JSONL sink, snapshots, route executor, replay | `EventLog`, `SimulationEvent`, `SimulationSnapshot`, `replay_actions` | Re-implement movement rules in the UI |
| `src/visualization/two_d` | Render occupancy, start/goal, explored, frontier, current route, cleaned cells, robot marker from frozen state | `MapCanvas` | Compute movement or metrics |
| `src/app` | Seven-screen Qt shell, controller orchestration, worker thread, theme/tokens, strings, configuration persistence | `MainWindow`, `AppController`, `SimulationWorker` | Hold domain rules |
| `src/analytics` | Frozen metric definitions, comparison guards, stable run identity, schema validation, CSV/timing summaries | `extract_metrics`, `comparison_rows`, `save_run_record`, `load_run_record` | Recalculate metrics in the renderer |
| `src/reporting` | Render per-run and comparison PDFs, plus CSV, from stored records | `generate_run_pdf`, `generate_comparison_pdf` | Rerun search or the simulation |

## 3. Data flow

### 3.1 Map preparation (offline)

```mermaid
flowchart LR
    A["Hand-drawn plan<br/>(demo data)"] --> B["map_spec/elements.yaml + dimensions.csv"]
    B --> C["spec_loader<br/>validation"]
    C --> D["rasterizer<br/>cell = 0.10 m"]
    D --> E["department_map.npy"]
    D --> F["map.json metadata<br/>start, hashes, rooms"]
    E --> G["GridMap"]
    F --> G
```

`scripts/build_department_map.py` (spec-driven) and
`src/map_processing/build_department_map_v03.py` (traced geometry) are the two
producers. The shipped bundle keeps `spec_sha256`, `array_npy_sha256` and
`grid_npz_sha256` so a rebuilt grid can be compared with the frozen artifact.

### 3.2 Point-to-point run

```mermaid
sequenceDiagram
    participant UI as MainWindow
    participant C as AppController
    participant W as SimulationWorker
    participant E as SimulationEngine
    participant P as Planner
    participant R as Robot
    UI->>C: mode=point_to_point, algorithm, start, goal
    UI->>W: start()
    W->>C: run()
    C->>E: run_point_to_point(mission, planner, options)
    E->>P: plan(SearchProblem)
    P-->>E: SearchResult(path, counters, time)
    E->>R: execute path through step()
    R-->>E: RobotState (battery, lifetime, position)
    E-->>C: SearchResult + events
    C-->>W: result
    W-->>UI: finished_result
    UI->>C: record_completed_run(result)
```

Search itself changes no robot state. `CoverageController` and
`SimulationEngine` both check this with a snapshot comparison before execution;
`tests/algorithms/test_search.py::test_planning_preserves_robot_snapshot_for_each_algorithm`
is the automated evidence.

### 3.3 Coverage run

```mermaid
flowchart TB
    S["RunStarted"] --> T["TargetSelected<br/>(nearest uncleaned, Manhattan; row,col ties)"]
    T --> P["planner(SearchProblem)"]
    P --> F{"found?"}
    F -- no --> U["TargetUnreachable<br/>exclude target, record it"]
    F -- yes --> X["execute route one MoveExecuted per step"]
    X --> C["CellsCleaned + ResourceUpdated"]
    C --> L{"resource or mission limit?"}
    U --> L
    L -- no --> T
    L -- yes --> Z["RunStopped(reason)"]
```

The cleaning layer is a separate boolean array from occupancy. Target selection
is identical for all six algorithms; only the planner call changes.

## 4. Interface contracts

| Contract | Location | Guarantee |
|---|---|---|
| Occupancy map | `src/environment/grid_map.py` | Immutable `GridMap`; `is_traversable` accepts FREE and DOOR only; neighbours always U, R, D, L |
| Search problem/result | `src/algorithms/problem.py`, `result.py` | Planner receives endpoints, neighbour/cost/heuristic callables and optional budgets; returns path, found, expanded, generated, repeated expansions, peak frontier, cost, planner time, termination reason |
| Search options | `src/algorithms/result.py::SearchOptions` | `max_expansions`, `time_budget_s`, `iddfs_max_depth`, trace controls, cooperative cancel event |
| Robot action | `src/robot/vacuum_robot.py::step` | One cardinal step; preflights distance, energy and lifetime; rejection leaves state and cleaning byte-identical |
| Robot action | `src/robot/vacuum_robot.py::clean` | Disc coverage of `cleaning_width_m`; idempotent for already-clean cells |
| Simulation event | `src/simulation/events.py::SimulationEvent` | `type`, `t_sim`, monotonic `seq`, JSON-safe `payload`, `schema_version=1` |
| Snapshot | `src/simulation/events.py::SimulationSnapshot` | Immutable robot state + cleaned array + current path + explored + coverage percent |
| Coverage result | `src/coverage/controller.py::CoverageResult` | Achievable/raw percent, remaining, unreachable, structurally uncoverable, stop reason, planner wall time, iterations |
| Run record | `schemas/run_record.schema.json` (v1) | Stable SHA-256 identity, map hash, experiment configuration, raw results, metrics, event sidecar digest/count |
| Experiment config | `app_controller.save_experiment` | Schema-versioned JSON with map data, start/goal, algorithm/mode, robot configuration |

Contracts frozen at the P2/P3/P4/P5/P8 freeze points require an ADR to change.
ADR-0013 to ADR-0021 record those freezes; `docs/adr/README.md` is the index.

## 5. Event schema

Every event is one JSON object per line in UTF-8:

```json
{"type": "MoveExecuted", "t_sim": 12.4, "seq": 87, "payload": {"position": [118, 60]}, "schema_version": 1}
```

| Event type | Emitted when | Payload (required keys) |
|---|---|---|
| `RunStarted` | Mission begins | `run_id`, `algorithm` |
| `TargetSelected` | Coverage chooses its next cell | `target` |
| `SearchStarted` | One planner call begins | `target` |
| `SearchFinished` | One planner call ends | `found`, `wall_time_s`, `expanded`, `generated`, `peak_frontier`, `repeated_expansions`, `path_length_steps`, `path_cost`, `planner_execution_time_s`, `termination_reason`, optional sampled `explored` |
| `TargetUnreachable` | Planner returns no route for a target | `target`, `reason` |
| `MoveExecuted` | One legal cardinal step executed | `position` [row, col] |
| `CellsCleaned` | Cleaning disc newly cleans cells | `cells` list of [row, col] |
| `ResourceUpdated` | Battery/lifetime changed | `battery`, `lifetime` |
| `RunStopped` | Terminal state reached | `reason` (one of the `StopReason` values) |

`t_sim` is simulated seconds, never wall-clock. Sequence numbers are assigned
under a lock and are gap-free per run. The in-memory ring is bounded at 10,000
events; the JSONL sink receives the complete stream and is the replay source.

## 6. Threading and responsiveness

`SimulationWorker` is a `QThread` that calls `AppController.run()`; the domain
loop never touches widgets. `MainWindow` polls at 10 Hz, reads an atomic copy of
the event ring (`snapshot_events()`), and repaints overlays. Frontier rendering
is cached, and the map base image is rebuilt only when occupancy changes.
Simulation timing excludes UI work by construction: `search_time_s` is the
planner-reported duration and `simulated_travel_time_s` is the simulated clock.

## 7. Storage layout

```text
data/maps/department_v1/     department_map.npy, map.json, map_preview.png, map_spec.yaml
data/experiments/final/      run_<id>_<utc>.json + .events.jsonl + runs.csv + final_manifest.json
reports/final/               tables/*.csv, charts/*.png, comparison_*.pdf, run_*.pdf
schemas/run_record.schema.json
```

Records and sidecars use timestamped names with a stable configuration
`run_id`, so a repeated experiment never overwrites an earlier record. Paths in
records and sidecars are relative to the record directory.

## 8. Deliberate non-goals

The system does not claim automatic floor-plan recognition, return-to-dock
behaviour, dynamic obstacles, diagonal movement, multi-robot coordination, or
physical battery prediction. The 3D view is removed under ADR-0022 and is not
part of this architecture.
