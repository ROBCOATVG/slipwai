"""A need that waits on a slice is the fleet's, a session says how its need is proved, and a stream that
comes back with work is not left behind one that holds two sessions.

One project's board listed six cards as waiting on a person when two were: three waited on slices still being
built, which the mender had looked at and said. Fourteen needs were handed back with no check and so were a
person's to tick. And a stream whose stop was cleared waited half an hour for a session while another held two.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401
from captain_fixture import CHART

from slipwai import logs, need_owner
from slipwai.assets import TOOLKIT_ROOT

AGENTS = TOOLKIT_ROOT / "scripts/agents"
PLAIN = ("--plain", "Reminders are not mailed yet, so nobody is told when one is due.")
NEED = {"what": "the pattern in docs/design.md", "by": "fleet",
        "check": {"kind": "text", "path": "apps/web/src/home.tsx", "has": "chapterCompletePath"}}


def mend(kind: str, **fields: object) -> logs.Entry:
    return logs.entry(kind, harbour=True, job="need", fairway="ORD", parked="2026-12-09T09:58:00Z", need=0,
                      commit="", attempt=1, **fields)


class OwnerTest(unittest.TestCase):
    def test_a_file_a_slice_in_flight_is_changing_waits_on_that_slice_and_not_on_a_person(self) -> None:
        who, why = need_owner.whose(NEED, False, True, {"apps/web/src/home.tsx": "ORD-02"}, ())
        self.assertEqual(who, need_owner.MERGE)
        self.assertIn("ORD-02", why)
        self.assertEqual(need_owner.whose(NEED, False, True, {}, ())[0], need_owner.MENDER)

    def test_a_check_nobody_may_edit_is_still_a_person_s(self) -> None:
        gate = {**NEED, "check": {"kind": "text", "path": ".github/workflows/verify.yml", "has": "x"}}
        self.assertEqual(need_owner.whose(gate, False, True, {}, ())[0], need_owner.PERSON)

    def test_a_decline_that_named_a_slice_is_forgotten_when_that_slice_merges(self) -> None:
        declined = [mend("mend", branch="mend/a"),
                    mend("mend-failed", why="This waits on ORD-02's merge: it is not on trunk yet", declined=True,
                         branch="mend/a")]
        key = ("ORD", "2026-12-09T09:58:00Z", 0)
        self.assertTrue(need_owner.spent(need_owner.tally(declined)[key], 3))
        other = logs.entry("granted", harbour=True, fairway="ORD", request="merge-ORD-020", what="merge",
                           slice="ORD-020", commit="a1b2c3d")
        self.assertTrue(need_owner.spent(need_owner.tally([*declined, other])[key], 3), "ORD-020 is not ORD-02")
        landed = logs.entry("granted", harbour=True, fairway="ORD", request="merge-ORD-02", what="merge",
                            slice="ORD-02", commit="a1b2c3d")
        self.assertFalse(need_owner.spent(need_owner.tally([*declined, landed])[key], 3))


class SlotsTest(unittest.TestCase):
    def allocate(self, wants: dict, running: dict, boilers: int) -> dict:
        order = sorted(set(wants) | set(running))
        code = ("import json, abreast\n"
                f"got = abreast.allocate({order!r}, [], {wants!r}, {running!r}, set(), {{}}, {boilers}, 3)\n"
                "print(json.dumps(got))")
        done = subprocess.run([sys.executable, "-c", code], cwd=AGENTS, capture_output=True, text=True, check=True)
        return {name: count for name, (count, _to) in json.loads(done.stdout).items()}

    def test_a_stream_with_work_gets_one_session_over_the_budget_while_another_holds_two(self) -> None:
        got = self.allocate({"a": 0, "b": 0, "c": 2, "d": 1}, {"a": 2, "b": 1}, 3)
        self.assertEqual(got, {"a": 2, "b": 1, "c": 1, "d": 0}, "one over, and no more")

    def test_nothing_goes_over_where_every_stream_holds_one(self) -> None:
        got = self.allocate({"c": 1}, {"a": 1, "b": 1, "d": 1}, 3)
        self.assertEqual(got["c"], 0)

    def test_a_harbour_already_over_its_budget_gives_nothing_more(self) -> None:
        got = self.allocate({"c": 1}, {"a": 2, "b": 2}, 3)
        self.assertEqual(got["c"], 0)


class SessionNeedTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(AGENTS, self.root / "scripts/agents")
        (self.root / "project.json").write_text(json.dumps({"layout": {"delivery": "."}}), encoding="utf-8")
        (self.root / "specs/ordering").mkdir(parents=True)
        (self.root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        self.log = logs.deck_path(self.root, "ordering", "ORD")
        self.log.parent.mkdir(parents=True)
        self.log.write_text(logs.entry("claimed", fairway="ORD", slice="ORD-01").line(), encoding="utf-8")

    def tell(self, *argv: str, session: bool = True) -> subprocess.CompletedProcess:
        env = {key: value for key, value in os.environ.items() if not key.startswith("SLIPWAI_")}
        if session:
            env.update(SLIPWAI_FAIRWAY="ORD", SLIPWAI_SLICE="ORD-01")
        return subprocess.run([sys.executable, str(self.root / "scripts/agents/fleet.py"), "tell", "ORD", *argv],
                              capture_output=True, text=True, cwd=self.root, check=False, env=env)

    def test_a_session_s_need_with_no_check_is_refused_and_told_the_spellings(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "a seed target in the Makefile", *PLAIN, "it cannot seed")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("text:<path>:<has>", done.stderr)
        self.assertIn("`person`", done.stderr)

    def test_a_session_may_say_only_a_person_can_do_it(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "try it on the real tablet", *PLAIN, "--check", "person",
                         "nobody here holds the tablet")
        self.assertEqual(done.returncode, 0, done.stderr)
        told = [e for e in logs.fold(self.log.read_text(encoding="utf-8").splitlines()) if e.kind == "told"]
        need = told[-1].fields["needs"][0]
        self.assertEqual((need["by"], need.get("check")), ("person", None))

    def test_a_person_s_own_need_still_needs_no_check(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "a seed target in the Makefile", *PLAIN, "it cannot seed",
                         session=False)
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
