"""I5: a reviewer pass before the final answer (synthetic data, no model)."""

import json
import os
import unittest
from unittest import mock

import fakes
from fakes import call, fail, say
import serve

CHECKLIST = """# Checklist

## Deliverables
- [ ] out/summary.csv: totals per zone (Example Co site)

## Hard requirements
- every zone total within 1 % of the survey sum
- no zone left empty
"""

UNMET = (
    "UNMET: zone totals within 1 % - no check covered it\n"
    "- UNMET: no zone left empty - the last check printed FAIL for zone B"
)


def is_review(body):
  return body["messages"][0]["content"] == serve.REVIEW_SYSTEM


class ReviewTest(fakes.AgentCase):

  async def asyncSetUp(self):
    await super().asyncSetUp()
    patch = mock.patch.object(serve, "REVIEW_PASS", True)
    patch.start()
    self.patches.append(patch)

  def checklist(self, text=CHECKLIST):
    os.makedirs(self.work, exist_ok=True)
    with open(os.path.join(self.work, "checklist.md"), "w", encoding="utf-8") as fh:
      fh.write(text)

  def script(self, agent_replies, review_reply=say(UNMET)):
    """Answers review requests with `review_reply`, others in order."""
    replies = list(agent_replies)

    def answer(body):
      if is_review(body):
        return review_reply(body) if callable(review_reply) else review_reply
      if body.get("tool_choice") == "none":
        return say("final summary")
      return replies.pop(0) if replies else say("done")

    self.endpoint.replies.extend([answer] * 40)

  def reviews(self):
    return [r for r in self.endpoint.requests if is_review(r)]

  def notes(self, request, mark):
    return [
        m["content"]
        for m in request["messages"]
        if m["role"] == "user" and mark in str(m["content"])
    ]

  async def test_unmet_items_go_back_once(self):
    self.checklist()
    agent = self.agent()
    self.script([say("all done"), say("done; zone totals and empty zones are unchecked")])
    self.assertEqual(
        await agent.run(), "done; zone totals and empty zones are unchecked"
    )
    self.assertEqual(len(self.endpoint.requests), 3)
    review = self.endpoint.requests[1]
    self.assertTrue(is_review(review))
    # no tools, only the system prompt and one user message with three parts
    self.assertNotIn("tools", review)
    self.assertNotIn("tool_choice", review)
    self.assertEqual(len(review["messages"]), 2)
    asked = review["messages"][1]["content"]
    self.assertIn("every zone total within 1 %", asked)
    self.assertIn("Files (size in bytes, path):", asked)
    self.assertIn(os.path.join(self.work, "checklist.md"), asked)
    self.assertIn("ran no check script", asked)
    self.assertNotIn(agent.session.instruction, asked)  # the task is not shown
    notes = self.notes(self.endpoint.requests[2], "[Review before you finish")
    self.assertEqual(len(notes), 1)
    self.assertIn("- zone totals within 1 % - no check covered it", notes[0])
    self.assertIn("- no zone left empty - the last check printed FAIL", notes[0])
    self.assertEqual(len(self.log_lines("review: 2 unmet items")), 1)

  async def test_reviewer_call_is_counted(self):
    self.checklist()
    agent = self.agent()
    self.script([say("all done"), say("stated")])
    await agent.run()
    self.assertEqual(agent.calls, 3)
    lines = self.log_lines("model call:")
    self.assertEqual(len(lines), 3)
    self.assertIn("(review 2,", lines[1])
    self.assertEqual(len(agent.session.usages), 3)
    used = sum(u[0] for u in agent.session.usages)
    self.assertEqual(agent.input_used, used)

  async def test_all_met_ends_the_run(self):
    self.checklist()
    agent = self.agent()
    self.script([say("all done")], review_reply=say("ALL MET"))
    self.assertEqual(await agent.run(), "all done")
    self.assertEqual(len(self.endpoint.requests), 2)
    self.assertEqual(len(self.log_lines("review: 0 unmet items")), 1)

  async def test_one_round_with_the_deliverable_check(self):
    self.checklist()
    with mock.patch.object(serve, "DELIVERABLE_CHECK", True):
      agent = self.agent(instruction="Save the totals as output/result.csv.")
      self.script([say("all done"), say("result.csv could not be made")])
      self.assertEqual(await agent.run(), "result.csv could not be made")
    # agent, reviewer, agent: the two checks share one round
    self.assertEqual(len(self.endpoint.requests), 3)
    self.assertEqual(len(self.reviews()), 1)
    # the reviewer saw the deliverable check's findings
    asked = self.reviews()[0]["messages"][1]["content"]
    self.assertIn("deliverable check: 2 files, 2 problems", asked)
    self.assertIn("MISSING " + os.path.join(self.root, "output/result.csv"), asked)
    last = self.endpoint.requests[2]["messages"]
    both = [m for m in last if m["role"] == "user" and "[Review before" in str(m["content"])]
    self.assertEqual(len(both), 1)
    self.assertIn("[Deliverable check before you finish", both[0]["content"])
    self.assertLess(
        both[0]["content"].index("[Deliverable check"),
        both[0]["content"].index("[Review before"),
    )

  async def test_last_check_output_is_seen(self):
    self.checklist()
    os.makedirs(self.work, exist_ok=True)
    script = os.path.join(self.work, "check_totals.py")
    with open(script, "w", encoding="utf-8") as fh:
      fh.write("print('zone A ok')\nprint('FAIL zone B: empty')\n")
    agent = self.agent()
    self.script([
        call("bash", {"command": f"python3 {script}"}),
        call("bash", {"command": "echo not a check"}),
        say("all done"),
        say("stated"),
    ])
    await agent.run()
    asked = self.reviews()[0]["messages"][1]["content"]
    self.assertIn(f"Model call 1 of 3 ran: python3 {script}", asked)
    self.assertIn("FAIL zone B: empty", asked)
    self.assertNotIn("not a check", asked)
    self.assertIn(f"{len(open(script).read())} {script}", asked)

  async def test_check_tool_counts_as_a_check(self):
    agent = self.agent()
    agent.mcp["site__validate_model"] = (None, {"name": "validate_model"})
    agent.mcp["site__read_model"] = (None, {"name": "read_model"})
    agent.note_check("site__read_model", {}, "read")
    self.assertIsNone(agent.last_check)
    agent.note_check("mcp_call", {"tool": "site__validate_model"}, "3 clashes")
    self.assertEqual(agent.last_check[1:], ("task tool site__validate_model", "3 clashes"))
    agent.note_check("bash", {"command": "cat check.py"}, "source")
    self.assertEqual(agent.last_check[2], "3 clashes")  # reading is no check
    agent.note_check("bash", {"command": "pytest -q tests/"}, "1 failed")
    self.assertEqual(agent.last_check[2], "1 failed")

  async def test_fix_round_is_capped(self):
    self.checklist()
    agent = self.agent()
    with mock.patch.object(serve, "REVIEW_FIX_CALLS", 2):
      self.script([say("all done")] + [call("bash", {"command": "true"})] * 10)
      self.assertEqual(await agent.run(), "final summary")
    # agent, reviewer, 2 fix calls, the summary call without tools
    self.assertEqual(agent.calls, 5)
    last = self.endpoint.requests[-1]
    self.assertEqual(last["tool_choice"], "none")
    self.assertIn("used up", last["messages"][-1]["content"])

  async def test_prompt_and_output_are_bounded(self):
    self.checklist("- item\n" * 5_000)
    os.makedirs(self.work, exist_ok=True)
    for n in range(400):
      with open(os.path.join(self.work, f"part_{n:03}.txt"), "w") as fh:
        fh.write("x")
    agent = self.agent()
    agent.last_check = (1, "python3 /tmp/work/check.py " + "y" * 2_000, "z" * 50_000)
    agent.final_report = "deliverable check: 1 files, 1 problems\n  " + "w" * 5_000
    self.script([say("all done"), say("stated")])
    await agent.run()
    review = self.reviews()[0]
    asked = review["messages"][1]["content"]
    # three parts, each clipped, plus their headings and clip markers
    self.assertLessEqual(len(asked), 3 * serve.REVIEW_PART_CHARS + 400)
    self.assertLessEqual(
        len(json.dumps(review["messages"])) // 4,
        (len(serve.REVIEW_SYSTEM) + 3 * serve.REVIEW_PART_CHARS) // 4 + 500,
    )
    self.assertEqual(review["max_completion_tokens"], serve.REVIEW_OUTPUT_TOKENS)
    # the agent's own output limit is unchanged
    self.assertEqual(self.endpoint.requests[-1]["max_completion_tokens"], 32000)

  async def test_without_checklist_no_review(self):
    agent = self.agent()
    self.script([say("all done")])
    self.assertEqual(await agent.run(), "all done")
    self.assertEqual(self.reviews(), [])
    self.assertIn("review: skipped, no checklist.md", agent.session.logs)

  async def test_no_budget_no_review(self):
    self.checklist()
    with mock.patch.object(serve, "TOKEN_BUDGET", 10_000):
      agent = self.agent()
      agent.input_used = 9_900
      self.assertEqual(await agent.review(), "")
    self.assertEqual(self.reviews(), [])
    self.assertIn("review: skipped, no budget or time for it", agent.session.logs)

  async def test_failed_review_is_not_repeated(self):
    self.checklist()
    agent = self.agent()
    self.script([say("all done")], review_reply=fail(500))
    self.assertEqual(await agent.run(), "all done")
    self.assertEqual(len(self.reviews()), 1)
    self.assertEqual(len(self.log_lines("review: failed")), 1)
    self.assertEqual(await agent.review(), "")
    self.assertEqual(len(self.reviews()), 1)

  async def test_off_switch(self):
    self.checklist()
    with mock.patch.object(serve, "REVIEW_PASS", False):
      agent = self.agent()
      self.script([say("all done")])
      self.assertEqual(await agent.run(), "all done")
    self.assertEqual(len(self.endpoint.requests), 1)
    self.assertEqual(agent.fix_until, 0)

  def test_unmet_lines_are_parsed(self):
    lines = [
        "UNMET: a - b",
        "- UNMET: c",
        "1. **UNMET**: d",
        "unmet - e",
        "ALL MET",
        "The UNMET items are below",
    ]
    found = [m.group(1) for m in map(serve.UNMET_RE.match, lines) if m]
    self.assertEqual(found, ["a - b", "c", "d", "e"])


if __name__ == "__main__":
  unittest.main()
