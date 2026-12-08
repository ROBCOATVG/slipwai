"""What closing and clearing write: the record, an `accepted` line through the one writer, and read receipts
for the feature's own high-confidence decisions and plain notes only — never a park, a question or a note
with needs. Reopening marks the record; nothing is moved or rewritten.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import logs
from slipwai.decision_log import Decision, decisions
from slipwai.feature_closed import PREDATES, clear, close, receipts_due, reopen
from slipwai.feature_fold import Feature, Owed
from slipwai.features_closed import load

FIRST, FURTHER = "001-first", "002-further"


class ClosingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "specs" / FIRST).mkdir(parents=True)
        (self.root / "specs" / FIRST / "chart.yaml").write_text(
            f"feature: {FIRST}\nslices:\n  S1:\n    fairway: intake\n  S2:\n    fairway: intake\n"
            f"  O1:\n    fairway: intake\n    observed: true\n  S45:\n    fairway: intake\n    feature: {FURTHER}\n",
            encoding="utf-8")
        for number, piece, sure in (("D1", "S1", "high"), ("D2", "S2", "low"), ("D3", "S45", "high")):
            (self.root / "specs" / FIRST / "decisions").mkdir(exist_ok=True)
            (self.root / "specs" / FIRST / "decisions" / f"{number}.md").write_text(
                f"## {number} — Which way?\n- **Slice:** {piece} · **When:** 2026-11-20T09:00:00Z\n"
                f"- **Decision:** (a).\n- **Confidence:** {sure}\n", encoding="utf-8")
        self.deck = logs.deck_path(self.root, FIRST, "intake")
        self.deck.parent.mkdir(parents=True)
        self.deck.write_text("".join(json.dumps({"v": 1, "kind": "decision", "fairway": "intake", "slice": piece,
                                                 "id": f"{piece}-Q", "what": f"{number} (a): so",
                                                 "decided_by": "sail-decide-skipper",
                                                 "t": f"2026-11-20T09:0{n}:00Z"}) + "\n"
                                     for n, (number, piece) in enumerate((("D1", "S1"), ("D2", "S2"), ("D3", "S45")))),
                             encoding="utf-8")
        self.feature = Feature(FIRST, "F001", "built", ("S1", "S2"), 2,
                               (Owed("gates", "capability:Workspace", "Workspace: whole", predates=True),
                                Owed("careen", "careen:intake:a", "S1 · Retry is unbounded")))
        self.inbox: list[dict] = [
            {"kind": "told", "fairway": "intake", "t": "2026-11-21T10:00:00Z", "slice": "S1", "what": "fyi"},
            {"kind": "told", "fairway": "intake", "t": "2026-11-21T10:01:00Z", "slice": "S1", "what": "needs",
             "needs": [{"what": "x"}]},
            {"kind": "parked", "fairway": "intake", "t": "2026-11-21T10:02:00Z", "slice": "S1", "what": "?"},
            {"kind": "question", "fairway": "intake", "t": "2026-11-21T10:03:00Z", "slice": "S2", "what": "?"},
            {"kind": "told", "fairway": "intake", "t": "2026-11-21T10:04:00Z", "slice": "S45", "what": "x"}]

    def read_lines(self) -> list[dict]:
        return [json.loads(line) for line in self.deck.read_text(encoding="utf-8").splitlines() if line.strip()]

    def test_receipts_are_for_its_own_high_confidence_decisions_and_plain_notes_only(self) -> None:
        due = receipts_due(self.feature, decisions(self.root), self.inbox)
        self.assertEqual(due["decisions"], ["deck:intake:2026-11-20T09:00:00Z#D1"],
                         "a low-confidence one is owed, and another feature's is its own")
        self.assertEqual(due["notes"], [("intake", "2026-11-21T10:00:00Z")],
                         "not a note with needs, a park, a question, or another feature's note")

    def test_closing_writes_the_record_and_the_receipts_each_marked_as_this_clearing_s(self) -> None:
        said = close(self.root, self.feature, {}, decisions(self.root), self.inbox)
        self.assertIn("1 carried over", said)
        record = load(logs.logs_dir(self.root))[FIRST]
        self.assertEqual(record["slices"], ["O1", "S1", "S2"], "every slice the chart gives it, observed too")
        self.assertEqual([(one["kind"], one["outcome"], one.get("reason")) for one in record["outcomes"]],
                         [("gates", "written-off", PREDATES), ("careen", "carried", None)])
        receipts = [line for line in self.read_lines() if line["kind"] == "read"]
        self.assertEqual({line["told"] for line in receipts}, {"2026-11-20T09:00:00Z", "2026-11-21T10:00:00Z"})
        self.assertTrue(all(line["cleared"].startswith(f"{FIRST}@") for line in receipts))
        self.assertEqual(record["cleared"]["deck"], {"intake": ["2026-11-20T09:00:00Z", "2026-11-21T10:00:00Z"]})

    def test_fix_before_closing_refuses_and_writes_nothing(self) -> None:
        with self.assertRaisesRegex(ValueError, "Fix before closing"):
            close(self.root, self.feature, {"careen:intake:a": {"outcome": "fix"}}, decisions(self.root), self.inbox)
        self.assertEqual(load(logs.logs_dir(self.root)), {})
        self.assertFalse(any(line["kind"] == "read" for line in self.read_lines()))

    def test_a_write_off_with_no_reason_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "say why"):
            close(self.root, self.feature, {"careen:intake:a": {"outcome": "written-off"}}, decisions(self.root), [])

    def test_accept_now_is_written_through_the_one_writer_of_accepted(self) -> None:
        feature = Feature(FIRST, "F001", "built", ("S1",), 1, (Owed("demo", "capability:Email in", "Email in"),))
        with mock.patch("slipwai.feature_closed.accept", return_value="Email in accepted") as accepted:
            said = close(self.root, feature, {}, [], [])
        accepted.assert_called_once_with(self.root, "Email in")
        self.assertIn("Email in accepted", said)

    def test_mark_read_writes_the_owed_decisions_receipts(self) -> None:
        owed = Owed("decisions", "decisions:medium-low", "1 decision", count=1,
                    keys=("deck:intake:2026-11-20T09:01:00Z",))
        feature = Feature(FIRST, "F001", "built", ("S1", "S2"), 2, (owed,))
        close(self.root, feature, {owed.key: {"outcome": "read"}}, [], [])
        self.assertIn("2026-11-20T09:01:00Z", {line.get("told") for line in self.read_lines()})

    def test_a_feature_still_building_cannot_be_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "not built"):
            close(self.root, Feature(FIRST, "F001", "building", ("S1",)), {}, [], [])

    def test_clear_is_for_a_finished_feature_owing_nothing_and_writes_its_record(self) -> None:
        with self.assertRaisesRegex(ValueError, "not finished with nothing owed"):
            clear(self.root, self.feature, [], [])
        said = clear(self.root, Feature(FIRST, "F001", "finished", ("S1", "S2"), 2), decisions(self.root), [])
        self.assertIn(f"{FIRST} cleared", said)
        self.assertEqual(load(logs.logs_dir(self.root))[FIRST]["outcomes"], [])

    def test_reopen_marks_the_record_and_keeps_it(self) -> None:
        close(self.root, self.feature, {}, [], [])
        reopen(self.root, FIRST)
        record = load(logs.logs_dir(self.root))[FIRST]
        self.assertTrue(record["reopened"])
        self.assertEqual(len(record["outcomes"]), 2)
        with self.assertRaisesRegex(ValueError, "no close record"):
            reopen(self.root, FURTHER)


class SureTest(unittest.TestCase):
    def test_an_entry_that_says_nothing_of_confidence_is_never_receipted(self) -> None:
        feature = Feature(FIRST, "F001", "built", ("S1",), 1)
        quiet = Decision("deck:a:1", "D1", "t", "d", "w", "S1", feature=FIRST)
        self.assertEqual(receipts_due(feature, [quiet], [])["decisions"], [])


if __name__ == "__main__":
    unittest.main()
