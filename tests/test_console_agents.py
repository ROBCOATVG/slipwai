"""The merge agent and the mender can be typed to: each a conversation of its own that reads and changes nothing."""
from __future__ import annotations

import json
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import agent_routes, console, console_agents, logs, planner_card, talk, trunk_story
from slipwai.captains_strip import SCRIPT as STRIP_SCRIPT
from slipwai.console_page import SCRIPT, console_card


class AgentsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(console.CONSOLES.clear)

    def test_each_agent_has_a_conversation_of_its_own_beside_the_project_s(self) -> None:
        project, merge = console.for_root(self.root), console.for_root(self.root, "merge")
        self.assertIsNot(project, merge)
        self.assertIs(merge, console.for_root(self.root, "since=4&to=merge"), "as a poll names it")
        self.assertIs(project, console.for_root(self.root, "since=4"))
        self.assertEqual((project.to, merge.to), ("", "merge"))

    def test_a_name_that_is_no_agent_is_the_project_and_reaches_no_file(self) -> None:
        for named in ("captain", "../../etc", "merge/../x", None):
            self.assertIs(console.for_root(self.root, named), console.for_root(self.root), named)

    def test_it_speaks_as_itself_from_its_own_brief_and_is_told_it_can_change_nothing(self) -> None:
        (self.root / "agents").mkdir()
        (self.root / "agents/harbour-trunk-mender.md").write_text("---\nname: m\n---\nYou mend a red trunk.\n",
                                                                   encoding="utf-8")
        said = console.system(self.root, "mender")
        self.assertIn("You mend a red trunk.", said)
        self.assertNotIn("name: m", said, "the brief's front matter is not said")
        self.assertIn("as its trunk mender", said)
        self.assertIn("you cannot change anything or run anything", said)
        self.assertIn("`ORDER: fix <", said, "the one thing it may ask the board to do")
        self.assertNotIn("land-again", said, "another agent's order is not offered to it")
        self.assertIn("as its merge agent", console_agents.system(self.root, "merge"), "with no brief to read")
        self.assertNotIn("merge agent", console.system(self.root), "the project's own conversation is as it was")

    def test_the_panel_has_a_to_line_and_every_request_says_who_it_is_for(self) -> None:
        card = console_card()
        for to in ('data-to=""', 'data-to="merge"', 'data-to="mender"', 'data-to="planner"'):
            self.assertIn(to, card)
        self.assertIn("'/console.json?since=' + at + '&to=' + to", SCRIPT)
        self.assertIn("where.startsWith('/console') ? {...body, to} : body", SCRIPT)
        self.assertIn("window.consoleTo", SCRIPT)
        self.assertIn("consoleTo(talk.dataset.openConsole || '')", STRIP_SCRIPT)


class Talking:
    """A conversation as `settle` reads it: its turns, who it is with, and what is said into it."""

    def __init__(self, root: Path, to: str, *turns: tuple[str, str, str]) -> None:
        self.root, self.to, self.lock = root, to, threading.Lock()
        self.turns = [{"role": role, "kind": kind, "text": text} for role, kind, text in turns]

    def say(self, role: str, text: str, kind: str = "text", more: dict | None = None) -> None:
        self.turns.append({"role": role, "kind": kind, "text": text})


