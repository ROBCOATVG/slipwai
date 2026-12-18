"""A project deleted, from the voyage's Project tab or `slipwai project delete`: on a hosted board only one in
its projects folder, on a person's own machine only a folder with a `project.json`; only with its name typed;
never under something running; its worktrees with it and nothing beside it; nothing of it left in memory."""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from board_fixture import BoardTest

from slipwai import cli_project, machine_policy, people, project_removal
from slipwai.seats import Bench


def git(where: Path, *argv: str) -> None:
    subprocess.run(["git", "-C", str(where), *argv], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org"})


def made(folder: Path, name: str) -> Path:
    """A project as `generate` leaves one: its `project.json`, and its run state where a 2.1 project keeps it."""
    root = folder / name
    (root / ".slipwai" / "run").mkdir(parents=True)
    (root / "project.json").write_text("{}", encoding="utf-8")
    (root / ".gitignore").write_text(".slipwai/run/\n", encoding="utf-8")
    return root


class Local(unittest.TestCase):
    """A person's own machine: no policy, so no projects folder."""

    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp()).resolve()
        patched = mock.patch.object(machine_policy, "where", lambda: self.home / "none.json")
        patched.start()
        self.addCleanup(patched.stop)

    def test_the_project_and_the_worktrees_git_made_for_it_go_and_nothing_beside_it(self) -> None:
        root = made(self.home, "feed")
        git(root, "init", "-q")
        git(root, "add", "project.json", ".gitignore")
        git(root, "commit", "-qm", "first")
        git(root, "worktree", "add", "-q", "--detach", str(self.home / "feed-ORD-01"))
        git(root, "worktree", "add", "-q", "--detach", str(self.home / "feed-try"))
        made(self.home, "feed-v2")  # another project whose name starts with this one's
        (self.home / "notes").mkdir()
        self.assertEqual(project_removal.delete(root, "feed"), "deleted feed, and its 2 worktrees")
        self.assertEqual(sorted(one.name for one in self.home.iterdir()), ["feed-v2", "notes"])

    def test_a_link_inside_is_removed_and_what_it_reaches_is_not(self) -> None:
        root = made(self.home, "feed")
        (self.home / "kept").mkdir()
        (self.home / "kept/notes.md").write_text("mine", encoding="utf-8")
        try:
            (root / "logs").symlink_to(self.home / "kept", target_is_directory=True)
        except OSError:  # Windows without the right to make one
            self.skipTest("this machine may not make a symlink")
        (root / "locked.txt").write_text("x", encoding="utf-8")
        (root / "locked.txt").chmod(0o444)  # as git leaves every object it writes
        self.assertEqual(project_removal.delete(root, "feed"), "deleted feed")
        self.assertFalse(root.exists())
        self.assertEqual((self.home / "kept/notes.md").read_text(encoding="utf-8"), "mine")

    def test_only_with_its_name_typed(self) -> None:
        root = made(self.home, "feed")
        with self.assertRaisesRegex(ValueError, "type feed to delete it"):
            project_removal.delete(root, "fee")
        self.assertTrue(root.is_dir())

    def test_only_a_slipwai_project_and_never_home_or_above_it(self) -> None:
        (self.home / "notes").mkdir()
        with self.assertRaisesRegex(ValueError, "has no project.json"):
            project_removal.delete(self.home / "notes", "notes")
        (self.home / "project.json").write_text("{}", encoding="utf-8")
        with mock.patch.object(Path, "home", lambda: self.home / "me"), \
                self.assertRaisesRegex(ValueError, "never deleted"):
            project_removal.delete(self.home, self.home.name)
        with self.assertRaisesRegex(ValueError, "there is no project"):
            project_removal.delete(self.home / "absent", "absent")
        self.assertTrue((self.home / "notes").is_dir())

    def test_never_under_a_fleet_still_running(self) -> None:
        root = made(self.home, "feed")
        (root / ".slipwai/run/running").mkdir()
        (root / ".slipwai/run/running/harbourmaster.pid").write_text(str(os.getpid()), encoding="utf-8")
        with self.assertRaisesRegex(project_removal.Busy, "the fleet is still running in feed: press Stop"):
            project_removal.delete(root, "feed")
        self.assertTrue(root.is_dir())

    def test_never_under_try_its_apps(self) -> None:
        root = made(self.home, "feed")
        (root / ".slipwai/run/try-it").mkdir()
        (root / ".slipwai/run/try-it/state.json").write_text(json.dumps({"pids": {"web": os.getpid()}}),
                                                              encoding="utf-8")
        with self.assertRaisesRegex(project_removal.Busy, "stop Try it"):
            project_removal.delete(root, "feed")

    def test_the_board_forgets_it_and_a_board_started_on_it_starts_beside_it(self) -> None:
        root = made(self.home, "feed")
        bench = Bench(root)
        bench.outfit(root, starting=True).launched = True
        people.at("ann")
        people.acted(root)
        people.at("")
        project_removal.delete(root, "feed", bench)
        self.assertNotIn(root, bench.outfits)
        self.assertEqual(people.starter(root), "")
        self.assertEqual(bench.start, self.home)

    def test_the_project_tab_offers_it_or_says_why_not(self) -> None:
        root = made(self.home, "feed")
        self.assertIn('data-remove="feed"', project_removal.project_card(root))
        (self.home / "notes").mkdir()
        self.assertIn("has no project.json", project_removal.project_card(self.home / "notes"))

    def test_the_command_line_deletes_it_with_its_name_and_asks_for_it_otherwise(self) -> None:
        root = made(self.home, "feed")
        said, wrong = io.StringIO(), io.StringIO()
        with mock.patch("sys.stdin", io.StringIO()), contextlib.redirect_stderr(wrong), \
                self.assertRaises(SystemExit):
            cli_project.project_main(["delete", str(root)])
        self.assertIn("--confirm feed", wrong.getvalue())
        self.assertTrue(root.is_dir())
        with contextlib.redirect_stdout(said):
            cli_project.project_main(["delete", str(root), "--confirm", "feed"])
        self.assertEqual(said.getvalue().strip(), "deleted feed")
        self.assertFalse(root.exists())


