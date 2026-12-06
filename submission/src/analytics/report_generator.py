"""Compatibility exports; report generation lives in :mod:`src.reporting`."""
from src.reporting.report_generator import (
    CSV_COLUMNS,
    export_metrics_csv,
    factual_interpretation,
    generate_comparison_pdf,
    generate_run_pdf,
    guard_interpretation,
)

__all__ = [
    "CSV_COLUMNS",
    "export_metrics_csv",
    "factual_interpretation",
    "generate_comparison_pdf",
    "generate_run_pdf",
    "guard_interpretation",
]
