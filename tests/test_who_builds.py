"""Which agent builds a project and on which model: asked on the page, and what every session is started on."""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import board_settings, handover, machine_policy, who_builds
from slipwai.assets import TOOLKIT_ROOT
from slipwai.board_settings import Launch, Settings, write
from slipwai.interview_form import asked_again, form, page

FIXTURE = Path(__file__).parent / "fixtures/brief"
POLICY = {"harnesses": ["claude", "codex", "opencode"],
          "models": {"claude": ["sonnet", "haiku"], "codex": ["gpt-6.2-sol"],
                     "opencode": ["foundry/DeepSeek-V4-Pro", "foundry/grok-4.7"]}}
MACHINE = [Launch("claude", "Claude Code", ("claude",), "here"), Launch("codex", "Codex CLI", ("codex",), "here"),
           Launch("opencode", "opencode", ("opencode",), "here"), Launch("zed", "Zed", (), "not here")]


class WhoBuildsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.area = Path(tempfile.mkdtemp())
        self.folder = self.area / "sketches" / "club-boat-bookings" / "brief"
        shutil.copytree(FIXTURE, self.folder)
        policy = self.area / "policy.json"
        policy.write_text(json.dumps(POLICY), encoding="utf-8")
        for patched in (mock.patch.object(board_settings, "SETTINGS", self.area / "board.json"),
                        mock.patch.object(machine_policy, "where", lambda: policy),
                        mock.patch.object(who_builds, "launches", return_value=MACHINE),
                        mock.patch.object(handover, "agent_chosen", return_value=MACHINE[1])):
            patched.start()
            self.addCleanup(patched.stop)

    def project(self, **held: object) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / ".specify").mkdir()
        (root / ".specify/cruise.json").write_text(json.dumps({"enabled": False, "model": None, **held}))
        return root

    def picked(self, shown: str, name: str) -> list[str]:
        return re.findall(rf'name="{name}" value="([^"]*)" checked', shown)

    def test_the_page_asks_with_the_boards_own_agent_picked(self) -> None:
        shown = page({"brief": str(self.folder)}, root=self.area)
        self.assertEqual(re.findall(r'type="radio" id="init-(\w+)"', shown), ["claude", "codex", "opencode"])
        self.assertEqual(self.picked(shown, "init"), ["codex"])
        self.assertIn("on gpt-6.2-sol", shown, "its one model is said")
        self.assertNotIn('<select id="model"', shown, "and is not a choice")
        self.assertIn('type="hidden" name="model" value="gpt-6.2-sol"', shown)

    def test_another_agent_picked_brings_its_own_models(self) -> None:
        shown = asked_again({"brief": str(self.folder), "confirming": "1", "init": "opencode", "model": "gpt-6.2-sol"},
                            self.area)
        self.assertEqual(self.picked(shown, "init"), ["opencode"])
        self.assertIn('<option value="foundry/DeepSeek-V4-Pro" selected>DeepSeek-V4-Pro</option>', shown)
        self.assertNotIn("gpt-6.2-sol\"", shown, "Codex's model is no answer for opencode")
        self.assertIn("Run by opencode, on DeepSeek-V4-Pro by default", shown)
        again = asked_again({"brief": str(self.folder), "confirming": "1", "init": "opencode",
                             "model": "foundry/grok-4.7"}, self.area)
        self.assertIn("Run by opencode, on grok-4.7 by default", again)
        self.assertIn("model=foundry%2Fgrok-4.7", again, "the long form is opened with it")

    def test_the_model_is_said_to_be_the_default_and_the_fast_profile_to_have_its_own(self) -> None:
        def asked(agent: str) -> str:
            return asked_again({"brief": str(self.folder), "confirming": "1", "init": agent}, self.area)
        self.assertIn(">Default model</label>", asked("claude"))
        self.assertIn("walks the demos, has its own: sonnet.", asked("claude"))
        self.assertIn("walks the demos, uses it too until it is given its own.", asked("opencode"))

    def test_the_long_form_asks_the_model_of_the_agent_it_hands_to(self) -> None:
        self.assertIn('<select id="model"', form({"init": "claude"}, self.area))
        self.assertNotIn('<select id="model"', form({"init": "none"}, self.area))

    def test_the_models_an_agent_offered_are_named_as_it_names_them(self) -> None:
        write(Settings(models={"claude": "haiku"}, offered={"claude": [{"id": "model", "current": "opus", "values": [
            {"name": "Opus 5.5", "value": "opus"}, {"name": "Haiku 5.5", "value": "haiku"},
            {"name": "Sonnet 5.5", "value": "sonnet"}]}]}))
        self.assertEqual(who_builds.models("claude"), {"haiku": "Haiku 5.5", "sonnet": "Sonnet 5.5"})
        self.assertEqual(who_builds.model({"init": "claude"}), "haiku", "the one Settings has")
        self.assertEqual(who_builds.model({"init": "claude", "model": "opus"}), "haiku", "the policy allows no opus")

    def test_nobody_having_picked_it_is_the_first_the_machines_owner_lists(self) -> None:
        """Claude Code was handed a project on Haiku, for coming first in the alphabet: the board and the
        specification are the strongest model's work, and the policy lists that one first."""
        self.assertEqual(who_builds.model({"init": "claude"}), "sonnet", "before a session has begun")
        settings = Settings(offered={"claude": [{"id": "model", "current": "haiku", "values": [
            {"name": "Haiku 5.5", "value": "haiku"}, {"name": "Sonnet 5.5", "value": "sonnet"}]}]})
        write(settings)
        self.assertEqual(who_builds.model({"init": "claude"}), "sonnet")
        self.assertEqual(board_settings.model_set(settings, "claude"), "sonnet", "and the board's own sessions")

    def test_the_project_keeps_it_and_its_board_sessions_run_on_it(self) -> None:
        root = self.project()
        who_builds.hand(root, {"init": "claude", "model": "sonnet"})
        held = json.loads((root / ".specify/cruise.json").read_text())
        self.assertEqual((held["model"], held["model_for"], held["enabled"]), ("sonnet", "claude", False))
        self.assertEqual(who_builds.project_model(root, "claude"), "sonnet")
        self.assertEqual(who_builds.project_model(root, "codex"), "")
        self.assertEqual(who_builds.project_model(self.project(model="opus", model_for="claude"), "claude"), "",
                         "not one this machine allows")
        self.assertEqual(who_builds.project_model(self.area, "claude"), "", "a sketch has no settings of a run")
        who_builds.hand(self.project(), {"init": "none"})

    def test_every_headless_session_of_the_project_is_started_on_it(self) -> None:
        spec = importlib.util.spec_from_file_location("project_harness", TOOLKIT_ROOT / "scripts/agents/harness.py")
        assert spec is not None and spec.loader is not None
        harness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(harness)
        rows = harness.registry()
        root = self.project(model="foundry/grok-4.7", model_for="opencode")
        self.assertEqual(harness.model_flags(rows["opencode"], harness.session_model(rows["opencode"], root)),
                         " --model foundry/grok-4.7")
        self.assertIsNone(harness.session_model(rows["claude"], root), "picked for another agent")
        self.assertEqual(harness.session_model(rows["claude"], self.project(model="opus")), "opus", "set by hand")
        for script in sorted((TOOLKIT_ROOT / "scripts/agents").glob("*.py")):
            text = script.read_text(encoding="utf-8")
            if "harness.template(chosen)" in text:
                self.assertIn("harness.model_flags(chosen", text, script.name)


if __name__ == "__main__":
    unittest.main()
