"""Repeated determinism, offline workflow, and persistence fault evidence."""

from __future__ import annotations

import json
import socket
from pathlib import Path

import numpy as np
import pytest

from src.algorithms.problem import SearchProblem
from src.algorithms.registry import REGISTRY
from src.algorithms.result import SearchOptions
from src.analytics.records import machine_info
from src.app.app_controller import AppController
from src.environment.grid_map import GridMap
from src.reporting.report_generator import export_metrics_csv, generate_run_pdf

ROOT = Path(__file__).resolve().parents[1]
DEPARTMENT_MAP = ROOT / "data" / "maps" / "department_v1"


def test_all_algorithms_repeat_deterministically_three_times() -> None:
    grid = GridMap(np.zeros((7, 7), dtype=np.uint8), cell_m=0.1)
    problem = SearchProblem.from_grid_map(grid, (0, 0), (6, 6))
    options = SearchOptions(max_expansions=2_000, iddfs_max_depth=20, collect_trace=True)

    for search in REGISTRY.values():
        results = [search(problem, options) for _ in range(3)]
        signatures = [
            (result.found, result.path, result.path_length_steps, result.path_cost,
             result.expanded, result.generated, result.peak_frontier,
             result.repeated_expansions, result.termination_reason, result.trace)
            for result in results
        ]
        assert signatures[1:] == signatures[:-1]


def test_core_map_run_record_and_reports_work_without_network(monkeypatch, tmp_path) -> None:
    def deny_network(*_args, **_kwargs):
        raise AssertionError("offline core workflow attempted a network operation")

    monkeypatch.setattr(socket, "socket", deny_network)
    monkeypatch.setattr(socket, "create_connection", deny_network)
    controller = AppController(data_root=tmp_path / "data")
    controller.load_map(DEPARTMENT_MAP)
    assert controller.set_goal((118, 68))
    controller.algorithm = "bfs"
    controller.mode = "point_to_point"
    result = controller.run()
    record_path = controller.record_completed_run(result)
    record = json.loads(record_path.read_text(encoding="utf-8"))

    csv_path = export_metrics_csv([record], tmp_path / "offline.csv")
    pdf_path = generate_run_pdf(record, tmp_path / "offline.pdf")
    assert csv_path.is_file() and pdf_path.is_file()
    assert record["map"]["version"] == "1.0-draft"
    assert machine_info()["python"]


@pytest.mark.parametrize(
    ("document", "message"),
    [
        ('{"schema_version":', "json"),
        ('{"schema_version":99,"kind":"experiment_config"}', "Unsupported"),
    ],
)
def test_invalid_experiment_files_leave_controller_state_unchanged(
    tmp_path, document: str, message: str
) -> None:
    controller = AppController(data_root=tmp_path / "data")
    controller.load_map(DEPARTMENT_MAP)
    before = (controller.map_version, controller.start, controller.algorithm,
              controller.mode, controller.robot_config)
    path = tmp_path / "broken-experiment.json"
    path.write_text(document, encoding="utf-8")

    error = json.JSONDecodeError if message == "json" else ValueError
    with pytest.raises(error):
        controller.load_experiment(path)
    assert (controller.map_version, controller.start, controller.algorithm,
            controller.mode, controller.robot_config) == before


def test_readonly_save_failure_preserves_existing_configuration(monkeypatch, tmp_path) -> None:
    controller = AppController(data_root=tmp_path / "data")
    controller.load_map(DEPARTMENT_MAP)
    target = tmp_path / "readonly" / "experiment.json"
    target.parent.mkdir()
    target.write_text("existing configuration", encoding="utf-8")
    original_write_text = Path.write_text

    def fail_target_write(path: Path, *args, **kwargs):
        if path == target:
            raise PermissionError("simulated read-only destination")
        return original_write_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_target_write)
    with pytest.raises(PermissionError, match="read-only"):
        controller.save_experiment(target)
    assert target.read_text(encoding="utf-8") == "existing configuration"
