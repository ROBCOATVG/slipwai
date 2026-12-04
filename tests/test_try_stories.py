"""Try it by capability: the rows the project's script writes, and the card the board draws from them.

Two halves, as the feature has. `stories_of` in the project's `try_it.py` is given plain rows and returns
plain rows, so each case hands it a chart's worth and reads what came back. `try_stories.py` is given a
state and returns the card's markup. Neither starts an app, Docker or a browser.
"""
from __future__ import annotations

import unittest
from datetime import date

import checkout_packages  # noqa: F401
from test_try_it import Project

from slipwai.try_card import card_html
from slipwai.try_stories import feature_title, stories_html

ROWS = [{"capability": "Place an order", "slices": ["L1", "L2"], "merged": 2, "whole": True, "gated": True,
         "accepted": True, "blockers": []},
        {"capability": "Cancel an order", "slices": ["L3", "N1"], "merged": 1, "whole": False, "gated": False,
         "accepted": False, "blockers": []},
        {"capability": "Refund an order", "slices": ["L4"], "merged": 0, "whole": False, "gated": False,
         "accepted": False, "blockers": []}]
HOME = {"L1": "001-shop", "L2": "001-shop", "L3": "001-shop", "L4": "001-shop", "N1": "002-returns"}
LONG = ("Amara's basket, given, not made: three lines, one out of stock, and the total reads 41.50 because the "
        "discount is applied before the delivery charge")
LINKS = [{"slice": "001-shop/L1", "label": "Amara's order", "path": "/orders/o1", "as": "amara"},
         {"slice": "001-shop/L2", "label": LONG, "path": "/baskets/b1", "as": "amara", "given": True},
         {"slice": "002-returns/N1", "label": "The order Amara cancelled", "path": "/orders/o2", "as": "amara"}]
FAILED = [{"slice": "001-shop/L3", "step": "presses Cancel", "said": "500 {\"error\":\"internalError\"}"}]


class StoriesOfTest(Project):
    def rows(self, films: dict | None = None) -> list[dict]:
        return self.module.stories_of(ROWS, HOME, LINKS, FAILED, films or {})

    def test_each_capability_holds_its_slices_stories_and_one_with_nothing_built_is_left_out(self) -> None:
        rows = self.rows()
        self.assertEqual([row["capability"] for row in rows], ["Place an order", "Cancel an order"])
        self.assertEqual([story["slice"] for story in rows[0]["stories"]], ["001-shop/L1", "001-shop/L2"])
        self.assertEqual(rows[1]["features"], ["001-shop", "002-returns"])
        self.assertEqual((rows[1]["merged"], rows[1]["of"], rows[1]["feature"]), (1, 2, "001-shop"))

    def test_a_long_label_is_a_short_title_with_the_whole_of_it_kept(self) -> None:
        story = self.rows()[0]["stories"][1]
        self.assertEqual(story["title"], "Amara's basket: three lines")
        self.assertEqual(story["detail"], LONG)
        self.assertTrue(story["given"])
        self.assertNotIn("detail", self.rows()[0]["stories"][0])
        self.assertEqual(self.module.short("Northwind Robotics, given, not made: the deal team's decisions, B chosen"),
                         "Northwind Robotics: the deal team's decisions", "a name alone takes the clause after it")

    def test_a_refused_story_is_a_row_that_says_what_refused_it(self) -> None:
        story = self.rows()[1]["stories"][0]
        self.assertEqual((story["title"], story["slice"]), ("presses Cancel", "001-shop/L3"))
        self.assertIn("500", story["failed"])

    def test_a_filmed_capability_s_chapters_are_its_stories(self) -> None:
        films = {("001-shop", "place-an-order"): [{"slice": "L1", "example": "1", "says": "Amara places an order"}]}
        stories = self.rows(films)[0]["stories"]
        self.assertEqual(stories[0], {"title": "Amara places an order", "slice": "001-shop/L1", "walked": True,
                                      "path": "/orders/o1", "as": "amara"})
        self.assertEqual(stories[1]["slice"], "001-shop/L2", "a slice no chapter names keeps its own story")

    def test_a_date_in_the_past_is_written_out_and_one_nothing_reads_is_named(self) -> None:
        friday = date(2026, 11, 20)
        self.assertEqual(self.module.dated("{today-8}T08:00:00.000Z", friday), "2026-11-12T08:00:00.000Z")
        self.assertEqual(self.module.undated({"a": "{today-8} {next-thu+7}", "b": ["{today*2}", "{id}"]}),
                         ["{today*2}"])
        faults = self.module.story_faults("001-shop/L1", {"as": "amara", "steps": [
            {"method": "POST", "path": "/api/orders", "body": {"on": "{today/2}"}}]}, {"amara"}, None, [], None)
        self.assertTrue(any("{today/2}" in fault and "not a date" in fault for fault in faults), faults)

    def test_kept_data_is_gone_only_when_both_marks_are_known_and_differ(self) -> None:
        self.assertTrue(self.module.data_gone({"data": "shop_db=2026-11-01"}, "shop_db=2026-12-03"))
        self.assertFalse(self.module.data_gone({"data": "shop_db=2026-11-01"}, "shop_db=2026-11-01"))
        self.assertFalse(self.module.data_gone({}, "shop_db=2026-12-03"), "a state from before the mark")
        self.assertFalse(self.module.data_gone({"data": "shop_db=2026-11-01"}, ""), "Docker would not say")


