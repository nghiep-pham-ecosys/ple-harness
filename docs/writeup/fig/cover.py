#!/usr/bin/env python3
"""Cover image for the Kaggle Media Gallery: the headline comparison, from the saved runs.

Usage:

  uv run --with matplotlib python docs/writeup/fig/cover.py \
      --run2 RUN2/results.json --final1 FINAL1/results.json [--out OUT_DIR]

Compares dev run 2 (harness 0211ffa) with final run 1 (harness 49acfee) on the tasks both finished without an
infrastructure cut: total input tokens and mean score (sources as in stats.py). 1280 x 720 px.
"""

from __future__ import annotations

import argparse
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _runs  # noqa: E402  pylint: disable=wrong-import-position

BEFORE, AFTER = "#0072B2", "#009E73"  # Okabe-Ito blue and green
INK, INK2 = "#191919", "#555555"


def main() -> None:
  p = argparse.ArgumentParser(description="Cover image")
  p.add_argument("--run2", required=True)
  p.add_argument("--final1", required=True)
  p.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
  a = p.parse_args()
  r2, f1 = _runs.load_results(a.run2), _runs.load_results(a.final1)
  ids = [i for i in sorted(f1) if not f1[i]["infra"] and not r2[i]["infra"]]
  tok = [sum(r[i]["input"] for i in ids) / 1e6 for r in (r2, f1)]
  score = [sum(r[i]["score"] for i in ids) / len(ids) for r in (r2, f1)]
  ppm = [s * len(ids) / t for s, t in zip(score, tok)]

  fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
  fig.text(0.05, 0.9, "An agent harness that counts its tokens", fontsize=30, fontweight="bold", color=INK)
  fig.text(0.05, 0.83, "Physical-Engineering's Last Exam: same dev score for less model input", fontsize=17,
           color=INK2)
  labels = ("harness without a budget", "token budget + write-early prompt")
  for k, (title, vals, fmt) in enumerate((("Input tokens, M", tok, "{:.0f} M"), ("Mean dev score", score, "{:.3f}"),
                                          ("Points per M input tokens", ppm, "{:.4f}"))):
    ax = fig.add_axes((0.05 + k * 0.315, 0.16, 0.26, 0.5))
    bars = ax.bar([0, 1], vals, color=[BEFORE, AFTER], width=0.62)
    for b, v in zip(bars, vals):
      ax.text(b.get_x() + b.get_width() / 2, v * 1.02, fmt.format(v), ha="center", va="bottom", fontsize=16,
              color=INK)
    ax.set_title(title, fontsize=15, color=INK, loc="left")
    ax.set_ylim(0, max(vals) * 1.25)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["before", "after"], fontsize=13, color=INK)
    ax.set_yticks([])
    for side in ("top", "right", "left"):
      ax.spines[side].set_visible(False)
  fig.text(0.05, 0.035, f"before = {labels[0]}; after = {labels[1]}.\n{len(ids)} dev tasks that both runs "
           "finished, one run each, scored by our local judge (gemini-3.8-flash).", fontsize=12, color=INK2,
           linespacing=1.5)
  fig.savefig(os.path.join(a.out, "cover.png"), dpi=100, facecolor="white")
  print("wrote", os.path.join(a.out, "cover.png"), [round(x, 4) for x in tok + score + ppm])


if __name__ == "__main__":
  main()
