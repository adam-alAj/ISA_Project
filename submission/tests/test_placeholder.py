"""Smoke check that the repository's user documentation is present."""

from pathlib import Path


def test_project_skeleton_exists() -> None:
    """README instructions are the entry point for setup and use."""
    root = Path(__file__).resolve().parents[1]
    assert (root / "README.md").is_file()
