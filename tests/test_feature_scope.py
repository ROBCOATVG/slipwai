"""The feature in view is in the address: `/voyage?feature=<name>` shows that feature's Work, Decisions, Screens,
Model and Spec, the poll asks with the same scope, and a project with one feature sees today's page.
"""
from __future__ import annotations

import json
import re
import unittest
from unittest import mock

import checkout_packages  # noqa: F401
from board_fixture import BoardTest

from slipwai.feature_fold import Feature
from slipwai.feature_scope import ALL, address, multi, of_feature, rows_in, scope_of
from slipwai.voyage_page import signature

FIRST, FURTHER = "001-first", "002-further"


def answer(root, feature: str = "") -> tuple[str, dict, str]:
    """The clearance answer of a project with one chart holding both features' slices."""
    return feature, {"v": 1, "states": {"S1": {"state": "done", "why": "", "feature": FIRST},
                                        "S45": {"state": "preparation-ready", "why": "", "feature": FURTHER}}}, ""


class PureTest(unittest.TestCase):
    def test_the_address_names_a_feature_the_project_has_or_it_is_all(self) -> None:
        features = [Feature(FIRST, "F001", "finished"), Feature(FURTHER, "F002", "building")]
        self.assertEqual(scope_of(f"seat=x&feature={FURTHER}", features), FURTHER)
        self.assertEqual(scope_of("feature=all", features), ALL)
        self.assertEqual(scope_of("feature=../etc", features), ALL, "a name the project has not got is all")
        self.assertEqual(scope_of("", features), ALL)
        self.assertEqual(address(FURTHER, "work"), f"/voyage?feature={FURTHER}#tab-work")

    def test_one_feature_and_no_idea_waiting_is_not_scoped(self) -> None:
        self.assertFalse(multi([Feature(FIRST, "F001", "building")]))
        self.assertTrue(multi([Feature(FIRST, "F001", "building"), Feature("an-idea", "", "captured")]))
        self.assertTrue(multi([Feature(FIRST, "F001", "finished"), Feature(FURTHER, "F002", "shaping")]))

    def test_rows_and_screens_are_narrowed_to_the_feature_in_view(self) -> None:
        rows = [{"slice": "S1", "feature": FIRST}, {"slice": "S45", "feature": FURTHER}]
        self.assertEqual(rows_in(rows, FURTHER), [rows[1]])
        self.assertEqual(rows_in(rows, ALL), rows)
        self.assertEqual(of_feature(rows, FIRST), [rows[0]])


class ScopedWindowTest(BoardTest):
    def setUp(self) -> None:
        super().setUp()
        for feature in (FIRST, FURTHER):
            (self.root / "specs" / feature).mkdir(parents=True)
            (self.root / "specs" / feature / "spec.md").write_text(f"# {feature}\n", encoding="utf-8")
            (self.root / "specs" / feature / "decisions.md").write_text(
                f"## D1 — Which way for {feature}?\n- **Slice:** {'S1' if feature == FIRST else 'S45'} · "
                f"**When:** 2026-11-11T10:00:00Z\n- **Decision:** (a).\n", encoding="utf-8")
        (self.root / "specs" / FURTHER / "mockups").mkdir()
        (self.root / "specs" / FURTHER / "mockups" / "inbox.html").write_text("<title>Mock: inbox</title>",
                                                                              encoding="utf-8")
        (self.root / "specs" / FIRST / "chart.yaml").write_text(
            f"feature: {FIRST}\nslices:\n  S1:\n    fairway: ORD\n  S45:\n    fairway: ORD\n    feature: {FURTHER}\n",
            encoding="utf-8")
        patched = mock.patch("slipwai.voyage.clearance_query", answer)
        patched.start()
        self.addCleanup(patched.stop)

    def test_one_feature_s_window_shows_its_work_decisions_and_spec(self) -> None:
        page = self.get(f"/voyage?feature={FURTHER}")[1]
        work = re.search(r'data-band="work"[^>]*>(.*?)</div></div></div>', page, re.DOTALL)
        assert work is not None
        self.assertIn("S45", work.group(1))
        self.assertNotIn("S1 ", work.group(1))
        self.assertIn(f"Which way for {FURTHER}?", page)
        self.assertNotIn(f"Which way for {FIRST}?", page, "the other feature's decisions are not in view")
        self.assertIn(f'src="/spec/{FURTHER}?seat=', page, "the specification is a tab of its own")
        self.assertIn("Screens &amp; storyboards", page)
        self.assertIn('id="feature-head"', page)

    def test_the_poll_asks_with_the_scope_and_its_bands_match_the_page(self) -> None:
        page = self.get(f"/voyage?feature={FURTHER}")[1]
        found = json.loads(self.get(f"/live.json?feature={FURTHER}")[1])
        self.assertIn("S45", found["bands"]["work"]["html"])
        self.assertNotIn(">S1 ", found["bands"]["work"]["html"])
        for name in ("work", "head", "rail"):
            held = re.search(rf'data-band="{name}" data-said="([^"]*)"', page)
            assert held is not None
            self.assertEqual(held.group(1), found["bands"][name]["said"], name)
            self.assertEqual(signature(found["bands"][name]["html"]), found["bands"][name]["said"])
        shape = re.search(r'data-shape="([^"]*)"', page)
        assert shape is not None
        self.assertEqual(found["passage"]["shape"], shape.group(1), "a scoped window does not reload itself")

    def test_all_features_shows_every_slice(self) -> None:
        found = json.loads(self.get("/live.json?feature=all")[1])
        self.assertIn("S45", found["bands"]["work"]["html"])
        self.assertIn("S1", found["bands"]["work"]["html"])

    def test_the_page_carries_the_scope_onto_its_own_poll(self) -> None:
        page = self.get(f"/voyage?feature={FURTHER}")[1]
        self.assertIn("fetch('/live.json')", page, "the poll is unchanged; the scope is put on it")
        self.assertIn("voyage-feature", page)


class SingleFeatureTest(BoardTest):
    def test_a_project_with_one_feature_has_no_rail_and_no_scope(self) -> None:
        (self.root / "specs" / FIRST).mkdir(parents=True)
        (self.root / "specs" / FIRST / "spec.md").write_text("# one\n", encoding="utf-8")
        page = self.get("/voyage")[1]
        self.assertNotIn('data-band="rail"', page)
        self.assertNotIn('id="feature-head"', page)
        self.assertNotIn("voyage-feature", page)
        self.assertNotIn("waiting_count", self.get("/live.json")[1])


if __name__ == "__main__":
    unittest.main()
