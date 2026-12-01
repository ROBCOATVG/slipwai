"""A person choosing a project's forge (`slipwai forge use`, 26.1e), and the keel reading that forge (26.3d, 26.4).

`forge use` is how a project made before forges were packages gets one recorded, and how a wrong guess is
corrected; `none` keeps every path as it was. What the keel reads from the chosen forge instead of naming
one: the tools and credential `preflight` asks for, where CI files go, and where an adopted repository's
gate goes.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401
from forge_stand_in import FIXTURE, IDENTITY

from slipwai import forge_use, loaded_forges, preflight
from slipwai.errors import GenerationError
from slipwai.forge_directory import ForgePackage
from slipwai.layout import Layout
from slipwai.project import adopted_ci, renovate
from slipwai.target_templates import target_scripts


class ForgeUseTest(unittest.TestCase):
    def setUp(self) -> None:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        home = Path(held.name)
        self.root, self.packages = home / "demo", home / "packages"
        self.root.mkdir()
        self.packages.mkdir()
        shutil.copytree(FIXTURE, self.packages / "gitea", ignore=shutil.ignore_patterns("__pycache__"))
        (self.root / "project.json").write_text('{\n  "name": "demo",\n  "target": "none"\n}\n', encoding="utf-8")
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", "scaffold")
        for patched in (mock.patch.dict(os.environ, {"SLIPWAI_LANGUAGES": str(self.packages)}),
                        mock.patch.object(forge_use, "login_environment",
                                          side_effect=lambda **_: {**os.environ, **IDENTITY})):
            patched.start()
            self.addCleanup(patched.stop)

    def git(self, *argv: str) -> str:
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@local", *argv], cwd=self.root,
                              capture_output=True, text=True, check=False).stdout

    def recorded(self) -> dict:
        return json.loads((self.root / "project.json").read_text(encoding="utf-8"))

    def test_use_records_the_forge_ships_its_script_and_commits_both(self) -> None:
        said = forge_use.use(self.root, "gitea")
        self.assertIn("project.json records the gitea forge", said[0])
        self.assertEqual(self.recorded()["forge"], "gitea")
        self.assertTrue((self.root / "scripts/forge.py").is_file())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertIn("slipwai forge use", self.git("log", "-1", "--format=%B"))

    def test_use_corrects_a_forge_already_recorded_and_none_says_no_forge(self) -> None:
        forge_use.use(self.root, "gitea")
        forge_use.use(self.root, "none")
        self.assertEqual(self.recorded()["forge"], "none")
        self.assertEqual(list(self.recorded()), ["name", "target", "forge"], "once, beside target")

    def test_a_forge_not_installed_is_refused_with_the_install(self) -> None:
        with self.assertRaisesRegex(GenerationError, "forge install gitlab"):
            forge_use.use(self.root, "gitlab")
        self.assertNotIn("forge", self.recorded())

    def test_refused_while_a_fleet_is_out(self) -> None:
        with mock.patch.object(forge_use, "live", return_value=["harbourmaster (pid 7)"]), \
                self.assertRaisesRegex(GenerationError, "a fleet is out"):
            forge_use.use(self.root, "gitea")
        self.assertNotIn("forge", self.recorded())


class ReadFromTheForgeTest(unittest.TestCase):
    def setUp(self) -> None:
        manifest = json.loads((FIXTURE / "forge.json").read_text(encoding="utf-8"))
        self.gitea = ForgePackage("gitea", FIXTURE, manifest)

    def test_preflight_asks_for_the_forge_s_token_and_never_for_gh(self) -> None:
        with mock.patch.dict(os.environ, {"GITEA_TOKEN": ""}):
            rows = preflight.forge_needs(self.gitea)
        self.assertEqual([what for what, _, _ in rows], ["GITEA_TOKEN"])
        self.assertIn("Generate token", rows[0][2])
        with mock.patch.dict(os.environ, {"GITEA_TOKEN": "t0ken"}):
            self.assertEqual(preflight.forge_needs(self.gitea), [])

    def test_generate_given_a_gitea_remote_asks_for_its_token_and_never_for_gh(self) -> None:
        with tempfile.TemporaryDirectory() as held:
            shutil.copytree(FIXTURE, Path(held) / "gitea", ignore=shutil.ignore_patterns("__pycache__"))
            manifest = Path(held) / "gitea/forge.json"
            declared = json.loads(manifest.read_text(encoding="utf-8"))
            declared["hosts"] = ["git.example.dev"]  # claimed outright, so nothing is probed
            manifest.write_text(json.dumps(declared), encoding="utf-8")
            with mock.patch.dict(os.environ, {"SLIPWAI_LANGUAGES": held, "GITEA_TOKEN": ""}), \
                    mock.patch.object(preflight, "managed", return_value=True):
                forge = preflight.forge_for("cloud", "https://git.example.dev/me/demo.git")
                assert forge is not None
                self.assertEqual(forge.name, "gitea")
                self.assertEqual([what for what, _, _ in preflight.forge_needs(forge)], ["GITEA_TOKEN"])

    def test_a_target_that_asks_forge_py_is_refused_beside_a_remote_no_forge_claims(self) -> None:
        with tempfile.TemporaryDirectory() as held, \
                mock.patch.dict(os.environ, {"SLIPWAI_LANGUAGES": held}), \
                mock.patch.object(preflight, "managed", return_value=True), \
                mock.patch.object(preflight, "needs_forge_script", return_value=True), \
                self.assertRaises(GenerationError) as refused:
            preflight.forge_for("cloud", "git@git.example.dev:me/demo.git")
        self.assertIn("asks the forge through scripts/forge.py, and no installed forge handles git.example.dev",
                      str(refused.exception))
        self.assertIn("forge install <name>", str(refused.exception))

    def test_a_target_with_its_own_forge_code_and_github_keep_today_s_row(self) -> None:
        with mock.patch.object(preflight, "managed", return_value=True):
            self.assertIsNone(preflight.forge_for("cloud", "git@github.com:me/demo.git"))
            self.assertIsNone(preflight.forge_for("cloud", ""))

    def test_renovate_s_pattern_follows_the_forge_s_ci_directory(self) -> None:
        self.assertEqual(renovate.workflows_pattern(".github/workflows"), renovate.WORKFLOWS)
        self.assertEqual(renovate.workflows_pattern(".forgejo/workflows"), "/^\\.forgejo/workflows/[^/]+\\.ya?ml$/")

    def test_ci_files_go_where_github_and_gitea_both_read_them_with_no_forge_chosen(self) -> None:
        self.assertEqual(loaded_forges.ci_directory(), ".github/workflows")
        self.assertEqual(loaded_forges.ci_of("not-installed")["directory"], ".github/workflows")

    def test_an_adopted_gate_goes_under_the_installed_forge_s_ci_directory(self) -> None:
        with tempfile.TemporaryDirectory() as held:
            shutil.copytree(FIXTURE, Path(held) / "gitea", ignore=shutil.ignore_patterns("__pycache__"))
            with mock.patch.dict(os.environ, {"SLIPWAI_LANGUAGES": held}):
                self.assertEqual(adopted_ci.gate_path("gitea", Layout()), ".github/workflows/verify-delivery.yml")
                manifest = Path(held) / "gitea/forge.json"
                declared = json.loads(manifest.read_text(encoding="utf-8"))
                declared["ci"]["directory"] = ".forgejo/workflows"
                manifest.write_text(json.dumps(declared), encoding="utf-8")
                self.assertEqual(adopted_ci.gate_path("gitea", Layout()), ".forgejo/workflows/verify-delivery.yml")
        self.assertEqual(adopted_ci.gate_path("github", Layout()), ".github/workflows/verify-delivery.yml")

    def test_a_new_target_s_bootstrap_asks_the_forge_script_and_names_no_forge(self) -> None:
        bootstrap = target_scripts("toy-cloud")["scripts/bootstrap.py"]
        compile(bootstrap, "bootstrap.py", "exec")
        self.assertIn('forge("ensure-repo", "--private")', bootstrap)
        for named in ("gh ", "GITEA_TOKEN", "github.com"):
            self.assertNotIn(named, bootstrap)


if __name__ == "__main__":
    unittest.main()
