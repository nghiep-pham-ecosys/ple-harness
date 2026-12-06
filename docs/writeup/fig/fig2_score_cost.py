#!/usr/bin/env python3
"""Figure 2: dev score against input tokens per task, one point per trial.

Usage:

  uv run --with matplotlib python docs/writeup/fig/fig2_score_cost.py \
      --run2 RUN2/results.json --run3 RUN3/results.json --final1 FINAL1/results.json \
      --c C_PART1/results.json --c C_PART2/results.json [--out OUT_DIR]

Sources: each run's `results.json` (`score`, `tokens.input`, `status`). Tasks cut by infrastructure (run 2: the
proxy's spend cap or no start; final run 1: image build timeout; run C: VM disk full or no image) are left out and
counted in the caption. Input tokens include cache reads, which the competition prices too.
"""

from __future__ import annotations

import argparse
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.ticker  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _runs  # noqa: E402  pylint: disable=wrong-import-position

# Okabe-Ito blue, vermillion, green: passes all-pairs colour-vision checks; markers differ too
SERIES = (
    ("run 2: harness 0211ffa, no budget", "#0072B2", "o"),
    ("run 3: harness c855987, 8 M budget", "#D55E00", "s"),
    ("final run 1 (submitted): harness 49acfee, 14 M budget", "#009E73", "^"),
    ("run C: harness f46cc74, 10 M budget, every call counted", "#CC79A7", "D"),
)
INK, INK2, GRID = "#191919", "#555555", "#e6e6e6"


def main() -> None:
  p = argparse.ArgumentParser(description="Figure 2: score against input tokens per task")
  p.add_argument("--run2", required=True)
  p.add_argument("--run3", required=True)
  p.add_argument("--final1", required=True)
  p.add_argument("--c", action="append", required=True, help="a run C part's results.json (repeatable)")
  p.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
  a = p.parse_args()
  r2, r3, f1 = (_runs.load_results(x) for x in (a.run2, a.run3, a.final1))
  cut = sum(t["infra"] for t in r2.values())
  cut1 = sum(t["infra"] for t in f1.values())
  c = _runs.load_parts(a.c, sorted(r2))
  cutc = sum(t["infra"] for t in c.values())
  runs = [{k: v for k, v in r.items() if not v["infra"]} for r in (r2, r3, f1, c)]

  fig, ax = plt.subplots(figsize=(10, 6))
  # where each mean label goes, in points from the marker (run 2, run 3, final run 1, run C)
  offsets = ((10, 10, "left"), (-14, -18, "right"), (12, -20, "left"), (-14, 14, "right"))
  for (label, color, marker), tasks, (dx, dy, ha) in zip(SERIES, runs, offsets):
    xs = [t["input"] / 1e6 for t in tasks.values()]
    ys = [t["score"] for t in tasks.values()]
    ax.scatter(xs, ys, s=46, color=color, marker=marker, edgecolors="white", linewidths=1.2, alpha=0.9,
               label=f"{label} ({len(xs)} tasks)", zorder=3)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    ax.scatter([mx], [my], s=210, color=color, marker=marker, edgecolors=INK, linewidths=1.6, zorder=4)
    ax.annotate(f"mean {my:.3f} at {mx:.1f} M", (mx, my), xytext=(dx, dy), textcoords="offset points",
                fontsize=9, color=INK, ha=ha,
                bbox={"boxstyle": "round,pad=0.15", "facecolor": "white", "edgecolor": "none", "alpha": 0.85})
  for x, text in ((8, "budget 8 M"), (10, "budget 10 M (run C)"), (14, "budget 14 M")):
    ax.axvline(x, color=INK2, linewidth=0.9, linestyle=(0, (3, 3)), zorder=1)
    ax.text(x * 0.985, 0.62, text, fontsize=8, color=INK2, rotation=90, ha="right", va="bottom")
  ax.set_xscale("log")
  ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
  ax.set_xticks([1.5, 2, 3, 5, 8, 10, 14, 20, 30, 50, 70])
  ax.set_xticklabels(["1.5", "2", "3", "5", "8", "10", "14", "20", "30", "50", "70"])
  ax.set_xlabel("Input tokens per task, millions (cache reads included), log scale", color=INK)
  ax.set_ylabel("Dev score (local judge: gemini-3.8-flash)", color=INK)
  ax.set_ylim(-0.04, 1.08)
  ax.grid(True, color=GRID, linewidth=0.8, zorder=0)
  for side in ("top", "right"):
    ax.spines[side].set_visible(False)
  ax.set_title("Figure 2. Score against input tokens per task: above 13 M input tokens the best score was 0.282",
               loc="left", fontsize=11.5, fontweight="bold", color=INK)
  ax.legend(loc="upper right", fontsize=8.5, frameon=True, facecolor="white", edgecolor="white", framealpha=1)
  fig.text(0.01, 0.01,
           f"Large outlined markers: run means. Left out: run 2 {cut} tasks (spend cap or no start), final run 1 "
           f"{cut1} (image build timeout), run C {cutc} (VM disk full or no image). One run per task.\n"
           "Local judge gemini-3.8-flash. The competition prices a task by its tokens at list price, so the x axis "
           "is the cost axis up to a per-token rate.",
           fontsize=8, color=INK2)
  fig.tight_layout(rect=(0, 0.05, 1, 1))
  for ext in ("svg", "png"):
    fig.savefig(os.path.join(a.out, f"fig2_score_cost.{ext}"), dpi=150, facecolor="white",
                metadata={"Date": None} if ext == "svg" else None)
  print("wrote", os.path.join(a.out, "fig2_score_cost.{svg,png}"))


if __name__ == "__main__":
  main()
