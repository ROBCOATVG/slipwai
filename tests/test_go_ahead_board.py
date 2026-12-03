"""The board's Go ahead: one big button on a parked card, and the route it presses.

The button is drawn wherever the park's action line is — a group under *Waiting on you*, a row of the inbox, a
slice's own card — with words for what it means for that park, and the route writes what `fleet.py go` writes.
"""
from __future__ import annotations

import json
import unittest
from typing import Any

import checkout_packages  # noqa: F401
from board_fixture import BoardTest

from slipwai import logs
from slipwai.block_actions import action, go_of
from slipwai.block_card import action_html

PARKED = "2026-12-03T00:42:03Z"


def spent(**more: Any) -> logs.Entry:
    return logs.entry("parked", fairway="ORD", why="ORD-01: ORD-01 has had 7 runs since a person last said "
                      "anything to it", cause="gate", t=PARKED, **more)


def row(**more: object) -> dict:
    return {"kind": "parked", "fairway": "ORD", "slice": "ORD-01", "cause": "gate", "what": "ORD-01: spent",
            "needs": [], "held": "", "unread": 0, "ceiling": 12, **more}


class ButtonTest(unittest.TestCase):
    def test_a_spent_slice_gets_go_ahead_run_it_again(self) -> None:
        self.assertEqual(action(row())["go"], {"label": "Go ahead: run it again", "read": False})

    def test_each_kind_says_what_going_ahead_means_for_it(self) -> None:
        self.assertEqual(action(row(cause="demo"))["go"]["label"], "Go ahead: it is right as it is")
        self.assertEqual(action(row(cause="budget"))["go"]["label"], "Go ahead: give it more time")
        needs = [{"what": "land the fix", "by": "person", "met": "no"}]
        self.assertEqual(action(row(cause="host", needs=needs))["go"]["label"], "Done: carry on")

    def test_held_by_the_ceiling_it_says_it_marks_the_decisions_read(self) -> None:
        go = action(row(held="ceiling", unread=41))["go"]
        self.assertEqual(go, {"label": "Mark 41 decisions read, and go ahead: run it again", "read": True})

    def test_no_button_where_a_press_would_not_be_the_answer(self) -> None:
        fleet_only = [{"what": "the story seeds green", "by": "fleet", "met": "no"}]
        for case in (row(cause="question"), row(cause="limit"), row(paused="yes"), row(held="review"),
                     row(held="uncounted"), row(waiting="decision-review"), row(cause="host", needs=fleet_only),
                     {**row(), "kind": "told"}):
            with self.subTest(case=case):
                self.assertIsNone(go_of(case, "other") if case.get("kind") == "told" else action(case)["go"])

    def test_the_button_is_big_and_names_the_park_it_answers(self) -> None:
        drawn = action_html(action(row()), True, "ORD", "ORD-01", f"park:{PARKED}")
        self.assertIn('class="go go-ahead"', drawn)
        self.assertIn("Go ahead: run it again</button>", drawn)
        aimed = json.loads(drawn.split("data-go-ahead='")[1].split("'")[0].replace("&quot;", '"'))
        self.assertEqual(aimed, [{"fairway": "ORD", "slice": "ORD-01", "read": False}])

    def test_a_board_without_controls_draws_no_button(self) -> None:
        self.assertNotIn("go-ahead", action_html(action(row()), False, "ORD", "ORD-01"))


class RouteTest(BoardTest):
    def test_go_ahead_on_a_spent_slice_is_a_persons_word_to_it(self) -> None:
        self.deck("ORD", spent())
        code, said = self.post("/go-ahead", {"fairway": "ORD", "slice": "ORD-01"})
        self.assertEqual(code, 200, said)
        told = [e for e in self.read("ORD") if e.kind == "told"]
        self.assertEqual([(e.fields["by"], e.fields["slice"], e.fields["message"]) for e in told],
                         [("person", "ORD-01", "Go ahead")])
        self.assertIn("harbourmaster clears the park", said)

    def test_a_persons_need_is_ticked_and_no_word_is_sent_past_a_fleet_check(self) -> None:
        self.deck("ORD", spent(slice="ORD-01", needs=[
            {"what": "the story seeds green", "by": "fleet", "check": {"kind": "make", "target": "check-try"}},
            {"what": "land the fix to try_it.py", "by": "person"}]))
        code, said = self.post("/go-ahead", {"fairway": "ORD", "slice": "ORD-01"})
        self.assertEqual(code, 200, said)
        written = [e for e in self.read("ORD") if e.kind in ("need-done", "told")]
        self.assertEqual([(e.kind, e.fields.get("need")) for e in written], [("need-done", 1)])
        self.assertIn("fleet's check passes", said)

    def test_nothing_parked_is_refused(self) -> None:
        code, said = self.post("/go-ahead", {"fairway": "ORD", "slice": "ORD-01"})
        self.assertEqual(code, 400)
        self.assertIn("nothing of ORD-01 is parked", said)

    def test_the_parked_card_on_the_page_carries_the_button(self) -> None:
        self.deck("ORD", spent())
        self.assertIn("Go ahead: run it again</button>", self.rendered())


if __name__ == "__main__":
    unittest.main()
