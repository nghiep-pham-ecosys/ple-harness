# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Tool-calling harness for any OpenAI-compatible model endpoint.

Connects to `MODEL_BASE_URL` using `MODEL_API_KEY` and `MODEL_NAME`. The model
works in the task container through four built-in tools (`bash`, `read_file`,
`write_file`, `edit_file`) plus the task's own MCP tools, and finishes when it
provides a complete answer without calling a tool. That answer becomes the final
message. Calls go to the Chat Completions API, or to the Responses API for
OpenAI's GPT-6 models (`RESPONSES_MODELS`).

Optional environment variables: `MAX_OUTPUT_TOKENS` (default `32000`),
`COMPACT_AT_TOKENS` (default `150000`), `COMPACT_TARGET_TOKENS` (default
`60000`: compaction cuts the prompt down to it in one pass), `TOKEN_BUDGET`
(default `0`, no limit), `REASONING_EFFORT` (default `max` for Claude, GLM,
GPT-6 and DeepSeek-V4, `high` for other models), `VIEW_IMAGE` (default `0`;
`1` adds the `view_image` tool, which shows the model a PNG or JPEG as image
input, for models and endpoints that take images), `VIEW_IMAGE_MAX_SIDE`
(default `1568`: the longest side, in pixels, of an image sent), `READ_DOC`
(default `0`; `1` adds the `read_doc` tool, which converts a PDF, spreadsheet,
Word file or CSV to text once, caches it under `/tmp/work/docs/` and returns
the pages or lines asked for) and `DELIVERABLE_CHECK` (default `1`: before the
model may finish, the harness checks once that each deliverable the task or
`/tmp/work/checklist.md` names exists, opens as its format and changed after
its first draft, and returns the problems to the model; `0` turns it off) and
`PHASE_BUDGETS` (default `0`, off; with `TOKEN_BUDGET`, `1` or a list such as
`understand=0.1,checklist=0.05,draft=0.12,compute=0.43,verify=0.12,package=0.18`
gives each phase of the work a share of the budget, tracks the phase from tool
activity, and moves the agent on with a note when a phase's share is spent)
and `REVIEW_PASS` (default `0`, off; `1` adds one reviewer call before the
model may finish: it sees only `/tmp/work/checklist.md`, the file list with
sizes and the last check output, names the checklist items they do not show as
met, and its note goes back to the model with the deliverable check's, once).
"""

from __future__ import annotations

import asyncio
import base64
import bisect
import functools
import hashlib
import json
import os
import posixpath
import re
import shlex
import struct
import sys
import time
import types
from typing import Any

import openai
import taskbridge

MODEL = os.environ.get("MODEL_NAME", "")
# The model's highest reasoning level: max for Claude, GLM, GPT-6 and
# DeepSeek-V4, high for the others (Gemini refuses max). REASONING_EFFORT
# overrides it.
MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
EFFORT = os.environ.get("REASONING_EFFORT") or (
    "max" if any(m in MODEL.lower() for m in MAX_EFFORT_MODELS) else "high"
)
# OpenAI's GPT-6 models only support function tools combined with
# reasoning_effort on the Responses API. Other models also switch to
# /v1/responses if /v1/chat/completions returns a 400 directing them there.
RESPONSES_MODELS = ("gpt-6",)
RESPONSES_ONLY = re.compile(
    r"/v1/responses|not supported.{0,80} in /v1/chat/completions"
)
# Claude reuses a cached prompt prefix only where a request marks one
# (marked()); other models cache on their own.
CACHE_MARK = "claude" in MODEL.lower()
COMPACT_AT_TOKENS = int(os.environ.get("COMPACT_AT_TOKENS", "150000"))
# Input tokens one task may send in all (0: no limit). Past it, the agent stops
# and writes its summary, so one runaway task cannot spend a run's budget.
TOKEN_BUDGET = int(os.environ.get("TOKEN_BUDGET", "0"))
# (share of TOKEN_BUDGET, note added to the next tool result once that share is used)
BUDGET_NOTES = (
    (0.5, "[Half of your model budget is used. Make sure every deliverable already exists in its final place and"
          " format, even if rough.]"),
    (0.8, "[Most of your model budget is used. Stop new analysis: update and package every deliverable now"
           " (for example the required zip), check it against /tmp/work/checklist.md, then finish.]"),
)
TOOL_RESULT_CHARS = 30_000
# MCP tools are offered as functions up to this many characters of JSON in all
DIRECT_MCP_CHARS = 40_000
# functions one request may offer (OpenAI's limit), the built-in four included
MAX_TOOLS = 128
KEEP_RECENT_RESULTS = 12
# Compaction cuts the prompt down to this many tokens in one pass (or to 2/3 of
# the compaction threshold when that is lower), so it holds for many turns
# instead of cutting one old result per turn.
COMPACT_TARGET_TOKENS = int(os.environ.get("COMPACT_TARGET_TOKENS", "60000"))
# old tool results and tool-call arguments longer than this many characters
# are cut; a cut result keeps CUT_KEEP characters
CUT_CHARS = 600
CUT_KEEP = 400
RESULT_CUT_MARK = (
    "\n[... removed to save context; what you recorded is in /tmp/work/notes.md"
    " ...]"
)
ARGUMENT_CUT_MARK = " [... cut to save context ...]"
# Assistant fields holding reasoning text. Only the newest assistant turn keeps
# them; signatures (a tool call's extra fields such as Gemini's thought
# signature, and Claude's thinking_blocks) stay on every kept turn.
REASONING_FIELDS = ("reasoning_content", "reasoning")
# The agent's work folder (system prompt): notes.md and checklist.md
WORK = "/tmp/work"
# view_image (VIEW_IMAGE=1): a PNG or JPEG goes to the model as image input in
# a user message after the tool results (Chat Completions takes images only
# there), downscaled in the task container to VIEW_IMAGE_MAX_SIDE pixels on its
# longest side, and kept in view for IMAGE_KEEP_CALLS model calls, IMAGE_KEEP at
# most at a time. Endpoints that refuse images turn the tool off (remedy()).
VIEW_IMAGE = os.environ.get("VIEW_IMAGE", "0").strip().lower() in (
    "1", "true", "yes", "on"
)
VIEW_IMAGE_MAX_SIDE = int(os.environ.get("VIEW_IMAGE_MAX_SIDE", "1568"))
VIEW_IMAGE_BYTES = 3_000_000  # the most bytes one image may send (base64: +1/3)
IMAGE_KEEP = 3
IMAGE_KEEP_CALLS = 10
# downscaled copies go here, outside WORK so they do not count as progress
VIEW_DIR = "/tmp/view_image"
# the input tokens an image is estimated at when the endpoint reports no usage
# (Gemini 2 counts 258 per 768-pixel tile); an image of unknown size counts as
# IMAGE_TOKENS_UNKNOWN
IMAGE_TILE = 768
IMAGE_TILE_TOKENS = 258
IMAGE_TOKENS_UNKNOWN = 1_548
IMAGE_REMOVED = (
    "[image removed to save context; what you read from it belongs in"
    " /tmp/work/notes.md; call view_image again if you need it]"
)
# How endpoints word a refusal of image input
IMAGE_REFUSED = re.compile(r"image|vision|multi-?modal", re.I)
# Runs in the task container: python3 with Pillow, else ImageMagick. Writes a
# PNG (a JPEG when the PNG is over the byte cap) with transparency on white.
SHRINK_SCRIPT = """
import os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, dst, side, cap = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src)
im.draft("RGB", (side, side))
im.thumbnail((side, side))
if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
  im = im.convert("RGBA")
  back = Image.new("RGB", im.size, "white")
  back.paste(im, mask=im.getchannel("A"))
  im = back
elif im.mode not in ("RGB", "L"):
  im = im.convert("RGB")
im.save(dst, "PNG", optimize=True)
if os.path.getsize(dst) > cap:
  im.save(dst, "JPEG", quality=85)
"""
# read_doc (READ_DOC=1): a PDF, spreadsheet, Word file, CSV or text file is
# converted to text once in the task container, cached under WORK/DOCS_DIR, and
# served from the cache by page (a PDF page or a spreadsheet sheet) or line
# range, READ_DOC_CHARS characters at most per call. A repeat call says that
# the text came from the cache and when that part was read before.
READ_DOC = os.environ.get("READ_DOC", "0").strip().lower() in (
    "1", "true", "yes", "on"
)
DOCS_DIR = "docs"
READ_DOC_CHARS = 20_000
READ_DOC_BYTES = 8_000_000  # the most bytes of text one document is cut to
# the marker line that starts each page or sheet in a cached text
PAGE_MARK = re.compile(r"^=== (?:page|sheet) (\d+) of (\d+)(?:: (.*))? ===$")
# Runs in the task container: converts argv[1] to the text file argv[2], at
# most argv[3] bytes. PDFs: pdftotext, else pypdf, PyMuPDF or pdfminer.six.
# Spreadsheets: openpyxl, else the standard library (cached formula values).
# Word files: the standard library. Prints "converted <how>"; exits non-zero
# with a message when the file cannot be converted.
DOC_SCRIPT = r"""
import os, subprocess, sys, zipfile
import xml.etree.ElementTree as ET

SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SHEETS = ("xlsx", "xlsm")
TEXTS = ("csv", "tsv", "txt", "md", "json", "xml", "html", "htm", "yaml",
         "yml", "dat", "inp", "out", "log", "tex", "ini", "cfg")


def drop_blank_end(pages):
  while pages and not pages[-1].strip():
    pages.pop()
  return pages


def pdf_pages(src):
  try:
    run = subprocess.run(["pdftotext", "-layout", src, "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         timeout=300)
    if run.returncode == 0:
      return "pdftotext", drop_blank_end(
          run.stdout.decode("utf-8", "replace").split("\f"))
  except (OSError, subprocess.SubprocessError):
    pass
  for module in ("pypdf", "PyPDF2"):
    try:
      reader = __import__(module).PdfReader(src)
      return module, [page.extract_text() or "" for page in reader.pages]
    except Exception:
      pass
  try:
    import fitz
    return "pymupdf", [page.get_text() for page in fitz.open(src)]
  except Exception:
    pass
  try:
    from pdfminer.high_level import extract_text
    return "pdfminer", drop_blank_end(extract_text(src).split("\f"))
  except Exception:
    pass
  sys.exit("no PDF text converter in the container (pdftotext, pypdf,"
           " PyMuPDF or pdfminer.six); convert it with bash")


def column_name(n):
  name = ""
  while n:
    n, r = divmod(n - 1, 26)
    name = chr(65 + r) + name
  return name


def column_number(ref):
  n = 0
  for ch in ref:
    if not ch.isalpha():
      break
    n = n * 26 + ord(ch.upper()) - 64
  return n


def cell_text(value):
  if value is None:
    return ""
  if isinstance(value, bool):
    return "TRUE" if value else "FALSE"
  if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
    return str(int(value))
  if hasattr(value, "isoformat"):
    return value.isoformat()
  return str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def sheet_text(rows):
  # rows: {row number: {column number: value}}
  rows = {r: c for r, c in rows.items() if any(cell_text(v) for v in c.values())}
  if not rows:
    return "(empty sheet)"
  width = max(max(c) for c in rows.values())
  lines = ["row\t" + "\t".join(column_name(n) for n in range(1, width + 1))]
  for r in sorted(rows):
    cells = [cell_text(rows[r].get(n)) for n in range(1, max(rows[r]) + 1)]
    while cells and not cells[-1]:
      cells.pop()
    lines.append(str(r) + "\t" + "\t".join(cells))
  return "\n".join(lines)


def xlsx_openpyxl(src):
  import openpyxl
  book = openpyxl.load_workbook(src, data_only=True)
  sheets = []
  for ws in book.worksheets:
    rows = {}
    for row in ws.iter_rows():
      for c in row:
        if c.value is not None:
          rows.setdefault(c.row, {})[c.column] = c.value
    sheets.append((ws.title, sheet_text(rows)))
  return sheets


def number(text):
  try:
    value = float(text)
  except ValueError:
    return text
  return value if value == value and abs(value) != float("inf") else text


def xlsx_stdlib(src):
  z = zipfile.ZipFile(src)
  names = set(z.namelist())
  shared = []
  if "xl/sharedStrings.xml" in names:
    for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(SHEET_NS + "si"):
      shared.append("".join(t.text or "" for t in si.iter(SHEET_NS + "t")))
  rels = {}
  for rel in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")):
    rels[rel.get("Id")] = rel.get("Target") or ""
  sheets = []
  for sheet in ET.fromstring(z.read("xl/workbook.xml")).iter(SHEET_NS + "sheet"):
    target = rels.get(sheet.get(REL_NS + "id"), "")
    path = target.lstrip("/") if target.startswith("/") else "xl/" + target
    path = os.path.normpath(path).replace(os.sep, "/")
    rows, r = {}, 0
    if path in names:
      for row in ET.fromstring(z.read(path)).iter(SHEET_NS + "row"):
        r = int(row.get("r") or r + 1)
        col = 0
        for c in row.iter(SHEET_NS + "c"):
          ref = c.get("r")
          col = column_number(ref) if ref else col + 1
          kind = c.get("t")
          if kind == "inlineStr":
            value = "".join(t.text or "" for t in c.iter(SHEET_NS + "t"))
          else:
            v = c.find(SHEET_NS + "v")
            if v is None or v.text is None:
              continue
            value = v.text
            if kind == "s":
              value = shared[int(value)]
            elif kind == "b":
              value = value == "1"
            elif kind in (None, "n"):
              value = number(value)
          rows.setdefault(r, {})[col] = value
    sheets.append((sheet.get("name") or "", sheet_text(rows)))
  return sheets


def paragraph(p):
  parts = []
  for run in p.iter(WORD_NS + "r"):
    for el in run:
      if el.tag == WORD_NS + "t":
        parts.append(el.text or "")
      elif el.tag == WORD_NS + "tab":
        parts.append("\t")
      elif el.tag in (WORD_NS + "br", WORD_NS + "cr"):
        parts.append("\n")
  return "".join(parts)


def blocks(parent, lines):
  for el in parent:
    if el.tag == WORD_NS + "p":
      lines.append(paragraph(el))
    elif el.tag == WORD_NS + "tbl":
      for tr in el.findall(WORD_NS + "tr"):
        cells = []
        for tc in tr.findall(WORD_NS + "tc"):
          cells.append(" ".join(
              paragraph(p) for p in tc.iter(WORD_NS + "p")).strip())
        lines.append(" | ".join(cells))
      lines.append("")
    elif el.tag in (WORD_NS + "sdt", WORD_NS + "sdtContent"):
      blocks(el, lines)


def docx_text(src):
  body = ET.fromstring(zipfile.ZipFile(src).read("word/document.xml"))
  lines = []
  blocks(body.find(WORD_NS + "body"), lines)
  return "\n".join(lines)


def convert(src):
  ext = os.path.splitext(src)[1].lower().lstrip(".")
  with open(src, "rb") as fh:
    head = fh.read(8192)
  if ext == "pdf" or head.startswith(b"%PDF"):
    how, pages = pdf_pages(src)
    n = len(pages)
    return how, "\n".join("=== page %d of %d ===\n%s" % (i + 1, n, t.rstrip())
                          for i, t in enumerate(pages)) or "(no text)"
  if ext in SHEETS:
    try:
      how, sheets = "openpyxl", xlsx_openpyxl(src)
    except Exception:
      how, sheets = "xml", xlsx_stdlib(src)
    n = len(sheets)
    return how, "\n".join("=== sheet %d of %d: %s ===\n%s" % (i + 1, n, name, t)
                          for i, (name, t) in enumerate(sheets))
  if ext in ("docx", "docm"):
    return "xml", docx_text(src)
  if ext in TEXTS or b"\0" not in head:
    with open(src, "rb") as fh:
      return "text", fh.read().decode("utf-8-sig", "replace")
  sys.exit("not a document read_doc converts (pdf, xlsx, xlsm, docx, csv or"
           " text); inspect it with bash")


def main():
  src, dst, cap = sys.argv[1], sys.argv[2], int(sys.argv[3])
  how, text = convert(src)
  data = text.encode("utf-8")
  if len(data) > cap:
    data = data[:cap].decode("utf-8", "ignore").encode("utf-8") + (
        "\n[... cut at %d bytes: read the rest of the original with code ...]"
        % cap).encode("utf-8")
  with open(dst + ".part", "wb") as fh:
    fh.write(data)
  os.replace(dst + ".part", dst)
  print("converted " + how)


if __name__ == "__main__":
  main()
"""
# characters of notes.md and checklist.md put in place of dropped turns
NOTES_INSERT_CHARS = 6_000
CHECKLIST_INSERT_CHARS = 3_000
# the newest messages always kept when old turns are dropped
KEEP_LAST_MESSAGES = 6
# The harness shows the start of notes.md and asks for an update after each
# compaction and every NOTES_EVERY_CALLS model calls.
NOTES_EVERY_CALLS = 25
NOTES_SHOW_CHARS = 3_000
# Package checkpoints: at these shares of the budget or the time, a note asks
# the model to run /tmp/work/package.py when a deliverable the task names is
# missing or was not written in the last STALE_CALLS model calls.
PACKAGE_SHARES = (0.3, 0.5, 0.8)
STALE_CALLS = 25
PACKAGE_SCRIPT = "package.py"
# After this many model calls with no file written under /tmp/work/ or a
# deliverable's folder, a note asks the model to record what blocks it,
# package and change approach.
NO_PROGRESS_CALLS = 20
# Phase budgets (PHASE_BUDGETS, off by default; needs TOKEN_BUDGET): the work
# runs through PHASES in order, each with a share of TOKEN_BUDGET. Unspent
# share passes on, so a phase ends when the counter (H1, every call) passes the
# sum of the shares up to it. The harness tracks the phase from tool activity
# (phase_of) and from its own notes: when the phase's share is spent, a note
# moves the agent on to the phase the budget has reached. PHASE_BUDGETS is "1"
# for DEFAULT_PHASE_BUDGETS or a list such as "understand=0.1,compute=0.5";
# phases left out get no share, and the shares are scaled to add up to 1.
PHASES = ("understand", "checklist", "draft", "compute", "verify", "package")
DEFAULT_PHASE_BUDGETS = (
    "understand=0.10,checklist=0.05,draft=0.12,compute=0.43,verify=0.12,"
    "package=0.18"
)
PHASE_PLAN = {
    "understand": "understand the task and its files",
    "checklist": f"write {WORK}/checklist.md",
    "draft": "draft every deliverable",
    "compute": "compute and improve",
    "verify": "verify against the checklist",
    "package": "package and finish",
}
# what the note asks for when it moves the agent on to a phase
PHASE_ASK = {
    "checklist": (
        f"write {WORK}/checklist.md now (every deliverable with its path and"
        " format, every hard requirement), then draft every deliverable"
    ),
    "draft": (
        "create every deliverable now, rough if need be, in its final place and"
        f" format through {WORK}/{PACKAGE_SCRIPT}, then improve it"
    ),
    "compute": (
        f"every deliverable should exist by now (run python3 {WORK}/"
        f"{PACKAGE_SCRIPT} if not); spend the next share on the calculations"
        " that improve them, and put each result into the files"
    ),
    "verify": (
        "stop new analysis; run code that checks each item of"
        f" {WORK}/checklist.md against the deliverables and fix what fails"
    ),
    "package": (
        f"run python3 {WORK}/{PACKAGE_SCRIPT} now, open every deliverable"
        " again, then finish with your summary"
    ),
}
PHASE_SYSTEM = (
    " It is planned in phases, each with a share of it: {plan}. A phase that"
    " needs less leaves its share to the next; when a phase has used its"
    " share, you will be told to move on."
)
# command signs used by phase_of: code run, file write (after QUIET_RE is
# removed), a check script and a zip
RUN_CODE_RE = re.compile(r"\b(?:python[\d.]*|node|Rscript|julia|octave)\b")
QUIET_RE = re.compile(r"\d?>&\d|&?\d?>\s*/dev/null")
WRITE_RE = re.compile(
    r">|\btee\b|\.write|open\([^)]*['\"][wax]|\.save\(|savefig|to_csv"
    r"|to_excel|to_json|writestr|make_archive|\bcp\b|\bmv\b"
)
VERIFY_RE = re.compile(r"(?:verif|validat|check|test)\w*\.py\b|\bassert\b", re.I)
ZIP_RE = re.compile(r"\bzip\s|zipfile|make_archive")
# A file the task names is a deliverable when it sits in a folder with one of
# these names, or when it does not exist at the start and one of
# DELIVER_WORDS comes shortly before it.
OUTPUT_DIRS = frozenset({
    "output",
    "outputs",
    "deliverable",
    "deliverables",
    "submission",
    "submissions",
    "results",
})
DELIVER_WORDS = re.compile(
    r"\b(writ|sav|submit|produc|creat|deliver|export|generat|output|place|put"
    r"|upload|return|provid|packag)",
    re.I,
)
FILE_EXTENSIONS = frozenset(
    "zip csv tsv xlsx xlsm xls docx doc pdf md txt json jsonl py ipynb dxf dwg"
    " ifc png jpg jpeg svg html htm yaml yml xml pptx tex step stp stl inp dat"
    " out geojson kml".split()
)
# a file path with an extension: /abs/path.ext, rel/path.ext or name.ext
PATH_RE = re.compile(
    r"(?<![\w/.-])((?:/|\.\.?/)?(?:[\w.-]+/)*[\w-][\w.-]*\.([A-Za-z][A-Za-z0-9]{0,5}))"
    r"(?![\w/])"
)
# Deliverable check (DELIVERABLE_CHECK, on by default): before the agent may
# finish, the harness checks each deliverable the task or WORK/checklist.md
# names: it exists, opens as its format (CHECK_SCRIPT, run with python3 in the
# task container) and changed after the first version the harness saw (when
# that was STALE_CALLS or more calls ago). Problems go back to the model once.
# A file the checklist names is a deliverable when it sits in an output-like
# folder, or when DELIVER_WORDS come before it on its line or in its section
# heading and it is missing or was written after the start; files under WORK
# never are. Checklist deliverables also join the H4 package checkpoints.
DELIVERABLE_CHECK = os.environ.get(
    "DELIVERABLE_CHECK", "1"
).strip().lower() in ("1", "true", "yes", "on")
MAX_DELIVERABLES = 30  # task and checklist deliverables together
CHECK_TIMEOUT_SEC = 120
CHECK_SCRIPT = r"""
import csv, io, json, os, sys, zipfile

OFFICE = {"xlsx": "xl/workbook.xml", "xlsm": "xl/workbook.xml",
          "docx": "word/document.xml", "pptx": "ppt/presentation.xml"}
TEXTS = ("csv", "tsv", "json", "jsonl")
TEXT_BYTES = 200 << 20  # larger JSON is not parsed
csv.field_size_limit(1 << 30)


def kind(name):
  base = name.rsplit("/", 1)[-1]
  return base.rsplit(".", 1)[-1].lower() if "." in base else ""


def table(data, ext):
  rows = 0
  try:
    text = data[:1 << 20].decode("utf-8-sig", "replace")
    for row in csv.reader(io.StringIO(text), delimiter="\t" if ext == "tsv" else ","):
      if any(c.strip() for c in row):
        rows += 1
        if rows > 1:
          return ""
  except csv.Error as exc:
    return "does not parse as %s (%s)" % (ext.upper(), exc)
  return "has a header row only (no data rows)" if rows else "has no rows"


def text_doc(data, ext):
  if not data.strip():
    return "holds only blank space"
  if ext in ("csv", "tsv"):
    return table(data, ext)
  try:
    if ext == "json":
      json.loads(data.decode("utf-8-sig"))
    else:
      for n, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        if line.strip():
          try:
            json.loads(line)
          except ValueError as exc:
            return "line %d is not valid JSON (%s)" % (n, exc)
  except ValueError as exc:
    return "is not valid JSON (%s)" % exc
  return ""


def zipped(path, ext):
  with zipfile.ZipFile(path) as z:
    bad = z.testzip()
    if bad:
      return "is a damaged zip (bad member %s)" % bad
    infos = [i for i in z.infolist() if not i.is_dir()]
    if ext in OFFICE:
      if OFFICE[ext] not in {i.filename for i in infos}:
        return "is a zip but not a valid %s (no %s)" % (ext, OFFICE[ext])
      return ""
    if not infos:
      return "is a zip with no files in it"
    out = []
    for i in infos:
      if not i.file_size:
        out.append("%s is empty" % i.filename)
      elif kind(i.filename) in TEXTS and i.file_size <= TEXT_BYTES:
        problem = text_doc(z.read(i), kind(i.filename))
        if problem:
          out.append("%s %s" % (i.filename, problem))
    if out:
      more = " and %d more" % (len(out) - 5) if len(out) > 5 else ""
      return "holds files that look unfinished: " + "; ".join(out[:5]) + more
  return ""


def pdf(path):
  with open(path, "rb") as fh:
    head = fh.read(1024)
    fh.seek(0, 2)
    fh.seek(max(0, fh.tell() - 2048))
    tail = fh.read()
  if b"%PDF-" not in head:
    return "is not a PDF (no %PDF- header)"
  if b"%%EOF" not in tail:
    return "is not a complete PDF (no %%EOF at the end)"
  return ""


def check(path):
  ext = kind(path)
  try:
    size = os.path.getsize(path)
  except OSError:
    return "is missing"
  if not size:
    return "is empty (0 bytes)"
  try:
    if ext == "zip" or ext in OFFICE:
      return zipped(path, ext)
    if ext == "pdf":
      return pdf(path)
    if ext in TEXTS and size <= TEXT_BYTES:
      with open(path, "rb") as fh:
        return text_doc(fh.read(), ext)
  except Exception as exc:  # any failure to open is the finding
    return "does not open as %s (%s: %s)" % (ext, type(exc).__name__, exc)
  return ""


print(json.dumps({p: check(p) for p in json.loads(sys.argv[1])}))
"""
# Reviewer pass (REVIEW_PASS, off by default): at the first answer without a
# tool call, after the deliverable check, one extra model call without tools
# sees only checklist.md, the file list with sizes and the last check output
# (the agent's last check command and the deliverable check's findings), and
# names the checklist items they do not show as met. Its note and the
# deliverable check's go back to the model together in one message, once; the
# model then has REVIEW_FIX_CALLS model calls to fix them or state them, and its
# next answer without a tool call ends the run. The reviewer call counts toward
# TOKEN_BUDGET. Its prompt holds REVIEW_SYSTEM and three parts of at most
# REVIEW_PART_CHARS characters each (about 4,500 tokens at four characters per
# token), and its output is capped at REVIEW_OUTPUT_TOKENS.
REVIEW_PASS = os.environ.get("REVIEW_PASS", "0").strip().lower() in (
    "1", "true", "yes", "on"
)
REVIEW_PART_CHARS = 5_000
REVIEW_OUTPUT_TOKENS = 8_000
REVIEW_FIX_CALLS = 10
REVIEW_FILES = 300  # file list lines read from the container
REVIEW_ITEMS = 10  # unmet items passed on
REVIEW_ITEM_CHARS = 300
# a check the agent ran: a check script, an assert, or a task tool so named
CHECK_TOOL_RE = re.compile(r"verif|validat|check|test", re.I)
REVIEW_SYSTEM = """You review an engineering agent's work before it reports that it is done. You see only three \
things: the agent's checklist (/tmp/work/checklist.md), the files it produced with their sizes in bytes, and the \
output of its last check. You cannot run anything or open any file.

For each item of the checklist (each deliverable and each hard requirement), decide whether what you see shows that \
it is met: the file exists, is not trivially small, and a check output covers the requirement and passed. An item no \
check covered, a check that failed, a missing or empty file, or a check output that contradicts the item is unmet.

Answer with one line per unmet item, at most 10, most important first, each in this form:
UNMET: <the checklist item, short> - <what is missing, failed or not shown>
If every item is shown as met, answer with the single line ALL MET. Write nothing else."""
UNMET_RE = re.compile(r"^\s*(?:[-*]|\d+[.)])?\s*\**UNMET\**\s*[:\-]\s*(.+)$", re.I)
FINISH_MARGIN_SEC = 180
RETRY_WAITS = (5, 15, 30, 60, 120)
# How endpoints word an error saying the conversation no longer fits (xAI's:
# "maximum prompt length is N but the request contains M tokens"). OpenAI's
# error for too many tools ("'tools': array too long") does not match.
CONTEXT_FULL = re.compile(
    r"context.?(length|window|size|limit)|maximum context|too many"
    r" tokens|prompt is too long|maximum prompt length"
    r"|(input|prompt|request|messages?)\b[^.]{0,40}(too long|exceed)"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
# The context window and the prompt's share of it, as vLLM, OpenAI, Anthropic,
# Gemini and xAI word them in such an error.
WINDOW_RE = re.compile(
    r"maximum context length (?:is |of )?(\d+)"
    r"|context (?:window|length|size)(?: limit)?(?: is| of)? (\d+)"
    r"|tokens? > (\d+) maximum|maximum number of tokens allowed \((\d+)\)"
    r"|maximum prompt length is (\d+)",
    re.I,
)
PROMPT_RE = re.compile(
    r"(\d+) input tokens|(\d+) in the messages|prompt is too long: (\d+)"
    r"|input token count \((\d+)\)|request contains (\d+) tokens",
    re.I,
)
MIN_OUTPUT = 1024  # the fewest output tokens to ask for
# characters an unread tool result keeps, however full the context
UNREAD_KEEP = 600
# tokens left free in the window, since tokenizers count a little differently
CONTEXT_MARGIN = 1024
# How endpoints word an error refusing a parameter or value outright, unlike one
# that names a smaller maximum.
UNSUPPORTED = re.compile(
    r"unsupported|unrecogni[sz]ed|unknown|not supported|does not support|not"
    r" (allowed|permitted)"
    r"|extra (inputs|fields)|unexpected",
    re.I,
)
# The standard fields of a streamed tool call, of its function, and of a reply's
# delta. Any other field an endpoint sends goes back with the message: Gemini
# refuses a tool call without its thought signature, which comes in the call's
# extra_content.
CALL_FIELDS = {"index", "id", "type", "function"}
FUNCTION_FIELDS = {"name", "arguments"}
DELTA_FIELDS = {
    "role",
    "content",
    "tool_calls",
    "function_call",
    "refusal",
    "audio",
    "annotations",
    "reasoning_content",
    "reasoning",
}

client = openai.AsyncOpenAI(
    base_url=os.environ.get("MODEL_BASE_URL"),
    api_key=os.environ.get("MODEL_API_KEY") or "none",
    max_retries=0,
    timeout=900,
)

SYSTEM = """You are an expert engineer working on a task in a Linux container. Your tools act inside it: bash (it \
starts in {workdir}), read_file, write_file and edit_file{view}{doc}. The container has no internet access.{mcp}

How to work:
- Read the whole task, then look at the files you were given before choosing an approach.
- First write /tmp/work/checklist.md: every deliverable (path, name, format) and every hard requirement the task \
states (limits, gates, connections, required fields). Then create every deliverable at once, even as a rough \
draft, where and in the format the task asks, and keep it valid as you improve it: a partial deliverable earns \
credit, a missing one earns none.
- Keep one script, /tmp/work/package.py, that rebuilds every deliverable in its final place and format from your \
work files and is safe to run again. Run it after each real improvement, so the graded files always hold your best \
work. You will be reminded at 30 %, 50 % and 80 % of your budget or time.
- Read each source document once: {convert}, and record the \
facts, numbers and decisions you will need in /tmp/work/notes.md as you go. Later, read those files instead of the \
originals. You will be shown notes.md every 25 calls and when old turns are removed; keep it current. Save scripts you run more than once under /tmp/work/ rather than retyping them.
- Work in small, verified steps. Compute numbers with code rather than by hand, and check units.
- When the task says how the result is checked (a time limit, a format, a test), check it that way yourself.
- Produce office and binary formats (docx, xlsx, pdf, zip, ...) with code, such as python3 and the libraries in the \
container, so they are real files of that format.
- Before you finish, run code that checks each item of /tmp/work/checklist.md against the files you produced, and \
open every deliverable again. In your summary, call a requirement met only if such a check showed it; name the \
ones that failed or were not checked.
- Your model use has a budget. You will be told when half and most of it are used; then finish and package what \
you have rather than start new work.{phases}
- You have about {minutes} minutes in total; the time left is shown after the results of your tools.

When the work is done, answer without calling a tool: a short summary of what you delivered (the path of each file) \
and the key results. That answer is graded together with your files."""

DOC_SYSTEM = """, and read_doc, which shows a PDF, spreadsheet, Word file or CSV \
as text"""
CONVERT = "convert PDFs, spreadsheets and drawings to text under /tmp/work/"
DOC_CONVERT = (
    "read_doc converts each PDF, spreadsheet, Word file or CSV to text once"
    " (under /tmp/work/docs/) and shows the pages or lines you ask for;"
    " convert drawings to text or images under /tmp/work/ yourself"
)

VIEW_SYSTEM = """, and view_image, which shows you a PNG or JPEG (a drawing, plot or scanned \
page) as an image: look at drawings with it rather than printing their pixels as text"""

MCP_DIRECT = """

The task also offers its own tools (the functions named <server>__<tool>)."""

MCP_CATALOG = """

The task also offers its own tools, listed below by server. Call mcp_find to see a tool's parameters, then mcp_call \
to run it.
{catalog}"""

SUMMARY_PROMPT = """The conversation is getting long, so the earlier turns will be removed, and /tmp/work/notes.md is \
empty. Write the notes that let you continue without those turns: what the task requires, what you found in the \
files, every file you created or changed (with its path and state), the numbers and decisions so far, and what \
remains to do. Be specific. Your answer is saved as /tmp/work/notes.md: keep that file up to date from now on and \
read it instead of the original documents."""


def tool(
    name: str, description: str, required: list[str], **properties: Any
) -> dict[str, Any]:
  """Builds an OpenAI function-tool definition dictionary.

  Args:
    name: Tool function name.
    description: Human-readable tool description.
    required: List of required parameter names.
    **properties: Parameter JSON Schema definitions keyed by parameter name.

  Returns:
    An OpenAI function-tool specification dictionary.
  """
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": properties,
              "required": required,
          },
      },
  }


TOOLS = [
    tool(
        "bash",
        "Run a bash command in the task container and return its exit code and"
        " output. Each call starts a new shell in the working directory: only"
        " files persist between calls.",
        ["command"],
        command={"type": "string"},
        timeout_sec={
            "type": "integer",
            "description": (
                "Stop the command after this many seconds (default 120)."
            ),
        },
    ),
    tool(
        "read_file",
        "Read a text file from the task container.",
        ["path"],
        path={"type": "string"},
    ),
    tool(
        "write_file",
        "Create or overwrite a file in the task container; parent directories"
        " are created.",
        ["path", "content"],
        path={"type": "string"},
        content={"type": "string"},
        append={
            "type": "boolean",
            "description": (
                "Add to the end of the file instead (write a large file in"
                " parts)."
            ),
        },
    ),
    tool(
        "edit_file",
        "Replace exact text in a file. old_text must occur exactly once unless"
        " replace_all is true.",
        ["path", "old_text", "new_text"],
        path={"type": "string"},
        old_text={"type": "string"},
        new_text={"type": "string"},
        replace_all={"type": "boolean"},
    ),
]
VIEW_TOOL = tool(
    "view_image",
    "Look at a PNG or JPEG file in the task container (a drawing, plot or"
    " scanned page): it is shown to you as an image after the tool results,"
    f" at most {VIEW_IMAGE_MAX_SIDE} pixels on its longest side. Convert a PDF"
    " page or another format to PNG first; to read small text, crop the region"
    " to a new PNG with code and view that. An image stays in view for"
    f" {IMAGE_KEEP_CALLS} model calls, {IMAGE_KEEP} at most at a time: record"
    " what you read in /tmp/work/notes.md.",
    ["path"],
    path={"type": "string"},
)
DOC_TOOL = tool(
    "read_doc",
    "Read a PDF, spreadsheet (xlsx), Word file (docx), CSV or text file as"
    " text. The first call converts it once and caches the text under"
    f" /tmp/work/{DOCS_DIR}/ (search that file with grep); later calls read"
    f" the cache. Returns at most {READ_DOC_CHARS} characters: ask for the"
    " pages or lines you need.",
    ["path"],
    path={"type": "string"},
    pages={
        "type": "string",
        "description": (
            'PDF pages or spreadsheet sheets, from 1: "3", "2-5" or "4-".'
        ),
    },
    lines={
        "type": "string",
        "description": (
            'Lines of the cached text, from 1: "120-260" or "300-".'
        ),
    },
)
MCP_TOOLS = [
    tool(
        "mcp_find",
        "Show the description and parameters of the task's own tools that match"
        " a query.",
        ["query"],
        query={
            "type": "string",
            "description": "A tool name, or words describing what you need.",
        },
    ),
    tool(
        "mcp_call",
        "Run one of the task's own tools.",
        ["tool", "arguments"],
        tool={"type": "string", "description": "The tool's name as listed."},
        arguments={"type": "object"},
    ),
]


def span(value: Any, last: int) -> tuple[int, int] | str:
  """Parses a range such as `3`, `"2-5"` or `"4-"` within `1..last`.

  Args:
    value: The requested range (an int or a string).
    last: The highest number there is.

  Returns:
    `(first, last)` clamped to `last`, or an error message.
  """
  text = str(value).strip().replace(" ", "").replace("–", "-")
  found = re.fullmatch(r"(\d+)(?:(-)(\d*))?", text)
  if not found:
    return f'{value!r} is not a range such as "3", "2-5" or "4-"'
  first = int(found.group(1))
  end = (
      int(found.group(3))
      if found.group(3)
      else (last if found.group(2) else first)
  )
  if first < 1 or first > last or end < first:
    return f"{value!r} is outside 1-{last}"
  return first, min(end, last)


def clip(text: str, limit: int = TOOL_RESULT_CHARS) -> str:
  """Truncates `text` in the middle if it exceeds `limit` characters.

  Args:
    text: String to clip.
    limit: Maximum character length before truncation.

  Returns:
    The original string if within `limit`, or a middle-truncated string.
  """
  if len(text) <= limit:
    return text
  head = limit * 2 // 3
  return (
      f"{text[:head]}\n[... {len(text) - limit} characters cut"
      f" ...]\n{text[-(limit - head):]}"
  )


def image_size(data: bytes) -> tuple[str, int, int] | None:
  """Reads the type and size of a PNG or JPEG image from its bytes.

  Args:
    data: The file's bytes (a PNG needs only its first 24).

  Returns:
    `(mime type, width, height)`, or None if `data` is not a PNG or JPEG.
  """
  if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
    width, height = struct.unpack(">II", data[16:24])
    return "image/png", width, height
  if data[:2] != b"\xff\xd8":
    return None
  n = 2
  while n + 4 <= len(data):
    if data[n] != 0xFF:
      return None
    marker = data[n + 1]
    if marker == 0xFF:  # fill byte
      n += 1
      continue
    if marker in (0x01, 0xD8) or 0xD0 <= marker <= 0xD7:  # no length
      n += 2
      continue
    (length,) = struct.unpack(">H", data[n + 2:n + 4])
    # start of frame: every SOFn but DHT (C4), JPG (C8) and DAC (CC)
    if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
      if n + 9 > len(data):
        return None
      height, width = struct.unpack(">HH", data[n + 5:n + 9])
      return "image/jpeg", width, height
    n += 2 + length
  return None


def image_tokens(width: int, height: int) -> int:
  """Estimates an image's input tokens: `IMAGE_TILE_TOKENS` per tile.

  Args:
    width: Width in pixels.
    height: Height in pixels.

  Returns:
    The estimate (one tile for an image within half a tile each way).
  """
  if width <= IMAGE_TILE // 2 and height <= IMAGE_TILE // 2:
    return IMAGE_TILE_TOKENS
  return (
      -(-width // IMAGE_TILE) * -(-height // IMAGE_TILE) * IMAGE_TILE_TOKENS
  )


@functools.lru_cache(maxsize=32)
def url_tokens(url: str) -> int:
  """Estimates the input tokens of an image part's `data:` URL."""
  head, _, data = url.partition(";base64,")
  if not head.startswith("data:image/") or not data:
    return IMAGE_TOKENS_UNKNOWN
  try:
    found = image_size(base64.b64decode(data))
  except ValueError:
    found = None
  return image_tokens(found[1], found[2]) if found else IMAGE_TOKENS_UNKNOWN


def is_image(part: Any) -> bool:
  """Returns whether a content part is an image."""
  return isinstance(part, dict) and part.get("type") == "image_url"


def part_tokens(part: dict[str, Any]) -> int:
  """Estimates the input tokens of an image content part."""
  image = part.get("image_url")
  url = image.get("url") if isinstance(image, dict) else image
  return url_tokens(url) if isinstance(url, str) else IMAGE_TOKENS_UNKNOWN


def message_chars(message: dict[str, Any]) -> int:
  """Returns the JSON length of `message`, as `estimate_prompt_tokens` counts it.

  An image part counts as 4 characters per estimated token (`image_tokens`)
  rather than its base64 length.

  Args:
    message: One conversation message.

  Returns:
    Characters of the message's JSON, `output_items` left out.
  """
  m = {k: v for k, v in message.items() if k != "output_items"}
  content, extra = m.get("content"), 0
  if isinstance(content, list) and any(is_image(p) for p in content):
    extra = 4 * sum(part_tokens(p) for p in content if is_image(p))
    m["content"] = [{"type": "image_url"} if is_image(p) else p for p in content]
  return len(json.dumps(m)) + extra


def strip_images(
    message: dict[str, Any], parts: Any = None, text: str = IMAGE_REMOVED
) -> bool:
  """Puts `text` in place of image parts of `message`.

  A message left with text parts only gets that text as a plain string.

  Args:
    message: The message to change in place.
    parts: The image parts to remove (default: all of them).
    text: What replaces each part.

  Returns:
    `True` if a part was removed.
  """
  content = message.get("content")
  if not isinstance(content, list):
    return False
  out, changed = [], False
  for p in content:
    if is_image(p) and (parts is None or any(p is q for q in parts)):
      out.append({"type": "text", "text": text})
      changed = True
    else:
      out.append(p)
  if not changed:
    return False
  if any(is_image(p) for p in out):
    message["content"] = out
  else:
    message["content"] = "\n".join(
        str(p.get("text", "")) for p in out if isinstance(p, dict)
    )
  return True


def short_arguments(text: str) -> str:
  """Cuts a tool call's JSON arguments down, keeping them a valid JSON object.

  Each string value (or the JSON of another value) keeps an equal share of
  `CUT_KEEP` characters, and at least 80. Endpoints refuse a conversation with
  malformed arguments, so the result is always a JSON object.

  Args:
    text: The call's arguments, a JSON string.

  Returns:
    The shortened arguments as a JSON string.
  """
  try:
    args = json.loads(text or "{}")
  except ValueError:
    args = None
  if not isinstance(args, dict):
    return json.dumps(
        {"cut": (text or "")[:CUT_KEEP] + ARGUMENT_CUT_MARK}, ensure_ascii=False
    )
  each = max(80, CUT_KEEP // max(1, len(args)))
  out = {}
  for key, value in args.items():
    value_text = (
        value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    )
    out[key] = (
        value_text[:each] + ARGUMENT_CUT_MARK if len(value_text) > each else value
    )
  return json.dumps(out, ensure_ascii=False)


def named_files(instruction: str, workdir: str) -> list[tuple[str, bool]]:
  """Finds the files a task text names, with whether it asks to make them.

  Args:
    instruction: The task text.
    workdir: The folder relative paths start from.

  Returns:
    Up to 20 `(absolute path, asked)` pairs in order of first mention: `asked`
    is whether one of `DELIVER_WORDS` comes in the 100 characters before a
    mention.
  """
  found: dict[str, bool] = {}
  for start, path in mentions(instruction, workdir):
    before = instruction[max(0, start - 100):start]
    asked = bool(DELIVER_WORDS.search(before))
    found[path] = found.get(path, False) or asked
  return list(found.items())[:20]


def mentions(text: str, workdir: str) -> list[tuple[int, str]]:
  """Returns `(offset, absolute path)` of each file path with a known extension.

  Args:
    text: Text that names files.
    workdir: The folder relative paths start from.
  """
  out = []
  for m in PATH_RE.finditer(text):
    if m.group(2).lower() not in FILE_EXTENSIONS:
      continue
    path = m.group(1)
    out.append((
        m.start(),
        posixpath.normpath(
            path if path.startswith("/") else posixpath.join(workdir, path)
        ),
    ))
  return out


def checklist_files(text: str, workdir: str) -> list[tuple[str, bool]]:
  """Finds the files a checklist names, with whether it asks to make them.

  A checklist lists deliverables under a heading ("## Deliverables",
  "Outputs:"), so a path is asked for when one of `DELIVER_WORDS` comes before
  it on its line or in the heading of its section (a line that starts with `#`,
  or ends with `:` and names no file).

  Args:
    text: The checklist text.
    workdir: The folder relative paths start from.

  Returns:
    `(absolute path, asked)` pairs in order of first mention.
  """
  found: dict[str, bool] = {}
  section = ""
  for line in text.splitlines():
    named = mentions(line, workdir)
    for start, path in named:
      asked = bool(
          DELIVER_WORDS.search(line[:start]) or DELIVER_WORDS.search(section)
      )
      found[path] = found.get(path, False) or asked
    stripped = line.strip()
    if stripped.startswith("#") or (stripped.endswith(":") and not named):
      section = stripped
  return list(found.items())


def in_output_dir(path: str) -> bool:
  """Returns whether `path` sits in a folder named like an output folder."""
  return any(part.lower() in OUTPUT_DIRS for part in path.split("/")[:-1])


def phase_shares(text: str) -> tuple[float, ...] | None:
  """Parses `PHASE_BUDGETS` into one share per phase of `PHASES`.

  Args:
    text: "0" (or empty) for off, "1" for `DEFAULT_PHASE_BUDGETS`, or
      `name=share` items separated by commas.

  Returns:
    The shares in `PHASES` order, scaled to add up to 1, or None when off.

  Raises:
    ValueError: on an unknown phase, a negative share or no share at all.
  """
  text = text.strip().lower()
  if text in ("", "0", "false", "no", "off"):
    return None
  if text in ("1", "true", "yes", "on"):
    text = DEFAULT_PHASE_BUDGETS
  shares = dict.fromkeys(PHASES, 0.0)
  for item in text.split(","):
    name, sep, value = item.partition("=")
    name = name.strip()
    if not sep or name not in shares:
      raise ValueError(f"PHASE_BUDGETS: {item.strip()!r} is not phase=share")
    shares[name] = float(value)
    if shares[name] < 0:
      raise ValueError(f"PHASE_BUDGETS: {item.strip()!r} is negative")
  total = sum(shares.values())
  if total <= 0:
    raise ValueError("PHASE_BUDGETS: no phase has a share")
  return tuple(shares[p] / total for p in PHASES)


PHASE_SHARES = phase_shares(os.environ.get("PHASE_BUDGETS", "0"))


def phase_of(
    name: str,
    args: dict[str, Any],
    phase: int,
    deliverables: list[str],
    workdir: str,
) -> int:
  """Returns the phase a tool call shows the agent in, never an earlier one.

  Signs, by index of `PHASES`: writing checklist.md (checklist); writing a
  deliverable, a file in an output-like folder or package.py, or running
  package.py (draft); after the draft, running code, writing a work file or
  calling a task tool (compute); after compute, reading checklist.md or
  running a check script (verify); after verify, running package.py or
  making a zip (package). Reading sources never moves the phase.

  Args:
    name: The tool called.
    args: Its parsed arguments.
    phase: The current phase index.
    deliverables: The deliverable paths known so far.
    workdir: The folder relative paths start from.

  Returns:
    The phase index after the call.
  """
  checklist, draft, compute, verify, package = 1, 2, 3, 4, 5
  work = WORK.rstrip("/")
  listed = f"{work}/checklist.md"
  script = f"{work}/{PACKAGE_SCRIPT}"

  def deliverable(path: str) -> bool:
    return path in deliverables or in_output_dir(path)

  path = str(args.get("path", ""))
  path = posixpath.normpath(
      path if path.startswith("/") else posixpath.join(workdir, path)
  )
  if name in ("write_file", "edit_file"):
    if path == listed:
      return max(phase, checklist)
    if deliverable(path) or path == script:
      return max(phase, draft)
    if phase >= draft and path.startswith(work + "/"):
      return max(phase, compute)
    return phase
  if name == "read_file":
    if phase >= compute and path == listed:
      return verify
    return phase
  if name in ("read_doc", "view_image", "mcp_find"):
    return phase
  if name != "bash":  # a task tool (MCP)
    return max(phase, compute) if phase >= draft else phase
  command = str(args.get("command", ""))
  paths = [p for _, p in mentions(command, workdir)]
  writes = bool(WRITE_RE.search(QUIET_RE.sub("", command)))
  runs = bool(RUN_CODE_RE.search(command))
  if runs and re.search(rf"\b{re.escape(PACKAGE_SCRIPT)}\b", command):
    return package if phase >= verify else max(phase, draft)
  if phase >= verify and ZIP_RE.search(command):
    return package
  if any(p.endswith("/checklist.md") for p in paths):
    if writes and phase <= checklist:
      return checklist
    if not writes and phase >= compute:
      return max(phase, verify)
  if writes and any(deliverable(p) for p in paths):
    return max(phase, draft)
  if phase >= compute and runs and VERIFY_RE.search(command):
    return max(phase, verify)
  if phase == draft and runs:
    return compute
  return phase


def parse_arguments(call: dict[str, Any]) -> dict[str, Any] | str:
  """Parses a tool call's arguments into a dict or returns an error string.

  Rewrites `call["arguments"]` as canonical JSON (`"{}"` when invalid) because
  endpoints reject conversations containing malformed tool-call arguments.

  Args:
    call: Tool-call dictionary with an `arguments` JSON string field.

  Returns:
    The parsed arguments dictionary, or an error string for the model.
  """

  def reject(constant):
    raise ValueError(f"{constant} is not valid JSON")

  try:
    args = json.loads(call["arguments"] or "{}", parse_constant=reject)
    if not isinstance(args, dict):
      raise ValueError("the arguments must be a JSON object")
    call["arguments"] = (
        json.dumps(args, ensure_ascii=False)
        .encode("utf-8", "replace")
        .decode("utf-8")
    )
    return args
  except ValueError as exc:
    call["arguments"] = "{}"
    return (
        f"error: the arguments are not a valid JSON object ({exc}); send the"
        " call again"
    )


def unique_name(name: str, taken: Any) -> str:
  """Truncates `name` to 64 chars and appends `_2`, `_3`, ... if in `taken`.

  Args:
    name: Desired function name.
    taken: Collection or mapping of already-used function names.

  Returns:
    A unique function name of at most 64 characters.
  """
  candidate, n = name[:64], 1
  while candidate in taken:
    n += 1
    candidate = f"{name[:63 - len(str(n))]}_{n}"
  return candidate


def visible(text: str) -> str:
  """Strips `<think>...</think>` reasoning blocks from `text`.

  Args:
    text: Assistant response content string.

  Returns:
    The trimmed response text with inline `<think>` blocks removed.
  """
  return re.sub(r"<think>.*?(</think>|$)", "", text or "", flags=re.S).strip()


def extra_fields(part: Any, known: set[str]) -> dict[str, Any]:
  """Extracts non-null extra fields from a streamed SDK object `part`.

  The OpenAI SDK stores undeclared provider fields in `part.model_extra`.

  Args:
    part: Streamed Pydantic model object (delta, tool call, or function).
    known: Set of standard field names to exclude.

  Returns:
    Dictionary of extra fields not in `known` whose values are not `None`.
  """
  fields = getattr(part, "model_extra", None) or {}
  return {k: v for k, v in fields.items() if k not in known and v is not None}


def merged(old: Any, new: Any, key: str = "") -> Any:
  """Merges a single delta's extra field value `new` into `old`.

  Merges dictionaries key-by-key, concatenates lists, and replaces scalars.
  Delegates `thinking_blocks` lists to `thinking_blocks()`.

  Args:
    old: Accumulated field value so far.
    new: Incoming delta field value.
    key: Field name being merged.

  Returns:
    The merged field value.
  """
  if key == "thinking_blocks" and isinstance(new, list):
    return thinking_blocks(old if isinstance(old, list) else [], new)
  if isinstance(old, dict) and isinstance(new, dict):
    return {**old, **{k: merged(old.get(k), v, k) for k, v in new.items()}}
  if isinstance(old, list) and isinstance(new, list):
    return old + new
  return new


def thinking_blocks(
    blocks: list[dict[str, Any]], new: list[Any]
) -> list[dict[str, Any]]:
  """Accumulates streamed Claude `thinking_blocks` deltas.

  Joins consecutive deltas into the current block until a `signature` closes it;
  redacted blocks (containing `data`) arrive whole and are kept separate.

  Args:
    blocks: Existing list of accumulated thinking blocks.
    new: New list of thinking block deltas from the stream chunk.

  Returns:
    Updated list of thinking block dictionaries.
  """
  out = [dict(b) for b in blocks]
  for b in new:
    if not isinstance(b, dict):
      continue
    last = out[-1] if out else None
    if (
        last is None
        or last.get("signature")
        or last.get("data")
        or b.get("data")
        or last.get("type") != b.get("type")
    ):
      out.append(dict(b))
      continue
    last["thinking"] = (last.get("thinking") or "") + (b.get("thinking") or "")
    if b.get("signature"):
      last["signature"] = b["signature"]
  return out


def signed(block: Any) -> bool:
  """Returns whether `block` has a `signature` or redacted `data` field.

  Args:
    block: Candidate thinking block dictionary.

  Returns:
    `True` if Claude will accept `block` in a subsequent turn, else `False`.
  """
  return isinstance(block, dict) and bool(
      block.get("signature") or block.get("data")
  )


def drop_thinking(
    message: dict[str, Any], unless: Any = lambda block: False
) -> dict[str, Any]:
  """Filters `thinking_blocks` in `message`, keeping blocks matching `unless`.

  Args:
    message: Assistant message dictionary to modify in place.
    unless: Predicate `unless(block)` returning `True` for blocks to keep.

  Returns:
    The modified `message` dictionary.
  """
  if isinstance(message.get("thinking_blocks"), list):
    message["thinking_blocks"] = [
        b for b in message["thinking_blocks"] if unless(b)
    ]
  fields = message.get("provider_specific_fields")
  if isinstance(fields, dict) and isinstance(
      fields.get("thinking_blocks"), list
  ):
    message["provider_specific_fields"] = {
        **fields,
        "thinking_blocks": [b for b in fields["thinking_blocks"] if unless(b)],
    }
  return message


def marked(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Returns the messages a Chat Completions call sends.

  For Claude, this is a copy whose system prompt and newest message carry
  `cache_control` (2 of Claude's 4 cache breakpoints), so every turn reads the
  conversation so far from the cache instead of paying for all of it again.
  The stored conversation stays as it is.

  Args:
    messages: The conversation so far.

  Returns:
    `messages` itself for other models, or the marked copy for Claude.
  """
  if not CACHE_MARK:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


def response_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Converts Chat Completions messages into Responses API input items.

  Assistant turns produced by the Responses API are replayed using their saved
  output items (including encrypted reasoning). Each function call takes its id
  and name from the turn's stored tool call, and its arguments as
  `parse_arguments` rewrote them.

  Args:
    messages: Conversation messages in Chat Completions format.

  Returns:
    The `input` list for a Responses API call.
  """
  items = []
  for m in messages:
    if m["role"] == "tool":
      items.append({
          "type": "function_call_output",
          "call_id": m["tool_call_id"],
          "output": m["content"],
      })
    elif m["role"] != "assistant":
      content = m["content"]
      if isinstance(content, list):  # text and image parts
        content = [
            {"type": "input_image", "image_url": p["image_url"]["url"]}
            if is_image(p)
            else {"type": "input_text", "text": p.get("text", "")}
            for p in content
        ]
      items.append({"role": m["role"], "content": content})
    elif "output_items" in m:
      calls = iter(m.get("tool_calls") or [])
      for item in m["output_items"]:
        call = None
        if item.get("type") == "function_call":
          call = next(calls, None)
        if call:
          item = {
              **item,
              "call_id": call["id"],
              "name": call["function"]["name"],
              "arguments": call["function"]["arguments"],
          }
        items.append(item)
    else:
      if m.get("content"):
        items.append({"role": "assistant", "content": m["content"]})
      items += [
          {
              "type": "function_call",
              "call_id": c["id"],
              "name": c["function"]["name"],
              "arguments": c["function"]["arguments"],
          }
          for c in m.get("tool_calls") or []
      ]
  return items


def chat_usage(usage: Any) -> Any:
  """Returns Responses API `usage` in the shape `record` and `report` read.

  Args:
    usage: A Responses API usage object, or None.

  Returns:
    An object with `prompt_tokens`, `completion_tokens` and
    `prompt_tokens_details.cached_tokens`, as Chat Completions reports them, or
    None.
  """
  if usage is None:
    return None
  details = getattr(usage, "input_tokens_details", None)
  return types.SimpleNamespace(
      prompt_tokens=usage.input_tokens or 0,
      completion_tokens=usage.output_tokens or 0,
      prompt_tokens_details=types.SimpleNamespace(
          cached_tokens=getattr(details, "cached_tokens", 0) or 0
      ),
  )


class MCPServer(taskbridge.MCPClient):
  """Client wrapper for a single task MCP server and its discovered tools."""

  def __init__(self, session: taskbridge.Session, spec: dict[str, Any]):
    super().__init__(session, spec["url"], client="custom-harness")
    self.name = spec["name"]
    self.tools: list[dict[str, Any]] = []

  async def start(self) -> None:
    """Initializes the MCP session and fetches the server's tool list."""
    await self.initialize()
    self.tools = await self.list_tools()

  async def call(self, name: str, arguments: dict[str, Any]) -> str:
    """Calls tool `name` on the MCP server and formats the result as text.

    Args:
      name: Unprefixed MCP tool name on this server.
      arguments: Tool input arguments dictionary.

    Returns:
      Formatted text output (prefixed with `error: ` if `isError` is set).
    """
    result = await self.call_tool(name, arguments)
    parts = []
    content = (
        result.get("content") if isinstance(result.get("content"), list) else []
    )
    for item in content:
      kind = item.get("type") if isinstance(item, dict) else None
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind == "resource":
        parts.append(json.dumps(item.get("resource"))[:TOOL_RESULT_CHARS])
      elif kind == "resource_link":  # its uri, name and mimeType
        parts.append(json.dumps(item)[:TOOL_RESULT_CHARS])
      else:
        parts.append(f"[{kind or 'unknown'} content not shown]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(parts) or "(no content)"
    return f"error: {text}" if result.get("isError") else text


class Reply:
  """Accumulates a streamed chat-completion response and its tool calls."""

  def __init__(self):
    self.text, self.reasoning, self.calls, self.usage, self.finish = (
        "",
        "",
        {},
        None,
        None,
    )
    self.extra = {}  # fields beyond DELTA_FIELDS, sent back with the message
    self._by_index, self._by_id, self._last = {}, {}, None

  def add_call(self, part: Any) -> None:
    """Adds one streamed tool-call delta to the accumulated calls.

    Groups deltas by `index`, or by `id` when an endpoint omits or reuses
    `index`. Deltas with neither continue the most recent call unless
    `_another_call` detects a new call boundary. Preserves provider-specific
    extra fields on both the call and its `function`.

    Args:
      part: Streamed tool-call delta object from a completion chunk.
    """
    index, call_id = (
        getattr(part, "index", None),
        getattr(part, "id", None) or "",
    )
    function = getattr(part, "function", None)
    name = (getattr(function, "name", None) or "") if function else ""
    key = self._by_index.get(index) if index is not None else None
    if (
        key is not None
        and call_id
        and self.calls[key]["id"] not in ("", call_id)
    ):
      key = None
    if (
        key is not None
        and not call_id
        and name
        and self._another_call(self.calls[key], name)
    ):
      key = None
    if key is None and call_id:
      key = self._by_id.get(call_id)
    if (
        key is None
        and index is None
        and not call_id
        and self._last is not None
        and not (name and self._another_call(self.calls[self._last], name))
    ):
      key = self._last
    if key is None:
      key = len(self.calls)
      self.calls[key] = {
          "id": "",
          "name": "",
          "arguments": "",
          "extra": {},
          "function_extra": {},
      }
    if index is not None:
      self._by_index[index] = key
    if call_id:
      self._by_id[call_id] = key
    call = self.calls[key]
    call["id"] = call["id"] or call_id
    call["name"] = call["name"] or name
    call["arguments"] += (
        (getattr(function, "arguments", None) or "") if function else ""
    )
    call["extra"] = merged(call["extra"], extra_fields(part, CALL_FIELDS))
    if function:
      call["function_extra"] = merged(
          call["function_extra"], extra_fields(function, FUNCTION_FIELDS)
      )
    self._last = key

  @staticmethod
  def _another_call(call: dict[str, Any], name: str) -> bool:
    """Checks whether a nameless-ID delta for `name` starts a new tool call.

    Returns `True` when `call` already has a function name and either `name`
    differs or `call["arguments"]` is already a complete JSON object.

    Args:
      call: Currently accumulating tool-call dictionary.
      name: Function name on the incoming delta.

    Returns:
      `True` if the delta begins a separate tool call, else `False`.
    """
    if not call["name"]:
      return False
    if name != call["name"]:
      return True
    try:
      return isinstance(json.loads(call["arguments"]), dict)
    except ValueError:
      return False

  def message(self) -> dict[str, Any]:
    """Builds the assistant message dict for the conversation history.

    Preserves provider-specific fields while stripping unsigned thinking blocks
    that Claude would reject.

    Returns:
      The formatted assistant message dictionary.
    """
    message = {**self.extra, "role": "assistant", "content": self.text or None}
    if self.calls:
      message["tool_calls"] = [
          {
              **c["extra"],
              "id": c["id"],
              "type": "function",
              "function": {
                  **c["function_extra"],
                  "name": c["name"],
                  "arguments": c["arguments"],
              },
          }
          for c in self.calls.values()
      ]
    if self.reasoning:
      message["reasoning_content"] = self.reasoning
    return drop_thinking(message, unless=signed)


class OutOfTime(Exception):  # pylint: disable=g-bad-exception-name
  """Raised when retrying a failed model call would exceed the time budget."""


class CutOff(asyncio.TimeoutError):  # pylint: disable=g-bad-exception-name
  """Raised when a streamed reply is cut off by its per-call deadline."""


class StreamBadRequest(openai.OpenAIError):  # pylint: disable=g-bad-exception-name
  """Raised when an SSE stream reports a non-retryable bad request error.

  OpenAI streams report errors via `type` and `code` strings (such as
  `invalid_request_error` or `context_length_exceeded`) instead of an HTTP 400
  status. Treating them as 400-equivalent allows `remedy()` to adjust the
  request rather than retrying it unchanged.
  """


# `type` or `code` values of an in-stream error that mark a bad request
BAD_REQUEST = frozenset({
    "invalid_request_error",
    "context_length_exceeded",
    "invalid_value",
    "invalid_prompt",
})


def stream_error(error: Any) -> openai.OpenAIError:
  """Classifies an in-stream error object as a bad request or a truncated stream.

  Args:
    error: Error object or dict reported inside an SSE stream.

  Returns:
    `StreamBadRequest` if the error type, code, or message indicates an invalid
    request or context overflow; otherwise `StreamCut` so the call is retried.
  """
  def field(name: str) -> Any:
    if isinstance(error, dict):
      return error.get(name)
    return getattr(error, name, None)

  message = str(field("message") or "")
  named = {field("type"), field("code")} & BAD_REQUEST
  if named or CONTEXT_FULL.search(message):
    return StreamBadRequest(message)
  return StreamCut(f"the stream reported an error: {message}")


class StreamCut(openai.OpenAIError):  # pylint: disable=g-bad-exception-name
  """Raised when an SSE stream ends before reporting a finish reason.

  Indicates a dropped connection, proxy timeout, or transient in-stream error.
  The partial response is discarded and the call is retried.
  """


class Agent:
  """Manages the conversation, tool execution, and context compaction loop."""

  def __init__(self, session: taskbridge.Session):
    self.session = session
    self.tools = list(TOOLS)
    self.mcp: dict[str, tuple[MCPServer, dict[str, Any]]] = {}
    self.messages: list[dict[str, Any]] = []
    self.prompt_tokens = 0
    self.input_used = 0  # input tokens sent over the whole task (TOKEN_BUDGET)
    self.calls = 0  # model calls made, notes calls included
    # prompt tokens the endpoint counts beyond the messages' estimate (tool
    # definitions, chat template), from the last call
    self.overhead = 0
    self.notes_failed = False  # a failed notes call is never repeated
    # compact() changed the conversation since the last notes check
    self.compacted = False
    self.notes_shown_at = 0  # self.calls at the last notes check
    self.started = time.time()
    self.call_times: list[float] = []  # time.time() of each counted call
    self.deliverables: list[str] = []  # files the task asks for (paths)
    self.package_noted: set[float] = set()  # PACKAGE_SHARES already checked
    # per deliverable, (modification time, self.calls) when a probe first
    # found it: its first draft as far as the harness knows
    self.drafts: dict[str, tuple[int, int]] = {}
    self.final_checked = False  # the deliverable check runs once
    # the deliverable check's log line and problems, for the reviewer
    self.final_report = ""
    self.reviewed = False  # the reviewer pass runs once
    # (self.calls, what ran, its output) of the agent's last check
    self.last_check: tuple[int, str, str] | None = None
    # self.calls at which the round after the final notes ends (0: none)
    self.fix_until = 0
    self.last_write_call = 0  # self.calls when a watched file was last written
    self.budget_noted: set[float] = set()  # BUDGET_NOTES shares already shown
    # Each call asks for output_limit(): output_ceiling (MAX_OUTPUT_TOKENS,
    # lowered by shrink_output when the endpoint refuses that many), or less
    # when the context window has less room beside the prompt.
    self.output_ceiling = int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))
    self.context_window: int | None = None  # learned from a context-full error
    self.max_output = self.output_ceiling  # the limit the last call asked for
    # max_tokens once an endpoint refuses this one
    self.token_limit = "max_completion_tokens"
    # empty once an endpoint refuses it
    self.effort = {"reasoning_effort": EFFORT}
    # whether calls go to the Responses API rather than Chat Completions
    self.responses = MODEL.lower().startswith(RESPONSES_MODELS)
    self.finish_margin = FINISH_MARGIN_SEC
    # view_image: on with VIEW_IMAGE until an endpoint refuses images
    self.view = VIEW_IMAGE
    if self.view:
      self.tools.append(VIEW_TOOL)
    # (text, image part) of this turn's view_image calls, shown after its
    # tool results
    self.pending_images: list[tuple[str, dict[str, Any]]] = []
    # (self.calls when shown, message, image part) of the images in view
    self.images: list[tuple[int, dict[str, Any], dict[str, Any]]] = []
    self.viewed = 0  # view_image copies made (file names under VIEW_DIR)
    # read_doc: on with READ_DOC
    self.read_docs = READ_DOC
    if self.read_docs:
      self.tools.append(DOC_TOOL)
    # read_doc per source path: "cache" (its text file), "text" (that text, as
    # last read), "converted" (self.calls at the conversion) and "reads"
    # ((first line, last line, self.calls) of each part shown)
    self.docs: dict[str, dict[str, Any]] = {}
    # phase budgets: on with PHASE_BUDGETS and TOKEN_BUDGET; self.phase is an
    # index of PHASES, and phase_ends the share of TOKEN_BUDGET at which each
    # phase ends (the running sum of PHASE_SHARES)
    self.phases = bool(PHASE_SHARES and TOKEN_BUDGET)
    self.phase_ends: list[float] = []
    for share in PHASE_SHARES or ():
      # rounded, so a share such as 0.15 is not missed by a float's last bit
      self.phase_ends.append(
          round((self.phase_ends[-1] if self.phase_ends else 0) + share, 9)
      )
    # the first phase with a share
    self.phase = next(
        (n for n, s in enumerate(PHASE_SHARES or ()) if s > 0), 0
    )
    self.phase_notes = 0  # phase notes given
    self.phase_log: list[str] = []  # the serve.log line of each phase change

  async def run(self) -> str:
    """Runs the agent tool-calling loop until the task is complete.

    Returns:
      The final summary message produced by the agent.
    """
    mcp = await self.connect_mcp()
    left = self.session.time_left()
    # time kept for the final summary: FINISH_MARGIN_SEC, or a quarter of a
    # short task's time
    self.finish_margin = (
        FINISH_MARGIN_SEC
        if left is None
        else min(FINISH_MARGIN_SEC, max(left, 0) / 4)
    )
    self.messages = [
        {
            "role": "system",
            "content": SYSTEM.format(
                workdir=self.session.workdir,
                view=VIEW_SYSTEM if self.view else "",
                doc=DOC_SYSTEM if self.read_docs else "",
                convert=DOC_CONVERT if self.read_docs else CONVERT,
                mcp=mcp,
                minutes=int(left / 60) if left else "unlimited",
                phases=self.phase_plan(),
            ),
        },
        {"role": "user", "content": self.session.instruction},
    ]
    await self.find_deliverables()
    # head: the text of an answer cut off at the output limit
    nudges, head = 0, ""
    while True:
      left = self.session.time_left()
      if left is not None and left < self.finish_margin:
        return await self.finish("Time is almost up.")
      if TOKEN_BUDGET and self.input_used >= TOKEN_BUDGET:
        return await self.finish(
            "The model budget for this task is used up. Your deliverables are graded as they are now."
        )
      if self.fix_until and self.calls >= self.fix_until:
        return await self.finish(
            "The calls for fixing what the final check and review found are"
            " used up."
        )
      try:
        reply = await self.complete(head=head)
      except OutOfTime:
        return await self.finish(
            "Time is almost up, and the model is not answering."
        )
      # what it streamed is the answer if the summary call fails too
      except CutOff:
        return await self.finish("Time is almost up.")
      arguments = [parse_arguments(call) for call in reply.calls.values()]
      if reply.text or reply.calls:
        # A turn with neither (its output went to hidden reasoning, or a content
        # filter stopped it) is not sent back: endpoints refuse an assistant
        # message with null content and no tool calls.
        self.messages.append(reply.message())
      text = visible(head + reply.text)
      if text:
        self.session.final_message = text
      if not reply.calls:
        if visible(reply.text) and reply.finish == "length":
          # cut off at the output limit: ask for the rest, and reset the
          # empty-turn count
          nudges, head = 0, head + reply.text
          self.messages.append({
              "role": "user",
              "content": (
                  f"Your reply was cut off at the {self.max_output}-token"
                  " output limit. Continue where it stopped, and put long"
                  " content in files with write_file rather than in a reply."
              ),
          })
          continue
        if visible(reply.text) or nudges >= 2:
          # The deliverable check (I3) runs first, the reviewer (I5) after it
          # and sees its findings; their notes go back in one message, once,
          # so the two never add more than one round. Both are spent here:
          # the next answer without a tool call ends the run.
          notes = [await self.deliverable_check(), await self.review()]
          note = "\n\n".join(n for n in notes if n)
          if note:
            nudges = 0
            self.messages.append({"role": "user", "content": note})
            if REVIEW_PASS:
              self.fix_until = self.calls + REVIEW_FIX_CALLS
            continue
          return text or self.session.final_message
        nudges += 1  # only consecutive empty turns end the run
        self.messages.append({
            "role": "user",
            "content": (
                "Continue the task; when it is done, answer with "
                "your summary of the deliverables."
            ),
        })
        continue
      nudges, head = 0, ""
      for call, args in zip(reply.calls.values(), arguments):
        result = (
            await self.run_tool(call["name"], args)
            if isinstance(args, dict)
            else args
        )
        if (
            call["name"] in ("write_file", "edit_file")
            and isinstance(args, dict)
            and not result.startswith("error")
            and self.watched(self.path(str(args.get("path", ""))))
        ):
          self.last_write_call = self.calls
        if REVIEW_PASS and isinstance(args, dict):
          self.note_check(call["name"], args, result)
        if self.phases and isinstance(args, dict):
          self.move_phase(
              phase_of(
                  call["name"], args, self.phase, self.deliverables,
                  self.session.workdir,
              ),
              "activity",
          )
        if reply.finish == "length" and isinstance(args, str):
          result += (
              f" Your reply hit the {self.max_output}-token output limit; write"
              " large files in parts."
          )
        self.messages.append(
            {"role": "tool", "tool_call_id": call["id"], "content": result}
        )
      left = self.session.time_left()
      if left is not None:
        self.messages[-1]["content"] += f"\n[{int(left // 60)} minutes left]"
      # an H4, H5 or H6 note this turn holds back the phase note to a later
      # turn, so at most one of them and a phase note never stack
      noted = False
      if TOKEN_BUDGET:
        for share, note in BUDGET_NOTES:
          if self.input_used >= share * TOKEN_BUDGET and share not in self.budget_noted:
            self.budget_noted.add(share)
            self.messages[-1]["content"] += "\n" + note
            noted = True
      share = self.used_share()
      due = {s for s in PACKAGE_SHARES if share >= s} - self.package_noted
      if due:
        self.package_noted |= due
        note = await self.package_check(max(due))
        if note:
          self.messages[-1]["content"] += "\n" + note
          noted = True
      if self.calls - self.last_write_call >= NO_PROGRESS_CALLS:
        note = await self.progress_check()
        if note:
          self.messages[-1]["content"] += "\n" + note
          noted = True
      if self.phases and not noted:
        note = await self.phase_check()
        if note:
          self.messages[-1]["content"] += "\n" + note
      if self.prompt_tokens > self.compact_at():
        await self.compact()
      if (
          self.compacted
          or self.calls - self.notes_shown_at >= NOTES_EVERY_CALLS
      ):
        self.compacted, self.notes_shown_at = False, self.calls
        self.messages[-1]["content"] += "\n" + await self.notes_check()
      # last, so the notes above go to a tool result's text
      self.show_images()

  async def finish(self, why: str) -> str:
    """Prompts the model for a final summary without tools when time is up.

    Args:
      why: Reason string prepended to the wrap-up prompt.

    Returns:
      The final summary text, falling back to `self.session.final_message`.
    """
    self.messages.append({
        "role": "user",
        "content": (
            f"{why} Stop working now and answer with your final "
            "summary: what you delivered, where, and the key results."
        ),
    })
    left = self.session.time_left()
    # the summary call gets taskbridge.time_share(left, 30) seconds, and at
    # least 5
    reserve = (
        0 if left is None else left - max(5, taskbridge.time_share(left, 30))
    )
    try:
      text = visible(
          (
              await self.complete(tool_choice="none", reserve=reserve, head="")
          ).text
      )
    except (CutOff, openai.OpenAIError, OutOfTime):
      text = ""
    return text or self.session.final_message

  async def connect_mcp(self) -> str:
    """Connects to the task's MCP servers and registers their tools.

    Exposes a small set of MCP tools directly as OpenAI functions; for larger
    tool sets, lists their names in the system prompt and exposes `mcp_find`
    and `mcp_call`.

    Returns:
      The system-prompt section describing the available MCP tools.
    """
    for spec in self.session.mcp_servers:
      server = MCPServer(self.session, spec)
      try:
        await server.start()
      except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
        await self.session.log(f"MCP server {server.name} unavailable: {exc}")
        continue
      for t in server.tools:
        name = re.sub(r"[^A-Za-z0-9_-]", "_", f"{server.name}__{t['name']}")
        self.mcp[unique_name(name, self.mcp)] = (server, t)
      await self.session.log(
          f"MCP server {server.name}: {len(server.tools)} tools"
      )
    if not self.mcp:
      return ""
    functions = [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": (t.get("description") or t["name"])[:1024],
                "parameters": (
                    {
                        k: v
                        for k, v in (t.get("inputSchema") or {}).items()
                        if k != "$schema"
                    }
                    or {"type": "object", "properties": {}}
                ),
            },
        }
        for name, (_, t) in self.mcp.items()
    ]
    if (
        len(json.dumps(functions)) <= DIRECT_MCP_CHARS
        and len(self.tools) + len(functions) <= MAX_TOOLS
    ):
      self.tools += functions
      return MCP_DIRECT
    self.tools += MCP_TOOLS
    servers: dict[str, list[str]] = {}
    for name, (server, _) in self.mcp.items():
      servers.setdefault(server.name, []).append(name)
    return MCP_CATALOG.format(
        catalog="\n".join(
            f"{s}: {', '.join(names)}" for s, names in servers.items()
        )
    )

  def find_mcp(self, query: str) -> str:
    """Finds MCP tools matching `query` and formats their schemas.

    Returns as many matching tool schemas as fit within `TOOL_RESULT_CHARS`
    (always at least one, without truncating any individual schema).

    Args:
      query: Tool name or search keywords.

    Returns:
      Formatted descriptions and JSON parameter schemas of matching tools.
    """
    words = [w for w in re.split(r"[^a-z0-9]+", query.lower()) if w]

    def score(item):
      name, (_, t) = item
      text = f"{name} {t.get('description') or ''}".lower()
      return (
          (query == name) * 100
          + sum(w in name.lower() for w in words) * 3
          + sum(w in text for w in words)
      )

    best = [
        item
        for item in sorted(self.mcp.items(), key=score, reverse=True)[:8]
        if score(item) > 0
    ]
    if not best:
      return (
          f"no tool matches {query!r}; the names are listed in the system"
          " prompt"
      )
    found = [
        f"{name}: {(t.get('description') or '')[:400]}\nparameters:"
        f" {json.dumps(t.get('inputSchema') or {})}"
        for name, (_, t) in best
    ]
    while len(found) > 1 and len("\n\n".join(found)) > TOOL_RESULT_CHARS:
      found.pop()
    return "\n\n".join(found)

  async def complete(
      self,
      tool_choice: str = "auto",
      reserve: float | None = None,
      head: str | None = None,
  ) -> Reply:
    """Streams one model completion with retries and context-limit recovery.

    Stops streaming `reserve` seconds before the task deadline. Automatically
    adapts token limit parameters, shrinks output ceilings, or compacts the
    conversation when the endpoint reports a context-length error.

    Args:
      tool_choice: OpenAI `tool_choice` value (`"auto"` or `"none"`).
      reserve: Seconds before the task deadline at which to cut off the call.
      head: Prefix text from a prior length-truncated reply, if continuing.

    Returns:
      The completed `Reply` object.

    Raises:
      OutOfTime: If a transient error occurs and there is not enough time left
        to wait and retry.
      CutOff: If the response is still streaming when `reserve` is reached.
      openai.APIError: If a non-retryable API error occurs or retries are
        exhausted.
      StreamCut: If every stream, retries included, ends without a finish
        reason.
    """
    reserve = self.finish_margin if reserve is None else reserve
    waits = iter(RETRY_WAITS)
    while True:
      try:
        reply = await self.stream(self.messages, tool_choice, reserve, head)
        if reply.finish is None:
          raise StreamCut("the stream ended without a finish reason")
        await self.record(reply)
        return reply
      except openai.APIStatusError as exc:
        if exc.status_code == 400 and await self.remedy(str(exc)):
          continue
        if not (exc.status_code in (408, 409, 429) or exc.status_code >= 500):
          if exc.status_code in (401, 403):
            await self.refused(exc)
          raise
        failure = exc
      except StreamBadRequest as exc:
        if await self.remedy(str(exc)):
          continue
        raise
      # a connection error, a timeout, or a stream that errored or ended early
      except (openai.APIError, StreamCut) as exc:
        failure = exc
      wait = next(waits, None)
      if wait is None:
        raise failure
      left = self.session.time_left()
      if left is not None and left - wait < reserve:
        await self.session.log(
            f"model call failed ({str(failure)[:300]}); no time left to wait"
            f" {wait}s"
        )
        raise OutOfTime(str(failure)[:300]) from failure
      await self.session.log(
          f"model call failed ({str(failure)[:300]}); again in {wait}s"
      )
      await asyncio.sleep(wait)

  async def refused(self, exc: openai.APIStatusError) -> None:
    """Says plainly that the model endpoint refused a call (401 or 403).

    A refused call ends the task in seconds and used to read as a harness
    error; the reason (a proxy key, a spend cap, a quota) sat in the agent log.
    The `MODEL-REFUSED` line goes to stderr and to the task log, where
    scripts/runguard.py finds it after a run.

    Args:
      exc: The 401 or 403 error from the endpoint.
    """
    line = (
        f"MODEL-REFUSED HTTP {exc.status_code} after {self.calls} call(s):"
        f" {str(exc)[:300]} (the model endpoint or proxy said no: check its"
        " key, spend cap and quota; this is not a harness bug)"
    )
    print(line, file=sys.stderr, flush=True)
    await self.session.log(line)

  async def remedy(self, error: str) -> bool:
    """Adjusts request parameters for the next call after a bad request.

    Args:
      error: The error message returned by a 400 response or stream failure.

    Returns:
      True if the request parameters were adjusted and the call can be retried.
    """
    if CONTEXT_FULL.search(error):
      # The conversation does not fit. Try in this order:
      # 1. fewer output tokens, when the error shows that alone makes room
      #    (restored as the prompt shrinks);
      # 2. compact() what the model has already read;
      # 3. fewer output tokens anyway, when the error did not give the
      #    prompt's size;
      # 4. cut_unread(), the tool results the model has not read yet.
      sent, measured = self.max_output, self.learn_context(error)
      if (
          measured
          and self.room() >= MIN_OUTPUT
          and self.output_limit() < sent
      ):
        return True
      return bool(
          await self.compact(force=True)
          or (not measured and self.output_limit() < sent)
          or self.cut_unread()
      )
    return (
        self.drop_images(error)
        or self.use_responses(error)
        or self.use_max_tokens(error)
        or self.drop_effort(error)
        or self.shrink_output(error)
    )

  def drop_images(self, error: str) -> bool:
    """Removes every image and turns view_image off if `error` refuses images.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if images were sent, `error` names them, and they are now gone.
    """
    if not IMAGE_REFUSED.search(error):
      return False
    text = (
        "[image not shown: the model endpoint does not take images, so"
        " view_image is off]"
    )
    changed = False
    for m in self.messages:
      changed = strip_images(m, text=text) or changed
    if not changed:
      return False
    self.images, self.pending_images, self.view = [], [], False
    self.tools = [
        t for t in self.tools if t["function"]["name"] != "view_image"
    ]
    print(
        f"view_image: off, the endpoint refuses images ({error[:200]})",
        file=sys.stderr,
        flush=True,
    )
    return True

  def use_responses(self, error: str) -> bool:
    """Switches to the Responses API if a Chat Completions 400 points there.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if calls now go to the Responses API.
    """
    if self.responses or not RESPONSES_ONLY.search(error):
      return False
    self.responses = True
    return True

  def use_max_tokens(self, error: str) -> bool:
    """Switches to `max_tokens` if `error` rejects `max_completion_tokens`.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if the token limit parameter was switched to `max_tokens`.
    """
    if (
        self.token_limit != "max_completion_tokens"
        or "max_completion_tokens" not in error
        or not UNSUPPORTED.search(error)
    ):
      return False
    self.token_limit = "max_tokens"
    return True

  def drop_effort(self, error: str) -> bool:
    """Stops sending `reasoning_effort` once an endpoint refuses it.

    A model without reasoning, or a server that does not know the parameter,
    answers `400` naming it (`reasoning.effort` on the Responses API).

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if `reasoning_effort` was being sent and is now dropped.
    """
    if not self.effort or not re.search(r"reasoning[._]effort", error):
      return False
    self.effort = {}
    return True

  def shrink_output(self, error: str) -> bool:
    """Lowers `output_ceiling` when `error` indicates a smaller output limit.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if `output_ceiling` was reduced, else `False`.
    """
    if UNSUPPORTED.search(error):
      return False
    limit = re.search(r"(\d+)\s*\(exclusive\)", error)
    stated = re.search(
        r"at most (\d+)|(\d+), which is the maximum|maximum (?:allowed"
        r" )?(?:number of )?(?:output|"
        r"completion) tokens (?:is |of )?(\d+)",
        error,
        re.I,
    )
    if limit:
      new = int(limit.group(1)) - 1
    elif stated:
      new = int(next(g for g in stated.groups() if g))
    elif re.search(
        r"max_?(completion_)?tokens|maxOutputTokens|output tokens", error, re.I
    ):
      new = self.max_output // 2
    else:
      return False
    if new >= self.max_output or new < MIN_OUTPUT:
      return False
    self.output_ceiling = new
    return True

  def learn_context(self, error: str) -> bool:
    """Extracts context window and prompt token counts from `error`.

    Args:
      error: Error message string from a context-length `APIStatusError`.

    Returns:
      `True` if both `context_window` and `prompt_tokens` are now known.
    """
    window, prompt = WINDOW_RE.search(error), PROMPT_RE.search(error)
    if window:
      self.context_window = int(next(g for g in window.groups() if g))
    if prompt:
      self.prompt_tokens = int(next(g for g in prompt.groups() if g))
    return bool(prompt and self.context_window)

  def room(self) -> int | None:
    """Returns remaining output token capacity in the known context window.

    Returns:
      Available tokens beside the prompt, or `None` if the window size is
      unknown.
    """
    return (
        self.context_window - self.prompt_tokens - CONTEXT_MARGIN
        if self.context_window
        else None
    )

  def output_limit(self) -> int:
    """Computes the max output tokens to request on the next completion call.

    Returns:
      `output_ceiling`, clamped down to `room()` when known (never below
      `MIN_OUTPUT`).
    """
    room = self.room()
    return (
        self.output_ceiling
        if room is None
        else max(MIN_OUTPUT, min(self.output_ceiling, room))
    )

  def compact_at(self) -> int:
    """Returns the prompt token threshold at which to trigger compaction.

    Returns:
      `COMPACT_AT_TOKENS`, or a lower threshold when the known context window
      requires more room for output.
    """
    if not self.context_window:
      return COMPACT_AT_TOKENS
    room = min(self.output_ceiling, self.context_window // 2)
    return max(
        self.context_window // 4,
        min(COMPACT_AT_TOKENS, self.context_window - room - CONTEXT_MARGIN),
    )

  def compact_target(self) -> int:
    """Returns the prompt size, in tokens, that compaction cuts down to.

    Returns:
      `COMPACT_TARGET_TOKENS`, or 2/3 of `compact_at()` when that is lower.
    """
    return min(COMPACT_TARGET_TOKENS, self.compact_at() * 2 // 3)

  def estimate_prompt_tokens(
      self, messages: list[dict[str, Any]] | None = None
  ) -> int:
    """Estimates prompt token count at four JSON characters per token.

    Skips `output_items`, which repeat a Responses API turn's text and calls
    plus encrypted reasoning whose length does not track its token count, and
    counts an image at its `image_tokens` estimate (`message_chars`).

    Args:
      messages: The messages to measure (default `self.messages`).

    Returns:
      Estimated number of tokens in `messages`.
    """
    return (
        sum(
            message_chars(m)
            for m in (self.messages if messages is None else messages)
        )
        // 4
    )

  async def stream(
      self,
      messages: list[dict[str, Any]],
      tool_choice: str,
      reserve: float,
      head: str | None = None,
      tools: list[dict[str, Any]] | None = None,
      output: int | None = None,
  ) -> Reply:
    """Streams a single chat completion call up to `reserve` seconds before end.

    If `head` is provided and the stream is cut off or cancelled, updates
    `self.session.final_message` with `visible(head + reply.text)`.

    Args:
      messages: Conversation message list to send.
      tool_choice: OpenAI `tool_choice` setting (`"auto"` or `"none"`).
      reserve: Seconds to hold back before the session deadline.
      head: Prefix text from an earlier truncated response, or `None`.
      tools: The tools to offer (default `self.tools`); an empty list sends
        neither tools nor `tool_choice`.
      output: A lower output token limit for this call (the reviewer's); it
        leaves `max_output` as it was.

    Returns:
      The accumulated `Reply` instance.

    Raises:
      CutOff: If the stream times out at `left - reserve`.
      asyncio.CancelledError: If the task is cancelled during streaming.
    """
    left = self.session.time_left()
    if output is None:
      self.max_output = limit = self.output_limit()
    else:
      limit = min(output, self.output_limit())
    tools = self.tools if tools is None else tools
    offered = {"tools": tools, "tool_choice": tool_choice} if tools else {}
    reply = Reply()

    async def read():
      if self.responses:
        await self.respond(reply, messages, tool_choice, tools, limit)
        return
      stream = await client.chat.completions.create(
          model=MODEL,
          messages=marked(messages),
          stream=True,
          stream_options={"include_usage": True},
          **offered,
          **self.effort,
          **{self.token_limit: limit},
      )
      async for chunk in stream:
        reply.usage = chunk.usage or reply.usage
        if not chunk.choices:
          continue
        delta = chunk.choices[0].delta
        reply.finish = chunk.choices[0].finish_reason or reply.finish
        reply.text += delta.content or ""
        reply.reasoning += (
            getattr(delta, "reasoning_content", None)
            or getattr(delta, "reasoning", None)
            or ""
        )
        reply.extra = merged(reply.extra, extra_fields(delta, DELTA_FIELDS))
        for part in delta.tool_calls or []:
          reply.add_call(part)

    try:
      await asyncio.wait_for(read(), None if left is None else left - reserve)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None:
        self.session.final_message = (
            visible(head + reply.text) or self.session.final_message
        )
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOff() from None
    except openai.APIError as exc:
      # the SDK raises an error sent inside a chat stream as an APIError
      said = {
          "message": getattr(exc, "message", None) or str(exc),
          "type": getattr(exc, "type", None),
          "code": getattr(exc, "code", None),
      }
      if isinstance(exc, openai.APIStatusError) or isinstance(
          stream_error(said), StreamCut
      ):
        raise
      raise StreamBadRequest(said["message"]) from exc
    for n, call in reply.calls.items():
      call["id"] = call["id"] or f"call_{n}_{len(self.messages)}"
      # some open models leak chat-template tokens into it
      call["name"] = call["name"].split("<|")[0].strip()
    return reply

  async def respond(
      self,
      reply: Reply,
      messages: list[dict[str, Any]],
      tool_choice: str,
      tools: list[dict[str, Any]] | None = None,
      limit: int | None = None,
  ) -> None:
    """Streams a single Responses API call into `reply`.

    Keeps the conversation in Chat Completions format and converts it on each
    call via `response_input`. Because `store=False`, each response's output
    items (including encrypted reasoning) are saved and echoed back on
    subsequent turns. If the stream ends before `response.completed` or
    `response.incomplete`, `reply.finish` remains `None` so the call is retried.

    Args:
      reply: The `Reply` to populate as events arrive.
      messages: Conversation message list to send.
      tool_choice: `"auto"` or `"none"`.
      tools: The tools to offer (default `self.tools`); an empty list sends
        neither tools nor `tool_choice`.
      limit: The output token limit (default `max_output`).

    Raises:
      StreamCut: If the stream reports a transient error.
      StreamBadRequest: If the stream reports a non-retryable bad request.
    """
    effort = self.effort.get("reasoning_effort")
    tools = self.tools if tools is None else tools
    stream = await client.responses.create(
        model=MODEL,
        input=response_input(messages),
        **(
            {
                "tools": [
                    {"type": "function", **t["function"], "strict": False}
                    for t in tools
                ],
                "tool_choice": tool_choice,
            }
            if tools
            else {}
        ),
        stream=True,
        store=False,
        include=["reasoning.encrypted_content"],
        max_output_tokens=self.max_output if limit is None else limit,
        **({"reasoning": {"effort": effort}} if effort else {}),
    )
    async for event in stream:
      kind = getattr(event, "type", "")
      if kind == "response.output_text.delta":
        reply.text += event.delta or ""
      elif kind in ("error", "response.failed"):
        raise stream_error(
            getattr(getattr(event, "response", None), "error", None) or event
        )
      elif kind in ("response.completed", "response.incomplete"):
        done = event.response
        items = [i.model_dump(exclude_none=True) for i in done.output or []]
        reply.extra = {"output_items": items}
        reply.text = "".join(
            part.get("text", "")
            for item in items
            if item.get("type") == "message"
            for part in item.get("content") or []
            if part.get("type") == "output_text"
        )
        for item in items:
          if item.get("type") == "function_call":
            reply.calls[len(reply.calls)] = {
                "id": item.get("call_id") or "",
                "name": item.get("name") or "",
                "arguments": item.get("arguments") or "",
                "extra": {},
                "function_extra": {},
            }
        reply.usage = chat_usage(done.usage)
        reason = getattr(done.incomplete_details, "reason", None)
        if kind == "response.completed":
          reply.finish = "tool_calls" if reply.calls else "stop"
        else:
          reply.finish = reason if reason == "content_filter" else "length"

  async def record(self, reply: Reply) -> None:
    """Updates `prompt_tokens` from `reply` and counts it toward the budget.

    Args:
      reply: Completed `Reply` from `stream()`.
    """
    sent = self.estimate_prompt_tokens()
    self.prompt_tokens = await self.count(reply, self.messages)
    if reply.usage is not None:
      self.overhead = max(0, self.prompt_tokens - sent)

  async def count(
      self, reply: Reply, sent: list[dict[str, Any]], kind: str = "call"
  ) -> int:
    """Counts one model call toward `TOKEN_BUDGET`, logs it and reports it.

    Every call counts, the compaction notes call included, so the budget is a
    hard cap. The `serve.log` line (stderr) gives input, cached and output
    tokens. An endpoint that reports no usage is counted at the estimate of
    the messages sent.

    Args:
      reply: Completed `Reply` from `stream()`.
      sent: The messages the call sent.
      kind: `call` for an agent turn, `notes` for a compaction notes call.

    Returns:
      The call's input tokens.
    """
    usage, how = reply.usage, ""
    if usage is None:
      prompt, cached, out = self.estimate_prompt_tokens(sent), 0, 0
      how = ", estimated: no usage reported"
    else:
      prompt, out = usage.prompt_tokens or 0, usage.completion_tokens or 0
      cached = (
          getattr(
              getattr(usage, "prompt_tokens_details", None), "cached_tokens", 0
          )
          or 0
      )
    self.calls += 1
    self.call_times.append(time.time())
    self.input_used += prompt
    budget = f" of {TOKEN_BUDGET}" if TOKEN_BUDGET else ""
    print(
        f"model call: {prompt} in / {cached} cached / {out} out tokens"
        f" ({kind} {self.calls}, used {self.input_used}{budget}{how})",
        file=sys.stderr,
        flush=True,
    )
    await self.report(reply)
    return prompt

  async def report(self, reply: Reply) -> None:
    """Reports token usage from `reply` to the evaluator session if present.

    Args:
      reply: Completed `Reply` whose `usage` should be reported.
    """
    usage = reply.usage
    if usage is None:
      return
    cached = (
        getattr(
            getattr(usage, "prompt_tokens_details", None), "cached_tokens", 0
        )
        or 0
    )
    await self.session.usage(
        MODEL, usage.prompt_tokens or 0, usage.completion_tokens or 0, cached
    )

  async def run_tool(self, name: str, args: dict[str, Any]) -> str:
    """Dispatches a tool call by `name` and returns its clipped text output.

    Args:
      name: Tool function name (`bash`, `read_file`, `write_file`, `edit_file`,
        `view_image`, `read_doc`, `mcp_find`, `mcp_call`, or a direct MCP tool
        name).
      args: Parsed tool arguments dictionary.

    Returns:
      The tool output or error string.
    """
    await self.session.log(f"{name} {json.dumps(args)[:400]}")
    # Mirror each step to stderr so `docker logs` of the serve container
    # shows live progress (the evaluator log above is only saved at the end).
    print(f"step {name} {json.dumps(args)[:200]}", file=sys.stderr, flush=True)
    try:
      if name == "mcp_call":
        name, args = str(args.get("tool", "")), args.get("arguments") or {}
        args = json.loads(args) if isinstance(args, str) else args
        if name not in self.mcp:
          return f"error: no tool named {name!r}; use mcp_find"
      if name in self.mcp:
        server, t = self.mcp[name]
        return clip(await server.call(t["name"], args))
      if name == "mcp_find":
        return self.find_mcp(str(args.get("query", "")))
      handler = {
          "bash": self.bash,
          "read_file": self.read_file,
          "write_file": self.write_file,
          "edit_file": self.edit_file,
          **({"view_image": self.view_image} if self.view else {}),
          **({"read_doc": self.read_doc} if self.read_docs else {}),
      }.get(name)
      return (
          clip(await handler(**args))
          if handler
          else f"error: there is no tool named {name}"
      )
    except taskbridge.TaskError as exc:
      return f"error: {exc}"
    except (
        AttributeError,
        KeyError,
        TypeError,
        ValueError,
        RuntimeError,
    ) as exc:
      return f"error: {type(exc).__name__}: {exc}"

  def path(self, path: str) -> str:
    """Resolves `path` relative to `self.session.workdir` if not absolute.

    Args:
      path: Absolute or workdir-relative file path.

    Returns:
      The resolved container path string.
    """
    return (
        path
        if path.startswith("/")
        else posixpath.join(self.session.workdir, path)
    )

  async def bash(self, command: str, timeout_sec: int = 120) -> str:
    """Executes `command` with bash in the task container.

    Args:
      command: Shell command string to run.
      timeout_sec: Timeout in seconds, cut to end before the time kept for the
        final summary.

    Returns:
      Formatted exit code and command output string.
    """
    cap = int(self.session.limits.get("exec_timeout_sec") or 600)
    left = self.session.time_left()
    if left is not None:
      cap = min(cap, max(1, int(left - self.finish_margin)))
    result = await self.session.exec(
        command, taskbridge.positive_int(timeout_sec, 120, cap)
    )
    note = " (timed out)" if result.get("timed_out") else ""
    return (
        "exit code"
        f" {result['exit_code']}{note}\n{result['output'] or '(no output)'}"
    )

  async def read_file(self, path: str) -> str:
    """Reads a UTF-8 text file from `path` in the task container.

    Args:
      path: File path inside the task container.

    Returns:
      Decoded file contents, or a notice if the file is binary or empty.
    """
    data = await self.session.read_file(self.path(path))
    if self.view and image_size(data):
      return (
          f"{path} is an image ({len(data)} bytes); look at it with view_image"
      )
    if b"\0" in data[:8192]:
      return (
          f"{path} is a binary file ({len(data)} bytes); inspect it with bash"
          " (python3, unzip -l, ...)"
      )
    return data.decode("utf-8", "replace") or "(empty file)"

  async def write_file(
      self, path: str, content: str, append: bool = False
  ) -> str:
    """Writes or appends `content` to `path` in the task container.

    Args:
      path: Destination file path inside the task container.
      content: Text content to write.
      append: Whether to append to the file instead of overwriting.

    Returns:
      Confirmation string with the resulting file size in bytes.
    """
    size = await self.session.write_file(
        self.path(path), content, append=bool(append)
    )
    return f"{path} now holds {size} bytes"

  async def edit_file(
      self, path: str, old_text: str, new_text: str, replace_all: bool = False
  ) -> str:
    """Replaces `old_text` with `new_text` in `path` inside the task container.

    Args:
      path: Target file path inside the task container.
      old_text: Substring to search for.
      new_text: Replacement string.
      replace_all: Whether to replace all occurrences instead of requiring one.

    Returns:
      Confirmation string or an error message if `old_text` is missing or
      ambiguous.
    """
    text = (await self.session.read_file(self.path(path))).decode("utf-8")
    count = text.count(old_text) if old_text else 0
    if count == 0:
      return f"error: old_text was not found in {path}"
    if count > 1 and not replace_all:
      return (
          f"error: old_text occurs {count} times in {path}; add context to make"
          " it unique, or set replace_all"
      )
    await self.session.write_file(
        self.path(path),
        text.replace(old_text, new_text, -1 if replace_all else 1),
    )
    return f"replaced {count if replace_all else 1} occurrence(s) in {path}"

  async def view_image(self, path: str) -> str:
    """Queues an image file to be shown to the model after the tool results.

    A PNG or JPEG within `VIEW_IMAGE_MAX_SIDE` pixels and `VIEW_IMAGE_BYTES`
    goes as it is. A larger one, or another format, is downscaled to a PNG in
    the task container (`shrink`). If that fails, a PNG or JPEG within the
    byte cap goes as it is, with a note.

    Args:
      path: The image file in the task container.

    Returns:
      What is shown, or an error message.
    """
    if len(self.pending_images) >= IMAGE_KEEP:
      return (
          f"error: at most {IMAGE_KEEP} images per turn; view the others after"
          " this turn"
      )
    src = self.path(path)
    data, why = None, ""
    try:
      data = await self.session.read_file(src)
    except taskbridge.TaskError as exc:
      why = str(exc)
    found = image_size(data) if data is not None else None
    note = ""
    if not (
        found
        and max(found[1:]) <= VIEW_IMAGE_MAX_SIDE
        and len(data) <= VIEW_IMAGE_BYTES
    ):
      shrunk = await self.shrink(src)
      if shrunk:
        data, found = shrunk
        note = ", downscaled"
      elif data is None:
        return f"error: {why}"
      elif not found:
        return (
            f"error: {path} is not a PNG or JPEG file, and it could not be"
            " converted here (python3 with Pillow or ImageMagick is needed);"
            " write a PNG of it with code, then view that"
        )
      elif len(data) > VIEW_IMAGE_BYTES:
        return (
            f"error: {path} is {found[1]}x{found[2]} px and {len(data)} bytes,"
            f" over the {VIEW_IMAGE_BYTES}-byte limit, and it could not be"
            " downscaled here (python3 with Pillow or ImageMagick is needed);"
            " write a smaller PNG, or a crop, with code and view that"
        )
      else:
        note = ", not downscaled: no Pillow or ImageMagick in the container"
    mime, width, height = found
    url = f"data:{mime};base64,{base64.b64encode(data).decode()}"
    self.pending_images.append((
        f"[view_image {path}: {width}x{height} px{note}]",
        {"type": "image_url", "image_url": {"url": url}},
    ))
    print(
        f"view_image: {path} {width}x{height} px, {len(data)} bytes, about"
        f" {image_tokens(width, height)} tokens{note}",
        file=sys.stderr,
        flush=True,
    )
    return (
        f"{path} ({width}x{height} px{note}) is shown to you as an image after"
        f" the tool results, for the next {IMAGE_KEEP_CALLS} model calls."
    )

  async def shrink(self, src: str) -> tuple[bytes, tuple[str, int, int]] | None:
    """Downscales `src` to a PNG (or JPEG) in the task container and reads it.

    Uses python3 with Pillow (`SHRINK_SCRIPT`), else ImageMagick, and writes
    the copy under `VIEW_DIR`.

    Args:
      src: The image file in the task container.

    Returns:
      `(bytes, image_size(bytes))` of a copy within `VIEW_IMAGE_MAX_SIDE` and
      `VIEW_IMAGE_BYTES`, or None if that failed.
    """
    self.viewed += 1
    q, side = shlex.quote, VIEW_IMAGE_MAX_SIDE
    dst = f"{VIEW_DIR}/{self.viewed}.img"
    magick = (
        f"{q(src + '[0]')} -background white -alpha remove -alpha off -resize"
        f" {q(f'{side}x{side}>')} png:{q(dst)}"
    )
    command = (
        f"mkdir -p {q(VIEW_DIR)} && {{ python3 -c {q(SHRINK_SCRIPT)} {q(src)}"
        f" {q(dst)} {side} {VIEW_IMAGE_BYTES} || magick {magick} || convert"
        f" {magick}; }}"
    )
    try:
      result = await self.session.exec(command, 60)
      if result.get("exit_code") != 0:
        raise RuntimeError(str(result.get("output") or "")[-300:])
      data = await self.session.read_file(dst)
    except (taskbridge.TaskError, OSError, RuntimeError, ValueError) as exc:
      await self.session.log(f"view_image: downscaling {src} failed: {exc}")
      return None
    found = image_size(data)
    if (
        not found
        or max(found[1:]) > VIEW_IMAGE_MAX_SIDE
        or len(data) > VIEW_IMAGE_BYTES
    ):
      await self.session.log(f"view_image: the copy of {src} is unusable")
      return None
    return data, found

  async def read_doc(
      self, path: str, pages: Any = None, lines: Any = None
  ) -> str:
    """Returns part of a document's text, converting the document only once.

    The first call converts the file in the task container (`DOC_SCRIPT`) to
    a text file under `WORK/DOCS_DIR`; later calls use that text while it is
    newer than the file. A part is a range of pages (PDF pages or spreadsheet
    sheets, marked by `PAGE_MARK` lines) and of lines, cut to
    `READ_DOC_CHARS` characters at a line end. A repeat call says that the
    text came from the cache, and when the same lines were shown before.

    Args:
      path: The document in the task container.
      pages: Pages or sheets to show (`"3"`, `"2-5"`, `"4-"`).
      lines: Lines of the cached text to show, in the same form.

    Returns:
      A header line, the text and, when the part was cut, where it goes on;
      or an error message.
    """
    src = posixpath.normpath(self.path(str(path)))
    docs = f"{WORK}/{DOCS_DIR}"
    digest = hashlib.sha1(src.encode()).hexdigest()[:8]
    cache = f"{docs}/{posixpath.basename(src)}.{digest}.txt"
    q = shlex.quote
    command = (
        f"[ -f {q(src)} ] || exit 4\n"
        f"if [ -s {q(cache)} ] && [ {q(cache)} -nt {q(src)} ]; then echo"
        f" cached; else mkdir -p {q(docs)} && python3 -c {q(DOC_SCRIPT)}"
        f" {q(src)} {q(cache)} {READ_DOC_BYTES} 2>&1; fi"
    )
    timeout = 300
    left = self.session.time_left()
    if left is not None:
      timeout = min(timeout, max(1, int(left - self.finish_margin)))
    result = await self.session.exec(command, timeout)
    output = str(result.get("output") or "").strip()
    if result.get("exit_code") == 4:
      return f"error: {path} does not exist or is not a file"
    if result.get("exit_code") != 0:
      why = " (timed out)" if result.get("timed_out") else ""
      return f"error: {path} could not be converted{why}: {output[-500:]}"
    fresh = output != "cached"
    doc = self.docs.get(src)
    if fresh or doc is None:
      text = (await self.session.read_file(cache)).decode("utf-8", "replace")
      doc = self.docs[src] = {
          "cache": cache,
          "text": text,
          "converted": self.calls if fresh else None,
          "reads": [],
      }
      if fresh:
        line = f"read_doc: {path} -> {cache} ({output.splitlines()[-1:]})"
        print(line, file=sys.stderr, flush=True)
        await self.session.log(line)
    all_lines = doc["text"].split("\n")
    total = len(all_lines)
    marks = [
        (n, found)
        for n, text in enumerate(all_lines, 1)
        for found in [PAGE_MARK.match(text)]
        if found
    ]
    first, last = 1, total
    if pages not in (None, ""):
      if not marks:
        return f"error: {path} has no pages or sheets; ask for lines instead"
      got = span(pages, len(marks))
      if isinstance(got, str):
        return f"error: pages {got}"
      first = marks[got[0] - 1][0]
      last = marks[got[1]][0] - 1 if got[1] < len(marks) else total
    if lines not in (None, ""):
      got = span(lines, total)
      if isinstance(got, str):
        return f"error: lines {got}"
      first, last = max(first, got[0]), min(last, got[1])
      if first > last:
        return f"error: lines {lines} are outside pages {pages}"
    shown, size, end = [], 0, first
    for n in range(first, last + 1):
      text = all_lines[n - 1]
      if shown and size + len(text) + 1 > READ_DOC_CHARS:
        break
      shown.append(text)
      size, end = size + len(text) + 1, n
    body = clip("\n".join(shown), READ_DOC_CHARS)
    # what the document holds, and the pages shown
    part = f"lines {first}-{end} of {total}"
    if marks:
      sheets = [m.group(3) for _, m in marks if m.group(3) is not None]
      about = (
          f"{len(marks)} sheets: "
          + ", ".join(f"{n} {name}" for n, name in enumerate(sheets, 1))
          if sheets
          else f"{len(marks)} pages"
      )
      about = clip(about, 600)
      starts = [n for n, _ in marks]
      part += (
          f", {'sheets' if sheets else 'pages'}"
          f" {max(1, bisect.bisect_right(starts, first))}"
          f"-{max(1, bisect.bisect_right(starts, end))}"
      )
    else:
      about = "text"
    notes = []
    if marks and not marks[0][1].group(3):
      blank = []
      for i, (n, _) in enumerate(marks):
        stop = marks[i + 1][0] - 1 if i + 1 < len(marks) else total
        if first <= n and stop <= end and not "".join(all_lines[n:stop]).strip():
          blank.append(str(i + 1))
      if blank:
        notes.append(
            f"no text on page {', '.join(blank)} (a scan or a drawing?): render"
            " it to PNG with code (pdftoppm -png -r 100 -f N -l N)"
            + (" and look at it with view_image" if self.view else "")
        )
    if not fresh:
      when = (
          f" (converted at model call {doc['converted']})"
          if doc["converted"] is not None
          else ""
      )
      notes.append(f"served from the cache, not converted again{when}")
      seen = [c for a, b, c in doc["reads"] if a <= end and b >= first]
      if seen:
        notes.append(
            f"you were shown these lines at model call {min(seen)}: keep what"
            f" you need from them in {WORK}/notes.md and read that instead"
        )
    doc["reads"].append((first, end, self.calls))
    header = (
        f"[read_doc {path}: {about}; text cached in {cache}; showing {part}"
        + "".join(f"; {n}" for n in notes)
        + "]"
    )
    more = (
        f"\n[... {last - end} more lines: call read_doc with lines"
        f' "{end + 1}-{last}", or grep {cache} ...]'
        if end < last
        else ""
    )
    return f"{header}\n{body}{more}"

  def show_images(self) -> None:
    """Adds this turn's images as one user message and retires old ones.

    An image leaves the conversation (`IMAGE_REMOVED` in its place) after
    `IMAGE_KEEP_CALLS` model calls, or when `IMAGE_KEEP` newer ones are in
    view.
    """
    if self.pending_images:
      content = []
      for text, part in self.pending_images:
        content += [{"type": "text", "text": text}, part]
      message = {"role": "user", "content": content}
      self.messages.append(message)
      self.images += [(self.calls, message, p) for _, p in self.pending_images]
      self.pending_images = []
    kept = []
    for n, (shown, message, part) in enumerate(self.images):
      if (
          len(self.images) - n <= IMAGE_KEEP
          and self.calls - shown < IMAGE_KEEP_CALLS
      ):
        kept.append((shown, message, part))
      else:
        strip_images(message, [part])
    self.images = kept

  def unread(self) -> list[dict[str, Any]]:
    """Returns tool result messages appended after the last assistant turn.

    Returns:
      List of unread `"tool"` role message dictionaries.
    """
    last = max(
        (n for n, m in enumerate(self.messages) if m["role"] == "assistant"),
        default=0,
    )
    return [m for m in self.messages[last:] if m["role"] == "tool"]

  async def compact(self, force: bool = False) -> bool:
    """Cuts the prompt down to `compact_target()` in one pass.

    In order, stopping once the prompt fits: (1) drop reasoning text from
    every assistant turn but the newest (signature fields stay); (2) cut old
    tool results and old tool-call arguments over `CUT_CHARS` characters, and
    old images, oldest first, outside the `KEEP_RECENT_RESULTS` newest
    results; (3) drop
    the oldest turns and put `/tmp/work/notes.md` and `checklist.md` in their
    place (one notes call writes notes.md when it is empty; a failed notes
    call is never repeated); (4) cut the newest read results too. Unread tool
    results are never changed (`cut_unread` handles them). A log line gives
    the prompt size per field afterwards.

    Args:
      force: Whether compaction was triggered by a context-full error; then
        the endpoint's own count of the prompt wins when it is larger.

    Returns:
      `True` if the conversation changed.
    """
    target = self.compact_target()
    estimate = self.estimate_prompt_tokens()
    # with `force`, the endpoint's count beyond the estimate and the overhead
    extra = (
        max(0, self.prompt_tokens - estimate - self.overhead) if force else 0
    )
    before = estimate + self.overhead + extra
    # what the messages themselves may hold
    limit = max(target // 4, target - self.overhead - extra)
    changed = self.drop_old_reasoning()
    if self.estimate_prompt_tokens() > limit:
      changed = self.cut_old(limit) or changed
    if self.estimate_prompt_tokens() > limit:
      changed = await self.drop_turns(limit) or changed
    if self.estimate_prompt_tokens() > limit:
      changed = self.cut_old(limit, recent=True) or changed
    self.prompt_tokens = self.estimate_prompt_tokens() + self.overhead + extra
    self.compacted = self.compacted or changed
    fields = ", ".join(f"{k} {v}" for k, v in self.prompt_fields().items())
    line = (
        f"context: compacted {before} -> {self.prompt_tokens} tokens (target"
        f" {target}); {fields}, overhead {self.overhead + extra}"
    )
    print(line, file=sys.stderr, flush=True)
    await self.session.log(line)
    return changed

  def drop_old_reasoning(self) -> bool:
    """Removes reasoning text from every assistant turn but the newest.

    Returns:
      `True` if any field was removed.
    """
    turns = [m for m in self.messages if m["role"] == "assistant"]
    changed = False
    for m in turns[:-1]:
      for key in REASONING_FIELDS:
        if key in m:
          del m[key]
          changed = True
    return changed

  def cut_old(self, limit: int, recent: bool = False) -> bool:
    """Cuts read tool results and tool-call arguments, oldest first.

    Images shown before the cut point go too (`IMAGE_REMOVED` in their place).

    Args:
      limit: Stop once the messages' estimate is at or below this many tokens.
      recent: Whether to go past the `KEEP_RECENT_RESULTS` newest results, up
        to the newest assistant turn.

    Returns:
      `True` if anything was cut.
    """
    unread = {id(m) for m in self.unread()}
    roles = [m["role"] for m in self.messages]
    newest = max(
        (n for n, r in enumerate(roles) if r == "assistant"), default=0
    )
    results = [n for n, r in enumerate(roles) if r == "tool"]
    if recent:
      end = newest
    elif len(results) > KEEP_RECENT_RESULTS:
      # the turn that asked for the oldest kept result stays whole
      kept = results[-KEEP_RECENT_RESULTS]
      end = max(
          (n for n in range(kept) if roles[n] == "assistant"), default=kept
      )
    else:
      end = 0
    size, cuts = self.estimate_prompt_tokens() * 4, 0
    for n in range(2, end):
      if size <= limit * 4:
        break
      m = self.messages[n]
      before = message_chars(m)
      if m["role"] == "tool":
        if id(m) in unread or len(m.get("content") or "") <= CUT_CHARS:
          continue
        m["content"] = m["content"][:CUT_KEEP] + RESULT_CUT_MARK
      elif m["role"] == "user":
        strip_images(m)
      elif m["role"] == "assistant":
        for c in m.get("tool_calls") or []:
          function = c.get("function") or {}
          arguments = function.get("arguments") or ""
          if len(arguments) > CUT_CHARS:
            short = short_arguments(arguments)
            if len(short) < len(arguments):
              function["arguments"] = short
      after = message_chars(m)
      if after < before:
        cuts += 1
        size -= before - after
    return cuts > 0

  async def read_work(self, name: str) -> str:
    """Reads a file of the work folder, or "" if it is missing or unreadable.

    Args:
      name: File name under `WORK`.

    Returns:
      The file's text.
    """
    try:
      data = await self.session.read_file(f"{WORK}/{name}")
    except (taskbridge.TaskError, OSError, RuntimeError, ValueError):
      return ""
    return data.decode("utf-8", "replace")

  def used_share(self) -> float:
    """Returns the larger used share of `TOKEN_BUDGET` and of the task's time.

    Returns:
      A share from 0 up (0 when neither a budget nor a time limit is set).
    """
    shares = [self.input_used / TOKEN_BUDGET] if TOKEN_BUDGET else []
    total, left = (
        self.session.limits.get("agent_timeout_sec"),
        self.session.time_left(),
    )
    if isinstance(total, (int, float)) and total > 0 and left is not None:
      shares.append(1 - left / total)
    return max(shares, default=0.0)

  async def probe(
      self, paths: list[str], dirs: list[str] | None = None
  ) -> dict[str, Any] | None:
    """Reads modification times in the task container with one command.

    Args:
      paths: Files whose modification time to read.
      dirs: Folders whose newest file to find (read_doc's cache left out).

    Returns:
      `{"offset": container clock minus time.time(), "mtimes": {path: seconds
      or None if missing}, "newest": seconds or None}`, or None if the
      command failed.
    """
    lines = ['echo "now $(date +%s)"']
    lines += [
        f'echo "path {n} $(stat -c %Y {shlex.quote(p)} 2>/dev/null || echo -)"'
        for n, p in enumerate(paths)
    ]
    if dirs:
      folders = " ".join(shlex.quote(d) for d in dirs)
      # read_doc's cached texts are not work
      skip = shlex.quote(f"{WORK}/{DOCS_DIR}/*")
      lines.append(
          f'echo "newest $(find {folders} -type f -not -path {skip} -exec stat'
          ' -c %Y {} + 2>/dev/null | sort -n | tail -n 1)"'
      )
    try:
      result = await self.session.exec("\n".join(lines), 30)
    except (taskbridge.TaskError, OSError, RuntimeError, ValueError) as exc:
      await self.session.log(f"probe failed: {exc}")
      return None
    out: dict[str, Any] = {"mtimes": {p: None for p in paths}, "newest": None}
    for line in str(result.get("output") or "").splitlines():
      words = line.split()
      try:
        if words[:1] == ["now"] and len(words) == 2:
          out["offset"] = int(words[1]) - time.time()
        elif words[:1] == ["path"] and len(words) == 3 and words[2] != "-":
          out["mtimes"][paths[int(words[1])]] = int(words[2])
        elif words[:1] == ["newest"] and len(words) == 2:
          out["newest"] = int(words[1])
      except (ValueError, IndexError):
        continue
    return out if "offset" in out else None

  async def find_deliverables(self) -> None:
    """Sets `deliverables`: the files the task names and asks for.

    A named file is a deliverable when it sits in an output-like folder, or
    when it does not exist at the start and the task asks to make it.
    """
    named = named_files(self.session.instruction, self.session.workdir)
    if not named:
      return
    found = await self.probe([p for p, _ in named])
    existing = found["mtimes"] if found else {}
    self.deliverables = [
        p
        for p, asked in named
        if in_output_dir(p) or (asked and found and existing[p] is None)
    ]
    if found:
      self.remember(existing)
    if self.deliverables:
      await self.session.log(f"deliverables: {', '.join(self.deliverables)}")

  def remember(self, mtimes: dict[str, Any]) -> None:
    """Records each deliverable's first modification time a probe found."""
    for p in self.deliverables:
      if mtimes.get(p) is not None and p not in self.drafts:
        self.drafts[p] = (mtimes[p], self.calls)

  async def checklist_candidates(self) -> list[tuple[str, bool]]:
    """Returns the files checklist.md names that are not yet deliverables.

    Returns:
      `(path, asked)` pairs from `checklist_files`, without files under
      `WORK`, or `[]` when `DELIVERABLE_CHECK` is off.
    """
    if not DELIVERABLE_CHECK:
      return []
    text = await self.read_work("checklist.md")
    work = WORK.rstrip("/") + "/"
    return [
        (p, asked)
        for p, asked in checklist_files(text, self.session.workdir)
        if not p.startswith(work) and p not in self.deliverables
    ]

  async def adopt(
      self, candidates: list[tuple[str, bool]], found: dict[str, Any]
  ) -> None:
    """Adds the checklist files that are deliverables to `deliverables`.

    Args:
      candidates: `(path, asked)` pairs from `checklist_candidates`.
      found: A `probe` result that holds the candidates' modification times.
    """
    start = self.started + found["offset"]
    added = [
        p
        for p, asked in candidates
        if in_output_dir(p)
        or (
            asked
            and (found["mtimes"][p] is None or found["mtimes"][p] >= start - 1)
        )
    ][: max(0, MAX_DELIVERABLES - len(self.deliverables))]
    if added:
      self.deliverables += added
      await self.session.log(f"checklist deliverables: {', '.join(added)}")

  async def check_formats(self, paths: list[str]) -> dict[str, str]:
    """Opens each file as its format in the task container (`CHECK_SCRIPT`).

    Args:
      paths: Existing files to check.

    Returns:
      `{path: problem}` for each file with a problem; `{}` when the check
      could not run (no python3, for example).
    """
    if not paths:
      return {}
    timeout = CHECK_TIMEOUT_SEC
    left = self.session.time_left()
    if left is not None:
      timeout = min(timeout, max(1, int(left - self.finish_margin)))
    q = shlex.quote
    command = f"python3 -c {q(CHECK_SCRIPT)} {q(json.dumps(paths))}"
    try:
      result = await self.session.exec(command, timeout)
    except (taskbridge.TaskError, OSError, RuntimeError, ValueError) as exc:
      await self.session.log(f"format check failed: {exc}")
      return {}
    output = str(result.get("output") or "").strip()
    try:
      found = json.loads(output.splitlines()[-1]) if output else None
    except ValueError:
      found = None
    if result.get("exit_code") != 0 or not isinstance(found, dict):
      await self.session.log(f"format check failed: {output[-300:]}")
      return {}
    return {p: str(v) for p, v in found.items() if v and p in paths}

  async def deliverable_check(self) -> str:
    """Returns the note that lists deliverable problems, once per task.

    Called when the model answers without a tool call. Each deliverable the
    task or checklist.md names must exist, open as its format, and have
    changed since the first version a probe found, when that was
    `STALE_CALLS` or more calls ago.

    Returns:
      The note, or "" when all is well, the check is off or already ran.
    """
    if not DELIVERABLE_CHECK or self.final_checked:
      return ""
    self.final_checked = True
    candidates = await self.checklist_candidates()
    found = await self.probe(self.deliverables + [p for p, _ in candidates])
    if found is None:
      return ""
    await self.adopt(candidates, found)
    if not self.deliverables:
      return ""
    mtimes = found["mtimes"]
    formats = await self.check_formats(
        [p for p in self.deliverables if mtimes[p] is not None]
    )
    problems = []
    for p in self.deliverables:
      if mtimes[p] is None:
        problems.append(f"{p} is missing")
        continue
      if p in formats:
        problems.append(f"{p} {formats[p]}")
      draft = self.drafts.get(p)
      if (
          draft
          and draft[0] == mtimes[p]
          and self.calls - draft[1] >= STALE_CALLS
      ):
        problems.append(
            f"{p} is unchanged since "
            + (
                "the start of the task"
                if draft[1] == 0
                else f"the harness first saw it, at model call {draft[1]}"
                f" of {self.calls}"
            )
        )
    line = (
        f"deliverable check: {len(self.deliverables)} files,"
        f" {len(problems)} problems"
    )
    print(line, file=sys.stderr, flush=True)
    self.final_report = line + "".join(f"\n  {p}" for p in problems)
    await self.session.log(self.final_report)
    if not problems:
      return ""
    listed = "\n".join(f"- {p}" for p in problems)
    return (
        "[Deliverable check before you finish: the harness found these"
        f" problems with the files the task or {WORK}/checklist.md names:\n"
        f"{listed}\nFix them now: run python3 {WORK}/{PACKAGE_SCRIPT} (or"
        " rebuild the files), open each deliverable again, then answer with"
        " your summary. If a file is right as it is, or is not a deliverable,"
        " say why in the summary. This check runs only once.]"
    )

  def note_check(self, name: str, args: dict[str, Any], result: str) -> None:
    """Keeps a tool call's output as the last check when it ran a check.

    A check is a bash command that runs a check script (`VERIFY_RE`: a
    verify, validate, check or test script, or an assert) or pytest, or a task
    tool whose name says it checks (`CHECK_TOOL_RE`).

    Args:
      name: The tool called.
      args: Its parsed arguments.
      result: Its output.
    """
    if name == "bash":
      what = str(args.get("command", ""))
      if not (
          re.search(r"\bpytest\b", what)
          or (RUN_CODE_RE.search(what) and VERIFY_RE.search(what))
      ):
        return
    else:
      tool = str(args.get("tool", "")) if name == "mcp_call" else name
      if tool not in self.mcp or not CHECK_TOOL_RE.search(tool):
        return
      what = f"task tool {tool}"
    self.last_check = (self.calls, what, result)

  async def review_files(self) -> str:
    """Lists the files under `WORK` and the deliverables' folders with sizes.

    Returns:
      One `<bytes> <path>` line per file (read_doc's cache left out), sorted
      by path, then a line per missing deliverable, clipped to
      `REVIEW_PART_CHARS`; "" when the listing failed.
    """
    folders = " ".join(shlex.quote(d) for d in self.watch_dirs())
    skip = shlex.quote(f"{WORK}/{DOCS_DIR}/*")
    command = (
        f"find {folders} -maxdepth 4 -type f -not -path {skip}"
        f" -printf '%s %p\\n' 2>/dev/null | sort -k2 -u | head -n {REVIEW_FILES}"
    )
    try:
      result = await self.session.exec(command, 30)
    except (taskbridge.TaskError, OSError, RuntimeError, ValueError) as exc:
      await self.session.log(f"review: file list failed: {exc}")
      return ""
    lines = str(result.get("output") or "").strip().splitlines()
    listed = {line.split(" ", 1)[-1] for line in lines}
    lines += [f"MISSING {p}" for p in self.deliverables if p not in listed]
    return clip("\n".join(lines), REVIEW_PART_CHARS)

  def review_prompt(self, checklist: str, files: str) -> str:
    """Builds the reviewer's user message from its three parts.

    Args:
      checklist: checklist.md's text.
      files: The `review_files` listing.

    Returns:
      The checklist, the file list and the last check output, each clipped
      to `REVIEW_PART_CHARS`.
    """
    if self.last_check:
      at, what, output = self.last_check
      check = f"Model call {at} of {self.calls} ran: {clip(what, 300)}\n"
      check += clip(output, REVIEW_PART_CHARS - len(check) - 600)
    else:
      check = "The agent ran no check script or check tool in this task."
    if self.final_report:
      check += "\n\nThe harness's deliverable check: " + clip(
          self.final_report, 500
      )
    return (
        f"Checklist ({WORK}/checklist.md):\n"
        f"{clip(checklist, REVIEW_PART_CHARS)}\n\n"
        "Files (size in bytes, path):\n"
        f"{files or '(the listing failed)'}\n\n"
        f"Last check output:\n{clip(check, REVIEW_PART_CHARS)}"
    )

  async def review(self) -> str:
    """Runs the reviewer pass once and returns its note, or "".

    Called when the model answers without a tool call, after
    `deliverable_check`. One model call without tools sees only checklist.md,
    the file list with sizes and the last check output, and names the unmet
    checklist items. The call counts toward `TOKEN_BUDGET` (kind `review`) and
    is never repeated, failed or not. It is skipped without a checklist, and
    when the budget or the time left could not pay for it and one more turn.

    Returns:
      The note that lists the unmet items, or "".
    """
    if not REVIEW_PASS or self.reviewed:
      return ""
    self.reviewed = True
    checklist = await self.read_work("checklist.md")
    if not checklist.strip():
      await self.session.log("review: skipped, no checklist.md")
      return ""
    asked = [
        {"role": "system", "content": REVIEW_SYSTEM},
        {
            "role": "user",
            "content": self.review_prompt(checklist, await self.review_files()),
        },
    ]
    need = self.estimate_prompt_tokens(asked) + self.prompt_tokens
    left = self.session.time_left()
    if (TOKEN_BUDGET and self.input_used + need > TOKEN_BUDGET) or (
        left is not None and left - self.finish_margin < 60
    ):
      await self.session.log("review: skipped, no budget or time for it")
      return ""
    reply, why = None, ""
    try:
      reply = await self.stream(
          asked, "none", self.finish_margin, tools=[],
          output=REVIEW_OUTPUT_TOKENS,
      )
    except (openai.OpenAIError, asyncio.TimeoutError) as exc:
      why = str(exc)[:200] or "out of time"
    if reply is not None and (
        reply.usage is not None or reply.finish is not None
    ):
      await self.count(reply, asked, "review")
    text = visible(reply.text) if reply is not None and reply.finish else ""
    items = [
        clip(m.group(1).strip(), REVIEW_ITEM_CHARS)
        for m in map(UNMET_RE.match, text.splitlines())
        if m
    ][:REVIEW_ITEMS]
    line = (
        f"review: {len(items)} unmet items (call {self.calls})"
        if text
        else f"review: failed ({why or 'empty or cut short'}), not repeated"
    )
    print(line, file=sys.stderr, flush=True)
    await self.session.log(line + "".join(f"\n  {i}" for i in items))
    if not items:
      return ""
    listed = "\n".join(f"- {i}" for i in items)
    return (
        "[Review before you finish: a reviewer who saw only"
        f" {WORK}/checklist.md, the list of your files with their sizes and"
        " the output of your last check found these checklist items not shown"
        f" as met:\n{listed}\nFix them now and run your check again, or name"
        " them in your summary as unmet or unchecked, with why. Do not call"
        f" an item met unless a check showed it. You have {REVIEW_FIX_CALLS}"
        " model calls for this; the review runs only once.]"
    )

  async def package_check(self, share: float) -> str:
    """Returns a package checkpoint note, or "" when the package is current.

    Args:
      share: The share of the budget or time just passed.

    Returns:
      A note asking to run /tmp/work/package.py when a deliverable is missing
      or was not written in the last `STALE_CALLS` calls, or (no deliverable
      known) when package.py does not exist.
    """
    script = f"{WORK}/{PACKAGE_SCRIPT}"
    candidates = await self.checklist_candidates()
    found = await self.probe(
        self.deliverables + [p for p, _ in candidates] + [script]
    )
    if found is None:
      return ""
    await self.adopt(candidates, found)
    self.remember(found["mtimes"])
    mtimes = found["mtimes"]
    since = (
        self.call_times[-STALE_CALLS]
        if len(self.call_times) >= STALE_CALLS
        else self.started
    ) + found["offset"]
    missing = [p for p in self.deliverables if mtimes[p] is None]
    # a second of slack: modification times are whole seconds
    stale = [
        p
        for p in self.deliverables
        if mtimes[p] is not None and mtimes[p] < since - 1
    ]
    problems = []
    if missing:
      problems.append("missing: " + ", ".join(missing))
    if stale:
      problems.append(
          f"not changed in the last {STALE_CALLS} calls: " + ", ".join(stale)
      )
    if not self.deliverables and mtimes[script] is None:
      problems.append(f"{script} does not exist yet")
    if not problems:
      return ""
    return (
        f"[Package checkpoint: {round(share * 100)} % of your budget or time"
        f" is used. {'; '.join(problems)}. Run python3 {script} now so every"
        " deliverable holds your best work so far (write it first if needed:"
        " one script, safe to run again, that rebuilds every deliverable in its"
        " final place and format from your work files), check the result"
        f" against {WORK}/checklist.md, then go on.]"
    )

  def watch_dirs(self) -> list[str]:
    """Returns the folders whose writes count as progress.

    Returns:
      `WORK` and the folder of each deliverable.
    """
    return sorted({WORK} | {posixpath.dirname(p) for p in self.deliverables})

  def watched(self, path: str) -> bool:
    """Returns whether a write to `path` counts as progress."""
    path = posixpath.normpath(path)
    if path.startswith(f"{WORK}/{DOCS_DIR}/"):
      return False  # read_doc's cached texts
    return any(path.startswith(d.rstrip("/") + "/") for d in self.watch_dirs())

  async def progress_check(self) -> str:
    """Returns a no-progress note, or "" when a watched file changed lately.

    Called once `NO_PROGRESS_CALLS` calls passed with no write_file or
    edit_file to a watched folder. Files written by commands count too: the
    newest modification time under the watched folders gives the call after
    which it happened. After a note, the count starts again.

    Returns:
      The note, or "".
    """
    found = await self.probe([], self.watch_dirs())
    if found is None:
      self.last_write_call = self.calls
      return ""
    if found["newest"] is not None:
      # calls made up to the newest write, with a second of slack: container
      # modification times are whole seconds
      written = found["newest"] - found["offset"] + 1
      self.last_write_call = max(
          self.last_write_call, bisect.bisect_right(self.call_times, written)
      )
    if self.calls - self.last_write_call < NO_PROGRESS_CALLS:
      return ""
    self.last_write_call = self.calls
    return (
        f"[No progress: your last {NO_PROGRESS_CALLS} model calls wrote nothing"
        f" under {WORK}/ or the deliverables' folder. Record in"
        f" {WORK}/notes.md what you tried and what blocks you, run python3"
        f" {WORK}/{PACKAGE_SCRIPT} so the deliverables hold your best result,"
        " then change your approach, or finish if the work is done.]"
    )

  def phase_plan(self) -> str:
    """Returns the system prompt's phase sentence, or "" with phases off."""
    if not self.phases:
      return ""
    plan = ", ".join(
        f"{PHASE_PLAN[p]} {round(s * 100)} %"
        for p, s in zip(PHASES, PHASE_SHARES or ())
        if s > 0
    )
    return PHASE_SYSTEM.format(plan=plan)

  def move_phase(self, phase: int, why: str) -> None:
    """Moves to `phase` when it is later than the current one, and logs it.

    Args:
      phase: An index of `PHASES`.
      why: What showed it (`activity`, `files` or `note`).
    """
    if phase <= self.phase:
      return
    self.phase = phase
    line = (
        f"phase: {PHASES[phase]} at call {self.calls}, used"
        f" {self.input_used} of {TOKEN_BUDGET} ({why})"
    )
    print(line, file=sys.stderr, flush=True)
    self.phase_log.append(line)

  async def phase_check(self) -> str:
    """Returns the note that moves the agent on when its phase's share is spent.

    The phase ends when the counter passes `phase_ends[phase]` of
    `TOKEN_BUDGET`. Before an early phase (understand, checklist) is called
    spent, one probe looks for the files that show later work: checklist.md
    (checklist), and package.py or a deliverable written since the start
    (draft). The note names the phase the budget has reached, which becomes
    the current one, so there is at most one note per phase in a task.

    Returns:
      The note, or "" when the phase still has share left.
    """
    draft = PHASES.index("draft")
    used = self.input_used / TOKEN_BUDGET
    if self.phase >= len(PHASES) - 1 or used < self.phase_ends[self.phase]:
      return ""
    if self.phase < draft:
      script = f"{WORK}/{PACKAGE_SCRIPT}"
      listed = f"{WORK}/checklist.md"
      found = await self.probe([listed, script] + self.deliverables)
      if found is not None:
        self.remember(found["mtimes"])
        mtimes, start = found["mtimes"], self.started + found["offset"] - 1
        if mtimes[listed] is not None:
          self.move_phase(PHASES.index("checklist"), "files")
        if mtimes[script] is not None or any(
            mtimes[p] is not None and mtimes[p] >= start
            for p in self.deliverables
        ):
          self.move_phase(draft, "files")
      if used < self.phase_ends[self.phase]:
        return ""
    spent = PHASES[self.phase]
    target = next(
        (
            n
            for n in range(self.phase + 1, len(PHASES))
            if self.phase_ends[n] > used
        ),
        len(PHASES) - 1,
    )
    self.move_phase(target, "note")
    self.phase_notes += 1
    return (
        f"[Phase budget: {round(used * 100)} % of your model budget is used,"
        f" past the share planned for {PHASE_PLAN[spent]}. Move on to"
        f" {PHASES[target]}: {PHASE_ASK[PHASES[target]]}.]"
    )

  async def notes_check(self) -> str:
    """Returns the note that shows notes.md and asks the model to update it.

    Returns:
      The first `NOTES_SHOW_CHARS` characters of notes.md with a request to
      update it, or a request to write it when it is empty or missing.
    """
    notes = await self.read_work("notes.md")
    if not notes.strip():
      return (
          f"[Notes check: {WORK}/notes.md is empty or missing. Write it now:"
          " the facts, numbers, decisions and file states you will need, so"
          " that you never read a source twice.]"
      )
    more = (
        "\n[... the rest is in the file ...]"
        if len(notes) > NOTES_SHOW_CHARS
        else ""
    )
    return (
        f"[Notes check: {WORK}/notes.md begins:\n{notes[:NOTES_SHOW_CHARS]}{more}\n"
        "If recent calls found facts, numbers, decisions or file states it"
        " lacks, add them now. Read it instead of re-reading sources.]"
    )

  async def drop_turns(self, limit: int) -> bool:
    """Drops the oldest turns and puts notes.md and checklist.md in their place.

    Drops as few turns as fit the messages within `limit` tokens, keeping the
    system prompt, the task and at least the `KEEP_LAST_MESSAGES` newest
    messages. When notes.md is empty, one notes call on the dropped turns
    writes it, unless a notes call failed before.

    Args:
      limit: Token size the messages should fit in.

    Returns:
      `True` if turns were dropped.
    """
    last = len(self.messages) - KEEP_LAST_MESSAGES
    # the kept turns must not start with tool results whose call was dropped
    while last > 2 and self.messages[last]["role"] == "tool":
      last -= 1
    if last <= 2:
      return False
    sizes = [message_chars(m) for m in self.messages]
    room = sum(sizes[:2]) + NOTES_INSERT_CHARS + CHECKLIST_INSERT_CHARS + 600
    rest, cut = sum(sizes[2:]), last
    for n in range(2, last):
      if self.messages[n]["role"] != "tool" and room + rest <= limit * 4:
        cut = n
        break
      rest -= sizes[n]
    if cut <= 2:
      return False
    notes = await self.read_work("notes.md")
    if not notes.strip() and not self.notes_failed:
      notes = await self.write_notes(cut)
    checklist = await self.read_work("checklist.md")
    text = "Earlier turns were removed to save context.\n\n"
    if notes.strip():
      text += (
          f"Your notes ({WORK}/notes.md):\n{clip(notes, NOTES_INSERT_CHARS)}\n\n"
      )
    else:
      text += (
          f"{WORK}/notes.md is empty: write the facts, numbers, decisions and"
          " file states you need there now.\n\n"
      )
    if checklist.strip():
      text += (
          f"Your checklist ({WORK}/checklist.md):\n"
          f"{clip(checklist, CHECKLIST_INSERT_CHARS)}\n\n"
      )
    text += "Read these files rather than the original documents."
    self.messages = (
        self.messages[:2]
        + [{"role": "user", "content": text}]
        + self.messages[cut:]
    )
    await self.session.log(f"context: dropped {cut - 2} old messages")
    return True

  async def write_notes(self, cut: int) -> str:
    """Asks the model for notes on `self.messages[:cut]` and saves notes.md.

    Called only when notes.md is empty. A failed call sets `notes_failed`, so
    it is never made again.

    Args:
      cut: Index of the first message kept.

    Returns:
      The notes, or "" if the call failed.
    """
    asked = self.messages[:cut] + [{"role": "user", "content": SUMMARY_PROMPT}]
    notes, why = None, ""
    try:
      notes = await self.stream(asked, "none", self.finish_margin)
    except (openai.OpenAIError, asyncio.TimeoutError) as exc:
      why = str(exc)[:200] or "out of time"
    if notes is not None and (
        notes.usage is not None or notes.finish is not None
    ):
      await self.count(notes, asked, "notes")
    text = visible(notes.text) if notes is not None and notes.finish else ""
    if not text:
      self.notes_failed = True
      await self.session.log(
          f"context: the notes call failed ({why or 'empty or cut short'});"
          " it is not repeated"
      )
      return ""
    if notes.finish == "length":
      text += "\n[the notes were cut off at the output limit]"
    try:
      await self.session.write_file(f"{WORK}/notes.md", text + "\n")
    except (taskbridge.TaskError, OSError, RuntimeError, ValueError) as exc:
      await self.session.log(f"context: notes.md not written ({exc})")
    return text

  def prompt_fields(self) -> dict[str, int]:
    """Estimates the prompt's tokens per field, for the compaction log line.

    Returns:
      Tokens (characters / 4) of the system prompt, the task, other user
      messages, assistant text, tool-call arguments, reasoning, other
      assistant fields (signatures and provider fields), tool results, and
      images (at their `image_tokens` estimate).
    """
    f = dict.fromkeys(
        (
            "system",
            "task",
            "user",
            "text",
            "arguments",
            "reasoning",
            "extra",
            "results",
            "images",
        ),
        0,
    )
    for n, m in enumerate(self.messages):
      role, content = m["role"], m.get("content")
      if isinstance(content, list):
        f["images"] += 4 * sum(part_tokens(p) for p in content if is_image(p))
        content = "".join(
            str(p.get("text", ""))
            for p in content
            if isinstance(p, dict) and not is_image(p)
        )
      if n == 0 and role == "system":
        f["system"] += len(str(content or ""))
      elif n == 1:
        f["task"] += len(str(content or ""))
      elif role == "tool":
        f["results"] += len(str(content or ""))
      elif role != "assistant":
        f["user"] += len(str(content or ""))
      else:
        f["text"] += len(content) if isinstance(content, str) else 0
        for key in REASONING_FIELDS:
          if m.get(key):
            f["reasoning"] += len(json.dumps(m[key]))
        calls = m.get("tool_calls") or []
        for c in calls:
          function = c.get("function") or {}
          f["arguments"] += len(function.get("arguments") or "")
          more = {k: v for k, v in c.items() if k not in CALL_FIELDS}
          more.update(
              {k: v for k, v in function.items() if k not in FUNCTION_FIELDS}
          )
          if more:
            f["extra"] += len(json.dumps(more))
        more = {
            k: v
            for k, v in m.items()
            if k not in ("role", "content", "tool_calls", "output_items")
            and k not in REASONING_FIELDS
        }
        if more:
          f["extra"] += len(json.dumps(more))
    return {k: v // 4 for k, v in f.items()}

  def cut_unread(self) -> bool:
    """Truncates unread tool results as a last resort when context is full.

    Clips each unread tool output exceeding `2 * UNREAD_KEEP` to an equal share
    of the remaining context window (or halves it when the window size is
    unknown).

    Returns:
      `True` if at least one unread tool result was shortened, else `False`.
    """
    unread = [m for m in self.unread() if len(m["content"]) > 2 * UNREAD_KEEP]
    if not unread:
      return False
    share = None
    if self.context_window:
      rest = (
          self.estimate_prompt_tokens()
          - sum(len(m["content"]) for m in unread) // 4
      )
      share = (self.compact_at() - rest) * 4 // len(unread)
    for m in unread:
      size = len(m["content"])
      # a share within 100 characters of the size would barely shrink it
      keep = size // 2 if share is None or share >= size - 100 else share
      m["content"] = clip(m["content"], max(UNREAD_KEEP, keep))
    self.prompt_tokens = self.estimate_prompt_tokens()
    return True


async def solve(session: taskbridge.Session) -> str:
  """Runs `Agent` on `session` and returns the final answer.

  Args:
    session: Active task session.

  Returns:
    The final summary string returned by the agent.
  """
  print(
      f"task: workdir {session.workdir}, model {MODEL},"
      f" {len(session.mcp_servers)} MCP server(s)",
      file=sys.stderr,
  )
  return await Agent(session).run()


if __name__ == "__main__":
  taskbridge.run(solve)
