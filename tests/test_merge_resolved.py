"""A branch that merged trunk lands as it resolved it, and the mender answers for a gate it failed.

poop-acheivment-chart's QST2 stopped for sixteen hours on a lint error that was never on its branch: it had
merged trunk and resolved the composition root by hand, the harbourmaster's rebase dropped that merge, the
mender settled the same conflict another way, and lint refused what it left.
"""
from __future__ import annotations

import os
import sys
import unittest

import checkout_packages  # noqa: F401
from harbourmaster_fixture import MergeFixture

#: A fake mender whose first answer holds both changes in an order the gate refuses, and whose second —
#: sent with what the gate said — puts them in the order it takes. `FAKE_MEND=stuck` never does.
ORDERING = """import json, os, sys
told = json.load(open(sys.argv[2]))
assert sys.argv[1] == "conflict" and told["paths"] == ["service.txt"], (sys.argv, told)
again = "out of order" in told.get("gate", "")
right = again and os.environ.get("FAKE_MEND") != "stuck"
open("service.txt", "w").write("one\\ntrunk\\nslice\\n" if right else "one\\nslice\\ntrunk\\n")
"""


class ResolvedOnTheBranchTest(MergeFixture):
    """poop-acheivment-chart's QST2: it merged trunk into its branch and resolved the composition root by
    hand, the rebase dropped that merge, the mender settled the conflict again in an order lint refused, and
    the slice was sent back three times to a branch that passed."""

    GATE = ("verify:\n\t@if [ \"$$(sed -n 2p service.txt)\" = slice ] && grep -q '^trunk' service.txt; "
            "then echo 'service.txt: lines out of order'; exit 1; fi\n")

    def diverge(self) -> None:
        self.slice_branch("ORD-01", "service.txt", "one\nslice\n")
        self.git("checkout", "--quiet", "main")
        (self.root / "service.txt").write_text("one\ntrunk\n", encoding="utf-8")
        self.commit("trunk moved meanwhile")
        self.git("checkout", "--quiet", "parked-elsewhere")

    def mender(self, what: str) -> None:
        fake = self.root.parent / f"{self.root.name}-ordering.py"
        fake.write_text(ORDERING, encoding="utf-8")
        self.addCleanup(fake.unlink, True)
        for name, value in (("SLIPWAI_MENDER", f"{sys.executable} {fake}"), ("FAKE_MEND", what)):
            os.environ[name] = value
            self.addCleanup(os.environ.pop, name, None)

    def lines(self, kind: str) -> list[dict]:
        return [entry.fields for entry in self.harbour() if entry.kind == kind]

    def test_a_branch_that_merged_trunk_lands_as_it_resolved_it_with_no_merge_commit(self) -> None:
        self.mender("stuck")
        self.diverge()
        self.git("checkout", "--quiet", "slice/ORD-01")
        self.assertNotEqual(self.git("merge", "main").returncode, 0)
        (self.root / "service.txt").write_text("one\ntrunk and slice, as the slice put them\n", encoding="utf-8")
        self.commit("merge trunk, both kept")
        (self.root / "more.txt").write_text("after the merge\n", encoding="utf-8")
        self.commit("and carried on")
        self.git("checkout", "--quiet", "parked-elsewhere")
        self.ask("ORD-01")
        done = self.run_once()
        self.assertEqual(self.answer().kind, "granted", done.stdout + done.stderr)
        self.assertEqual(self.git("show", "main:service.txt").stdout, "one\ntrunk and slice, as the slice put them\n")
        self.assertEqual(self.git("diff", "--stat", "slice/ORD-01", "main").stdout, "")
        self.assertEqual(self.git("rev-list", "--merges", "--count", "main").stdout.strip(), "0")
        self.assertEqual(self.lines("mend"), [], "nothing was left for the mender to settle")

    def test_trunk_moving_after_the_branch_merged_it_is_still_rebased_over(self) -> None:
        self.diverge()
        self.git("checkout", "--quiet", "slice/ORD-01")
        self.git("merge", "main")
        (self.root / "service.txt").write_text("one\ntrunk\nand the slice\n", encoding="utf-8")
        self.commit("merge trunk, both kept")
        self.git("checkout", "--quiet", "main")
        (self.root / "later.txt").write_text("trunk again\n", encoding="utf-8")
        self.commit("trunk moved once more")
        self.git("checkout", "--quiet", "parked-elsewhere")
        self.ask("ORD-01")
        done = self.run_once()
        self.assertEqual(self.answer().kind, "granted", done.stdout + done.stderr)
        self.assertEqual(self.git("show", "main:service.txt").stdout, "one\ntrunk\nand the slice\n")
        self.assertEqual(self.git("show", "main:later.txt").stdout, "trunk again\n")
        self.assertEqual(self.git("rev-list", "--merges", "--count", "main").stdout.strip(), "0")

    def test_a_gate_that_fails_on_what_the_mender_left_is_the_mender_s_to_answer_first(self) -> None:
        self.mender("orders")
        self.diverge()
        self.ask("ORD-01")
        done = self.run_once()
        self.assertEqual(self.answer().kind, "granted", done.stdout + done.stderr)
        self.assertEqual(self.git("show", "main:service.txt").stdout, "one\ntrunk\nslice\n")
        self.assertEqual(len(self.lines("mend")), 2)
        self.assertIn("out of order", self.lines("mend")[1]["gate"])

    def test_a_refusal_after_the_mender_s_hand_says_so_and_says_a_merge_is_enough(self) -> None:
        self.mender("stuck")
        self.diverge()
        self.ask("ORD-01")
        self.run_once()
        answer = self.answer()
        self.assertEqual(answer.kind, "refused")
        why = str(answer.fields["why"])
        self.assertIn("the full gate failed", why)
        self.assertIn("The mender settled a conflict in service.txt", why)
        self.assertIn("Merging trunk into the branch", why)


if __name__ == "__main__":
    unittest.main()
