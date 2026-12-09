"""A merge refused twice for one thing, with nothing changed between, is not asked for a third time."""
from __future__ import annotations

import subprocess
import unittest

import checkout_packages  # noqa: F401
from captain_fixture import WORKS, Fixture


class UnmovedTest(Fixture):
    def test_a_second_refusal_after_a_run_that_changed_nothing_is_not_asked_a_third_time(self) -> None:
        """poop-acheivment-chart's QST2 asked three times in ten minutes for the merge of one commit."""
        self.budget(minutes=5, attempts=3)
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@local", "commit", "--quiet",
                        "--allow-empty", "-m", "the skeleton"], cwd=self.root, check=False)
        subprocess.run(["git", "branch", "slice/ORD-01"], cwd=self.root, check=False)
        for asked in (0, 1, 2):
            self.refuse("ORD-01", "it conflicts in package-lock.json", resolve=True, asked=asked)
        done = self.captain("ORD", self.sail(WORKS))
        asked_for = [str(e.fields["id"]) for e in self.read("ORD") if e.kind == "request"]
        self.assertEqual(asked_for, ["merge-ORD-01", "merge-ORD-01-1"], done.stdout)
        [parked] = [e for e in self.read("ORD") if e.kind == "parked"]
        self.assertIn("changed nothing on the branch", str(parked.fields["why"]))
        self.assertIn("turned down twice", str(parked.fields["plain"]))


if __name__ == "__main__":
    unittest.main()
