"""A Gitea the forge suites serve on `127.0.0.1`, and a project whose `origin` is on it.

moustache-rating-app's case, built so a suite can press Cast off on it: a Gitea remote, a token, and no
repository. The stand-in answers the probe (`/api/v1/version`), says whether `me/demo` is there, and makes
it — as a bare repository that the remote's URL is rewritten to, so `git push` lands somewhere real — when
`/user/repos` is posted to. A `gh` on `PATH` records every call, so a suite can say it was never run.
"""
from __future__ import annotations

import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from slipwai import loaded_forges, trunk_remote

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "forges" / "gitea"
IDENTITY = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@local", "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@local"}


class Gitea(http.server.ThreadingHTTPServer):
    """The server, holding what it was asked and where the repository is made."""

    def __init__(self, bare: Path) -> None:
        super().__init__(("127.0.0.1", 0), Answer)
        self.bare = bare
        self.asked: list[tuple[str, str, str, Any]] = []

    @property
    def origin(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}"


class Answer(http.server.BaseHTTPRequestHandler):
    server: Gitea

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 — the base class's name
        """Quiet: a suite's output is its verdicts."""

    def reply(self, status: int, body: object) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802 — the name http.server calls
        self.server.asked.append(("GET", self.path, self.headers.get("Authorization", ""), None))
        if self.path == "/api/v1/version":
            self.reply(200, {"version": "1.27.3"})
        elif self.path == "/api/v1/repos/me/demo":
            self.reply(200 if self.server.bare.exists() else 404, {})
        else:
            self.reply(404, {})

    def do_POST(self) -> None:  # noqa: N802 — the name http.server calls
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        self.server.asked.append(("POST", self.path, self.headers.get("Authorization", ""), body))
        if self.path != "/api/v1/user/repos" or not self.headers.get("Authorization"):
            self.reply(404, {})
            return
        subprocess.run(["git", "init", "--quiet", "--bare", "--initial-branch=main", str(self.server.bare)],
                       check=True)
        self.reply(201, {"full_name": "me/demo"})


class Project(unittest.TestCase):
    """A committed project with a `project.json`, a package directory, a stand-in Gitea and a recording `gh`."""

    def setUp(self) -> None:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        home = Path(held.name)
        self.root, self.bare, self.packages, self.bin = (home / "demo", home / "forge.git", home / "packages",
                                                         home / "bin")
        for folder in (self.root, self.packages, self.bin):
            folder.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        (self.root / "project.json").write_text('{\n  "name": "demo",\n  "target": "none"\n}\n', encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", "scaffold")
        self.gitea = Gitea(self.bare)
        threading.Thread(target=self.gitea.serve_forever, daemon=True).start()
        self.addCleanup(self.gitea.server_close)
        self.addCleanup(self.gitea.shutdown)
        self.url = f"{self.gitea.origin}/me/demo"
        self.git("config", f"url.{self.bare}.insteadOf", self.url)
        self.gh_calls = home / "gh-calls"
        gh = self.bin / "gh"
        gh.write_text(f"#!/bin/sh\necho \"$@\" >> '{self.gh_calls}'\nexit 1\n", encoding="utf-8")
        gh.chmod(0o755)
        self.env = {**os.environ, **IDENTITY, "GITEA_TOKEN": "t0ken",
                    "PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"}
        for module in (trunk_remote, loaded_forges):
            patched = mock.patch.object(module, "login_environment", side_effect=lambda **_: self.env)
            patched.start()
            self.addCleanup(patched.stop)
        variable = mock.patch.dict(os.environ, {"SLIPWAI_LANGUAGES": str(self.packages)})
        variable.start()
        self.addCleanup(variable.stop)

    def install_gitea(self) -> None:
        """The stand-in's forge package, as `slipwai forge install` would leave it."""
        shutil.copytree(FIXTURE, self.packages / "gitea", ignore=shutil.ignore_patterns("__pycache__"))

    def git(self, *argv: str, where: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@local", *argv],
                              cwd=where or self.root, capture_output=True, text=True, check=False)

    def posted(self) -> list[Any]:
        return [body for method, _path, _token, body in self.gitea.asked if method == "POST"]

    def assert_no_gh(self) -> None:
        self.assertFalse(self.gh_calls.exists(), "gh was run for a remote that is not on GitHub")

    def recorded(self) -> dict:
        return json.loads((self.root / "project.json").read_text(encoding="utf-8"))
