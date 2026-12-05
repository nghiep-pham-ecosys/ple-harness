"""H8: view_image shows a PNG or JPEG to the model as image input.

Images are synthetic: tiny greyscale PNGs built here with zlib, and a JPEG
header with only the segments `image_size` reads.
"""

import base64
import json
import os
import random
import re
import struct
import unittest
import zlib
from unittest import mock

import fakes
from fakes import call, fail, say
import serve


def png(width: int, height: int, noise: bool = False) -> bytes:
  """A greyscale PNG of `width` x `height` pixels (random pixels if `noise`)."""
  rand = random.Random(0)
  rows = b"".join(
      b"\x00"
      + (
          rand.randbytes(width)
          if noise
          else bytes((x * 7 + y * 13) % 256 for x in range(width))
      )
      for y in range(height)
  )

  def chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data))
    )

  return (
      b"\x89PNG\r\n\x1a\n"
      + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
      + chunk(b"IDAT", zlib.compress(rows))
      + chunk(b"IEND", b"")
  )


def jpeg_header(width: int, height: int) -> bytes:
  """SOI, an APP0 segment and a baseline SOF0 segment of a JPEG."""
  app0 = b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
  sof0 = struct.pack(">BHHB", 8, height, width, 1) + b"\x01\x11\x00"
  return (
      b"\xff\xd8"
      + b"\xff\xe0" + struct.pack(">H", len(app0) + 2) + app0
      + b"\xff\xc0" + struct.pack(">H", len(sof0) + 2) + sof0
  )


def images_in(messages: list[dict]) -> list[dict]:
  """The image parts of a request's messages."""
  return [
      p
      for m in messages
      if isinstance(m.get("content"), list)
      for p in m["content"]
      if p.get("type") == "image_url"
  ]


class ImageSizeTest(unittest.TestCase):

  def test_png_and_jpeg_size(self):
    self.assertEqual(serve.image_size(png(40, 20)), ("image/png", 40, 20))
    self.assertEqual(
        serve.image_size(jpeg_header(3000, 2000)), ("image/jpeg", 3000, 2000)
    )
    self.assertIsNone(serve.image_size(b"synthetic text, not an image"))

  def test_token_estimate_counts_tiles(self):
    self.assertEqual(serve.image_tokens(300, 200), 258)
    self.assertEqual(serve.image_tokens(1568, 1109), 6 * 258)

  def test_shrink_script_compiles(self):
    compile(serve.SHRINK_SCRIPT, "shrink", "exec")

  def test_responses_input_converts_image_parts(self):
    url = "data:image/png;base64," + base64.b64encode(png(4, 4)).decode()
    items = serve.response_input([{
        "role": "user",
        "content": [
            {"type": "text", "text": "[view_image a.png]"},
            {"type": "image_url", "image_url": {"url": url}},
        ],
    }])
    self.assertEqual(
        items[0]["content"],
        [
            {"type": "input_text", "text": "[view_image a.png]"},
            {"type": "input_image", "image_url": url},
        ],
    )


