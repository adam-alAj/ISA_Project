# Demonstration recording shot list

Record at 1080p, 30 fps, with the presentation window maximised.
Target 8-10 minutes. Pause briefly on each expected outcome so a
reviewer can read the dashboard.

| Time (mm:ss) | Shot |
|---|---|
| 00:00 | Project Home with the department map loaded |
| 00:30 | Map Editor: occupancy grid, legend, validation list |
| 01:00 | Robot Configuration: independent battery/lifetime limits |
| 01:30 | Algorithm Setup: planner, mode, demo goal |
| 02:00 | 2D Simulation: explored cells, frontier, route, robot |
| 03:00 | Point-to-point result: 93 steps, mission_complete |
| 04:00 | Coverage run: cleaning layer and changing target |
| 05:00 | Battery-limited stop: 2.95% achievable, battery_depleted |
| 06:00 | Lifetime-limited stop: 8.46% achievable, lifetime_expired |
| 07:00 | High-resource coverage: 96.18%, no_reachable_target |
| 08:00 | Results Dashboard and CSV/PDF export |

After recording, export frames:

```powershell
.\\.venv\\Scripts\\python.exe scripts\\export_demo_frames.py --video docs\\demo\\recording.mp4 --out docs\\demo\\frames
```