class StoriesCardTest(Project):
    def state(self) -> dict:
        return {"state": "ready", "url": "http://localhost:6173", "commit": "abc1234def", "links": LINKS,
                "people": [{"username": "amara", "name": "Amara Shah", "password": "amara"}],
                "capabilities": self.module.stories_of(ROWS, HOME, LINKS, FAILED, {})}

    def test_the_card_lists_capabilities_with_their_stories_and_not_the_links_by_slice(self) -> None:
        shown = card_html({**self.state(), "behind": 0})
        self.assertIn('id="try-stories"', shown)
        self.assertIn("<b>Place an order</b>", shown)
        self.assertIn("walked and accepted", shown)
        self.assertIn('<span class="warn">no film</span>', shown, "walked, with a screen, and nothing to watch")
        self.assertIn("1 of 2 slices merged", shown)
        self.assertIn('href="http://localhost:6173/baskets/b1?slice=L2&amp;as=amara&amp;trunk=abc1234"', shown)
        self.assertIn("2 capabilities · 4 stories to try", shown)
        self.assertNotIn("Example data, by who to sign in as", shown)

    def test_a_refused_story_has_no_link_and_its_capability_is_open(self) -> None:
        shown = stories_html(self.state(), lambda path, slice_id, who: path, lambda context: "")
        self.assertIn("did not load: 500", shown)
        self.assertRegex(shown, r'<details class="cap" id="try-cap-1"[^>]* open>')
        self.assertNotRegex(shown, r'<details class="cap" id="try-cap-0"[^>]* open>')

    def test_a_further_feature_is_a_view_of_its_new_and_changed_stories(self) -> None:
        state = self.state()
        state["capabilities"].append({"capability": "Return an order", "feature": "002-returns",
                                      "features": ["002-returns"], "merged": 1, "of": 1, "whole": True,
                                      "stories": [{"title": "Amara returns it", "slice": "002-returns/N2"}]})
        shown = stories_html(state, lambda path, slice_id, who: path, lambda context: "")
        self.assertIn('data-try-view="002-returns">Returns · 1 story, 1 added to earlier capabilities</button>', shown)
        self.assertIn('data-feature="001-shop" data-features="001-shop 002-returns"', shown)
        self.assertIn("built, not walked yet", shown)
        state["capabilities"].append({"capability": "Track an order", "feature": "001-shop", "merged": 1,
                                      "of": 1, "whole": True, "stories": []})
        shown = stories_html(state, lambda path, slice_id, who: path, lambda context: "")
        self.assertIn("<b>Built, with no story to try</b>", shown)
        self.assertIn("1 capability</span>", shown)
        self.assertNotIn("<b>Track an order</b>", shown)
        self.assertEqual(feature_title("004-real-io-template-model"), "Real io template model")

    def test_a_title_drops_its_build_note_and_two_slices_of_one_screen_are_one_row(self) -> None:
        state = self.state()
        state["capabilities"] = [{"capability": "catch-me-up", "feature": "001-shop", "features": ["001-shop"],
                                  "merged": 2, "of": 2, "whole": True, "stories": [
            {"title": "Ask for a recap (needs SOME_FLAG_CATCH_ME_U…", "slice": "001-shop/L1", "path": "/a",
             "given": True},
            {"title": "Ask for a recap", "slice": "001-shop/L2", "path": "/a", "given": True},
            {"title": "Chapter one", "slice": "001-shop/L3", "walked": True, "failed": "500"},
            {"title": "Chapter two", "slice": "001-shop/L3", "walked": True, "failed": "500"}]}]
        shown = stories_html(state, lambda path, slice_id, who: path, lambda context: "")
        self.assertIn("<b>Catch me up</b>", shown)
        self.assertIn('<span class="sid">L1</span><span class="sid">L2</span>'
                      '<span class="what"><a href="/a" target="try-it-app">Ask for a recap</a>', shown)
        self.assertNotIn("SOME_FLAG", shown)
        self.assertIn("1 capability · 3 stories to try", shown)
        self.assertEqual(shown.count("1 did not load"), 2, "once on the card and once on the capability")
        self.assertIn(">set up</span>", shown)

    def test_a_held_capability_says_what_kind_of_thing_holds_it_and_lists_each(self) -> None:
        rows = [{**ROWS[0], "blockers": ["built on a stand-in: OutboundMail · none · the grant",
                                         "the walk cannot reach the receipt · no story prints one",
                                         "the walk cannot reach the refund screen · not built",
                                         "L2's try-it.json is empty, so no walk reaches its screens"]}]
        row = self.module.stories_of(rows, HOME, LINKS, [], {})[0]
        self.assertEqual(len(row["blockers"]), 4)
        shown = stories_html({**self.state(), "capabilities": [row]}, lambda path, slice_id, who: path,
                             lambda context: "")
        self.assertIn("1 stand-in, 2 screens not reached, 1 slice with no story", shown)
        self.assertIn("<li>the walk cannot reach the receipt · no story prints one</li>", shown)
        older = stories_html({**self.state(), "capabilities": [{**row, "blockers": []}]},
                             lambda path, slice_id, who: path, lambda context: "")
        self.assertIn("held back from done", older, "a state written before the lines were carried")

    def test_a_state_without_capabilities_draws_the_links_as_before(self) -> None:
        state = {key: value for key, value in self.state().items() if key != "capabilities"}
        shown = card_html({**state, "behind": 0})
        self.assertIn("Example data, by who to sign in as", shown)
        self.assertNotIn('id="try-stories"', shown)


if __name__ == "__main__":
    unittest.main()
