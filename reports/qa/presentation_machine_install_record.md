# Presentation-machine clean-install and demo record

**Status:** pending human execution. Fill this form on the intended
presentation computer after following only the repository README. Do not
copy results from a developer environment.

## Machine and environment

| Field | Record |
|---|---|
| Operator | |
| Date/time | |
| Windows edition/build | |
| Python version and `where.exe python` / `py --list` output | |
| Repository revision (`git rev-parse HEAD`) | |
| Display/GPU driver | |
| Available disk space | |

## Fresh environment procedure

From a fresh checkout or clean source archive, at the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/smoke_test.py
python -m pytest -q
python main.py
```

If the machine uses Python 3.11, substitute `py -3.11` when creating the venv.
Record the exact command and complete output for any failure. Do not treat a
failed command as a pass or silently skip a dependency.

| Check | Pass/fail | Exact output/log path | Notes |
|---|---|---|---|
| Fresh checkout/archive | | | |
| Supported Python and venv | | | |
| Dependency installation | | | |
| Smoke test | | | |
| Full test suite | | | |
| App opens without display/Qt error | | | |

## Demo workflow

| Step | Pass/fail | Evidence path | Notes |
|---|---|---|---|
| Load department map and confirm dimensions/start | | | |
| Configure battery and lifetime independently | | | |
| Run point-to-point and inspect route/result | | | |
| Run coverage and inspect cleaned cells/coverage | | | |
| Export and open report | | | |
| Confirm no crash, freeze, or Qt worker warning | | | |

Attach screenshots and logs under `reports/qa/evidence/presentation_machine/`.
Record the final source/archive hash and operator confirmation. This record
supports P9.15 only when every required step has actual evidence.
