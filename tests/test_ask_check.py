"""A row that is probably done is read against trunk before a person is asked, and only evidence clears it.

One project's *Waiting on you* held six rows a slice had handed back and nothing could tick. Most were done on
trunk; each waited for a person to look it up.
"""
from __future__ import annotations

import json
import os
import tempfile
import time
import unittest
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import ask_check, logs
from slipwai.waiting_inbox import inbox
from slipwai.waiting_lists import cleared_html, switches_html

CHART = "v: 1\nfeature: ordering\nfairways:\n  ORD:\n    context: ordering\nslices:\n  L01:\n    fairway: ORD\n"
AT = "2026-11-24T09:03:00Z"
PROVEN = json.dumps({"verdict": "proven", "question": "Does the basket keep its total after a reload?",
                     "found": ["apps/web/src/basket.ts reads the total from the store."], "unproven": []})


def recording(ran: list) -> Callable[[Path, str], str]:
    """A stand-in for the session: it keeps what it was asked and answers that trunk proves it."""
    def run(root: Path, asked: str) -> str:
        ran.append(asked)
        return PROVEN
    return run


def group(**more: object) -> dict:
    return {"probably": "yes", "slices": ["L01"], "what": "L01 hands back the basket total", "t": AT,
            "parks": [{"fairway": "ORD", "t": AT, "slice": "L01", "aim": "L01", "key": ""}],
            "needs": [{"what": "basket.ts: keep the total", "index": 0, "met": ""}], **more}


