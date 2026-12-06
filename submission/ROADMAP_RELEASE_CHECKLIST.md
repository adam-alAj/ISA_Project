# Roadmap §9 — Final Release Checklist (verified 2026-12-06)

Each line from Roadmap v1.0 §9 is checked against evidence in this package.
`FAIL` and `PARTIAL` are recorded honestly; see `docs/SRS_v1.1_deviations.md`.

| # | Roadmap line | Result | Evidence |
|---:|---|---|---|
| 1 | Final floor-plan map approved, calibrated and versioned | **FAIL** | Versioned as `department_v1` (metadata `1.0-draft`), but not formally approved; source photo absent; one calibration reference (`docs/map_preparation.md` §1, §3) |
| 2 | All six algorithms implemented, documented and tested | **PASS** | `docs/algorithms.md`; `tests/algorithms/test_search.py`; final dataset has 24 case rows |
| 3 | Robot has independent battery and operational lifetime | **PASS** | `tests/robot/test_robot.py::test_resource_limits_are_independent_and_battery_precedes_lifetime`; `docs/robot_model.md` |
| 4 | Movement collision-safe and resource updates correct | **PASS** | `test_invalid_moves_are_atomic_and_reasoned`; `test_ten_thousand_seeded_move_attempts_preserve_invariants` |
| 5 | Search expansion separated from route execution | **PASS** | `test_planning_preserves_robot_snapshot_for_each_algorithm`; `docs/metrics.md` |
| 6 | Coverage strategy and denominator documented | **PASS** | `docs/coverage_policy.md`; denominator 10,178 raw / 9,365 achievable in every record |
| 7 | 2D and 3D visualisations use the same simulation state | **FAIL** | No 3D view (ADR-0022); 2D consumes the frozen event/snapshot contract (`docs/architecture.md` §4). AC-06 unmet |
| 8 | Per-run and comparative metrics correct and reproducible | **PASS** | `scripts/run_final_experiments.py`; `scripts/verify_final_dataset.py` PASS (48 records) |
| 9 | PDF/CSV reports generated and checked | **PASS** | `reports/final/*.pdf`, `reports/final/tables/*.csv`; `test_pdf_and_csv_reproduce_record_values` |
| 10 | All SRS MUST requirements linked to passing tests | **FAIL** | `docs/traceability_matrix.csv`: AC-06 is the only MUST without a passing test |
| 11 | README, user guide, technical report and presentation complete | **PASS** | `README.md`, `docs/user_guide.md`, `docs/technical_report.pdf` (10 pages), `docs/presentation_outline.md` |
| 12 | Project runs offline on the demonstration machine | **PARTIAL** | Offline core verified by `test_core_map_run_record_and_reports_work_without_network`; presentation-machine record is a HUMAN ACTION (`reports/qa/presentation_machine_install_record.md` blank) |
| 13 | Backup demo recording/screenshots available | **PARTIAL** | Screenshots in `docs/img/` and `docs/img/p6_e2e/`; video recording is a HUMAN ACTION (`docs/rehearsal_checklist.md` §C) |
| 14 | Known limitations and future work stated honestly | **PASS** | `docs/technical_report.md` §10–11; `docs/known_issues.md`; `docs/SRS_v1.1_deviations.md` |

## Summary

- PASS: 8 lines
- FAIL: 3 lines (map approval, 2D/3D consistency, MUST coverage)
- PARTIAL: 2 lines (offline on demonstration machine, backup recording)
- Blocking issues: AC-06 disposition; map approval; human install/usability evidence.

This package must not be described as fully compliant with SRS v1.0.
