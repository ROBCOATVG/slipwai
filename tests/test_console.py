"""The console: a read-only conversation with the harbourmaster, driven by a stand-in for the agent.

The agent is a command the console is handed, so what runs here is the real conversation — the turns, the
poll, the refusal while an answer is being written — over a script that prints the stream the agent prints.
"""
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401
from board_fixture import BoardTest

from slipwai import console

# What the agent prints for one question: it opens a file, then says something. The question is the last
# argument, which is how the console passes it.
STAND_IN = """
import json, sys, time
question = sys.argv[-1]
time.sleep(float(__import__('os').environ.get('STAND_IN_WAIT', '0')))
print('not json, a banner')
print(json.dumps({"type": "assistant", "message": {"content": [
    {"type": "tool_use", "name": "Read", "input": {"file_path": ".slipwai/logs/harbour.jsonl"}}]}}))
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "You asked: " + question}]}}))
print(json.dumps({"type": "result", "is_error": False, "result": "done"}))
"""


class ConsoleTest(BoardTest):
    def setUp(self) -> None:
        super().setUp()
        script = Path(tempfile.mkdtemp()) / "agent.py"
        script.write_text(STAND_IN, encoding="utf-8")
        self.talking = console.Console(self.root, [sys.executable, str(script)])
        console.CONSOLES[(self.root.resolve(), "")] = self.talking
        self.addCleanup(console.CONSOLES.clear)

    def settle(self) -> dict:
        for _ in range(100):
            _, body = self.get("/console.json?since=0")
            said = json.loads(body)
            if not said["busy"]:
                return said
            time.sleep(0.05)
        self.fail("the console never finished answering")

    def test_a_question_comes_back_as_the_file_read_and_the_words_said(self) -> None:
        code, said = self.post("/console/ask", {"message": "why is ORD-01 waiting?"})
        self.assertEqual((code, said), (200, "asked"))
        turns = self.settle()["turns"]
        self.assertEqual([(t["role"], t["kind"]) for t in turns],
                         [("person", "text"), ("harbourmaster", "read"), ("harbourmaster", "text")])
        self.assertEqual(turns[1]["text"], "Read .slipwai/logs/harbour.jsonl")
        self.assertEqual(turns[2]["text"], "You asked: why is ORD-01 waiting?")

    def test_a_poll_carries_only_what_the_asker_does_not_have(self) -> None:
        self.post("/console/ask", {"message": "one"})
        first = self.settle()
        _, body = self.get(f"/console.json?since={first['at']}")
        self.assertEqual(json.loads(body)["turns"], [])

    def test_an_empty_question_and_a_second_while_one_is_under_way_are_refused(self) -> None:
        code, said = self.post("/console/ask", {"message": "   "})
        self.assertEqual(code, 400)
        self.assertIn("ask something first", said)
        os.environ["STAND_IN_WAIT"] = "1"
        self.addCleanup(os.environ.pop, "STAND_IN_WAIT", None)
        self.assertEqual(self.post("/console/ask", {"message": "slow"})[0], 200)
        code, said = self.post("/console/ask", {"message": "again"})
        self.assertEqual(code, 409, "a turn under way: the page waits rather than complains")
        self.assertIn("still answering", said)
        self.settle()

    def test_a_new_conversation_forgets_the_old_one(self) -> None:
        self.post("/console/ask", {"message": "one"})
        self.settle()
        self.assertEqual(self.post("/console/reset", {})[1], "cleared")
        self.assertEqual(self.settle()["turns"], [])

    def test_the_dock_is_on_the_voyage_window_and_not_on_the_published_copy(self) -> None:
        self.assertIn('id="console"', self.get("/voyage")[1])
        self.assertNotIn('id="console"', self.rendered(controls=False))


