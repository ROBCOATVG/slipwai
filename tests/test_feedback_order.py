"""A person says one piece of feedback is to be built before another, and it is.

One project's owner sent one message that became four records, and said the redrawn character came first.
Nothing could carry that: the records were planned in the order of their folders' names.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import checkout_packages  # noqa: F401

from slipwai import agent_routes, feature_stages, stage_talk


class OrderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "specs/quest").mkdir(parents=True)
        (self.root / "specs/quest/spec.md").write_text("# Quest\n", encoding="utf-8")
        (self.root / "docs/feedback").mkdir(parents=True)

    def idea(self, slug: str, number: str, after: str = "") -> Path:
        folder = self.root / "docs/intake" / slug
        folder.mkdir(parents=True)
        (folder / "extends").write_text("quest\n", encoding="utf-8")
        (folder / "feedback").write_text(f"{number}\n", encoding="utf-8")
        if after:
            (folder / "after").write_text(f"{after}\n", encoding="utf-8")
        return folder

    def test_ideas_are_taken_in_the_order_of_their_names_where_nobody_asked_for_another(self) -> None:
        self.idea("battle-hero", "0004")
        self.idea("redraw-hero", "0006")
        self.assertEqual(feature_stages.extension_in_hand(self.root), ("quest", "battle-hero"))

    def test_an_idea_planned_after_another_waits_for_that_one(self) -> None:
        first = self.idea("battle-hero", "0004", after="0006")
        self.idea("redraw-hero", "0006")
        self.assertEqual(feature_stages.extension_in_hand(self.root), ("quest", "redraw-hero"))
        self.assertEqual(feature_stages.waits_on(self.root, first), "redraw-hero")

    def test_it_waits_while_the_one_before_it_is_neither_confirmed_nor_dropped(self) -> None:
        first = self.idea("battle-hero", "0004", after="0006")
        record = self.root / "docs/feedback/0006-redraw.md"
        record.write_text("---\nsaid: 2026-12-15T09:58:47Z\nroute: defect\n---\nRedraw the hero.\n", encoding="utf-8")
        self.assertEqual(feature_stages.waits_on(self.root, first), "feedback 0006")
        record.write_text("---\nsaid: 2026-12-15T09:58:47Z\ndropped: 2026-12-15T10:20:00Z\n---\nRedraw.\n",
                          encoding="utf-8")
        self.assertEqual(feature_stages.waits_on(self.root, first), "", "a dropped one holds nothing behind it")

    def test_an_order_that_names_nothing_here_or_goes_in_a_circle_cannot_stop_the_work(self) -> None:
        self.idea("battle-hero", "0004", after="0006")
        self.assertEqual(feature_stages.extension_in_hand(self.root), ("quest", "battle-hero"), "0006 is nowhere")
        self.idea("redraw-hero", "0006", after="0004")
        self.assertEqual(feature_stages.extension_in_hand(self.root), ("quest", "battle-hero"),
                         "each waits on the other: the earliest goes")


class ReaderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.sent: list[tuple] = []
        self.board = SimpleNamespace(root=self.root, fitting=None, send=lambda *said: self.sent.append(said))

    def test_with_nothing_read_yet_there_is_no_reader_and_it_says_so(self) -> None:
        (self.root / ".gitignore").write_text(".slipwai/run/\n", encoding="utf-8")
        self.assertTrue(agent_routes.route_post(self.board, "/feedback/say", {"message": "do the redesign first"}))
        self.assertEqual(self.sent[0][0], 400)
        self.assertIn("send feedback first", self.sent[0][1])
        agent_routes.route_post(self.board, "/feedback/say", {"message": "  "})
        self.assertIn("say something first", self.sent[1][1])
        self.assertFalse(agent_routes.route_post(self.board, "/feedback/elsewhere", {}))

    def test_what_is_said_to_the_reader_holds_no_build(self) -> None:
        for command in ("triage", "mockups"):
            stage_talk.hold(self.root, command)
        self.assertEqual(stage_talk.held(self.root), ["mockups"])


if __name__ == "__main__":
    unittest.main()