class ViewImageTest(fakes.AgentCase):

  async def asyncSetUp(self):
    await super().asyncSetUp()
    self.view_dir = os.path.join(self.root, "view")
    for p in (
        mock.patch.object(serve, "VIEW_IMAGE", True),
        mock.patch.object(serve, "VIEW_DIR", self.view_dir),
    ):
      p.start()
      self.patches.append(p)
    self.image = png(40, 20)
    with open(os.path.join(self.root, "drawing.png"), "wb") as fh:
      fh.write(self.image)

  def failing_exec(self):
    """Makes every command fail, as in a container without Pillow or ImageMagick."""

    async def run(command, timeout_sec=120):
      self.session.commands.append(command)
      return {"exit_code": 127, "output": "synthetic: not found", "timed_out": False}

    self.session.exec = run

  async def test_off_by_default(self):
    with mock.patch.object(serve, "VIEW_IMAGE", False):
      agent = self.agent()
    names = [t["function"]["name"] for t in agent.tools]
    self.assertNotIn("view_image", names)
    self.assertIn("no tool named view_image", await agent.run_tool("view_image", {"path": "drawing.png"}))

  async def test_message_shape(self):
    agent = self.agent()
    self.endpoint.replies.extend([
        call("view_image", {"path": "drawing.png"}),
        say("synthetic summary"),
    ])
    self.assertEqual(await agent.run(), "synthetic summary")
    first, second = self.endpoint.requests
    self.assertIn("view_image", [t["function"]["name"] for t in first["tools"]])
    self.assertIn("view_image", first["messages"][0]["content"])
    tool, shown = second["messages"][-2:]
    self.assertEqual(tool["role"], "tool")
    self.assertIn("is shown to you as an image", tool["content"])
    self.assertEqual(shown["role"], "user")
    self.assertEqual(shown["content"][0]["type"], "text")
    self.assertIn("drawing.png: 40x20 px", shown["content"][0]["text"])
    url = shown["content"][1]["image_url"]["url"]
    self.assertTrue(url.startswith("data:image/png;base64,"))
    self.assertEqual(base64.b64decode(url.split(",", 1)[1]), self.image)

  async def test_size_cap_downscales_in_the_container(self):
    agent = self.agent()

    async def shrink(command, timeout_sec=120):
      self.session.commands.append(command)
      dst = re.search(r"(\S+/\d+\.img)", command).group(1).strip("'")
      os.makedirs(os.path.dirname(dst), exist_ok=True)
      with open(dst, "wb") as fh:
        fh.write(png(16, 8))
      return {"exit_code": 0, "output": "", "timed_out": False}

    self.session.exec = shrink
    with mock.patch.object(serve, "VIEW_IMAGE_MAX_SIDE", 16):
      result = await agent.run_tool("view_image", {"path": "drawing.png"})
    self.assertIn("16x8 px, downscaled", result)
    self.assertIn("thumbnail((side, side))", self.session.commands[0])
    self.assertIn(" 16 ", self.session.commands[0])
    (_, part), = agent.pending_images
    data = base64.b64decode(part["image_url"]["url"].split(",", 1)[1])
    self.assertEqual(serve.image_size(data), ("image/png", 16, 8))

  async def test_without_a_downscaler_sends_the_original_within_the_byte_cap(self):
    agent = self.agent()
    self.failing_exec()
    with mock.patch.object(serve, "VIEW_IMAGE_MAX_SIDE", 16):
      result = await agent.run_tool("view_image", {"path": "drawing.png"})
    self.assertIn("40x20 px, not downscaled", result)
    self.assertEqual(len(agent.pending_images), 1)

  async def test_over_the_byte_cap_without_a_downscaler_is_an_error(self):
    agent = self.agent()
    self.failing_exec()
    with mock.patch.object(serve, "VIEW_IMAGE_BYTES", 50):
      result = await agent.run_tool("view_image", {"path": "drawing.png"})
    self.assertTrue(result.startswith("error:"), result)
    self.assertIn("over the 50-byte limit", result)
    self.assertEqual(agent.pending_images, [])

  async def test_missing_file_is_an_error(self):
    agent = self.agent()
    self.failing_exec()
    result = await agent.run_tool("view_image", {"path": "missing.png"})
    self.assertTrue(result.startswith("error: cannot read"), result)

  async def test_read_file_points_to_view_image(self):
    agent = self.agent()
    self.assertIn("look at it with view_image", await agent.run_tool("read_file", {"path": "drawing.png"}))

  async def test_budget_counts_image_tokens_reported(self):
    def reply(script):
      def answer(body):
        # synthetic usage: 100 tokens of text, 1,000 per image sent
        return {**script, "prompt": 100 + 1000 * len(images_in(body["messages"]))}
      return answer

    with mock.patch.object(serve, "TOKEN_BUDGET", 10_000_000):
      agent = self.agent()
      self.endpoint.replies.extend([
          reply(call("view_image", {"path": "drawing.png"})),
          reply(call("bash", {"command": "true"})),
          reply(say("synthetic summary")),
      ])
      await agent.run()
    self.assertEqual(agent.input_used, 100 + 1100 + 1100)
    self.assertIn("used 2300 of 10000000", self.log_lines("model call:")[-1])

  async def test_budget_counts_the_image_estimate_without_usage(self):
    agent = self.agent()
    big = png(800, 400, noise=True)
    url = "data:image/png;base64," + base64.b64encode(big).decode()
    agent.messages = [
        {"role": "user", "content": "synthetic task"},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "[view_image noise.png]"},
                {"type": "image_url", "image_url": {"url": url}},
            ],
        },
    ]
    estimate = agent.estimate_prompt_tokens()
    # two 768-pixel tiles, not the base64 length (over 100,000 tokens)
    self.assertGreaterEqual(estimate, 2 * 258)
    self.assertLess(estimate, 1000)
    self.endpoint.replies.append(say("hi", usage=False))
    await agent.complete()
    self.assertEqual(agent.input_used, estimate)

  async def test_images_leave_after_keep_calls_and_keep_count(self):
    agent = self.agent()
    self.failing_exec()
    for n in range(serve.IMAGE_KEEP + 1):
      self.assertNotIn("error", await agent.view_image("drawing.png"))
      agent.show_images()
      agent.calls += 1
    shown = [m for m in agent.messages if m["role"] == "user"]
    self.assertEqual(len(shown), serve.IMAGE_KEEP + 1)
    # the oldest went when a newer one made IMAGE_KEEP + 1
    self.assertIsInstance(shown[0]["content"], str)
    self.assertIn("image removed to save context", shown[0]["content"])
    self.assertEqual(len(images_in(agent.messages)), serve.IMAGE_KEEP)
    agent.calls += serve.IMAGE_KEEP_CALLS
    agent.show_images()
    self.assertEqual(images_in(agent.messages), [])
    self.assertEqual(agent.images, [])

  async def test_at_most_keep_images_per_turn(self):
    agent = self.agent()
    for _ in range(serve.IMAGE_KEEP):
      await agent.view_image("drawing.png")
    self.assertIn("at most", await agent.view_image("drawing.png"))
    self.assertEqual(len(agent.pending_images), serve.IMAGE_KEEP)

  async def test_endpoint_refusing_images_turns_the_tool_off(self):
    agent = self.agent()
    self.endpoint.replies.extend([
        call("view_image", {"path": "drawing.png"}),
        fail(400, "synthetic: image input is not supported by this model"),
        say("synthetic summary"),
    ])
    self.assertEqual(await agent.run(), "synthetic summary")
    retry = self.endpoint.requests[-1]
    self.assertEqual(images_in(retry["messages"]), [])
    self.assertNotIn("view_image", [t["function"]["name"] for t in retry["tools"]])
    self.assertIn("does not take images", json.dumps(retry["messages"][-1]))
    self.assertFalse(agent.view)

  async def test_compaction_cuts_old_images(self):
    agent = self.agent()
    url = "data:image/png;base64," + base64.b64encode(self.image).decode()
    agent.messages = [
        {"role": "system", "content": "synthetic system prompt"},
        {"role": "user", "content": "synthetic task for Example Co"},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "[view_image drawing.png]"},
                {"type": "image_url", "image_url": {"url": url}},
            ],
        },
    ]
    for n in range(20):
      agent.messages.append({
          "role": "assistant",
          "content": f"turn {n} " + "x" * 4000,
          "tool_calls": [{
              "id": f"c{n}",
              "type": "function",
              "function": {"name": "bash", "arguments": '{"command": "true"}'},
          }],
      })
      agent.messages.append({"role": "tool", "tool_call_id": f"c{n}", "content": "ok"})
    self.assertEqual(agent.prompt_fields()["images"], 258)
    self.assertTrue(agent.cut_old(100))
    self.assertEqual(images_in(agent.messages), [])
    self.assertIn("image removed", agent.messages[2]["content"])


if __name__ == "__main__":
  unittest.main()
