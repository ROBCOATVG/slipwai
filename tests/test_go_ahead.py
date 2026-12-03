"""A person's go-ahead to a park is one act, whatever the park waits on.

manda's modelling parked on S149's run limit — *send it a word, and it runs again* — as a park of the whole
stream, and the word, once sent, was held all night: 41 decisions stood unread over a ceiling of 12, under a
`/cruise` whose own inbox says the ceiling parks nothing there. Intake's S141 waited on a fix to the toolkit
only a person could land, beside a check only the fleet could tick. These cases are those parks.
"""
from __future__ import annotations

import dataclasses
import importlib
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import go_ahead, logs
from slipwai.assets import TOOLKIT_ROOT

AGENTS = TOOLKIT_ROOT / "scripts/agents"


def toolkit(name: str) -> Any:
    """A toolkit script's module, as a project runs it: beside the others it imports."""
    if str(AGENTS) not in sys.path:
        sys.path.insert(0, str(AGENTS))
    return importlib.import_module(name)

PARKED = "2026-12-03T00:42:03Z"


def at(t: str, kind: str, harbour: bool = False, **fields: object) -> logs.Entry:
    """A line as a log holds it, with the instant it was written."""
    return dataclasses.replace(logs.entry(kind, harbour=harbour, **fields), t=t)


def spent() -> logs.Entry:
    """S149's park, as the captain wrote it: of the whole stream, about S149, no needs."""
    return at(PARKED, "parked", fairway="modelling", cause="gate",
                      why="S149: S149 has had 7 runs since a person last said anything to it",
                      plain="This slice has been run as many times as it may be without a person saying "
                            "anything to it. Send it a word, and it runs again.")


def host() -> logs.Entry:
    """S141's park: a check the fleet ticks against trunk, and a fix only a person may land."""
    return at("2026-12-02T18:04:32Z", "parked", fairway="intake", slice="S141", cause="other",
                      why="S141: its story cannot seed green: try_it.py sends a string body through json.dumps",
                      needs=[{"what": "the story seeds green", "by": "fleet",
                              "check": {"kind": "make", "target": "check-try"},
                              "plain": "The slice's demo story has to run cleanly against the app."},
                             {"what": "try_it.py sends a str body raw, landed on trunk", "by": "person"}])


def kinds(done: go_ahead.Plan) -> list[str]:
    return [line.kind for line in done.lines]


