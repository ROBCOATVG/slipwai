"""A launch needs the split's own document, the chart lands under the feature in hand, and two pages never
answer to one surface name.

One launch charted a first feature, skipped `story-split.md` because the model already held the order, and
cast off: the chart holding the slices was the whole of "split". Its chart had gone to `specs/model/`, since a
first feature has no `slices/` folder to be found by, and its four mock-ups — each titled for the product —
were one surface in `mock-states.md`, the last page's states standing for all four.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Any

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT
from slipwai.drawn import drawn_states, record_verdict
from slipwai.feature_stages import charted_unsplit, split_for, split_written

SCRIPTS = TOOLKIT_ROOT / "scripts"
CHART = "v: 1\nfeature: 001-vote\nfairways: {}\nmarks: {}\nslices:\n  S1:\n    fairway: voting\n"


def loaded(path: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Project(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        self.feature = self.root / "specs/001-vote"
        (self.feature / "mockups").mkdir(parents=True)
        (self.feature / "spec.md").write_text("# Vote\n", encoding="utf-8")


class SplitDocumentTest(Project):
    def test_a_chart_holding_the_slices_is_not_a_split_until_the_document_is_written(self) -> None:
        (self.feature / "chart.yaml").write_text(CHART, encoding="utf-8")
        self.assertTrue(split_for(self.root, "001-vote"))
        self.assertFalse(split_written(self.root, "001-vote"), "charted from the model, and no story-split.md")
        (self.feature / "story-split.md").write_text("# Split\n", encoding="utf-8")
        self.assertTrue(split_written(self.root, "001-vote"))

    def test_a_chart_with_no_split_document_is_a_launch_to_finish_and_nothing_to_cast_off(self) -> None:
        self.assertEqual(charted_unsplit(self.root), "", "nothing charted yet")
        (self.feature / "chart.yaml").write_text(CHART, encoding="utf-8")
        self.assertEqual(charted_unsplit(self.root), "001-vote", "the board offered Cast off the fleet here")
        (self.feature / "story-split.md").write_text("# Split\n", encoding="utf-8")
        self.assertEqual(charted_unsplit(self.root), "")

    def test_a_feature_with_no_slices_charted_is_not_split_by_a_document_alone(self) -> None:
        (self.feature / "story-split.md").write_text("# Split\n", encoding="utf-8")
        self.assertFalse(split_written(self.root, "001-vote"))


class ChartHomeTest(Project):
    def chart(self) -> Any:
        module = loaded(SCRIPTS / "event-model/chart.py", "chart_home_under_test")
        module.ROOT, module.SPECS = self.root, self.root / "specs"
        return module

    def test_a_first_feature_with_no_slice_record_is_charted_under_itself(self) -> None:
        self.assertEqual(self.chart().feature_name(), "001-vote", "it went to specs/model/chart.yaml")

    def test_the_feature_in_hand_is_named_where_two_are_specified(self) -> None:
        other = self.root / "specs/000-earlier"
        other.mkdir()
        (other / "spec.md").write_text("# Earlier\n", encoding="utf-8")
        self.assertEqual(self.chart().feature_name(), "model", "nothing says which of two")
        (self.root / ".specify").mkdir()
        (self.root / ".specify/feature.json").write_text(json.dumps({"feature_directory": "specs/001-vote"}))
        self.assertEqual(self.chart().feature_name(), "001-vote")

    def test_a_chart_already_written_stays_where_it_is(self) -> None:
        (self.feature / "chart.yaml").write_text(CHART, encoding="utf-8")
        earlier = self.root / "specs/000-earlier"
        (earlier / "slices").mkdir(parents=True)
        (earlier / "spec.md").write_text("# Earlier\n", encoding="utf-8")
        self.assertEqual(self.chart().feature_name(), "001-vote", "an earlier-sorting slices/ folder moved it")

    def test_slice_records_and_no_chart_keep_the_old_answer(self) -> None:
        (self.feature / "slices").mkdir()
        self.assertEqual(self.chart().feature_name(), "001-vote")


class OneNameOneSurfaceTest(Project):
    def page(self, name: str, title: str, state: str) -> None:
        (self.feature / "mockups" / name).write_text(
            f'<title>{title}</title><article class="state"><h2>{state}</h2></article>', encoding="utf-8")

    def test_pages_titled_for_the_product_are_called_by_what_comes_before_the_dash(self) -> None:
        self.page("rate.html", "Rate — Knit Picks", "Populated")
        self.page("board.html", "Leaderboard — Knit Picks", "Empty")
        self.assertEqual(drawn_states(self.root, "001-vote"), [("Leaderboard", ["Empty"]), ("Rate", ["Populated"])])
        record_verdict(self.root, "001-vote", "approved")
        said = (self.feature / "mockups/mock-states.md").read_text(encoding="utf-8")
        self.assertIn("## Surface: Rate\n- Populated — approved", said)
        self.assertNotIn("## Surface: Knit Picks", said)

    def test_pages_with_one_whole_title_are_called_by_their_file(self) -> None:
        self.page("rate.html", "Knit Picks", "Populated")
        self.page("board.html", "Knit Picks", "Empty")
        self.assertEqual([name for name, _ in drawn_states(self.root, "001-vote")], ["board", "rate"])

    def test_the_gate_refuses_two_blocks_under_one_name(self) -> None:
        gate = loaded(SCRIPTS / "check-surfaces.py", "check_surfaces_under_test")
        text = "## Surface: Knit Picks\n- Populated — approved\n\n## Surface: Knit Picks\n- Empty — approved\n"
        found = gate.doubled(text, "specs/001-vote/mockups/mock-states.md")
        self.assertEqual(len(found), 1)
        self.assertIn("`## Surface: Knit Picks` heads 2 blocks", found[0])
        self.assertEqual(gate.doubled("## Surface: Rate\n- Populated — approved\n", "x"), [])


if __name__ == "__main__":
    unittest.main()
