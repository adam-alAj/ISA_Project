# Presentation-machine rehearsal checklist (HUMAN ACTION)

Complete this on the actual presentation machine. The agent cannot perform the
physical rehearsal or confirm a clean machine. Attach the completed form to
`reports/qa/presentation_machine_install_record.md` and keep screenshots/logs in
`reports/qa/evidence/presentation_machine/`.

## A. Machine and environment (30 minutes, day before)

| # | Check | Pass/Fail | Evidence |
|---|---|---|---|
| A1 | Windows 10/11, fully updated, rebooted | | |
| A2 | Python 3.11 or 3.12 installed; `py --list` output recorded | | |
| A3 | Fresh checkout or source archive extracted to a **short path** (e.g. `C:\demo\smart_vacuum`) | | |
| A4 | `py -3.12 -m venv .venv` succeeds | | |
| A5 | `pip install -r requirements.txt` succeeds; record package versions | | |
| A6 | `python scripts/smoke_test.py` passes | | |
| A7 | `python -m pytest -q` passes (expect 105 passed) | | |
| A8 | `python main.py` opens the app without Qt/display errors | | |
| A9 | Projector/second display resolution and scaling recorded | | |
| A10 | Offline check: disable Wi-Fi, load map, run one point-to-point and one coverage run, export CSV | | |

## B. Rehearsal (45 minutes)

| # | Check | Pass/Fail | Evidence |
|---|---|---|---|
| B1 | Run `docs/demo_script.md` end to end with a timer | | |
| B2 | Total demonstration time between 8 and 10 minutes | | |
| B3 | Segment transitions practised: Home → Editor → Robot → Algorithm → 2D → Results → Export | | |
| B4 | BFS point-to-point completes: 93 steps, `mission_complete` | | |
| B5 | A* point-to-point completes: same route, ~633 expansions | | |
| B6 | Battery-limited coverage: ~2.95%, `battery_depleted` | | |
| B7 | Lifetime-limited coverage: ~8.46%, `lifetime_expired` | | |
| B8 | High-resource A* coverage: ~96.18%, `no_reachable_target` | | |
| B9 | Every expected value matches `demo/scenario.json` | | |
| B10 | Backup PDFs open offline (`reports/final/comparison_p2p_deepest.pdf`) | | |
| B11 | Backup screenshots open offline (`docs/img/`, `docs/img/p6_e2e/`) | | |
| B12 | Backup video plays with sound (if recorded) | | |
| B13 | Q&A cheat-sheet answers rehearsed aloud | | |
| B14 | No console traceback or Qt worker warning during any run | | |

## C. Recording backup (if not already recorded)

| # | Check | Pass/Fail | Evidence |
|---|---|---|---|
| C1 | Screen recorder captures the full 2D workflow at 1080p | | |
| C2 | Recording includes load → configure → point-to-point → coverage → results → export | | |
| C3 | Recording length 5–10 minutes; audio optional but present | | |
| C4 | File stored in `docs/demo/` or `submission/assets/`, not only on the presentation laptop | | |
| C5 | Recording plays on a different machine | | |

The agent provides the shot list in `docs/demo_script.md` and a frame-export
helper:

```powershell
.\.venv\Scripts\python.exe scripts\export_demo_frames.py --video path\to\recording.mp4 --out docs\demo\frames
```

## D. Day-of pre-flight (10 minutes before)

| # | Check | Pass/Fail |
|---|---|---|
| D1 | Laptop charged and plugged in; power plan set to never sleep | |
| D2 | App already running, department map loaded | |
| D3 | Display mirroring tested; window fits; font scaling readable | |
| D4 | Notifications silenced; updates paused | |
| D5 | Backup media (USB/cloud copy) available | |
| D6 | Printed Q&A cheat-sheet and demo script | |

## E. Sign-off

| Field | Record |
|---|---|
| Operator | |
| Date/time | |
| Machine and OS build | |
| Python version | |
| Repository revision / archive SHA-256 | |
| Result (pass / issues found) | |
| Issues and remediation | |

A rehearsal is only complete when section B has an actual timed run and section
C has either a recording or a dated decision that the live demo is the only
delivery path. Do not mark this form passed from a developer machine.
