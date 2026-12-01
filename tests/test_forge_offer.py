"""A host no installed forge claims: nothing guessed, nothing created, and the forge to install named.

The keel's own Gitea call was the fallback for any https host until phase 26; it is gone, and `gh` was never
anything but GitHub's. Where no installed forge handles the host, Cast off is refused, and the refusal says
which forge in the package index answers there — one GET of its probe — or, with no index to read, how to
install one by name. Installing stays a person's own command.
"""
from __future__ import annotations

import json
import subprocess
import unittest
from unittest import mock

import checkout_packages  # noqa: F401
from forge_stand_in import FIXTURE, Project

from slipwai import language_index, trunk_remote
from slipwai.index_schema import FORGE, Index, Release


def index_with(manifest: dict) -> Index:
    """A package index listing one forge release, carrying its manifest as every listing does."""
    release = Release(name=manifest["name"], version="1.0.0", url="https://example.invalid/gitea.tar.gz",
                      sha256="0" * 64, fragment=manifest, kind=FORGE)
    return Index(url="https://example.invalid/index.json", name="test", releases={manifest["name"]: [release]})


class UnclaimedTest(Project):
    def setUp(self) -> None:
        super().setUp()
        self.git("remote", "add", "origin", self.url)
        self.manifest = json.loads((FIXTURE / "forge.json").read_text(encoding="utf-8"))

    def refusal(self) -> str:
        with self.assertRaises(ValueError) as refused:
            trunk_remote.ready_to_sail(self.root)
        return str(refused.exception)

    def test_an_index_forge_whose_probe_answers_is_offered_and_not_installed(self) -> None:
        with mock.patch.object(language_index, "read_index", return_value=index_with(self.manifest)):
            said = self.refusal()
        self.assertIn("No installed forge handles 127.0.0.1, so nothing here could create the repository.", said)
        self.assertIn("127.0.0.1 answers as Gitea: install the gitea forge", said)
        self.assertIn("forge install gitea", said)
        self.assertFalse((self.packages / "gitea").exists(), "the keel never installs by itself")
        self.assertEqual(self.posted(), [])
        self.assert_no_gh()

    def test_an_index_forge_whose_probe_does_not_answer_is_not_offered(self) -> None:
        self.manifest["probe"] = {"path": "/api/v4/version", "status": [200]}
        with mock.patch.object(language_index, "read_index", return_value=index_with(self.manifest)):
            said = self.refusal()
        self.assertIn("No forge in the package index answers at 127.0.0.1", said)
        self.assertIn("forge install <name>` adds one by name", said)

    def test_with_no_index_to_read_it_says_how_to_install_one_by_name(self) -> None:
        said = self.refusal()  # the suite's index is a file: URL that is not there
        self.assertIn("The package index could not be read, so no forge was looked for", said)
        self.assertIn("forge install <name>` adds one by name", said)
        self.assert_no_gh()

    def test_the_keel_s_own_gitea_call_is_gone(self) -> None:
        """The token is there and the host is a Gitea; with the gitea forge not installed, nothing asks it."""
        self.refusal()
        self.assertEqual([path for _, path, _, _ in self.gitea.asked if path != "/api/v1/version"], [])
        self.assertFalse(hasattr(trunk_remote, "ensure_gitea"))

    def test_a_repository_that_is_there_is_pushed_to_with_no_forge_at_all(self) -> None:
        """Nothing is guessed, and nothing is stopped that worked: a push that lands is a fleet that sails."""
        subprocess.run(["git", "init", "--quiet", "--bare", "--initial-branch=main", str(self.bare)], check=True)
        trunk_remote.ready_to_sail(self.root)
        self.assertFalse(trunk_remote.unpublished(self.root))
        self.assert_no_gh()


if __name__ == "__main__":
    unittest.main()
