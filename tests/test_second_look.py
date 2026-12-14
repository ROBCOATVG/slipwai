"""A slice that keeps failing is looked at before a person is asked, and its stop holds no other slice.

One project's stream sat for three hours with four slices ready: the one slice in flight had used its
runs, its park named no slice because it was the only one running, and a park that names no slice holds the
stream. The last of its runs had gone on seeding a story again. A second stream stopped on a handed-back
question that had been given the id of a decision already made.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401
from captain_fixture import CHART, WORKS, Fixture, fake_drive

from slipwai import logs
from slipwai.assets import TOOLKIT_ROOT

LOOK = "a second look after it stopped"
SEEDED_AGAIN = "it only seeded its story again"
OLD = "2026-12-09T15:23:49Z"
STALE = ("ORD-01 has a story and its `seeded` line was written before a commit that changed its code or its "
         "story, so it is not evidence of the branch's head. Seed it, then ask again")


class SecondLookTest(Fixture):
    def mine(self, kind: str) -> list[logs.Entry]:
        return [e for e in self.read("ORD") if e.kind == kind and str(e.fields.get("slice", "")) == "ORD-01"]

    def test_a_slice_that_misses_its_gate_gets_one_look_and_then_its_park_names_it(self) -> None:
        self.budget(minutes=5, attempts=1)
        done = self.captain("ORD", self.sail(fake_drive(demo=False)))
        looks = [e for e in self.mine("dispatched") if e.fields.get("free") == LOOK]
        self.assertEqual(len(looks), 1, done.stdout)
        self.assertIn("second look", done.stdout)
        parks = [e for e in self.read("ORD") if e.kind == "parked"]
        self.assertEqual([str(e.fields.get("slice", "")) for e in parks], ["ORD-01"],
                         "the only slice in flight holds itself, not its stream")

    def test_the_look_is_told_what_stopped_it_and_a_look_that_mends_it_carries_on_to_the_merge(self) -> None:
        self.budget(minutes=5, attempts=1)
        mended = self.root / "looked.txt"
        body = ("import os, pathlib, sys\n"
                f"mended = pathlib.Path({str(mended)!r})\n"
                "said = os.environ.get('SLIPWAI_RETRY', '')\n"
                "if 'a second look, not another run of the ladder' in said:\n"
                "    mended.write_text(said, encoding='utf-8')\n"
                "if not mended.exists():\n"
                "    sys.exit(0)\n" + WORKS)
        done = self.captain("ORD", self.sail(body))
        self.assertTrue(mended.exists(), done.stdout)
        self.assertIn("The fleet stopped this slice:", mended.read_text(encoding="utf-8"))
        self.assertEqual(len([e for e in self.mine("dispatched") if e.fields.get("free") == LOOK]), 1)
        self.assertTrue(self.mine("request"), done.stdout)
        self.assertFalse([e for e in self.read("ORD") if e.kind == "parked" and e.fields.get("cause") == "gate"],
                         done.stdout)

    def test_a_second_stop_after_the_look_gets_no_other(self) -> None:
        self.budget(minutes=5, attempts=1)
        sail = self.sail(fake_drive(demo=False))
        self.captain("ORD", sail)
        self.captain("ORD", sail)
        self.assertEqual(len([e for e in self.mine("dispatched") if e.fields.get("free") == LOOK]), 1)

    def test_a_slice_stopped_on_a_question_gets_no_look(self) -> None:
        self.budget(minutes=5, attempts=1)
        body = fake_drive(marks=False, demo=False).rstrip() + (
            "\nwith path.open('a', encoding='utf-8') as handle:\n"
            "    handle.write(json.dumps({'v': 1, 't': now, 'kind': 'question', 'fairway': fairway,\n"
            "                             'slice': slice_id, 'id': 'ORD-01-q1', 'what': 'which colour'}) + '\\n')\n")
        done = self.captain("ORD", self.sail(body))
        self.assertFalse([e for e in self.mine("dispatched") if e.fields.get("free") == LOOK], done.stdout)

    def test_seeding_a_story_again_costs_no_run(self) -> None:
        self.budget(minutes=5, attempts=2)
        self.refuse("ORD-01", STALE, resolve=True)
        done = self.captain("ORD", self.sail(WORKS))
        free = [str(e.fields.get("free", "")) for e in self.mine("dispatched")]
        self.assertIn(SEEDED_AGAIN, free, done.stdout)


class RunsThatMovedTest(Fixture):
    """The ceiling counts runs that left the branch where it was, and a much higher one counts them all."""

    def had(self, runs: int) -> None:
        self.deck("ORD", logs.entry("claimed", fairway="ORD", slice="ORD-01", t=OLD),
                  *[logs.entry("dispatched", fairway="ORD", slice="ORD-01", moved=True, t=OLD) for _ in range(runs)])

    def test_runs_that_moved_the_branch_leave_the_ceiling_where_it_was(self) -> None:
        self.budget(minutes=5, attempts=1)  # a ceiling of three
        self.had(5)
        done = self.captain("ORD", self.sail(WORKS))
        self.assertNotIn("runs since a person", done.stdout)
        self.assertEqual(len([e for e in self.read("ORD") if e.kind == "dispatched"]), 6, done.stdout)

    def test_a_slice_that_always_moves_and_never_finishes_is_still_stopped(self) -> None:
        self.budget(minutes=5, attempts=1)
        self.had(12)
        done = self.captain("ORD", self.sail(WORKS))
        self.assertIn("has had 12 runs since a person", done.stdout)

    def test_a_run_that_commits_on_its_branch_says_it_moved(self) -> None:
        self.budget(minutes=5, attempts=1)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@local"]
        subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", "the skeleton"], cwd=self.root, check=False)
        body = ("import subprocess\n"
                f"subprocess.run({git!r} + ['commit', '--quiet', '--allow-empty', '-m', 'work'], check=False)\n"
                + fake_drive(demo=False))
        done = self.captain("ORD", self.sail(body))
        ran = [e for e in self.read("ORD") if e.kind == "dispatched" and not e.fields.get("free")]
        self.assertTrue(ran and all(e.fields.get("moved") for e in ran), done.stdout)


class QuestionNumberTest(unittest.TestCase):
    def test_a_handed_back_question_takes_a_number_no_decision_has(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        shutil.copytree(TOOLKIT_ROOT / "scripts/agents", root / "scripts/agents")
        (root / "project.json").write_text(json.dumps({"layout": {"delivery": "."}}), encoding="utf-8")
        (root / "specs/ordering").mkdir(parents=True)
        (root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        log = logs.deck_path(root, "ordering", "ORD")
        log.parent.mkdir(parents=True)
        log.write_text(logs.entry("claimed", fairway="ORD", slice="ORD-01").line()
                       + logs.entry("decision", fairway="ORD", slice="ORD-01", id="ORD-01-decide-1",
                                    what="the reminder is mailed once", decided_by="sail-decide-skipper").line(),
                       encoding="utf-8")
        done = subprocess.run(
            [sys.executable, str(root / "scripts/agents/fleet.py"), "tell", "ORD", "--slice", "ORD-01",
             "--need", "a follow-up slice that mails the reminder",
             "--plain", "Reminders are not mailed yet, so nobody is told when one is due.",
             "--check", "decide", "the reminder needs a slice nobody has charted"],
            capture_output=True, text=True, cwd=root, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        asked = [e for e in logs.fold(log.read_text(encoding="utf-8").splitlines()) if e.kind == "question"]
        self.assertEqual([str(e.fields["id"]) for e in asked], ["ORD-01-decide-2"])

    def test_a_need_is_not_broadcast_to_every_stream(self) -> None:
        """One slice's session sent its hand-back with `--everyone`, three times, and four other streams were
        each given three questions that were not theirs."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        shutil.copytree(TOOLKIT_ROOT / "scripts/agents", root / "scripts/agents")
        (root / "project.json").write_text(json.dumps({"layout": {"delivery": "."}}), encoding="utf-8")
        (root / "specs/ordering").mkdir(parents=True)
        (root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        done = subprocess.run(
            [sys.executable, str(root / "scripts/agents/fleet.py"), "tell", "--everyone", "ORD", "--slice", "ORD-01",
             "--need", "a follow-up slice", "--check", "decide", "the reminder needs a slice nobody has charted"],
            capture_output=True, text=True, cwd=root, check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("go to the stream that slice is in", done.stderr)
        self.assertFalse(list((root / ".slipwai").rglob("*.jsonl")), "nothing was written to any stream")


if __name__ == "__main__":
    unittest.main()