class ProtocolTest(BoardTest):
    """The same dock over the Agent Client Protocol, on the stand-in agent `tests/test_acp.py` uses: it can
    read and cannot do, and says so."""

    def setUp(self) -> None:
        super().setUp()
        from slipwai import board_settings
        from slipwai.board_settings import Launch
        patched = mock.patch.object(board_settings, "SETTINGS", self.root / "board.json")
        patched.start()
        self.addCleanup(patched.stop)
        agent = Path(__file__).resolve().parent / "fixtures" / "acp_agent.py"
        launch = Launch("stand-in", "Stand-in", (sys.executable, str(agent)), "")
        self.talking = console.Console(self.root, launch=launch)
        console.CONSOLES[(self.root.resolve(), "")] = self.talking
        self.addCleanup(console.CONSOLES.clear)
        self.addCleanup(self.talking.reset)

    def settle(self) -> dict:
        for _ in range(400):
            said = json.loads(self.get("/console.json?since=0")[1])
            if not said["busy"]:
                return said
            time.sleep(0.05)
        self.fail("the console never finished answering")

    def test_a_change_is_refused_and_the_dock_says_it_can_read_and_cannot_do(self) -> None:
        self.assertEqual(self.post("/console/ask", {"message": "why is ORD-01 waiting?"}), (200, "asked"))
        said = self.settle()
        kinds = [(t["role"], t["kind"]) for t in said["turns"]]
        self.assertEqual(kinds[:2], [("person", "text"), ("harbourmaster", "text")])
        self.assertIn(("harbourmaster", "tool"), kinds)
        refused = next(t for t in said["turns"] if t["kind"] == "error")
        self.assertIn("can read and cannot do", refused["text"])
        self.assertEqual(next(t for t in said["turns"] if t["kind"] == "tool_update")["tool"]["status"], "failed")
        self.assertFalse((self.root / "prototype" / "index.html").exists(), "the refused write did not happen")
        self.assertEqual(said["agent"], "stand-in 0.1", "as the agent named itself")
        self.assertTrue((self.root / ".slipwai" / "console" / "session").is_file(), "kept under the board's folder")
        self.assertTrue(said["turns"][1]["text"].startswith("Role given. Drawn: why is ORD-01 waiting?"),
                        "the brief and the role went first; the fold rides with the question")

    def test_a_question_from_the_agent_is_a_card_answered_from_the_dock(self) -> None:
        self.post("/console/ask", {"message": "ask"})
        asked = None
        for _ in range(400):
            turns = json.loads(self.get("/console.json?since=0")[1])["turns"]
            asked = next((t for t in turns if t["kind"] == "question"), None)
            if asked:
                break
            time.sleep(0.05)
        assert asked is not None
        self.assertEqual(self.post("/console/answer", {"id": asked["ask"]["id"], "answer": "blue"}), (200, "answered"))
        said = self.settle()
        self.assertIn("You said: blue", [t["text"] for t in said["turns"]])
        self.assertEqual(self.post("/console/answer", {"id": "q9", "answer": "x"})[0], 400)
        self.assertEqual(self.post("/console/cancel", {}), (200, "stopped"))

    def test_the_dock_carries_the_stop_and_the_cards(self) -> None:
        page = self.get("/voyage")[1]
        self.assertIn('<button class="stop" type="button" hidden>Stop</button>', page)
        self.assertIn("function drawTurn(", page)

    def test_the_dock_holds_a_talk_about_one_waiting_thing_and_sends_its_answer(self) -> None:
        page = self.get("/voyage")[1]
        self.assertIn('<p class="about" hidden>', page, "which question the talk is about")
        self.assertIn('<textarea id="console-answer"', page, "the answer is typed under the conversation")
        self.assertIn("data-draft>Draft it for me<", page)
        self.assertIn("post('/tell', {fairway: topic.fairway", page, "sent by the board's own answer route")

    def test_a_talk_about_a_waiting_thing_is_a_conversation_of_its_own(self) -> None:
        page = self.get("/voyage")[1]
        press = page[page.index("closest('[data-w-talk]')"):]
        self.assertLess(press.index("await afresh()"), press.index("ask('Talk this through"),
                        "the conversation before is ended before the question is put")
        self.assertIn("await post('/console/reset', {});", page[page.index("const afresh"):])