class Project(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "specs/ordering").mkdir(parents=True)
        (self.root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        self.deck = logs.deck_path(self.root, "ordering", "ORD")
        self.deck.parent.mkdir(parents=True, exist_ok=True)
        self.deck.write_text(logs.entry("claimed", fairway="ORD", slice="L01").line(), encoding="utf-8")

    def ticks(self) -> list[logs.Entry]:
        return [e for e in logs.fold(self.deck.read_text(encoding="utf-8").splitlines()) if e.kind == "need-done"]


class VerdictTest(unittest.TestCase):
    def test_proven_with_nothing_shown_is_not_proven(self) -> None:
        said = ask_check.parse('{"verdict": "proven", "question": "Is it?", "found": []}')
        self.assertEqual(said["verdict"], "unproven")
        self.assertIn("named nothing", said["unproven"][-1])

    def test_words_with_no_answer_in_them_prove_nothing(self) -> None:
        for text in ("I looked and it seems fine.", "", '{"verdict": "certainly"}'):
            self.assertEqual(ask_check.parse(text)["verdict"], "unproven", text)

    def test_the_last_object_said_is_the_answer(self) -> None:
        said = ask_check.parse(f"Reading the files.\n{PROVEN}")
        self.assertEqual((said["verdict"], len(said["found"])), ("proven", 1))


class CheckTest(Project):
    def test_what_trunk_proves_is_ticked_by_the_check_with_its_evidence_and_never_as_a_person(self) -> None:
        said = ask_check.check(self.root, group(), run=lambda root, asked: PROVEN)
        assert said is not None
        self.assertEqual((said["verdict"], said["cleared"]), ("proven", 1))
        tick = self.ticks()[0]
        self.assertEqual((tick.fields["by"], tick.fields["parked"], tick.fields["need"]), ("checker", AT, 0))
        self.assertIn("basket.ts", tick.fields["found"][0])
        self.assertNotIn("person", tick.fields)
        kept = ask_check.read_all(self.root)
        self.assertEqual(list(kept), [ask_check.key_of(group())])
        self.assertEqual([key for key, _ in ask_check.cleared(kept)], list(kept))

    def test_a_project_that_turns_clearing_off_keeps_the_row_and_what_was_found(self) -> None:
        said = ask_check.check(self.root, group(), clear=False, run=lambda root, asked: PROVEN)
        assert said is not None
        self.assertNotIn("cleared", said)
        self.assertEqual(self.ticks(), [])

    def test_what_cannot_be_proven_ticks_nothing_and_asks_in_the_checks_words(self) -> None:
        unsure = json.dumps({"verdict": "unproven", "question": "Does a tap on the tablet open the home page?",
                             "found": ["home.tsx reads from the device."], "unproven": ["A tap on a real tablet."]})
        ask_check.check(self.root, group(), run=lambda root, asked: unsure)
        self.assertEqual(self.ticks(), [])
        drawn = inbox({"inbox": [], "groups": [group()], "streams": {}, "checks": ask_check.read_all(self.root)})
        self.assertIn('<p class="ask-q">Does a tap on the tablet open the home page?</p>', drawn)
        self.assertIn('<li class="no">A tap on a real tablet.</li>', drawn)
        self.assertIn("Check again", drawn)

    def test_what_is_not_done_is_a_thing_to_do_not_a_thing_to_tidy(self) -> None:
        missing = json.dumps({"verdict": "not-done", "question": "The basket loses its total on reload.",
                              "found": [], "unproven": ["basket.ts still computes it in the page."]})
        ask_check.check(self.root, group(), run=lambda root, asked: missing)
        drawn = inbox({"inbox": [], "groups": [group()], "streams": {}, "checks": ask_check.read_all(self.root)})
        self.assertIn('id="w-hands"', drawn)
        self.assertIn("Tell its stream", drawn)
        self.assertNotIn('id="w-tidy"', drawn)

    def test_no_agent_to_ask_writes_nothing_so_the_row_is_tried_again(self) -> None:
        self.assertIsNone(ask_check.check(self.root, group(), run=lambda root, asked: ""))
        self.assertEqual(ask_check.read_all(self.root), {})

    def test_a_row_is_checked_once_and_again_only_when_asked(self) -> None:
        ask_check.check(self.root, group(), clear=False, run=lambda root, asked: PROVEN)
        fleet = {"groups": [group()]}
        self.assertEqual(ask_check.due(fleet, ask_check.read_all(self.root)), [])
        key = ask_check.key_of(group())
        sent: list = []
        board = SimpleNamespace(root=self.root, send=lambda *said: sent.append(said))
        self.assertTrue(ask_check.route_post(board, "/ask/check", {"key": key}))
        self.assertEqual(sent[0][0], 200)
        self.assertEqual(len(ask_check.due(fleet, ask_check.read_all(self.root))), 1)
        ask_check.route_post(board, "/ask/check", {"key": "../../etc"})
        self.assertEqual(sent[1][0], 400)

    def test_what_the_check_cleared_is_listed_with_a_way_to_put_it_back(self) -> None:
        ask_check.check(self.root, group(), run=lambda root, asked: PROVEN)
        fleet = {"inbox": [], "groups": [], "streams": {}, "checks": ask_check.read_all(self.root)}
        self.assertIn("Nothing is waiting on you.", inbox(fleet))
        drawn = cleared_html(fleet, True)
        self.assertIn("Cleared by the check · 1", drawn)
        self.assertIn("Put it back", drawn)
        self.assertIn("/ask/back", drawn)

    def test_each_setting_is_turned_off_and_on_from_the_board_and_no_other_line_can_be_written(self) -> None:
        (self.root / "harbour.json").write_text(json.dumps({"v": 1, "bar": "MEDIUM"}), encoding="utf-8")
        sent: list = []
        board = SimpleNamespace(root=self.root, send=lambda *said: sent.append(said))
        ask_check.route_post(board, "/ask/setting", {"name": "ask_clear_proven", "on": False})
        held = json.loads((self.root / "harbour.json").read_text(encoding="utf-8"))
        self.assertEqual(held, {"v": 1, "bar": "MEDIUM", "ask_clear_proven": False})
        fleet: dict = {"groups": []}
        ask_check.attach(self.root, fleet, held)
        self.assertEqual(fleet["check_settings"], {"ask_check": True, "ask_clear_proven": False})
        drawn = switches_html(fleet, True)
        self.assertIn("Clear what the check proves: <b>off</b>", drawn)
        self.assertIn("Turn on", drawn)
        ask_check.route_post(board, "/ask/setting", {"name": "bar", "on": False})
        self.assertEqual((sent[0][0], sent[1][0]), (200, 400))
        self.assertEqual(json.loads((self.root / "harbour.json").read_text(encoding="utf-8"))["bar"], "MEDIUM")


class AttachTest(Project):
    def test_the_suite_never_starts_a_check(self) -> None:
        self.assertEqual(os.environ.get(ask_check.OFF), "off")
        ran: list = []
        fleet = {"groups": [group()]}
        ask_check.attach(self.root, fleet, {}, run=recording(ran))
        time.sleep(0.2)
        self.assertEqual((ran, fleet["checks"]), ([], {}))

    def test_a_board_checks_the_next_row_due_one_at_a_time_and_a_project_can_turn_it_off(self) -> None:
        ran: list = []
        with mock.patch.dict(os.environ, {ask_check.OFF: ""}):
            ask_check.attach(self.root, {"groups": [group()]}, {"ask_check": False},
                             run=recording(ran))
            self.assertEqual(ran, [])
            ask_check.attach(self.root, {"groups": [group()]}, {"ask_clear_proven": False},
                             run=recording(ran))
            for _ in range(50):
                if ask_check.read_all(self.root):
                    break
                time.sleep(0.05)
        self.assertEqual(len(ran), 1)
        self.assertIn("basket.ts: keep the total", ran[0])
        self.assertEqual(self.ticks(), [], "clearing was turned off")


if __name__ == "__main__":
    unittest.main()
