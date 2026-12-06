# Submission package — Smart Vacuum Cleaner v1.0.0 (documented candidate)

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
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\smoke_test.py
python -m pytest -q
python scripts\verify_final_dataset.py
python scripts\verify_package.py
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
