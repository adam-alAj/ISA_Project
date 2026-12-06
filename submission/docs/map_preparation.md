# Map preparation: from the hand-drawn plan to the grid

This page documents how the department map in `data/maps/department_v1/` was
produced, what is measured versus assumed, and how to change it. It does not
claim automatic floor-plan recognition: **the digitization is human-assisted**.

## 1. Source and status

| Item | Value |
|---|---|
| Source | Hand-drawn paper plan of the department, **demo data** (not a real building record) |
| Original photo | Not present in this repository; the untouched source belongs in `assets/floor_plans/` |
| Spec | `docs/map_spec/elements.yaml`, `dimensions.csv`, `demo_goals.csv`, `demo_config.yaml` |
| Grid artifact | `data/maps/department_v1/department_map.npy` (uint8) |
| Metadata | `data/maps/department_v1/map.json` |
| Grid size | 127 rows × 120 columns, **cell = 0.10 m** (12.7 m × 12.0 m extent) |
| Coordinate convention | row = y (down), column = x (right); origin pixel `(80, 160)`; `PPM = 108 px/m` |
| Cell states | `FREE=0`, `OCCUPIED=1`, `UNKNOWN=2`, `DOOR=3`; cleaning is a separate boolean layer |
| Start | `(118, 54)`, the "S" in the drawing's bottom open area |
| Map status | **Draft** — user-accepted provisionally; no formal map approval is recorded |

Occupancy counts in the shipped array (computed 2026-12-06):

| State | Cells |
|---|---:|
| FREE | 9,980 |
| DOOR | 198 |
| OCCUPIED | 5,062 |
| UNKNOWN | 0 (reserved, unused) |
| Raw cleanable (free + door reachable from start) | **10,178** |
| Structurally uncoverable (no legal robot centre can clean them) | **813** |
| Achievable cleanable (denominator used for achievable coverage) | **9,365** |

The robot is 0.35 m in diameter, so its radius (0.175 m) rounds up to a
**2-cell inflation radius** at 0.10 m. The footprint-navigable mask is smaller
than the raw traversable set; coverage distinguishes the two deliberately
(`docs/coverage_policy.md`).

## 2. Interpretation decisions (confirmed by the project owner)

- One large open hall, with no left corridor, no inner wall and no opening line.
- The hall wall carrying the R4/R5 doors is 5 m; the handwritten "3.6 m" label is not used.
- The former "4.5 m + 1.4 m" measures are merged into 6 m to the bottom map edge.
- The orange/hatched area was a misreading and is removed.
- Doors are 0.9 m except R1 (Head of Department) at 1.2 m.
- One 0.5 m × 0.5 m column stands inside the hall.
- Two cabinets on the left wall (75 cm and 60 cm wide, 10 cm deep).
- Rooms: R1–R8 plus inner room R7b; size order R7 > R1 > R4 > R6 > the rest.
- ASCII room IDs in code; Arabic display names only in metadata.
- All doors are permanently open passages in v1.0 (ADR-0012).

These are design decisions about a demo drawing, not survey measurements.

## 3. Calibration

Calibration converts drawing pixels to metres:

```text
metres_per_pixel = 1 / PPM = 1 / 108 ≈ 0.00926 m/px
cell_index       = floor((pixel − origin_px) / (PPM × cell_m))
```

The shipped map uses a single measured reference segment entered by the map
author and stored in the spec (`PPM = 108`). Consequences, stated plainly:

- A single reference segment cannot provide an independent residual estimate.
  The UI therefore reports the calibration residual as `n/a`
  (known issue KI-P6-02).
- Any error in that one segment scales the whole map; no second measurement
  cross-checks it.
- Recalibrating requires a new map version and re-running the map validation,
  because door clearance and footprint legality depend on cell size.

## 4. Cell-size study (why 0.10 m)

The builder rasterizes a fixed 1290 × 1370 px extent at `PPM = 108`. The
formula-derived comparison in `docs/map_spec/resolution_study.md` is:

| Cell | Grid | Cells | Cells across a 0.9 m door | Inflation radius | Relative cell count |
|---:|---:|---:|---:|---:|---:|
| 0.05 m | 254 × 239 | 60,706 | ~18 | 4 (0.20 m) | 3.98× |
| **0.10 m** | **127 × 120** | **15,240** | **~9** | **2 (0.20 m)** | **1×** |
| 0.20 m | 64 × 60 | 3,840 | ~4–5 | 1 (0.20 m) | 0.25× |

