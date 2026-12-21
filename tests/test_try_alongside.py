"""What runs beside the apps for the stories: the processes a project declares, and nothing it did not.

recap's stories connect to an Audiobookshelf server, and the project's stub for one was started by hand from a
quickstart or nowhere, so six stories answered `serverUnreachable` on every Try it.
"""
from __future__ import annotations

import importlib.util
import json
import os
import socket
import tempfile
import unittest
import urllib.request
from pathlib import Path
from typing import Any

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT

SCRIPT = TOOLKIT_ROOT / "scripts/agents/try_it.py"


def load() -> Any:
    spec = importlib.util.spec_from_file_location("try_it_alongside", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AlongsideTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.module = load()

    def declare(self, body: object) -> None:
        path = self.root / self.module.ALONGSIDE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(body), encoding="utf-8")

    def test_a_project_that_declares_nothing_runs_nothing_beside_its_apps(self) -> None:
        self.assertEqual(self.module.alongside(self.root), [])

    def test_each_declared_process_is_kept_with_its_command_and_where_it_answers(self) -> None:
        stub = {"name": "audiobookshelf-stub", "run": ["npx", "tsx", "stub.ts", "--port", "13378"],
                "answers": "http://127.0.0.1:13378/status"}
        self.declare([stub])
        self.assertEqual(self.module.alongside(self.root), [stub])

    def test_an_entry_with_no_name_or_no_command_is_left_out_rather_than_run(self) -> None:
        self.declare([{"run": ["true"]}, {"name": "x", "run": "a string, not an argv"}, {"name": "y", "run": []}])
        self.assertEqual(self.module.alongside(self.root), [])

    def test_a_file_that_is_not_a_list_runs_nothing(self) -> None:
        self.declare({"name": "x", "run": ["true"]})
        self.assertEqual(self.module.alongside(self.root), [])


class InFrontTest(unittest.TestCase):
    """What a deployment target puts between the browser and the app, tried on the board as it will be there."""

    SERVES = """import http.server, json, sys
if "--environment" in sys.argv: print(json.dumps({"APP_FRONT": "on"})); sys.exit()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(sys.argv[4].encode())
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", int(sys.argv[2])), H).serve_forever()
"""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.module = load()
        self.module.HOME = self.root / "home"
        self.module.HOME.mkdir()
        self.module.STATE = self.module.HOME / "state.json"
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            self.port = free.getsockname()[1]
        web = {"name": "web", "kind": "web", "port": self.port - self.module.offset() - self.module.IN_FRONT_STEP}
        self.module.deployables = lambda: [{"name": "api", "kind": "service", "port": 3000}, web]

    def ship(self, text: str) -> None:
        (self.root / "scripts").mkdir()
        (self.root / self.module.IN_FRONT).write_text(text, encoding="utf-8")

    def test_a_project_with_nothing_in_front_is_opened_as_it_was(self) -> None:
        self.assertIsNone(self.module.in_front(self.root))
        self.assertEqual(self.module.told_in_front(self.root), {})
        self.assertNotIn(self.port, self.module.ports_of(self.root))

    def test_what_stands_in_front_is_started_told_where_the_app_is_and_stopped_with_it(self) -> None:
        self.ship(self.SERVES)
        self.assertEqual(self.module.in_front(self.root), self.port)
        self.assertIn(self.port, self.module.ports_of(self.root), "so a port somebody else holds is said")
        self.assertEqual(self.module.told_in_front(self.root), {"APP_FRONT": "on"})
        state: dict = {"pids": {"web": 1}}
        self.module.start_in_front(self.root, dict(os.environ), state)
        self.addCleanup(self.module.end_tree, state["pids"]["in-front"], True)
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as answer:
            self.assertEqual(answer.read().decode(), f"http://localhost:{self.port - self.module.IN_FRONT_STEP}")
        self.assertEqual(set(state["pids"]), {"web", "in-front"}, "recorded beside the apps, which is what a stop ends")

    def test_one_that_does_not_start_says_what_it_said(self) -> None:
        self.ship("import sys; sys.exit('no such person')")
        with self.assertRaisesRegex(RuntimeError, "no such person"):
            self.module.start_in_front(self.root, dict(os.environ), {})
        with self.assertRaisesRegex(RuntimeError, "did not print one JSON object"):
            self.module.told_in_front(self.root)


if __name__ == "__main__":
    unittest.main()
