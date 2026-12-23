"""Update this project from the Voyage: `project_update.py` and the card `update_card.py` draws.

Proved on a real repository, with `slipwai migrate` stood in for by a script that does what it does to git: a
project behind this board is offered the update, and one with uncommitted work is held, saying why; Not now puts
the offer away until the next version. The update runs, ends as one commit that is not pushed, and Undo puts the
project back on the commit it stood at. Pushed, the card is gone. A merge stopped at conflicts is Cancel-able back
to where it began, and once every conflict is settled the card asks to keep it; a file still holding markers is
refused, and kept, the update is committed and the migration run once more. Each state's card says what it is.
After the merge the project's agent runs `/catch-up` (stood in for here by a script that writes what it found):
Push is held until it has run and passed, and Run catch-up runs it on an update it did not follow.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import project_update as update
from slipwai import update_card
from slipwai.assets import VERSION
from slipwai.logs import run_dir

#: What `slipwai migrate` does to git, stood in for: a merge commit bringing one file of the factory's.
MERGES = [sys.executable, "-c", (
    "import subprocess as s, pathlib as p; p.Path('Makefile').write_text('all:\\n\\tupdated\\n'); "
    "s.run(['git','add','-A'],check=True); s.run(['git','commit','-qm','Migrate demo to slipwai'],check=True)")]
NOTHING = [sys.executable, "-c", "pass"]


def catching(result: str):
    """The agent's `/catch-up`, stood in for: a session that writes what it found, as the agent is asked to."""
    from slipwai.init_run import Step

    def stand_in(root: Path) -> Step:
        def session(fitting) -> int:
            (run_dir(root) / update.CAUGHT).write_text(f"Result: {result}\n- checked the agent files\n",
                                                       encoding="utf-8")
            return 0
        return Step([], "Catching up…", lambda code: "", "update-catch-up", session=session)
    return stand_in


def git(root: Path, *arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=root, check=True, text=True, capture_output=True).stdout.strip()


