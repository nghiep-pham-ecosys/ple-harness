"""H5: a no-progress note after 20 calls with no write under /tmp/work/ or the output."""

import os
import time
import unittest

import fakes
from fakes import call, say


class ProgressTest(fakes.AgentCase):

  def notes_in(self, request):
    return [
        m["content"]
        for m in request["messages"]
        if m["role"] == "tool" and "[No progress" in m["content"]
    ]

  async def test_twenty_calls_without_a_write_get_one_note(self):
    agent = self.agent()
    self.endpoint.replies.extend(
        [call("bash", {"command": "true"}) for _ in range(25)] + [say("finished")]
    )
    self.assertEqual(await agent.run(), "finished")
    self.assertEqual(self.notes_in(self.endpoint.requests[19]), [])
    notes = self.notes_in(self.endpoint.requests[20])
    self.assertEqual(len(notes), 1)
    self.assertIn("last 20 model calls wrote nothing", notes[0])
    self.assertIn("package.py", notes[0])
    self.assertIn("notes.md", notes[0])
    self.assertEqual(len(self.notes_in(self.endpoint.requests[-1])), 1)

  async def test_write_file_to_the_work_folder_counts_as_progress(self):
    agent = self.agent()
    replies = [call("bash", {"command": "true"}) for _ in range(21)]
    replies[9] = call("write_file", {"path": os.path.join(self.work, "calc.md"), "content": "synthetic"})
    self.endpoint.replies.extend(replies + [say("finished")])
    await agent.run()
    self.assertEqual(self.notes_in(self.endpoint.requests[-1]), [])
    self.assertEqual(agent.last_write_call, 10)

  async def test_write_outside_watched_folders_does_not_count(self):
    agent = self.agent()
    replies = [call("bash", {"command": "true"}) for _ in range(21)]
    replies[9] = call("write_file", {"path": os.path.join(self.root, "scratch.txt"), "content": "x"})
    self.endpoint.replies.extend(replies + [say("finished")])
    await agent.run()
    self.assertEqual(len(self.notes_in(self.endpoint.requests[-1])), 1)

  async def test_files_written_by_commands_are_found(self):
    agent = self.agent()
    now = time.time()
    agent.call_times = [now - 10 * (30 - n) for n in range(30)]  # one call every 10 s
    agent.calls = 30
    os.makedirs(self.work)
    path = os.path.join(self.work, "out.csv")
    with open(path, "w") as fh:
      fh.write("synthetic")
    written = agent.call_times[9] + 5  # after call 10
    os.utime(path, (written, written))
    note = await agent.progress_check()
    self.assertIn("No progress", note)
    self.assertEqual(agent.last_write_call, 30)
    written = agent.call_times[24] + 5  # after call 25
    os.utime(path, (written, written))
    agent.last_write_call = 0
    self.assertEqual(await agent.progress_check(), "")
    self.assertEqual(agent.last_write_call, 25)


if __name__ == "__main__":
  unittest.main()
