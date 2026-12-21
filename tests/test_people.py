"""Who is at the board, on a board several people share: `people.py`.

No policy is nobody, which is every machine the rest of the suite runs on; each test that wants a gateway
writes a policy naming one and points `machine_policy.where` at it.
"""
from __future__ import annotations

import contextvars
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import bridge, machine_policy, people, talk
from slipwai.assets import TOOLKIT_ROOT
from slipwai.talk_page import speaker

GATEWAY = "10.77.0.1"


class PeopleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.context = contextvars.Context()  # each test's requests apart from every other test's
        self.addCleanup(people._last.clear)

    def policy(self, held: object) -> None:
        path = Path(tempfile.mkdtemp()) / "policy.json"
        path.write_text(json.dumps(held), encoding="utf-8")
        patched = mock.patch.object(machine_policy, "where", lambda: path)
        patched.start()
        self.addCleanup(patched.stop)

    def hosted(self) -> None:
        self.policy({"person": {"header": "X-Slipwai-User", "from": GATEWAY}})

    def as_(self, login: str, call, *args):  # noqa: ANN001, ANN202 — a call made as one request
        def run():  # noqa: ANN202
            people.at(login)
            return call(*args)
        return self.context.run(run)

    # -- believing the gateway --------------------------------------------------------------------------

    def test_no_policy_is_nobody_whatever_the_header_says(self) -> None:
        self.assertEqual(people.heard({"X-Slipwai-User": "alice"}, GATEWAY), "")

    def test_the_gateway_is_believed(self) -> None:
        self.hosted()
        self.assertEqual(people.heard({"X-Slipwai-User": "Alice"}, GATEWAY), "alice")

    def test_anyone_else_naming_a_person_is_nobody(self) -> None:
        self.hosted()
        self.assertEqual(people.heard({"X-Slipwai-User": "alice"}, "10.77.0.10"), "")
        self.assertEqual(people.heard({"X-Slipwai-User": "alice"}, "127.0.0.1"), "")

    def test_a_name_that_is_no_login_is_nobody(self) -> None:
        self.hosted()
        for said in ("", "alice bob", "-alice", "al/ice", "a" * 40):
            self.assertEqual(people.heard({"X-Slipwai-User": said}, GATEWAY), "", said)

    def test_a_policy_with_half_a_gateway_names_none(self) -> None:
        self.policy({"person": {"header": "X-Slipwai-User"}})
        self.assertIsNone(machine_policy.person())
        self.assertEqual(people.heard({"X-Slipwai-User": "alice"}, GATEWAY), "")

    # -- what the reader sees ---------------------------------------------------------------------------

    def test_a_record_that_names_nobody_is_you_as_it_always_was(self) -> None:
        self.assertEqual(self.as_("", people.named, ""), "you")
        self.assertEqual(self.as_("alice", people.named, None), "you")

    def test_the_reader_is_you_and_anybody_else_is_their_login(self) -> None:
        self.assertEqual(self.as_("alice", people.named, "alice"), "you")
        self.assertEqual(self.as_("alice", people.named, "bob"), "@bob")
        self.assertEqual(self.as_("", people.named, "bob", "You"), "@bob")

    def test_a_thread_turn_is_drawn_for_its_reader(self) -> None:
        turn = {"who": "You, through the api captain", "person": "bob"}
        self.assertEqual(self.as_("alice", speaker, turn), "@bob, through the api captain")
        self.assertEqual(self.as_("bob", speaker, turn), "You, through the api captain")
        self.assertEqual(self.as_("bob", speaker, {"who": "Captain · api", "person": ""}), "Captain · api")

    # -- records ----------------------------------------------------------------------------------------

    def test_a_record_carries_the_person_only_where_one_is_named(self) -> None:
        self.assertEqual(self.as_("", people.mark), {})
        self.assertEqual(self.as_("alice", people.mark), {"person": "alice"})
        self.assertEqual(self.as_("alice", people.stamped, {"t": "x"}), {"t": "x", "person": "alice"})
        self.assertEqual(self.as_("alice", people.stamped, {"person": "bob"}), {"person": "bob"})

    def test_a_message_names_its_sender_outside_its_signature(self) -> None:
        home = talk.place(Path(tempfile.mkdtemp()), "api", "S1")
        sent = talk.send(home, "say", "ship it", person="alice")
        self.assertEqual(sent["person"], "alice")
        self.assertTrue(talk.genuine(home, sent))
        self.assertTrue(talk.genuine(home, {**sent, "person": "bob"}))
        self.assertNotIn("person", talk.send(home, "say", "and this"))

    # -- what an agent is started for --------------------------------------------------------------------

    def test_an_agent_is_started_for_nobody_where_nobody_acted(self) -> None:
        self.assertEqual(self.as_("", people.environment, Path(".")), {})

    def test_an_agent_is_told_who_it_was_started_for(self) -> None:
        with mock.patch.object(people.urllib.request, "urlopen", side_effect=OSError("offline")):
            told = self.as_("alice", people.environment, Path("."))
        self.assertEqual(told, {"SLIPWAI_PERSON": "alice",
                                "SLIPWAI_PERSON_EMAIL": "alice@users.noreply.github.com"})

    def test_a_thread_started_by_an_action_is_for_whoever_acted_last_in_that_project(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.as_("alice", people.acted, root)
        self.assertEqual(self.as_("", people.starter, root), "alice")
        self.assertEqual(self.as_("", people.starter, Path(tempfile.mkdtemp())), "")


class HookTest(unittest.TestCase):
    """The project's `prepare-commit-msg`: a co-author where a run was started for somebody, and nothing else."""

    def setUp(self) -> None:
        if not shutil.which("git"):
            self.skipTest("no git")
        self.root = Path(tempfile.mkdtemp())
        shutil.copytree(TOOLKIT_ROOT / ".githooks", self.root / ".githooks")
        self.git("init", "-q")
        self.git("config", "core.hooksPath", ".githooks")
        self.git("config", "user.name", "Slipwai")
        self.git("config", "user.email", "factory@local")

    def git(self, *argv: str, env: dict[str, str] | None = None) -> str:
        return subprocess.run(["git", *argv], cwd=self.root, capture_output=True, text=True, check=True,
                              env={**os.environ, **(env or {})}).stdout

    def commit(self, env: dict[str, str], *flags: str) -> str:
        (self.root / "file").write_text(uuid.uuid4().hex, encoding="utf-8")
        self.git("add", "file")
        self.git("commit", "-q", *flags, "-m", "A change", env=env)
        return self.git("log", "-1", "--format=%B")

    def test_nobody_named_is_a_commit_as_it_was(self) -> None:
        bare = {key: value for key, value in os.environ.items() if not key.startswith("SLIPWAI_PERSON")}
        with mock.patch.dict(os.environ, bare, clear=True):
            self.assertEqual(self.commit({}).strip(), "A change")

    def test_the_person_is_a_co_author_under_no_verify_too(self) -> None:
        env = {"SLIPWAI_PERSON": "alice", "SLIPWAI_PERSON_EMAIL": "7+alice@users.noreply.github.com"}
        self.assertIn("Co-Authored-By: alice <7+alice@users.noreply.github.com>", self.commit(env, "--no-verify"))

    def test_an_amend_names_them_once(self) -> None:
        env = {"SLIPWAI_PERSON": "alice", "SLIPWAI_PERSON_EMAIL": "7+alice@users.noreply.github.com"}
        self.commit(env)
        self.git("commit", "-q", "--amend", "--no-edit", env=env)
        self.assertEqual(self.git("log", "-1", "--format=%B").count("Co-Authored-By: alice"), 1)

    def test_a_name_that_is_no_login_is_left_off(self) -> None:
        self.assertNotIn("Co-Authored-By", self.commit({"SLIPWAI_PERSON": "alice>; x"}))

    def test_what_starts_in_a_new_project_is_started_for_whoever_made_it(self) -> None:
        """`./init` runs after the request has ended, in a folder nobody had acted in: it was told of nobody, and
        an app whose creator is let in first had no creator."""
        self.hosted()
        made = Path(tempfile.mkdtemp()) / "shop"
        board = SimpleNamespace(root=made.parent, look=lambda _where: None, launched=True, fitting=None)
        with mock.patch.object(bridge, "fit_out", return_value=None), \
                mock.patch.object(bridge, "destination", return_value=made), \
                mock.patch.object(bridge, "publishing", return_value=()):
            self.as_("luke-gee", bridge.Bridge.land, board, {"name": "shop", "target": "none"}, "made")
        self.assertEqual(contextvars.Context().run(people.environment, made)["SLIPWAI_PERSON"], "luke-gee")


if __name__ == "__main__":
    unittest.main()
