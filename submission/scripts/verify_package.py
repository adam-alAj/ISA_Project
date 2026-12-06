"""Verify that the package is complete, portable and free of removed 3D scope.

Runs from any working directory; all paths are resolved from the script
location. Exits non-zero when a check fails.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE_ROOTS = (ROOT / "src", ROOT / "scripts")
FORBIDDEN = re.compile(r"\b(?:ursina|panda3d|simulation_3d|three_d)\b", re.IGNORECASE)
ABSOLUTE = re.compile(r"(?:[A-Za-z]:\\\\|[A-Za-z]:/Users/|/Users/|/home/|\\\\Users\\\\)")

REQUIRED = (
    "main.py",
    "requirements.txt",
    "README.md",
    "CHANGELOG.md",
    "demo/scenario.json",
    "schemas/run_record.schema.json",
    "data/maps/department_v1/map.json",
    "data/maps/department_v1/department_map.npy",
    "data/experiments/final/final_manifest.json",
    "docs/architecture.md",
    "docs/map_preparation.md",
    "docs/robot_model.md",
    "docs/algorithms.md",
    "docs/coverage_policy.md",
    "docs/experiment_protocol.md",
    "docs/test_report.md",
    "docs/SRS_v1.1_deviations.md",
    "docs/user_guide.md",
    "docs/technical_report.md",
    "docs/technical_report.pdf",
    "docs/presentation_outline.md",
    "docs/demo_script.md",
    "docs/rehearsal_checklist.md",
    "reports/final/tables/all_cases.csv",
    "assets/brand/app_icon.ico",
)

# Historical environment notes intentionally quote developer paths; they are
# records, not package configuration, and are excluded from the portability scan.
PORTABILITY_SKIP = {
    ROOT / "scripts" / "verify_package.py",
    ROOT / "scripts" / "check_env.py",
}


def main() -> int:
    """Run every package check and report each failure."""
    failures: list[str] = []
    for relative in REQUIRED:
        if not (ROOT / relative).exists():
            failures.append(f"required file missing: {relative}")

    for path in (ROOT / "src" / "visualization", ROOT / "tests"):
        if path.exists():
            for item in path.rglob("*"):
                if item.is_file() and re.search(r"(?:three_d|simulation_3d)", item.name, re.IGNORECASE):
                    failures.append(f"removed module path remains: {item.relative_to(ROOT)}")

    for code_root in CODE_ROOTS:
        for path in code_root.rglob("*.py"):
            if path.resolve() in {item.resolve() for item in PORTABILITY_SKIP}:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if FORBIDDEN.search(text):
                failures.append(f"removed runtime reference in {path.relative_to(ROOT)}")
            if ABSOLUTE.search(text):
                failures.append(f"absolute path in {path.relative_to(ROOT)}")

    for relative in ("demo/scenario.json", "data/maps/department_v1/map.json",
                     "data/maps/department_v1/map_spec.yaml"):
        path = ROOT / relative
        if path.exists() and ABSOLUTE.search(path.read_text(encoding="utf-8")):
            failures.append(f"absolute path in {relative}")

    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    for package in ("ursina", "panda3d"):
        if package in requirements:
            failures.append(f"removed dependency is still required: {package}")
        elif importlib.util.find_spec(package) is not None:
            # A developer environment may contain unrelated packages. That is
            # not a package defect because no shipped file imports them.
            print(f"NOTE removed dependency is installed but unused: {package}")

    submission = ROOT / "submission"
    if submission.exists():
        for relative in ("README.md", "docs", "src", "data/maps", "reports", "tests"):
            if not (submission / relative).exists():
                failures.append(f"submission package is missing: {relative}")

    for item in failures:
        print(f"FAIL {item}")
    print(f"RESULT {'FAIL' if failures else 'PASS'} — checked {len(REQUIRED)} required entries, "
          f"portability, removed-scope and submission layout")
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
