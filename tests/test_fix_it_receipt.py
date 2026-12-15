"""A person's Fix it for a red trunk is taken by the harbourmaster once, as a line the mender's attempts count from."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import checkout_packages  # noqa: F401

from slipwai import agent_routes, logs, trunk_story
from slipwai.assets import TOOLKIT_ROOT
from slipwai.trunk_card import unlanded_band

AGENTS = TOOLKIT_ROOT / "scripts/agents"


def harbourmaster(root: Path) -> Any:
    sys.path.insert(0, str(AGENTS))
    try:
        spec = importlib.util.spec_from_file_location("harbourmaster_fix_it", AGENTS / "harbourmaster.py")
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(AGENTS))
    setattr(module, "ROOT", root)  # noqa: B010 — the module reads the project it was started in
    return module


class ReceiptTest(unittest.TestCase):
    def test_what_the_board_placed_becomes_one_line_naming_trunk_with_what_was_said(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / ".gitignore").write_text(".slipwai/run/\n", encoding="utf-8")
        trunk_story.fix_asked(root, "the build server runs in UTC")
        self.assertTrue(trunk_story.fix_queued(root))
        harbour = harbourmaster(root)
        found = harbour.fixes_asked()
        self.assertEqual([(e.kind, e.fields["parked"], e.fields["fairway"], e.fields["note"]) for e in found],
                         [("mend-again", "trunk", "", "the build server runs in UTC")])
        self.assertEqual(logs.fold([found[0].line()], harbour=True)[0].kind, "mend-again", "a line the log reads")
        self.assertEqual(harbour.fixes_asked(), [], "taken once")
        self.assertFalse(trunk_story.fix_queued(root))

    def test_a_press_with_nothing_said_is_still_a_fix_it(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / ".gitignore").write_text(".slipwai/run/\n", encoding="utf-8")
        trunk_story.fix_asked(root)
        self.assertEqual(harbourmaster(root).fixes_asked()[0].fields["note"], "Fix it.")


class LandAgainTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        path = logs.harbour_path(self.root, "m1")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(logs.entry("land-refused", harbour=True, branch="launch/redraw-hero",
                                   why="check-surfaces: two slices state one surface").line(), encoding="utf-8")

    def test_a_refused_branch_is_queued_for_the_gate_again_as_landing_would_queue_it(self) -> None:
        said = agent_routes.land_again(self.root, "launch/redraw-hero")
        self.assertIn("runs the full gate", said)
        held = json.loads((logs.run_dir(self.root) / "landing/launch__redraw-hero.json").read_text(encoding="utf-8"))
        self.assertEqual(held["branch"], "launch/redraw-hero")

    def test_nothing_but_a_branch_the_harbour_refused_can_be_queued_from_the_board(self) -> None:
        for branch in ("main", "launch/never-refused", "slice/QST40", "launch/../../x", ""):
            with self.assertRaises(ValueError, msg=branch):
                agent_routes.land_again(self.root, branch)
        self.assertFalse((logs.run_dir(self.root) / "landing").exists())

    def test_the_band_offers_the_button_and_no_command(self) -> None:
        drawn = unlanded_band({"unlanded": [{"branch": "launch/redraw-hero", "why": "check-surfaces failed. More."}]})
        self.assertIn("Land it again", drawn)
        self.assertIn("/merge/land", drawn)
        self.assertNotIn("landing.py", drawn)
        self.assertEqual(unlanded_band({"unlanded": []}), "")


if __name__ == "__main__":
    unittest.main()
