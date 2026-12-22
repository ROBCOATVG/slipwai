"""The chart's own question, on the Voyage's steps: it asks a person to confirm how the work splits, and holds
nothing up while it does (`commands/chart.md`, `block_actions`).

What is proved: a project modelled and not yet charted, with that question unanswered, is on Chart & split with
Continue the build as its step, the chart says the split is the person's to confirm, and Slices is untouched;
a question a slice asks still stops the fleet.
"""
from __future__ import annotations

import json
import unittest

import checkout_packages  # noqa: F401
from test_passage import CONSTITUTION, INIT, states, tree

from slipwai.passage import current, stages


class ChartQuestionTest(unittest.TestCase):
    def test_the_charts_own_question_holds_nothing_and_is_said_on_the_chart(self) -> None:
        """colleague-feed: modelled, not yet charted, and the model's context question (slice `chart`) turned
        Slices red and said "Answer what the fleet is waiting on" where Continue the build was the next step."""
        root = tree(**{"project.json": json.dumps({"profile": "event-modelling"}), **INIT,
                       CONSTITUTION.replace("/", "__"): "# Constitution\n",
                       "specs__001-demo__spec.md": "# Demo\n",
                       "specs__001-demo__mockups__mock-states.md": "## Surface: Feed\n- loaded \u2014 approved\n",
                       "docs__event-model__model.yaml": "version: 1\nslices:\n  - id: Post\n"})
        asked = {"inbox": [{"kind": "question", "fairway": "access", "slice": "chart", "id": "D1",
                            "what": "Two contexts taken"}]}
        found = stages(root, fleet=asked)
        chart = next(one for one in found if one.key == "chart")
        self.assertEqual(states(root, fleet=asked)["slices"], "todo", "nothing is split, so nothing waits")
        self.assertEqual(chart.state, "todo")
        self.assertIn("yours to confirm, and nothing waits on it", chart.detail)
        self.assertEqual([states(root)[k] for k in ("storyboard", "model")], ["done", "done"])
        self.assertEqual(current(found).key, "chart",  # type: ignore[union-attr]
                         "Continue the build is the step, not the question")
        other = {"inbox": [{"kind": "question", "fairway": "access", "slice": "S1", "what": "D2"}]}
        self.assertEqual(states(root, slices={"todo": 2}, fleet=other)["slices"], "waiting",
                         "a slice's own question still stops the fleet")


if __name__ == "__main__":
    unittest.main()
