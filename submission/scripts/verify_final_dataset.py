"""Verify the final dataset, its hashes, run identities and published tables."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analytics.records import load_run_record

DATASET = ROOT / "data" / "experiments" / "final"
TABLES = ROOT / "reports" / "final" / "tables"


def sha256_file(path: Path) -> str:
    """Return the lowercase SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    """Return a non-zero exit status when any integrity check fails."""
    failures: list[str] = []
    manifest = json.loads((DATASET / "final_manifest.json").read_text(encoding="utf-8"))

    for item in manifest["files"]:
        path = DATASET / item["path"]
        if not path.exists():
            failures.append(f"missing dataset file: {item['path']}")
            continue
        if path.stat().st_size != item["bytes"]:
            failures.append(f"size mismatch: {item['path']}")
        if sha256_file(path) != item["sha256"]:
            failures.append(f"sha256 mismatch: {item['path']}")

    records = {}
    for path in sorted(DATASET.glob("run_*.json")):
        try:
            record = load_run_record(path)
        except Exception as exc:  # noqa: BLE001 -- report every broken record, keep scanning
            failures.append(f"invalid run record {path.name}: {exc}")
            continue
        records[path.name] = record
        if record["map"]["sha256"] != manifest["map_sha256"]:
            failures.append(f"map hash mismatch in {path.name}")

    comparable = ("path_length_steps", "expanded", "generated", "peak_frontier",
                  "repeated_expansions", "search_time_s", "simulated_travel_time_s",
                  "stop_reason", "achievable_coverage_percent", "raw_coverage_percent",
                  "battery_consumed_units", "lifetime_consumed_s")
    for row in manifest["rows"]:
        first = row["measured_records"][0]
        record = records.get(first)
        if record is None:
            failures.append(f"table row points to a missing record: {first}")
            continue
        metrics = record["metrics"]
        for key in comparable:
            if row.get(key) != metrics.get(key):
                failures.append(f"{row['case']}/{row['algorithm']}: {key} differs from stored record")
        if row["mode"] == "point_to_point":
            search = record["raw_results"]["search_results"][0]
            if row["found"] != search["found"]:
                failures.append(f"{row['case']}/{row['algorithm']}: found differs from stored record")

    published = list(csv.DictReader((TABLES / "all_cases.csv").open(encoding="utf-8-sig")))
    if len(published) != len(manifest["rows"]):
        failures.append("all_cases.csv row count differs from the manifest")
    for csv_row, manifest_row in zip(sorted(published, key=lambda r: (r["case"], r["algorithm"])),
                                     sorted(manifest["rows"], key=lambda r: (r["case"], r["algorithm"]))):
        for key in ("case", "algorithm", "stop_reason"):
            if str(csv_row[key]) != str(manifest_row[key]):
                failures.append(f"CSV {key} differs for {manifest_row['case']}/{manifest_row['algorithm']}")

    for chart in manifest["charts"]:
        if not (ROOT / "reports" / "final" / "charts" / chart).exists():
            failures.append(f"missing chart: {chart}")

    for item in failures:
        print(f"FAIL {item}")
    print(f"RESULT {'FAIL' if failures else 'PASS'} — {len(records)} records, "
          f"{len(manifest['files'])} files, {len(manifest['rows'])} table rows")
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
