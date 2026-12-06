"""Regenerate the final experiment dataset from the department map.

Writes schema-validated run records, a per-case timing protocol, CSV tables,
comparison PDFs and charts. Every published number in the P10 documentation is
sourced from the files this script writes.

Usage:
    python scripts/run_final_experiments.py

The dataset is deterministic except for measured wall-clock time: fixed seed,
fixed map, fixed start, fixed robot model, fixed target policy and neighbour
order. Run records carry the stable configuration identity; timestamps only
affect file names.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
from dataclasses import asdict, replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import platform

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analytics.benchmark import benchmark_repetitions
from src.analytics.records import load_run_record, machine_info, software_versions
from src.app.app_controller import AppController
from src.reporting.report_generator import generate_comparison_pdf, generate_run_pdf

MAP_DIR = ROOT / "data" / "maps" / "department_v1"
OUTPUT = ROOT / "data" / "experiments" / "final"
REPORTS = ROOT / "reports" / "final"
ALGORITHMS = ("bfs", "dfs", "ucs", "greedy", "astar", "iddfs")
SEED = 17
START = (118, 54)
GOAL = (119, 110)  # docs/map_spec/demo_goals.csv -> deepest_room (R7b)

# Each case fixes the complete experiment configuration. Coverage profiles are
# separate populations and are never mixed with point-to-point rows.
CASES = (
    {
        "case": "p2p_deepest",
        "mode": "point_to_point",
        "goal": GOAL,
        "battery_capacity_units": 100.0,
        "operational_lifetime_s": 1800.0,
        "measured_repetitions": 5,
        "purpose": "Six planners from S to the deepest room (R7b) on one map.",
    },
    {
        "case": "coverage_battery_limited",
        "mode": "coverage",
        "goal": None,
        "battery_capacity_units": 10.0,
        "operational_lifetime_s": 1800.0,
        "measured_repetitions": 1,
        "purpose": "Partial coverage terminated by battery depletion.",
    },
    {
        "case": "coverage_lifetime_limited",
        "mode": "coverage",
        "goal": None,
        "battery_capacity_units": 1000.0,
        "operational_lifetime_s": 120.0,
        "measured_repetitions": 1,
        "purpose": "Partial coverage terminated by operational lifetime expiry.",
    },
    {
        "case": "coverage_high_resource",
        "mode": "coverage",
        "goal": None,
        "battery_capacity_units": 1000.0,
        "operational_lifetime_s": 7200.0,
        "measured_repetitions": 1,
        "purpose": "Resource-unconstrained coverage; reports the policy's reachable target ceiling.",
    },
)


def sha256_file(path: Path) -> str:
    """Return the lowercase SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fresh_controller(case: dict) -> AppController:
    """Return a loaded controller with the case configuration applied."""
    controller = AppController(data_root=ROOT / "data")
    controller.load_map(MAP_DIR)
    controller.experiments_dir = OUTPUT
    controller.experiment_seed = SEED
    controller.mode = case["mode"]
    config = replace(
        controller.robot_config,
        battery_capacity_units=case["battery_capacity_units"],
        operational_lifetime_s=case["operational_lifetime_s"],
    )
    controller.set_robot_config(**asdict(config))
    if case["mode"] == "point_to_point" and not controller.set_goal(case["goal"]):
        raise RuntimeError(f"goal {case['goal']} is not traversable on the department map")
    return controller


