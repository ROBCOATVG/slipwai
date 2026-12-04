"""Stale cards close themselves (issue 172): a need or a question nobody owes an answer to leaves the board.

manda's `S110-decide-2` was handed back as a model change *per D523*, asked as a question, and answered by
D523 under another question's id; S110 merged. The need's text check ticked once trunk had the model change,
but the question stood under *Waiting on you* for good, because only a `decision` carrying its own id closed
one. Now a question whose need is met, or whose slice has merged and which a recorded decision it cites
answers, gets a `question-met` saying which; and a decision need of a merged slice that cites a recorded
decision gets a `need-met` saying why.
"""
from __future__ import annotations

import unittest

import checkout_packages  # noqa: F401
from harbourmaster_fixture import AGENTS, Fixture

from slipwai import logs, talk
from slipwai.fleet import fairways
from slipwai.talk_said import answer

MODEL = ("docs/event-model/model.yaml, per D523: reconcile to events.ts; cite D523 in a comment on each block "
         "changed")


class StaleTest(Fixture):
    def handed_back(self, *after: logs.Entry) -> None:
        self.deck("ordering", "ORD",
                  logs.entry("claimed", fairway="ORD", slice="ORD-01", t="2026-11-24T15:30:00Z"),
                  logs.entry("decision", fairway="ORD", slice="ORD-01", id="ORD-01-decide-1",
                             what="D523: reconcile the model to events.ts as a hand-back", t="2026-11-24T15:32:32Z"),
                  logs.entry("told", fairway="ORD", slice="ORD-01", message="D523 decided (A): the model is "
                             "reconciled", by="session", t="2026-11-24T15:34:50Z",
                             needs=[{"what": MODEL, "by": "person", "decide": True, "question": "ORD-01-decide-2"}]),
                  logs.entry("question", fairway="ORD", slice="ORD-01", id="ORD-01-decide-2", what=MODEL,
                             t="2026-11-24T15:34:50Z"),
                  *after)

    def receipts(self, kind: str) -> list[dict]:
        return [entry.fields for entry in self.harbour() if entry.kind == kind]

    def test_a_merged_slice_s_question_a_recorded_decision_answers_drops_off(self) -> None:
        self.handed_back(logs.entry("merged", fairway="ORD", slice="ORD-01", commit="abc1234",
                                    t="2026-11-24T16:00:00Z"))
        for _ in range(2):
            done = self.run_once()
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.receipts("need-met"), [{"fairway": "ORD", "parked": "2026-11-24T15:34:50Z", "need": 0,
                                                      "how": "ORD-01 has merged and D523 answers it"}])
        self.assertEqual(self.receipts("question-met"), [{"fairway": "ORD", "id": "ORD-01-decide-2",
                                                          "how": "the need it was asked for is met: ORD-01 has "
                                                                 "merged and D523 answers it"}])
        [stream] = fairways(self.root)[0]
        self.assertEqual(stream.asked, [], "the board no longer asks it")

    def test_an_unmerged_slice_s_question_still_stands(self) -> None:
        self.handed_back()
        self.run_once()
        self.assertEqual(self.receipts("question-met"), [])
        self.assertEqual(self.receipts("need-met"), [])


class AnsweredOnTheBoardTest(Fixture):
    """A person's answer closes the question it answers, though the slice that asked it has not run (manda, S135).

    S146's example map handed S135 three questions as a `told` with a decision need. The person answered on the
    board, and the answer went into S135's inbox, where only S135's own driver reads it. S135 could not start
    while the question stood open, so nothing ever read it: the captain said *nothing to start* and exited, and
    the feature said *building* for good with every other slice merged.
    """

    TOLD = "2026-12-03T16:44:20Z"

    def setUp(self) -> None:
        super().setUp()
        place = self.root / "scripts/agents"
        (place / "talk.py").write_text((AGENTS / "talk.py").read_text(encoding="utf-8"), encoding="utf-8")
        self.deck("modelling", "MOD",
                  logs.entry("told", fairway="MOD", slice="S135", by="session", t=self.TOLD,
                             message="three reader questions owed before S135 merges",
                             needs=[{"what": "how a spread is written", "by": "person", "decide": True,
                                     "question": "S135-decide-1"}]),
                  logs.entry("question", fairway="MOD", slice="S135", id="S135-decide-1",
                             what="How is a spread written?", t=self.TOLD))

    def receipts(self, kind: str) -> list[dict]:
        return [entry.fields for entry in self.harbour() if entry.kind == kind]

    def passes(self) -> None:
        for _ in range(2):
            done = self.run_once()
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_person_s_answer_waiting_for_a_slice_that_has_not_run_meets_the_question_and_its_need(self) -> None:
        answer(self.root, "MOD", "S135-decide-1", "As the spread against MW.")
        self.passes()
        self.assertEqual(self.receipts("question-met"), [{
            "fairway": "MOD", "id": "S135-decide-1",
            "how": "a person answered it on the board: As the spread against MW."}])
        self.assertEqual([(m["parked"], m["need"]) for m in self.receipts("need-met")], [(self.TOLD, 0)])
        self.assertEqual([m["told"] for m in self.receipts("told-met")], [self.TOLD])
        [stream] = fairways(self.root)[0]
        self.assertEqual(stream.asked, [], "the board no longer asks it")
        [waiting] = talk.queued(talk.place(logs.run_dir(self.root), "MOD", "S135"))
        self.assertEqual(waiting["text"], "As the spread against MW.", "and the slice still hears the words")

    def test_a_changed_answer_is_the_one_recorded(self) -> None:
        answer(self.root, "MOD", "S135-decide-1", "In points.")
        [sent] = talk.inbox(talk.place(logs.run_dir(self.root), "MOD", "S135"))
        answer(self.root, "MOD", "S135-decide-1", "As the spread against MW.", replaces=str(sent["id"]))
        self.passes()
        [met] = self.receipts("question-met")
        self.assertEqual(met["how"], "a person answered it on the board: As the spread against MW.")

    def test_a_session_s_word_is_not_a_person_s_answer(self) -> None:
        talk.send(talk.place(logs.run_dir(self.root), "MOD", "S135"), "say", "decided it myself", by="session",
                  of="question:S135-decide-1")
        self.passes()
        self.assertEqual(self.receipts("question-met"), [])
        self.assertEqual(self.receipts("need-met"), [])


if __name__ == "__main__":
    unittest.main()
