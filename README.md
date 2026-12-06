# Smart Vacuum Cleaner — Search, Navigation & Coverage Simulation

An offline Python desktop **simulation** for the *Intelligence Systems* course.
It converts a hand-drawn university-department floor plan into an occupancy
grid, simulates a vacuum robot with **independent battery and operational
lifetime**, runs **six search algorithms** (BFS, DFS, UCS, Greedy Best-First,
A*, IDDFS) on identical scenarios, visualises exploration, route and cleaning in
**2D**, and exports metrics, comparison charts and CSV/PDF reports.

This is an educational model, not a controller for a physical appliance.
Battery, lifetime and energy are simulation assumptions, not measurements.

**Scope note:** the 3D visualisation was removed under
[ADR-0022](docs/adr/ADR-0022-remove-3d-visualization.md). AC-06 remains an unmet
MUST pending instructor acknowledgement; see
[docs/SRS_v1.1_deviations.md](docs/SRS_v1.1_deviations.md). Full SRS v1.0
compliance is **not** claimed.

## Requirements

| Item | Requirement |
|---|---|
| OS | Windows 10/11 (primary); Linux/macOS work for the engine and tests |
| Python | **3.12** preferred, **3.11** supported |
| Display | A working desktop OpenGL/display driver for the GUI |
| Network | Not required at runtime; the core workflow is offline |
| Disk | ~400 MB for the environment, plus the dataset (~75 MB) and reports |

Dependencies are listed in [`requirements.txt`](requirements.txt): PySide6,
NumPy, OpenCV, Shapely, Matplotlib, pandas, ReportLab, pypdf, jsonschema,
python-docx, NetworkX, pytest, pytest-cov, pytest-qt and ruff.

## Install (Windows PowerShell)

From the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `py -3.12` is unavailable, use `py -3.11`. If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You do not have to activate the environment; prefixing commands with
`.\.venv\Scripts\python.exe` works too.

## Launch

```powershell
python main.py
```

The application opens on **Project Home**. Click **Load department map v1**,
then follow [docs/user_guide.md](docs/user_guide.md). The seven screens are
Project Home, Map Editor, Robot Configuration, Algorithm Setup, 2D Simulation,
Results Dashboard and Report Export.

## Verify

```powershell
python scripts/smoke_test.py
python -m pytest -q
python -m pytest tests --ignore=tests/ui --cov=src.environment --cov=src.robot --cov=src.algorithms --cov=src.coverage --cov=src.analytics --cov-fail-under=85
```

Expected on the verified environment: smoke test 12/12, **105 passed**, and
**87.89%** targeted coverage (gate 85%). See
[docs/test_report.md](docs/test_report.md) for the current evidence and for what
the tests do not prove.

Reproduce the published experiment dataset (about five minutes):

```powershell
python scripts/run_final_experiments.py
python scripts/verify_final_dataset.py
```

Regenerate the technical report PDF and architecture image:

```powershell
python scripts/markdown_to_pdf.py
python scripts/export_architecture.py
```

Run all checks including five GUI responsiveness repetitions (PowerShell):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1
```

## Troubleshooting

### `qt.qpa.plugin: Could not load the Qt platform plugin "windows"`

PySide6 cannot find or load its platform plugin. Try, in order:

1. Reinstall the wheel in the active environment:
   ```powershell
   pip install --force-reinstall PySide6
   ```
2. Check for a conflicting `QT_PLUGIN_PATH` or `QT_QPA_PLATFORM` variable:
   ```powershell
   Get-ChildItem Env:QT_*
   Remove-Item Env:QT_PLUGIN_PATH -ErrorAction SilentlyContinue
   ```
3. Confirm the plugin exists:
   ```powershell
   Get-ChildItem .\.venv\Lib\site-packages\PySide6\plugins\platforms
   ```
   `qwindows.dll` must be present.
4. If the machine only has a remote session, force the software path:
   ```powershell
   $env:QT_QPA_PLATFORM = "offscreen"
   python main.py
   ```
   Offscreen mode is for tests and screenshots; you will not see a window.

### `Could not find the Qt platform plugin "cocoa"` / `"xcb"`

You are on macOS/Linux without the matching Qt platform package. Install the
distribution's X11/Wayland libraries or use `QT_QPA_PLATFORM=offscreen` for the
headless tests.

### Blank or black window, or "Failed to create OpenGL context"

Update the display/GPU driver, disable forced anti-aliasing in the driver
control panel, and avoid running over a remote desktop that lacks OpenGL. The
application uses Qt widgets and QPainter, not a 3D scene; a missing hardware
context still indicates a driver/Qt platform problem. As a diagnostic, run the
UI tests offscreen:

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
python -m pytest tests/ui -q
```

