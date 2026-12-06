# P10 — Documentation, Demo & Final Delivery report

Date: 2026-12-06. Report format per Shared Context §8.5. This report records
the final delivery state of the Smart Vacuum Cleaner simulation. Numbers below
are traceable to stored run records or tests; no number is stated that is not
backed by `data/experiments/final/`, `reports/qa/` or a test transcript.

## 1. Scope executed

All twenty P10 deliverables (P10.01–P10.20) were executed or explicitly
recorded as partial. The submission package, release archive, documentation
set, demonstration scenario and acceptance gate evidence are in place. The
release remains a documented candidate because AC-06, map approval and two
human records are open; those are stated as FAIL/PENDING rather than hidden.

## 2. Gate verification summary

| Gate | Result | Evidence |
|---|---|---|
| Full test suite | **PASS** | `python -m pytest -q` → 105 passed in 81.60 s |
| Targeted coverage (≥85%) | **PASS** | 86 passed, 87.89% |
| Lint | **PASS** | `ruff check src tests scripts` → All checks passed |
| Smoke test | **PASS** | 12/12 |
| Package portability / required assets | **PASS** | `scripts/verify_package.py` |
| Responsiveness (5 repetitions) | **PASS** | 5/5, max GUI timer gap 29.93 ms (limit 100 ms) |
| Final dataset integrity | **PASS** | `scripts/verify_final_dataset.py` (48 records, 97 files, 24 rows) |
| Performance matrix (NFR-04/NFR-11) | **PASS** | `reports/qa/performance_matrix.csv` / `.json` |
| Clean-folder archive verification | **PASS** | `dist/smart_vacuum_v1.0.0_source.zip` extracted and verified |

## 3. P10 deliverable status

| ID | Deliverable | Result | Evidence / location |
|---:|---|---|---|
| P10.01 | README install/launch/test/troubleshoot | PASS | `README.md` |
| P10.02 | Architecture and module responsibilities | PASS | `docs/architecture.md`, module table |
| P10.03 | Map preparation, calibration, limitations | PASS | `docs/map_preparation.md` |
| P10.04 | Robot model and equations | PASS | `docs/robot_model.md` |
| P10.05 | Algorithm behaviour | PASS | `docs/algorithms.md` |
| P10.06 | Coverage policy and denominator | PASS | `docs/coverage_policy.md` |
| P10.07 | Metrics, protocol, fairness | PASS | `docs/experiment_protocol.md`, `docs/metrics.md` |
| P10.08 | Test strategy and outcomes | PASS | `docs/test_report.md` |
| P10.09 | SRS updates / deviations | PASS | `docs/SRS_v1.1_deviations.md` |
| P10.10 | User guide with screenshots | PASS | `docs/user_guide.md` |
| P10.11 | Technical report and diagrams | PASS | `docs/technical_report.md`, `.pdf` (10 pages), `docs/img/architecture.png` |
| P10.12 | Experiment dataset and tables/charts | PASS | `data/experiments/final/`, `reports/final/` |
| P10.13 | Demo scenario with fixed settings | PASS | `demo/scenario.json` |
| P10.14 | Presentation slides outline | PARTIAL | `docs/presentation_outline.md`; no `.pptx` (deliberate, team decision) |
| P10.15 | Demo script and expected outcomes | PASS | `docs/demo_script.md` |
| P10.16 | Backup screenshots/video | PARTIAL | Screenshots in `docs/img/`; video is a human action; shot list in `docs/demo/shot_list.md` |
| P10.17 | Required files and portable paths | PASS | `scripts/verify_package.py` |
| P10.18 | Release tag and source archive | PARTIAL | Archive + SHA-256 built; git tag withheld (AC-06 open) |
| P10.19 | Full rehearsal on presentation machine | PENDING | `docs/rehearsal_checklist.md`; human action |
| P10.20 | Deliver source, docs, assets, reports, evidence, presentation | PASS | `submission/` package + `submission/README.md` |

## 4. Final measured results (traceable)

### Point-to-point (department map, 93 steps)
| Algorithm | Steps | Expanded | Generated | Planner median (s) | Status |
|---|---:|---:|---:|---:|---|
| BFS | 93 | 5,171 | 5,171 | 0.0807 | mission_complete |
| UCS | 93 | 5,171 | 5,171 | 0.0895 | mission_complete |
| Greedy | 93 | 219 | 219 | 0.0040 | mission_complete |
| A* | 93 | 633 | 633 | 0.0113 | mission_complete |
| DFS | 1,179 planned / 1,038 executed | 5,171 | 5,171 | 0.0226 | battery_depleted |
| IDDFS | 93 | 20,000 (budget) | 20,000 | 0.4113 | node_budget_exceeded |

