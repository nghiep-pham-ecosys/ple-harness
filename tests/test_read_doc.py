"""I2: read_doc converts a document once, caches the text and serves parts of it.

Documents are synthetic: spreadsheets and Word files are built here as minimal
OOXML zips, and PDFs are converted by a fake `pdftotext` put on PATH, which
also counts how often it runs.
"""

import os
import stat
import tempfile
import time
import unittest
import zipfile
from unittest import mock

import fakes
from fakes import call, say
import serve

WORKBOOK_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
</Types>"""
ROOT_RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
WORKBOOK = """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="Loads" sheetId="1" r:id="rId1"/><sheet name="Notes" sheetId="2" r:id="rId2"/></sheets>
</workbook>"""
WORKBOOK_RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="/xl/worksheets/sheet2.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
</Relationships>"""
SHARED = """<?xml version="1.0" encoding="UTF-8"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="4" uniqueCount="4">
<si><t>Item</t></si><si><t>Load kN</t></si><si><t>Beam B1</t></si><si><t>Example Co memo</t></si>
</sst>"""
SHEET1 = """<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>
<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>
<row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2"><v>12.5</v></c><c r="C2"><f>B2*2</f><v>25</v></c></row>
<row r="4"><c r="A4" t="b"><v>1</v></c><c r="C4"><v>3</v></c></row>
</sheetData></worksheet>"""
SHEET2 = """<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>
<row r="1"><c r="B1" t="s"><v>3</v></c></row>
</sheetData></worksheet>"""
SHEET1_TEXT = "row\tA\tB\tC\n1\tItem\tLoad kN\n2\tBeam B1\t12.5\t25\n4\tTRUE\t\t3"
SHEET2_TEXT = "row\tA\tB\n1\t\tExample Co memo"
DOCUMENT = """<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>
<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="720"/></w:tabs></w:pPr><w:r><w:t>Scope of the</w:t></w:r><w:r><w:t xml:space="preserve"> Acme study</w:t></w:r></w:p>
<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Room</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Area m2</w:t></w:r></w:p></w:tc></w:tr>
<w:tr><w:tc><w:p><w:r><w:t>R1</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>42</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
<w:p><w:r><w:t>Value</w:t><w:tab/><w:t>7</w:t></w:r></w:p>
</w:body></w:document>"""
DOCUMENT_TEXT = "Scope of the Acme study\nRoom | Area m2\nR1 | 42\n\nValue\t7"
# The fake pdftotext: four pages, the third without text; each run adds a line
# to the counter file named by FAKE_PDF_COUNT
PDFTOTEXT = """#!/usr/bin/env bash
echo run >> "$FAKE_PDF_COUNT"
printf 'Synthetic page one\\nload 12 kN\\n\\fSecond page\\n\\f\\n\\fFourth page\\n\\f'
"""


def xlsx(path: str) -> None:
  with zipfile.ZipFile(path, "w") as z:
    z.writestr("[Content_Types].xml", WORKBOOK_TYPES)
    z.writestr("_rels/.rels", ROOT_RELS)
    z.writestr("xl/workbook.xml", WORKBOOK)
    z.writestr("xl/_rels/workbook.xml.rels", WORKBOOK_RELS)
    z.writestr("xl/sharedStrings.xml", SHARED)
    z.writestr("xl/worksheets/sheet1.xml", SHEET1)
    z.writestr("xl/worksheets/sheet2.xml", SHEET2)


def docx(path: str) -> None:
  with zipfile.ZipFile(path, "w") as z:
    z.writestr("word/document.xml", DOCUMENT)


def script() -> dict:
  """The converter's functions, loaded without running main()."""
  space = {"__name__": "doc_script"}
  exec(compile(serve.DOC_SCRIPT, "doc_script", "exec"), space)
  return space


class SpanTest(unittest.TestCase):

  def test_ranges(self):
    self.assertEqual(serve.span("3", 9), (3, 3))
    self.assertEqual(serve.span(3, 9), (3, 3))
    self.assertEqual(serve.span("2-5", 9), (2, 5))
    self.assertEqual(serve.span("4-", 9), (4, 9))
    self.assertEqual(serve.span("2-99", 9), (2, 9))
    for bad in ("0", "10", "5-2", "x", "1,3"):
      self.assertIsInstance(serve.span(bad, 9), str, bad)


