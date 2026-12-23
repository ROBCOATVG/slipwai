"""A view drawn again where the story needs it: a state-change slice may open with the read model its screen
shows, as it stands at that point, naming in `shows` what changed it since it was last shown.

The timeline is read as a story, so a person sees the orders list, cancels one, and sees the list again.
`check.py` accepts the shape and holds `shows` to events raised earlier; `validate.ts`, the render pipeline's
half, holds the rest (that a state-view slice defines the view, and that it shows only what that slice reads),
and its wording is read here so the two halves stay said the same way.
"""
from __future__ import annotations

import unittest

from test_rung_gate import GATE, findings, slice_of, view_on


def shown(**over: object) -> dict:
    """A second state-change slice on orders, opening with the orders view as it stands after the first."""
    item = slice_of("orders", id="S-cancel", frames=[
        {"type": "rmo", "name": "OrdersView", "data": "one order, placed"},
        {"type": "ui", "name": "OrdersScreen"},
        {"type": "cmd", "name": "CancelOrder"},
        {"type": "evt", "name": "OrderCancelled"},
    ], shows=["OrdersPlaced"])
    item.update(over)
    return item


class ShownViewTest(unittest.TestCase):
    def test_a_screen_opens_with_the_view_it_shows_as_it_stands_then(self) -> None:
        said = findings(slice_of("orders"), shown(), view_on("orders", ["OrdersPlaced", "OrderCancelled"]))
        self.assertEqual([one for one in said if "S-cancel" in one], [])

    def test_a_shown_view_holds_only_what_has_happened_by_then(self) -> None:
        said = findings(slice_of("orders"), shown(shows=["OrderCancelled"]),
                        view_on("orders", ["OrdersPlaced", "OrderCancelled"]))
        self.assertTrue(any("S-cancel: shows 'OrderCancelled'" in one for one in said), said)

    def test_a_processor_still_cannot_open_a_state_change_after_a_view(self) -> None:
        item = shown(frames=[{"type": "rmo", "name": "OrdersView"}, {"type": "pcr", "name": "Decide"},
                             {"type": "cmd", "name": "CancelOrder"}, {"type": "evt", "name": "OrderCancelled"}])
        said = findings(slice_of("orders"), item, view_on("orders", ["OrdersPlaced"]))
        self.assertTrue(any("S-cancel: frames do not match" in one for one in said), said)

    def test_a_planned_command_on_a_log_names_what_it_folds(self) -> None:
        unsaid = slice_of("orders")
        del unsaid["folds"]
        self.assertTrue(any("S-orders: a planned slice that issues a command names in `folds`" in one
                            for one in findings(unsaid)))
        self.assertEqual([one for one in findings(slice_of("orders", folds=[])) if "`folds`" in one], [],
                         "`folds: []` is an answer")
        row = slice_of("billing")
        del row["folds"]
        self.assertEqual([one for one in findings(row) if "`folds`" in one], [],
                         "a service that keeps current state reads its row, and owes no `folds`")

    def test_the_render_pipeline_holds_the_view_to_its_definition(self) -> None:
        source = (GATE / "validate.ts").read_text(encoding="utf-8")
        for rule in ("shown-view-is-defined", "shown-view-shows", "shows-earlier-slice",
                     "shows-what-the-view-reads", "shows-needs-a-shown-view", "folds-before-planning"):
            self.assertIn(f"rule: '{rule}'", source)
        self.assertIn("quantifier: 'optional', describe: 'optionally the read model the UI shows", source)


if __name__ == "__main__":
    unittest.main()
