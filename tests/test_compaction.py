"""H2: compaction cuts the prompt down to a target in one pass, and holds."""

import json
import os
import unittest

import fakes
from fakes import fail, say
import serve


def conversation(turns=200, reasoning=3000, args=2000, result=8000):
  """A synthetic tool loop: each turn has reasoning, a long call and a long result."""
  messages = [
      {"role": "system", "content": "synthetic system prompt"},
      {"role": "user", "content": "synthetic task: size a beam for Acme"},
  ]
  for n in range(turns):
    messages.append({
        "role": "assistant",
        "content": f"step {n}",
        "reasoning_content": "r" * reasoning,
        "tool_calls": [{
            "id": f"c{n}",
            "type": "function",
            "extra_content": {"google": {"thought_signature": f"sig{n}"}},
            "function": {
                "name": "bash",
                "arguments": json.dumps({"command": "python3 -c " + "a" * args}),
            },
        }],
    })
    messages.append({
        "role": "tool",
        "tool_call_id": f"c{n}",
        "content": f"result {n} " + "b" * result,
    })
  return messages


class CompactionTest(fakes.AgentCase):

  def write_work(self, name, text):
    os.makedirs(self.work, exist_ok=True)
    with open(os.path.join(self.work, name), "w", encoding="utf-8") as fh:
      fh.write(text)

  def assert_valid(self, messages):
    """Every tool result follows the call it answers; arguments are JSON objects."""
    self.assertEqual(messages[0]["role"], "system")
    self.assertNotEqual(messages[2]["role"], "tool")
    asked = set()
    for m in messages:
      if m["role"] == "assistant":
        for c in m.get("tool_calls") or []:
          self.assertIsInstance(json.loads(c["function"]["arguments"]), dict)
          asked.add(c["id"])
      if m["role"] == "tool":
        self.assertIn(m["tool_call_id"], asked)

  def size(self, agent):
    return agent.estimate_prompt_tokens() + agent.overhead

  async def test_200_turns_fit_the_target_in_one_pass(self):
    self.write_work("notes.md", "synthetic notes: beam span 6 m")
    self.write_work("checklist.md", "- report.md")
    agent = self.agent()
    agent.messages = conversation()
    newest = agent.messages[-1]["content"]
    agent.prompt_tokens = 650_000
    self.assertTrue(await agent.compact())
    self.assertLessEqual(self.size(agent), serve.COMPACT_TARGET_TOKENS)
    self.assertEqual(agent.prompt_tokens, self.size(agent))
    self.assertEqual(self.endpoint.requests, [])  # notes.md exists: no notes call
    self.assert_valid(agent.messages)
    self.assertIn("synthetic notes: beam span 6 m", agent.messages[2]["content"])
    self.assertIn("- report.md", agent.messages[2]["content"])
    self.assertEqual(agent.messages[-1]["content"], newest)  # unread result kept
    turns = [m for m in agent.messages if m["role"] == "assistant"]
    self.assertTrue(all(m["tool_calls"][0].get("extra_content") for m in turns))
    self.assertEqual([m for m in turns if "reasoning_content" in m], [turns[-1]])
    # it holds: a second pass finds nothing above the target to do
    self.assertLessEqual(agent.prompt_tokens, agent.compact_target())

  async def test_cutting_old_results_alone_stops_at_the_target(self):
    agent = self.agent()
    agent.messages = conversation(turns=40, reasoning=0)
    count = len(agent.messages)
    recent = [m["content"] for m in agent.messages if m["role"] == "tool"][-12:]
    self.assertTrue(await agent.compact())
    self.assertEqual(len(agent.messages), count)  # no turn dropped
    self.assertLessEqual(self.size(agent), serve.COMPACT_TARGET_TOKENS)
    results = [m["content"] for m in agent.messages if m["role"] == "tool"]
    self.assertEqual(results[-12:], recent)
    self.assertIn("removed to save context", results[0])  # oldest first
    self.assertNotIn("removed to save context", results[-13])  # stopped early
    self.assert_valid(agent.messages)

  async def test_reasoning_stays_only_on_the_newest_turn_and_signatures_stay(self):
    agent = self.agent()
    agent.messages = conversation(turns=3, reasoning=50, args=10, result=10)
    for m in agent.messages:
      if m["role"] == "assistant":
        m["thinking_blocks"] = [{"type": "thinking", "thinking": "t", "signature": "s"}]
    self.assertTrue(await agent.compact())
    turns = [m for m in agent.messages if m["role"] == "assistant"]
    self.assertEqual(len(turns), 3)
    self.assertNotIn("reasoning_content", turns[0])
    self.assertNotIn("reasoning_content", turns[1])
    self.assertEqual(turns[2]["reasoning_content"], "r" * 50)
    for m in turns:
      self.assertEqual(m["thinking_blocks"][0]["signature"], "s")
      self.assertIn("thought_signature", json.dumps(m["tool_calls"][0]))

  def test_short_arguments_keep_a_json_object(self):
    text = json.dumps({"path": "/tmp/x.py", "content": "z" * 5000, "n": list(range(500))})
    short = json.loads(serve.short_arguments(text))
    self.assertEqual(set(short), {"path", "content", "n"})
    self.assertEqual(short["path"], "/tmp/x.py")
    self.assertTrue(short["content"].endswith(serve.ARGUMENT_CUT_MARK))
    self.assertLess(len(json.dumps(short)), 700)
    self.assertIn("cut", json.loads(serve.short_arguments("not json " * 100)))

  async def test_empty_notes_md_gets_one_notes_call_that_writes_it(self):
    agent = self.agent()
    agent.messages = conversation()
    self.endpoint.replies.append(say("synthetic notes from the model", prompt=200_000))
    self.assertTrue(await agent.compact())
    self.assertEqual(len(self.endpoint.requests), 1)
    self.assertEqual(agent.input_used, 200_000)
    with open(os.path.join(self.work, "notes.md"), encoding="utf-8") as fh:
      self.assertIn("synthetic notes from the model", fh.read())
    self.assertIn("synthetic notes from the model", agent.messages[2]["content"])
    self.assertLessEqual(self.size(agent), serve.COMPACT_TARGET_TOKENS)
    # notes.md now exists: the next compaction makes no call
    agent.messages += conversation()[2:]
    await agent.compact()
    self.assertEqual(len(self.endpoint.requests), 1)
    self.assertLessEqual(self.size(agent), serve.COMPACT_TARGET_TOKENS)
    self.assert_valid(agent.messages)

  async def test_failed_notes_call_is_never_repeated(self):
    agent = self.agent()
    agent.messages = conversation()
    self.endpoint.replies.append(fail(500))
    self.assertTrue(await agent.compact())
    self.assertTrue(agent.notes_failed)
    self.assertLessEqual(self.size(agent), serve.COMPACT_TARGET_TOKENS)
    self.assertIn("notes.md is empty", agent.messages[2]["content"])
    agent.messages += conversation()[2:]
    await agent.compact()
    self.assertEqual(len(self.endpoint.requests), 1)
    self.assertLessEqual(self.size(agent), serve.COMPACT_TARGET_TOKENS)
    self.assert_valid(agent.messages)

  async def test_log_line_gives_prompt_size_per_field(self):
    agent = self.agent()
    agent.messages = conversation(turns=40)
    await agent.compact()
    lines = self.log_lines("context: compacted")
    self.assertEqual(len(lines), 1)
    for field in ("system", "task", "text", "arguments", "reasoning", "extra", "results", "overhead"):
      self.assertIn(f"{field} ", lines[0])
    self.assertIn("(target 60000)", lines[0])

  async def test_overhead_from_the_last_call_counts_toward_the_target(self):
    agent = self.agent()
    agent.messages = [{"role": "user", "content": "q" * 4000}]
    sent = agent.estimate_prompt_tokens()
    self.endpoint.replies.append(say("hi", prompt=21_000))
    await agent.complete()
    self.assertEqual(agent.overhead, 21_000 - sent)
    agent.messages = conversation(turns=60)
    await agent.compact()
    self.assertLessEqual(agent.estimate_prompt_tokens(), serve.COMPACT_TARGET_TOKENS - agent.overhead)

  async def test_context_full_error_compacts_and_retries(self):
    self.write_work("notes.md", "synthetic notes")
    agent = self.agent()
    agent.messages = conversation(turns=60)
    self.endpoint.replies.extend([
        fail(400, "maximum context length is 131072 tokens, but the request contains 150000 tokens"),
        say("ok", prompt=50_000),
    ])
    reply = await agent.complete()
    self.assertEqual(reply.text, "ok")
    self.assertEqual(len(self.endpoint.requests), 2)
    second = len(json.dumps(self.endpoint.requests[1]["messages"])) // 4
    self.assertLessEqual(second, serve.COMPACT_TARGET_TOKENS)
    self.assert_valid(agent.messages)


if __name__ == "__main__":
  unittest.main()
