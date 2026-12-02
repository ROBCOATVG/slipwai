"""All features: tiles, a row per feature with a link from each cell to that feature's tab, and the shared
Decisions and Screens listing open features only, saying how many finished features are left out.
"""
from __future__ import annotations

import unittest

import checkout_packages  # noqa: F401

from slipwai.decision_log import Decision
from slipwai.feature_fold import Feature
from slipwai.feature_overview import by_feature, in_open, left_out, overview_card

FEATURES = [Feature("001-pir", "F001", "finished", ("S1",), 1),
            Feature("003-usable", "F003", "building", ("S112", "S113"), 1)]


def decision(key: str, feature: str, confidence: str = "low", read: bool = False) -> Decision:
    return Decision(key, key[-2:], f"Which way {key}?", "d", "2026-11-20T09:00:00Z", feature=feature, read=read,
                    parts={"Confidence": confidence})


class OverviewTest(unittest.TestCase):
    def test_the_tiles_count_what_waits_works_and_is_worth_an_eye_in_open_features(self) -> None:
        html = overview_card(FEATURES, [decision("deck:a:01", "003-usable"), decision("deck:a:02", "001-pir")],
                             {"003-usable": 2}, 5, 1, {"003-usable": 4})
        self.assertIn("<b>5</b><span>waiting on you</span>", html)
        self.assertIn("<b>1</b><span>working now</span>", html)
        self.assertIn("<b>1</b><span>decisions worth your eye</span>", html, "a finished feature's are left out")
        self.assertIn("<b>1</b><span>features in progress</span>", html)

    def test_each_cell_of_a_feature_s_row_links_to_its_tab(self) -> None:
        html = overview_card(FEATURES, [], {}, 0, 0, {"003-usable": 4})
        self.assertIn('href="/voyage?feature=003-usable#tab-work"><b>003-usable</b>', html)
        self.assertIn('href="/voyage?feature=003-usable#tab-screens">4</a>', html)
        self.assertIn('href="/voyage?feature=001-pir#tab-decisions">', html)


class SharedViewsTest(unittest.TestCase):
    def test_all_features_lists_the_open_features_decisions_grouped_and_says_what_is_left_out(self) -> None:
        found = [decision("deck:a:01", "003-usable"), decision("deck:a:02", "001-pir"), decision("md:D03", "")]
        keep = in_open(FEATURES)
        shown = [one for one in found if keep(one)]
        self.assertEqual([one.key for one in shown], ["deck:a:01", "md:D03"],
                         "a decision no feature owns is still shown")
        html = by_feature(FEATURES)(shown)
        self.assertIn('<h3 class="part">003-usable</h3>', html)
        self.assertNotIn("001-pir</h3>", html)
        self.assertIn("1 finished feature left out of Decisions", html)

    def test_nothing_is_said_left_out_where_nothing_is_finished(self) -> None:
        self.assertEqual(left_out([FEATURES[1]], "Screens"), "")


if __name__ == "__main__":
    unittest.main()
