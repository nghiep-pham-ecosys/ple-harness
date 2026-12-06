#!/usr/bin/env python3
"""Figure 3: failure breakdown on the 29 dev tasks: dev run 2, final run 1 and run C.

Usage:

  uv run --with matplotlib python docs/writeup/fig/fig3_failures.py \
      --run2 RUN2/results.json --final1 FINAL1/results.json [--c C_PART/results.json ...] [--out OUT_DIR]

Run C was split across two VMs: pass each part to --c. Its tasks without a measurement count as infrastructure.

Classes (docs/writeup/fig/_runs.py, after docs/failure-analysis-2026-12-04.md and docs/design-2026-12-05.md):
infrastructure (spend cap, no start, image build timeout: no agent work graded), score 0 without a valid
deliverable, score 0 with a deliverable that fails a hard gate, partial credit with hard constraints missed
(`hard_pass_rate` or `hard_rate` 0 in our verifier metrics), and the rest. Infrastructure segments name their cause.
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

# grey for infrastructure; Okabe-Ito vermillion, orange, sky blue and blue for the agent's outcomes
COLOR = {
    _runs.INFRA: "#9a9a9a",
    _runs.NO_DELIVERABLE: "#D55E00",
    _runs.GATE: "#E69F00",
    _runs.HARD_MISSED: "#56B4E9",
    _runs.CREDIT: "#0072B2",
}
DARK_TEXT = (_runs.INFRA, _runs.GATE, _runs.HARD_MISSED)
INK, INK2 = "#191919", "#555555"


def main() -> None:
  p = argparse.ArgumentParser(description="Figure 3: failure breakdown on the 29 dev tasks")
  p.add_argument("--run2", required=True)
  p.add_argument("--final1", required=True)
  p.add_argument("--c", action="append", default=[], help="a run C part's results.json (repeatable)")
  p.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
  a = p.parse_args()
  r2, f1 = _runs.load_results(a.run2), _runs.load_results(a.final1)
  tasks = sorted(r2)
  runs = [("dev run 2\n(0211ffa, no budget)", r2), ("final run 1, submitted\n(49acfee, 14 M budget)", f1)]
  if a.c:
    runs.append(("run C\n(f46cc74, 10 M budget)", _runs.load_parts(a.c, tasks)))
  rows = []
  for name, run in runs:
    cls, pts, why = {}, {}, set()
    for t in tasks:
      c = run[t]["cls"]
      cls[c] = cls.get(c, 0) + 1
      pts[c] = pts.get(c, 0.0) + run[t]["score"]
      if run[t]["infra"]:
        why.add(run[t]["reason"])
    rows.append((name, cls, pts, sum(run[t]["score"] for t in tasks) / len(tasks), ", ".join(sorted(why))))

  fig, ax = plt.subplots(figsize=(11, 3.2 + 1.0 * len(rows)))
  for y, (name, cls, pts, mean, why) in enumerate(reversed(rows)):
    left = 0
    for c in _runs.CLASSES:
      n = cls.get(c, 0)
      if not n:
        continue
      ax.barh(y, n, left=left, height=0.56, color=COLOR[c], edgecolor="white", linewidth=2)
      if c == _runs.INFRA:
        label = f"{n}\n{why}"
      elif c in (_runs.NO_DELIVERABLE, _runs.GATE):
        label = f"{n}"
      else:
        label = f"{n}\n{pts[c]:.2f} pts"
      ax.text(left + n / 2, y, label, ha="center", va="center", fontsize=8.5,
              color=INK if c in DARK_TEXT else "white")
      left += n
    ax.text(29.4, y, f"mean of 29\n{mean:.3f}", va="center", fontsize=9, color=INK)
  ax.set_yticks(range(len(rows)))
  ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=9.5, color=INK)
  ax.set_xlim(0, 33)
  ax.set_xticks([0, 5, 10, 15, 20, 25, 29])
  ax.set_xlabel("Dev tasks (29). Labels: task count, and points scored in the class", color=INK)
  for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
  ax.tick_params(axis="y", length=0)
  handles = [plt.Rectangle((0, 0), 1, 1, facecolor=COLOR[c]) for c in _runs.CLASSES]
  ax.legend(handles, _runs.CLASSES, loc="upper center", bbox_to_anchor=(0.45, -0.25), ncol=2, fontsize=8.5,
            frameon=False)
  ax.set_title("Figure 3. Where the 29 dev tasks lost their points", loc="left", fontsize=11.5,
               fontweight="bold", color=INK)
  fig.text(0.01, 0.01, "Scores from our local runs, judge gemini-3.8-flash (not the official judge); one run per task. "
           "Mean of 29: a task without a run counts 0. Infrastructure: no agent work was graded.", fontsize=8,
           color=INK2)
  fig.tight_layout(rect=(0, 0.04, 1, 1))
  for ext in ("svg", "png"):
    fig.savefig(os.path.join(a.out, f"fig3_failures.{ext}"), dpi=150, facecolor="white",
                metadata={"Date": None} if ext == "svg" else None)
  print("wrote", os.path.join(a.out, "fig3_failures.{svg,png}"))


if __name__ == "__main__":
  main()
