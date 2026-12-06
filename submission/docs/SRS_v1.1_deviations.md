# SRS v1.1 deviations and implemented behaviour

The SRS v1.0 and Roadmap v1.0 DOCX files remain unchanged source records. This
page lists where the delivered system differs from them, who approved the
change, and what it means for acceptance. Nothing here silently rewrites the
SRS.

Status legend: **Approved** = recorded project decision (ADR or user decision);
**Pending** = requires instructor acknowledgement before it can count as
compliant; **Documented** = implementation clarification that does not change a
requirement.

## 1. Requirements changed or removed

| ID | SRS v1.0 | Implemented v1.0 | Authority | Status / acceptance impact |
|---|---|---|---|---|
| FR-21 | SHOULD: 3D visualisation of floor layout and robot movement | Removed; 2D map, route, coverage and reports retained | ADR-0022 (2026-11-12) | **Pending instructor acknowledgement.** SHOULD, so no MUST gate, but AC-06 depends on it |
| AC-06 | MUST: 3D view represents the layout and animates the robot along the route | No 3D view; no acceptance test passes | ADR-0022 | **Pending.** AC-06 remains an unmet MUST and must not be reported as passed |
| P7 tasks | 3D phase | Descoped; 2D-only product | ADR-0022 | **Pending** with AC-06 |
| P9.14 3D soak | 3D stability soak | Descoped; retained 2D responsiveness tested instead | ADR-0022 | **Pending** (same scope decision) |

Acceptance consequence: "all MUST requirements linked to passing tests" is
**not** fully satisfied while AC-06 has no disposition. This is a requirements
decision, not a code defect, and no technical workaround exists.

## 2. Implementation choices that interpret the SRS

| Area | SRS v1.0 wording / expectation | Implemented behaviour | Authority | Status |
|---|---|---|---|---|
| Map input | Import PNG/JPG and/or PDF page, calibrate, edit | Declarative human-assisted spec (`elements.yaml`, `dimensions.csv`) rasterised to the grid; image import and two-point calibration exist in the UI; PDF page import is not implemented | ADR-0007, ADR-0010, `docs/map_preparation.md` | Documented; FR-02 (SHOULD) is unimplemented and reported as such |
| Grid cell size | Configurable resolution | **0.10 m** baseline for the shipped map; study in `docs/map_spec/resolution_study.md` | ADR-0008, user decision 2026-11-11 | Approved provisionally; map sign-off pending |
| "IDFS" | Course term, ambiguous | Implemented as **IDDFS** with best-depth dominance pruning; `idfs` accepted as an alias | ADR-0009 | Documented; instructor confirmation still a P0 open item |
| Movement | Four-directional | Four-neighbour cardinal only, order Up/Right/Down/Left; no diagonals | ADR-0002, ADR-0003 | Approved |
| Doors | Openings between rooms | Nine permanently open passages in v1.0; no door state | ADR-0012 | Approved |
| Coverage denominator | Reachable cleanable cells | Raw reachable set (10,178) plus an achievable set (9,365) that excludes 813 structurally uncoverable cells; both reported | ADR-0020, `docs/coverage_policy.md` | Approved interpretation; ceiling documented |
| Coverage target policy | Nearest uncleaned reachable cell | Nearest uncleaned raw cell by Manhattan, ties `(row, column)`; failed targets recorded as `unreachable_for_planner` | ADR-0020 | Approved; policy ceiling ~96% documented |
| Battery / lifetime | Independent limits | Independent simulated budgets; battery takes precedence when both are exceeded together; no docking or reserve behaviour | ADR-0017 | Approved |
| Run record metrics | Metrics defined once | Metrics extracted from the complete durable event stream, not the bounded in-memory ring; a defect found during P10 was fixed and regression-tested | ADR-0019, `tests/test_run_record_event_sink.py` | Documented fix |
| Robot dimensions | Configurable footprint | Default 0.35 m diameter and 0.30 m cleaning width are assumptions | `docs/robot_model.md` | Documented assumption |
| Map calibration | Reliable scale | One reference segment, PPM 108; no independent residual | KI-P6-02 | Documented limitation |
| 2D/3D consistency (REL line) | 2D and 3D use the same state | Only 2D exists; the canvas consumes the frozen event/snapshot contract | ADR-0022, ADR-0018 | 3D half not delivered (AC-06) |

## 3. Unimplemented SHOULD/COULD items

| ID | Requirement | Status |
|---|---|---|
| FR-02 | PDF page import | Not implemented; PNG/JPG import and calibration exist |
| FR-21 | 3D visualisation | Removed (ADR-0022) |
| FR-28 | GUI latency COULD target | Implemented and measured; five repetitions below 100 ms on 2026-12-06 |

## 4. Documented limitations carried into v1.1

- The original floor-plan photo is absent; the map is demo data and remains a draft.
- The map is not formally approved; calibration uses one reference.
- High-resource coverage stops at the centre-target policy ceiling (96.07%
  achievable for BFS/UCS on this map), not at 100%.
- IDDFS exhausts the 20,000-expansion budget on the 93-deep point-to-point
  scenario and reports `node_budget_exceeded`.
- DFS can exhaust the battery mid-route because its routes are long; this is
  recorded as `battery_depleted`, not hidden.
- The usability session and the presentation-machine clean-install record are
  human actions that remain open.
- Battery, lifetime and energy are simulation assumptions, not appliance
  measurements.

## 5. What would close the remaining gaps

1. Instructor disposition on AC-06/FR-21 using
   `reports/qa/instructor_ac06_disposition.md`; restore the requirement or
   record an approved scope change.
2. Map owner sign-off and, if possible, the original source photo.
3. Human usability session and a completed clean-install record on the
   presentation machine.
4. A second calibration reference and a disc-aware coverage target policy, if a
   future version is authorised.

Until 1–3 are recorded, the release may be distributed as a documented
candidate with known noncompliance, but not as full SRS v1.0 compliance.
