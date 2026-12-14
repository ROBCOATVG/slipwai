"""More work for a feature already specified, driven from the board by Model and Continue the build.

A feature that is modelled and split already answered yes to "is it modelled" and "is it split" for any work
added to it later, so the board's buttons did nothing useful for an extension. Such work is an idea under
`docs/intake/<slug>/` with an `extends` file; its slices are added to the feature, each naming the idea with
`intake: <slug>`, and the stages above the chart ask whether a slice names the idea. The toolkit's `model.py`
and `launch.py` ask the same shared module (`feature_stages`), so the board and the scripts it runs agree.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai.feature_stages import (
    extension_in_hand,
    extension_modelled,
    extension_split,
    work_in_hand,
)
from slipwai.passage import modelled_in_hand

ROOT = Path(__file__).resolve().parent.parent
FIRST, SLUG = "003-usable", "send-invites"
MODEL = f"version: 1\nslices:\n  - id: S112\n    name: one\n    feature: {FIRST}\n"
CHART = f"v: 1\nfeature: {FIRST}\nslices:\n  S112:\n    fairway: a\n"


def toolkit(name: str, root: Path) -> Any:
    """A project script loaded from the toolkit, pointed at this project."""
    sys.path.insert(0, str(ROOT / "assets/toolkit/scripts/agents"))
    try:
        found = importlib.util.spec_from_file_location(f"extension_{name}", ROOT / "assets/toolkit/scripts/agents" /
                                                       f"{name}.py")
        assert found is not None and found.loader is not None
        module = importlib.util.module_from_spec(found)
        found.loader.exec_module(module)
    finally:
        sys.path.remove(str(ROOT / "assets/toolkit/scripts/agents"))
    setattr(module, "ROOT", root)  # noqa: B010 — a module loaded from a file, whose names mypy cannot see
    if hasattr(module, "MODEL"):
        setattr(module, "MODEL", root / "docs/event-model/model.yaml")  # noqa: B010
    return module


class ExtensionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "specs" / FIRST).mkdir(parents=True)
        (self.root / "specs" / FIRST / "spec.md").write_text("# Usable\n", encoding="utf-8")
        (self.root / "specs" / FIRST / "chart.yaml").write_text(CHART, encoding="utf-8")
        (self.root / "docs/event-model").mkdir(parents=True)
        self.model = self.root / "docs/event-model/model.yaml"
        self.model.write_text(MODEL, encoding="utf-8")
        self.idea = self.root / "docs/intake" / SLUG
        self.idea.mkdir(parents=True)
        (self.idea / "brief.md").write_text("# Send invites\n", encoding="utf-8")

    def extend(self) -> None:
        (self.idea / "extends").write_text(f"{FIRST}\n", encoding="utf-8")

    def test_nothing_is_in_hand_until_an_idea_says_it_extends_a_feature(self) -> None:
        self.assertEqual(extension_in_hand(self.root), ("", ""))
        (self.idea / "routed").write_text(f"part of specs/{FIRST}\n", encoding="utf-8")
        self.assertEqual(extension_in_hand(self.root), ("", ""), "hand-routed work was charted by hand already")
        self.extend()
        self.assertEqual(extension_in_hand(self.root), (FIRST, SLUG))
        self.assertEqual(work_in_hand(self.root), (FIRST, SLUG))

    def test_it_is_modelled_once_a_slice_names_it_and_split_once_the_chart_holds_those_slices(self) -> None:
        self.extend()
        self.assertFalse(extension_modelled(self.root, SLUG))
        self.assertFalse(modelled_in_hand(self.root), "the feature's own slices are not this work's")
        self.model.write_text(MODEL + f"  - id: S117\n    name: invite\n    feature: {FIRST}\n    intake: {SLUG}\n",
                              encoding="utf-8")
        self.assertTrue(extension_modelled(self.root, SLUG))
        self.assertTrue(modelled_in_hand(self.root))
        self.assertFalse(extension_split(self.root, SLUG))
        (self.root / "specs" / FIRST / "chart.yaml").write_text(
            CHART + f"  S117:\n    fairway: a\n    feature: {FIRST}\n    intake: {SLUG}\n", encoding="utf-8")
        self.assertTrue(extension_split(self.root, SLUG))
        self.assertEqual(extension_in_hand(self.root), ("", ""), "charted: nothing more to drive")
        from slipwai.intake_card import next_features
        from slipwai.project.intake import ideas
        self.assertNotIn(SLUG, next_features(self.root, ideas(self.root)), "and it leaves the Ingest tab's list")

    def test_a_new_feature_not_yet_split_comes_before_more_work(self) -> None:
        self.extend()
        (self.root / "specs/004-new").mkdir()
        (self.root / "specs/004-new/spec.md").write_text("# New\n", encoding="utf-8")
        self.assertEqual(work_in_hand(self.root), ("004-new", ""))

    def test_the_model_script_asks_for_the_work_s_slices_and_stops_once_one_names_it(self) -> None:
        self.extend()
        model = toolkit("model", self.root)
        self.assertEqual((model.feature(), model.extension()), (FIRST, SLUG))
        self.assertFalse(model.modelled())
        asked = model.prompt()
        self.assertIn(f"docs/intake/{SLUG}/ is more work for specs/{FIRST}", asked)
        self.assertIn(f"`feature: {FIRST}`, `intake: {SLUG}`", asked)
        self.assertIn("never rewrite it", asked)
        self.model.write_text(MODEL + f"  - id: S117\n    name: x\n    intake: {SLUG}\n", encoding="utf-8")
        self.assertTrue(model.modelled())

    def test_the_launch_script_charts_the_work_until_the_chart_holds_its_slices(self) -> None:
        self.extend()
        self.model.write_text(MODEL + f"  - id: S117\n    name: x\n    intake: {SLUG}\n", encoding="utf-8")
        launch = toolkit("launch", self.root)
        self.assertEqual((launch.feature(), launch.extension()), (FIRST, SLUG))
        self.assertFalse(launch.split(), "the feature is charted; this work is not")
        (self.root / "specs" / FIRST / "chart.yaml").write_text(CHART + f"  S117:\n    intake: {SLUG}\n",
                                                                encoding="utf-8")
        self.assertTrue(launch.split())

    def test_a_launch_is_judged_by_the_idea_it_charted_and_not_the_next_one_waiting(self) -> None:
        """Three ideas waited. The first was charted, the stages were then about the second, and the launch
        said its session had split nothing."""
        self.extend()
        later = self.root / "docs/intake/zz-later"
        later.mkdir()
        (later / "extends").write_text(f"{FIRST}\n", encoding="utf-8")
        self.model.write_text(MODEL + f"  - id: S117\n    name: x\n    intake: {SLUG}\n", encoding="utf-8")
        launch = toolkit("launch", self.root)
        chart = self.root / "specs" / FIRST / "chart.yaml"

        def session(*_: object) -> int:
            chart.write_text(CHART + f"  S117:\n    intake: {SLUG}\n", encoding="utf-8")
            return 0

        with mock.patch.object(launch.harness, "choose", return_value=({}, "a stand-in")), \
                mock.patch.object(launch.harness, "template", return_value=("true {prompt}", "")), \
                mock.patch.object(launch.harness, "prompt_for", return_value="/launch"), \
                mock.patch.object(launch.harness, "child_environment", return_value={}), \
                mock.patch.object(launch.harness, "run_session", side_effect=session), \
                mock.patch.object(launch.landing, "step_aside", return_value=("", "")):
            self.assertEqual(launch.chart_and_split(), 0)
        self.assertEqual(launch.extension(), "zz-later", "the stages are about the next idea now")

    def test_the_chart_carries_the_idea_a_slice_was_added_for(self) -> None:
        found = importlib.util.spec_from_file_location("extension_chart", ROOT / "assets/toolkit/scripts/event-model"
                                                       / "chart.py")
        assert found is not None and found.loader is not None
        chart = importlib.util.module_from_spec(found)
        found.loader.exec_module(chart)
        model = {"slices": [{"id": "S1", "context": "a", "frames": []},
                            {"id": "S2", "context": "a", "feature": FIRST, "intake": SLUG, "frames": []}]}
        rendered = chart.render(model, {"api": {"path": "services/api", "contexts": ["a"]}})["slices"]
        self.assertNotIn("intake", rendered["S1"])
        self.assertEqual(rendered["S2"]["intake"], SLUG)


if __name__ == "__main__":
    unittest.main()
