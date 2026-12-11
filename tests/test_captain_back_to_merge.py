"""A slice taken up again at its merge asks again, and a wait on another slice's merge is the fleet's to tick.

poop-acheivment-chart's QST30 was refused on a red trunk with its gate closed, was run again from the top when
trunk turned green, and that run was the last it was allowed. Its QST19 and QST20 were parked on *QST29 merged
to trunk; then retry*, a need written for a person about something the log says.
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest

import checkout_packages  # noqa: F401
from captain_fixture import WORKS, Fixture

from slipwai import logs

OLD = "2026-12-09T15:23:49Z"


class BackToItsMergeTest(Fixture):
    def at_its_merge(self) -> str:
        """ORD-01 with its mark set and its demo accepted at its head, refused once for a red trunk."""
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@local"]
        subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", "the skeleton"], cwd=self.root, check=False)
        subprocess.run(["git", "branch", "slice/ORD-01"], cwd=self.root, check=False)
        head = subprocess.run(["git", "rev-parse", "slice/ORD-01"], cwd=self.root, capture_output=True,
                              text=True, check=False).stdout.strip()
        self.deck("ORD", logs.entry("claimed", fairway="ORD", slice="ORD-01", t=OLD),
                  logs.entry("mark-set", fairway="ORD", slice="ORD-01", mark="Placed", t=OLD),
                  logs.entry("demo", fairway="ORD", slice="ORD-01", verdict="accepted", commit=head, t=OLD),
                  logs.entry("request", fairway="ORD", id="merge-ORD-01", what="merge", slice="ORD-01",
                             detail="merge slice/ORD-01 into trunk after the full gate", t=OLD))
        self.harbour(logs.entry("refused", harbour=True, fairway="ORD", request="merge-ORD-01", t=OLD,
                                why="trunk is red, and nothing merges onto a red trunk", resolve=False))
        return head

    def test_it_asks_for_its_merge_again_and_no_run_is_spent(self) -> None:
        self.budget(minutes=5, attempts=2)
        self.at_its_merge()
        done = self.captain("ORD", self.sail(WORKS))
        mine = [e for e in self.read("ORD") if str(e.fields.get("slice", "")) == "ORD-01"]
        self.assertNotIn("dispatched", [e.kind for e in mine], done.stdout)
        # Asked again under the id it asked under before; nothing answers here, which is the harbour's to do.
        self.assertEqual([str(e.fields["id"]) for e in mine if e.kind == "request"], ["merge-ORD-01"] * 2)
        self.assertIn("no run spent", done.stdout)

    def test_a_slice_whose_branch_moved_since_its_demo_is_run_as_it_always_was(self) -> None:
        self.budget(minutes=5, attempts=2)
        self.at_its_merge()
        (self.root / "service.txt").write_text("changed\n", encoding="utf-8")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@local"]
        subprocess.run([*git, "checkout", "--quiet", "slice/ORD-01"], cwd=self.root, check=False)
        subprocess.run([*git, "add", "service.txt"], cwd=self.root, check=False)
        subprocess.run([*git, "commit", "--quiet", "-m", "code after the demo"], cwd=self.root, check=False)
        subprocess.run([*git, "checkout", "--quiet", "main"], cwd=self.root, check=False)
        done = self.captain("ORD", self.sail(WORKS))
        self.assertIn("dispatched", [e.kind for e in self.read("ORD")], done.stdout)


class WaitsOnAMergeTest(Fixture):
    def person_need(self, said: str) -> dict:
        """The need the captain would carry, asked of the project's own copy in a process of its own."""
        asked = ("import json, sys; sys.path.insert(0, 'scripts/agents'); import captain; "
                 "print(json.dumps(captain.person_need(sys.argv[1])))")
        done = subprocess.run([sys.executable, "-c", asked, said], capture_output=True, text=True, cwd=self.root,
                              check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout.strip().splitlines()[-1])

    def test_a_need_that_opens_with_a_charted_slice_merging_is_the_fleet_s(self) -> None:
        need = self.person_need("ORD-02 merged to trunk; then retry BIL-01 from its tasks")
        self.assertEqual((need["by"], need.get("check")), ("fleet", {"kind": "merged", "slice": "ORD-02"}))
        self.assertEqual(logs.unplain(str(need["plain"])), "")

    def test_any_other_need_stays_a_person_s(self) -> None:
        for said in ("XYZ-9 merged to trunk; then retry", "Seed the story again on the head, then let it merge"):
            self.assertEqual(self.person_need(said)["by"], "person", said)


if __name__ == "__main__":
    unittest.main()
