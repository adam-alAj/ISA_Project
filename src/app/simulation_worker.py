"""QThread wrapper that keeps planning and simulation off the GUI thread."""
import logging
import sys
import threading
import time

from PySide6.QtCore import QThread, Signal

logger = logging.getLogger(__name__)

# Python search and coverage run in a QThread but still share the interpreter
# GIL with Qt's GUI thread. A 100 µs switch interval was the first tested
# setting to keep the measured visible-map timer gap below the 100 ms gate.
_RESPONSIVE_SWITCH_INTERVAL_S = 0.0001
_switch_interval_lock = threading.Lock()
_active_simulation_workers = 0
_original_switch_interval: float | None = None


def _enter_responsive_scheduling() -> tuple[float, float]:
    """Temporarily yield the GIL more often while simulation workers run."""
    global _active_simulation_workers, _original_switch_interval
    with _switch_interval_lock:
        if _active_simulation_workers == 0:
            _original_switch_interval = sys.getswitchinterval()
            sys.setswitchinterval(min(_original_switch_interval, _RESPONSIVE_SWITCH_INTERVAL_S))
        _active_simulation_workers += 1
        return _original_switch_interval or sys.getswitchinterval(), sys.getswitchinterval()


def _leave_responsive_scheduling() -> None:
    """Restore the interpreter setting after the last concurrent worker exits."""
    global _active_simulation_workers, _original_switch_interval
    with _switch_interval_lock:
        _active_simulation_workers -= 1
        if _active_simulation_workers == 0 and _original_switch_interval is not None:
            sys.setswitchinterval(_original_switch_interval)
            _original_switch_interval = None


class SimulationWorker(QThread):
    finished_result = Signal(object)
    failed = Signal(str)
    record_saved = Signal(str)
    record_failed = Signal(str)

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.cancel_event = threading.Event()
        self.diagnostics: dict[str, float | int] = {}
        self.native_thread_id: int | None = None

    def request_cancel(self) -> None:
        """Request cancellation before or during domain-controller setup."""
        logger.info("Simulation cancellation requested at %.6f", time.monotonic())
        self.cancel_event.set()
        coverage = getattr(self.controller, "coverage_controller", None)
        if coverage is None and callable(getattr(self.controller, "cancel", None)):
            coverage = self.controller
        if coverage is not None:
            coverage.cancel()

    def run(self):
        self.native_thread_id = threading.get_native_id()
        wall_started = time.perf_counter()
        cpu_started = time.thread_time()
        original_switch_interval_s, switch_interval_s = _enter_responsive_scheduling()
        logger.info("Simulation worker entered at %.6f", time.monotonic(), extra={
            "native_thread_id": self.native_thread_id,
            "gil_switch_interval_s": switch_interval_s,
        })
        try:
            if hasattr(self.controller, "coverage_controller"):
                result = self.controller.run(cancel_event=self.cancel_event)
            else:
                result = self.controller.run()
            persist_cpu_started = time.thread_time()
            persist_wall_started = time.perf_counter()
            try:
                path = self.controller.record_completed_run(result)
                self.record_saved.emit(str(path))
            except Exception as exc:  # noqa: BLE001 -- persistence adapters may raise different I/O errors
                self.record_failed.emit(f"{type(exc).__name__}: {exc}")
            persist_wall_s = time.perf_counter() - persist_wall_started
            persist_cpu_s = time.thread_time() - persist_cpu_started
            self.diagnostics.update({"persist_wall_s": persist_wall_s, "persist_cpu_s": persist_cpu_s})
            self.finished_result.emit(result)
        except Exception as exc:
            logger.exception("Simulation worker failed")
            self.failed.emit(f"{type(exc).__name__}: {exc}")
        finally:
            self.diagnostics.update({
                "wall_s": time.perf_counter() - wall_started,
                "thread_cpu_s": time.thread_time() - cpu_started,
                "native_thread_id": self.native_thread_id or 0,
                "gil_switch_interval_s": switch_interval_s,
                "gil_switch_interval_original_s": original_switch_interval_s,
            })
            logger.info("Simulation worker leaving at %.6f", time.monotonic())
            _leave_responsive_scheduling()
