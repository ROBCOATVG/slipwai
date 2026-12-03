"""A capability with a screen is not the hand's to accept until its walk is on film.

The film is what a person watches before they have time to use the thing, and the chapters of it are the
stories Try it lists. It used to be said rather than held: a walk whose recording failed was accepted all
the same, and a project had twenty-four capabilities walked and four filmed.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401
from test_demo_acceptance import clear, merge
from test_demos import project, run

from slipwai import demos
from slipwai.logs import run_dir

HAND = ("deck_line.py", "accepted", "--capability", "place-an-order", "--by", "sail-demo-hand")


def story(root: Path, slice_id: str, told: dict) -> None:
    place = root / "specs/001-shop/slices" / slice_id
    place.mkdir(parents=True, exist_ok=True)
    (place / "try-it.json").write_text(json.dumps(told), encoding="utf-8")


def whole(root: Path) -> None:
    rows = json.loads(run(root, "capabilities.py", "--json").stdout)["rows"]
    merge(root, *next(row["slices"] for row in rows if row["capability"] == "place-an-order"))
    clear(root)


def unfilmed(root: Path) -> bool:
    rows = json.loads(run(root, "capabilities.py", "--json").stdout)["rows"]
    return bool(next(row["unfilmed"] for row in rows if row["capability"] == "place-an-order"))


class FilmOwedTest(unittest.TestCase):
    def test_a_capability_no_story_opens_a_screen_of_owes_no_film(self) -> None:
        root = project()
        whole(root)
        story(root, "ORD-01", {"steps": [{"method": "POST", "path": "/api/orders"}]})
        self.assertFalse(unfilmed(root))
        self.assertEqual(run(root, *HAND).returncode, 0)

    def test_the_hand_is_refused_a_screen_it_did_not_film_and_told_how(self) -> None:
        root = project()
        whole(root)
        story(root, "ORD-01", {"open": [{"label": "The order", "path": "/orders/1"}]})
        self.assertTrue(unfilmed(root))
        refused = run(root, *HAND)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("no film of its walk", refused.stdout + refused.stderr)
        self.assertIn("film start 001-shop 'place-an-order'", refused.stdout + refused.stderr)

    def test_the_film_under_the_capability_s_name_lets_the_hand_accept(self) -> None:
        root = project()
        whole(root)
        story(root, "ORD-01", {"open": [{"label": "The order", "path": "/orders/1"}]})
        home = run_dir(root) / "walks/001-shop/place-an-order"
        home.mkdir(parents=True)
        (home / "film.webm").write_bytes(b"film")
        self.assertFalse(unfilmed(root))
        self.assertEqual(run(root, *HAND).returncode, 0)

    def test_a_person_may_still_accept_what_was_not_filmed(self) -> None:
        root = project()
        (root / ".specify").mkdir(exist_ok=True)
        (root / ".specify/cruise.json").write_text(json.dumps({"demos": "person"}), encoding="utf-8")
        whole(root)
        story(root, "ORD-01", {"open": [{"label": "The order", "path": "/orders/1"}]})
        self.assertNotEqual(run(root, "deck_line.py", "demo-due", "--capability", "place-an-order").returncode, 0)
        self.assertIn("accepted", demos.accept(root, "place-an-order"))


if __name__ == "__main__":
    unittest.main()
