"""The work no feature holds has a home: a Hardening swimlane per careen fairway, a Project-wide swimlane for
what names no slice or feature, and on a feature's own window a slim banner when a stream that works it is
parked as a whole. Each is drawn only while something in it is open.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import checkout_packages  # noqa: F401

from slipwai.feature_fold import Feature
from slipwai.feature_scope import banner_html
from slipwai.feature_swimlanes import hardening, project_wide
from slipwai.on_you import waiting

ROWS = [{"fairway": "intake", "slice": "S42", "what": "Retry is unbounded", "key": "careen:intake:a"},
        {"fairway": "intake", "slice": "S47", "what": "Log the bounce", "key": "careen:intake:b"}]


class HardeningTest(unittest.TestCase):
    def test_a_careen_fairway_with_open_rows_has_a_swimlane_saying_how_many(self) -> None:
        found = hardening(ROWS, {})
        self.assertEqual(list(found), ["work-hardening-intake"])
        self.assertIn("Hardening · intake", found["work-hardening-intake"])
        self.assertIn("2 open", found["work-hardening-intake"])
        self.assertIn("its careen slice has not started", found["work-hardening-intake"])

    def test_a_careen_slice_at_work_is_drawn_while_it_works_whatever_is_open(self) -> None:
        self.assertIn("work-hardening-modelling", hardening([], {"modelling": "working"}))

    def test_nothing_open_and_its_slice_merged_draws_nothing(self) -> None:
        self.assertEqual(hardening([], {"intake": "merged"}), {})

    def test_rows_stowed_after_its_careen_merged_say_nothing_works_them(self) -> None:
        """The careen runs once per fairway; the captain never offers a merged careen again."""
        self.assertIn("nothing works rows stowed since", hardening(ROWS, {"intake": "merged"})["work-hardening-intake"])


class ProjectWideTest(unittest.TestCase):
    INBOX = [{"kind": "parked", "fairway": "intake", "slice": "", "what": "the decision ceiling", "t": "1"},
             {"kind": "told", "fairway": "intake", "slice": "", "what": "a note about nothing in particular", "t": "2"},
             {"kind": "parked", "fairway": "intake", "slice": "S42", "what": "which mailer?", "t": "3"},
             {"kind": "told", "fairway": "intake", "slice": "", "feature": "003-usable", "what": "about 003", "t": "4"},
             {"kind": "parked", "fairway": "modelling", "slice": "", "what": "limit", "paused": "yes", "t": "5"}]

    def test_it_holds_stream_level_parks_and_notes_that_name_nothing(self) -> None:
        html = project_wide(self.INBOX)
        self.assertIn("the decision ceiling", html)
        self.assertIn("a note about nothing in particular", html)
        self.assertNotIn("which mailer?", html, "a slice's park is its feature's")
        self.assertNotIn("about 003", html, "a note that names its feature is that feature's")
        self.assertNotIn("limit", html, "a pause lifts by itself and waits on nobody")
        self.assertIn("2 open", html)

    def test_it_is_drawn_only_while_something_in_it_is_open(self) -> None:
        self.assertEqual(project_wide(self.INBOX[2:4]), "")

    def test_a_stream_parked_as_a_whole_is_in_the_all_features_waiting_total(self) -> None:
        fleet = {"groups": [{"what": "the decision ceiling", "parks": [{"slice": "", "fairway": "intake"}]}],
                 "inbox": []}
        found = waiting(SimpleNamespace(root=Path(tempfile.mkdtemp()), fitting=None), fleet, {}, [])
        self.assertEqual(found["count"], 1)
        self.assertIn("The intake stream", found["text"])


class BannerTest(unittest.TestCase):
    FEATURE = Feature("003-usable", "F003", "building", ("S112", "S113"), 1)
    FAIRWAYS = {"S112": "intake", "S113": "modelling"}

    def test_a_stream_that_works_the_feature_parked_as_a_whole_is_said_on_its_window(self) -> None:
        inbox = [{"kind": "parked", "fairway": "modelling", "slice": "", "what": "trunk is red"}]
        html = banner_html(self.FEATURE, inbox, self.FAIRWAYS, {"S112"})
        self.assertIn("The modelling stream, which works this feature, is parked: trunk is red", html)
        self.assertIn('href="#from-streams"', html)

    def test_a_stream_whose_slices_of_it_are_done_or_another_feature_s_stream_says_nothing(self) -> None:
        inbox = [{"kind": "parked", "fairway": "intake", "slice": "", "what": "ceiling"},
                 {"kind": "parked", "fairway": "billing", "slice": "", "what": "elsewhere"}]
        self.assertEqual(banner_html(self.FEATURE, inbox, self.FAIRWAYS, {"S112"}), "")

    def test_a_park_of_one_slice_is_its_card_s_and_not_a_banner(self) -> None:
        inbox = [{"kind": "parked", "fairway": "modelling", "slice": "S113", "what": "a question"}]
        self.assertEqual(banner_html(self.FEATURE, inbox, self.FAIRWAYS, set()), "")


if __name__ == "__main__":
    unittest.main()
