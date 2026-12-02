"""Each feature's state, folded from the board's one read: building, built, finished, reopened, or not yet sliced.

A manda-shaped project: one chart under the first feature holding three features' slices, the stream logs all
under the first feature, and the third feature still being built. By slices alone all three were done or
nearly so, and by the strict rule none was; two levels say what a person sees: built, and finished.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai.capability_rows import Capability
from slipwai.chart_rows import Row
from slipwai.feature_fold import Facts, facts_of, fold, tag_of
from slipwai.project.intake import Idea

FIRST, SECOND, THIRD = "001-pir-app-model-maker", "002-prd-v4-gap-closure", "003-make-manda-usable"


def row(slice_id: str, feature: str, state: str = "done") -> dict[str, str]:
    return {"slice": slice_id, "feature": feature, "state": state, "title": "", "fairway": "intake"}


def manda(**more) -> Facts:
    rows = [row("S1", FIRST), row("S2", FIRST), row("S42", SECOND), row("S112", THIRD), row("S113", THIRD, "working")]
    chart = {one["slice"]: Row(one["feature"], f"cap-{one['slice']}", "intake") for one in rows}
    capabilities = [Capability(f"cap-{one['slice']}", (one["slice"],), gated=True, accepted=True) for one in rows]
    return Facts(**{"rows": rows, "chart": chart, "capabilities": capabilities,
                    "specified": [FIRST, SECOND, THIRD], **more})


def by_name(facts: Facts) -> dict:
    return {one.name: one for one in fold(facts)}


class StateTest(unittest.TestCase):
    def test_every_slice_done_and_nothing_owed_is_finished(self) -> None:
        found = by_name(manda())
        self.assertEqual(found[FIRST].state, "finished")
        self.assertEqual((found[FIRST].done, found[FIRST].slices), (2, ("S1", "S2")))
        self.assertEqual(found[THIRD].state, "building")
        self.assertEqual(found[THIRD].done, 1)

    def test_every_slice_done_with_something_owed_is_built_and_says_how_much(self) -> None:
        facts = manda(capabilities=[Capability("cap-S42", ("S42",), gated=False)])
        second = by_name(facts)[SECOND]
        self.assertEqual(second.state, "built")
        self.assertEqual(second.pill, "Built · 1 owed")
        self.assertTrue(second.built)
        self.assertFalse(second.finished)

    def test_a_person_s_close_finishes_a_built_feature_whatever_it_owes(self) -> None:
        facts = manda(capabilities=[Capability("cap-S42", ("S42",), gated=False)],
                      records={SECOND: {"closed": "2026-12-02T10:35:04Z", "slices": ["S42"], "reopened": ""}})
        second = by_name(facts)[SECOND]
        self.assertEqual(second.state, "finished")
        self.assertEqual(len(second.owed), 1, "what it owed is still read, for the Carried over list")

    def test_a_closed_feature_given_new_slices_is_reopened_by_derivation(self) -> None:
        record = {THIRD: {"closed": "2026-12-02T10:35:04Z", "slices": ["S112"], "reopened": ""}}
        third = by_name(manda(records=record))[THIRD]
        self.assertEqual(third.state, "building")
        self.assertTrue(third.reopened)
        self.assertEqual(third.pill, "Building · Reopened")
        self.assertEqual(third.closed["closed"], "2026-12-02T10:35:04Z", "the record is kept")

    def test_a_record_marked_reopened_no_longer_closes_its_feature(self) -> None:
        facts = manda(capabilities=[Capability("cap-S42", ("S42",), gated=False)],
                      records={SECOND: {"closed": "2026-12-02T10:35:04Z", "slices": ["S42"],
                                        "reopened": "2026-12-03T09:00:00Z"}})
        second = by_name(facts)[SECOND]
        self.assertEqual((second.state, second.reopened), ("built", True))

    def test_a_feature_with_no_slice_yet_is_shaping_and_says_which_stage(self) -> None:
        found = by_name(manda(specified=[FIRST, SECOND, THIRD, "004-next"], shaping={"004-next": "model"}))
        self.assertEqual((found["004-next"].state, found["004-next"].detail), ("shaping", "model"))

    def test_a_feature_of_observed_slices_alone_is_recorded_and_finished(self) -> None:
        facts = manda(specified=[FIRST, SECOND, THIRD, "004-seen"])
        facts.chart["O1"] = Row("004-seen", "", "", observed=True)
        seen = by_name(facts)["004-seen"]
        self.assertEqual((seen.state, seen.detail), ("finished", "recorded, nothing to build"))

    def test_an_idea_is_captured_until_confirmed_then_assessing_and_a_killed_one_is_not_listed(self) -> None:
        found = by_name(manda(ideas=[Idea("send-invites", "confirm"), Idea("bulk-import", "go"),
                                     Idea("dropped", "kill"), Idea("done", "specified", THIRD)]))
        self.assertEqual(found["send-invites"].state, "captured")
        self.assertEqual(found["bulk-import"].state, "assessing")
        self.assertNotIn("dropped", found)
        self.assertNotIn("done", found, "a specified idea is its feature")

    def test_a_tag_is_the_feature_s_number(self) -> None:
        self.assertEqual(tag_of(THIRD), "F003")
        self.assertEqual(tag_of("onboarding"), "ONBO")


class SingleFeatureTest(unittest.TestCase):
    def test_a_project_with_one_feature_folds_to_one_feature(self) -> None:
        rows = [row("S1", "001-demo"), row("S2", "001-demo", "todo")]
        found = fold(Facts(rows=rows, capabilities=[], specified=["001-demo"]))
        self.assertEqual([(one.name, one.state) for one in found], [("001-demo", "building")])


class ReaderTest(unittest.TestCase):
    """The files only the fold reads: the chart, the careen, the gates records and the close record."""

    def test_the_facts_of_a_manda_shaped_tree(self) -> None:
        root = Path(tempfile.mkdtemp())
        for name in (FIRST, SECOND, THIRD):
            (root / "specs" / name).mkdir(parents=True)
            (root / "specs" / name / "spec.md").write_text("# spec\n", encoding="utf-8")
        (root / "specs" / FIRST / "chart.yaml").write_text(
            f"feature: {FIRST}\nslices:\n  S1:\n    fairway: intake\n    capability: Workspace\n"
            f"  S42:\n    fairway: intake\n    capability: Email in\n    feature: {SECOND}\n", encoding="utf-8")
        (root / "specs" / SECOND / "capabilities" / "Email in").mkdir(parents=True)
        (root / "specs" / SECOND / "capabilities" / "Email in" / "gates.md").write_text("# gates\n", encoding="utf-8")
        (root / "fairways/intake").mkdir(parents=True)
        (root / "fairways/intake/careen.md").write_text(
            "## Email in\n\n| Stowed | By slice | From | Severity | What it is | State |\n|---|---|---|---|---|---|\n"
            "| 2026-11-20 | S42 | gaps | LOW | Retry is unbounded | open |\n"
            "| 2026-11-20 | S42 | gaps | LOW | Already closed | done |\n", encoding="utf-8")
        (root / ".slipwai/logs").mkdir(parents=True)
        (root / ".slipwai/logs/features-closed.json").write_text(json.dumps({FIRST: {"closed": "t"}}),
                                                                       encoding="utf-8")
        report = {"v": 1, "demos": "person", "rows": [
            {"capability": "Workspace", "slices": ["S1"], "whole": True, "gated": False, "accepted": False,
             "blockers": []},
            {"capability": "Email in", "slices": ["S42"], "whole": True, "gated": True, "accepted": False,
             "blockers": ["Stand-in: OutboundMail · no-transport adapter"]}]}
        facts = facts_of(root, [row("S1", FIRST), row("S42", SECOND)], [], report)
        self.assertEqual(facts.demos, "person")
        self.assertEqual(facts.gates_files, {"Email in"})
        self.assertEqual([(one["fairway"], one["slice"], one["what"]) for one in facts.careen],
                         [("intake", "S42", "Retry is unbounded")])
        self.assertEqual(set(facts.records), {FIRST})
        self.assertEqual(facts.shaping, {THIRD: "storyboard"})


if __name__ == "__main__":
    unittest.main()
