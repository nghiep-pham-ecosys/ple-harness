"""Load saved PLE dev runs for the writeup figures and numbers.

Each run is read from the `results.json` that `eval/run.py` writes in its run folder (gitignored `runs/`): one entry
per task with `score`, `measured`, `status`, `tokens` (`input`, `cache`, `output`) and `trial` (the trial folder,
relative to the run folder). From each trial folder it also reads:

- `agent/serve.log`: one `model call: N in` line per model call the harness counted;
- the verifier's output for our own trial: `verifier/metrics.json`, or the `metrics`, `judge_model` and
  `judge_calls` fields of `verifier/grade.json` for judge-graded tasks.

No task file, grader or reference file is opened.
"""

from __future__ import annotations

import json
import os
import re

# Failure classes, in plotting order (figure 3). Each task falls in exactly one.
INFRA = "Infrastructure: spend cap, no start, image build or VM disk"
NO_DELIVERABLE = "Score 0: no valid deliverable graded"
GATE = "Score 0: deliverable failed a hard gate"
HARD_MISSED = "Score > 0: hard constraints missed"
CREDIT = "Score > 0: hard constraints met or not gated"
CLASSES = (INFRA, NO_DELIVERABLE, GATE, HARD_MISSED, CREDIT)


def _load(path: str):
  try:
    with open(path, encoding="utf-8") as f:
      return json.load(f)
  except (OSError, ValueError):
    return None


def _metrics(verifier: str) -> dict | None:
  """The verifier's metrics for our trial: `metrics.json`, else the `metrics` field of `grade.json`."""
  m = _load(os.path.join(verifier, "metrics.json"))
  if isinstance(m, dict):
    return m
  g = _load(os.path.join(verifier, "grade.json"))
  return g.get("metrics") if isinstance(g, dict) and isinstance(g.get("metrics"), dict) else None


def judge_models(results: str) -> set[str]:
  """The `judge_model` of every trial's `grade.json` where the judge was called (`judge_calls` not 0)."""
  with open(results, encoding="utf-8") as f:
    data = json.load(f)
  out = set()
  for t in data["tasks"]:
    if not t.get("trial"):
      continue
    g = _load(os.path.join(os.path.dirname(results), t["trial"], "verifier", "grade.json"))
    if isinstance(g, dict) and g.get("judge_model") and g.get("judge_calls", 1) != 0:
      out.add(str(g["judge_model"]))
  return out


def infra_reason(status: str) -> str:
  """Why a task got no fair run, from its `status`, or "" when it ran."""
  if "image did not build" in status:
    return "image build timeout"
  # "harness: ...Error": the proxy's spend cap answered 403 and the agent exited; "not started": no model output
  if status.startswith("harness") or status.startswith("not started"):
    return "spend cap or no start"
  return ""


def classify(score: float, infra: bool, metrics: dict | None) -> str:
  """Puts one task in a failure class from its score, status and verifier metrics."""
  if infra:
    return INFRA
  if score <= 0:
    valid = (metrics or {}).get("valid")
    return GATE if valid in (1, 1.0, True) else NO_DELIVERABLE
  m = metrics or {}
  hard = m.get("hard_pass_rate", m.get("hard_rate"))
  return HARD_MISSED if hard == 0 else CREDIT


def load_results(path: str) -> dict[str, dict]:
  """Reads a run's results.json: {task: {score, measured, input, cached, output, calls, max_prompt, infra, reason, cls}}."""
  with open(path, encoding="utf-8") as f:
    data = json.load(f)
  base = os.path.dirname(path)
  out = {}
  for t in data["tasks"]:
    status = t.get("status") or ""
    reason = infra_reason(status)
    trial = os.path.join(base, t["trial"]) if t.get("trial") else ""
    metrics = _metrics(os.path.join(trial, "verifier")) if trial else None
    calls = []
    log = os.path.join(trial, "agent", "serve.log") if trial else ""
    if log and os.path.exists(log):
      with open(log, encoding="utf-8", errors="replace") as f:
        calls = [int(x) for x in re.findall(r"^model call: (\d+) in", f.read(), re.M)]
    tokens = t.get("tokens") or {}
    score = float(t["score"])
    out[t["id"]] = {
        "score": score,
        "measured": bool(t.get("measured", True)),
        "input": tokens.get("input") or 0,
        "cached": tokens.get("cache") or 0,
        "output": tokens.get("output") or 0,
        "calls": calls,
        "max_prompt": max(calls) if calls else 0,
        "infra": bool(reason),
        "reason": reason,
        "status": status,
        "trial": trial,
        "cls": classify(score, bool(reason), metrics),
    }
  return out


def load_parts(paths: list[str], ids) -> dict[str, dict]:
  """Merges a run split across VMs (run C): measured tasks from each part; every other id in `ids` is an
  infrastructure loss (the VM disk filled, the evaluator crashed, or the task image did not build)."""
  out: dict[str, dict] = {}
  for path in paths:
    out.update({i: t for i, t in load_results(path).items() if t["measured"]})
  for i in ids:
    if i not in out:
      out[i] = {"score": 0.0, "measured": False, "input": 0, "cached": 0, "output": 0, "calls": [], "max_prompt": 0,
                "infra": True, "reason": "VM disk full or no image", "status": "not measured", "trial": "",
                "cls": INFRA}
  return out
