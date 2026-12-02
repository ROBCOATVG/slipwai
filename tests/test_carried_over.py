"""The Carried over list: every carried debt in every close record whose own source still says it is open.

An item leaves when its source closes or a person writes it off with a reason; one an idea was started from
says so and leaves the tile's count, staying listed until its source closes; a reopened feature's items stay.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401
from board_fixture import BoardTest

from slipwai.capability_rows import Capability
from slipwai.carried_over import dialog_html, items, open_count, tile_html, write_off
from slipwai.features_closed import load, save
from slipwai.logs import logs_dir

CAREEN = "careen:intake:2026-11-20|S47|gaps|LOW|Log the bounce"


class CarriedTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        save(logs_dir(self.root), {"002-gaps": {"closed": "2026-12-02T10:35:04Z", "reopened": "", "outcomes": [
            {"kind": "blocker", "key": "capability:Email in#Stand-in: Mail", "outcome": "carried",
             "what": "Email in: Stand-in: Mail"},
            {"kind": "careen", "key": CAREEN, "outcome": "carried", "what": "S47 · Log the bounce"},
            {"kind": "gates", "key": "capability:Workspace", "outcome": "written-off", "reason": "predates gates"},
            {"kind": "demo", "key": "capability:Inbox", "outcome": "carried", "what": "Inbox: not accepted"}]}})
        self.capabilities = [Capability("Email in", ("S42",), gated=True, blockers=("Stand-in: Mail",)),
                             Capability("Inbox", ("S43",), gated=True)]

    def test_every_carried_item_whose_source_is_open_is_listed_and_a_written_off_one_is_not(self) -> None:
        found = items(self.root, self.capabilities, {CAREEN})
        self.assertEqual([one.kind for one in found], ["blocker", "careen", "demo"])
        self.assertEqual({one.came_from for one in found}, {"002-gaps"})

    def test_an_item_leaves_when_its_source_closes(self) -> None:
        closed = [Capability("Email in", ("S42",), gated=True),
                  Capability("Inbox", ("S43",), gated=True, accepted=True)]
        self.assertEqual(items(self.root, closed, set()), [], "stand-in gone, demo accepted, careen row done")

    def test_writing_one_off_on_the_list_rewrites_its_outcome_with_the_reason(self) -> None:
        write_off(self.root, CAREEN, "superseded by S112")
        record = load(logs_dir(self.root))["002-gaps"]
        one = next(item for item in record["outcomes"] if item["key"] == CAREEN)
        self.assertEqual((one["outcome"], one["reason"]), ("written-off", "superseded by S112"))
        self.assertNotIn(CAREEN, [item.key for item in items(self.root, self.capabilities, {CAREEN})])
        with self.assertRaisesRegex(ValueError, "say why"):
            write_off(self.root, "capability:Inbox", " ")

    def test_an_item_taken_into_an_idea_says_so_and_leaves_the_count(self) -> None:
        home = self.root / "docs/intake/close-the-gaps"
        home.mkdir(parents=True)
        (home / "carries.json").write_text(json.dumps([CAREEN]), encoding="utf-8")
        found = items(self.root, self.capabilities, {CAREEN})
        self.assertEqual(next(one for one in found if one.key == CAREEN).taken, "close-the-gaps")
        self.assertEqual(open_count(found), 2)
        self.assertIn("<b>2</b><span>carried over</span>", tile_html(found))
        self.assertIn("taken into close-the-gaps", dialog_html(found))

    def test_a_reopened_feature_s_carried_items_stay(self) -> None:
        records = load(logs_dir(self.root))
        records["002-gaps"]["reopened"] = "2026-12-03T09:00:00Z"
        save(logs_dir(self.root), records)
        self.assertEqual(len(items(self.root, self.capabilities, {CAREEN})), 3)

    def test_nothing_carried_draws_no_tile_and_no_list(self) -> None:
        self.assertEqual((tile_html([]), dialog_html([])), ("", ""))

    def test_the_list_offers_to_start_a_feature_from_what_is_ticked(self) -> None:
        html = dialog_html(items(self.root, self.capabilities, {CAREEN}))
        self.assertIn("data-carried-start", html)
        self.assertIn("Release blockers · 1", html)


class RoutesTest(BoardTest):
    def test_the_board_writes_off_a_carried_item_and_refuses_a_reopen_of_nothing(self) -> None:
        save(logs_dir(self.root), {"002-gaps": {"closed": "t", "outcomes": [
            {"kind": "careen", "key": CAREEN, "outcome": "carried", "what": "S47 · Log the bounce"}]}})
        self.assertEqual(self.post("/carried/write-off", {"key": CAREEN, "reason": "superseded"})[0], 200)
        self.assertEqual(load(logs_dir(self.root))["002-gaps"]["outcomes"][0]["outcome"], "written-off")
        code, said = self.post("/feature/reopen", {"feature": "001-none"})
        self.assertEqual((code, "no close record" in said), (400, True))
        self.assertEqual(self.post("/feature/close", {"feature": "001-none"})[0], 400)


if __name__ == "__main__":
    unittest.main()
