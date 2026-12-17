"""A stage over the Agent Client Protocol, run by a step in place of a child, over the stand-in agent.

What is proved: the stage's prompt makes any agent read the command's file and carries the asking rule; the
agent's words and work are lines on the receipt; a question from the agent is a card the board answers
through its route; a stop ends the stage with a status; and a project with nothing to launch is told so.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401
from board_fixture import BoardTest

from slipwai import board_settings, stage_session
from slipwai.board_settings import Launch
from slipwai.init_run import Fitting, Step, assess, draft_step, draw, first_feature
from slipwai.stage_session import ASKING, StageSession, prompt_for

AGENT = Path(__file__).resolve().parent / "fixtures" / "acp_agent.py"
STAND_IN = Launch("stand-in", "Stand-in", (sys.executable, str(AGENT)), "a script")


def finished(fitting: Fitting, seconds: float = 20) -> dict:
    for _ in range(int(seconds / 0.05)):
        said = fitting.said()
        if said["done"]:
            return said
        time.sleep(0.05)
    raise AssertionError("the stage never ended")


class StageTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        patched = mock.patch.object(board_settings, "SETTINGS", self.root / "board.json")
        patched.start()
        self.addCleanup(patched.stop)

    def test_the_prompt_makes_any_agent_read_the_command_and_carries_the_asking_rule(self) -> None:
        said = prompt_for("draft", "docs/prd.md")
        self.assertTrue(said.startswith("Run the /draft command: read commands/draft.md and follow it exactly as "
                                        "written, with `docs/prd.md` as its argument."))
        self.assertIn(ASKING, said)
        self.assertIn("it is given no argument", prompt_for("launch"))

    def test_a_stage_is_a_step_whose_lines_are_the_agents_words_and_work(self) -> None:
        stage = StageSession(self.root, "draft", "docs/prd.md", launch=STAND_IN)
        fitting = Fitting(self.root, [Step([], "Drafting.", lambda code: f"ended {code}", "draft", session=stage.run)])
        fitting.thread.start()
        said = finished(fitting)
        self.assertEqual(said["code"], 0)
        self.assertEqual(said["step"], "draft")
        lines = said["lines"]
        self.assertEqual(lines[0], "Drafting.")
        self.assertIn("On stand-in 0.1, over the Agent Client Protocol, model A.", lines)
        self.assertTrue(any(line.startswith("Drawn: Run the /draft command") for line in lines), lines)
        self.assertTrue(any(line.startswith("· Write ") and line.endswith("prototype/index.html") for line in lines),
                        "a tool call is a line, with its path short")
        self.assertEqual(lines[-1], "ended 0")
        self.assertTrue((self.root / "prototype" / "index.html").is_file(), "a write inside the project was allowed")
        self.assertTrue((self.root / ".slipwai" / "stages" / "draft" / "session").is_file(), "kept under the board's")
        self.assertTrue(stage.said()["done"])

    def test_a_stage_that_ended_undone_is_asked_to_carry_on_before_it_is_called_short(self) -> None:
        left = ["the split is not written", "the split is not written", ""]
        stage = StageSession(self.root, "draft", "docs/prd.md", launch=STAND_IN, after=lambda: left.pop(0), again=2)
        fitting = Fitting(self.root, [Step([], "Drafting.", lambda code: f"ended {code}", "draft", session=stage.run)])
        fitting.thread.start()
        said = finished(fitting)
        self.assertEqual(said["code"], 0, "undone twice, done at the third asking")
        self.assertEqual(sum("Asking the session to carry on." in line for line in said["lines"]), 2)
        never = StageSession(self.root, "draft", "docs/prd.md", launch=STAND_IN, after=lambda: "still not", again=1)
        fitting = Fitting(self.root, [Step([], "Drafting.", lambda code: f"ended {code}", "draft", session=never.run)])
        fitting.thread.start()
        self.assertEqual(finished(fitting)["code"], 1, "asked once more, and then it is short")

    def test_a_stage_that_ended_on_a_park_is_not_asked_to_carry_on(self) -> None:
        # colleague-feed's launch parked on a product question and was told three times it had not finished,
        # until it wrote a `park` line into a deck log by hand, which stopped that fairway's captain.
        stage = StageSession(self.root, "launch", launch=STAND_IN, after=lambda: "the split is not written", again=2)
        with mock.patch.object(StageSession, "parked", return_value="Q1, whether posts are private to a visitor"):
            fitting = Fitting(self.root, [Step([], "Launching.", lambda code: f"ended {code}", "launch",
                                               session=stage.run)])
            fitting.thread.start()
            said = finished(fitting)
        self.assertEqual(said["code"], 1, "nothing is cast off on a park")
        self.assertFalse(any("Asking the session to carry on." in line for line in said["lines"]), said["lines"])
        self.assertIn("! Parked on what only you can decide: Q1, whether posts are private to a visitor",
                      said["lines"])

    def test_a_park_is_the_last_parked_line_of_the_agents_last_words(self) -> None:
        stage = StageSession(self.root, "launch", launch=STAND_IN)
        self.assertEqual(stage.parked(), "")
        stage.turns += [{"role": "agent", "kind": "text", "text": "parked: an older one"},
                        {"role": "agent", "kind": "tool", "text": "Read spec.md"},
                        {"role": "agent", "kind": "text",
                         "text": "The chart is pending.\n\n**cruise: parked:** Q1 needs the product owner."},
                        {"role": "person", "kind": "text", "text": "parked: not the agent's"}]
        self.assertEqual(stage.parked(), "Q1 needs the product owner.", "markdown around the word is not the why")
        stage.turns.append({"role": "agent", "kind": "text", "text": "Charted and split."})
        self.assertEqual(stage.parked(), "", "a park said earlier is not how the session ended")

    def test_a_question_is_a_card_the_board_answers_and_a_stop_ends_the_stage(self) -> None:
        stage = StageSession(self.root, "draft", "ask", launch=STAND_IN)
        fitting = Fitting(self.root, [Step([], "Drafting.", lambda code: f"ended {code}", "draft", session=stage.run)])
        fitting.thread.start()
        asked = None
        for _ in range(400):
            asked = next((t for t in stage.said()["turns"] if t["kind"] == "question"), None)
            if asked:
                break
            time.sleep(0.05)
        assert asked is not None
        self.assertIn("? Which colour? — waiting on your answer, on the board", fitting.said()["lines"])
        self.assertTrue(stage.answer(asked["ask"]["id"], "blue"))
        said = finished(fitting)
        self.assertIn("You said: blue", said["lines"])
        self.assertEqual(said["code"], 0)
        slow = StageSession(self.root, "draft", "slow", launch=STAND_IN)
        fitting = Fitting(self.root, [Step([], "Drafting.", lambda code: f"ended {code}", "draft", session=slow.run)])
        fitting.thread.start()
        for _ in range(400):
            if any(t["kind"] == "permission" for t in slow.said()["turns"]):
                break
            time.sleep(0.05)
        self.assertEqual(slow.cancel(), "stopped")
        self.assertEqual(finished(fitting)["code"], 1, "a stopped stage ends as a failed step")

    def test_a_reply_after_the_stage_ended_is_one_more_turn_of_its_session(self) -> None:
        stage = StageSession(self.root, "surfaces", launch=STAND_IN)
        fitting = Fitting(self.root, [Step([], "Drawing.", lambda code: f"ended {code}", "surfaces",
                                           session=stage.run)])
        self.assertFalse(fitting.reply("too soon"), "nothing to reply to before the stage has run")
        fitting.thread.start()
        before = finished(fitting)
        self.assertTrue(before["talk"])
        self.assertTrue(fitting.reply("yes, that is what I meant"))
        self.assertFalse(fitting.reply("and again"), "a second press while the first runs starts nothing")
        said = finished(fitting)
        self.assertEqual(said["code"], 0)
        after = said["lines"][len(before["lines"]):]
        self.assertEqual(after[0], "› yes, that is what I meant")
        self.assertIn("Drawn: yes, that is what I meant", after)
        self.assertNotIn("earlier: hello again", after, "the loaded session's replay is not said again")
        self.assertTrue(stage.said()["done"])

    def test_with_nothing_to_launch_the_draft_is_the_headless_child(self) -> None:
        with mock.patch.object(stage_session, "launchable", return_value=None):
            step = draft_step(self.root)
        self.assertEqual((step.argv, step.session), (["make", "draft"], None))
        with mock.patch.object(stage_session, "launchable", return_value=STAND_IN):
            step = draft_step(self.root)
        self.assertEqual(step.argv, [])
        self.assertIsNotNone(step.session)
        self.assertIn("over the Agent Client Protocol", step.announced)

    def test_the_surfaces_and_the_assessment_take_the_protocol_the_same_way(self) -> None:
        (self.root / "specs" / "001-bookings").mkdir(parents=True)
        (self.root / "specs" / "001-bookings" / "spec.md").write_text("# Bookings\n", encoding="utf-8")
        self.assertEqual(first_feature(self.root), "001-bookings")
        with mock.patch.object(stage_session, "launchable", return_value=STAND_IN), \
                mock.patch.object(stage_session.StageSession, "run", lambda self, fitting: 0):
            drawn = draw(self.root)
            drawn.thread.join(5)
            self.assertEqual(drawn.steps[0].argv, [])
            self.assertIn("over the Agent Client Protocol", drawn.steps[0].announced)
            self.assertEqual(drawn.said()["code"], 0)
            judged = assess(self.root, "an-idea")
            judged.thread.join(5)
            self.assertIn("Where only you can decide", judged.steps[0].announced)
        with mock.patch.object(stage_session, "launchable", return_value=None):
            self.assertEqual(draw(self.root, feature="002-x").steps[0].argv, ["make", "surfaces", "FEATURE=002-x"])
            self.assertEqual(assess(self.root, "an-idea").steps[0].argv, ["make", "assess", "SLUG=an-idea"])


class StageRoutesTest(BoardTest):
    def setUp(self) -> None:
        super().setUp()
        patched = mock.patch.object(board_settings, "SETTINGS", self.root / "board.json")
        patched.start()
        self.addCleanup(patched.stop)

    def test_the_cards_are_answered_and_the_stage_stopped_from_the_board(self) -> None:
        self.assertEqual(json.loads(self.get("/stage.json")[1]), {"turns": [], "at": 0, "done": True, "command": ""})
        self.assertEqual(self.post("/stage/cancel", {})[0], 400)
        stage = StageSession(self.root, "draft", "ask", launch=STAND_IN)
        fitting = Fitting(self.root, [Step([], "Drafting.", lambda code: f"ended {code}", "draft", session=stage.run)])
        bench = self.server.RequestHandlerClass.bench  # type: ignore[attr-defined]
        bench.outfit(self.root.resolve(), True).fitting = fitting  # the board's running child, as it holds it
        fitting.thread.start()
        asked = None
        for _ in range(400):
            turns = json.loads(self.get("/stage.json?since=0")[1])["turns"]
            asked = next((t for t in turns if t["kind"] == "question"), None)
            if asked:
                break
            time.sleep(0.05)
        assert asked is not None
        self.assertEqual(self.post("/stage/answer", {"id": "q9", "answer": "x"})[0], 400)
        self.assertEqual(self.post("/stage/answer", {"id": asked["ask"]["id"], "answer": "blue"}), (200, "answered"))
        self.assertIn("You said: blue", finished(fitting)["lines"])
        page = self.get("/voyage")[1]
        self.assertIn('id="stage-asks"', page)
        self.assertIn('id="stage-stop"', page)
        self.assertIn('<div id="stage-reply">', page, "an ended stage can be answered on its card")
        self.assertEqual(self.post("/stage/say", {"message": " "})[0], 400)
        before = fitting.said()["at"]
        self.assertEqual(self.post("/stage/say", {"message": "green, then"}), (200, "said"))
        self.assertIn("Drawn: green, then", finished(fitting)["lines"][before:])

    def test_a_stage_kept_from_before_a_restart_is_offered_and_carried_on(self) -> None:
        self.assertEqual(self.post("/stage/say", {"message": "hello"})[0], 400, "nothing kept, nothing to say to")
        with mock.patch.object(stage_session, "launchable", return_value=STAND_IN):
            first = Fitting(self.root, [Step([], "Drawing.", lambda code: f"ended {code}", "surfaces",
                                             session=StageSession(self.root, "mockups").run)])
            first.thread.start()
            finished(first)
            receipt = json.loads(self.get("/init.json")[1])  # this board never ran it: a restarted one
            self.assertEqual((receipt["at"], receipt["talk"], receipt["step"]), (1, True, "mockups"))
            self.assertIn('<div id="stage-reply">', self.get("/voyage")[1])
            self.assertEqual(self.post("/stage/say", {"message": "the organiser does"}), (200, "said"))
            bench = self.server.RequestHandlerClass.bench  # type: ignore[attr-defined]
            said = finished(bench.outfit(self.root.resolve()).fitting)
        self.assertEqual(said["code"], 0)
        self.assertEqual(said["lines"][1], "› the organiser does")
        self.assertIn("Drawn: the organiser does", said["lines"])


class SignedOutTest(unittest.TestCase):
    """The handshake refused for want of a sign-in: which agent, why that one, and the two ways on."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "project.json").write_text(json.dumps({"layout": {"delivery": "adopt"}}))
        self.cursor = Launch("cursor-agent", "Cursor", ("agent", "acp"), "")
        self.fault = stage_session.Fault("the agent refused session/new: Authentication required")

    def test_it_names_the_agent_and_where_to_sign_in(self) -> None:
        with mock.patch.object(stage_session, "from_spec_kit", return_value=None):
            said = stage_session.signed_out(self.root, self.cursor, self.fault)
        self.assertIn("Cursor refused to start the session", said)
        self.assertIn("press Sign in under Cursor", said)

    def test_a_project_recorded_for_another_agent_than_the_boards_says_how_to_switch(self) -> None:
        claude = Launch("claude", "Claude Code", ("claude-agent-acp",), "")
        with mock.patch.object(stage_session, "from_spec_kit", return_value=mock.Mock(harness="cursor-agent")), \
                mock.patch.object(stage_session, "chosen", return_value=claude):
            said = stage_session.signed_out(self.root, self.cursor, self.fault)
        self.assertIn("`./adopt/init --integration claude`", said)
        self.assertIn("this board runs on", said)


if __name__ == "__main__":
    unittest.main()
