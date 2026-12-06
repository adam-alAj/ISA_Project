"""Run the reproducible P9 algorithm × mission-mode performance matrix."""

from __future__ import annotations

import csv
import json
import platform
import statistics
import sys
import tempfile
import time
import tracemalloc
from dataclasses import asdict, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.algorithms.registry import REGISTRY
from src.analytics.benchmark import benchmark_repetitions
from src.analytics.metrics import summarize_timings
from src.analytics.records import machine_info
from src.app.app_controller import AppController

MAP_DIR = ROOT / "data" / "maps" / "department_v1"
GOAL = (119, 110)  # deepest_room in docs/map_spec/demo_goals.csv
SEED = 0
REPETITIONS = 5
COVERAGE_BATTERY_UNITS = 10.0


def execute_case(algorithm: str, mode: str, *, trace_memory: bool = False) -> tuple[dict, float, int | None]:
    """Run one fresh, identical-config scenario and return raw measurements."""
    with tempfile.TemporaryDirectory(prefix="smart-vacuum-p9-") as temp_dir:
        controller = AppController(data_root=Path(temp_dir) / "data")
        controller.load_map(MAP_DIR)
        controller.algorithm = algorithm
        controller.mode = mode
        controller.experiment_seed = SEED
        if mode == "coverage":
            config = replace(controller.robot_config, battery_capacity_units=COVERAGE_BATTERY_UNITS)
            controller.set_robot_config(**asdict(config))
        elif not controller.set_goal(GOAL):
            raise RuntimeError(f"benchmark goal {GOAL} is invalid on the department map")

        if trace_memory:
            tracemalloc.start()
        started = time.perf_counter()
        result = controller.run()
        run_wall_s = time.perf_counter() - started
        peak_bytes = tracemalloc.get_traced_memory()[1] if trace_memory else None
        if trace_memory:
            tracemalloc.stop()

        if mode == "coverage":
            planner_wall_s = float(result.planner_wall_time_s)
            iterations = int(result.iterations)
            stop_reason = result.stop_reason.value
            coverage_percent = float(result.coverage_percent)
        else:
            planner_wall_s = float(result.execution_time_s)
            iterations = None
            stop_reason = result.termination_reason.value
            coverage_percent = None
        details = {
            "run_wall_s": run_wall_s,
            "planner_wall_s": planner_wall_s,
            "stop_reason": stop_reason,
            "coverage_iterations": iterations,
            "coverage_percent": coverage_percent,
            "peak_traced_bytes": peak_bytes,
        }
        return details, run_wall_s, peak_bytes


def main() -> None:
    output_dir = ROOT / "reports" / "qa"
    output_dir.mkdir(parents=True, exist_ok=True)
    summaries = []
    raw_cases = []

    for mode in ("point_to_point", "coverage"):
        for algorithm in REGISTRY:
            benchmark = benchmark_repetitions(
                lambda _seed, algo=algorithm, mission=mode: (
                    (details := execute_case(algo, mission))[0], details[1]
                ),
                repetitions=REPETITIONS,
                seed=SEED,
            )
            timed_rows = benchmark.pop("raw_results")
            runtime_samples = [float(row["run_wall_s"]) for row in timed_rows]
            planner_samples = [float(row["planner_wall_s"]) for row in timed_rows]

            memory_rows = [execute_case(algorithm, mode, trace_memory=True)[0]
                           for _ in range(REPETITIONS)]
            memory_samples = [int(row["peak_traced_bytes"]) for row in memory_rows]
            memory_quartiles = statistics.quantiles(memory_samples, n=4, method="inclusive")
            planner_summary = summarize_timings(planner_samples)
            summary = {
                "algorithm": algorithm,
                "mode": mode,
                "seed": SEED,
                "map": "department_v1",
                "map_rows": 127,
                "map_cols": 120,
                "cell_m": 0.10,
                "start": [118, 54],
                "goal": list(GOAL) if mode == "point_to_point" else None,
                "coverage_battery_units": COVERAGE_BATTERY_UNITS if mode == "coverage" else None,
                "warmup_wall_s_discarded": benchmark["warmup_seconds_discarded"],
                "runtime": summarize_timings(runtime_samples),
                "planner": planner_summary,
                "peak_traced_bytes": {
                    "repetitions": len(memory_samples),
                    "median": statistics.median(memory_samples),
                    "q1": memory_quartiles[0],
                    "q3": memory_quartiles[2],
                    "iqr": memory_quartiles[2] - memory_quartiles[0],
                },
            }
            summaries.append(summary)
            raw_cases.append({
                **summary,
                "runtime_samples": timed_rows,
                "memory_samples": memory_rows,
            })
            print(f"{mode},{algorithm}: runtime median={summary['runtime']['median_s']:.4f}s "
                  f"IQR={summary['runtime']['iqr_s']:.4f}s; "
                  f"planner median={planner_summary['median_s']:.4f}s; "
                  f"peak traced median={summary['peak_traced_bytes']['median']} B")

    document = {
        "protocol": "P9 real-department algorithm × mission-mode matrix",
        "timing": "one warm-up discarded; five run-wall samples per case, measured without tracemalloc",
        "planner_timing": "planner-internal execution time, aggregated for coverage",
        "memory": "five separate tracemalloc runs per case; peak during controller.run()",
        "coverage_note": "battery-limited partial coverage at 10.0 abstract units; not full-floor completion",
        "fixed_seed": SEED,
        "machine": {**machine_info(), "platform": platform.platform(),
                    "processor": platform.processor(), "python_version": sys.version},
        "repetitions": REPETITIONS,
        "cases": raw_cases,
    }
    json_path = output_dir / "performance_matrix.json"
    json_path.write_text(json.dumps(document, indent=2), encoding="utf-8")
    csv_path = output_dir / "performance_matrix.csv"
    columns = ("algorithm", "mode", "run_median_s", "run_q1_s", "run_q3_s", "run_iqr_s",
               "planner_median_s", "planner_iqr_s", "peak_traced_median_bytes",
               "peak_traced_q1_bytes", "peak_traced_q3_bytes", "peak_traced_iqr_bytes",
               "repetitions", "coverage_battery_units")
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in summaries:
            writer.writerow({
                "algorithm": row["algorithm"], "mode": row["mode"],
                "run_median_s": row["runtime"]["median_s"],
                "run_q1_s": row["runtime"]["q1_s"], "run_q3_s": row["runtime"]["q3_s"],
                "run_iqr_s": row["runtime"]["iqr_s"],
                "planner_median_s": row["planner"]["median_s"],
                "planner_iqr_s": row["planner"]["iqr_s"],
                "peak_traced_median_bytes": row["peak_traced_bytes"]["median"],
                "peak_traced_q1_bytes": row["peak_traced_bytes"]["q1"],
                "peak_traced_q3_bytes": row["peak_traced_bytes"]["q3"],
                "peak_traced_iqr_bytes": row["peak_traced_bytes"]["iqr"],
                "repetitions": REPETITIONS,
                "coverage_battery_units": row["coverage_battery_units"],
            })
    print(f"Wrote {json_path} and {csv_path}")


if __name__ == "__main__":
    main()
