"""Which model each profile of a project runs on: the defaults it is made with, and the board's tab for them."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import board_settings, machine_policy, profiles, who_builds
from slipwai.assets import TOOLKIT_ROOT
from slipwai.dials import MODELS, set_dial
from slipwai.project.cruise import cruise_config
from slipwai.project.stage_models import stage_models
from slipwai.settings_card import file_tab

STRONG, FLASH = "foundry/DeepSeek-V4-Pro", "foundry/DeepSeek-V4.1-Flash"
POLICY = {"harnesses": ["codex", "claude", "opencode"],
          "models": {"claude": ["opus", "sonnet"], "codex": ["sol"], "opencode": [STRONG, FLASH]},
          "profiles": {"opencode": {"fast": FLASH, "review": "not/allowed"}}}
RECORDER = "import pathlib, sys\npathlib.Path('asked.txt').write_text(sys.argv[0] + ' ' + ' '.join(sys.argv[1:]))\n"


class ProfilesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / ".specify").mkdir()
        (self.root / ".specify/models.json").write_text(stage_models(), encoding="utf-8")
        (self.root / ".specify/cruise.json").write_text(cruise_config(), encoding="utf-8")
        policy = self.root / "policy.json"
        policy.write_text(json.dumps(POLICY), encoding="utf-8")
        for patched in (mock.patch.object(machine_policy, "where", lambda: policy),
                        mock.patch.object(board_settings, "SETTINGS", self.root / "board.json")):
            patched.start()
            self.addCleanup(patched.stop)

    def made_for(self, agent: str) -> None:
        who_builds.hand(self.root, {"init": agent})
        recorded = json.dumps({"integration": agent, "installed_integrations": [agent]})
        (self.root / ".specify/integration.json").write_text(recorded, encoding="utf-8")

    def asked(self) -> str:
        return (self.root / "asked.txt").read_text(encoding="utf-8")

    def roles(self, agent: str) -> dict:
        return json.loads((self.root / ".specify/models.json").read_text(encoding="utf-8"))["roles"][agent]

    def test_a_new_project_s_profiles_have_the_models_the_machine_s_owner_names(self) -> None:
        self.made_for("opencode")
        self.assertEqual(self.roles("opencode")["fast"], FLASH)
        self.assertEqual(self.roles("opencode")["review"], "host", "one the policy does not allow is not given")
        self.assertEqual(self.roles("claude")["fast"], "sonnet", "the factory's own, where the policy names none")
        self.assertIn("has its own: DeepSeek-V4.1-Flash.", who_builds.exceptions({"init": "opencode"}))

    def test_the_tab_shows_what_each_runs_on_and_offers_what_is_allowed(self) -> None:
        self.made_for("opencode")
        found = {key: (now, values) for key, _, now, values in profiles.rows(self.root)}
        self.assertEqual(list(found), ["model", "opencode.strong", "opencode.fast", "opencode.decide",
                                       "opencode.review"])
        self.assertEqual(found["model"][0], STRONG)
        self.assertEqual(found["opencode.fast"], (FLASH, {"host": profiles.SAME, STRONG: "DeepSeek-V4-Pro",
                                                          FLASH: "DeepSeek-V4.1-Flash"}))
        tab = file_tab(self.root, MODELS, True)
        assert tab is not None
        self.assertIn('data-dial="models" data-key="opencode.fast"', tab[2])
        shown = file_tab(self.root, MODELS, False)
        assert shown is not None
        self.assertNotIn("data-dial", shown[2])

    def test_a_profile_with_no_model_is_shown_on_the_default_one(self) -> None:
        self.made_for("codex")
        self.assertIsNone(self.roles("codex")["fast"])
        self.assertEqual({now for key, _, now, _ in profiles.rows(self.root) if key != "model"}, {"host"})

    def test_before_init_there_is_nothing_to_show(self) -> None:
        self.assertEqual(profiles.rows(self.root), [])
        self.assertNotIn("What each profile runs on", (file_tab(self.root, MODELS, True) or ("", "", ""))[2])

    def test_each_is_written_by_the_project_s_own_script(self) -> None:
        self.made_for("opencode")
        (self.root / "scripts/agents").mkdir(parents=True)
        for name in ("models.py", "cruise.py"):
            (self.root / "scripts/agents" / name).write_text(RECORDER, encoding="utf-8")
        set_dial(self.root, "models", "opencode.fast", STRONG)
        self.assertTrue(self.asked().endswith(f"models.py --set opencode.fast={STRONG}"))
        set_dial(self.root, "models", "model", FLASH)
        self.assertTrue(self.asked().endswith(f"cruise.py --set model={FLASH}"))
        for key, value in (("opencode.fast", "gpt"), ("claude.fast", "sonnet"), ("model", "gpt")):
            with self.assertRaises(ValueError):
                set_dial(self.root, "models", key, value)

    def test_the_project_s_script_says_an_unset_profile_runs_and_on_what(self) -> None:
        self.made_for("codex")
        (self.root / "project.json").write_text("{}", encoding="utf-8")
        (self.root / "scripts/agents").mkdir(parents=True)
        for name in ("models.py", "registry.json"):
            (self.root / "scripts/agents" / name).write_bytes((TOOLKIT_ROOT / "scripts/agents" / name).read_bytes())
        done = subprocess.run([sys.executable, str(self.root / "scripts/agents/models.py"), "implement-shipwright"],
                              capture_output=True, encoding="utf-8", check=True,
                              env={**os.environ, "PYTHONUTF8": "1"})  # the arrow it prints
        self.assertIn("fast → host model — `fast` has no model of its own for `codex`, so it runs on the host model",
                      done.stdout)


if __name__ == "__main__":
    unittest.main()