class OrdersTest(unittest.TestCase):
    """The owner: an agent, preferably — one that does what it is asked, with the program checking it."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.harbour = logs.harbour_path(self.root, "m1")
        self.harbour.parent.mkdir(parents=True, exist_ok=True)
        self.harbour.write_text(
            logs.entry("land-refused", harbour=True, branch="launch/redraw-hero", why="check-surfaces").line()
            + logs.entry("trunk-red", harbour=True, commit="c0ffee00", job="verify", why="red").line(),
            encoding="utf-8")
        self.assertIs(console_agents.CARRY, agent_routes.carry_out)

    def settled(self, to: str, reply: str, asked: str = "please do it") -> list[str]:
        talking = Talking(self.root, to, ("person", "text", asked), ("harbourmaster", "text", reply))
        console_agents.settle(talking)
        return [turn["text"] for turn in talking.turns if turn["kind"] == "did"]

    def test_an_order_is_the_last_line_of_a_reply_and_nothing_else_is(self) -> None:
        self.assertEqual(console_agents.order_in("Queuing it.\nORDER: land-again launch/redraw-hero\n"),
                         ("land-again", "launch/redraw-hero"))
        self.assertEqual(console_agents.order_in("I will.\n`ORDER: fix the server runs in UTC`"),
                         ("fix", "the server runs in UTC"))
        for text in ("ORDER: land-again x\nand then some more words", "I could ORDER: fix it", "", "Done."):
            self.assertIsNone(console_agents.order_in(text), text)

    def test_the_merge_agent_s_order_queues_a_refused_branch_for_the_gate_and_says_so(self) -> None:
        said = self.settled("merge", "I am asking the board to queue it again.\nORDER: land-again launch/redraw-hero")
        self.assertEqual(len(said), 1)
        self.assertIn("Done: launch/redraw-hero is queued", said[0])
        self.assertTrue((logs.run_dir(self.root) / "landing/launch__redraw-hero.json").is_file())

    def test_an_order_for_anything_the_harbour_did_not_refuse_is_refused_and_does_nothing(self) -> None:
        for branch in ("main", "launch/never-refused", "slice/QST40"):
            said = self.settled("merge", f"Queuing.\nORDER: land-again {branch}")
            self.assertIn("Not done:", said[0], branch)
        self.assertFalse((logs.run_dir(self.root) / "landing").exists())

    def test_the_mender_s_order_sends_it_again_with_what_the_person_said_only_while_trunk_is_red(self) -> None:
        said = self.settled("mender", "I will try again knowing that.\nORDER: fix the build server runs in UTC")
        self.assertIn("Done: the trunk mender is sent again", said[0])
        waiting = talk.queued(talk.place(logs.run_dir(self.root), *trunk_story.MENDER))
        self.assertEqual([one["text"] for one in waiting], ["the build server runs in UTC"])
        with self.harbour.open("a", encoding="utf-8") as handle:
            handle.write(logs.entry("trunk-green", harbour=True, commit="c0ffee01").line())
        self.assertIn("Not done: trunk is not red", self.settled("mender", "Trying.\nORDER: fix it")[0])

    def test_the_planner_s_order_gives_a_stuck_idea_its_tries_afresh_and_no_other(self) -> None:
        place = logs.run_dir(self.root)
        (place / "more-work.json").write_text(json.dumps(
            {"redraw-hero-feedback-0006": {"tries": 3, "why": "trunk's gate refused its chart", "at": "refused"},
             "trail-scenery-feedback-0007": {"tries": 1, "why": "", "at": "charted"}}), encoding="utf-8")
        script = self.root / "scripts/agents/more_work.py"
        script.parent.mkdir(parents=True)
        script.write_text("import sys\nprint('again', sys.argv[1:])\n", encoding="utf-8")
        said = self.settled("planner", "Planning it again.\nORDER: plan-again redraw-hero-feedback-0006")
        self.assertIn("Done: Redraw hero has its tries afresh", said[0])
        for other in ("trail-scenery-feedback-0007", "nothing-here", "../../x"):
            self.assertIn("Not done:", self.settled("planner", f"Again.\nORDER: plan-again {other}")[0], other)
        drawn = planner_card.band(self.root)
        self.assertIn("<b>Redraw hero</b>", drawn)
        self.assertIn("Plan it again", drawn)
        self.assertIn("/planner/again", drawn)
        self.assertNotIn("Trail scenery", drawn, "what is charted is not asked about")
        self.assertEqual(planner_card.band(Path(tempfile.mkdtemp())), "")

    def test_plan_it_again_runs_the_project_s_script_under_the_project_s_python_never_the_app_s(self) -> None:
        """In the packaged app the board's own interpreter is the app: handed the script's path, it took it for
        one of its verbs and refused, and Plan it again answered with the app's usage line."""
        (logs.run_dir(self.root) / "more-work.json").write_text(json.dumps(
            {"redraw-hero-feedback-0006": {"tries": 3, "why": "refused", "at": "refused"}}), encoding="utf-8")
        script = self.root / "scripts/agents/more_work.py"
        script.parent.mkdir(parents=True)
        script.write_text("print('again')\n", encoding="utf-8")
        ran: list[list[str]] = []

        def run(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            ran.append(argv)
            return subprocess.CompletedProcess(argv, 0, "again\n", "")
        with mock.patch.object(planner_card, "project_python", return_value="/the/projects/python3"), \
                mock.patch.object(planner_card, "login_environment", return_value={}), \
                mock.patch.object(planner_card.subprocess, "run", run):
            planner_card.plan_again(self.root, "redraw-hero-feedback-0006")
        self.assertEqual(ran, [["/the/projects/python3", str(script), "--again", "redraw-hero-feedback-0006"]])
        self.assertNotIn("sys.executable", Path(planner_card.__file__).read_text(encoding="utf-8"))

    def test_an_agent_cannot_give_another_s_order_or_one_nobody_wrote_down(self) -> None:
        self.assertIn("Not done:", self.settled("mender", "Sure.\nORDER: land-again launch/redraw-hero")[0])
        self.assertIn("Not done:", self.settled("merge", "Sure.\nORDER: delete-everything now")[0])
        self.assertFalse((logs.run_dir(self.root) / "landing").exists())

    def test_the_project_s_own_conversation_gives_no_orders_and_an_order_is_acted_on_once(self) -> None:
        self.assertEqual(self.settled("", "ORDER: land-again launch/redraw-hero"), [])
        talking = Talking(self.root, "merge", ("person", "text", "land it"),
                          ("harbourmaster", "text", "Queuing.\nORDER: land-again launch/redraw-hero"))
        console_agents.settle(talking)
        console_agents.settle(talking)
        self.assertEqual(sum(1 for turn in talking.turns if turn["kind"] == "did"), 1)

    def test_a_reply_nobody_asked_for_or_one_that_was_stopped_carries_no_order(self) -> None:
        unasked = Talking(self.root, "merge", ("harbourmaster", "text", "ORDER: land-again launch/redraw-hero"))
        console_agents.settle(unasked)
        stopped = Talking(self.root, "merge", ("person", "text", "land it"),
                          ("harbourmaster", "text", "ORDER: land-again launch/redraw-hero"),
                          ("harbourmaster", "error", "Stopped."))
        console_agents.settle(stopped)
        self.assertFalse((logs.run_dir(self.root) / "landing").exists())


if __name__ == "__main__":
    unittest.main()
