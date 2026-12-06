"""Assemble the submission package and write its index and release checklist."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"

COPY_DIRS = ("src", "tests", "scripts", "schemas", "demo", "assets", "docs")
COPY_FILES = ("README.md", "CHANGELOG.md", "CONTRIBUTING.md", "requirements.txt", "main.py")
COPY_DATA = ("data/maps", "data/experiments/final")
COPY_REPORTS = ("reports/final", "reports/qa")
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".ruff_cache",
                                "coverage_html", "_*.txt", "*.tmp")

CHECKLIST = """# Roadmap §9 — Final Release Checklist (verified 2026-12-06)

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
"""

INDEX = """# Submission package — Smart Vacuum Cleaner v1.0.0 (documented candidate)

Start with `README.md`, then `docs/index.md`. This index describes what is in
the package and how to verify it.

## Contents

| Folder | Contents |
|---|---|
| `src/`, `main.py` | Application and UI-free domain core |
| `tests/` | 105 automated tests (unit, contract, integration, UI) |
| `data/maps/department_v1/` | Occupancy grid, metadata, preview and spec |
| `data/experiments/final/` | 48 run records, event sidecars, `runs.csv`, manifest with SHA-256 |
| `reports/final/` | Tables, charts, per-case comparison/run PDFs |
| `reports/qa/` | Test, performance, acceptance and gate evidence, including logs |
| `docs/` | Requirements records, architecture, guides, report PDF, ADRs, demo material |
| `demo/scenario.json` | Fixed demonstration scenario and expected values |
| `schemas/` | Versioned run-record JSON Schema |
| `scripts/` | Build, dataset, verification, release and demonstration tools |
| `assets/` | Brand icons and floor-plan source folder |

## Verify this package (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python scripts\\smoke_test.py
python -m pytest -q
python scripts\\verify_final_dataset.py
python scripts\\verify_package.py
python main.py
```

Expected: smoke test 12/12; 105 passed; dataset PASS (48 records, 97 files,
24 rows); package PASS; the application opens on Project Home.

## Release status

- Version: 1.0.0 (documented candidate)
- Commit/tag: recorded in `RELEASE_NOTES.md`
- Known noncompliance: AC-06 (3D) unmet under ADR-0022; map approval and human
  install/usability records open.
- See `ROADMAP_RELEASE_CHECKLIST.md` for the line-by-line result.

## Demonstration

Open the app, load the department map, then follow `docs/demo_script.md`
(8–10 minutes). Expected values are in `demo/scenario.json` and
`reports/final/tables/`.
"""


def main() -> int:
    """Rebuild submission/ from the repository and write its indexes."""
    if SUBMISSION.exists():
        shutil.rmtree(SUBMISSION)
    SUBMISSION.mkdir(parents=True)
    for name in COPY_DIRS:
        source = ROOT / name
        if source.exists():
            shutil.copytree(source, SUBMISSION / name, ignore=IGNORE)
    for name in COPY_FILES:
        source = ROOT / name
        if source.exists():
            shutil.copy2(source, SUBMISSION / name)
    for name in COPY_DATA + COPY_REPORTS:
        source = ROOT / name
        if source.exists():
            target = SUBMISSION / name
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target, ignore=IGNORE)
    (SUBMISSION / "README.md").write_text(INDEX, encoding="utf-8")
    (SUBMISSION / "ROADMAP_RELEASE_CHECKLIST.md").write_text(CHECKLIST, encoding="utf-8")
    total = sum(path.stat().st_size for path in SUBMISSION.rglob("*") if path.is_file())
    count = sum(1 for path in SUBMISSION.rglob("*") if path.is_file())
    print(f"Submission package: {count} files, {total / 1e6:.1f} MB -> {SUBMISSION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
