# Documentation index

One canonical source per fact. This page says where each fact lives; other
documents link here instead of copying.

## Start here

| If you want to… | Read |
|---|---|
| Install, launch, run tests, troubleshoot | [../README.md](../README.md) |
| Use the app step by step | [user_guide.md](user_guide.md) |
| Understand the design | [architecture.md](architecture.md) |
| Understand the data and map | [map_preparation.md](map_preparation.md) |
| Check the numbers | [experiment_protocol.md](experiment_protocol.md), [test_report.md](test_report.md) |
| Read the academic report | [technical_report.md](technical_report.md) / [technical_report.pdf](technical_report.pdf) |
| Present or demonstrate | [presentation_outline.md](presentation_outline.md), [demo_script.md](demo_script.md), [rehearsal_checklist.md](rehearsal_checklist.md) |
| See what deviates from the SRS | [SRS_v1.1_deviations.md](SRS_v1.1_deviations.md) |
| See what is still broken | [known_issues.md](known_issues.md) |

## Canonical facts and their sources

| Fact | Canonical source |
|---|---|
| Map dimensions, start, hashes, occupancy counts | `data/maps/department_v1/map.json`; [map_preparation.md](map_preparation.md) |
| Coverage denominator and policy | [coverage_policy.md](coverage_policy.md), `docs/metrics.md` |
| Metric formulas | [metrics.md](metrics.md) |
| Search counter semantics | [search_counters.md](search_counters.md) |
| Robot equations and coefficients | [robot_model.md](robot_model.md), `docs/map_spec/robot_params.yaml` |
| Algorithm implementation details | [algorithms.md](algorithms.md) |
| Event and snapshot schema | [architecture.md](architecture.md) §5, `src/simulation/events.py` |
| Run-record schema | `schemas/run_record.schema.json`, [run_record.md](run_record.md) |
| Experiment configuration and seed | [experiment_protocol.md](experiment_protocol.md) |
| Final measured results | `data/experiments/final/`, `reports/final/tables/` |
| Test results and coverage | [test_report.md](test_report.md), `reports/qa/` |
| Release gate status | `reports/qa/p9_gate_verification_2026-12-06.md`, `submission/ROADMAP_RELEASE_CHECKLIST.md` |
| Architecture decisions | [adr/README.md](adr/README.md) |

## Requirements and project records

| Document | Purpose |
|---|---|
| `Smart_Vacuum_Intelligent_Search_SRS.docx` | SRS v1.0 — immutable requirements authority |
| `Smart_Vacuum_Project_Roadmap.docx` | Roadmap v1.0 — immutable phase plan |
| [00_requirements_digest.md](00_requirements_digest.md) | Working summary of requirements |
| [traceability_matrix.csv](traceability_matrix.csv) | Requirement → test → status |
| [task_board.csv](task_board.csv) | Task status |
| [SRS_v1.1_deviations.md](SRS_v1.1_deviations.md) | Approved deviations and unimplemented items |
| [open_questions.md](open_questions.md) | Unresolved decisions |

## Map records

| Document | Purpose |
|---|---|
| [map_spec/README.md](map_spec/README.md) | Map spec overview |
| [map_spec/map_definition.md](map_spec/map_definition.md) | Zones, doors, start, goals |
| [map_spec/elements.yaml](map_spec/elements.yaml) | Declarative geometry |
| [map_spec/dimensions.csv](map_spec/dimensions.csv) | Measured and derived dimensions |
| [map_spec/resolution_study.md](map_spec/resolution_study.md) | Cell-size comparison |
| [map_spec/validation.md](map_spec/validation.md) | Raster and reachability checks |
| [map_spec/consistency_report.md](map_spec/consistency_report.md) | Spec consistency findings |
| [map_spec/unresolved.md](map_spec/unresolved.md) | Open map questions |

## Reports and evidence

| Folder | Contents |
|---|---|
| `reports/final/` | Final tables, charts, comparison and per-run PDFs |
| `reports/qa/` | Test execution, performance, acceptance, gate reports and logs |
| `reports/qa/evidence/` | Raw transcripts, responsiveness logs, findings |
| `reports/sample/` | Small-map sample reports from the P8 work |

## Relationship to the phase prompts

`PROMPTS/` contains the phase instructions used to build the project. They are
planning records, not requirements; the SRS and Roadmap remain authoritative.
