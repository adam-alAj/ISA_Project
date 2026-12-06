"""Export demonstration frames from a recording, or print the shot list.

Usage:
    python scripts/export_demo_frames.py --shots
    python scripts/export_demo_frames.py --video docs/demo/recording.mp4 --out docs/demo/frames
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHOTS = (
    (0, "Project Home with the department map loaded"),
    (30, "Map Editor: occupancy grid, legend, validation list"),
    (60, "Robot Configuration: independent battery/lifetime limits"),
    (90, "Algorithm Setup: planner, mode, demo goal"),
    (120, "2D Simulation: explored cells, frontier, route, robot"),
    (180, "Point-to-point result: 93 steps, mission_complete"),
    (240, "Coverage run: cleaning layer and changing target"),
    (300, "Battery-limited stop: 2.95% achievable, battery_depleted"),
    (360, "Lifetime-limited stop: 8.46% achievable, lifetime_expired"),
    (420, "High-resource coverage: 96.18%, no_reachable_target"),
    (480, "Results Dashboard and CSV/PDF export"),
)


def write_shot_list(output: Path) -> None:
    """Write the human recording shot list."""
    lines = ["# Demonstration recording shot list", "",
             "Record at 1080p, 30 fps, with the presentation window maximised.",
             "Target 8-10 minutes. Pause briefly on each expected outcome so a",
             "reviewer can read the dashboard.", "",
             "| Time (mm:ss) | Shot |", "|---|---|"]
    for seconds, description in SHOTS:
        lines.append(f"| {seconds // 60:02d}:{seconds % 60:02d} | {description} |")
    lines += ["", "After recording, export frames:", "",
              "```powershell",
              ".\\\\.venv\\\\Scripts\\\\python.exe scripts\\\\export_demo_frames.py --video docs\\\\demo\\\\recording.mp4 --out docs\\\\demo\\\\frames",
              "```", ""]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {output}")


def export_frames(video: Path, output: Path) -> int:
    """Extract one frame per shot time from the recording."""
    try:
        import cv2
    except ImportError:
        print("OpenCV is required: pip install -r requirements.txt")
        return 1
    if not video.exists():
        print(f"Recording not found: {video}")
        return 1
    capture = cv2.VideoCapture(str(video))
    if not capture.isOpened():
        print(f"Cannot open recording: {video}")
        return 1
    frames_per_second = capture.get(cv2.CAP_PROP_FPS) or 30.0
    output.mkdir(parents=True, exist_ok=True)
    written = 0
    for seconds, description in SHOTS:
        capture.set(cv2.CAP_PROP_POS_FRAMES, int(seconds * frames_per_second))
        ok, frame = capture.read()
        if not ok:
            print(f"WARN no frame at {seconds}s ({description})")
            continue
        path = output / f"shot_{seconds:04d}.png"
        cv2.imwrite(str(path), frame)
        written += 1
        print(f"Wrote {path.name}: {description}")
    capture.release()
    print(f"RESULT {'PASS' if written else 'FAIL'} — {written} frames")
    return 0 if written else 1


def main() -> int:
    """Run the requested mode."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", action="store_true", help="write the shot list only")
    parser.add_argument("--video", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "demo" / "frames")
    args = parser.parse_args()
    if args.shots or args.video is None:
        write_shot_list(ROOT / "docs" / "demo" / "shot_list.md")
        if args.video is None:
            return 0
    return export_frames(args.video, args.out)


if __name__ == "__main__":
    sys.exit(main())
