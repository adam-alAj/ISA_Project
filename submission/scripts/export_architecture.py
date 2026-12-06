"""Render the layered architecture diagram used by docs/architecture.md."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "img" / "architecture.png"

LAYERS = (
    ("Presentation (Qt)", "#dbe7ff", ["MainWindow\n7 screens", "AppController\norchestration", "SimulationWorker\nQThread"]),
    ("Rendering (Qt)", "#e8e2fb", ["MapCanvas\ntiles + overlays"]),
    ("Domain core (UI-free)", "#dff3e6", ["map_processing", "environment", "robot", "algorithms\nBFS DFS UCS Greedy A* IDDFS", "coverage", "simulation"]),
    ("Data and reporting", "#fdeacd", ["data/maps", "data/experiments", "analytics\nmetrics + records", "reporting\nPDF/CSV"]),
)


def main() -> None:
    figure, axis = plt.subplots(figsize=(11.0, 7.2), dpi=170)
    axis.set_xlim(0, 100)
    axis.set_ylim(0, 100)
    axis.axis("off")

    heights = [16, 10, 26, 20]
    top = 96
    boxes = {}
    for (title, colour, items), height in zip(LAYERS, heights):
        bottom = top - height
        axis.add_patch(FancyBboxPatch((2, bottom), 96, height,
                                      boxstyle="round,pad=0.3,rounding_size=1.2",
                                      linewidth=1.4, edgecolor="#4a4a4a", facecolor=colour))
        axis.text(4, top - 3.0, title, fontsize=11, fontweight="bold", color="#20242a")
        width = (92 / len(items)) - 2
        for index, item in enumerate(items):
            x = 4.5 + index * (width + 2)
            axis.add_patch(FancyBboxPatch((x, bottom + 2.0), width, height - 8.5,
                                          boxstyle="round,pad=0.25,rounding_size=0.8",
                                          linewidth=1.0, edgecolor="#6b7280", facecolor="white"))
            axis.text(x + width / 2, bottom + 2.0 + (height - 8.5) / 2, item,
                      ha="center", va="center", fontsize=7.6, color="#1f2937")
            boxes[item.split("\n")[0]] = (x + width / 2, bottom + 2.0, width, height - 8.5)
        top = bottom - 3

    def arrow(start: str, end: str) -> None:
        x1, y1, _w, _h1 = boxes[start]
        x2, y2, _w2, h2 = boxes[end]
        axis.add_patch(FancyArrowPatch((x1 + 4, y1), (x2 + 4, y2 + h2),
                                       arrowstyle="-|>", mutation_scale=11,
                                       linewidth=1.0, color="#4b5563"))

    arrow("MainWindow", "AppController")
    arrow("AppController", "environment")
    arrow("AppController", "simulation")
    arrow("AppController", "analytics")
    arrow("coverage", "algorithms")
    arrow("algorithms", "environment")
    arrow("robot", "environment")
    arrow("data/experiments", "analytics")
    arrow("reporting", "analytics")
    arrow("MapCanvas", "MainWindow")

    axis.text(50, 1.2, "Dependencies point one way; the domain core imports neither Qt nor Matplotlib.",
              ha="center", fontsize=8.2, color="#374151")
    figure.tight_layout()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT, facecolor="white")
    plt.close(figure)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    sys.exit(main())
