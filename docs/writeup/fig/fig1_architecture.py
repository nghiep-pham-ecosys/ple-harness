#!/usr/bin/env python3
"""Figure 1: architecture of the harness (serve.py and submission.yaml on main, f815c9a).

Usage: uv run --with matplotlib python docs/writeup/fig/fig1_architecture.py [OUT_DIR]

Writes fig1_architecture.svg and fig1_architecture.png to OUT_DIR (default: this folder).
The boxes follow serve.py: the loop in Agent.run(), the tools, and the checks that run after each
turn. The numbers are the defaults in serve.py and the values set in submission.yaml.
"""

from __future__ import annotations

import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

# Okabe-Ito, colour-blind safe; text stays in neutral inks
BLUE, ORANGE, GREEN, SKY = "#0072B2", "#E69F00", "#009E73", "#56B4E9"
INK, INK2, EDGE = "#191919", "#555555", "#8a8a8a"


def box(ax, x, y, w, h, title, lines=(), fill="#ffffff", edge=EDGE, dashed=False, size=9.5):
  ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", linewidth=1.4,
                              edgecolor=edge, facecolor=fill, linestyle=(0, (4, 3)) if dashed else "-"))
  ax.text(x + 0.15, y + h - 0.2, title, ha="left", va="top", fontsize=size + 0.5, fontweight="bold", color=INK)
  for i, line in enumerate(lines):
    ax.text(x + 0.15, y + h - 0.55 - 0.3 * i, line, ha="left", va="top", fontsize=size - 0.8, color=INK2)


def arrow(ax, a, b, text="", color=INK2, rad=0.0, dy=0.15):
  ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, linewidth=1.4, color=color,
                               connectionstyle=f"arc3,rad={rad}"))
  if text:
    ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, text, ha="center", va="bottom", fontsize=8.5, color=INK2)


def main() -> None:
  out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
  fig, ax = plt.subplots(figsize=(13, 7.4))
  ax.set_xlim(0, 13)
  ax.set_ylim(0, 7.4)
  ax.axis("off")

  ax.text(0.1, 7.25, "Figure 1. The harness: one tool-calling loop with budget, compaction and packaging checks",
          fontsize=12.5, fontweight="bold", color=INK, va="top")

  # Model side
  box(ax, 0.2, 4.55, 2.7, 1.9, "Model", ["gemini-3.8-flash", "(model_api in submission.yaml)", "via the kit's model proxy",
                                         "reasoning effort: high"], edge=BLUE)
  # Loop
  box(ax, 3.6, 4.1, 4.2, 2.8, "Agent loop (serve.py)", [
      "system prompt: write checklist.md first,",
      "  create every deliverable early, keep one",
      "  re-runnable /tmp/work/package.py,",
      "  convert sources once, record facts in notes.md,",
      "  check the checklist with code before finishing",
      "each turn: call the model, run its tool calls,",
      "  append results, then run the checks below"], edge=INK, size=9.5)
  # Task container and tools
  box(ax, 8.5, 4.1, 4.3, 2.8, "Task container (no network)", [
      "project files: PDFs, sheets, drawings, models",
      "deliverables the task names (zip, xlsx, dxf, ...)",
      "/tmp/work/: checklist.md, notes.md, package.py",
      "tools: bash, read_file, write_file, edit_file,",
      "  the task's MCP tools; read_doc (PDF, xlsx, docx,",
      "  csv to text once, cached); view_image (PNG or",
      "  JPEG as image input, at most 1,568 px)"], edge=GREEN)

  arrow(ax, (3.55, 5.75), (2.95, 5.75), "")
  arrow(ax, (2.95, 5.15), (3.55, 5.15), "")
  ax.text(3.25, 5.95, "prompt", ha="center", fontsize=8.5, color=INK2)
  ax.text(3.25, 4.75, "tool calls", ha="center", fontsize=8.5, color=INK2)
  arrow(ax, (7.85, 5.75), (8.45, 5.75))
  arrow(ax, (8.45, 5.15), (7.85, 5.15))
  ax.text(8.15, 5.95, "run", ha="center", fontsize=8.5, color=INK2)
  ax.text(8.15, 4.75, "results", ha="center", fontsize=8.5, color=INK2)

  # Checks after each turn
  ax.text(0.2, 3.85, "Checks after each turn (all generic: no task names, no answers)", fontsize=10.5,
          fontweight="bold", color=INK)
  w, h, y, gap = 1.72, 1.75, 1.75, 0.093
  checks = [
      ("Token budget", ["10 M input tokens", "per task, every", "call counted; notes", "at 50 % and 80 %"], BLUE),
      ("Phase budgets", ["shares of the budget:", "understand, checklist,", "draft, compute,", "verify, package"], BLUE),
      ("Compaction", ["above 90 k tokens,", "cut to 60 k in one", "pass; old turns ->", "notes + checklist"], BLUE),
      ("Notes refresh", ["show notes.md", "every 25 calls and", "after compaction;", "ask for an update"], SKY),
      ("Package check", ["at 30, 50, 80 % of", "budget or time: run", "package.py if a", "deliverable is stale"], ORANGE),
      ("No progress", ["20 calls without", "a file write:", "record the blocker,", "change approach"], ORANGE),
      ("Before finish", ["each deliverable", "exists, opens as its", "format, changed", "since first draft"], INK),
  ]
  for i, (title, lines, edge) in enumerate(checks):
    box(ax, 0.2 + i * (w + gap), y, w, h, title, lines, edge=edge, size=8.6)

  arrow(ax, (5.7, 4.05), (5.7, 3.62), "")

  # Planned, not on main
  box(ax, 0.2, 0.2, 12.6, 1.25, "Planned, not on main yet (dashed)", [
      "reviewer pass before the final answer (ple-harness#15)",
      "[TBD: update after run C]"], edge=EDGE, dashed=True, size=9)

  fig.tight_layout()
  for ext in ("svg", "png"):
    fig.savefig(os.path.join(out, f"fig1_architecture.{ext}"), dpi=150, facecolor="white",
                metadata={"Date": None} if ext == "svg" else None)
  print("wrote", os.path.join(out, "fig1_architecture.{svg,png}"))


if __name__ == "__main__":
  main()
