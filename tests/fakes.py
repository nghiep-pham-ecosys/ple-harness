"""Test doubles for serve.py: a fake OpenAI-compatible endpoint and session.

No model is called. `Endpoint` is a local HTTP server that answers
`/v1/chat/completions` with scripted streamed replies (server-sent events, as
an OpenAI-compatible server sends them). `Session` stands in for
`taskbridge.Session`: its files and commands act on a temporary folder of the
local machine. All data here is synthetic.
"""

from __future__ import annotations

import asyncio
import collections
import http.server
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from typing import Any
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
  sys.path.insert(0, ROOT)
os.environ.setdefault("MODEL_NAME", "fake-model")
os.environ.setdefault("MODEL_BASE_URL", "http://127.0.0.1:9/v1")

import openai  # noqa: E402
import serve  # noqa: E402
import taskbridge  # noqa: E402


def say(text: str = "done", **kw: Any) -> dict[str, Any]:
  """A scripted reply with text and no tool call."""
  return {"text": text, **kw}


def call(name: str, args: dict[str, Any], **kw: Any) -> dict[str, Any]:
  """A scripted reply with one tool call."""
  return {"calls": [(name, args, kw.pop("extra", {}))], **kw}


def fail(status: int = 500, message: str = "synthetic failure") -> dict[str, Any]:
  """A scripted HTTP error."""
  return {"status": status, "message": message}


class Endpoint:
  """A fake OpenAI-compatible chat endpoint on 127.0.0.1.

  Replies are taken in order from `replies`; when it is empty, the endpoint
  answers "done". A reply's `prompt` is the input token count it reports
  (default: the request body's length / 4); `usage=False` leaves usage out.
  """

  def __init__(self):
    self.replies: collections.deque[Any] = collections.deque()
    self.requests: list[dict[str, Any]] = []
    endpoint = self

    class Handler(http.server.BaseHTTPRequestHandler):

      def log_message(self, *args):  # quiet
        pass

      def do_POST(self):  # noqa: N802
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        body = json.loads(raw)
        endpoint.requests.append(body)
        reply = endpoint.replies.popleft() if endpoint.replies else say()
        if callable(reply):
          reply = reply(body)
        if reply.get("status", 200) != 200:
          data = json.dumps({"error": {"message": reply["message"]}}).encode()
          self.send_response(reply["status"])
          self.send_header("Content-Type", "application/json")
          self.send_header("Content-Length", str(len(data)))
          self.end_headers()
          self.wfile.write(data)
          return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for chunk in endpoint.chunks(reply, len(raw)):
          self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")

    self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(
        target=self.server.serve_forever, args=(0.05,), daemon=True
    ).start()
    self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1"

  @staticmethod
  def chunks(reply: dict[str, Any], size: int) -> list[dict[str, Any]]:
    """The streamed chunks of one scripted reply."""

    def chunk(delta=None, finish=None, usage=None):
      return {
          "id": "chatcmpl-fake",
          "object": "chat.completion.chunk",
          "created": 0,
          "model": "fake-model",
          "choices": (
              []
              if delta is None
              else [{"index": 0, "delta": delta, "finish_reason": finish}]
          ),
          **({"usage": usage} if usage else {}),
      }

    out = [chunk({"role": "assistant"})]
    if reply.get("reasoning"):
      out.append(chunk({"reasoning_content": reply["reasoning"]}))
    if reply.get("text"):
      out.append(chunk({"content": reply["text"]}))
    for n, (name, args, extra) in enumerate(reply.get("calls") or []):
      out.append(chunk({
          "tool_calls": [{
              "index": n,
              "id": f"call_fake_{n}",
              "type": "function",
              "function": {"name": name, "arguments": json.dumps(args)},
              **extra,
          }]
      }))
    finish = reply.get("finish") or ("tool_calls" if reply.get("calls") else "stop")
    out.append(chunk({}, finish))
    if reply.get("usage", True):
      prompt = reply.get("prompt") or size // 4
      out.append(chunk(usage={
          "prompt_tokens": prompt,
          "completion_tokens": reply.get("out", 10),
          "total_tokens": prompt + reply.get("out", 10),
          "prompt_tokens_details": {"cached_tokens": reply.get("cached", 0)},
      }))
    return out

  def close(self) -> None:
    self.server.shutdown()
    self.server.server_close()