class PlanTest(unittest.TestCase):
    def test_a_park_of_the_whole_stream_about_one_slice_is_answered_by_a_word_to_that_slice(self) -> None:
        done = go_ahead.plan(logs, [spent()], [], "modelling", "S149")
        self.assertEqual((done.held, kinds(done)), ("", ["told"]))
        told = done.lines[0]
        self.assertEqual((told.fields["slice"], told.fields["by"], told.fields["message"]),
                         ("S149", "person", "Go ahead"))
        # The rule the harbourmaster clears by agrees that this word answers that park.
        self.assertTrue(logs.answers(at("2026-12-03T09:00:00Z", "told", **told.fields), spent()))

    def test_a_note_is_the_word(self) -> None:
        done = go_ahead.plan(logs, [spent()], [], "modelling", "S149", note="carry on to the merge")
        self.assertEqual(done.lines[-1].fields["message"], "carry on to the merge")

    def test_over_the_ceiling_outside_cruise_it_is_held_and_writes_nothing(self) -> None:
        done = go_ahead.plan(logs, [spent()], [], "modelling", "S149", over=True, unreviewed=["a", "b"])
        self.assertIn("unread", done.held)
        self.assertEqual(done.lines, [])

    def test_marking_the_decisions_read_is_the_reading_the_ceiling_asks_for(self) -> None:
        done = go_ahead.plan(logs, [spent()], [], "modelling", "S149", over=True,
                             unreviewed=["2026-12-02T10:00:00Z", "2026-12-02T11:00:00Z"], read_decisions=True)
        self.assertEqual(kinds(done), ["read", "read", "told"])
        self.assertEqual([line.fields["told"] for line in done.lines[:2]],
                         ["2026-12-02T10:00:00Z", "2026-12-02T11:00:00Z"])

    def test_a_park_written_at_the_ceiling_is_never_answered_by_a_word(self) -> None:
        park = at(PARKED, "parked", fairway="modelling", waiting="decision-review", why="ceiling")
        done = go_ahead.plan(logs, [park], [], "modelling", over=False, read_decisions=True)
        self.assertIn("read", done.held)
        self.assertEqual(done.lines, [])

    def test_a_persons_need_is_ticked_and_a_fleet_check_is_left_to_the_fleet_with_no_word(self) -> None:
        done = go_ahead.plan(logs, [host()], [], "intake", "S141")
        self.assertEqual(kinds(done), ["need-done"])
        self.assertEqual(done.lines[0].fields["need"], 1)
        self.assertEqual(len(done.waiting_on_fleet), 1)
        self.assertIn("story", done.waiting_on_fleet[0][1])

    def test_once_the_fleet_check_has_passed_ticking_the_person_need_is_all_it_takes(self) -> None:
        met = logs.entry("need-met", harbour=True, fairway="intake", parked=host().t, need=0, how="trunk")
        done = go_ahead.plan(logs, [host()], [met], "intake", "S141")
        self.assertEqual((kinds(done), done.waiting_on_fleet), (["need-done"], []))

    def test_needs_ticked_already_are_not_ticked_again(self) -> None:
        ticked = logs.entry("need-done", fairway="intake", parked=host().t, need=1)
        done = go_ahead.plan(logs, [host(), ticked], [], "intake", "S141")
        self.assertEqual(kinds(done), [])

    def test_a_slices_go_ahead_does_not_answer_a_siblings_park(self) -> None:
        done = go_ahead.plan(logs, [host()], [], "intake", "S142")
        self.assertIn("nothing of S142 is parked", done.held)

    def test_a_cleared_park_is_not_parked(self) -> None:
        cleared = logs.entry("cleared", harbour=True, fairway="modelling", parked=PARKED, what="go")
        self.assertIn("nothing", go_ahead.plan(logs, [spent()], [cleared], "modelling").held)


class CommandTest(unittest.TestCase):
    """`fleet.py go`, against a project's deck log on disk."""

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.root = Path(self.scratch.name)
        self.deck = self.root / "modelling.jsonl"
        self.deck.write_text(spent().line(), encoding="utf-8")
        fleet = self.fleet = toolkit("fleet")
        self.patches: list[Any] = [mock.patch.object(fleet, "deck_of", lambda stream: self.deck),
                        mock.patch.object(fleet.logs, "harbour_fold", lambda root: []),
                        mock.patch.dict(os.environ, {"SLIPWAI_FAIRWAY": ""})]
        for one in self.patches:
            one.start()
        os.environ.pop("SLIPWAI_FAIRWAY")

    def tearDown(self) -> None:
        for one in self.patches:
            one.stop()
        self.scratch.cleanup()

    def go(self, owed: dict, *argv: str) -> tuple[int, str]:
        inbox = toolkit("inbox")
        out = io.StringIO()
        with mock.patch.object(inbox, "owed", lambda fairway: owed), redirect_stdout(out), redirect_stderr(out):
            code = self.fleet.go("modelling", *argv)
        return code, out.getvalue()

    def written(self) -> list[dict]:
        return [json.loads(line) for line in self.deck.read_text(encoding="utf-8").splitlines()[1:]]

    def test_under_cruise_the_ceiling_holds_no_go_ahead(self) -> None:
        code, said = self.go({"cruising": True, "over_ceiling": True, "unreviewed": [{"t": "x"}]}, "S149")
        self.assertEqual(code, 0, said)
        self.assertEqual([line["kind"] for line in self.written()], ["told"])

    def test_held_writes_nothing_and_says_how_to_go_on(self) -> None:
        code, said = self.go({"cruising": False, "over_ceiling": True, "unreviewed": [{"t": "x"}]}, "S149")
        self.assertEqual((code, self.written()), (1, []))
        self.assertIn("mark them read", said)

    def test_a_session_may_not_give_one(self) -> None:
        with mock.patch.dict(os.environ, {"SLIPWAI_FAIRWAY": "modelling"}), self.assertRaises(SystemExit):
            self.go({}, "S149")


if __name__ == "__main__":
    unittest.main()
