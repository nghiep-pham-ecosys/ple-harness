"""I4: phase budgets from checklist to packaging, tracked from tool activity."""

import os
import re
import unittest
from unittest import mock

import fakes
from fakes import call, say
import serve

DEFAULT = serve.phase_shares("1")
OTHER_NOTES = ("[Package checkpoint", "[Half of your", "[Most of your", "[No progress")


class SharesTest(unittest.TestCase):

  def test_off_and_default(self):
    for text in ("", "0", "off"):
      self.assertIsNone(serve.phase_shares(text))
    self.assertEqual(len(DEFAULT), len(serve.PHASES))
    self.assertAlmostEqual(sum(DEFAULT), 1.0)
    self.assertEqual(serve.phase_shares(serve.DEFAULT_PHASE_BUDGETS), DEFAULT)

  def test_a_list_is_scaled_and_missing_phases_get_nothing(self):
    shares = serve.phase_shares("understand=1, compute=3")
    self.assertEqual(shares, (0.25, 0.0, 0.0, 0.75, 0.0, 0.0))

  def test_bad_lists_are_refused(self):
    for text in ("reading=0.5", "compute", "draft=-1", "draft=0"):
      with self.assertRaises(ValueError):
        serve.phase_shares(text)

  def test_submission_sets_the_default_shares(self):
    with open(os.path.join(fakes.ROOT, "submission.yaml"), encoding="utf-8") as fh:
      found = re.findall(r'^\s*PHASE_BUDGETS:\s*"([^"]+)"', fh.read(), re.M)
    self.assertEqual(len(found), 1)
    self.assertEqual(serve.phase_shares(found[0]), DEFAULT)


class PhaseOfTest(unittest.TestCase):

  def setUp(self):
    self.work = mock.patch.object(serve, "WORK", "/w/work")
    self.work.start()
    self.addCleanup(self.work.stop)

  def phase(self, name, args, phase, deliverables=()):
    return serve.phase_of(name, args, phase, list(deliverables), "/w")

  def test_reading_never_moves_the_phase(self):
    self.assertEqual(self.phase("read_file", {"path": "spec.pdf"}, 0), 0)
    self.assertEqual(self.phase("bash", {"command": "ls -la; cat data/a.csv"}, 0), 0)
    self.assertEqual(self.phase("bash", {"command": "python3 -c 'print(1)'"}, 0), 0)
    self.assertEqual(self.phase("read_doc", {"path": "spec.pdf"}, 1), 1)

  def test_checklist_and_draft(self):
    self.assertEqual(self.phase("write_file", {"path": "/w/work/checklist.md"}, 0), 1)
    self.assertEqual(
        self.phase("bash", {"command": "cat > /w/work/checklist.md <<'EOF'\n- a\nEOF"}, 0), 1
    )
    self.assertEqual(self.phase("write_file", {"path": "output/result.csv"}, 1), 2)
    self.assertEqual(self.phase("write_file", {"path": "memo.docx"}, 0, ["/w/memo.docx"]), 2)
    self.assertEqual(self.phase("write_file", {"path": "/w/work/package.py"}, 1), 2)
    self.assertEqual(self.phase("bash", {"command": "python3 /w/work/package.py"}, 1), 2)
    self.assertEqual(self.phase("bash", {"command": "echo a,b > out/report.csv 2>/dev/null"}, 1), 1)
    self.assertEqual(self.phase("bash", {"command": "echo a,b > output/report.csv"}, 1), 2)

  def test_compute_verify_and_package(self):
    self.assertEqual(self.phase("bash", {"command": "python3 /w/work/solve.py"}, 2), 3)
    self.assertEqual(self.phase("write_file", {"path": "/w/work/solve.py"}, 2), 3)
    self.assertEqual(self.phase("site__solver", {"x": 1}, 2), 3)
    self.assertEqual(self.phase("site__solver", {"x": 1}, 1), 1)
    self.assertEqual(self.phase("read_file", {"path": "/w/work/checklist.md"}, 3), 4)
    self.assertEqual(self.phase("read_file", {"path": "/w/work/checklist.md"}, 2), 2)
    self.assertEqual(self.phase("bash", {"command": "python3 /w/work/check_outputs.py"}, 3), 4)
    self.assertEqual(self.phase("bash", {"command": "python3 /w/work/package.py"}, 4), 5)
    self.assertEqual(self.phase("bash", {"command": "cd output && zip -r sub.zip ."}, 4), 5)
    # never back
    self.assertEqual(self.phase("write_file", {"path": "/w/work/checklist.md"}, 4), 4)