0.10 m keeps about nine samples across the narrowest specified opening (0.9 m)
while using a quarter of the 0.05 m cell count. At 0.20 m, raster alignment
begins to decide whether a doorway survives inflation, which is unacceptable
for a footprint-safety demonstration. The build-time column in the resolution
study is a projection, not a measurement; no timing claim is made for map
generation.

This choice is ADR-0008: accepted provisionally, with map sign-off still
pending.

## 5. Human-assisted digitization statement

The pipeline is:

1. A human reads the paper drawing, resolves ambiguous labels with the owner
   (see §2), and writes the geometry into `elements.yaml`/`dimensions.csv`.
2. A validator checks the spec for consistency (overlaps, out-of-domain rooms,
   door widths, size ordering).
3. The rasterizer converts confirmed geometry into the occupancy grid.
4. A human reviews `map_preview.png`/`annotated_plan.png` and the validation
   report, then confirms start and demo goals.

Optional thresholding/edge-detection helpers exist as *suggestions only* and
require human confirmation. The delivered map is the result of this manual
trace; it is not the output of a general computer-vision floor-plan recognizer,
and its dimensions are proportion-derived estimates rather than measurements.

## 6. Validation performed

| Check | Result | Evidence |
|---|---|---|
| Every room reachable from S with and without footprint inflation | Pass | `tests/test_p2_environment.py::test_all_rooms_are_reachable_with_and_without_robot_footprint` |
| Hall and door cells unchanged from the preserved v0.2 baseline | Pass | `tests/test_map_v03_geometry.py::test_hall_and_door_cells_are_unchanged_from_v02` |
| Room bounds inside the domain and non-overlapping | Pass | `tests/test_map_v03_geometry.py::test_room_bounds_do_not_overlap_or_exceed_map_domain` |
| Room size ordering R7 > R1 > R4 > R6 > rest | Pass | `tests/test_map_v03_geometry.py::test_room_size_order_and_equal_group_tolerance` |
| Narrow 0.9 m door passes with the 0.35 m robot; narrow synthetic passage rejects it | Pass | `tests/test_p2_environment.py::test_narrow_passage_rejects_robot_but_department_doors_and_cabinet_pass` |
| Spec rasterization reproduces the v0.3 artifact | Pass | `tests/test_map_v03_geometry.py::test_spec_rasterization_reproduces_v03_and_preserves_v02_hall_doors` |
| Bundle save/load and schema validation | Pass | `tests/test_p2_environment.py::test_map_bundle_round_trip_and_schema_validation` |

Known map limitations: the original photo is absent, the map is still a draft,
calibration rests on one reference, and room dimensions are estimates. The
release checklist line "final map approved, calibrated and versioned" is
therefore **not** claimed as passed.

## 7. How to edit the map and rebuild

1. Edit the spec, never the `.npy` directly:
   - geometry and room zones: `docs/map_spec/elements.yaml`
   - measured dimensions and door widths: `docs/map_spec/dimensions.csv`
   - start and demonstration goals: `docs/map_spec/demo_config.yaml`, `demo_goals.csv`
2. Bump the map version. A changed grid is a new map version, not an in-place
   edit, because run identity hashes the grid content.
3. Rebuild:

   ```powershell
   .\.venv\Scripts\python.exe scripts\build_department_map.py `
       --spec docs\map_spec\elements.yaml --out data\maps\department_v2
   ```

4. Run the map checks and the full suite:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest tests\test_map_v03_geometry.py tests\test_p2_environment.py -q
   .\.venv\Scripts\python.exe -m pytest -q
   ```

5. Review the regenerated preview and the validation report, confirm start and
   goals, then update `docs/map_spec/validation.md` with the new hashes.
6. Regenerate the final dataset (`python scripts/run_final_experiments.py`) so
   every published number refers to the new map hash.

`scripts/build_department_map.py` writes the array, metadata and preview. The
metadata records `spec_sha256`, `array_npy_sha256` and `grid_npz_sha256`; keep
them so a rebuild can be verified byte-for-byte.
