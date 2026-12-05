"""H6: a 10 M token budget, every call counted, with notes at 50 % and 80 %."""

import os
import re
import unittest
from unittest import mock

import fakes
from fakes import call, say
import serve


class BudgetTest(fakes.AgentCase):

  def test_submission_sets_a_10_m_budget(self):
    with open(os.path.join(fakes.ROOT, "submission.yaml"), encoding="utf-8") as fh:
      text = fh.read()
    self.assertEqual(re.findall(r'^\s*TOKEN_BUDGET:\s*"(\d+)"', text, re.M), ["10000000"])
    self.assertEqual(re.findall(r'^\s*COMPACT_TARGET_TOKENS:\s*"(\d+)"', text, re.M), ["60000"])

  def test_budget_notes_at_half_and_80_percent(self):
    self.assertEqual([share for share, _ in serve.BUDGET_NOTES], [0.5, 0.8])

  async def test_run_stops_within_one_call_of_the_budget(self):
    with mock.patch.object(serve, "TOKEN_BUDGET", 10_000_000):
      agent = self.agent()

      def reply(body):
        if body.get("tool_choice") == "none":
          return say("synthetic summary", prompt=100)
        return call("bash", {"command": "true"}, prompt=2_600_000)

      self.endpoint.replies.extend([reply] * 8)
      self.assertEqual(await agent.run(), "synthetic summary")
    # 4 calls pass 10 M (10.4 M), then the summary call
    self.assertEqual(len(self.endpoint.requests), 5)
    self.assertEqual(agent.input_used, 10_400_100)
    last = "\n".join(str(m.get("content")) for m in self.endpoint.requests[-1]["messages"])
    self.assertEqual(last.count("[Half of your model budget is used."), 1)
    self.assertEqual(last.count("[Most of your model budget is used."), 1)
    self.assertIn("budget for this task is used up", last)


if __name__ == "__main__":
  unittest.main()
