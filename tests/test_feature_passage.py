"""Each feature has its own steps on the board, and an idea being assessed is a feature a person can follow.

One project's owner chose each feature from the rail in turn and the strip above said the same thing: the
project's. An idea handed in that morning could not be chosen at all.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai import feature_owed, feature_passage
from slipwai.feature_fold import Feature, Owed
from slipwai.feature_rail import entry_html
from slipwai.your_turn import STEPS

ROWS = [{"slice": "Q1", "state": "done"}, {"slice": "Q2", "state": "working"}, {"slice": "Q3", "state": "working"}]


def states(found: list) -> dict[str, str]:
    return {one.key: one.state for one in found}


class StripTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "specs/quest").mkdir(parents=True)
        (self.root / "specs/quest/spec.md").write_text("# Quest\n", encoding="utf-8")

    def test_a_feature_being_built_says_where_its_own_slices_are(self) -> None:
        feature = Feature("quest", "F001", "building", ("Q1", "Q2", "Q3"), done=1)
        found = feature_passage.stages_of(self.root, feature, ROWS, {"Q3"})
        self.assertEqual(states(found)["slices"], "waiting")
        slices = next(one for one in found if one.key == "slices")
        self.assertEqual(slices.detail, "1 of 3 done · 1 building · 1 waiting on you")
        self.assertEqual(states(found)["specification"], "done")

    def test_a_built_feature_that_owes_something_is_at_its_owed_step_not_at_the_demos(self) -> None:
        owed = (Owed("careen", "k1", "a finding set aside"),)
        found = feature_passage.stages_of(self.root, Feature("quest", "F001", "built", ("Q1",), 1, owed), ROWS, set())
        self.assertEqual((found[-1].key, found[-1].state), ("owed", "attention"))
        self.assertIn("1 owed", found[-1].detail)
        self.assertIn("owed", STEPS, "the box under the strip has words for it")
        done = feature_passage.stages_of(self.root, Feature("quest", "F001", "finished", ("Q1",), 1), ROWS, set())
        self.assertEqual((done[-1].key, done[-1].state), ("accepted", "done"))

    def test_an_idea_has_steps_from_the_moment_it_is_handed_in(self) -> None:
        idea = Feature("a-demo-mode", "", "assessing", detail="Assessment has not decided.", idea="a-demo-mode")
        found = feature_passage.stages_of(self.root, idea, [], set())
        self.assertEqual([(one.key, one.state) for one in found[:3]],
                         [("handed", "done"), ("assessed", "waiting"), ("specification", "todo")])
        self.assertIn("no session is assessing it", found[1].detail)  # not working: nothing is, until a press
        self.assertIn("Continue the next feature", found[1].next)
        running = feature_passage.stages_of(self.root, idea, [], set(),
                                            {"step": "assess", "done": False, "about": "a-demo-mode"})
        self.assertIn("a session is assessing it now", running[1].detail)
        self.assertEqual(running[1].state, "working")
        waits = Feature("a-demo-mode", "", "captured", detail="waiting for a yes that this is a new feature",
                        idea="a-demo-mode")
        self.assertEqual(states(feature_passage.stages_of(self.root, waits, [], set()))["assessed"], "waiting")

    def test_an_idea_whose_branch_the_gate_refused_says_it_is_being_mended_or_that_it_could_not_be(self) -> None:
        idea = Feature("a-demo-mode", "", "assessing", idea="a-demo-mode")
        mending = feature_passage.stages_of(self.root, idea, [], set(), None,
                                            {"assess/a-demo-mode": {"at": "handed", "tries": 1}})
        self.assertIn("being mended", mending[1].detail)
        left = feature_passage.stages_of(self.root, idea, [], set(), None,
                                         {"assess/a-demo-mode": {"at": "left", "tries": 2}})
        self.assertEqual(left[1].state, "attention")

    def test_the_project_s_buttons_are_only_in_the_window_of_the_feature_they_act_on(self) -> None:
        flags = {"launchable": True, "castable": True, "drawable": True, "modelable": True, "draftable": True,
                 "stoppable": True, "held": "why"}
        other = feature_passage.flags_for(self.root, Feature("an-idea", "", "assessing", idea="an-idea"), flags)
        self.assertEqual([other[name] for name in feature_passage.BUTTONS], [False] * 5)
        self.assertTrue(other["stoppable"], "stopping the fleet is not about one feature")

    def test_an_idea_is_chosen_from_the_rail_like_any_feature(self) -> None:
        drawn = entry_html(Feature("a-demo-mode", "", "assessing", idea="a-demo-mode"), "", 0)
        self.assertIn('href="/voyage?feature=a-demo-mode"', drawn)


class OwedTest(unittest.TestCase):
    def test_what_a_feature_owes_is_read_by_kind_and_can_be_talked_about(self) -> None:
        """The owner: 130 owed, and nowhere to look at them but the dialog that closes the feature."""
        owed = (Owed("careen", "k1", "The trail's alt text is missing"), Owed("careen", "k2", "A magic number"),
                Owed("blocker", "b1", "Treasure chest opens on a placeholder"))
        drawn = feature_owed.card(Feature("quest", "F001", "built", ("Q1",), 1, owed))
        self.assertIn("What quest still owes · 3", drawn)
        self.assertIn("Set aside to fix later <span>· 2</span>", drawn)
        self.assertIn("Built on a stand-in, or not reachable yet <span>· 1</span>", drawn)
        self.assertLess(drawn.index("Built on a stand-in"), drawn.index("Set aside to fix later"),
                        "what a person using it would notice comes first")
        self.assertEqual(drawn.count("Talk about this<"), 3)
        self.assertEqual(drawn.count("Talk about these<"), 2)
        self.assertIn("&quot;fairway&quot;: &quot;&quot;", drawn, "a talk about what is owed sends no answer")
        self.assertEqual(feature_owed.card(Feature("quest", "F001", "finished", ("Q1",), 1)), "")


if __name__ == "__main__":
    unittest.main()
