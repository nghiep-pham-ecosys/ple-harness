"""H1: every model call counts toward the budget and prints a serve.log line."""

import unittest
from unittest import mock

import fakes
from fakes import call, say
import serve


def long_conversation(turns: int = 30, chars: int = 10_000) -> list[dict]:
  """System, task, then `turns` assistant turns with long text and short results."""
  messages = [
      {"role": "system", "content": "synthetic system prompt"},
      {"role": "user", "content": "synthetic task for Example Co"},
  ]
  for n in range(turns):
    messages.append({
        "role": "assistant",
        "content": f"turn {n} " + "x" * chars,
        "tool_calls": [{
            "id": f"c{n}",
            "type": "function",
            "function": {"name": "bash", "arguments": '{"command": "true"}'},
        }],
    })
    messages.append({"role": "tool", "tool_call_id": f"c{n}", "content": "ok"})
  return messages


class CountTest(fakes.AgentCase):

  async def test_agent_call_is_counted_and_logged(self):
    agent = self.agent()
    agent.messages = [{"role": "user", "content": "hello"}]
    self.endpoint.replies.append(say("hi", prompt=1000, cached=600, out=50))
    await agent.complete()
    self.assertEqual(agent.input_used, 1000)
    self.assertEqual(agent.prompt_tokens, 1000)
    self.assertEqual(agent.calls, 1)
    lines = self.log_lines("model call:")
    self.assertEqual(len(lines), 1)
    self.assertIn("model call: 1000 in / 600 cached / 50 out tokens", lines[0])
    self.assertIn("(call 1, used 1000", lines[0])
    self.assertEqual(self.session.usages, [(1000, 50, 600)])

  async def test_notes_call_is_counted_and_logged(self):
    agent = self.agent()
    agent.messages = long_conversation()
    agent.prompt_tokens = 95_000
    self.endpoint.replies.append(say("synthetic notes", prompt=70_000, cached=10))
    self.assertTrue(await agent.compact())
    self.assertEqual(len(self.endpoint.requests), 1)
    self.assertEqual(agent.input_used, 70_000)
    self.assertEqual(agent.calls, 1)
    notes = [l for l in self.log_lines("model call:") if "(notes 1" in l]
    self.assertEqual(len(notes), 1)
    self.assertIn("70000 in / 10 cached", notes[0])
    self.assertEqual(self.session.usages[0][0], 70_000)

  async def test_call_without_usage_counts_the_estimate(self):
    agent = self.agent()
    agent.messages = [{"role": "user", "content": "y" * 4000}]
    self.endpoint.replies.append(say("hi", usage=False))
    await agent.complete()
    self.assertGreaterEqual(agent.input_used, 1000)
    self.assertEqual(agent.input_used, agent.estimate_prompt_tokens())
    self.assertIn("estimated", self.log_lines("model call:")[0])

  async def test_budget_stops_the_run_after_one_call_over(self):
    with mock.patch.object(serve, "TOKEN_BUDGET", 5000):
      agent = self.agent()
      self.endpoint.replies.extend([
          call("bash", {"command": "true"}, prompt=6000),
          say("synthetic summary", prompt=6100),
      ])
      answer = await agent.run()
    self.assertEqual(answer, "synthetic summary")
    self.assertEqual(len(self.endpoint.requests), 2)
    self.assertEqual(agent.input_used, 12_100)
    self.assertIn("budget for this task is used up", str(self.endpoint.requests[1]["messages"][-1]))


if __name__ == "__main__":
  unittest.main()