class Session:
  """A stand-in for `taskbridge.Session` acting on a local folder."""

  def __init__(
      self,
      workdir: str,
      instruction: str = "Write a short synthetic report.",
      timeout: float | None = None,
      left: float | None = None,
  ):
    self.workdir = workdir
    self.instruction = instruction
    self.mcp_servers: list[dict[str, Any]] = []
    self.limits: dict[str, Any] = (
        {"agent_timeout_sec": timeout} if timeout else {}
    )
    self.left = left
    self.final_message = ""
    self.logs: list[str] = []
    self.usages: list[tuple[int, int, int]] = []
    self.commands: list[str] = []

  def time_left(self) -> float | None:
    return self.left

  async def log(self, text: str) -> None:
    self.logs.append(text)

  async def usage(self, model, input_tokens=0, output_tokens=0, cache_read_tokens=0):
    self.usages.append((input_tokens, output_tokens, cache_read_tokens))

  async def exec(self, command: str, timeout_sec: int = 120) -> dict[str, Any]:
    self.commands.append(command)
    proc = await asyncio.create_subprocess_exec(
        "bash",
        "-c",
        command,
        cwd=self.workdir,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    out, _ = await proc.communicate()
    return {
        "exit_code": proc.returncode,
        "output": out.decode("utf-8", "replace"),
        "timed_out": False,
    }

  async def read_file(self, path: str) -> bytes:
    try:
      with open(path, "rb") as fh:
        return fh.read()
    except OSError as exc:
      raise taskbridge.TaskError(f"cannot read {path}: {exc}") from None

  async def write_file(self, path: str, content: str, append: bool = False) -> int:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a" if append else "w", encoding="utf-8") as fh:
      fh.write(content)
    return os.path.getsize(path)


class AgentCase(unittest.IsolatedAsyncioTestCase):
  """Starts a fake endpoint, a temporary task folder and a captured stderr."""

  async def asyncSetUp(self):
    self.endpoint = Endpoint()
    self.tmp = tempfile.TemporaryDirectory()
    self.root = self.tmp.name
    self.client = openai.AsyncOpenAI(
        base_url=self.endpoint.url, api_key="none", max_retries=0, timeout=30
    )
    self.stderr = io.StringIO()
    self.patches = [
        mock.patch.object(serve, "client", self.client),
        mock.patch.object(sys, "stderr", self.stderr),
        mock.patch.object(serve, "TOKEN_BUDGET", 0),
        # off unless a test turns it on (test_deliverable_check)
        mock.patch.object(serve, "DELIVERABLE_CHECK", False),
        # off unless a test turns it on (test_phases)
        mock.patch.object(serve, "PHASE_SHARES", None),
        # off unless a test turns it on (test_review)
        mock.patch.object(serve, "REVIEW_PASS", False),
        # the agent's work folder, in place of /tmp/work
        mock.patch.object(serve, "WORK", os.path.join(self.root, "work")),
    ]
    self.work = os.path.join(self.root, "work")
    for p in self.patches:
      p.start()

  async def asyncTearDown(self):
    for p in reversed(self.patches):
      p.stop()
    await self.client.close()
    self.endpoint.close()
    self.tmp.cleanup()

  def agent(self, **kw: Any) -> serve.Agent:
    self.session = Session(self.root, **kw)
    return serve.Agent(self.session)

  def log_lines(self, prefix: str) -> list[str]:
    return [l for l in self.stderr.getvalue().splitlines() if l.startswith(prefix)]
