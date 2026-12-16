"""Waiting on you as an inbox: a compact row and one button per thing, in sections (`waiting_inbox`)."""
from __future__ import annotations

import html
import json
import re
import unittest

import checkout_packages  # noqa: F401

from slipwai import agent_view
from slipwai.fleet_record import groups
from slipwai.waiting_inbox import inbox, mender_card
from slipwai.waiting_lists import other_asks, reading

LANDS = {"what": "base.css: the picker rule", "by": "fleet", "met": "no", "index": 0, "who": "spent",
         "whose": "The mender tried and could not land it.",
         "check": {"kind": "text", "path": "base.css", "has": ".picker"}}
HANDS = {"what": "free a Docker network pool", "by": "person", "met": "no", "index": 0}


def row(**fields: object) -> dict:
    return {"fairway": "intake", "t": "2026-11-24T09:00:00Z", "slice": "", "what": "", **fields}


def posts(drawn: str, face: str) -> list:
    """The calls the button with this face posts."""
    found = re.search(r"data-w-post='([^']*)'>" + re.escape(face) + "<", drawn)
    assert found, face
    return json.loads(html.unescape(found.group(1)))


class InboxTest(unittest.TestCase):
    def setUp(self) -> None:
        rows = [row(kind="question", slice="chart", id="D495", what="Which contexts does 003 touch (D495)? Taken."),
                row(kind="told", slice="S53", t="2026-11-24T09:01:00Z", what="S53 hands back the picker rule",
                    needs=[LANDS]),
                row(kind="told", slice="S58", t="2026-11-24T09:02:00Z", what="S58 cannot seed", needs=[HANDS]),
                row(kind="told", slice="S61", t="2026-11-24T09:03:00Z", what="S61 lint", needs=[{**HANDS}],
                    probably="yes"),
                row(kind="parked", t="2026-11-18T13:51:39Z", what="name the next lane", obsolete="1.5.1 → 2.1.0"),
                row(kind="decisions", blocking="yes",
                    decisions=[{"t": "2026-11-24T08:00:00Z", "id": "D1", "what": "one"},
                               {"t": "2026-11-24T08:01:00Z", "id": "D2", "what": "two"}]),
                row(kind="told", t="2026-11-24T09:04:00Z", what="For the host: S12 is demoable.")]
        self.drawn = inbox({"inbox": rows, "groups": groups(rows), "streams": {}})

    def test_the_sections_come_in_the_order_attention_goes_with_their_counts(self) -> None:
        order = [self.drawn.index(f'id="w-{key}"') for key in ("judgement", "harness", "hands", "tidy")]
        self.assertEqual(order, sorted(order))
        self.assertIn("<b>2</b> need you", self.drawn, "the question and the thing on this machine")
        self.assertIn("<b>1</b> the mender tried", self.drawn)
        self.assertIn("<b>3</b> to tidy", self.drawn, "the note is something to read, not to tidy")

    def test_a_chart_question_is_kept_in_one_press_and_its_title_is_the_question(self) -> None:
        self.assertEqual(posts(self.drawn, "Keep the recommendation"), [["/keep", {"fairway": "intake", "id": "D495"}]])
        self.assertIn('<p class="ask-q">Which contexts does 003 touch (D495)?</p>', self.drawn)
        self.assertIn("<b>Planner</b>", self.drawn, "the chart's question is asked by who plans")

    def test_a_hand_back_the_mender_could_not_land_is_asked_again_or_marked_done(self) -> None:
        self.assertEqual(posts(self.drawn, "Fix it"),
                         [["/mend-again", {"fairway": "intake", "parked": "2026-11-24T09:01:00Z"}]])
        self.assertIn(["/need", {"fairway": "intake", "parked": "2026-11-24T09:01:00Z", "need": 0}],
                      posts(self.drawn, "It is done already"))
        self.assertIn('data-w-bulk="w-tidy"', self.drawn, "a section of several is cleared in one press")

    def test_tidying_confirms_dismisses_and_reads(self) -> None:
        self.assertEqual(posts(self.drawn, "Yes, clear it")[0][0], "/need")
        self.assertEqual(posts(self.drawn, "Clear it"), [["/dismiss", {"fairway": "intake",
                                                                     "told": "2026-11-18T13:51:39Z"}]])
        self.assertEqual(posts(self.drawn, "Mark all read"),
                         [["/read", {"fairway": "intake",
                                     "decisions": ["2026-11-24T08:00:00Z", "2026-11-24T08:01:00Z"]}]])
        self.assertEqual(posts(self.drawn, "Raise the limit to 2"), [["/set", {"pairs": ["decision_ceiling=2"]}]])
        self.assertNotIn("S12 is demoable", self.drawn)

    def test_what_is_only_to_be_read_is_one_list_of_its_own(self) -> None:
        """The owner: five cards of decisions to mark read pushed the one real question off the screen."""
        rows = [row(kind="decisions", fairway="quest", decisions=[
                    {"t": "2026-11-24T08:00:00Z", "id": "D1", "what": "D1: replays give no treasure"},
                    {"t": "2026-11-24T08:01:00Z", "id": "D2"}]),
                row(kind="decisions", fairway="family", decisions=[{"t": "2026-11-24T08:02:00Z", "id": "D3"}]),
                row(kind="told", t="2026-11-24T09:04:00Z", what="For the host: S12 is demoable.")]
        fleet = {"inbox": rows, "groups": [], "streams": {}}
        self.assertIn("Nothing is waiting on you.", inbox(fleet))
        count, drawn = reading(fleet)
        self.assertEqual(count, 4, "three decisions and a note")
        self.assertIn('data-count="4"', drawn)
        self.assertIn("<b>quest</b> · 2 decisions", drawn)
        self.assertNotIn('href="#decisions"', drawn, "a link to a tab this page may not have went nowhere")
        self.assertIn("<b>family</b> · 1 decision<", drawn)
        self.assertEqual(posts(drawn, "Mark all 3 decisions read"),
                         [["/read", {"fairway": "quest",
                                     "decisions": ["2026-11-24T08:00:00Z", "2026-11-24T08:01:00Z"]}],
                          ["/read", {"fairway": "family", "decisions": ["2026-11-24T08:02:00Z"]}]])
        self.assertEqual(posts(drawn, "Done"), [["/dismiss", {"fairway": "intake", "told": "2026-11-24T09:04:00Z"}]])
        self.assertIn("<summary>Read</summary><ol><li><b>D1</b> D1: replays give no treasure</li></ol>", drawn,
                      "Read opens what was decided, in the row")
        self.assertEqual(reading({"inbox": [], "groups": []}), (0, ""))

    def test_a_question_is_talked_about_from_its_own_row_and_carries_where_its_answer_goes(self) -> None:
        """manda: a judgement about three screens had one line to be answered in. The row opens a talk."""
        rows = [row(kind="question", slice="S102", aim="S102", id="S102-decide-1", key="question:S102-decide-1",
                    what="Add idempotencyKey to three events? The story seeds one holder meanwhile.")]
        drawn = inbox({"inbox": rows, "groups": [], "streams": {}})
        top = drawn.split("<details>")[0]
        found = re.search(r"data-w-talk='([^']*)'>Talk about this<", top)
        assert found, "the button is in the row, not behind Details"
        about = json.loads(html.unescape(found.group(1)))
        self.assertEqual({key: about[key] for key in ("fairway", "slice", "of", "question")},
                         {"fairway": "intake", "slice": "S102", "of": "question:S102-decide-1",
                          "question": "S102-decide-1"})
        self.assertIn("The story seeds one holder meanwhile.", about["asked"], "the whole question goes with it")
        self.assertNotIn("Type an answer", top)
        self.assertNotIn("data-w-open", top)

    def test_a_chart_question_can_be_talked_about_as_well_as_kept(self) -> None:
        top = self.drawn.split('id="w-judgement"')[1].split("<details>")[0]
        self.assertIn("Keep the recommendation", top)
        found = re.search(r"data-w-talk='([^']*)'", top)
        assert found, "Talk about this is beside Keep the recommendation"
        about = json.loads(html.unescape(found.group(1)))
        self.assertEqual((about["slice"], about["question"]), ("chart", "D495"))

    def test_every_row_keeps_its_card_under_details(self) -> None:
        self.assertEqual(self.drawn.count('class="ask-card w-row'),
                         self.drawn.count("<summary>Show its own lines</summary>"))

    def test_what_the_mender_will_do_is_not_waiting_on_you(self) -> None:
        """manda's seven cards under Waiting on you, six of them the fleet's own work (#172)."""
        rows = [row(kind="told", slice="S53", t="2026-11-24T09:01:00Z", what="S53 hands back the picker rule",
                    acts="fleet", needs=[{**LANDS, "who": "mender", "whose": "", "plain": "The picker looks wrong."}])]
        found = {"inbox": rows, "groups": groups(rows), "streams": {}}
        self.assertIn("Nothing is waiting on you.", inbox(found))
        drawn = mender_card(found)
        self.assertIn("The mender will do these · 1", drawn)
        self.assertIn('<p class="ask-q">The picker looks wrong</p>', drawn)
        self.assertNotIn("data-w-post", drawn, "nothing to press: it is not yours")

    def test_nothing_waiting_says_so(self) -> None:
        self.assertIn("Nothing is waiting on you.", inbox({"inbox": [], "groups": []}))

    def test_no_row_tells_a_person_to_type_a_command(self) -> None:
        """One project's list sent its owner to a terminal with `fleet.py tell` to answer a slice."""
        for command in ("scripts/agents/", "python3 ", "slipwai telegraph", "`make", "`slipwai"):
            self.assertNotIn(command, self.drawn)
        self.assertNotIn("Do:</p>", self.drawn, "the numbered steps are the terminal's")

    def test_what_is_probably_done_is_asked_as_a_question_with_what_nobody_could_check(self) -> None:
        tidy = self.drawn.split('id="w-tidy"')[1]
        self.assertIn('<p class="ask-q">Is this done now?</p>', tidy)
        self.assertIn('<li class="no">Nothing on trunk can show it is done, so only you can say.</li>', tidy)
        self.assertIn('data-ask-no="Say what is still wrong, then press Send"', tidy)

    def test_the_box_under_an_ask_goes_to_the_slice_that_asked(self) -> None:
        rows = [row(kind="question", slice="S102", aim="S102", id="S102-decide-1", key="question:S102-decide-1",
                    what="Add idempotencyKey to three events? The story seeds one holder meanwhile.")]
        drawn = inbox({"inbox": rows, "groups": [], "streams": {}})
        found = re.search(r"data-ask-to='([^']*)'", drawn)
        assert found, "an ask has a box"
        self.assertEqual(json.loads(html.unescape(found.group(1))),
                         {"fairway": "intake", "slice": "S102", "of": "question:S102-decide-1",
                          "question": "S102-decide-1"})
        self.assertIn("<b>Captain · intake</b>", drawn)
        self.assertIn('placeholder="Say anything to S102"', drawn)

    def test_a_card_is_short_and_the_rest_is_in_what_the_agent_view_opens(self) -> None:
        """The owner: with the agent one press away, the card does not need the text as well."""
        card = self.drawn.split('id="w-tidy"')[1].split('<p class="ask-q">Is this done now?</p>')[1]
        short, full = card.split("<template>")[0], card.split("<template>")[1].split("</template>")[0]
        self.assertIn("Yes, clear it", short)
        self.assertIn("&quot;src&quot;: &quot;/slice?fairway=intake&amp;slice=S61&quot;", short, "Open: its slice")
        self.assertNotIn("ask-found", short)
        self.assertNotIn("ask-say", short)
        for kept in ("ask-found", "ask-say", "Show its own lines"):
            self.assertIn(kept, full)

    def test_a_running_stage_opens_the_agent_view_on_its_session(self) -> None:
        # The log of a draft or a plan was behind a press on "Board session", so a stage ran with nothing said.
        self.assertIn("if (running || (kept && kept.session)) openSession();", agent_view.SCRIPT)
        self.assertIn("lit.dataset.state === 'running'", agent_view.SCRIPT)
        # Closed on a running stage, it stays closed for that stage and no longer.
        self.assertIn("keep({closed: true, shut: began})", agent_view.SCRIPT)

    def test_the_conversation_in_the_agent_view_is_asked_for_as_this_window(self) -> None:
        """One project's captain opened on *This project has no stream called quest*: the frame was fetched
        with no seat, so the board answered for the folder another window was looking at."""
        self.assertIn("seated(said.src)", agent_view.SCRIPT)
        self.assertIn("frame.setAttribute('src', where)", agent_view.SCRIPT)
        self.assertNotIn("frame.setAttribute('src', said.src)", agent_view.SCRIPT)

    def test_everything_else_on_the_one_list_is_an_ask_on_the_tab_too(self) -> None:
        """The storyboard's verdict and a capability ready for a demo led elsewhere and were not on the tab."""
        listed = {"holding": [{"n": 1, "href": "#mockups", "text": "The storyboard waits for your verdict"},
                              {"n": 1, "href": "#from-streams", "text": "S1: drawn as an ask already"},
                              {"n": 1, "href": "#trunk", "text": "Trunk: said in its band"}],
                  "later": [{"n": 1, "href": "#film-basket", "text": "Basket is ready for your verdict"},
                            {"n": 2, "href": "#feedback", "text": "2 pieces of feedback have a route to confirm"}]}
        drawn = other_asks(listed, {"demo_due_in": {"basket": "ORD"}})
        self.assertEqual(drawn.count('class="ask-card'), 3)
        self.assertIn("<b>Storyboard</b>", drawn)
        self.assertIn('<a class="go" href="#mockups">Review the storyboard</a>', drawn)
        self.assertEqual(posts(drawn, "Accept"),
                         [["/feedback", {"verb": "accept", "capability": "basket", "fairway": "ORD"}]])
        self.assertIn("<b>Feedback reader</b>", drawn)
        self.assertNotIn("drawn as an ask already", drawn)
        self.assertNotIn("said in its band", drawn)
        self.assertEqual(other_asks({"holding": [], "later": []}, {}), "")



if __name__ == "__main__":
    unittest.main()