def run_case(case: dict, algorithm: str) -> dict:
    """Run one case/algorithm pair and persist its measured record(s)."""
    measured_records: list[Path] = []
    planner_samples: list[float] = []
    warmup = None
    discard_first = case["mode"] == "point_to_point"

    def once(seed: int) -> tuple[object, float]:
        nonlocal warmup
        controller = fresh_controller(case)
        controller.algorithm = algorithm
        result = controller.run()
        planner_s = (float(result.planner_wall_time_s) if case["mode"] == "coverage"
                     else float(result.execution_time_s))
        if discard_first and warmup is None:
            warmup = planner_s
        else:
            planner_samples.append(planner_s)
            measured_records.append(controller.record_completed_run(result))
        return result, planner_s

    if case["mode"] == "point_to_point":
        benchmark = benchmark_repetitions(once, repetitions=case["measured_repetitions"], seed=SEED)
        summary = {key: benchmark[key] for key in
                   ("seed", "warmup_seconds_discarded", "repetitions", "samples_s",
                    "median_s", "q1_s", "q3_s", "iqr_s", "machine")}
    else:
        # A coverage mission is deterministic and already call-by-call summed by
        # the controller; repeating a 20 s mission five times would add no
        # statistical value. The single mission total is reported as such and is
        # never presented as a five-repetition median.
        once(SEED)
        sample = planner_samples[0] if planner_samples else 0.0
        summary = {"seed": SEED, "warmup_seconds_discarded": None, "repetitions": 1,
                   "samples_s": [sample], "median_s": sample, "q1_s": sample, "q3_s": sample,
                   "iqr_s": 0.0, "machine": machine_info(),
                   "note": "single deterministic coverage mission; planner total over all target calls"}

    records = [load_run_record(path) for path in measured_records]
    metrics = records[0]["metrics"]
    search_rows = records[0]["raw_results"].get("search_results") or []
    found = search_rows[0]["found"] if search_rows else None
    row = {
        "case": case["case"],
        "mode": case["mode"],
        "algorithm": algorithm,
        "seed": SEED,
        "goal": list(case["goal"]) if case["goal"] else None,
        "battery_capacity_units": case["battery_capacity_units"],
        "operational_lifetime_s": case["operational_lifetime_s"],
        "measured_records": [path.name for path in measured_records],
        "found": found,
        "path_length_steps": metrics.get("path_length_steps"),
        "path_cost": metrics.get("path_cost"),
        "expanded": metrics.get("expanded"),
        "generated": metrics.get("generated"),
        "repeated_expansions": metrics.get("repeated_expansions"),
        "peak_frontier": metrics.get("peak_frontier"),
        "search_time_s": metrics.get("search_time_s"),
        "planner_median_s": summary["median_s"],
        "planner_iqr_s": summary["iqr_s"],
        "simulated_travel_time_s": metrics.get("simulated_travel_time_s"),
        "stop_reason": metrics.get("stop_reason"),
        "achievable_coverage_percent": metrics.get("achievable_coverage_percent"),
        "raw_coverage_percent": metrics.get("raw_coverage_percent"),
        "coverage_denominator_cells": metrics.get("coverage_denominator_cells"),
        "coverage_numerator_cells": metrics.get("coverage_numerator_cells"),
        "unreachable_cell_count": metrics.get("unreachable_cells"),
        "structurally_uncoverable_cell_count": metrics.get("structurally_uncoverable_cells"),
        "battery_consumed_units": metrics.get("battery_consumed_units"),
        "lifetime_consumed_s": metrics.get("lifetime_consumed_s"),
        "steps": metrics.get("executed_steps"),
        "timing_protocol": summary,
    }
    print(f"{case['case']:<26} {algorithm:<7} stop={row['stop_reason']!s:<22} "
          f"planner median={row['planner_median_s']:.4f}s "
          f"cov={row['achievable_coverage_percent']}")
    return row


def write_tables(rows: list[dict]) -> None:
    """Write one CSV per mission mode plus the combined table."""
    tables = REPORTS / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    columns = ("case", "mode", "algorithm", "seed", "found", "path_length_steps", "path_cost",
               "expanded", "generated", "repeated_expansions", "peak_frontier", "search_time_s",
               "planner_median_s", "planner_iqr_s", "simulated_travel_time_s", "stop_reason",
               "achievable_coverage_percent", "raw_coverage_percent", "coverage_denominator_cells",
               "coverage_numerator_cells", "unreachable_cell_count",
               "structurally_uncoverable_cell_count", "battery_consumed_units",
               "lifetime_consumed_s", "steps")
    for name, subset in (("all_cases", rows),
                         ("point_to_point", [row for row in rows if row["mode"] == "point_to_point"]),
                         ("coverage", [row for row in rows if row["mode"] == "coverage"])):
        with (tables / f"{name}.csv").open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(subset)