class PhaseRunTest(fakes.AgentCase):

  async def asyncSetUp(self):
    await super().asyncSetUp()
    for p in (
        mock.patch.object(serve, "PHASE_SHARES", DEFAULT),
        mock.patch.object(serve, "TOKEN_BUDGET", 10_000),
    ):
      p.start()
      self.patches.append(p)

  def tool_results(self):
    """The tool results of the longest request, in order."""
    return [
        m["content"]
        for m in self.endpoint.requests[-1]["messages"]
        if m["role"] == "tool"
    ]

  async def test_notes_move_the_agent_on_once_per_phase_and_never_stack(self):
    agent = self.agent()

    def reply(body):
      if body.get("tool_choice") == "none":
        return say("synthetic summary", prompt=100)
      return call("bash", {"command": "true"}, prompt=500)  # 5 % a call

    self.endpoint.replies.extend([reply] * 30)
    self.assertEqual(await agent.run(), "synthetic summary")
    results = self.tool_results()
    phase_notes = [(n, r) for n, r in enumerate(results, 1) if "[Phase budget" in r]
    # understand ends at 10 % (call 2), checklist at 15 % (call 3), draft at
    # 27 %: due at call 6, where the 30 % package checkpoint holds it back to
    # call 7; compute ends at 70 % (call 14), verify at 82 % (call 17)
    self.assertEqual([n for n, _ in phase_notes], [2, 3, 7, 14, 17])
    targets = [re.search(r"Move on to (\w+)", r).group(1) for _, r in phase_notes]
    self.assertEqual(targets, ["checklist", "draft", "compute", "verify", "package"])
    self.assertIn("[Package checkpoint: 30 %", results[5])
    for r in results:
      if "[Phase budget" in r:
        self.assertFalse(any(o in r for o in OTHER_NOTES), r)
    self.assertEqual(agent.phase_notes, 5)
    self.assertEqual(agent.phase, len(serve.PHASES) - 1)
    self.assertEqual(len(self.log_lines("phase: ")), 5)
    system = self.endpoint.requests[0]["messages"][0]["content"]
    self.assertIn("planned in phases", system)
    self.assertIn("draft every deliverable 12 %", system)

  async def test_activity_moves_the_phase_without_notes(self):
    agent = self.agent(instruction="Save the result as output/result.csv.")
    work = self.work
    self.endpoint.replies.extend([
        call("write_file", {"path": f"{work}/checklist.md", "content": "- output/result.csv"}, prompt=100),
        call("write_file", {"path": "output/result.csv", "content": "a,b\n1,2\n"}, prompt=100),
        call("bash", {"command": "python3 -c 'print(2 * 3)'"}, prompt=100),
        call("read_file", {"path": f"{work}/checklist.md"}, prompt=100),
        call("bash", {"command": f"python3 {work}/package.py || true"}, prompt=100),
        say("finished", prompt=100),
    ])
    self.assertEqual(await agent.run(), "finished")
    self.assertEqual(agent.phase, 5)
    self.assertEqual(agent.phase_notes, 0)
    self.assertEqual(
        [l.split()[1] for l in agent.phase_log],
        ["checklist", "draft", "compute", "verify", "package"],
    )
    self.assertTrue(all(l.endswith("(activity)") for l in agent.phase_log))

  async def test_files_found_by_a_probe_skip_the_early_notes(self):
    os.makedirs(self.work)
    for name in ("checklist.md", "package.py"):
      with open(os.path.join(self.work, name), "w", encoding="utf-8") as fh:
        fh.write("synthetic")
    agent = self.agent()
    self.endpoint.replies.extend([
        call("bash", {"command": "true"}, prompt=1_200),  # 12 %: understand is spent
        say("finished", prompt=100),
    ])
    self.assertEqual(await agent.run(), "finished")
    self.assertEqual(agent.phase, serve.PHASES.index("draft"))
    self.assertEqual(agent.phase_notes, 0)
    self.assertFalse(any("[Phase budget" in r for r in self.tool_results()))
    self.assertTrue(all(l.endswith("(files)") for l in agent.phase_log))

  async def test_a_jump_gives_one_note_for_the_phase_the_budget_reached(self):
    agent = self.agent()
    self.endpoint.replies.extend([
        call("bash", {"command": "true"}, prompt=7_500),  # 75 %: H4 and H6 notes
        call("bash", {"command": "true"}, prompt=100),
        say("finished", prompt=100),
    ])
    await agent.run()
    results = self.tool_results()
    self.assertNotIn("[Phase budget", results[0])
    self.assertIn("Move on to verify", results[1])
    self.assertEqual(agent.phase_notes, 1)


class PhaseOffTest(fakes.AgentCase):

  async def test_no_token_budget_means_no_phases(self):
    with mock.patch.object(serve, "PHASE_SHARES", DEFAULT):
      agent = self.agent()
      self.endpoint.replies.extend(
          [call("bash", {"command": "true"}, prompt=50_000)] * 3 + [say("finished")]
      )
      await agent.run()
    self.assertFalse(agent.phases)
    self.assertEqual(agent.phase_notes, 0)
    self.assertNotIn("planned in phases", self.endpoint.requests[0]["messages"][0]["content"])


if __name__ == "__main__":
  unittest.main()