### Coverage
| Case | BFS | Greedy | A* | IDDFS | DFS |
|---|---:|---:|---:|---:|---:|
| High-resource (achievable %) | 96.07 | 96.56 | 96.18 | 91.04 | 63.75 (battery_depleted, 17,612 steps) |
| Battery-limited (achievable %) | 2.95 | 2.95 | 2.95 | 2.95 | 2.95 |
| Lifetime-limited (achievable %) | 8.46 | 8.46 | 8.46 | 8.46 | 8.99 |

Denominators: 10,178 raw cleanable cells, 9,365 achievable, 813 structurally uncoverable.
High-resource coverage stops at ~96% achievable because the centre-based target
policy cannot select every disc-cleanable cell. This is a documented limitation,
not a defect.

## 5. Known noncompliance and open items

- **AC-06 (MUST) unmet.** 3D visualisation removed under ADR-0022. No 3D view
  is delivered. Instructor disposition pending via
  `reports/qa/instructor_ac06_disposition.md`. Not marked passed.
- **Map approval.** `department_v1` is a draft (metadata `1.0-draft`); source
  photo absent; single calibration reference. Not formally approved.
- **Human actions open.** Usability session (`docs/p6_manual_check.md`,
  `docs/usability_test.md`) and presentation-machine clean install
  (`reports/qa/presentation_machine_install_record.md`) are not recorded.
- **Backup demo video** not recorded; shot list provided.
- **FR-02 (PDF page import)** not implemented (SHOULD).
- **IDDFS** exhausts its 20,000-expansion budget on the 93-deep route.
- **DFS** can exhaust the battery mid-route; recorded, not hidden.
- Simulated battery/lifetime values are model assumptions, not physical
  measurements.

## 6. Filled release checklist (Roadmap §9)

See `submission/ROADMAP_RELEASE_CHECKLIST.md` for the full table. Summary:

| # | Roadmap line | Result |
|---:|---|---|
| 1 | Final map approved, calibrated, versioned | **FAIL** (draft, not approved) |
| 2 | All six algorithms implemented, documented, tested | **PASS** |
| 3 | Independent battery and operational lifetime | **PASS** |
| 4 | Collision-safe movement and resource updates | **PASS** |
| 5 | Search expansion separated from route execution | **PASS** |
| 6 | Coverage strategy and denominator documented | **PASS** |
| 7 | 2D and 3D use the same simulation state | **FAIL** (no 3D; AC-06 unmet) |
| 8 | Per-run and comparative metrics correct and reproducible | **PASS** |
| 9 | PDF/CSV reports generated and checked | **PASS** |
| 10 | All SRS MUST linked to passing tests | **FAIL** (AC-06 only) |
| 11 | README, user guide, technical report, presentation complete | **PASS** |
| 12 | Offline run on demonstration machine | **PARTIAL** (core verified; machine record pending) |
| 13 | Backup demo recording/screenshots | **PARTIAL** (screenshots; video pending) |
| 14 | Known limitations and future work stated honestly | **PASS** |

PASS: 8, FAIL: 3, PARTIAL: 2 (of 14).

## 7. Deliverables produced

- Documentation: `docs/*.md`, `docs/*.pdf`, `docs/img/architecture.png`,
  `docs/adr/`, `docs/map_spec/`.
- Dataset: `data/experiments/final/` (48 records, 97 files, 72.3 MB) and
  `reports/final/` (tables, charts, PDFs).
- Scenario: `demo/scenario.json`, `docs/demo/shot_list.md`.
- Release: `dist/smart_vacuum_v1.0.0_source.zip` (27.3 MB) and
  `dist/smart_vacuum_v1.0.0_source.zip.sha256`
  (`b5ed52a6c5d7111619a0a9236b8f52c987c1276d05f4cb4369a1606b525c422c`).
- Handover package: `submission/` (717 files, 101.5 MB) with
  `submission/README.md` and `submission/ROADMAP_RELEASE_CHECKLIST.md`.
- Release notes: `docs/release_notes_v1.0.0.md`.

## 8. Release decision

The reproducible technical criteria pass, but three Roadmap §9 lines are FAIL
(map approval, 2D/3D consistency, MUST coverage) and two are PARTIAL (demo
machine, backup recording). The git tag `v1.0.0` is therefore **withheld**;
create it only after the AC-06 disposition and the human evidence are attached:

```powershell
python scripts\make_release.py --version 1.0.0 --tag
```

This package must not be described as fully compliant with SRS v1.0.