def write_charts(rows: list[dict]) -> list[str]:
    """Draw the comparison charts used by the report and slides."""
    charts = REPORTS / "charts"
    charts.mkdir(parents=True, exist_ok=True)
    written = []

    p2p = [row for row in rows if row["case"] == "p2p_deepest"]
    if p2p:
        labels = [row["algorithm"].upper() for row in p2p]
        for key, title, filename in (
            ("expanded", "Expanded states (S → R7b, 89-step route)", "p2p_expanded.png"),
            ("planner_median_s", "Planner wall time, median of 5 runs (s)", "p2p_planner_time.png"),
        ):
            values = [row[key] for row in p2p]
            figure, axis = plt.subplots(figsize=(7.2, 3.4), dpi=160)
            axis.bar(labels, values, color="#3f6fd8")
            axis.set_title(title)
            axis.set_ylabel("states" if key == "expanded" else "seconds")
            axis.spines[["top", "right"]].set_visible(False)
            axis.grid(axis="y", alpha=0.25)
            figure.tight_layout()
            path = charts / filename
            figure.savefig(path)
            plt.close(figure)
            written.append(path.name)

    coverage = [row for row in rows if row["mode"] == "coverage"]
    if coverage:
        cases = sorted({row["case"] for row in coverage})
        labels = [row["algorithm"].upper() for row in coverage if row["case"] == cases[0]]
        width = 0.8 / max(len(cases), 1)
        figure, axis = plt.subplots(figsize=(8.0, 3.6), dpi=160)
        for index, case_name in enumerate(cases):
            values = [row["achievable_coverage_percent"] for row in coverage if row["case"] == case_name]
            offsets = [position + index * width - 0.4 + width / 2 for position in range(len(values))]
            axis.bar(offsets, values, width=width, label=case_name)
        axis.set_xticks(range(len(labels)))
        axis.set_xticklabels(labels)
        axis.set_ylim(0, 100)
        axis.set_ylabel("achievable coverage %")
        axis.set_title("Coverage ceiling by resource profile")
        axis.legend(frameon=False, fontsize=8)
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", alpha=0.25)
        figure.tight_layout()
        path = charts / "coverage_by_profile.png"
        figure.savefig(path)
        plt.close(figure)
        written.append(path.name)
    return written


def main() -> None:
    """Regenerate the complete final dataset, tables, charts and manifest."""
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    REPORTS.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)

    rows = []
    for case in CASES:
        for algorithm in ALGORITHMS:
            rows.append(run_case(case, algorithm))

    write_tables(rows)
    charts = write_charts(rows)

    # Regenerate comparison PDFs from the stored records only: the renderer
    # never invokes a planner or recomputes a metric. Each case has its own
    # complete experiment configuration, so cases are never mixed into one
    # comparison (the renderer rejects incomparable runs by design).
    for case in CASES:
        case_rows = [row for row in rows if row["case"] == case["case"]]
        case_records = [load_run_record(OUTPUT / name)
                        for row in case_rows for name in row["measured_records"]]
        if case["measured_repetitions"] >= 5:
            generate_comparison_pdf(case_records, REPORTS / f"comparison_{case['case']}.pdf")
        else:
            # A comparison requires five repetitions per algorithm. Single
            # deterministic coverage missions are published as per-run reports
            # instead of being passed off as a comparison.
            generate_run_pdf(case_records[0], REPORTS / f"run_{case['case']}.pdf")

    files = []
    for pattern in ("*.json", "*.jsonl", "runs.csv"):
        for path in sorted(OUTPUT.glob(pattern)):
            if path.name == "final_manifest.json":
                continue
            files.append({"path": path.name, "bytes": path.stat().st_size,
                          "sha256": sha256_file(path)})
    manifest = {
        "dataset": "final",
        "generated_utc": __import__("datetime").datetime.now(__import__("datetime").UTC).isoformat(),
        "protocol": "docs/experiment_protocol.md",
        "seed": SEED,
        "map": "department_v1 (1.0-draft)",
        "map_sha256": next(load_run_record(path)["map"]["sha256"]
                           for path in sorted(OUTPUT.glob("run_*.json"))),
        "start": list(START),
        "cases": [
            {key: value for key, value in case.items() if key != "measured_repetitions"}
            | {"measured_repetitions": case["measured_repetitions"]}
            for case in CASES
        ],
        "algorithms": list(ALGORITHMS),
        "machine": {**machine_info(), "platform": platform.platform(), "python_version": sys.version},
        "software_versions": software_versions(),
        "rows": rows,
        "charts": charts,
        "tables": ["tables/all_cases.csv", "tables/point_to_point.csv", "tables/coverage.csv"],
        "files": files,
        "notes": [
            "Point-to-point cases discard one warm-up per case/algorithm and persist five measured records.",
            "Coverage cases persist one deterministic record per case/algorithm; coverage is reported separately from point-to-point.",
            "Wall-clock planner time is machine dependent and is not part of run identity.",
            "Coverage percentages always accompany numerator and denominator counts.",
        ],
    }
    (OUTPUT / "final_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    total_bytes = sum(item["bytes"] for item in files)
    print(f"\nWrote {len(rows)} case rows, {len(files)} dataset files ({total_bytes/1e6:.1f} MB), "
          f"3 tables, {len(charts)} charts and 2 comparison PDFs.")
    print(f"Manifest: {OUTPUT / 'final_manifest.json'}")


if __name__ == "__main__":
    main()
