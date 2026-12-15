"""A stage's branch trunk's gate refused is mended and handed on again, with nobody pressing.

One project's second feature was assessed on a branch the gate refused for one rendered file. Nothing looked
again: the feature was on that branch and nowhere else, and its owner noticed when a control left the board.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any

import checkout_packages  # noqa: F401
from test_landing import Harbour, run

from slipwai import logs
from slipwai.trunk_card import unlanded_band

BRANCH = "assess/trail-scenery"
STALE = ("the full gate failed on assess/trail-scenery rebased onto origin/main: make: *** [check-rendered] Error 1 "
         "— it said: specs/002/decisions.md: edited by hand, or a record changed since it was folded | "
         "Run: make decisions")


class RepairTest(Harbour):
    def setUp(self) -> None:
        super().setUp()
        (self.root / "Makefile").write_text("verify:\n\t@echo ok\ndecisions:\n\t@echo rendered > decisions.md\n",
                                            encoding="utf-8")
        run(self.root, "add", "Makefile")
        run(self.root, "commit", "-q", "-m", "a render target")
        run(self.root, "push", "-q", "origin", "main")
        run(self.root, "switch", "-q", "-c", BRANCH)
        (self.root / "spec.md").write_text("# The second feature\n", encoding="utf-8")
        run(self.root, "add", "spec.md")
        run(self.root, "commit", "-q", "-m", "Assess trail scenery")
        run(self.root, "switch", "-q", "main")
        self.harbour = logs.harbour_path(self.root, "m1")
        self.harbour.parent.mkdir(parents=True, exist_ok=True)
        self.repair: Any = self.load("landing_repair")

    def said(self, kind: str, branch: str = BRANCH, t: str = "2026-12-15T12:39:59Z", **more: str) -> None:
        with self.harbour.open("a", encoding="utf-8") as handle:
            handle.write(logs.Entry(kind, {"branch": branch, **more}, t=t).line())

    def state(self) -> dict:
        return json.loads((logs.run_dir(self.root) / "landing-repair.json").read_text(encoding="utf-8"))[BRANCH]

    def queued(self) -> list[str]:
        return sorted(json.loads(one.read_text(encoding="utf-8"))["branch"]
                      for one in (logs.run_dir(self.root) / "landing").glob("*.json"))

    def test_a_render_the_gate_named_is_run_and_the_branch_handed_on_with_no_session(self) -> None:
        self.said("land-refused", why=STALE)
        self.assertEqual(self.repair.due()[0], BRANCH)
        self.repair.session = lambda asked, where: self.fail("a render needs no session")
        self.assertEqual(self.repair.repair(), 0)
        self.assertEqual(run(self.root, "show", f"{BRANCH}:decisions.md"), "rendered")
        self.assertIn("as the gate asked", run(self.root, "log", "-1", "--format=%s", BRANCH))
        self.assertEqual(self.queued(), [BRANCH])
        self.assertEqual((self.state()["at"], self.state()["tries"]), ("handed", 1))
        self.assertEqual(run(self.root, "branch", "--show-current"), "main", "the person's checkout never moved")
        self.assertEqual(self.repair.due(), ("", ""), "handed on: the harbourmaster's answer is waited for")

    def test_anything_else_is_a_session_told_what_the_gate_said_and_what_it_commits_is_handed_on(self) -> None:
        self.said("land-refused", why="the full gate failed: check-surfaces: two slices state one surface")
        asked: list[str] = []

        def session(words: str, where: Path) -> int:
            asked.append(words)
            (where / "fixed.md").write_text("fixed\n", encoding="utf-8")
            run(where, "add", "fixed.md")
            run(where, "commit", "-q", "-m", "Mend the surfaces")
            return 0
        self.repair.session = session
        self.assertEqual(self.repair.repair(), 0)
        self.assertIn("two slices state one surface", asked[0])
        self.assertIn("Never edit a gate", asked[0])
        self.assertEqual(self.queued(), [BRANCH])

    def test_a_session_that_commits_nothing_hands_nothing_on_and_two_tries_are_all_it_gets(self) -> None:
        self.said("land-refused", why="the full gate failed: a person has to approve the drawing")
        self.repair.session = lambda asked, where: 0
        self.assertEqual(self.repair.repair(), 1)
        self.assertEqual(self.queued(), [])
        self.assertEqual(self.state()["at"], "waiting")
        self.assertEqual(self.repair.repair(), 1)
        self.assertEqual((self.state()["at"], self.state()["tries"]), ("left", 2))
        self.assertEqual(self.repair.due(), ("", ""), "its tries are spent: it is a person's now")
        self.assertIn("committed nothing", self.state()["why"])

    def test_a_branch_refused_again_after_its_mend_is_mended_again_and_one_that_landed_is_left_alone(self) -> None:
        self.said("land-refused", why=STALE)
        self.repair.repair()
        self.said("land-refused", why="the full gate failed: something else", t="2099-01-01T00:00:00Z")
        self.assertEqual(self.repair.due()[0], BRANCH)
        self.said("landed", commit="c0ffee00", t="2099-01-01T00:00:01Z")
        self.assertEqual(self.repair.due(), ("", ""))

    def test_a_branch_the_planner_carries_or_one_that_is_gone_is_not_taken(self) -> None:
        self.said("land-refused", why=STALE)
        (logs.run_dir(self.root) / "more-work.json").write_text(json.dumps({"idea": {"branch": BRANCH}}),
                                                                 encoding="utf-8")
        self.assertEqual(self.repair.due(), ("", ""), "the planner mends its own")
        (logs.run_dir(self.root) / "more-work.json").unlink()
        self.said("land-refused", branch="draft/gone", why=STALE)
        self.assertEqual(self.repair.due()[0], BRANCH, "a branch that is not here is passed over")

    def test_the_board_says_it_is_being_mended_and_offers_the_button_only_once_it_is_left(self) -> None:
        refused = [{"branch": BRANCH, "why": STALE}]
        working = unlanded_band({"unlanded": refused, "mends": {BRANCH: {"at": "handed", "tries": 1}}})
        self.assertIn("being mended · try 1", working)
        self.assertNotIn("Land it again", working)
        left = unlanded_band({"unlanded": refused, "mends": {BRANCH: {"at": "left", "tries": 2}}})
        self.assertIn("Land it again", left)
        self.assertIn("Land it again", unlanded_band({"unlanded": refused}), "a project with no mend to send")


if __name__ == "__main__":
    unittest.main()
