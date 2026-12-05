"""I3: the harness checks the deliverables before the agent may finish."""

import io
import json
import os
import time
import unittest
import zipfile
from unittest import mock

import fakes
from fakes import call, say
import serve

CHECKLIST = """# Checklist

## Deliverables
- [ ] report/summary.json: totals per zone
- [ ] tables/loads.csv (one row per load)

## Inputs
- data/site.csv: survey points

## Hard requirements
- read data/site.csv once; write tables/extra.csv with the zone totals
- keep /tmp/work/package.py runnable
"""


def zip_bytes(members):
  buf = io.BytesIO()
  with zipfile.ZipFile(buf, "w") as z:
    for name, data in members.items():
      z.writestr(name, data)
  return buf.getvalue()


class DeliverableCheckTest(fakes.AgentCase):

  async def asyncSetUp(self):
    await super().asyncSetUp()
    patch = mock.patch.object(serve, "DELIVERABLE_CHECK", True)
    patch.start()
    self.patches.append(patch)

  def put(self, rel, data=b"a,b\n1,2\n", age=0):
    path = os.path.join(self.root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
      fh.write(data if isinstance(data, bytes) else data.encode())
    if age:
      when = time.time() - age
      os.utime(path, (when, when))
    return path

  def checklist(self, text=CHECKLIST):
    os.makedirs(self.work, exist_ok=True)
    with open(os.path.join(self.work, "checklist.md"), "w", encoding="utf-8") as fh:
      fh.write(text)

  def check_notes(self, request):
    return [
        m["content"]
        for m in request["messages"]
        if m["role"] == "user" and "[Deliverable check" in str(m["content"])
    ]

  def test_checklist_files_follow_the_section_and_line(self):
    found = dict(serve.checklist_files(CHECKLIST, "/w"))
    self.assertTrue(found["/w/report/summary.json"])
    self.assertTrue(found["/w/tables/loads.csv"])
    self.assertFalse(found["/w/data/site.csv"])  # read before it, write after
    self.assertTrue(found["/w/tables/extra.csv"])
    self.assertIn("/tmp/work/package.py", found)  # under WORK: never adopted

  async def test_formats_are_opened(self):
    good = {
        "ok.zip": zip_bytes({"a.csv": "x,y\n1,2\n", "b.txt": "synthetic"}),
        "ok.xlsx": zip_bytes({"[Content_Types].xml": "<x/>", "xl/workbook.xml": "<w/>"}),
        "ok.docx": zip_bytes({"word/document.xml": "<d/>"}),
        "ok.pdf": b"%PDF-1.7\nsynthetic\n%%EOF\n",
        "ok.json": b'{"total": 3}',
        "ok.jsonl": b'{"a": 1}\n\n{"a": 2}\n',
        "ok.csv": b"zone,total\nA,3\n",
        "ok.md": b"# synthetic\n",
    }
    bad = {
        "header.zip": zip_bytes({"a.csv": "x,y\n", "b.csv": ""}),
        "empty.zip": zip_bytes({}),
        "plain.xlsx": b"zone,total\nA,3\n",
        "wrong.docx": zip_bytes({"other.xml": "<d/>"}),
        "cut.pdf": b"%PDF-1.7\nsynthetic",
        "notpdf.pdf": b"synthetic text",
        "broken.json": b'{"total": ',
        "broken.jsonl": b'{"a": 1}\nnot json\n',
        "header.csv": b"zone,total\n",
        "zero.md": b"",
    }
    paths = {n: self.put(n, d) for n, d in {**good, **bad}.items()}
    agent = self.agent()
    found = await agent.check_formats(list(paths.values()))
    self.assertEqual(
        sorted(os.path.basename(p) for p in found), sorted(bad), found
    )
    self.assertIn("a.csv has a header row only", found[paths["header.zip"]])
    self.assertIn("b.csv is empty", found[paths["header.zip"]])
    self.assertIn("no files", found[paths["empty.zip"]])
    self.assertIn("not a zip", found[paths["plain.xlsx"]].lower())
    self.assertIn("word/document.xml", found[paths["wrong.docx"]])
    self.assertIn("%%EOF", found[paths["cut.pdf"]])
    self.assertIn("line 2", found[paths["broken.jsonl"]])
    self.assertIn("header row only", found[paths["header.csv"]])
    self.assertIn("empty", found[paths["zero.md"]])

  async def test_format_check_without_python_is_skipped(self):
    agent = self.agent()
    with mock.patch.object(serve, "CHECK_SCRIPT", "import sys; sys.exit(3)"):
      self.assertEqual(await agent.check_formats([self.put("a.csv")]), {})

  async def test_missing_deliverable_is_returned_once(self):
    agent = self.agent(instruction="Save the result as output/result.csv.")
    self.endpoint.replies.extend([
        say("all done"),
        say("still done: the file could not be made"),
    ])
    self.assertEqual(await agent.run(), "still done: the file could not be made")
    self.assertEqual(len(self.endpoint.requests), 2)
    notes = self.check_notes(self.endpoint.requests[1])
    self.assertEqual(len(notes), 1)
    self.assertIn(os.path.join(self.root, "output/result.csv") + " is missing", notes[0])
    self.assertIn("package.py", notes[0])
    self.assertEqual(self.endpoint.requests[1]["messages"][-2]["content"], "all done")
    self.assertEqual(len(self.log_lines("deliverable check:")), 1)

  async def test_the_model_can_fix_after_the_note(self):
    agent = self.agent(instruction="Save the result as output/result.csv.")
    self.endpoint.replies.extend([
        say("all done"),
        call("bash", {"command": "mkdir -p output && printf 'a,b\\n1,2\\n' > output/result.csv"}),
        say("fixed"),
    ])
    self.assertEqual(await agent.run(), "fixed")
    self.assertEqual(len(self.endpoint.requests), 3)

  async def test_good_deliverables_end_the_run_at_once(self):
    self.put("output/result.csv")
    agent = self.agent(instruction="Save the result as output/result.csv.")
    self.endpoint.replies.append(say("all done"))
    self.assertEqual(await agent.run(), "all done")
    self.assertEqual(len(self.endpoint.requests), 1)
    self.assertIn("1 files, 0 problems", self.log_lines("deliverable check:")[0])

  async def test_without_deliverables_nothing_is_checked(self):
    agent = self.agent()
    self.endpoint.replies.append(say("all done"))
    self.assertEqual(await agent.run(), "all done")
    self.assertEqual(len(self.endpoint.requests), 1)

  async def test_off_switch(self):
    agent = self.agent(instruction="Save the result as output/result.csv.")
    await agent.find_deliverables()
    with mock.patch.object(serve, "DELIVERABLE_CHECK", False):
      self.assertEqual(await agent.deliverable_check(), "")

  async def test_unchanged_since_the_first_draft(self):
    path = self.put("output/result.csv", age=100)
    agent = self.agent()
    agent.deliverables = [path]
    agent.drafts = {path: (int(os.path.getmtime(path)), 10)}
    agent.calls = 10 + serve.STALE_CALLS
    note = await agent.deliverable_check()
    self.assertIn("unchanged since the harness first saw it, at model call 10", note)
    # changed since then: no problem
    agent.final_checked = False
    agent.drafts = {path: (int(os.path.getmtime(path)) - 50, 10)}
    self.assertEqual(await agent.deliverable_check(), "")
    # seen fewer than STALE_CALLS calls ago: no problem
    agent.final_checked = False
    agent.drafts = {path: (int(os.path.getmtime(path)), agent.calls - 3)}
    self.assertEqual(await agent.deliverable_check(), "")

  async def test_template_left_as_given_is_reported(self):
    self.put("output/form.json", b'{"total": null}', age=1000)
    agent = self.agent(instruction="Fill in output/form.json.")
    await agent.find_deliverables()
    self.assertIn(os.path.join(self.root, "output/form.json"), agent.drafts)
    agent.calls = serve.STALE_CALLS
    note = await agent.deliverable_check()
    self.assertIn("unchanged since the start of the task", note)

  async def test_checklist_names_deliverables(self):
    self.put("data/site.csv", age=1000)  # an input, there before the start
    self.put("tables/loads.csv", b"zone,load\n")  # written by the agent
    self.checklist()
    agent = self.agent()
    note = await agent.deliverable_check()
    self.assertEqual(
        agent.deliverables,
        [os.path.join(self.root, p) for p in ("report/summary.json", "tables/loads.csv", "tables/extra.csv")],
    )
    self.assertIn(os.path.join(self.root, "report/summary.json") + " is missing", note)
    self.assertIn("header row only", note)
    self.assertNotIn("site.csv", note)
    self.assertNotIn("package.py is", note)

  async def test_checklist_deliverables_join_the_package_checkpoint(self):
    self.checklist("Outputs:\n- report/summary.json\n")
    agent = self.agent()
    note = await agent.package_check(0.3)
    self.assertIn("missing: " + os.path.join(self.root, "report/summary.json"), note)

  async def test_deliverable_count_is_capped(self):
    self.checklist("## Deliverables\n" + "".join(f"- out/f{n}.csv\n" for n in range(50)))
    agent = self.agent()
    await agent.deliverable_check()
    self.assertEqual(len(agent.deliverables), serve.MAX_DELIVERABLES)


if __name__ == "__main__":
  unittest.main()
