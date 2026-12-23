"""A slice's berth has what its session needs, and git does not carry.

hr-test-2's first slices run abreast each exited 1 three times in six seconds: the session was started in
the slice's worktree with `--mcp-config .mcp.json`, and the branch had been cut before the file was
committed. The same worktree had no projected `.claude/commands/`, so `/drive` would not have been a
command, and a `.slipwai/logs` directory a session had already written into, which the captain left —
so every line after it would have missed the gate.
"""
from __future__ import annotations

import importlib.util
import json
import shlex
import shutil
import subprocess
import tempfile
import types
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401
from test_harness import loaded

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / "assets/toolkit/scripts/agents"


def moorings() -> Any:
    spec = importlib.util.spec_from_file_location("moorings_under_test", AGENTS / "moorings.py")
    assert spec is not None and spec.loader is not None
    module: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(where: Path, *argv: str) -> None:
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *argv], cwd=where, check=True,
                   capture_output=True)


class BerthTest(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, True)
        self.root = self.home / "project with space"
        (self.root / "scripts/agents").mkdir(parents=True)
        # A projection that leaves the mark a real one leaves: the slash commands under `.claude/`.
        (self.root / "scripts/agents/project.py").write_text(
            "from pathlib import Path\n"
            "Path('.claude/commands').mkdir(parents=True, exist_ok=True)\n"
            "Path('.claude/commands/drive.md').write_text('# drive\\n')\n", encoding="utf-8")
        (self.root / ".gitignore").write_text(".env\n.claude/commands/\n.claude/skills/\n.slipwai/logs/\n",
                                              encoding="utf-8")
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "scaffold")
        (self.root / ".env").write_text("SECRET=1\n", encoding="utf-8")
        self.module = moorings()

    def test_a_berth_gets_the_projected_commands_and_the_project_s_env(self) -> None:
        berth, said = self.module.berth(self.root, "L01", "slice/L01", "main")
        self.assertIsNotNone(berth)
        self.assertEqual(said, "")
        self.assertTrue((berth / ".claude/commands/drive.md").is_file(), "/drive is a command in the berth")
        self.assertEqual((berth / ".env").read_text(encoding="utf-8"), "SECRET=1\n")
        status = subprocess.run(["git", "status", "--porcelain"], cwd=berth, capture_output=True, text=True)
        self.assertEqual(status.stdout.strip(), "", "nothing the berth was given shows up as a change")

    def migrated(self, version: str, also: str = "") -> None:
        """Trunk as `slipwai migrate` leaves it: the generator moved on, and a script with it."""
        (self.root / "project.json").write_text(json.dumps({"generator": {"updatedWith": version}}),
                                                encoding="utf-8")
        (self.root / "scripts/agents/benchmark.py").write_text(f"WALKS = '{version}'\n", encoding="utf-8")
        if also:
            (self.root / also).write_text("trunk's\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", f"Migrate to {version}")

    IDENTITY = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                "GIT_COMMITTER_EMAIL": "t@t"}

    def test_a_berth_cut_before_a_migration_takes_it_before_its_next_session(self) -> None:
        self.migrated("1")
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        (berth / "work.txt").write_text("the slice's own\n", encoding="utf-8")
        git(berth, "add", "-A")
        git(berth, "commit", "-q", "-m", "L01 T001")
        (berth / "half.txt").write_text("not committed yet\n", encoding="utf-8")
        self.migrated("2")
        with mock.patch.dict("os.environ", self.IDENTITY):
            said = self.module.caught_up(self.root, berth, "main")
            self.assertIn("has taken its 2 file(s) from main", said)
            self.assertEqual((berth / "scripts/agents/benchmark.py").read_text(encoding="utf-8"), "WALKS = '2'\n")
            self.assertTrue((berth / "work.txt").is_file() and (berth / "half.txt").is_file())
            self.assertEqual(self.module.caught_up(self.root, berth, "main"), "", "once, not at every session")
        status = subprocess.run(["git", "status", "--porcelain"], cwd=berth, capture_output=True, text=True)
        self.assertEqual(status.stdout.strip(), "?? half.txt", "committed, and the slice's own work untouched")

    def test_a_berth_takes_the_next_migration_too(self) -> None:
        """manda, migrated three times in a day: what the first take gave a berth was its own from then on."""
        self.migrated("1")
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        with mock.patch.dict("os.environ", self.IDENTITY):
            for version in ("2", "3"):
                self.migrated(version)
                self.assertIn("has taken", self.module.caught_up(self.root, berth, "main"))
        self.assertEqual((berth / "scripts/agents/benchmark.py").read_text(encoding="utf-8"), "WALKS = '3'\n")

    def test_a_sibling_s_merge_is_not_a_migration_and_is_left_for_the_slice_s_own_merge(self) -> None:
        self.migrated("1")
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        (self.root / "sibling.txt").write_text("L02\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "L02 merged")
        self.assertEqual(self.module.caught_up(self.root, berth, "main"), "")
        self.assertFalse((berth / "sibling.txt").exists())
        self.assertEqual(self.module.caught_up(self.root, self.root, "main"), "", "the checkout is trunk")

    def test_a_sibling_s_work_that_conflicts_does_not_keep_the_migration_out(self) -> None:
        """lean-coffee-club, 2026-11-19: trunk's whole would not merge into three berths, because a sibling's
        merged code touched what the slice was writing, and they ran on the old pages."""
        self.migrated("1", also="shared.txt")
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        (berth / "shared.txt").write_text("the slice's\n", encoding="utf-8")
        git(berth, "add", "-A")
        git(berth, "commit", "-q", "-m", "L01 T001")
        (self.root / "shared.txt").write_text("a sibling's\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "L02 merged")
        self.migrated("2")
        with mock.patch.dict("os.environ", self.IDENTITY):
            said = self.module.caught_up(self.root, berth, "main")
        self.assertIn("has taken its 2 file(s) from main", said)
        self.assertEqual((berth / "scripts/agents/benchmark.py").read_text(encoding="utf-8"), "WALKS = '2'\n")
        self.assertEqual((berth / "shared.txt").read_text(encoding="utf-8"), "the slice's\n",
                         "the sibling's work is met at the slice's merge, not here")

    def test_a_file_of_the_migration_the_slice_changed_is_left_as_the_slice_has_it_and_named(self) -> None:
        self.migrated("1")
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        (berth / "scripts/agents/benchmark.py").write_text("the slice's own edit\n", encoding="utf-8")
        git(berth, "add", "-A")
        git(berth, "commit", "-q", "-m", "L01 T001")
        self.migrated("2")
        with mock.patch.dict("os.environ", self.IDENTITY):
            said = self.module.caught_up(self.root, berth, "main")
        self.assertIn("has taken its 1 file(s) from main", said)
        self.assertIn("scripts/agents/benchmark.py it changed itself and kept", said)
        self.assertEqual((berth / "scripts/agents/benchmark.py").read_text(encoding="utf-8"),
                         "the slice's own edit\n")

    def test_the_commit_it_makes_is_gone_when_the_slice_is_rebased_onto_trunk(self) -> None:
        """Which is what the harbourmaster does at the merge: trunk already says the same."""
        self.migrated("1")
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        (berth / "work.txt").write_text("the slice's own\n", encoding="utf-8")
        git(berth, "add", "-A")
        git(berth, "commit", "-q", "-m", "L01 T001")
        self.migrated("2")
        with mock.patch.dict("os.environ", self.IDENTITY):
            self.module.caught_up(self.root, berth, "main")
            git(berth, "rebase", "-q", "main")
        log = subprocess.run(["git", "log", "--format=%s", "main..HEAD"], cwd=berth, capture_output=True, text=True)
        self.assertEqual(log.stdout.split("\n")[:-1], ["L01 T001"])

    def test_a_merged_berth_s_containers_and_its_branch_go_with_it(self) -> None:
        """lean-coffee-club's MT1 merged, its worktree went, and its database and sign-in server ran on."""
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        forge = self.home / "forge.git"
        git(self.home, "init", "-q", "--bare", str(forge))
        git(self.root, "remote", "add", "origin", str(forge))
        git(self.root, "push", "-q", "origin", "slice/L01")
        git(self.root, "fetch", "-q", "origin")
        asked: list[list[str]] = []
        real = subprocess.run

        def docker(argv: list[str], **given: Any) -> Any:
            if argv[0] != "docker":
                return real(argv, **given)
            asked.append(argv)
            listing = argv[1] == "ps"
            named = any(one.startswith("name=") for one in argv)
            return subprocess.CompletedProcess(argv, 0, ("aaa\nbbb\n" if named else "bbb\nccc\n") if listing
                                               else "aaa\nbbb\nccc\n", "")

        with mock.patch.object(self.module.shutil, "which", return_value="/usr/bin/docker"), \
                mock.patch.object(self.module.subprocess, "run", docker):
            said = self.module.leave(self.root, berth)
        self.assertFalse(berth.exists())
        self.assertIn("3 container(s)", said)
        self.assertIn(f"name=^/?{berth.name.lower()}-", asked[1], "the hyphen keeps -l01- from taking -l010-")
        self.assertEqual(asked[-1], ["docker", "rm", "--force", "--volumes", "aaa", "bbb", "ccc"])
        branches = subprocess.run(["git", "branch", "--list", "slice/L01"], cwd=self.root, capture_output=True,
                                  text=True).stdout
        self.assertEqual(branches.strip(), "", "the forge holds the branch, so the local one went")

    def test_a_berth_that_was_kept_keeps_what_it_is_running_and_its_branch(self) -> None:
        """Kept for work nobody landed — a tracked file edited and not committed — and for nothing less: a
        file git does not track is what a build left lying, and went on keeping every merged slice's berth."""
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        tracked = self.module.git(berth, "ls-files").stdout.split()[0]
        (berth / tracked).write_text("somebody's, and not committed\n", encoding="utf-8")
        with mock.patch.object(self.module, "stop_services") as stopped:
            said = self.module.leave(self.root, berth)
        self.assertIn("was kept", said)
        self.assertIn(tracked, said)
        stopped.assert_not_called()
        self.assertTrue(berth.exists())

    def test_a_berth_holding_only_what_git_does_not_track_goes_with_it(self) -> None:
        berth, _ = self.module.berth(self.root, "L01", "slice/L01", "main")
        (berth / "build.log").write_text("output nobody tracks\n", encoding="utf-8")
        with mock.patch.object(self.module, "stop_services", return_value=0):
            self.assertEqual(self.module.leave(self.root, berth), "")
        self.assertFalse(berth.exists())

    def test_a_sibling_s_half_made_worktree_is_waited_out_and_not_parked_on(self) -> None:
        """Windows CI parked L03 on `failed to read .git/worktrees/<L04>/commondir`: L04's berth was being
        made at the same instant. Git is made to refuse once that way here, and the berth is made anyway."""
        real, refused = self.module.git, list[tuple[str, ...]]()

        def git_once_racing(root: Path, *argv: str) -> subprocess.CompletedProcess[str]:
            if argv[:2] == ("worktree", "add") and not refused:
                refused.append(argv)
                return subprocess.CompletedProcess(argv, 128, "", "fatal: failed to read "
                                                   ".git/worktrees/project-L04/commondir: No error\n")
            return real(root, *argv)

        self.module.git = git_once_racing
        self.module.time = types.SimpleNamespace(sleep=lambda seconds: None)
        berth, said = self.module.berth(self.root, "L03", "slice/L03", "main")
        self.assertEqual(len(refused), 1)
        self.assertIsNotNone(berth, said)
        self.assertTrue((berth / ".claude/commands/drive.md").is_file())

    def test_a_berth_in_the_way_says_both_steps_that_carry_the_slice_on(self) -> None:
        """Nothing re-checks the berth, and a slice with an open park is skipped: hr-test-2's L04 was moved
        on by neither step alone — told go with the berth still there, it parked again."""
        (self.root.parent / f".{self.root.name}_slices/L04").mkdir(parents=True)
        berth, said = self.module.berth(self.root, "L04", "slice/L04", "main")
        self.assertIsNone(berth)
        self.assertIn("check slice/L04 out in it, then answer this park (say go) and the slice is carried on",
                      said)

    def test_lines_a_session_wrote_before_the_link_are_kept_aside_and_the_log_is_linked(self) -> None:
        berth = self.root.parent / f"{self.root.name}-L02"
        git(self.root, "worktree", "add", "-q", "-b", "slice/L02", str(berth), "main")
        (berth / ".slipwai/logs/feature").mkdir(parents=True)
        (berth / ".slipwai/logs/feature/fairway.jsonl").write_text('{"kind": "demo"}\n', encoding="utf-8")
        found, said = self.module.berth(self.root, "L02", "slice/L02", "main")
        self.assertEqual(found.resolve(), berth.resolve())
        self.assertTrue(self.module.is_link(berth / ".slipwai/logs"), "every later line lands in the shared log")
        aside = [path for path in (berth / ".slipwai").iterdir() if path.name.startswith("logs.unread-")]
        self.assertEqual(len(aside), 1)
        self.assertEqual((aside[0] / "feature/fairway.jsonl").read_text(encoding="utf-8"), '{"kind": "demo"}\n')
        self.assertIn("kept at", said)

    def test_a_link_to_where_the_logs_were_before_a_migration_is_made_again(self) -> None:
        """game-club-manager's AC4: linked before the project moved its run state, its seed's line fell
        through a link to a folder that was gone; TB1, rebased mid-run, found the new place unlinked."""
        berth, _ = self.module.berth(self.root, "L05", "slice/L05", "main")
        old = self.root / ".slipwai/logs"
        self.assertEqual((berth / ".slipwai/logs").resolve(), old.resolve())
        # The migration: the project's logs move under `.slipwai/run/`, and its ignore file says so.
        (self.root / ".slipwai/run").mkdir(parents=True)
        old.rename(self.root / ".slipwai/run/logs")
        (self.root / ".gitignore").write_text(".env\n.claude/commands/\n.claude/skills/\n.slipwai/run/\n",
                                              encoding="utf-8")
        self.assertFalse((berth / ".slipwai/logs").exists(), "the berth's link reaches nothing now")
        self.assertEqual(self.module.linked(self.root, berth), "")
        moved = (self.root / ".slipwai/run/logs").resolve()
        # Where the berth's tree says today, and where it will say once it is rebased onto the migration.
        self.assertEqual((berth / ".slipwai/logs").resolve(), moved)
        self.assertEqual((berth / ".slipwai/run/logs").resolve(), moved)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=berth, capture_output=True, text=True)
        self.assertEqual(status.stdout.strip(), "", "neither link shows up as the slice's change")

    def test_a_skill_the_checkout_has_is_carried_in_and_one_the_berth_has_is_left(self) -> None:
        """Spec Kit's skills come from `specify init`, not the projection, and hr-test-2's L03, L06 and L04
        each parked on `check-speckit` for a person to copy them in by hand."""
        (self.root / ".claude/skills/speckit-plan").mkdir(parents=True)
        (self.root / ".claude/skills/speckit-plan/SKILL.md").write_text("# plan\n", encoding="utf-8")
        (self.root / ".claude/skills/drive").mkdir(parents=True)
        (self.root / ".claude/skills/drive/SKILL.md").write_text("old\n", encoding="utf-8")
        berth = self.root.parent / f"{self.root.name}-L05"
        git(self.root, "worktree", "add", "-q", "-b", "slice/L05", str(berth), "main")
        (berth / ".claude/skills/drive").mkdir(parents=True)
        (berth / ".claude/skills/drive/SKILL.md").write_text("projected\n", encoding="utf-8")
        self.assertEqual(self.module.furnished(self.root, berth), "")
        self.assertEqual((berth / ".claude/skills/speckit-plan/SKILL.md").read_text(encoding="utf-8"), "# plan\n")
        self.assertEqual((berth / ".claude/skills/drive/SKILL.md").read_text(encoding="utf-8"), "projected\n")

    def test_the_project_s_own_checkout_is_never_furnished(self) -> None:
        self.assertEqual(self.module.furnished(self.root, self.root), "")
        self.assertFalse((self.root / ".claude").exists())


class McpFlagTest(unittest.TestCase):
    def test_the_mcp_file_is_named_by_the_project_s_absolute_path_quoted(self) -> None:
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, True)
        root = home / "hr-test 11.25.24"
        root.mkdir()
        (root / ".mcp.json").write_text("{}", encoding="utf-8")
        harness = loaded(root)
        line, _why = harness.template(harness.registry()["claude"])
        argv = shlex.split(line.replace("{prompt}", "p"))
        self.assertIn("--mcp-config", argv)
        self.assertEqual(argv[argv.index("--mcp-config") + 1], str(root / ".mcp.json"))

    def test_no_flag_where_the_project_has_no_mcp_file(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        harness = loaded(root)
        line, _why = harness.template(harness.registry()["claude"])
        self.assertNotIn("--mcp-config", line)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