class AgentCommandTest(unittest.TestCase):
    """What the real session is started with, off a stub `claude` on the path."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.bin = Path(tempfile.mkdtemp())
        held = os.environ["PATH"]
        os.environ["PATH"] = str(self.bin)
        self.addCleanup(os.environ.__setitem__, "PATH", held)
        # The login shell is this machine's, which has a real `claude`; each test says what the shell answers.
        self.login = mock.patch.object(console, "login_environment", lambda current: dict(current))
        self.login.start()
        self.addCleanup(self.login.stop)
        # Nor this machine's Settings tab or the tools its board installed: on a Mac whose app had chosen an
        # agent and installed one, every case here reached a real agent and the no-agent case never said so.
        for name, value in (("chosen", lambda *_: None), ("with_tools", lambda held: dict(held))):
            patched = mock.patch.object(console, name, value)
            patched.start()
            self.addCleanup(patched.stop)

    def stub(self) -> None:
        """A `claude` the path lookup finds: a script on POSIX, and on Windows a `.cmd` beside it, since
        `shutil.which` there finds only names with an extension `PATHEXT` lists. Nothing runs it."""
        path = self.bin / "claude"
        path.write_text("#!/bin/sh\n", encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IXUSR)
        if os.name == "nt":
            (self.bin / "claude.cmd").write_text("@echo off\r\n", encoding="utf-8")

    def test_the_session_can_read_and_search_and_nothing_else(self) -> None:
        self.stub()
        held = console.Console(self.root)
        held.session = "abc"
        argv = held.argv("hello") or []
        self.assertEqual(argv[argv.index("--tools") + 1], "Read,Grep,Glob")
        self.assertEqual(argv[argv.index("--allowedTools") + 1], "Read,Grep,Glob")
        for power in ("Bash", "Edit", "Write", "WebFetch", "--dangerously-skip-permissions"):
            self.assertNotIn(power, " ".join(argv))

    def test_the_first_question_starts_a_session_and_the_next_resumes_it(self) -> None:
        self.stub()
        held = console.Console(self.root)
        held.session = "abc"
        self.assertIn("--session-id", held.argv("one") or [])
        held.begun = True
        self.assertIn("--resume", held.argv("two") or [])

    def test_the_brief_is_the_project_s_own_with_its_front_matter_taken_off(self) -> None:
        (self.root / "agents").mkdir()
        (self.root / "agents/harbour-harbourmaster.md").write_text(
            "---\ndescription: x\n---\nYou are the harbourmaster.\n", encoding="utf-8")
        self.assertEqual(console.brief(self.root), "You are the harbourmaster.")

    def test_the_session_is_told_it_answers_about_the_project_and_is_no_member_of_the_fleet(self) -> None:
        (self.root / "agents").mkdir()
        (self.root / "agents/harbour-harbourmaster.md").write_text(
            "---\ndescription: x\n---\nYou are the harbourmaster.\n", encoding="utf-8")
        said = console.system(self.root)
        self.assertIn("You are the harbourmaster.", said, "its brief is still how it reads the logs")
        self.assertLess(said.index("it does not describe you"), said.index("You are the harbourmaster."))
        self.assertIn("You are not the harbourmaster", said)
        self.assertIn("any other member of the fleet", said)
        self.assertIn("You cannot change anything", said)
        self.assertNotIn("You are the\nharbourmaster", said)
        self.assertNotIn("You are the harbourmaster, speaking", " ".join(said.split()))
        self.assertEqual(console.system(Path(tempfile.mkdtemp())), console.ROLE, "a project with no brief")
        self.stub()
        argv = console.Console(self.root).argv("why is ORD parked?") or []
        self.assertEqual(argv[argv.index("--append-system-prompt") + 1], said)

    def test_an_agent_only_the_login_shell_can_see_is_found(self) -> None:
        """Started at login, the board has `launchd`'s `PATH`, and `claude` is on the login shell's alone."""
        self.stub()
        self.login.stop()
        os.environ["PATH"] = "/usr/bin:/bin"
        with mock.patch.object(console, "login_environment",
                               lambda current: {**current, "PATH": f"{self.bin}{os.pathsep}/usr/bin"}):
            held = console.Console(self.root)
            held.session = "abc"
            self.assertIsNotNone(held.argv("hello"))
        self.login.start()

    def test_a_machine_with_no_agent_says_so_rather_than_hanging(self) -> None:
        held = console.Console(self.root)
        held.ask("anyone there?")
        said = held.said()
        self.assertFalse(said["busy"])
        self.assertEqual(said["turns"][-1]["kind"], "error")
        self.assertIn("claude", said["turns"][-1]["text"])


if __name__ == "__main__":
    unittest.main()
