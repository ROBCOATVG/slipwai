"""A fleet that has stopped is said on the board, and the session reading feedback is shown at work.

One project's machine restarted for a system update while its streams were idle. The merge process went
with it, the board looked as it had, and feedback a person then sent had nothing left to build it and
nothing saying so.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai import feedback, fleet_halt, logs
from slipwai.feedback_card import SCRIPT, STYLE, card, list_html
from slipwai.feedback_reading import COMMAND


def gone() -> int:
    """The pid of a process that has ended."""
    child = subprocess.Popen([sys.executable, "-c", "pass"])
    child.wait()
    return child.pid


class Fleet(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.running = logs.run_dir(self.root) / "running"
        self.running.mkdir(parents=True)

    def lit(self, name: str, pid: int, left: str = "", code: int = 0) -> None:
        (self.running / f"{name}.pid").write_text(f"{pid}\n", encoding="utf-8")
        (self.running / f"{name}.out").write_text("a line\n", encoding="utf-8")
        if left:
            (self.running / f"{name}.exit").write_text(json.dumps({"at": left, "why": "nothing to start",
                                                                   "code": code}), encoding="utf-8")

    def confirmed(self) -> feedback.Item:
        item = feedback.capture(self.root, "the closing date is a day out", {"slice": "L01"})
        item.fields.update(route="defect", about="the closing date", proposed="2026-10-21T11:06:40Z",
                           confirmed="2026-10-21T11:08:00Z",
                           became="docs/intake/the-closing-date-feedback (more work for ordering, after L01)")
        feedback.write(item)
        return item


class StoppedTest(Fleet):
    def test_a_fleet_at_work_one_never_started_and_one_a_person_stopped_say_nothing(self) -> None:
        self.assertEqual(fleet_halt.found(self.root), {})  # never started, or stopped: no pid file is left
        self.lit("harbourmaster", os.getpid())
        self.lit("captain-ORD", os.getpid())
        self.assertEqual(fleet_halt.found(self.root), {})
        self.assertEqual(fleet_halt.card(self.root, []), "")

    def test_a_merge_process_that_is_gone_with_its_pid_file_left_is_a_fleet_that_died(self) -> None:
        self.lit("harbourmaster", gone())
        self.lit("captain-ORD", gone(), left="2026-12-14T17:01:25Z")
        said = fleet_halt.found(self.root, started=0)
        self.assertEqual((said["state"], said["restarted"]), (fleet_halt.DIED, False))
        html = fleet_halt.card(self.root, [{"slice": "L01", "state": "working"}])
        self.assertIn("Nothing is building", html)
        self.assertIn("Start building again", html)
        self.assertIn("1 slice is not finished", html)

    def test_a_machine_that_came_up_after_the_last_line_is_named_as_why(self) -> None:
        self.lit("harbourmaster", gone())
        up = time.time() + 60
        said = fleet_halt.found(self.root, started=up)
        self.assertEqual((said["state"], said["restarted"], said["at"]), (fleet_halt.DIED, True, up))
        self.assertFalse(fleet_halt.found(self.root, started=time.time() - 3600)["restarted"])

    def test_every_stream_ended_cleanly_under_a_live_merge_process_is_finished_and_calm(self) -> None:
        self.lit("harbourmaster", os.getpid())
        self.lit("captain-ORD", gone(), left="2026-12-14T17:01:25Z")
        self.assertEqual(fleet_halt.found(self.root)["state"], fleet_halt.FINISHED)
        html = fleet_halt.card(self.root, [])
        self.assertIn("Every stream finished what it had", html)
        self.assertIn("ORD · done", html)
        self.assertNotIn("Start building again", html)

    def test_a_captain_that_left_badly_or_without_a_word_is_not_called_finished(self) -> None:
        self.lit("harbourmaster", os.getpid())
        self.lit("captain-ORD", gone(), left="2026-12-14T17:01:25Z", code=1)
        self.assertEqual(fleet_halt.found(self.root), {})
        self.lit("captain-BIL", gone())
        self.assertEqual(fleet_halt.found(self.root), {})

    def test_leaving_it_stopped_clears_only_the_pid_files_of_processes_that_are_gone(self) -> None:
        self.lit("harbourmaster", gone())
        self.lit("captain-ORD", os.getpid())
        self.assertEqual(fleet_halt.forget(self.root), 1)
        self.assertEqual([one.name for one in self.running.glob("*.pid")], ["captain-ORD.pid"])
        self.assertEqual(fleet_halt.found(self.root), {})

    def test_a_clock_names_the_day_when_it_is_not_today(self) -> None:
        now = datetime(2026, 12, 15, 10, 0)
        self.assertEqual(fleet_halt.clock(datetime(2026, 12, 15, 9, 44).timestamp(), now), "09:44")
        self.assertEqual(fleet_halt.clock(datetime(2026, 12, 14, 17, 1).timestamp(), now), "14 Dec 17:01")


class FeedbackCardTest(Fleet):
    def test_confirmed_feedback_reads_as_waiting_while_nothing_builds(self) -> None:
        item = self.confirmed()
        self.assertIn("the fleet models and charts it", feedback.carried(item))
        self.assertTrue(feedback.carried(item, False).startswith("waiting: nothing is building"))
        self.lit("harbourmaster", gone())
        stopped = list_html(self.root, [], {"running": False}, False)
        self.assertIn("Nothing is building, so confirmed items will wait.", stopped)
        self.assertIn("waiting: nothing is building", stopped)
        self.assertIn('data-halt="start"', stopped)
        going = list_html(self.root, [], {"running": True}, False)
        self.assertNotIn("Nothing is building", going)
        self.assertNotEqual(stopped.split('data-said="', 1)[1].split('"', 1)[0],
                            going.split('data-said="', 1)[1].split('"', 1)[0], "the list repaints when it starts")

    def test_a_stopped_fleet_with_nothing_waiting_on_it_adds_no_line_to_the_card(self) -> None:
        self.assertNotIn("Nothing is building", list_html(self.root, [], {"running": False}, False))

    def test_what_is_owed_counts_proposals_and_confirmed_items_not_yet_slices(self) -> None:
        self.confirmed()
        asked = feedback.capture(self.root, "the total is wrong", {"slice": "L01"})
        asked.fields.update(route="defect", proposed="2026-10-21T11:06:40Z")
        feedback.write(asked)
        self.assertEqual(fleet_halt.owed(self.root, []),
                         ["1 feedback proposal waits for you to confirm",
                          "1 confirmed feedback item waits to become slices"])

    def test_the_reading_log_sits_outside_the_list_the_poll_swaps(self) -> None:
        html = card(self.root, [], {}, False)
        self.assertLess(html.index('id="feedback-reading"'), html.index('id="feedback-list"'))
        self.assertNotIn("feedback-reading", list_html(self.root, [], {}, False))
        self.assertIn("/stage.json?since=", SCRIPT)
        self.assertIn(f"found.command !== '{COMMAND}'", SCRIPT)
        self.assertIn("#feedback-reading", STYLE)


if __name__ == "__main__":
    unittest.main()