class DocScriptTest(unittest.TestCase):

  def setUp(self):
    self.tmp = tempfile.TemporaryDirectory()
    self.addCleanup(self.tmp.cleanup)
    self.space = script()

  def test_xlsx_without_openpyxl(self):
    path = os.path.join(self.tmp.name, "loads.xlsx")
    xlsx(path)
    self.assertEqual(
        self.space["xlsx_stdlib"](path),
        [("Loads", SHEET1_TEXT), ("Notes", SHEET2_TEXT)],
    )

  def test_xlsx_with_openpyxl_matches(self):
    try:
      import openpyxl  # noqa: F401
    except ImportError:
      self.skipTest("openpyxl is not installed here")
    path = os.path.join(self.tmp.name, "loads.xlsx")
    xlsx(path)
    self.assertEqual(
        self.space["xlsx_openpyxl"](path), self.space["xlsx_stdlib"](path)
    )

  def test_docx_paragraphs_and_tables(self):
    path = os.path.join(self.tmp.name, "scope.docx")
    docx(path)
    self.assertEqual(self.space["docx_text"](path), DOCUMENT_TEXT)

  def test_column_names(self):
    self.assertEqual(self.space["column_name"](1), "A")
    self.assertEqual(self.space["column_name"](28), "AB")
    self.assertEqual(self.space["column_number"]("AB12"), 28)


