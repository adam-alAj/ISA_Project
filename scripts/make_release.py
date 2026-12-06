"""Build the versioned source archive, checksum and release notes.

The git tag is intentionally opt-in (`--tag`) because the release still has an
unmet MUST (AC-06) and open human evidence. Run with --tag only after the
instructor disposition and install records are attached.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
EXCLUDE_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache",
                "submission", "dist", "output", ".brud", ".freebuff"}
EXCLUDE_PREFIXES = ("reports/output", "data/experiments/run_", "data/experiments/recent_maps.json")


def included(path: Path) -> bool:
    """Return whether a repository path belongs in the source archive."""
    relative = path.relative_to(ROOT).as_posix()
    if any(part in EXCLUDE_DIRS for part in path.relative_to(ROOT).parts):
        return False
    return not relative.startswith(EXCLUDE_PREFIXES)


def build_archive(version: str) -> Path:
    """Write the source zip and return its path."""
    target = DIST / f"smart_vacuum_v{version}_source.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target.unlink()
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(ROOT.rglob("*")):
            if path.is_file() and included(path):
                archive.write(path, Path(f"smart_vacuum_v{version}") / path.relative_to(ROOT))
    return target


def sha256_file(path: Path) -> str:
    """Return a file's SHA-256 digest."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_clean_extract(archive: Path) -> bool:
    """Extract the archive to a temporary folder and run the package verifier."""
    python = Path(sys.executable).resolve()
    with tempfile.TemporaryDirectory(prefix="smart-vacuum-release-") as temp:
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(temp)
        root = next(Path(temp).iterdir())
        result = subprocess.run([str(python), str(root / "scripts" / "verify_package.py")],
                                cwd=root, capture_output=True, text=True, check=False)
        print(result.stdout.strip())
        if result.returncode != 0:
            print(result.stderr.strip())
        return result.returncode == 0


def revision() -> str:
    """Return the current git revision, or 'unknown' outside git."""
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_notes(version: str, archive: Path, digest: str) -> Path:
    """Write release notes stating the actual gate status."""
    notes = f"""# Release notes — Smart Vacuum Cleaner v{version}

**Status: documented candidate.** This archive is reproducible and tested, but
it is not a claim of full SRS v1.0 compliance.

| Field | Value |
|---|---|
| Version | {version} |
| Date | 2026-12-06 |
| Source revision | {revision()} |
| Archive | `{archive.name}` |
| SHA-256 | `{digest}` |

## What is included

Source, tests, map bundle, final experiment dataset with hashes, reports,
documentation set, technical report PDF, demonstration scenario and release
checklists.

## Verification

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
python scripts\\verify_final_dataset.py
python scripts\\verify_package.py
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

The `v{version}` git tag is deliberately **not** created by default. Create it
only after the AC-06 disposition and the human evidence are attached:

```powershell
python scripts\\make_release.py --version {version} --tag
```
"""
    path = ROOT / "docs" / f"release_notes_v{version}.md"
    path.write_text(notes, encoding="utf-8")
    (DIST / f"release_notes_v{version}.md").write_text(notes, encoding="utf-8")
    return path


def main() -> int:
    """Build the archive, checksum, notes and optionally the git tag."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="1.0.0")
    parser.add_argument("--tag", action="store_true",
                        help="create an annotated git tag (only after the release gate is cleared)")
    args = parser.parse_args()

    archive = build_archive(args.version)
    digest = sha256_file(archive)
    (DIST / f"{archive.name}.sha256").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    notes = write_notes(args.version, archive, digest)
    clean = verify_clean_extract(archive)

    print(f"Archive: {archive} ({archive.stat().st_size / 1e6:.1f} MB)")
    print(f"SHA-256: {digest}")
    print(f"Release notes: {notes}")
    print(f"Clean-folder package verification: {'PASS' if clean else 'FAIL'}")

    if args.tag:
        subprocess.run(["git", "tag", "-a", f"v{args.version}", "-m",
                        f"Smart Vacuum v{args.version} (AC-06 disposition attached)"],
                       cwd=ROOT, check=True)
        print(f"Created git tag v{args.version}")
    else:
        print("Git tag withheld: AC-06 remains unmet and human evidence is open.")
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main())
