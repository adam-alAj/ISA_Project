"""Regression coverage for complete-event metric extraction in run records."""

from __future__ import annotations

import numpy as np

import src.coverage.controller as coverage_controller_module
from src.analytics.records import load_run_record
from src.app.app_controller import AppController


def test_run_record_metrics_use_complete_event_sink(tmp_path, monkeypatch):
    """A bounded event ring must not truncate persisted run metrics."""
    original_event_log = coverage_controller_module.EventLog

    def truncated_event_log(sink_path=None):
        # Five retained events force the in-memory ring far below the number a
        # real mission emits, while the durable sink still receives every event.
        return original_event_log(capacity=5, sink_path=sink_path)

    monkeypatch.setattr(coverage_controller_module, "EventLog", truncated_event_log)

    controller = AppController(data_root=tmp_path)
    controller.import_grid(np.zeros((15, 15), dtype=np.uint8), cell_m=0.1, version="event-sink-test")
    assert controller.set_start((7, 7))
    controller.mode = "coverage"
    controller.algorithm = "bfs"
    controller.experiment_seed = 3

    result = controller.run()
    record_path = controller.record_completed_run(result)
    record = load_run_record(record_path)

    assert record["event_log"]["event_count"] > 5
    assert record["metrics"]["executed_steps"] == controller.robot.state.step_count
    assert record["metrics"]["cleaned_cells"] == int(controller.robot.cleaning.cleaned.sum())
    assert record["metrics"]["achievable_coverage_percent"] == result.coverage_percent
    # The controller accumulates wall time around each call; the stored metric
    # sums planner-reported durations, so a tiny measurement delta is expected.
    assert abs(record["metrics"]["search_time_s"] - result.planner_wall_time_s) < 0.01
    assert len(record["raw_results"]["search_results"]) > 1
