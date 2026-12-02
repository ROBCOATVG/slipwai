"""The decision ceiling counts open features only, and the captain's count and the board's are one count.

The captain parks a stream over the ceiling (`inbox.owed`); the board says whether the unread decisions are
blocking (`Fairway.unreviewed`). A decision of a slice of a feature a person closed is counted by neither, so a
finished feature never parks a stream still at work; a decision naming no slice is always counted. Both are
held to one fixture here, as `test_voyage` holds the rung order to the captain's. A project whose `inbox.py`
has not got the rule keeps the old count on the board too, so the board never says *not blocking* over a
captain that parks.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai.features_closed import closed_now, counted, finished_slices
from slipwai.fleet import fairways

ROOT = Path(__file__).resolve().parents[1]
FIRST, FURTHER = "001-first", "002-further"
CHART = (f"feature: {FIRST}\nslices:\n  S1:\n    fairway: ORD\n  S2:\n    fairway: ORD\n"
         f"  S45:\n    fairway: ORD\n    feature: {FURTHER}\n")


def decision(t: str, piece: str) -> dict:
    return {"v": 1, "kind": "decision", "fairway": "ORD", "t": t, "id": f"{piece or 'X'}-Q1", "what": "D1 (a)",
            **({"slice": piece} if piece else {})}


class RuleTest(unittest.TestCase):
    def test_a_record_closes_its_feature_until_reopened_or_given_a_slice_it_does_not_hold(self) -> None:
        record = {"closed": "t", "slices": ["S1", "S2"], "reopened": ""}
        self.assertTrue(closed_now(record, {"S1", "S2"}))
        self.assertFalse(closed_now(record, {"S1", "S2", "S3"}), "a slice added since is open work")
        self.assertFalse(closed_now({**record, "reopened": "t2"}, {"S1", "S2"}))
        self.assertEqual(finished_slices({FIRST: record}, {FIRST: {"S1", "S2"}, FURTHER: {"S45"}}), {"S1", "S2"})

    def test_a_decision_naming_no_slice_is_always_counted(self) -> None:
        found = counted([{"slice": "S1"}, {"slice": ""}, {}, {"slice": "S45"}], {"S1"})
        self.assertEqual(found, [{"slice": ""}, {}, {"slice": "S45"}])


class OneCountTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tree = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tree, True)
        (self.tree / "scripts/agents").mkdir(parents=True)
        for name in ("inbox.py", "logs.py", "features_closed.py", "clearance.py"):
            shutil.copy(ROOT / "assets/toolkit/scripts/agents" / name, self.tree / "scripts/agents" / name)
        (self.tree / "project.json").write_text("{}", encoding="utf-8")
        (self.tree / "specs" / FIRST).mkdir(parents=True)
        (self.tree / "specs" / FIRST / "chart.yaml").write_text(CHART, encoding="utf-8")
        logs = self.tree / ".slipwai/logs"
        (logs / FIRST).mkdir(parents=True)
        (logs / FIRST / "ORD.jsonl").write_text("".join(json.dumps(line) + "\n" for line in (
            decision("2026-11-20T09:00:00Z", "S1"), decision("2026-11-20T09:01:00Z", "S2"),
            decision("2026-11-20T09:02:00Z", "S45"), decision("2026-11-20T09:03:00Z", ""))), encoding="utf-8")
        self.record = logs / "features-closed.json"

    def toolkit(self) -> int:
        spec = importlib.util.spec_from_file_location("inbox_ceiling", self.tree / "scripts/agents/inbox.py")
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(self.tree / "scripts/agents"))
        try:
            for name in ("clearance", "features_closed", "logs"):
                sys.modules.pop(name, None)
            spec.loader.exec_module(module)
            return len(module.owed("ORD")["unreviewed"])
        finally:
            sys.path.remove(str(self.tree / "scripts/agents"))
            for name in ("clearance", "features_closed", "logs"):
                sys.modules.pop(name, None)

    def board(self) -> int:
        [one], _ = fairways(self.tree)
        return len(one.unreviewed)

    def close(self, **more: str) -> None:
        self.record.write_text(json.dumps({FIRST: {"closed": "2026-12-02T10:00:00Z", "slices": ["S1", "S2"],
                                                   "reopened": "", **more}}), encoding="utf-8")

    def test_nothing_closed_counts_every_decision_on_both_sides(self) -> None:
        self.assertEqual((self.toolkit(), self.board()), (4, 4))

    def test_a_closed_feature_s_decisions_are_left_out_on_both_sides(self) -> None:
        self.close()
        self.assertEqual((self.toolkit(), self.board()), (2, 2))

    def test_a_reopened_feature_s_decisions_count_again_on_both_sides(self) -> None:
        self.close(reopened="2026-12-03T09:00:00Z")
        self.assertEqual((self.toolkit(), self.board()), (4, 4))

    def test_a_project_whose_inbox_has_not_the_rule_keeps_the_old_count_on_the_board(self) -> None:
        self.close()
        script = self.tree / "scripts/agents/inbox.py"
        script.write_text(script.read_text(encoding="utf-8").replace("finished_slices", "older_rule"),
                          encoding="utf-8")
        self.assertEqual(self.board(), 4, "the captain there still parks on every decision")


if __name__ == "__main__":
    unittest.main()