class ReadDocTest(fakes.AgentCase):

  async def asyncSetUp(self):
    await super().asyncSetUp()
    p = mock.patch.object(serve, "READ_DOC", True)
    p.start()
    self.patches.append(p)
    bin_dir = os.path.join(self.root, "bin")
    os.makedirs(bin_dir)
    fake = os.path.join(bin_dir, "pdftotext")
    with open(fake, "w") as fh:
      fh.write(PDFTOTEXT)
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
    self.count = os.path.join(self.root, "pdf-runs")
    p = mock.patch.dict(
        os.environ,
        {
            "PATH": bin_dir + os.pathsep + os.environ.get("PATH", ""),
            "FAKE_PDF_COUNT": self.count,
        },
    )
    p.start()
    self.patches.append(p)
    with open(os.path.join(self.root, "spec.pdf"), "wb") as fh:
      fh.write(b"%PDF-1.4 synthetic")

  def runs(self) -> int:
    if not os.path.exists(self.count):
      return 0
    with open(self.count) as fh:
      return len(fh.read().split())

  def cached_files(self) -> list[str]:
    return sorted(os.listdir(os.path.join(self.work, serve.DOCS_DIR)))

  async def test_off_by_default(self):
    with mock.patch.object(serve, "READ_DOC", False):
      agent = self.agent()
    self.assertNotIn("read_doc", [t["function"]["name"] for t in agent.tools])
    self.assertIn(
        "no tool named read_doc",
        await agent.run_tool("read_doc", {"path": "spec.pdf"}),
    )

  async def test_converts_once_and_serves_pages_from_the_cache(self):
    agent = self.agent()
    first = await agent.run_tool("read_doc", {"path": "spec.pdf"})
    self.assertEqual(self.runs(), 1)
    self.assertIn("4 pages", first)
    self.assertIn("Synthetic page one\nload 12 kN", first)
    self.assertIn("Fourth page", first)
    self.assertNotIn("from the cache", first)
    self.assertEqual(len(self.cached_files()), 1)
    self.assertTrue(self.cached_files()[0].startswith("spec.pdf."))
    agent.calls = 7
    second = await agent.run_tool("read_doc", {"path": "spec.pdf", "pages": "2"})
    self.assertEqual(self.runs(), 1)  # not converted again
    self.assertIn("served from the cache, not converted again", second)
    self.assertIn("you were shown these lines at model call 0", second)
    self.assertIn("notes.md", second)
    body = second.split("\n", 1)[1]
    self.assertEqual(body, "=== page 2 of 4 ===\nSecond page")
    self.assertIn("pages 2-2", second)
    # a part not shown before gets the cache note only
    agent.docs[os.path.join(self.root, "spec.pdf")]["reads"] = []
    third = await agent.run_tool("read_doc", {"path": "spec.pdf", "pages": "4"})
    self.assertIn("served from the cache", third)
    self.assertNotIn("you were shown", third)

  async def test_cache_survives_a_new_agent(self):
    await self.agent().run_tool("read_doc", {"path": "spec.pdf"})
    again = await self.agent().run_tool("read_doc", {"path": "spec.pdf"})
    self.assertEqual(self.runs(), 1)
    self.assertIn("served from the cache, not converted again]", again)

  async def test_changed_source_is_converted_again(self):
    agent = self.agent()
    await agent.run_tool("read_doc", {"path": "spec.pdf"})
    later = time.time() + 10
    os.utime(os.path.join(self.root, "spec.pdf"), (later, later))
    again = await agent.run_tool("read_doc", {"path": "spec.pdf"})
    self.assertEqual(self.runs(), 2)
    self.assertNotIn("from the cache", again)

  async def test_page_without_text_is_named(self):
    agent = self.agent()
    result = await agent.run_tool("read_doc", {"path": "spec.pdf", "pages": "2-4"})
    self.assertIn("no text on page 3", result)
    self.assertIn("pdftoppm", result)

  async def test_spreadsheet_sheets(self):
    xlsx(os.path.join(self.root, "loads.xlsx"))
    agent = self.agent()
    result = await agent.run_tool("read_doc", {"path": "loads.xlsx", "pages": "2"})
    self.assertIn("2 sheets: 1 Loads, 2 Notes", result)
    self.assertIn("sheets 2-2", result)
    self.assertEqual(
        result.split("\n", 1)[1], "=== sheet 2 of 2: Notes ===\n" + SHEET2_TEXT
    )
    whole = await agent.run_tool("read_doc", {"path": "loads.xlsx"})
    self.assertIn("=== sheet 1 of 2: Loads ===\n" + SHEET1_TEXT, whole)

  async def test_word_file(self):
    docx(os.path.join(self.root, "scope.docx"))
    result = await self.agent().run_tool("read_doc", {"path": "scope.docx"})
    self.assertEqual(result.split("\n", 1)[1], DOCUMENT_TEXT)
    self.assertIn("lines 1-5 of 5", result)

  async def test_csv_line_range(self):
    with open(os.path.join(self.root, "rooms.csv"), "w") as fh:
      fh.write("room,area\nR1,42\nR2,17\nR3,9\n")
    agent = self.agent()
    result = await agent.run_tool("read_doc", {"path": "rooms.csv", "lines": "2-3"})
    self.assertEqual(result.split("\n", 1)[1], "R1,42\nR2,17")
    self.assertIn("has no pages or sheets", await agent.run_tool(
        "read_doc", {"path": "rooms.csv", "pages": "1"}))
    self.assertIn("error: lines", await agent.run_tool(
        "read_doc", {"path": "rooms.csv", "lines": "x"}))

  async def test_long_part_is_cut_with_where_to_go_on(self):
    with open(os.path.join(self.root, "log.txt"), "w") as fh:
      fh.write("\n".join(f"synthetic line {n:03d}" for n in range(1, 101)))
    agent = self.agent()
    with mock.patch.object(serve, "READ_DOC_CHARS", 200):
      result = await agent.run_tool("read_doc", {"path": "log.txt"})
      self.assertIn("showing lines 1-10 of 100", result)
      self.assertIn('lines "11-100"', result)
      rest = await agent.run_tool("read_doc", {"path": "log.txt", "lines": "95-"})
    self.assertTrue(rest.endswith("synthetic line 100"))
    self.assertNotIn("you were shown", rest)

  async def test_errors(self):
    agent = self.agent()
    self.assertIn(
        "does not exist", await agent.run_tool("read_doc", {"path": "none.pdf"})
    )
    with open(os.path.join(self.root, "blob.bin"), "wb") as fh:
      fh.write(b"\0\1\2synthetic")
    self.assertIn(
        "could not be converted",
        await agent.run_tool("read_doc", {"path": "blob.bin"}),
    )
    self.assertIn(
        "outside 1-4",
        await agent.run_tool("read_doc", {"path": "spec.pdf", "pages": "9"}),
    )

  async def test_run_offers_the_tool_and_returns_text(self):
    agent = self.agent()
    self.endpoint.replies.extend([
        call("read_doc", {"path": "spec.pdf", "pages": "1"}),
        say("synthetic summary"),
    ])
    self.assertEqual(await agent.run(), "synthetic summary")
    first, second = self.endpoint.requests
    self.assertIn("read_doc", [t["function"]["name"] for t in first["tools"]])
    self.assertIn("read_doc converts", first["messages"][0]["content"])
    tool = second["messages"][-1]
    self.assertEqual(tool["role"], "tool")
    self.assertIn("load 12 kN", tool["content"])

  async def test_cached_text_is_not_progress(self):
    agent = self.agent()
    await agent.run_tool("read_doc", {"path": "spec.pdf"})
    now = time.time()
    agent.call_times = [now - 10 * (30 - n) for n in range(30)]
    agent.calls = 30
    self.assertIn("No progress", await agent.progress_check())
    self.assertFalse(
        agent.watched(os.path.join(self.work, serve.DOCS_DIR, "x.txt"))
    )
    self.assertTrue(agent.watched(os.path.join(self.work, "notes.md")))


if __name__ == "__main__":
  unittest.main()
