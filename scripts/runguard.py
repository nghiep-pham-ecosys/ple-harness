#!/usr/bin/env python3
"""Pre-run and post-run guards for scripts/vm-second-model.sh (ple-harness#43).

Two lessons from the S23 and S24 runs are checked here instead of being remembered:

- Fast task failures were the model proxy answering 403 "spend cap breached", not a harness bug. `refusals` scans the
  proxy log and the run folder for refused calls (401/403, spend cap, quota, budget) and prints them as WARN lines,
  so `status` and `fetch` show the reason next to RUN-DONE.
- A run kit that was never dry-run stopped at launch, twice. A full run needs a pilot of the same mode that finished
  cleanly on the same VM within 24 h: `pilot-mark` writes that marker after a clean pilot, `pilot-check` refuses a
  full run without it.

Stdlib only: it runs with the VM's system python3 before any virtual environment exists.

Usage:
  runguard.py refusals PATH...                     print refused model calls; exit 1 when there are any
  runguard.py pilot-check --marker F --mode M      exit 2 with a reason when no fresh pilot of mode M is recorded
  runguard.py pilot-mark --marker F --mode M --run-name N --harness SHA
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections.abc import Iterable

PILOT_MAX_AGE_H = 24
SHOW_LINES = 5
SCAN_MAX_BYTES = 20 * 1024 * 1024  # skip larger files (images, tarballs) when walking a run folder
SCAN_SUFFIXES = (".log", ".txt", ".json", ".jsonl", ".md")

# What a refused model call looks like in the LiteLLM proxy log, in serve.py's stderr (MODEL-REFUSED) and in the
# OpenAI SDK's exception names. A bare "403" is not enough: token counts and ids contain it.
REFUSAL = re.compile(
    r"MODEL-REFUSED"
    r"|\b(?:HTTP|status(?:[ _]code)?|code|error)\W{0,3}40[13]\b"
    r"|\b40[13]\b\W{0,3}(?:forbidden|unauthori[sz]ed|permission|denied)"
    r"|PermissionDenied|AuthenticationError|BudgetExceeded"
    r"|spend[ _-]?cap|insufficient[ _]quota|quota[ _](?:exceeded|exhausted)|exceeded[^\n]{0,40}quota"
    r"|budget[^\n]{0,20}(?:exceeded|breached)",
    re.IGNORECASE,
)


def refusal_lines(lines: Iterable[str]) -> list[str]:
  """Returns the lines that report a refused model call."""
  return [line.rstrip("\n") for line in lines if REFUSAL.search(line)]


def scan_files(paths: Iterable[str]) -> Iterable[str]:
  """Yields the text files named in `paths`, walking folders for log-like files."""
  for path in paths:
    if os.path.isdir(path):
      for root, _, names in os.walk(path):
        for name in sorted(names):
          full = os.path.join(root, name)
          if name.endswith(SCAN_SUFFIXES) and os.path.getsize(full) <= SCAN_MAX_BYTES:
            yield full
    elif os.path.isfile(path):
      yield path


def refusals(paths: Iterable[str]) -> dict[str, list[str]]:
  """Maps each scanned file with refused calls to those lines."""
  found = {}
  for path in scan_files(paths):
    with open(path, encoding="utf-8", errors="replace") as fh:
      hits = refusal_lines(fh)
    if hits:
      found[path] = hits
  return found


def report_refusals(found: dict[str, list[str]]) -> str:
  """The WARN lines for `found`, or one OK line."""
  if not found:
    return "PROXY-OK no refused model call (401/403, spend cap, quota) in the scanned logs"
  total = sum(len(v) for v in found.values())
  out = [
      f"WARN PROXY-REFUSED {total} refused model call line(s): the model proxy or endpoint said no"
      " (key, spend cap, quota). Fix that before debugging the harness."
  ]
  for path, hits in found.items():
    out.append(f"WARN   {path}: {len(hits)} line(s)")
    out.extend(f"WARN     {line[:300]}" for line in hits[:SHOW_LINES])
  return "\n".join(out)


def pilot_problem(marker: str, mode: str, now: float, max_age_h: float = PILOT_MAX_AGE_H) -> str | None:
  """Returns why a full run of `mode` may not start, or None when a fresh pilot is recorded."""
  hint = (
      f"run `launch --mode {mode} --pilot` first and read its log; a clean pilot writes {marker}"
      " (or pass --no-pilot-check when a pilot of this exact kit ran elsewhere)"
  )
  try:
    with open(marker, encoding="utf-8") as fh:
      record = json.load(fh)
  except FileNotFoundError:
    return f"no pilot of --mode {mode} on this VM: {hint}"
  except (OSError, ValueError) as exc:
    return f"unreadable pilot marker {marker} ({exc}): {hint}"
  if not isinstance(record, dict) or record.get("mode") != mode:
    got = record.get("mode") if isinstance(record, dict) else None
    return f"the last pilot ran --mode {got}, not {mode}: {hint}"
  finished = record.get("finished")
  if not isinstance(finished, (int, float)):
    return f"pilot marker {marker} has no finish time: {hint}"
  age_h = (now - finished) / 3600
  if age_h < 0 or age_h > max_age_h:
    return f"the pilot of --mode {mode} finished {age_h:.1f} h ago (limit {max_age_h:g} h): {hint}"
  return None


def write_marker(marker: str, mode: str, run_name: str, harness: str, now: float) -> dict:
  """Records a clean pilot of `mode`."""
  record = {"mode": mode, "run_name": run_name, "harness": harness, "finished": now}
  tmp = f"{marker}.tmp"
  with open(tmp, "w", encoding="utf-8") as fh:
    json.dump(record, fh)
  os.replace(tmp, marker)
  return record


def main(argv: list[str] | None = None) -> int:
  parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
  sub = parser.add_subparsers(dest="cmd", required=True)
  p = sub.add_parser("refusals")
  p.add_argument("paths", nargs="+")
  p = sub.add_parser("pilot-check")
  p.add_argument("--marker", required=True)
  p.add_argument("--mode", required=True)
  p.add_argument("--max-age-h", type=float, default=PILOT_MAX_AGE_H)
  p = sub.add_parser("pilot-mark")
  p.add_argument("--marker", required=True)
  p.add_argument("--mode", required=True)
  p.add_argument("--run-name", required=True)
  p.add_argument("--harness", default="")
  args = parser.parse_args(argv)

  if args.cmd == "refusals":
    found = refusals(args.paths)
    print(report_refusals(found))
    return 1 if found else 0
  if args.cmd == "pilot-check":
    problem = pilot_problem(args.marker, args.mode, time.time(), args.max_age_h)
    if problem:
      print(f"error: {problem}", file=sys.stderr)
      return 2
    print(f"PILOT-OK a clean pilot of --mode {args.mode} finished within {args.max_age_h:g} h")
    return 0
  record = write_marker(args.marker, args.mode, args.run_name, args.harness, time.time())
  print(f"PILOT-MARKED {args.marker}: {json.dumps(record)}")
  return 0


if __name__ == "__main__":
  sys.exit(main())
