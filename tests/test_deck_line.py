"""The door a slice's session writes its `mark-set` and `demo` lines through.

game-club-manager's TB1 was built and accepted and could not say so: there was no command for either line,
the session appended them by hand, and its harness refused a session editing the record it is judged by.
The command is held to what a hand never was — the chart's `sets`, and the three verdicts a demo can have.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import logs
from slipwai.assets import TOOLKIT_ROOT

AGENTS = TOOLKIT_ROOT / "scripts/agents"
CHART = """slices:
  TB1:
    fairway: tables
    sets: [ClubWeekSet]
    steers_by: []
  TB2:
    fairway: tables
    sets: [TableBooked]
    steers_by: [ClubWeekSet]
"""


class DeckLineTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tree = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tree, True)
        (self.tree / "scripts/agents").mkdir(parents=True)
        for name in ("deck_line.py", "clearance.py", "logs.py", "capabilities.py", "careen.py"):
            shutil.copy(AGENTS / name, self.tree / "scripts/agents" / name)
        (self.tree / "project.json").write_text("{}", encoding="utf-8")
        (self.tree / "specs/001-club").mkdir(parents=True)
        (self.tree / "specs/001-club/chart.yaml").write_text(CHART, encoding="utf-8")

    def run_line(self, *argv: str, fairway: str = "") -> subprocess.CompletedProcess[str]:
        env = {key: value for key, value in os.environ.items() if key != "SLIPWAI_FAIRWAY"}
        with mock.patch.dict(os.environ, env | ({"SLIPWAI_FAIRWAY": fairway} if fairway else {}), clear=True):
            return subprocess.run([sys.executable, "-B", "scripts/agents/deck_line.py", *argv], cwd=self.tree,
                                  capture_output=True, text=True, check=False, env=dict(os.environ))

    def deck(self, fairway: str = "tables") -> list[logs.Entry]:
        path = logs.deck_path(self.tree, "001-club", fairway)
        return logs.fold(path.read_text(encoding="utf-8").splitlines()) if path.is_file() else []

    def test_a_mark_the_chart_says_the_slice_sets_is_written_to_its_fairway_s_log(self) -> None:
        done = self.run_line("mark-set", "--slice", "TB1", "--mark", "ClubWeekSet")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("mark-set: TB1 — ClubWeekSet", done.stdout)
        [line] = self.deck()
        self.assertEqual((line.kind, line.fields["slice"], line.fields["mark"], line.fields["fairway"]),
                         ("mark-set", "TB1", "ClubWeekSet", "tables"))

    def test_a_mark_another_slice_sets_is_refused_and_nothing_is_written(self) -> None:
        done = self.run_line("mark-set", "--slice", "TB1", "--mark", "TableBooked")
        self.assertEqual(done.returncode, 1)
        self.assertIn("the chart says TB1 sets ClubWeekSet, not 'TableBooked'", done.stderr)
        self.assertEqual(self.deck(), [])

    def test_a_slice_the_chart_does_not_hold_is_refused(self) -> None:
        done = self.run_line("demo", "--slice", "TB9", "--verdict", "accepted")
        self.assertEqual(done.returncode, 1)
        self.assertIn("TB9 is not a slice on specs/001-club/chart.yaml", done.stderr)

    def test_a_demo_carries_one_of_the_three_verdicts(self) -> None:
        self.assertEqual(self.run_line("demo", "--slice", "TB1", "--verdict", "accepted", "--by",
                                       "sail-demo-hand", "--log", "specs/001-club/slices/TB1/demo-log.md")
                         .returncode, 0)
        self.assertEqual(self.deck()[0].fields["by"], "sail-demo-hand")
        refused = self.run_line("demo", "--slice", "TB1", "--verdict", "fine")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("deck_line: no `demo` line for TB1", refused.stderr)
        self.assertEqual([(e.kind, e.fields["verdict"]) for e in self.deck()], [("demo", "accepted")])

    def test_the_captain_s_fairway_is_where_a_dispatched_session_s_line_goes(self) -> None:
        self.assertEqual(self.run_line("demo", "--slice", "TB1", "--verdict", "behaviour",
                                       fairway="clubs").returncode, 0)
        self.assertEqual([e.fields["fairway"] for e in self.deck("clubs")], ["clubs"])
        self.assertEqual(self.deck("tables"), [])

    def test_named_a_further_feature_the_line_goes_to_the_one_chart_s_log(self) -> None:
        """A further feature has no chart of its own: naming it was refused as "no feature has a chart"."""
        done = self.run_line("mark-set", "--slice", "TB1", "--mark", "ClubWeekSet", "--feature", "002-further")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([e.kind for e in self.deck()], ["mark-set"])
        self.assertFalse(logs.deck_path(self.tree, "002-further", "tables").exists())

    def test_a_stowed_line_names_its_stage_and_what_was_left(self) -> None:
        done = self.run_line(
            "stowed", "--slice", "TB1", "--from", "implement", "--what", "3 items; budget 40 min, spent 52"
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        [line] = self.deck()
        self.assertEqual((line.kind, line.fields["slice"], line.fields["from"], line.fields["what"]),
                         ("stowed", "TB1", "implement", "3 items; budget 40 min, spent 52"))
        done = self.run_line("stowed", "--slice", "TB9", "--from", "implement", "--what", "1 item")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(len(self.deck()), 1)

    def test_a_fairway_s_careen_has_its_demo_written_though_no_chart_lists_it(self) -> None:
        """manda's modelling-careen parked seven times with every row done: the captain asked for its `demo`
        line, as `/careen` says, and this door refused it as a slice on no chart (issue 170)."""
        refused = self.run_line("demo", "--slice", "tables-careen", "--verdict", "accepted")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("no fairways/tables/careen.md", refused.stderr)
        (self.tree / "fairways/tables").mkdir(parents=True)
        (self.tree / "fairways/tables/careen.md").write_text("# The careen\n", encoding="utf-8")
        done = self.run_line("demo", "--slice", "tables-careen", "--verdict", "accepted")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([(e.kind, e.fields["slice"], e.fields["verdict"]) for e in self.deck()],
                         [("demo", "tables-careen", "accepted")])
        marked = self.run_line("mark-set", "--slice", "tables-careen", "--mark", "ClubWeekSet")
        self.assertEqual(marked.returncode, 1, "a careen sets no mark")


if __name__ == "__main__":
    unittest.main()


class StageLineTest(DeckLineTest):
    """A stage's `decision` and `question`: colleague-feed's launch appended both by hand, then a `park` — a
    harbour-log kind — that every reader refused, and its captain would not start."""

    def test_a_question_goes_to_the_named_fairway_s_log_on_the_chart_slice(self) -> None:
        done = self.run_line("question", "--feature", "001-club", "--fairway", "tables", "--id", "Q1",
                             "--what", "Is a booking private to its member?",
                             "--plain", "Can members see each other's bookings?")
        self.assertEqual(done.returncode, 0, done.stderr)
        [line] = self.deck()
        self.assertEqual((line.kind, line.fields["id"], line.fields["slice"], line.fields["plain"]),
                         ("question", "Q1", "chart", "Can members see each other's bookings?"))
        self.assertRegex(line.t, r"Z$", "the log's own instant, so it sorts with every other line")

    def test_a_decision_is_written_and_the_feature_found_when_only_one_has_a_spec(self) -> None:
        (self.tree / "specs/001-club/spec.md").write_text("# Club\n", encoding="utf-8")
        done = self.run_line("decision", "--fairway", "tables", "--id", "D1", "--what", "One context, Tables.")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([(line.kind, line.fields["id"]) for line in self.deck()], [("decision", "D1")])

    def test_what_a_reader_could_not_use_is_refused_and_nothing_is_written(self) -> None:
        for argv, said in ((("--fairway", "Tables!", "--id", "Q1"), "not a fairway's name"),
                           (("--fairway", "tables", "--id", "Q 1"), "not an id"),
                           (("--fairway", "tables", "--id", "Q1", "--plain", "See FR-001."), "it names 'FR-001'")):
            done = self.run_line("question", "--feature", "001-club", *argv, "--what", "Who sees it?")
            self.assertEqual(done.returncode, 1, argv)
            self.assertIn(said, done.stderr)
        done = self.run_line("question", "--feature", "002-none", "--fairway", "tables", "--id", "Q1", "--what", "?")
        self.assertIn("there is no specs/002-none/", done.stderr)
        self.assertEqual(self.deck(), [])

    def test_a_read_is_the_receipt_for_a_told_the_log_holds_and_is_written_once(self) -> None:
        path = logs.deck_path(self.tree, "001-club", "tables")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(logs.entry("told", fairway="tables", message="Bookings are private to their member.").line(),
                        encoding="utf-8")
        [told] = self.deck()  # its instant is stamped as the line is written
        for _ in range(2):
            done = self.run_line("read", "--feature", "001-club", "--fairway", "tables", "--told", told.t)
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("has its receipt already", done.stdout)
        self.assertEqual([(line.kind, line.fields.get("told")) for line in self.deck()],
                         [("told", None), ("read", told.t)])

    def test_a_read_for_a_told_nobody_sent_is_refused(self) -> None:
        done = self.run_line("read", "--feature", "001-club", "--fairway", "tables", "--told", "2026-12-22T09:00:00Z")
        self.assertEqual(done.returncode, 1)
        self.assertIn("has no `told` at 2026-12-22T09:00:00Z", done.stderr)
        self.assertEqual(self.deck(), [])

    def test_there_is_no_door_for_a_park(self) -> None:
        done = self.run_line("park", "--feature", "001-club", "--fairway", "tables", "--id", "Q1", "--what", "?")
        self.assertEqual(done.returncode, 2, "a stage says a park; it never writes one")
