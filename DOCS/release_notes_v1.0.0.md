# Release notes — Smart Vacuum Cleaner v1.0.0

**Status: documented candidate.** This archive is reproducible and tested, but
it is not a claim of full SRS v1.0 compliance.

| Field | Value |
|---|---|
| Version | 1.0.0 |
| Date | 2026-12-06 |
| Source revision | 5178642ec0ee19fc56935baf51b799eb825bacc9 |
| Archive | `smart_vacuum_v1.0.0_source.zip` |
| SHA-256 | `b5ed52a6c5d7111619a0a9236b8f52c987c1276d05f4cb4369a1606b525c422c` |

## What is included

Source, tests, map bundle, final experiment dataset with hashes, reports,
documentation set, technical report PDF, demonstration scenario and release
checklists.

## Verification

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
python scripts\verify_final_dataset.py
python scripts\verify_package.py
```

Expected: 105 passed; dataset PASS; package PASS.

## Known noncompliance

- **AC-06 (MUST) is unmet.** 3D visualisation is removed under ADR-0022 and
  awaits instructor acknowledgement. It is not marked passed.
- The map is a draft, not formally approved; the source photo is absent and
  calibration uses one reference.
- The human usability session and presentation-machine clean install are not
  recorded.
- FR-02 (PDF import) is a SHOULD and is not implemented.
- High-resource coverage stops at ~96% achievable because of the centre-based
  target policy.

The `v1.0.0` git tag is deliberately **not** created by default. Create it
only after the AC-06 disposition and the human evidence are attached:

```powershell
python scripts\make_release.py --version 1.0.0 --tag
```
