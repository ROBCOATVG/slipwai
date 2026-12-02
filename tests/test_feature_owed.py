"""What a built feature owes, by kind, each with the key that names its source.

Capability gates, release blockers, an unaccepted demo under `demos: person`, careen rows its slices stowed, a
park or question naming one of its slices, and its unread decisions taken with less than high confidence.
"""
from __future__ import annotations

import unittest

import checkout_packages  # noqa: F401

from slipwai.capability_rows import Capability, gates_owed, rows
from slipwai.chart_rows import Row
from slipwai.decision_log import Decision
from slipwai.feature_fold import Facts, fold

FEATURE, OTHER = "002-prd-v4-gap-closure", "003-make-manda-usable"


def facts(capabilities: list[Capability] | None, **more) -> Facts:
    rows_of = [{"slice": "S42", "feature": FEATURE, "state": "done"},
               {"slice": "S43", "feature": FEATURE, "state": "done"},
               {"slice": "S112", "feature": OTHER, "state": "done"}]
    chart = {one["slice"]: Row(one["feature"]) for one in rows_of}
    return Facts(**{"rows": rows_of, "chart": chart, "capabilities": capabilities, "specified": [FEATURE, OTHER],
                    **more})


def owed(found: Facts, name: str = FEATURE) -> list[tuple[str, str]]:
    feature = next(one for one in fold(found) if one.name == name)
    return [(one.kind, one.key) for one in feature.owed]


def decision(key: str, feature: str, confidence: str, read: bool = False) -> Decision:
    return Decision(key, "D1", "t", "d", "2026-11-20T09:00:00Z", feature=feature, read=read,
                    parts={"Confidence": confidence} if confidence else {})


class KindsTest(unittest.TestCase):
    def test_an_ungated_capability_is_owed_and_one_built_before_gating_says_so(self) -> None:
        found = facts([Capability("Workspace", ("S42",)), Capability("Email in", ("S43",))],
                      evidence={"S43"})
        feature = next(one for one in fold(found) if one.name == FEATURE)
        predates = {one.key: one.predates for one in feature.owed}
        self.assertEqual(predates, {"capability:Workspace": True, "capability:Email in": False})

    def test_a_gates_record_means_it_does_not_predate_gating(self) -> None:
        found = facts([Capability("Workspace", ("S42",))], gates_files={"Workspace"})
        self.assertFalse(fold(found)[0].owed[0].predates)

    def test_each_release_blocker_is_its_own_item(self) -> None:
        found = facts([Capability("Email in", ("S42",), gated=True, blockers=("Stand-in: Mail", "Unreached: inbox"))])
        self.assertEqual(owed(found), [("blocker", "capability:Email in#Stand-in: Mail"),
                                       ("blocker", "capability:Email in#Unreached: inbox")])

    def test_an_unaccepted_demo_is_owed_under_person_only(self) -> None:
        capability = [Capability("Email in", ("S42",), gated=True)]
        self.assertEqual(owed(facts(capability, demos="person")), [("demo", "capability:Email in")])
        self.assertEqual(owed(facts(capability, demos="hand")), [], "under hand nothing waits on a person")

    def test_a_careen_row_is_owed_by_the_feature_whose_slice_stowed_it(self) -> None:
        careen = [{"fairway": "intake", "slice": "S42", "what": "Retry is unbounded", "key": "careen:intake:a"},
                  {"fairway": "intake", "slice": "S112", "what": "Another's", "key": "careen:intake:b"}]
        self.assertEqual(owed(facts([], careen=careen)), [("careen", "careen:intake:a")])
        self.assertEqual(owed(facts([], careen=careen), OTHER), [("careen", "careen:intake:b")])

    def test_a_park_or_question_naming_its_slice_holds_it_and_a_note_does_not(self) -> None:
        inbox = [{"kind": "parked", "fairway": "intake", "t": "1", "slice": "S42", "what": "which mailer?"},
                 {"kind": "question", "fairway": "intake", "t": "2", "slice": "S43", "what": "D9"},
                 {"kind": "told", "fairway": "intake", "t": "3", "slice": "S42", "what": "a note"},
                 {"kind": "parked", "fairway": "intake", "t": "4", "slice": "", "what": "the stream's"}]
        self.assertEqual(owed(facts([], inbox=inbox)), [("held", "park:intake:1"), ("held", "park:intake:2")])

    def test_only_unread_medium_and_low_decisions_are_owed_counted_as_one_item(self) -> None:
        found = facts([], decisions=[decision("deck:a:1", FEATURE, "high"), decision("deck:a:2", FEATURE, "low"),
                                     decision("deck:a:3", FEATURE, ""), decision("deck:a:4", FEATURE, "low", True),
                                     decision("deck:a:5", OTHER, "low")])
        item = next(one for one in fold(found) if one.name == FEATURE).owed[0]
        self.assertEqual((item.kind, item.count, item.keys), ("decisions", 2, ("deck:a:2", "deck:a:3")))

    def test_a_capability_spanning_two_features_is_owed_by_each(self) -> None:
        found = facts([Capability("Shared", ("S42", "S112"))])
        self.assertEqual(owed(found), [("gates", "capability:Shared")])
        self.assertEqual(owed(found, OTHER), [("gates", "capability:Shared")])

    def test_whole_is_read_from_clearance_not_from_the_script_s_merged_lines(self) -> None:
        """manda's S112: merged in git with no `merged` line. The script says not whole; clearance says done."""
        found = facts([Capability("Email in", ("S42",), whole=False)])
        self.assertEqual(owed(found), [("gates", "capability:Email in")])

    def test_a_project_whose_script_cannot_answer_is_at_most_built(self) -> None:
        feature = next(one for one in fold(facts(None)) if one.name == FEATURE)
        self.assertEqual(feature.state, "built")
        self.assertEqual(feature.owed[0].kind, "unknown")
        self.assertIn("slipwai migrate", feature.owed[0].what)


class ReportTest(unittest.TestCase):
    def test_one_report_answers_what_the_gates_query_did(self) -> None:
        report = {"rows": [{"capability": "A", "slices": ["S1"], "whole": True, "gated": False, "accepted": False},
                           {"capability": "B", "slices": ["S2"], "whole": True, "gated": True, "accepted": False},
                           {"capability": "C", "slices": ["S3"], "whole": False, "gated": False, "accepted": False}]}
        self.assertEqual(gates_owed(report), ["A"])
        self.assertIsNone(rows({}), "no report is not an empty one")


if __name__ == "__main__":
    unittest.main()
