"""A storyboard turned down, drawn again from the board: told why, held to having changed something, and its old
verdicts put aside. The stand-in agent changes every page where its prompt's first line says `repaint`, which is the
name the feature that is redrawn has here, and nothing otherwise."""
from __future__ import annotations

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import board_settings, redraw, stage_session
from slipwai.board_settings import Launch
from slipwai.init_run import Fitting, draw
from slipwai.passage import disapproved, record_verdict

AGENT = Path(__file__).resolve().parent / "fixtures" / "acp_agent.py"
STAND_IN = Launch("stand-in", "Stand-in", (sys.executable, str(AGENT)), "a script")


class RedrawTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        for patched in (mock.patch.object(board_settings, "SETTINGS", self.root / "board.json"),
                        mock.patch.object(stage_session, "launchable", return_value=STAND_IN)):
            patched.start()
            self.addCleanup(patched.stop)

    def feature(self, name: str) -> Path:
        home = self.root / "specs" / name / "mockups"
        home.mkdir(parents=True)
        (home.parent / "spec.md").write_text("# Feed\n", encoding="utf-8")
        (home / "feed.html").write_text("<title>Feed</title><h2>Empty</h2><h2>Full</h2>", encoding="utf-8")
        (home / "storyboard.html").write_text("<title>Storyboard</title>", encoding="utf-8")
        return home

    def ended(self, fitting: Fitting) -> dict:
        until = time.monotonic() + 40
        while time.monotonic() < until:
            if (said := fitting.said())["done"]:
                return said
            time.sleep(0.05)
        self.fail("the drawing never ended")

    def test_the_agent_is_told_why_and_a_redraw_waits_on_a_verdict_of_its_own(self) -> None:
        home = self.feature("repaint")
        record_verdict(self.root, "repaint", "parked", "no switcher (ever)")
        self.assertEqual(redraw.reason(self.root, "repaint"), "no switcher (ever)")
        said = self.ended(draw(self.root, None, "repaint"))
        self.assertEqual(said["code"], 0, said["lines"])
        self.assertIn("The surfaces are drawn.", " ".join(said["lines"]))
        self.assertEqual(disapproved(self.root), "", "the new drawing has no verdict yet")
        self.assertIn("no switcher (ever)", (home / "disapproved.md").read_text(encoding="utf-8"),
                      "and the old one is kept")

    def test_a_redraw_that_changed_nothing_is_asked_again_and_then_said_to_have_failed(self) -> None:
        """colleague-feed's was called drawn four seconds after it was turned down, with nothing changed."""
        self.feature("feed")
        record_verdict(self.root, "feed", "parked", "needs a login")
        said = self.ended(draw(self.root, None, "feed"))
        self.assertEqual(said["code"], 1)
        lines = " ".join(said["lines"])
        self.assertIn("Asking the session to carry on.", lines)
        self.assertIn("so the disapproval stands", lines)
        self.assertEqual(disapproved(self.root), "feed", "so Draw the storyboard is still offered")

    def test_the_reason_is_said_to_win_over_the_specification(self) -> None:
        said = redraw.words("feed", "needs a login")
        self.assertIn("> needs a login", said)
        self.assertIn("the person's reason wins", said)

    def test_a_first_drawing_is_none_of_this(self) -> None:
        self.feature("feed")
        self.assertEqual(redraw.reason(self.root, "feed"), "")
        self.assertEqual(self.ended(draw(self.root, None, "feed"))["code"], 0)
        record_verdict(self.root, "feed", "approved")
        self.assertEqual(redraw.reason(self.root, "feed"), "")
        self.assertFalse(json.loads((self.root / "board.json").read_text(encoding="utf-8")).get("models"))


if __name__ == "__main__":
    unittest.main()
