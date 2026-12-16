"""A gate that fails on every branch is trunk's, and trunk is what gets mended.

One project's trunk began to fail the day after its last merge: a test read the machine's date. Its CI, which
had run the day before, still said green. Every branch queued after that was refused for a failure none of
them had touched, and four pieces of confirmed feedback used all their tries on it.
"""
from __future__ import annotations

import json
import unittest
from typing import Any

import checkout_packages  # noqa: F401
from test_landing import Harbour, run
from test_mender_needs import load as load_mender

from slipwai import logs

#: A gate that fails while a file named `rotted` is in the tree, as a test that reads the date fails from a day on.
MAKEFILE = "verify:\n\t@test ! -f rotted || (echo 'the date test: expected today or yesterday'; exit 1)\n"


class TrunkTest(Harbour):
    def setUp(self) -> None:
        super().setUp()
        (self.root / "Makefile").write_text(MAKEFILE, encoding="utf-8")
        (self.root / "rotted").write_text("since the 16th\n", encoding="utf-8")
        run(self.root, "add", "Makefile", "rotted")
        run(self.root, "commit", "-q", "-m", "trunk as it is the day after")
        run(self.root, "push", "-q", "origin", "main")
        run(self.root, "fetch", "-q", "origin")
        self.harbourmaster: Any = self.load("harbourmaster")

    def branch(self, name: str, fixes: bool = False) -> None:
        run(self.root, "switch", "-q", "-c", name, "origin/main")
        if fixes:
            run(self.root, "rm", "-q", "rotted")
        else:
            (self.root / f"{name.replace('/', '-')}.md").write_text("a plan\n", encoding="utf-8")
            run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", f"work on {name}")
        run(self.root, "switch", "-q", "main")
        place = logs.run_dir(self.root) / "landing"
        place.mkdir(parents=True, exist_ok=True)
        (place / f"{name.replace('/', '__')}.json").write_text(json.dumps({"branch": name, "message": name}),
                                                               encoding="utf-8")

    def queued(self) -> list[str]:
        return sorted(one.stem.replace("__", "/") for one in (logs.run_dir(self.root) / "landing").glob("*.json"))

    def test_a_branch_is_not_refused_for_a_gate_trunk_fails_alone_and_it_stays_queued(self) -> None:
        self.branch("launch/a-plan")
        self.branch("launch/b-plan")
        written = self.harbourmaster.landings()
        self.assertEqual([e.kind for e in written], [], "nothing is said against either branch")
        self.assertEqual(self.queued(), ["launch/a-plan", "launch/b-plan"])
        held = self.harbourmaster.trunk_gate()
        self.assertIn("the date test", held["why"])
        self.assertEqual(held["commit"], self.head("origin/main"))

    def test_trunk_is_red_from_then_on_and_the_mender_is_told_what_the_gate_said(self) -> None:
        self.branch("launch/a-plan")
        self.harbourmaster.landings()
        verdict, lines, why, said = self.harbourmaster.watch_trunk()
        self.assertEqual(verdict, "red")
        self.assertEqual([e.kind for e in lines], ["trunk-red"])
        self.assertIn("fails the full gate by itself", why)
        self.assertIn("the date test", said["gate"])
        mender = load_mender()
        red = logs.Entry("trunk-red", {"commit": said["commit"]}, t="2026-12-16T06:00:00Z")
        told = mender.trunk_turn("red", said, [red], lambda commit: {})
        self.assertIn("the date test", told["gate"])
        asked = mender.prompt("trunk", self.root, "mend/x", told)
        self.assertIn("the project's own full gate", asked)
        self.assertIn("reads the machine's date or clock", asked)

    def test_a_mend_queued_behind_the_work_that_waits_for_it_lands_and_then_so_does_the_work(self) -> None:
        self.branch("launch/a-plan")
        self.assertEqual(self.harbourmaster.landings(), [])
        self.branch("stage/mend-the-date-test", fixes=True)  # sorts after the plan, as a fix usually does
        first = self.harbourmaster.landings()
        self.assertEqual([(e.kind, e.fields["branch"]) for e in first], [("landed", "stage/mend-the-date-test")],
                         "the plan was gated once against this trunk and is not gated again until it moves")
        self.assertEqual(self.harbourmaster.watch_trunk()[0], "unverified", "trunk moved: it is no longer red here")
        second = self.harbourmaster.landings()
        self.assertEqual([(e.kind, e.fields["branch"]) for e in second], [("landed", "launch/a-plan")])
        self.assertEqual(self.queued(), [])

    def branch_again(self, name: str) -> None:
        place = logs.run_dir(self.root) / "landing"
        place.mkdir(parents=True, exist_ok=True)
        (place / f"{name.replace('/', '__')}.json").write_text(json.dumps({"branch": name, "message": name}),
                                                               encoding="utf-8")

    def test_a_branch_that_breaks_a_gate_trunk_passes_is_still_refused(self) -> None:
        run(self.root, "rm", "-q", "rotted")
        run(self.root, "commit", "-q", "-m", "trunk passes its gate")
        run(self.root, "push", "-q", "origin", "main")
        run(self.root, "fetch", "-q", "origin")
        run(self.root, "switch", "-q", "-c", "launch/breaks-it", "origin/main")
        (self.root / "rotted").write_text("its own fault\n", encoding="utf-8")
        run(self.root, "add", "rotted")
        run(self.root, "commit", "-q", "-m", "a branch with a fault of its own")
        run(self.root, "switch", "-q", "main")
        self.branch_again("launch/breaks-it")
        written = self.harbourmaster.landings()
        self.assertEqual([(e.kind, e.fields["branch"]) for e in written], [("land-refused", "launch/breaks-it")])
        self.assertEqual(self.harbourmaster.trunk_gate().get("why"), "", "trunk was looked at, and passes")
        self.assertEqual(self.queued(), [])


if __name__ == "__main__":
    unittest.main()
