"""The All features Work tab: one swimlane per feature, each a band of its own, finished ones a single line.

On the served board: the swimlanes are bands the poll sends with the same signatures the page was drawn with,
a new feature changes what the page is made of (a reload, once), and an untouched swimlane is not swapped.
"""
from __future__ import annotations

import json
import re
import unittest
from unittest import mock

import checkout_packages  # noqa: F401
from board_fixture import BoardTest

from slipwai.feature_fold import Feature
from slipwai.feature_swimlanes import band_name, swimlane_html, swimlanes

FIRST, FURTHER = "001-first", "002-further"


def row(slice_id: str, feature: str, state: str) -> dict[str, str]:
    return {"slice": slice_id, "feature": feature, "state": state, "title": "", "fairway": "ORD", "why": "",
            "clearance": "running"}


class SwimlaneTest(unittest.TestCase):
    def test_a_feature_in_progress_holds_its_five_columns_and_is_sent_closed(self) -> None:
        html = swimlane_html(Feature(FURTHER, "F002", "building", ("S45", "S46"), 1),
                             [row("S45", FURTHER, "done"), row("S46", FURTHER, "waiting")], {"S46"}, 1)
        self.assertTrue(html.startswith(f'<details class="swimlane building" data-card="swimlane-{FURTHER}"'))
        self.assertNotIn(" open", html.split(">", 1)[0], "the script opens it, so a swap keeps a person's choice")
        self.assertIn('data-going="1"', html)
        self.assertIn("Waiting on you · 1", html)
        self.assertIn("Done · 1", html)
        self.assertNotIn('id="col-', html, "the one Work tab's ids are not repeated per swimlane")

    def test_a_finished_feature_is_one_line_with_a_link(self) -> None:
        html = swimlane_html(Feature(FIRST, "F001", "finished", ("S1",), 1), [row("S1", FIRST, "done")], set(), 0)
        self.assertTrue(html.startswith('<div class="swimlane finished"'))
        self.assertNotIn("columns", html)
        self.assertIn(f'href="/voyage?feature={FIRST}#tab-work"', html)

    def test_each_feature_is_its_own_band_and_an_idea_has_none(self) -> None:
        lanes = swimlanes([Feature(FIRST, "F001", "building", ("S1",)), Feature("an-idea", "", "captured", idea="x")],
                          [row("S1", FIRST, "todo")], set(), {})
        self.assertEqual(list(lanes), [band_name(FIRST)])


def answer(root, feature: str = "") -> tuple[str, dict, str]:
    return feature, {"v": 1, "states": {"S1": {"state": "done", "why": "", "feature": FIRST},
                                        "S45": {"state": "preparation-ready", "why": "", "feature": FURTHER}}}, ""


class AllFeaturesPageTest(BoardTest):
    def setUp(self) -> None:
        super().setUp()
        for feature in (FIRST, FURTHER):
            (self.root / "specs" / feature).mkdir(parents=True)
            (self.root / "specs" / feature / "spec.md").write_text(f"# {feature}\n", encoding="utf-8")
        patched = mock.patch("slipwai.voyage.clearance_query", answer)
        patched.start()
        self.addCleanup(patched.stop)

    def test_every_swimlane_the_rail_and_the_overview_are_bands_drawn_as_the_poll_sends_them(self) -> None:
        page = self.get("/voyage?feature=all")[1]
        found = json.loads(self.get("/live.json?feature=all")[1])
        for name in ("rail", "overview", band_name(FIRST), band_name(FURTHER)):
            held = re.search(rf'data-band="{name}" data-said="([^"]*)"', page)
            assert held is not None, name
            self.assertEqual(held.group(1), found["bands"][name]["said"], name)
        self.assertIn('data-tab="overview"', page)
        self.assertIn("All features", found["bands"]["rail"]["html"])

    def test_a_new_feature_changes_what_the_page_is_made_of_and_an_untouched_swimlane_does_not_move(self) -> None:
        before = json.loads(self.get("/live.json?feature=all")[1])
        (self.root / "specs" / "003-third").mkdir(parents=True)
        (self.root / "specs" / "003-third" / "spec.md").write_text("# third\n", encoding="utf-8")
        after = json.loads(self.get("/live.json?feature=all")[1])
        self.assertNotEqual(before["passage"]["shape"], after["passage"]["shape"], "a new feature is a reload")
        self.assertEqual(before["bands"][band_name(FIRST)]["said"], after["bands"][band_name(FIRST)]["said"])
        self.assertIn(band_name("003-third"), after["bands"])


if __name__ == "__main__":
    unittest.main()
