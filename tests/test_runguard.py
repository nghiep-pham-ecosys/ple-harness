"""ple-harness#43: the run kit's guards (scripts/runguard.py, scripts/vm-second-model.sh).

Lessons behind them: a benchmark VM without docker buildx built no task image (S23); six fast task failures were the
model proxy answering 403 "spend cap breached" (S23); a run kit never dry-run stopped at launch twice (S24). All data
here is synthetic and no cloud or model is called.
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

import fakes
from fakes import fail
import openai

sys.path.insert(0, os.path.join(fakes.ROOT, "scripts"))
import runguard  # noqa: E402

KIT = os.path.join(fakes.ROOT, "scripts", "vm-second-model.sh")
INPUTS = ["--project", "example-project", "--account", "dev@example.com", "--bucket", "example-bucket",
          "--zone", "us-central1-a"]


class RefusalTest(unittest.TestCase):

  def test_finds_refused_calls(self):
    lines = [
        "litellm.exceptions.PermissionDeniedError: VertexAIException - spend cap breached",
        "POST /v1/chat/completions HTTP/1.1 403 Forbidden",
        "status_code: 403, message: denied",
        "Error code: 401 - {'error': 'invalid key'}",
        "429 RESOURCE_EXHAUSTED: Quota exceeded for aiplatform.googleapis.com",
        "litellm.BudgetExceededError: Budget has been exceeded",
        "MODEL-REFUSED HTTP 403 after 0 call(s): synthetic",
    ]
    self.assertEqual(runguard.refusal_lines(lines), lines)

  def test_ignores_numbers_that_only_contain_403(self):
    lines = [
        "model call: 14030 prompt tokens, 403 output tokens",
        "task id call_403_12 finished",
        "POST /v1/chat/completions HTTP/1.1 200 OK",
        "context: compacted 140,403 -> 60,000 tokens",
    ]
    self.assertEqual(runguard.refusal_lines(lines), [])

  def test_scans_logs_in_a_run_folder_and_reports_them(self):
    with tempfile.TemporaryDirectory() as tmp:
      os.makedirs(os.path.join(tmp, "run", "task-a"))
      with open(os.path.join(tmp, "proxy.log"), "w", encoding="utf-8") as fh:
        fh.write("ok line\nHTTP/1.1 403 Forbidden: spend cap breached\n")
      with open(os.path.join(tmp, "run", "task-a", "serve.log"), "w", encoding="utf-8") as fh:
        fh.write("MODEL-REFUSED HTTP 403 after 0 call(s): synthetic\n")
      with open(os.path.join(tmp, "run", "task-a", "out.bin"), "w", encoding="utf-8") as fh:
        fh.write("HTTP 403\n")  # not a log file: skipped
      found = runguard.refusals([os.path.join(tmp, "proxy.log"), os.path.join(tmp, "run")])
      self.assertEqual(sorted(os.path.basename(p) for p in found), ["proxy.log", "serve.log"])
      report = runguard.report_refusals(found)
      self.assertTrue(report.startswith("WARN PROXY-REFUSED 2 "))
      self.assertIn("spend cap breached", report)
      with contextlib.redirect_stdout(io.StringIO()) as out:
        self.assertEqual(runguard.main(["refusals", os.path.join(tmp, "proxy.log")]), 1)
        self.assertEqual(runguard.main(["refusals", os.path.join(tmp, "missing.log")]), 0)
      self.assertIn("PROXY-OK", out.getvalue())

  def test_clean_logs_report_ok(self):
    self.assertTrue(runguard.report_refusals({}).startswith("PROXY-OK "))


class PilotGateTest(unittest.TestCase):

  def setUp(self):
    self.tmp = tempfile.TemporaryDirectory()
    self.marker = os.path.join(self.tmp.name, "pilot-gpt-oss.json")
    self.now = 1_800_000_000.0

  def tearDown(self):
    self.tmp.cleanup()

  def test_full_run_without_a_pilot_is_refused(self):
    problem = runguard.pilot_problem(self.marker, "gpt-oss", self.now)
    self.assertIn("no pilot of --mode gpt-oss", problem)
    self.assertIn("launch --mode gpt-oss --pilot", problem)

  def test_a_fresh_pilot_of_the_same_mode_passes(self):
    runguard.write_marker(self.marker, "gpt-oss", "gpt-oss-pilot", "abc123", self.now - 3600)
    self.assertIsNone(runguard.pilot_problem(self.marker, "gpt-oss", self.now))

  def test_a_pilot_of_another_mode_is_refused(self):
    runguard.write_marker(self.marker, "gemini-full", "c-gemini-pilot", "abc123", self.now - 60)
    self.assertIn("not gpt-oss", runguard.pilot_problem(self.marker, "gpt-oss", self.now))

  def test_a_stale_pilot_is_refused(self):
    runguard.write_marker(self.marker, "gpt-oss", "gpt-oss-pilot", "abc123", self.now - 25 * 3600)
    self.assertIn("25.0 h ago", runguard.pilot_problem(self.marker, "gpt-oss", self.now))

  def test_a_broken_marker_is_refused(self):
    with open(self.marker, "w", encoding="utf-8") as fh:
      fh.write("{not json")
    self.assertIn("unreadable", runguard.pilot_problem(self.marker, "gpt-oss", self.now))

  def test_cli_marks_then_passes(self):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
      self.cli_marks_then_passes()

  def cli_marks_then_passes(self):
    self.assertEqual(runguard.main(["pilot-check", "--marker", self.marker, "--mode", "gpt-oss"]), 2)
    runguard.main(["pilot-mark", "--marker", self.marker, "--mode", "gpt-oss", "--run-name", "p", "--harness", "x"])
    with open(self.marker, encoding="utf-8") as fh:
      self.assertEqual(json.load(fh)["mode"], "gpt-oss")
    self.assertEqual(runguard.main(["pilot-check", "--marker", self.marker, "--mode", "gpt-oss"]), 0)


class RunKitPreflightTest(unittest.TestCase):
  """Runs the real script's `preflight` action with a fake `docker` first on PATH."""

  def setUp(self):
    self.tmp = tempfile.TemporaryDirectory()
    self.home = os.path.join(self.tmp.name, "home")
    self.bin = os.path.join(self.tmp.name, "bin")
    os.makedirs(self.home)
    os.makedirs(self.bin)

  def tearDown(self):
    self.tmp.cleanup()

  def fake_docker(self, buildx_ok: bool):
    body = ('echo "github.com/docker/buildx v0.30.0 synthetic"; exit 0' if buildx_ok
            else "echo \"docker: 'buildx' is not a docker command.\" >&2; exit 1")
    path = os.path.join(self.bin, "docker")
    with open(path, "w", encoding="utf-8") as fh:
      fh.write(f'#!/usr/bin/env bash\nif [ "$1" = buildx ]; then {body}; fi\nexit 0\n')
    os.chmod(path, 0o755)

  def preflight(self, *flags):
    env = {**os.environ, "HOME": self.home, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
    return subprocess.run(["bash", KIT, "preflight", *INPUTS, *flags], capture_output=True, text=True,
                          env=env, timeout=60, check=False)

  def test_missing_buildx_stops_with_an_install_hint(self):
    self.fake_docker(buildx_ok=False)
    res = self.preflight("--mode", "gpt-oss", "--pilot")
    self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
    self.assertIn("docker buildx is missing", res.stderr)
    self.assertIn("apt-get install -y docker-buildx-plugin", res.stderr)

  def test_full_run_needs_a_pilot_first(self):
    self.fake_docker(buildx_ok=True)
    res = self.preflight("--mode", "gpt-oss")
    self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
    self.assertIn("BUILDX-OK", res.stdout)
    self.assertIn("no pilot of --mode gpt-oss", res.stderr)

  def test_pilot_run_and_fresh_marker_pass(self):
    self.fake_docker(buildx_ok=True)
    self.assertEqual(self.preflight("--mode", "gemini-full", "--pilot").returncode, 0)
    runguard.write_marker(os.path.join(self.home, "pilot-gemini-full.json"), "gemini-full", "c-gemini-pilot",
                          "abc123", time.time() - 60)
    res = self.preflight("--mode", "gemini-full")
    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
    self.assertIn("PILOT-OK", res.stdout)

  def test_no_pilot_check_is_loud(self):
    self.fake_docker(buildx_ok=True)
    res = self.preflight("--mode", "gpt-oss", "--no-pilot-check")
    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
    self.assertIn("WARN pilot gate skipped", res.stdout)

  def test_gemini_pilot_runs_one_task_without_export(self):
    res = subprocess.run(["bash", KIT, "plan", *INPUTS, "--mode", "gemini-full", "--pilot"], capture_output=True,
                         text=True, timeout=60, check=False)
    self.assertEqual(res.returncode, 0, res.stderr)
    self.assertIn("export=off (--no-export)", res.stdout)
    self.assertIn("tasks=landscape-sheet-revision ", res.stdout)

  def test_run_calls_every_guard(self):
    with open(KIT, encoding="utf-8") as fh:
      text = fh.read()
    run = text[text.index("do_run() {"):text.index("finish() {")]
    for needle in ("do_preflight", "refusals", "pilot-mark"):
      self.assertIn(needle, run)
    setup = text[text.index("do_setup() {"):text.index("do_load() {")]
    self.assertIn("check_buildx", setup)


class RefusedCallTest(fakes.AgentCase):

  async def test_a_403_is_named_in_stderr_and_the_task_log(self):
    agent = self.agent()
    self.endpoint.replies.append(fail(403, "spend cap breached (synthetic)"))
    with self.assertRaises(openai.PermissionDeniedError):
      await agent.run()
    lines = self.log_lines("MODEL-REFUSED")
    self.assertEqual(len(lines), 1)
    self.assertIn("HTTP 403", lines[0])
    self.assertIn("spend cap breached", lines[0])
    self.assertTrue(any(l.startswith("MODEL-REFUSED HTTP 403") for l in self.session.logs))
    self.assertEqual(len(self.endpoint.requests), 1)  # a refusal is not retried


if __name__ == "__main__":
  unittest.main()
