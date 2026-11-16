# Task board notes

`task_board.csv` contains the 221 numbered checklist items from Roadmap P0–P10. Priorities follow Roadmap §5: P0 marks correctness, safety, or phase-gating work; P1 marks required project outcomes; P2 marks usability or presentation improvements; P3 marks optional work. Since the roadmap assigns phase-level priorities rather than per-task priorities, task labels are an initial team proposal and should be reviewed by the decision owner.

Dependencies follow Roadmap §6: P1 depends on P0; P2 on P1; P3 and P4 on P2; P5 on P3 and P4; P6 and P7 on P5; P8 on P5 and P6; P9 on P6, P7, and P8; P10 on P9. Owners remain `<TBD>`. P0/P1 statuses reflect the current evidence and outstanding human/runtime dependencies; future-phase tasks remain `Not Started`.
P9 audit note (2026-11-15): P8.01–P8.20 were changed from stale `Not Started`
to `In Review (P9 verification pending)`. P8 deliverables and tests exist, and
the supplied run passed the P8 analytics/reporting tests, but no P8 gate report
was found. These labels do not assert every P8 acceptance criterion passed;
reconcile individual rows after the split full-suite/coverage run.