def project(older: str = "2.0.0") -> Path:
    root = Path(tempfile.mkdtemp())
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "t@example.com")
    git(root, "config", "user.name", "t")
    (root / "project.json").write_text(json.dumps({"name": "demo", "generator": {"updatedWith": older}}),
                                       encoding="utf-8")
    (root / ".gitignore").write_text(".slipwai/\n", encoding="utf-8")
    (root / "Makefile").write_text("all:\n\ttrue\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "made")
    return root


def finished(fitting) -> None:
    for _ in range(200):
        if fitting.said()["done"]:
            return
        time.sleep(0.05)
    raise AssertionError("the step never finished")


class UpdateTest(unittest.TestCase):
    def setUp(self) -> None:
        update.RUNNING.clear()
        self.root = project()
        self.addCleanup(update.RUNNING.clear)
        for patch in (mock.patch("slipwai.voyage.fleet_running", return_value=False),
                      mock.patch.object(update, "catch_up_session", catching("passed"))):
            patch.start()
            self.addCleanup(patch.stop)

    def test_a_project_behind_is_offered_and_one_with_uncommitted_work_is_held(self) -> None:
        self.assertEqual(update.phase(self.root), "offered")
        self.assertIn("Update this project", update_card.card(self.root))
        (self.root / "Makefile").write_text("changed\n", encoding="utf-8")
        self.assertIn("nobody has committed", update.held(self.root))
        self.assertIn("Commit them and update", update_card.card(self.root), "offered, not just held")
        with self.assertRaises(ValueError):
            update.start(self.root)

    def test_work_nobody_committed_is_committed_first_and_undo_comes_back_to_it(self) -> None:
        (self.root / "Makefile").write_text("all:\n\twork in progress\n", encoding="utf-8")
        (self.root / "notes.md").write_text("a stage wrote this\n", encoding="utf-8")
        card = update_card.card(self.root)
        self.assertIn("Commit them and update", card)
        self.assertIn("notes.md", card)
        self.assertEqual(update.held(self.root, committing=True), "")
        with mock.patch.object(update, "MIGRATE", MERGES):
            finished(update.commit_and_start(self.root))
        self.assertEqual(update.phase(self.root), "updated")
        update.back(self.root)
        self.assertEqual(git(self.root, "log", "-1", "--format=%s"),
                         f"Work in progress before updating to slipwai {VERSION}")
        self.assertEqual((self.root / "notes.md").read_text(encoding="utf-8"), "a stage wrote this\n")
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_a_running_fleet_still_holds_it_whatever_is_uncommitted(self) -> None:
        (self.root / "notes.md").write_text("a stage wrote this\n", encoding="utf-8")
        with mock.patch("slipwai.voyage.fleet_running", return_value=True):
            self.assertIn("fleet", update.held(self.root, committing=True))
            self.assertNotIn("Commit them and update", update_card.card(self.root))
            with self.assertRaises(ValueError):
                update.commit_and_start(self.root)

    def test_not_now_puts_it_away_until_the_next_version(self) -> None:
        update.put_away(self.root)
        self.assertEqual(update.phase(self.root), "")
        (run_dir(self.root) / update.PUT_AWAY).write_text("0.0.1", encoding="utf-8")
        self.assertEqual(update.phase(self.root), "offered", "put away for another version is offered again")

    def test_an_update_is_one_unpushed_commit_that_undo_takes_back(self) -> None:
        before = git(self.root, "rev-parse", "HEAD")
        with mock.patch.object(update, "MIGRATE", MERGES):
            finished(update.start(self.root))
        self.assertEqual(update.phase(self.root), "updated")
        card = update_card.card(self.root)
        self.assertIn("Push and deploy", card)
        self.assertIn("not pushed", card)
        update.back(self.root)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), before)
        self.assertEqual(update.kept(self.root), {})

    def test_an_update_with_nothing_to_merge_says_so_and_is_put_away(self) -> None:
        before = git(self.root, "rev-parse", "HEAD")
        with mock.patch.object(update, "MIGRATE", NOTHING):
            fitting = update.start(self.root)
            finished(fitting)
        self.assertTrue(any("Nothing to update" in line for line in fitting.said()["lines"]))
        self.assertEqual(update.phase(self.root), "", "not offered again for this version")
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), before)

    def test_a_pushed_update_leaves_no_card(self) -> None:
        remote = Path(tempfile.mkdtemp())
        git(remote, "init", "-q", "--bare", "-b", "main")
        git(self.root, "remote", "add", "origin", str(remote))
        git(self.root, "push", "-q", "origin", "main")
        with mock.patch.object(update, "MIGRATE", MERGES):
            finished(update.start(self.root))
        self.assertIn("pushed", update.push(self.root))
        git(self.root, "fetch", "-q", "origin")
        with mock.patch("slipwai.project_update.standing", return_value="same"):
            self.assertEqual(update.phase(self.root), "")

    def conflicted(self) -> str:
        before = git(self.root, "rev-parse", "HEAD")
        (place := update.place(self.root) / update.RECORD).write_text(
            json.dumps({"from": before, "was": "2.0.0", "to": VERSION}), encoding="utf-8")
        self.assertTrue(place.is_file())
        git(self.root, "checkout", "-q", "-b", "factory")
        (self.root / "Makefile").write_text("all:\n\tfactory\n", encoding="utf-8")
        git(self.root, "commit", "-qam", "factory")
        git(self.root, "checkout", "-q", "main")
        (self.root / "Makefile").write_text("all:\n\tmine\n", encoding="utf-8")
        git(self.root, "commit", "-qam", "mine")
        subprocess.run(["git", "merge", "--no-edit", "factory"], cwd=self.root, capture_output=True, check=False)
        return git(self.root, "rev-parse", "HEAD")

    def test_catch_up_runs_after_the_merge_and_push_waits_for_it_to_pass(self) -> None:
        with mock.patch.object(update, "MIGRATE", MERGES):
            finished(update.start(self.root))
        self.assertEqual(update.caught(self.root), ("passed", ["checked the agent files"]))
        self.assertIn("Catch-up passed", update_card.card(self.root))
        (run_dir(self.root) / update.CAUGHT).write_text("Result: failing\n- make verify fails\n", encoding="utf-8")
        with self.assertRaises(ValueError) as refused:
            update.push(self.root)
        self.assertIn("failing", str(refused.exception))
        (run_dir(self.root) / update.CAUGHT).unlink()
        with self.assertRaises(ValueError) as refused:
            update.push(self.root)
        self.assertIn("hasn't run", str(refused.exception))
        self.assertIn("Held until catch-up passes", update_card.card(self.root))

    def test_run_catch_up_runs_it_on_an_update_it_did_not_follow(self) -> None:
        with mock.patch.object(update, "MIGRATE", MERGES), \
                mock.patch.object(update, "catch_up_session", lambda root: None):
            finished(update.start(self.root))
        self.assertIsNone(update.caught(self.root))
        with mock.patch.object(update, "catch_up_session", catching("changed")):
            finished(update.catch_up(self.root))
        self.assertEqual((update.caught(self.root) or ("",))[0], "changed")
        self.assertEqual(update.phase(self.root), "updated")

    def test_catch_up_is_told_to_commit_its_own_work_and_never_push(self) -> None:
        said = update.catch_up_prompt()
        self.assertIn("commands/catch-up.md", said)
        self.assertIn("never push", said)
        self.assertIn(update.CAUGHT, said)

    def test_conflicts_are_said_and_cancel_puts_the_project_back(self) -> None:
        mine = self.conflicted()
        self.assertEqual(update.phase(self.root), "conflicts")
        card = update_card.card(self.root)
        self.assertIn("Makefile", card)
        self.assertIn("Cancel the update", card)
        update.back(self.root)
        self.assertFalse(update.merging(self.root))
        self.assertNotEqual(git(self.root, "rev-parse", "HEAD"), mine, "back to where the update began")

    def test_a_settled_merge_is_reviewed_refused_with_markers_and_kept_without(self) -> None:
        self.conflicted()
        git(self.root, "add", "Makefile")
        self.assertEqual(update.phase(self.root), "review")
        self.assertIn("Keep the update", update_card.card(self.root))
        with self.assertRaises(ValueError) as refused:
            update.keep(self.root)
        self.assertIn("conflict markers", str(refused.exception))
        (self.root / "Makefile").write_text("all:\n\tmine\n\tfactory\n", encoding="utf-8")
        git(self.root, "add", "Makefile")
        with mock.patch.object(update, "MIGRATE", NOTHING):
            finished(update.keep(self.root))
        self.assertFalse(update.merging(self.root))
        self.assertEqual(update.phase(self.root), "updated")

    def test_the_agent_is_told_to_settle_and_never_commit(self) -> None:
        said = update.resolve_prompt(["Makefile", "AGENTS.md"])
        self.assertIn("- Makefile", said)
        self.assertIn("Do not commit", said)
        self.assertIn("update-resolution.md", said)


if __name__ == "__main__":
    unittest.main()
