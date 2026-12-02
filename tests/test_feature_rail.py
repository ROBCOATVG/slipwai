"""The rail: All features, those in progress, and the finished behind a collapsed *Finished · n*.

Each entry is a link that changes the address, says its pill and progress, and how many things about it wait
on a person; All features counts the one list, which is more than the features' own.
"""
from __future__ import annotations

import unittest

import checkout_packages  # noqa: F401

from slipwai.feature_fold import Feature
from slipwai.feature_rail import rail_html, waiting_of

FEATURES = [Feature("001-pir", "F001", "finished", ("S1", "S2"), 2),
            Feature("002-gaps", "F002", "finished", ("S42",), 1),
            Feature("003-usable", "F003", "building", ("S112", "S113"), 1),
            Feature("send-invites", "", "captured", idea="send-invites")]


class RailTest(unittest.TestCase):
    def test_all_features_first_then_in_progress_then_the_finished_collapsed(self) -> None:
        html = rail_html(FEATURES, "all", waiting_of(FEATURES, ["S113"]), 3)
        self.assertLess(html.index("All features"), html.index("In progress"))
        self.assertLess(html.index("003-usable"), html.index("Finished · 2"))
        finished = html[html.index('<details class="rail-finished"'):]
        self.assertTrue(finished.startswith('<details class="rail-finished" data-card="rail-finished">'),
                        "collapsed while neither finished feature is in view")
        self.assertIn("001-pir", finished)
        self.assertNotIn("003-usable", finished)

    def test_each_entry_is_a_link_to_its_feature_and_the_one_in_view_is_marked(self) -> None:
        html = rail_html(FEATURES, "003-usable", {}, 0)
        self.assertIn('href="/voyage?feature=003-usable" aria-current="page"', html)
        self.assertIn('href="/voyage?feature=all"><span', html, "All features is not the one in view")
        self.assertIn('href="/voyage?feature=all#tab-next"', html, "an idea links to where it is being shaped")

    def test_a_finished_feature_in_view_opens_the_finished_list(self) -> None:
        self.assertIn('data-card="rail-finished" open', rail_html(FEATURES, "001-pir", {}, 0))

    def test_waiting_is_counted_per_feature_and_all_features_counts_the_one_list(self) -> None:
        waits = waiting_of(FEATURES, ["S113", "S900"])
        self.assertEqual(waits["003-usable"], 1)
        self.assertEqual(waits["001-pir"], 0)
        html = rail_html(FEATURES, "all", waits, 4)
        self.assertIn("<b>All features</b><span class=\"waits\">4 waiting</span>", html,
                      "what names no feature still counts on All features")
        self.assertIn('<span class="waits">1 waiting</span>', html)

    def test_the_pill_and_progress_are_on_each_entry(self) -> None:
        html = rail_html(FEATURES, "all", {}, 0)
        self.assertIn('<span class="pill building">Building</span>', html)
        self.assertIn("1/2", html)

    def test_never_the_retired_words(self) -> None:
        html = rail_html(FEATURES, "all", {}, 0).lower()
        for word in (" lane", "fold"):
            self.assertNotIn(word, html)


if __name__ == "__main__":
    unittest.main()
