"""Cast off on a remote whose forge is an installed package: the repository made by that forge, then pushed.

moustache-rating-app was given `https://git.treyco.dev/luke.gee/mo`, a Gitea, on the board. The keel could
create a repository on GitHub and nowhere else, nothing was ever pushed, and the fleet cast off onto a
remote that did not exist. Here the same case is run against a stand-in Gitea with the gitea forge
installed: the forge is found by its probe, asked through its own `forge.py`, and `gh` is never run.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages
from forge_stand_in import Project

from slipwai import loaded_forges, trunk_remote


class CastOffTest(Project):
    def setUp(self) -> None:
        super().setUp()
        self.install_gitea()

    def test_a_gitea_remote_with_no_repository_is_created_pushed_and_sails(self) -> None:
        self.git("remote", "add", "origin", self.url)
        trunk_remote.ready_to_sail(self.root)  # refused would raise
        self.assertEqual(self.posted(), [{"name": "demo", "private": True, "default_branch": "main"}])
        self.assertEqual(self.git("rev-parse", "main", where=self.bare).stdout, self.git("rev-parse", "main").stdout)
        self.assertFalse(trunk_remote.unpublished(self.root))
        self.assert_no_gh()

    def test_the_token_goes_to_the_forge_s_api_and_never_to_the_probe(self) -> None:
        self.git("remote", "add", "origin", self.url)
        trunk_remote.ready_to_sail(self.root)
        probe = [token for method, path, token, _ in self.gitea.asked if path == "/api/v1/version"]
        self.assertEqual(probe, [""], "one GET, and no token sent to a host a person typed")
        self.assertIn(("POST", "/api/v1/user/repos", "token t0ken"),
                      [(method, path, token) for method, path, token, _ in self.gitea.asked])

    def test_a_project_made_before_is_worked_out_each_time_and_nothing_is_recorded_by_a_read(self) -> None:
        self.git("remote", "add", "origin", self.url)
        self.assertEqual(getattr(loaded_forges.forge_of(self.root), "name", None), "gitea")
        trunk_remote.ready_to_sail(self.root)
        self.assertNotIn("forge", self.recorded())
        self.assertFalse((self.root / "scripts/forge.py").exists())

    def test_a_repository_that_is_there_is_pushed_to_and_not_made(self) -> None:
        subprocess.run(["git", "init", "--quiet", "--bare", "--initial-branch=main", str(self.bare)], check=True)
        self.git("remote", "add", "origin", self.url)
        trunk_remote.ready_to_sail(self.root)
        self.assertEqual(self.posted(), [])
        self.assertFalse(trunk_remote.unpublished(self.root))

    def test_with_no_token_cast_off_is_refused_naming_the_forge_s_credential(self) -> None:
        self.env = {key: value for key, value in self.env.items() if key != "GITEA_TOKEN"}
        self.git("remote", "add", "origin", self.url)
        with self.assertRaises(ValueError) as refused:
            trunk_remote.ready_to_sail(self.root)
        said = str(refused.exception)
        self.assertIn("set GITEA_TOKEN where the board runs", said)
        self.assertIn("Settings → Applications → Generate token", said)
        self.assertEqual(self.posted(), [])
        self.assertTrue(trunk_remote.unpublished(self.root))
        self.assert_no_gh()

    def test_a_remote_given_on_the_board_records_the_forge_ships_its_script_and_commits_both(self) -> None:
        said = trunk_remote.add_remote(self.root, self.url)
        self.assertIn("The gitea forge handles 127.0.0.1: project.json records it", said)
        self.assertEqual(self.recorded()["forge"], "gitea")
        self.assertEqual(list(self.recorded()), ["name", "target", "forge"], "beside target, where metadata puts it")
        self.assertTrue((self.root / "scripts/forge.py").is_file())
        self.assertEqual(self.git("status", "--porcelain").stdout, "", "recorded and shipped in one commit")
        pushed = self.git("show", "main:project.json", where=self.bare).stdout
        self.assertIn('"forge": "gitea"', pushed, "the commit went out with the push")
        self.assert_no_gh()

    def test_a_remote_given_while_the_project_is_made_is_recorded_for_init_s_commit(self) -> None:
        trunk_remote.given(self.root, self.url)
        self.assertEqual(self.recorded()["forge"], "gitea")
        self.assertIn("project.json", self.git("status", "--porcelain").stdout, "./init's commit carries it")
        self.assertFalse(self.bare.exists(), "published before ./init's work was committed")
        lines: list[str] = []
        session = trunk_remote.publishing(self.root)[0].session
        assert session is not None
        session(mock.Mock(say=lines.append))
        self.assertIn("Created me/demo on 127.0.0.1, private.", lines)

    def test_a_target_that_deploys_records_the_forge_and_leaves_origin_to_init(self) -> None:
        trunk_remote.given(self.root, "", deployed=self.url)
        self.assertEqual(self.recorded()["forge"], "gitea")
        self.assertFalse(trunk_remote.has_remote(self.root))

    def test_a_forge_already_recorded_is_never_overwritten(self) -> None:
        (self.root / "project.json").write_text('{"name": "demo", "target": "none", "forge": "other"}\n',
                                                encoding="utf-8")
        self.assertEqual(loaded_forges.settle(self.root, self.url, commit=False), "")
        self.assertEqual(self.recorded()["forge"], "other")

    def test_a_recorded_forge_that_is_not_installed_says_how_to_install_it(self) -> None:
        (self.root / "project.json").write_text('{"name": "demo", "target": "none", "forge": "gitlab"}\n',
                                                encoding="utf-8")
        self.git("remote", "add", "origin", self.url)
        with self.assertRaisesRegex(ValueError, "names the gitlab forge, which is not installed here"):
            trunk_remote.ready_to_sail(self.root)
        self.assertEqual(self.posted(), [])


class RemoteTest(unittest.TestCase):
    """How a remote's host is read, before anything is asked of it."""

    def test_each_spelling_git_takes(self) -> None:
        located = loaded_forges.located
        self.assertEqual(located("https://Git.Example.dev:8443/me/x.git"),
                         loaded_forges.Where("https", "git.example.dev:8443", "git.example.dev"))
        self.assertEqual(located("git@git.example.dev:me/x.git"),
                         loaded_forges.Where("", "git.example.dev", "git.example.dev"))
        self.assertEqual(located("ssh://git@git.example.dev:2222/me/x.git").scheme, "", "ssh is never probed")
        for local in ("/srv/x.git", "./x.git", "C:\\work\\x.git", "file:///srv/x.git", ""):
            self.assertEqual(located(local), loaded_forges.Where(), local)

    def test_github_with_no_forge_for_it_is_today_s_path_and_nothing_is_probed(self) -> None:
        with tempfile.TemporaryDirectory() as empty, mock.patch.object(loaded_forges, "answers") as probed, \
                mock.patch.dict(os.environ, {"SLIPWAI_LANGUAGES": str(checkout_packages.PACKAGES)}):
            choice = loaded_forges.choose(Path(empty), "git@github.com:me/x.git")
        self.assertTrue(choice.today)
        probed.assert_not_called()


if __name__ == "__main__":
    unittest.main()
