"""A red trunk stays the mender's while its fixes land, and each attempt is read by its own outcome.

One project's trunk went red and stayed red for three days with every stream waiting on it. The first
attempt failed and the second began in the same second; the second was given the first one's failure, counted
as spent while it was at work, and its fix landed a minute after trunk had been handed to a person. That fix
left one test failing in CI that passed where the fix was made, and nothing looked again.
"""
from __future__ import annotations

import unittest
from typing import Any, ClassVar
from unittest import mock

import checkout_packages  # noqa: F401
from test_mender_needs import load

from slipwai import logs

RED, FIX = "ef27aec3" + "0" * 32, "5200ab87" + "0" * 32
AT = "2026-12-11T19:35:06Z"


def line(kind: str, t: str = AT, **fields: Any) -> logs.Entry:
    return logs.Entry(kind, {"job": "trunk", **fields}, t=t)


def broke(_commit: str) -> dict:
    return {}


class TrunkTurnTest(unittest.TestCase):
    mender: ClassVar[Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.mender = load()

    def turn(self, red: str, *harbour: logs.Entry) -> dict | None:
        seen = [logs.Entry("trunk-red", {"commit": RED}, t="2026-12-11T19:32:30Z"), *harbour]
        return self.mender.trunk_turn("red", {"commit": red, "job": "verify"}, seen, broke)

    def test_an_attempt_started_in_the_second_the_last_one_failed_is_still_at_work(self) -> None:
        wanted = self.turn(RED, line("mend", commit=RED, attempt=1, t="2026-12-11T19:32:30Z"),
                           line("mend-failed", commit=RED, attempt=1, why="the full gate failed"),
                           line("mend", commit=RED, attempt=2),
                           line("mended", commit=FIX, red=RED, attempt=2, t="2026-12-11T19:36:54Z"))
        self.assertIsNone(wanted, "its fix has landed and CI has not said anything of it yet")

    def test_a_fix_that_landed_and_left_trunk_red_is_followed_by_another_attempt(self) -> None:
        wanted = self.turn(FIX, line("mend", commit=RED, attempt=3),
                           line("mended", commit=FIX, red=RED, attempt=3, t="2026-12-11T19:36:54Z"))
        assert wanted is not None
        self.assertNotIn("park", wanted)
        self.assertEqual((wanted["commit"], wanted["attempt"]), (FIX, 1))
        self.assertIn("landed as 5200ab87", wanted["before"])

    def test_a_person_is_asked_once_as_many_fixes_as_may_have_landed_and_left_it_red(self) -> None:
        landed = [entry for n in range(self.mender.LANDED_AT_MOST)
                  for entry in (line("mend", commit=RED, attempt=1), line("mended", commit=f"{n}" * 40, red=RED))]
        wanted = self.turn(str(landed[-1].fields["commit"]), *landed)
        assert wanted is not None
        self.assertIn("park", wanted)

    def test_attempts_that_failed_are_still_counted_and_spent(self) -> None:
        spent = self.mender.attempts()
        wanted = self.turn(RED, line("mend", commit=RED, attempt=spent),
                           line("mend-failed", commit=RED, attempt=spent, why="the full gate failed"))
        assert wanted is not None
        self.assertIn("park", wanted)

    def test_a_park_holds_the_commit_it_named_and_no_later_one(self) -> None:
        said = line("park", mend=True, fairway="", why="trunk is red at ef27aec3 (verify) and the trunk mender's "
                                                        "2 attempt(s) did not clear it")
        landed = (line("mend", commit=RED, attempt=2), line("mended", commit=FIX, red=RED, attempt=2), said)
        self.assertIsNone(self.turn(RED, *landed))
        wanted = self.turn(FIX, *landed)
        assert wanted is not None
        self.assertEqual((wanted["commit"], wanted["attempt"]), (FIX, 1))

    def test_a_person_s_fix_it_starts_the_attempts_afresh_past_the_park_and_carries_what_they_said(self) -> None:
        """The owner: a person says fix it, and may say what they know; how is the mender's to work out."""
        spent = self.mender.attempts()
        park = line("park", mend=True, fairway="", why="trunk is red at ef27aec3 (verify) and the trunk mender's "
                                                        "attempt(s) did not clear it")
        before = (line("mend", commit=RED, attempt=spent),
                  line("mend-failed", commit=RED, attempt=spent, why="the full gate failed"), park)
        self.assertIsNone(self.turn(RED, *before), "parked on this commit: nothing starts by itself")
        asked = logs.Entry("mend-again", {"fairway": "", "parked": "trunk", "at": AT,
                                          "note": "the build server runs in UTC"}, t=AT)
        wanted = self.turn(RED, *before, asked)
        assert wanted is not None
        self.assertNotIn("park", wanted)
        self.assertEqual((wanted["attempt"], wanted["note"]), (1, "the build server runs in UTC"))
        self.assertIn("the build server runs in UTC", self.mender.prompt("trunk", self.mender.ROOT, "mend/x", wanted))
        again = self.turn(RED, *before, asked, line("mend", commit=RED, attempt=1),
                          line("mend-failed", commit=RED, attempt=1, why="still red"))
        assert again is not None
        self.assertEqual(again["attempt"], 2, "the attempts after it are counted as any others")

    def test_a_mend_again_for_a_stream_s_need_is_not_a_fix_it_for_trunk(self) -> None:
        spent = self.mender.attempts()
        other = logs.Entry("mend-again", {"fairway": "ORD", "parked": "2026-12-11T10:00:00Z", "at": AT}, t=AT)
        wanted = self.turn(RED, line("mend", commit=RED, attempt=spent),
                           line("mend-failed", commit=RED, attempt=spent, why="the full gate failed"), other)
        assert wanted is not None
        self.assertIn("park", wanted)

    def test_red_at_a_commit_pushed_before_the_fix_landed_waits_for_ci_to_reach_the_fix(self) -> None:
        """A commit pushed while the mender worked went red for the same reason a minute after the fix
        landed, and a second mender was sent at a trunk its fix was already on."""
        earlier = "d4941e66" + "0" * 32
        with mock.patch.object(self.mender, "git", return_value=mock.Mock(returncode=1)):
            self.assertIsNone(self.turn(earlier, line("mend", commit=RED, attempt=2),
                                        line("mended", commit=FIX, red=RED, attempt=2)))
        with mock.patch.object(self.mender, "git", return_value=mock.Mock(returncode=0)):
            wanted = self.turn(earlier, line("mend", commit=RED, attempt=2),
                               line("mended", commit=FIX, red=RED, attempt=2))
        assert wanted is not None
        self.assertEqual(wanted["attempt"], 1)


if __name__ == "__main__":
    unittest.main()
