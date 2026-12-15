"""The merge agent and the mender can be typed to: each a conversation of its own that reads and changes nothing."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai import console, console_agents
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
        self.assertIn("You cannot change anything", said)
        self.assertIn("**Fix it**", said, "what a person wants done is a button, and it names it")
        self.assertIn("as its merge agent", console_agents.system(self.root, "merge"), "with no brief to read")
        self.assertNotIn("merge agent", console.system(self.root), "the project's own conversation is as it was")

    def test_the_panel_has_a_to_line_and_every_request_says_who_it_is_for(self) -> None:
        card = console_card()
        for to in ('data-to=""', 'data-to="merge"', 'data-to="mender"'):
            self.assertIn(to, card)
        self.assertIn("'/console.json?since=' + at + '&to=' + to", SCRIPT)
        self.assertIn("where.startsWith('/console') ? {...body, to} : body", SCRIPT)
        self.assertIn("window.consoleTo", SCRIPT)
        self.assertIn("consoleTo(talk.dataset.openConsole || '')", STRIP_SCRIPT)


if __name__ == "__main__":
    unittest.main()
