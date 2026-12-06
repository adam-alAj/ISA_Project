# Changelog

All notable changes to this project. Versions follow Semantic Versioning; dates
are ISO 8601.

## [1.0.0] - 2026-12-06 - documented candidate

Final academic delivery candidate for the Intelligence Systems course. This
release is distributed with **known noncompliance**: AC-06 (3D visualisation) is
an unmet MUST under ADR-0022, pending instructor acknowledgement, and the human
usability and clean-install records are open. It is not a claim of full SRS v1.0
compliance.

### Added
- Documentation set: final README, architecture, map preparation, robot model,
  algorithms, coverage policy, experiment protocol, test report, SRS deviations,
  user guide, technical report with PDF, presentation outline, demo script and
  rehearsal checklist.
- Final reproducible dataset: 48 schema-validated run records with event
  sidecars, 24 table rows, three charts and per-case PDFs under
  `data/experiments/final/` and `reports/final/`.
- Fixed demonstration scenario in `demo/scenario.json`, including
  battery-limited and lifetime-limited coverage runs.
- Verification and release tooling: `scripts/run_final_experiments.py`,
  `scripts/verify_final_dataset.py`, `scripts/verify_package.py`,
  `scripts/build_submission.py`, `scripts/make_release.py`,
  `scripts/export_architecture.py`, `scripts/markdown_to_pdf.py` and
  `scripts/export_demo_frames.py`.
- Regression test for complete-event metric extraction.

### Changed
- Traceability matrix now links each requirement to an existing test and marks
  AC-06 as unmet instead of "not verified".
- Run records derive metrics from the complete durable event stream rather than
  the bounded in-memory event ring.

### Fixed
- Long coverage missions were stored with truncated metrics (96.07% recorded as
  40.5% and 4,592 steps as 2,212) because metric extraction read the 10,000-event
  ring. Records now read the JSONL sink; the final dataset was regenerated.
- Earlier responsiveness failures are resolved on the verified environment: five
  repetitions, maximum GUI timer gap 29.93 ms against a 100 ms limit.
- Ruff lint findings in the new tooling.

### Known issues
- AC-06 remains an unmet MUST; no 3D view is delivered.
- Map is draft; source photo absent; single calibration reference.
- FR-02 (PDF page import) is not implemented.
- High-resource coverage stops at ~96% achievable on the department map because
  of the centre-based target policy.
- IDDFS exhausts its expansion budget on the 93-deep route.
- Human usability session and presentation-machine clean install are pending.

## [0.0.0] - pre-release

### Removed
- 3D visualisation, its Ursina/Panda3D runtime, launch controls and related
  capture/soak tooling. The 2D map, route, coverage and reporting workflows
  remain. Scope change is pending instructor acknowledgement; see ADR-0022.
