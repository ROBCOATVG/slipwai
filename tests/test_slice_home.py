"""A slice's card reads the slice's files where its feature keeps them, not where the chart is written.

One chart per project, under the first feature, and a further feature's slices on it: their example maps,
plans and stage records are under their own feature, so a card that looked under the chart's sat on its
first rung — `Examples` — while the slice planned, built and was reviewed.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import slice_rungs
from slipwai.chart_rows import charted, feature_of
from slipwai.slice_rungs import slice_home, stage_now
from slipwai.voyage import folded, screens

FIRST, FURTHER = "001-first", "002-further"


class SliceHomeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp()) / "project"
        (self.root / "specs" / FIRST / "slices" / "S1").mkdir(parents=True)
        (self.root / "specs" / FURTHER).mkdir(parents=True)
        slice_rungs.HOMES.clear()
        self.addCleanup(slice_rungs.HOMES.clear)

    def test_a_slice_under_the_chart_s_feature_is_read_there_as_it_always_was(self) -> None:
        self.assertEqual(slice_home(self.root, FIRST, "S1"), FIRST)

    def test_a_further_feature_s_slice_is_read_under_its_own_feature_in_its_berth(self) -> None:
        berth = self.root.parent / "project-S45" / "specs" / FURTHER / "slices" / "S45"
        berth.mkdir(parents=True)
        (berth / "benchmark.json").write_text(json.dumps({"stages": [{"stage": "implement", "started": "now"}]}),
                                              encoding="utf-8")
        home = slice_home(self.root, FIRST, "S45")
        self.assertEqual(home, FURTHER)
        self.assertEqual(stage_now(self.root, FIRST, "S45"), ("", ""), "which is what the card was reading")
        self.assertNotEqual(stage_now(self.root, home, "S45"), ("", ""), "and the stage it has open is read now")

    def test_a_slice_with_no_files_anywhere_yet_is_asked_about_under_the_chart_s_feature(self) -> None:
        self.assertEqual(slice_home(self.root, FIRST, "S99"), FIRST)


CHART = """v: 1
feature: 001-first
fairways:
  intake:
    context: intake
slices:
  S1:
    fairway: intake
    capability: Open a workspace
    sets: []
  S45:
    fairway: intake
    capability: Email in
    feature: 002-further
  S46:
    fairway: intake
    feature: '002-further'
    observed: true
"""


def answer(*states: tuple[str, str, str]) -> dict:
    """A clearance answer: each slice's state and the feature its row names."""
    return {"v": 1, "states": {one: {"state": state, "why": "", "feature": feature} for one, state, feature in states}}


class ChartRowsTest(unittest.TestCase):
    def test_each_row_is_its_own_feature_s_and_a_row_naming_none_is_the_chart_s(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / "specs" / FIRST).mkdir(parents=True)
        (root / "specs" / FIRST / "chart.yaml").write_text(CHART, encoding="utf-8")
        rows = charted(root)
        self.assertEqual(feature_of(root), {"S1": FIRST, "S45": FURTHER, "S46": FURTHER})
        self.assertEqual((rows["S45"].capability, rows["S45"].fairway), ("Email in", "intake"))
        self.assertTrue(rows["S46"].observed)
        self.assertFalse(rows["S1"].observed)


class SliceFeatureTest(unittest.TestCase):
    """B2 and B3: a slice nobody has claimed keeps its own feature, and every chart is folded."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        for feature in (FIRST, FURTHER):
            (self.root / "specs" / feature).mkdir(parents=True)
            (self.root / "specs" / feature / "chart.yaml").write_text("slices: {}\n", encoding="utf-8")

    @staticmethod
    def asking(asked: dict):
        return lambda root, feature="": (feature, asked.get(feature, {}), "")

    def test_a_slice_nobody_has_claimed_is_drawn_under_its_own_feature(self) -> None:
        asked = {FIRST: answer(("S1", "preparation-ready", FIRST), ("S45", "blocked", FURTHER))}
        with mock.patch("slipwai.voyage.clearance_query", self.asking(asked)):
            rows, fault = folded(self.root)
        self.assertEqual(fault, "")
        self.assertEqual({row["slice"]: row["feature"] for row in rows}, {"S1": FIRST, "S45": FURTHER})

    def test_every_chart_is_folded_not_only_the_first(self) -> None:
        asked = {FIRST: answer(("S1", "done", FIRST)), FURTHER: answer(("T1", "preparation-ready", ""))}
        with mock.patch("slipwai.voyage.clearance_query", self.asking(asked)):
            rows, _ = folded(self.root)
        self.assertEqual({row["slice"]: row["feature"] for row in rows}, {"S1": FIRST, "T1": FURTHER})

    def test_a_screenshot_takes_its_state_from_the_slice_s_own_feature(self) -> None:
        shot = self.root / "specs" / FURTHER / "slices" / "S45" / "design" / "inbox.png"
        shot.parent.mkdir(parents=True)
        shot.write_bytes(b"png")
        rows = [{"slice": "S45", "feature": FURTHER, "state": "done", "title": "Email in"}]
        self.assertEqual([(one["feature"], one["state"]) for one in screens(self.root, rows)], [(FURTHER, "done")])


if __name__ == "__main__":
    unittest.main()
