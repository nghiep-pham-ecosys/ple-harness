#!/usr/bin/env python3
"""Prints every run number quoted in docs/writeup/draft.md, from the saved runs.

Usage (each argument is the results.json that eval/run.py wrote in the gitignored run folder):

  python3 docs/writeup/fig/stats.py --run2 RUN2/results.json --run3 RUN3/results.json --final1 FINAL1/results.json

Stdlib only. Fields read: `score`, `status`, `tokens.input|cache|output` per task; per trial `agent/serve.log`
(`model call: N in` lines) and the verifier metrics of our own trial (see _runs.py).
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _runs  # noqa: E402  pylint: disable=wrong-import-position


def summary(name: str, tasks: dict[str, dict], ids: list[str]) -> tuple[float, float]:
  s = sum(tasks[i]["score"] for i in ids)
  t = sum(tasks[i]["input"] for i in ids) / 1e6
  print(f"  {name}: n {len(ids)}, mean score {s / len(ids):.4f}, input {t:.1f} M, "
        f"points per M input {s / t:.4f}, mean input per task {t / len(ids):.2f} M")
  return s / len(ids), t


def main() -> None:
  p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  p.add_argument("--run2", required=True)
  p.add_argument("--run3", required=True)
  p.add_argument("--final1", required=True)
  a = p.parse_args()
  r2, r3, f1 = (_runs.load_results(x) for x in (a.run2, a.run3, a.final1))
  ran = sorted(i for i, t in f1.items() if not t["infra"])

  for name, path in (("run2", a.run2), ("run3", a.run3), ("final1", a.final1)):
    print(f"judge models called ({name}): {sorted(_runs.judge_models(path))}")
  for name, r in (("run2", r2), ("run3", r3), ("final1", f1)):
    run = [t for t in r.values() if not t["infra"]]
    reasons = collections.Counter(t["reason"] for t in r.values() if t["infra"])
    print(f"{name}: {len(r)} tasks, {len(run)} ran, infra {dict(reasons)}, mean over all {len(r)} "
          f"{sum(t['score'] for t in r.values()) / len(r):.4f}, mean over ran {sum(t['score'] for t in run) / len(run):.4f}, "
          f"input {sum(t['input'] for t in r.values()) / 1e6:.1f} M, score 0 among ran {sum(t['score'] == 0 for t in run)}")

  print("A. tasks final1 ran (run2 includes its infrastructure cuts):")
  summary("run2 0211ffa", r2, ran)
  summary("final1 49acfee", f1, ran)
  clean = [i for i in ran if not r2[i]["infra"]]
  print(f"B. like for like: tasks both runs ran without an infrastructure cut ({len(clean)}): {clean}")
  s2, t2 = summary("run2 0211ffa", r2, clean)
  s1, t1 = summary("final1 49acfee", f1, clean)
  print(f"  change: score {s1 - s2:+.4f}, input {100 * (t1 - t2) / t2:+.1f} %")
  diffs = [f1[i]["score"] - r2[i]["score"] for i in clean]
  print(f"  per-task score change: max abs {max(abs(d) for d in diffs):.3f}, "
        f"mean abs {sum(abs(d) for d in diffs) / len(diffs):.3f}")
  big = [i for i in clean if r2[i]["input"] > 13e6]
  print(f"  run2 tasks above 13 M input among them: {len(big)}, max score "
        f"{max(r2[i]['score'] for i in big):.3f}")

  print("C. final1 mechanics (serve.log 'model call: N in' lines):")
  run = [f1[i] for i in ran]
  inp = sum(t["input"] for t in run)
  counted = sum(sum(t["calls"]) for t in run)
  ncalls = sum(len(t["calls"]) for t in run)
  print(f"  input {inp / 1e6:.1f} M, cached {100 * sum(t['cached'] for t in run) / inp:.1f} %, output "
        f"{sum(t['output'] for t in run) / 1e6:.2f} M, mean input per task {inp / len(run) / 1e6:.2f} M")
  print(f"  counted {counted / 1e6:.1f} M in {ncalls} calls; uncounted (notes calls) {(inp - counted) / 1e6:.1f} M "
        f"({100 * (inp - counted) / inp:.0f} %)")
  above = sum(max(0, c - 90_000) for t in run for c in t["calls"])
  print(f"  calls with prompt > 90 k: {sum(c > 90_000 for t in run for c in t['calls'])}; trials with max prompt "
        f">= 128 k: {sum(t['max_prompt'] >= 128_000 for t in run)}; largest {max(t['max_prompt'] for t in run)}")
  print(f"  input above a 90 k prompt in counted calls {above / 1e6:.1f} M; counted without it "
        f"{(counted - above) / 1e6:.1f} M; upper-bound saving {100 * (inp - (counted - above)) / inp:.0f} %")
  print(f"  trials above 14 M input: {sum(t['input'] > 14e6 for t in run)}, largest {max(t['input'] for t in run) / 1e6:.2f} M")
  hi = [t["score"] for t in run if t["input"] > 12e6]
  print(f"  trials above 12 M input: {len(hi)}, best score {max(hi):.3f}")
  zero = [i for i in ran if f1[i]["score"] == 0]
  print(f"  score 0: {zero}, their input {sum(f1[i]['input'] for i in zero) / 1e6:.1f} M")
  top = sorted((round(t["score"], 3), round(t["input"] / 1e6, 2)) for r in (r2, r3, f1)
               for t in r.values() if not t["infra"] and t["score"] > 0.5)
  print(f"  all trials above 0.5 (score, input M): {top}")
  print(f"  trials above 13 M input in any run, best score: "
        f"{max(t['score'] for r in (r2, r3, f1) for t in r.values() if not t['infra'] and t['input'] > 13e6):.3f}")

  print("D. run3 (c855987, TOKEN_BUDGET 8 M):")
  for i, t in sorted(r3.items()):
    print(f"  {i}: {t['score']:.3f}, {t['input'] / 1e6:.2f} M, {t['cls']}")

  print("E. failure classes (figure 3):")
  for name, tasks in (("run2", r2), ("final1", f1)):
    c = collections.Counter(t["cls"] for t in tasks.values())
    print(f"  {name}:")
    for k in _runs.CLASSES:
      if c[k]:
        ids = sorted(i for i, t in tasks.items() if t["cls"] == k)
        print(f"    {k}: {c[k]}, points {sum(tasks[i]['score'] for i in ids):.2f}: {ids}")

  s = "seismic-diaphragm-shear"
  t = f1[s]
  print(f"F. {s}: run2 {r2[s]['status']!r}; run3 {r3[s]['score']:.3f} at {r3[s]['input'] / 1e6:.2f} M; "
        f"final1 {t['score']:.3f} at {t['input'] / 1e6:.2f} M, {len(t['calls'])} calls, max prompt {t['max_prompt']}, "
        f"counted {sum(t['calls']) / 1e6:.2f} M, first call above 90 k: "
        f"{next((n for n, c in enumerate(t['calls'], 1) if c > 90_000), None)}")


if __name__ == "__main__":
  main()
