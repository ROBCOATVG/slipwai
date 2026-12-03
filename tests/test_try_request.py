"""A story step's answer is read as JSON only where the service says it is JSON.

recap's CU6 fetches the first hundred bytes of a recap's speech, and Try it decoded the WAV as text: the step
failed with a codec error on an answer that was exactly the one the story asked for.
"""
from __future__ import annotations

import importlib.util
import threading
import unittest
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT

SCRIPT = TOOLKIT_ROOT / "scripts/agents/try_it.py"


def load() -> Any:
    spec = importlib.util.spec_from_file_location("try_it_request", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Answers(BaseHTTPRequestHandler):
    asked = 0
    received = b""
    kind = ""

    def do_GET(self) -> None:  # noqa: N802 — http.server's own spelling
        if self.path == "/later":
            Answers.asked += 1
            if Answers.asked < 3:
                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
        if self.path == "/speech":
            body, kind = b"RIFF\xa4\x00\x00\x00WAVEfmt ", "audio/wav"
        else:
            body, kind = b'{"state": "ready"}', "application/json; charset=utf-8"
        self.send_response(206 if self.path == "/speech" else 200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802 — http.server's own spelling
        Answers.received = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        Answers.kind = self.headers.get("Content-Type", "")
        self.send_response(201)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 — the base class's name
        """Quiet."""


CUBE = "Client,Nov-25,Dec-25\nC-001,240,250\nC-002,90,100\nTotal,330,350\n£'000\n"


class BodyTest(unittest.TestCase):
    """A step's body reaches the service as the story wrote it: a file as its bytes, an object as JSON.

    manda's S141 uploaded a CSV sales cube as `application/octet-stream` and the app was sent one quoted line,
    so the cube read as no grid at all and the story could never seed green."""

    def setUp(self) -> None:
        self.module = load()
        self.server = HTTPServer(("127.0.0.1", 0), Answers)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def sent(self, body: object, headers: dict | None = None) -> bytes:
        self.module.request("POST", f"{self.base}/documents", body, headers=headers)
        return Answers.received

    def test_a_file_under_a_content_type_that_is_not_json_arrives_byte_for_byte(self) -> None:
        for kind in ("application/octet-stream", "text/csv", "text/csv; charset=utf-8"):
            with self.subTest(kind=kind):
                self.assertEqual(self.sent(CUBE, {"Content-Type": kind}), CUBE.encode("utf-8"))
                self.assertEqual(Answers.kind, kind)

    def test_the_header_is_found_whatever_its_case(self) -> None:
        self.assertEqual(self.sent(CUBE, {"content-type": "text/csv"}), CUBE.encode("utf-8"))

    def test_an_object_is_still_sent_as_json(self) -> None:
        self.assertEqual(self.sent({"stage": "full"}), b'{"stage": "full"}')
        self.assertEqual(Answers.kind, "application/json")

    def test_a_string_with_no_content_type_or_a_json_one_is_still_a_json_string(self) -> None:
        self.assertEqual(self.sent("go"), b'"go"')
        self.assertEqual(self.sent("go", {"Content-Type": "application/merge-patch+json"}), b'"go"')


class RequestTest(unittest.TestCase):
    def setUp(self) -> None:
        self.module = load()
        self.server = HTTPServer(("127.0.0.1", 0), Answers)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_audio_is_an_answer_with_nothing_to_keep(self) -> None:
        self.assertIsNone(self.module.request("GET", f"{self.base}/speech", headers={"Range": "bytes=0-99"}))

    def test_json_is_read_as_json(self) -> None:
        self.assertEqual(self.module.request("GET", f"{self.base}/recap"), {"state": "ready"})

    def test_a_step_that_waits_is_asked_again_until_its_worker_has_written(self) -> None:
        Answers.asked = 0
        self.assertEqual(self.module.request_within(5, "GET", f"{self.base}/later"), {"state": "ready"})
        self.assertEqual(Answers.asked, 3)

    def test_a_step_that_does_not_wait_is_asked_once(self) -> None:
        Answers.asked = 0
        with self.assertRaises(urllib.error.HTTPError) as refused:
            self.module.request_within(0, "GET", f"{self.base}/later")
        refused.exception.close()
        self.assertEqual(Answers.asked, 1)


if __name__ == "__main__":
    unittest.main()