class Hosted(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp()).resolve() / "projects"
        self.home.mkdir()
        policy = self.home.parent / "policy.json"
        policy.write_text(json.dumps({"projects": str(self.home)}), encoding="utf-8")
        patched = mock.patch.object(machine_policy, "where", lambda: policy)
        patched.start()
        self.addCleanup(patched.stop)

    def test_only_a_project_in_the_projects_folder(self) -> None:
        (self.home / "being-made").mkdir()  # no project.json yet, and still somebody's project
        (self.home / ".uploads").mkdir()
        elsewhere = made(self.home.parent, "elsewhere")
        for root in (self.home, self.home / ".uploads", elsewhere):
            with self.subTest(root=root), self.assertRaisesRegex(ValueError, "only a project in"):
                project_removal.delete(root, root.name)
        self.assertEqual(project_removal.delete(self.home / "being-made", "being-made"), "deleted being-made")

    def test_the_command_line_takes_a_projects_name(self) -> None:
        made(self.home, "feed")
        with contextlib.redirect_stdout(io.StringIO()):
            cli_project.project_main(["delete", "feed", "--confirm", "feed"])
        self.assertFalse((self.home / "feed").exists())


class Route(BoardTest):
    def test_the_board_deletes_the_windows_project_and_the_window_goes_back_to_the_start(self) -> None:
        home = Path(tempfile.mkdtemp()).resolve()
        root = made(home, "feed")
        with mock.patch.object(machine_policy, "where", lambda: home / "none.json"):
            self.assertEqual(self.post("/attach", {"root": str(root)})[0], 200)
            self.assertIn('data-remove="feed"', self.get("/voyage")[1])
            self.assertEqual(self.post("/project/delete", {"typed": "nope"})[0], 400)
            self.assertTrue(root.is_dir())
            self.assertEqual(self.post("/project/delete", {"typed": "feed"}), (200, "deleted feed"))
            self.assertFalse(root.exists())
            self.assertEqual(self.get("/")[0], 200)
        self.assertEqual(self.seats()[self.seat].root, self.root)


if __name__ == "__main__":
    unittest.main()
