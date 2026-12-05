"""H4: package checkpoints at 30/50/80 % of budget or time; one package.py."""

import os
import time
import unittest
from unittest import mock

import fakes
from fakes import call, say
import serve

TASK = (
    "Inputs are in data/loads.csv and the survey is in survey.pdf (see e.g. Table 3.2, v1.5)."
    " Write the memo to memo.docx. Save the final package as output/submission.zip and"
    " also report.md. Details: https://example.com/spec.pdf"
)


class PackageTest(fakes.AgentCase):

  def touch(self, rel, age=0):
    path = os.path.join(self.root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
      fh.write("synthetic")
    when = time.time() - age
    os.utime(path, (when, when))
    return path

  def note_in(self, request):
    return [
        m["content"]
        for m in request["messages"]
        if m["role"] == "tool" and "[Package checkpoint" in m["content"]
    ]

  async def test_deliverables_come_from_the_task_text(self):
    self.touch("data/loads.csv")
    agent = self.agent(instruction=TASK)
    await agent.find_deliverables()
    self.assertEqual(
        sorted(agent.deliverables),
        sorted(os.path.join(self.root, p) for p in ("memo.docx", "output/submission.zip", "report.md")),
    )

  def test_named_files_skip_abbreviations_and_numbers(self):
    named = dict(serve.named_files(TASK, "/w"))
    self.assertIn("/w/data/loads.csv", named)
    self.assertFalse(named["/w/survey.pdf"])
    self.assertTrue(named["/w/memo.docx"])
    self.assertFalse(any("e.g" in p or "3.2" in p or "1.5" in p for p in named))
    self.assertFalse(any("example.com" in p for p in named))

  async def test_missing_deliverable_gets_a_note_at_30_and_50_percent(self):
    with mock.patch.object(serve, "TOKEN_BUDGET", 10_000):
      agent = self.agent(instruction="Save the result as output/result.csv.")
      self.endpoint.replies.extend([
          call("bash", {"command": "true"}, prompt=3_500),
          call("bash", {"command": "true"}, prompt=500),
          call("bash", {"command": "true"}, prompt=1_500),
          say("finished", prompt=100),
      ])
      self.assertEqual(await agent.run(), "finished")
    first = self.note_in(self.endpoint.requests[1])
    self.assertEqual(len(first), 1)
    self.assertIn("Package checkpoint: 30 %", first[0])
    self.assertIn("missing: " + os.path.join(self.root, "output/result.csv"), first[0])
    self.assertIn("package.py", first[0])
    self.assertEqual(len(self.note_in(self.endpoint.requests[2])), 1)  # 40 %: none new
    notes = self.note_in(self.endpoint.requests[3])
    self.assertEqual(len(notes), 2)
    self.assertIn("50 %", notes[1])

  async def test_fresh_deliverable_gets_no_note(self):
    with mock.patch.object(serve, "TOKEN_BUDGET", 10_000):
      agent = self.agent(instruction="Save the result as output/result.csv.")
      self.endpoint.replies.extend([
          call("bash", {"command": "mkdir -p output && echo a > output/result.csv"}, prompt=3_500),
          say("finished", prompt=100),
      ])
      await agent.run()
    self.assertEqual(self.note_in(self.endpoint.requests[1]), [])

  async def test_deliverable_older_than_25_calls_is_stale(self):
    agent = self.agent()
    agent.deliverables = [self.touch("output/result.csv", age=1000)]
    now = time.time()
    agent.call_times = [now - 2000] * 5 + [now - 500] * 25
    note = await agent.package_check(0.5)
    self.assertIn("not changed in the last 25 calls", note)
    agent.call_times = [now - 2000] * 20  # fewer than 25 calls, written after the start
    agent.started = now - 3000
    self.assertEqual(await agent.package_check(0.5), "")

  async def test_without_named_deliverables_package_py_is_checked(self):
    agent = self.agent()
    note = await agent.package_check(0.3)
    self.assertIn("package.py does not exist yet", note)
    os.makedirs(self.work)
    with open(os.path.join(self.work, "package.py"), "w") as fh:
      fh.write("print('synthetic')\n")
    self.assertEqual(await agent.package_check(0.3), "")

  def test_time_share_counts_like_the_budget(self):
    agent = self.agent(timeout=1000, left=650)
    self.assertAlmostEqual(agent.used_share(), 0.35)

  def test_system_prompt_asks_for_package_py(self):
    self.assertIn("/tmp/work/package.py", serve.SYSTEM)


if __name__ == "__main__":
  unittest.main()
