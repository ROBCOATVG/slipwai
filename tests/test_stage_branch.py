"""A stage the board runs itself is on a branch of its own, and that branch is handed on when it ends.

One project's planning session, run from the board, found itself on trunk, made a branch itself, committed the
chart there, was refused the push and told its owner to run a script. The checkout stayed on that branch, and
the next migration was committed there.
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest

import checkout_packages  # noqa: F401
from test_landing import Harbour, run

from slipwai import stage_branch
from slipwai.logs import run_dir


class BesideTest(Harbour):
    def setUp(self) -> None:
        super().setUp()
        # A harbourmaster is running: the case where a commit on local trunk is one nothing brings forward.
        self.keeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        self.addCleanup(self.keeper.kill)
        running = run_dir(self.root) / "running"
        running.mkdir(parents=True, exist_ok=True)
        (running / "harbourmaster.pid").write_text(f"{self.keeper.pid}\n", encoding="utf-8")
        self.said: list[str] = []

    def commit(self, name: str) -> None:
        (self.root / name).write_text("charted\n", encoding="utf-8")
        run(self.root, "add", "--", name)
        run(self.root, "commit", "-q", "-m", f"Chart {name}")

    def queued(self) -> list[str]:
        return sorted(json.loads(one.read_text(encoding="utf-8"))["branch"]
                      for one in (run_dir(self.root) / "landing").glob("*.json"))

    def test_what_the_session_commits_is_on_the_stage_s_branch_pushed_queued_and_the_checkout_is_back(self) -> None:
        main = run(self.root, "rev-parse", "main")

        def session() -> int:
            self.assertEqual(run(self.root, "branch", "--show-current"), "launch/trail-scenery")
            self.commit("chart.yaml")
            return 0
        self.assertEqual(stage_branch.beside(self.root, "launch", "trail-scenery", self.said.append, session), 0)
        self.assertEqual(run(self.root, "branch", "--show-current"), "main")
        self.assertEqual(run(self.root, "rev-parse", "main"), main, "local trunk is as it was")
        self.assertEqual(self.queued(), ["launch/trail-scenery"])
        self.assertTrue(run(self.root, "ls-remote", "origin", "refs/heads/launch/trail-scenery"))
        self.assertIn("queued for the harbourmaster", self.said[0])

    def test_a_branch_the_session_made_for_itself_is_the_one_handed_on(self) -> None:
        """What happened: the session switched to a branch of its own making, and nothing knew of it."""
        def session() -> int:
            run(self.root, "switch", "-q", "-c", "launch/its-own-name")
            self.commit("chart.yaml")
            return 0
        stage_branch.beside(self.root, "launch", "trail-scenery", self.said.append, session)
        self.assertEqual(run(self.root, "branch", "--show-current"), "main")
        self.assertEqual(self.queued(), ["launch/its-own-name"])

    def test_a_session_that_fails_or_commits_nothing_still_leaves_the_checkout_on_trunk(self) -> None:
        def session() -> int:
            raise RuntimeError("the agent went away")
        with self.assertRaises(RuntimeError):
            stage_branch.beside(self.root, "assess", "an-idea", self.said.append, session)
        self.assertEqual(run(self.root, "branch", "--show-current"), "main")
        self.assertEqual(self.queued(), [])
        self.assertEqual(run(self.root, "branch", "--list", "assess/*"), "", "an empty branch is not left behind")

    def test_a_stage_that_commits_nothing_in_the_checkout_is_run_as_it_is(self) -> None:
        ran = []
        def session() -> int:
            ran.append(1)
            return 0
        stage_branch.beside(self.root, "mockups", "trail-scenery", self.said.append, session)
        self.assertEqual((ran, self.said, run(self.root, "branch", "--show-current")), ([1], [], "main"))

    def test_a_project_whose_toolkit_is_older_than_the_calls_runs_the_stage_as_before(self) -> None:
        (self.root / "scripts/agents/landing.py").unlink()
        self.assertEqual(stage_branch.beside(self.root, "launch", "trail-scenery", self.said.append, lambda: 0), 0)
        self.assertEqual(self.said, [])


if __name__ == "__main__":
    unittest.main()