### The window opens but the map is blank

Load the map first (**Load department map v1**) and confirm
`data/maps/department_v1/map.json` exists. Then check the console for a map
loader message; invalid bundles raise an explicit error.

### `ModuleNotFoundError` or `No module named src`

Run commands from the repository root, not from inside `src/`. Use the
environment's interpreter (`.\.venv\Scripts\python.exe`).

### Slow first paint or sluggish simulation

The first coverage run includes Python warm-up and dataset initialisation.
Keep the Simulation page visible so paint timing is measured. The playback
slider controls presentation refresh, not simulation speed; planner timing and
simulated time are reported separately.

### Fonts or symbols look wrong

The UI uses Qt's default family and a fixed token palette. On minimal Windows
installs, install the standard Segoe UI font pack.

## Project structure

```text
smart_vacuum_ai/
├── main.py                     # launch the desktop app
├── requirements.txt
├── assets/                     # brand icons; floor_plans/ for the untouched source
├── data/
│   ├── maps/department_v1/     # department_map.npy, map.json, preview, spec
│   └── experiments/final/      # run records, event sidecars, runs.csv, manifest
├── demo/scenario.json          # fixed demonstration scenario
├── docs/                       # requirements, architecture, algorithms, guides, ADRs
│   ├── adr/                    # architecture decision records
│   └── map_spec/               # declarative map specification and studies
├── reports/
│   ├── final/                  # tables, charts, comparison PDFs
│   └── qa/                     # test, performance, acceptance and gate evidence
├── schemas/                    # run-record JSON Schema
├── scripts/                    # build, dataset, report, release and verification tools
├── src/
│   ├── app/                    # Qt shell, controller, worker, theme
│   ├── map_processing/         # spec → grid, calibration, I/O
│   ├── environment/            # grid, inflation, validation, cleaning layer
│   ├── robot/                  # state, footprint, battery, lifetime
│   ├── algorithms/             # six planners and the shared contract
│   ├── coverage/               # cleanable sets, target policy, controller
│   ├── simulation/             # events, snapshots, executor
│   ├── visualization/two_d/    # 2D canvas
│   ├── analytics/              # metrics, comparison, records
│   └── reporting/              # PDF/CSV rendering
├── tests/                      # unit, integration, UI and acceptance tests
└── submission/                 # generated handover package (see docs/index.md)
```

## Documentation map

| Need | Read |
|---|---|
| Install, run, troubleshoot | this README |
| Use the application | [docs/user_guide.md](docs/user_guide.md) |
| Architecture and interfaces | [docs/architecture.md](docs/architecture.md) |
| Map preparation and limitations | [docs/map_preparation.md](docs/map_preparation.md) |
| Robot equations and assumptions | [docs/robot_model.md](docs/robot_model.md) |
| Algorithm behaviour and results | [docs/algorithms.md](docs/algorithms.md) |
| Coverage policy and denominator | [docs/coverage_policy.md](docs/coverage_policy.md) |
| Experiment protocol and reproduction | [docs/experiment_protocol.md](docs/experiment_protocol.md) |
| Test evidence | [docs/test_report.md](docs/test_report.md) |
| SRS deviations | [docs/SRS_v1.1_deviations.md](docs/SRS_v1.1_deviations.md) |
| Technical report (PDF) | [docs/technical_report.pdf](docs/technical_report.pdf) |
| Presentation and demo | [docs/presentation_outline.md](docs/presentation_outline.md), [docs/demo_script.md](docs/demo_script.md) |
| Rehearsal | [docs/rehearsal_checklist.md](docs/rehearsal_checklist.md) |
| Known issues | [docs/known_issues.md](docs/known_issues.md) |

## Known limitations

- The map is **demo data and a draft**: the original photo is absent, the map is
  not formally approved, and calibration uses one reference segment.
- High-resource coverage stops at ~96% achievable on this map because the
  centre-based target policy cannot select every disc-cleanable cell.
- IDDFS exhausts its 20,000-expansion budget on the 93-deep demonstration route.
- DFS can exhaust the battery mid-route; this is recorded, not hidden.
- AC-06 (3D) is unmet, FR-02 (PDF import) is unimplemented, and the human
  usability and clean-install records are open.
- Simulated battery/lifetime values do not predict a real appliance.

## Contributing

Use the `main` / `develop` / `feature/*` workflow and Conventional Commit
messages described in [CONTRIBUTING.md](CONTRIBUTING.md). Requirements and human
decisions are tracked in `docs/`.
