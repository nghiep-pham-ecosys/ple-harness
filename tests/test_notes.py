"""H3: the harness shows notes.md and asks for an update; cut markers point to it."""

import os
import unittest

import fakes
from fakes import call, say
import serve
from test_compaction import conversation


class NotesTest(fakes.AgentCase):

  def write_notes(self, text):
    os.makedirs(self.work, exist_ok=True)
    with open(os.path.join(self.work, "notes.md"), "w", encoding="utf-8") as fh:
      fh.write(text)

  def checks(self, request):
    """The tool results of a request that hold a notes check."""
    return [
        m["content"]
        for m in request["messages"]
        if m["role"] == "tool" and "[Notes check" in m["content"]
    ]

  async def test_cut_marker_points_to_notes_md(self):
    agent = self.agent()
    agent.messages = conversation(turns=40)
    await agent.compact()
    first = [m for m in agent.messages if m["role"] == "tool"][0]["content"]
    self.assertIn("removed to save context", first)
    self.assertIn("/tmp/work/notes.md", first)
    self.assertNotIn("run the tool again", first)

  async def test_notes_shown_every_25_calls(self):
    self.write_notes("synthetic notes: load 5 kN" + " n" * 2000)
    agent = self.agent()
    self.endpoint.replies.extend(
        [call("bash", {"command": "true"}) for _ in range(30)] + [say("finished")]
    )
    self.assertEqual(await agent.run(), "finished")
    self.assertEqual(len(self.checks(self.endpoint.requests[24])), 0)
    shown = self.checks(self.endpoint.requests[25])
    self.assertEqual(len(shown), 1)
    self.assertIn("synthetic notes: load 5 kN", shown[0])
    self.assertIn("the rest is in the file", shown[0])  # first 3,000 characters only
    self.assertEqual(len(self.checks(self.endpoint.requests[-1])), 1)

  async def test_notes_shown_after_a_compaction(self):
    self.write_notes("synthetic notes after compaction")
    agent = self.agent()
    self.endpoint.replies.extend([
        call("bash", {"command": "true"}, reasoning="synthetic reasoning"),
        call("bash", {"command": "true"}, prompt=200_000),
        say("finished"),
    ])
    self.assertEqual(await agent.run(), "finished")
    shown = self.checks(self.endpoint.requests[2])
    self.assertEqual(len(shown), 1)
    self.assertIn("synthetic notes after compaction", shown[0])
    self.assertEqual(self.checks(self.endpoint.requests[1]), [])

  async def test_missing_notes_ask_for_them(self):
    agent = self.agent()
    text = await agent.notes_check()
    self.assertIn("empty or missing", text)
    self.assertIn("notes.md", text)

  def test_system_prompt_says_notes_are_shown(self):
    self.assertIn("shown notes.md every 25 calls", serve.SYSTEM)


if __name__ == "__main__":
  unittest.main()
