"""A hand-back's need and question carry a plain line, and `fleet.py tell --need` refuses one without it (#172).

manda's board was written in the slice agent's words for another agent: file paths, line numbers,
`maxReceiveCount`, `S110-decide-2: docs/event-model/model.yaml, per D523: …`. Whoever used only the board could
not tell what was asked or why it was theirs. The plain line is held to the rule a decision's **In short** is.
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

from slipwai import logs, talk
from slipwai.assets import TOOLKIT_ROOT

PLAIN = "The several-signatories screen cannot be tried, because the staff list has only two people."


class PlainTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(TOOLKIT_ROOT / "scripts/agents", self.root / "scripts/agents")
        (self.root / "project.json").write_text(json.dumps({"layout": {"delivery": "."}}), encoding="utf-8")
        (self.root / "specs/ordering").mkdir(parents=True)
        (self.root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        self.log = logs.deck_path(self.root, "ordering", "ORD")
        self.log.parent.mkdir(parents=True)
        self.log.write_text(logs.entry("claimed", fairway="ORD", slice="ORD-01").line(), encoding="utf-8")

    def tell(self, *argv: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.root / "scripts/agents/fleet.py"), "tell", "ORD", *argv],
                              capture_output=True, text=True, cwd=self.root, check=False)

    def told(self) -> logs.Entry:
        return self.lines("told")[-1]

    def lines(self, kind: str) -> list[logs.Entry]:
        return [e for e in logs.fold(self.log.read_text(encoding="utf-8").splitlines()) if e.kind == kind]

    def test_a_need_carries_its_plain_line(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "a third BD in seed/staff.json", "--plain", PLAIN,
                         "--check", "text:seed/staff.json:Priya", "the walk could not reach it")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.told().fields["needs"][0]["plain"], PLAIN)

    def test_a_need_without_one_or_with_a_path_in_it_is_refused(self) -> None:
        for argv in (("--need", "a third BD", "--check", "text:seed/staff.json:Priya", "no plain"),
                     ("--need", "a third BD", "--plain", "Add Priya to apps/app/seed/staff.json.", "a path"),
                     ("--need", "one", "--need", "two", "--plain", PLAIN, "one plain for two needs")):
            with self.subTest(argv=argv):
                done = self.tell("--slice", "ORD-01", *argv)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("--plain", done.stderr)
        self.assertEqual(self.lines("told"), [], "nothing was written")

    def test_a_question_asked_for_a_decision_carries_the_need_s_plain_line(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "a follow-up slice for the help links", "--plain", PLAIN,
                         "--check", "decide", "a follow-up slice is recommended")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.lines("question")[-1].fields["plain"], PLAIN)

    def test_a_model_patch_is_not_asked_as_a_question(self) -> None:
        """manda's careen handed back a patch that brought the model in line with events.ts, and it was asked
        as a decision nobody needed to make; it lands with the careen's merge."""
        done = self.tell("--slice", "ORD-01", "--need",
                         "apply specs/ordering/slices/ORD-01/handback/model-frame.patch", "--plain", PLAIN,
                         "--check", "text:docs/event-model/model.yaml:name: OrderPlaced", "the frame is the host's")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.lines("question"), [])
        self.assertNotIn("decide", self.told().fields["needs"][0])


class AboutTest(PlainTest):
    """Lines record what they are about, so the board files them under the right feature."""

    def test_a_session_s_note_records_its_slice_without_being_told_to(self) -> None:
        env = {**os.environ, "SLIPWAI_FAIRWAY": "ORD", "SLIPWAI_SLICE": "ORD-01"}
        done = subprocess.run([sys.executable, str(self.root / "scripts/agents/fleet.py"), "tell", "ORD",
                               "For the host: the seed needs a third person"],
                              capture_output=True, text=True, cwd=self.root, check=False, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((self.told().fields.get("slice"), self.told().fields.get("by")), ("ORD-01", "session"))

    def test_a_person_says_which_feature_and_the_line_records_it(self) -> None:
        env = {key: value for key, value in os.environ.items() if key not in ("SLIPWAI_FAIRWAY", "SLIPWAI_SLICE")}
        done = subprocess.run([sys.executable, str(self.root / "scripts/agents/fleet.py"), "tell", "ORD",
                               "--feature", "ordering", "look at the basket next"],
                              capture_output=True, text=True, cwd=self.root, check=False, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        # A person's words go where the board's go: the captain's inbox, signed, to be delivered with a receipt.
        # The `told` the log has always had is written by the captain that delivers it, not by the command.
        home = talk.place(logs.run_dir(self.root), "ORD")
        sent = talk.inbox(home)
        self.assertEqual([(one["kind"], one["from"], one["text"], one.get("feature")) for one in sent],
                         [("say", "person", "look at the basket next", "ordering")])
        self.assertTrue(talk.genuine(home, sent[0]))
        self.assertIn("sent to ORD", done.stdout)
        self.assertEqual([e for e in logs.fold(self.log.read_text(encoding="utf-8").splitlines())
                          if e.kind == "told"], [])


if __name__ == "__main__":
    unittest.main()
