# P9 final readiness checklist

## Current status (2026-12-05)

The latest independent audit is in `acceptance_report.md`. P9 is **BLOCKED**;
the current environment cannot execute the project checks because it has no
usable Python 3.11/3.12 interpreter. `scripts/run_all_checks.ps1` was run and
exited at its interpreter preflight, before pytest or coverage. The existing
venv references a missing Python 3.12 base interpreter. Do not interpret older
test transcripts as current checkout verification.

| Requirement | Status | Evidence / next action |
|---|---|---|
| P9 technical suite and ≥85% targeted coverage | BLOCKED / not rerun | Restore a supported Python 3.11/3.12 interpreter, recreate `.venv` using README steps, run the full check script, retain logs. |
| Responsiveness `<100 ms` in each of five repetitions | FAIL / unresolved | Historical runs exceed the limit; post-diagnostic visible-map repetitions are absent. Run on the supported environment and diagnose all outliers. |
| AC-06 disposition | PENDING instructor | Obtain and attach an instructor decision using `instructor_ac06_disposition.md`. An accepted deviation is not an AC-06 PASS. |
| Human usability session | PENDING human participant | Execute `docs/p6_manual_check.md` and `docs/usability_test.md`; preserve genuine observations. |
| Presentation-machine clean install and workflow | PENDING operator | Complete `presentation_machine_install_record.md` on the intended machine. |
| Department-map six-algorithm × two-mode performance matrix | NOT RUN | Follow `performance_report.md`; record at least five timed repeats per case, median/IQR, memory, and machine details. |

The detailed acceptance report is authoritative for the current decision.
P10 and release tagging remain gated.

## Reproducible checks (run in the environment that has the resolved Python)

1. Confirm Python 3.11 or 3.12 and create a fresh `.venv` using the README's
   documented commands; install `requirements.txt`.
2. Run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File
   scripts/run_all_checks.ps1` from the repository root. Save the complete
   console output and generated coverage summary. Confirm the targeted modules
   meet 85% coverage; investigate failures without changing thresholds.
3. Produce and review the P8 gate report from its checks, including generated
   CSV/PDF re-parsing, consistency, assumptions, sample data, and timing
   protocol. Reconcile `docs/task_board.csv` and traceability statuses only
   against those observed results.
4. Run TS-01…TS-09 and AC-01…AC-09, record per-case evidence, including
   determinism (three runs per algorithm), persistence/version handling,
   offline socket blocking, error/fault injection, and map/robot/coverage edge
   cases. Add logs and hashes to the acceptance report.
5. Run the P9 real-map performance matrix: six algorithms × two modes, warm-up
   excluded, at least five timed repetitions, median/IQR, memory, machine
   details, and budget references to NFR-04/NFR-11. Profile only measured
   bottlenecks.

## Human actions that cannot be substituted by repository tests

- **Instructor:** record an explicit decision on AC-06/FR-21 under ADR-0022.
  Since AC-06 remains a MUST, acknowledgement that 3D is descoped or a
  requirements change is necessary before claiming full compliance. There is
  no technical workaround that makes the current MUST pass while 3D remains
  removed.
- **Usability participant:** execute `docs/p6_manual_check.md` and
  `docs/usability_test.md` with someone unfamiliar with the code; record each
  result and questionnaire answer. This is the evidence needed for P9.16.
- **Presentation machine operator:** perform the fresh-install/demo procedure
  using only README steps, then verify map load → configure → run → export on
  the intended computer. Record OS/Python, commands, result, and screenshots.

## Release decision

Do not mark the RC ready, create `v1.0.0-rc1`, or issue an archive hash until
the reproducible gate above passes, AC-06 receives an approved disposition,
and the human checks are attached. If the resolved Python environment is
available only on the user's local terminal and not to this repository tool
session, running the listed command there is a valid manual evidence path;
return the raw output for the reports to be updated.
