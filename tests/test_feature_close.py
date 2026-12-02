"""Close feature: an outcome per debt from a default per kind, a pre-filled write-off for a capability built
before gating, and a confirm that *Fix before closing* holds back, leaving the feature Built.
"""
from __future__ import annotations

import unittest

import checkout_packages  # noqa: F401

from slipwai.feature_close import actions_html, dialog_html
from slipwai.feature_closed import (
    ACCEPTED,
    CARRIED,
    FIX,
    LEFT,
    PREDATES,
    READ,
    REVIEW,
    WRITTEN_OFF,
    choices,
    default,
)
from slipwai.feature_fold import Feature, Owed

GATES_OLD = Owed("gates", "capability:Workspace", "Workspace: whole, and its gates have not cleared", predates=True)
GATES_NEW = Owed("gates", "capability:Email in", "Email in: whole, and its gates have not cleared")
DEMO = Owed("demo", "capability:Email in", "Email in: whole and gated, not accepted")
BLOCKER = Owed("blocker", "capability:Email in#Stand-in: Mail", "Email in: Stand-in: Mail")
CAREEN = Owed("careen", "careen:intake:a", "S42 · Retry is unbounded")
HELD = Owed("held", "park:intake:1", "S42: which mailer?")
DECISIONS = Owed("decisions", "decisions:medium-low", "3 decisions", count=3, keys=("deck:a:1",))
NOTHING: dict = {"decisions": [], "notes": []}


class DefaultsTest(unittest.TestCase):
    def test_each_kind_opens_on_the_decided_default_with_the_other_choices_beside_it(self) -> None:
        self.assertEqual(choices(GATES_OLD), (WRITTEN_OFF, CARRIED, FIX))
        self.assertEqual(choices(GATES_NEW), (CARRIED, WRITTEN_OFF, FIX))
        self.assertEqual(choices(DEMO), (ACCEPTED, CARRIED, FIX))
        self.assertEqual(choices(BLOCKER), (CARRIED, WRITTEN_OFF, FIX))
        self.assertEqual(choices(CAREEN), (CARRIED, WRITTEN_OFF, FIX))
        self.assertEqual(choices(HELD), (FIX,), "a park or question holds work and can only be fixed")
        self.assertEqual(choices(DECISIONS), (LEFT, READ, REVIEW))

    def test_a_capability_built_before_gating_is_written_off_as_predates_gates(self) -> None:
        self.assertEqual(default(GATES_OLD), (WRITTEN_OFF, PREDATES))
        self.assertEqual(default(GATES_NEW), (CARRIED, ""))

    def test_what_was_written_off_at_the_last_close_is_offered_written_off_again(self) -> None:
        before = {"outcomes": [{"key": CAREEN.key, "outcome": WRITTEN_OFF, "reason": "superseded"}]}
        self.assertEqual(default(CAREEN, before), (WRITTEN_OFF, "superseded"))


class DialogTest(unittest.TestCase):
    def test_the_owed_list_is_grouped_by_kind_each_with_its_default_selected(self) -> None:
        feature = Feature("001-pir", "F001", "built", ("S1",), 1, (GATES_OLD, CAREEN, DECISIONS))
        html = dialog_html(feature, {"decisions": ["deck:a:9"], "notes": [("intake", "t")]})
        self.assertIn("Capabilities owed their gates · 1", html)
        self.assertIn("Careen rows · 1", html)
        self.assertIn('<option value="written-off" selected>Write off</option>', html)
        self.assertIn(f'value="{PREDATES}"', html, "the reason is filled in")
        self.assertIn('<option value="left" selected>Leave them on the feature&#x27;s page</option>', html)
        self.assertIn("a read receipt for 1 decision taken with high confidence and 1 note", html)

    def test_only_a_built_feature_has_a_dialog(self) -> None:
        self.assertEqual(dialog_html(Feature("x", "", "building", ("S1",)), NOTHING), "")
        self.assertEqual(dialog_html(Feature("x", "", "finished", ("S1",), 1), NOTHING), "")

    def test_a_held_item_s_only_choice_is_fix_so_the_confirm_starts_held(self) -> None:
        html = dialog_html(Feature("x", "", "built", ("S1",), 1, (HELD,)), NOTHING)
        self.assertIn('<option value="fix" selected>Fix before closing</option>', html)
        self.assertIn('class="holds" role="status"', html)


class ActionsTest(unittest.TestCase):
    def test_built_offers_close_finished_with_nothing_owed_offers_clear_and_a_closed_one_reopen(self) -> None:
        self.assertIn("data-close-open", actions_html(Feature("x", "", "built", ("S1",), 1, (CAREEN,))))
        self.assertIn('data-feature-clear="x"', actions_html(Feature("x", "", "finished", ("S1",), 1)))
        closed = Feature("x", "", "finished", ("S1",), 1, (CAREEN,), {"closed": "t", "slices": ["S1"]})
        self.assertIn('data-feature-reopen="x"', actions_html(closed))
        self.assertNotIn("data-feature-clear", actions_html(closed))
        self.assertEqual(actions_html(Feature("x", "", "building", ("S1",))), "")


if __name__ == "__main__":
    unittest.main()
