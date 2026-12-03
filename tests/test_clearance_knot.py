"""Two slices that wait on each other: a view goes first on its story, anything else is said as a knot.

manda's S146 (a view that creates a screen) steered by the one mark S135 sets, and S135 depended on S146
because it extends that screen. Clearance blocked both, each captain said *nothing to start*, and the model
check had accepted the split.
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from typing import Any

import checkout_packages  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]


def loaded(path: str, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    assert spec is not None and spec.loader is not None
    module: Any = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def chart(pattern: str) -> dict:
    return {"feature": "f", "slices": {
        "S135": {"fairway": "m", "pattern": "state-change", "sets": ["Recorded"], "steers_by": []},
        "S146": {"fairway": "m", "pattern": pattern, "sets": [], "steers_by": ["Recorded"]}}}


class KnotTest(unittest.TestCase):
    def setUp(self) -> None:
        self.module = loaded("assets/toolkit/scripts/agents/clearance.py", "clearance_knot")
        self.module.slice_graph = lambda charted: ({"S135": ["S146"], "S146": []}, {})
        self.module.given_by = lambda charted, slice_id: set()
        self.module.migration_hold = lambda charted, slice_id: None

    def test_a_view_whose_only_setter_waits_on_it_is_cleared_and_told_its_story_gives_the_mark(self) -> None:
        self.assertIs(self.module.cleared(chart("state-view"), set(), "S146"), True)
        self.assertIn("its story has to give it", self.module.fold_note(chart("state-view"), set(), "S146"))

    def test_a_view_whose_setter_does_not_wait_on_it_still_waits(self) -> None:
        self.module.slice_graph = lambda charted: ({"S135": [], "S146": []}, {})
        self.assertIn("none is set yet", self.module.cleared(chart("state-view"), set(), "S146"))

    def test_a_slice_that_reads_whole_is_said_as_a_knot_naming_both(self) -> None:
        said = self.module.cleared(chart("state-change"), set(), "S146")
        self.assertIn(self.module.KNOT, said)
        self.assertIn("S135 waits on S146", said)

    def test_a_setter_two_removes_behind_counts(self) -> None:
        self.module.slice_graph = lambda charted: ({"S135": ["S140"], "S140": ["S146"], "S146": []}, {})
        self.assertIs(self.module.cleared(chart("state-view"), set(), "S146"), True)


class ModelCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.check = loaded("assets/toolkit/scripts/event-model/check.py", "model_check_knot")

    def slices(self, pattern: str) -> dict[str, dict]:
        return {"S135": {"id": "S135", "pattern": "state-change", "depends_on": ["S146"]},
                "S146": {"id": "S146", "pattern": pattern, "reads": ["Recorded"]}}

    def test_the_model_check_refuses_a_knot_no_story_can_untie(self) -> None:
        found = self.check.knot_findings(self.slices("state-change"), {"Recorded": "S135"})
        self.assertEqual(len(found), 1)
        self.assertIn("neither can ever start", found[0])

    def test_the_model_check_lets_a_view_go_first(self) -> None:
        self.assertEqual(self.check.knot_findings(self.slices("state-view"), {"Recorded": "S135"}), [])


if __name__ == "__main__":
    unittest.main()
