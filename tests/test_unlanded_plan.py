"""A fleet is never lit from a plan its slices' worktrees do not hold.

On manda an assessment stepped onto `assess/<slug>` and, its session open for the person's answers, never
stepped back. The launch after it found the checkout off trunk, did nothing about landing, and committed the
chart on that branch; the harbourmaster's pass lit captains that read the chart here and cut each slice's
worktree from `origin/main`, which had none of it. Four sessions found nothing to build and the first parked.
These cases hold both halves: a stage carries an earlier stage's branch on and hands it to the harbourmaster,
and a captain offers no slice the remote trunk's chart does not hold.
"""
from __future__ import annotations

import json
import unittest

from test_landing import Harbour, run

CHART = "specs/f/chart.yaml"


class StageBranchTest(Harbour):
    def running(self, landing: object) -> None:
        landing.harbour_running = lambda: True  # type: ignore[attr-defined]

    def test_a_stage_on_an_earlier_stages_branch_hands_that_branch_on_and_goes_back_to_trunk(self) -> None:
        run(self.root, "switch", "-q", "-c", "assess/idea")
        (self.root / "assessed.md").write_text("go\n", encoding="utf-8")
        run(self.root, "add", "assessed.md")
        run(self.root, "commit", "-q", "-m", "Assess idea")
        landing = self.load("landing")
        self.running(landing)
        aside, left = landing.step_aside("launch", "f")
        self.assertEqual((aside, left), ("assess/idea", "main"))
        (self.root / "chart.md").write_text("charted\n", encoding="utf-8")
        run(self.root, "add", "chart.md")
        run(self.root, "commit", "-q", "-m", "Chart f")
        said = landing.step_back(aside, left, "Launch f")
        self.assertIn("pushed to origin/assess/idea", said)
        self.assertEqual(run(self.root, "branch", "--show-current"), "main")
        self.assertEqual(run(self.origin, "log", "-2", "--format=%s", "assess/idea").splitlines(),
                         ["Chart f", "Assess idea"])
        queued = [json.loads(one.read_text(encoding="utf-8"))["branch"]
                  for one in (self.root / ".slipwai/landing").glob("*.json")]
        self.assertEqual(queued, ["assess/idea"])

    def test_an_adopted_branch_with_nothing_ahead_is_not_deleted(self) -> None:
        run(self.root, "switch", "-q", "-c", "assess/idea")
        landing = self.load("landing")
        self.running(landing)
        aside, left = landing.step_aside("launch", "f")
        landing.step_back(aside, left, "Launch f")
        self.assertEqual(run(self.root, "branch", "--list", "assess/idea").strip(" *"), "assess/idea")

    def test_a_branch_that_is_no_stages_is_left_as_it_was(self) -> None:
        run(self.root, "switch", "-q", "-c", "spike/mine")
        landing = self.load("landing")
        self.running(landing)
        self.assertEqual(landing.step_aside("launch", "f"), ("", ""))
        self.assertEqual(run(self.root, "branch", "--show-current"), "spike/mine")

    def test_with_no_harbourmaster_an_earlier_stages_branch_is_left_to_casting_off(self) -> None:
        run(self.root, "switch", "-q", "-c", "assess/idea")
        landing = self.load("landing")
        landing.harbour_running = lambda: False
        self.assertEqual(landing.step_aside("launch", "f"), ("", ""))


class CaptainTest(Harbour):
    def chart(self, *slices: str) -> None:
        path = self.root / CHART
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "".join(f"  {one}: {{fairway: LED}}\n" for one in slices)
        path.write_text(f"feature: f\nslices:\n{body}", encoding="utf-8")

    def test_a_slice_the_remote_trunks_chart_does_not_hold_is_not_offered(self) -> None:
        self.chart("S1")
        run(self.root, "add", CHART)
        run(self.root, "commit", "-q", "-m", "Chart S1")
        run(self.root, "push", "-q", "origin", "main")
        run(self.root, "fetch", "-q", "origin")
        self.chart("S1", "S2")  # the launch is still writing, or committed it where nothing pushed it
        captain = self.load("captain")
        self.assertEqual(captain.unpublished("f", ["S1", "S2"]), ["S2"])

    def test_a_chart_trunk_has_not_got_at_all_offers_nothing(self) -> None:
        self.chart("S1")
        captain = self.load("captain")
        self.assertEqual(captain.unpublished("f", ["S1"]), ["S1"])

    def test_with_no_remote_nothing_is_held_back(self) -> None:
        run(self.root, "remote", "remove", "origin")
        self.chart("S1")
        captain = self.load("captain")
        self.assertEqual(captain.unpublished("f", ["S1"]), [])


class WithdrawnTest(unittest.TestCase):
    """A claim on a slice that no chart names any more is let go, and so is its park."""

    def test_a_withdrawn_claim_is_not_resumed_and_its_park_is_answered(self) -> None:
        from slipwai import logs
        deck = [logs.entry("claimed", fairway="LED", slice="S1", t="2026-12-02T16:00:00Z"),
                logs.entry("claimed", fairway="LED", slice="S2", t="2026-12-02T16:00:01Z"),
                logs.entry("parked", fairway="LED", slice="S1", why="nothing to build", t="2026-12-02T16:01:00Z"),
                logs.entry("withdrawn", fairway="LED", slice="S1", why="no chart names S1",
                           t="2026-12-02T16:02:00Z")]
        self.assertEqual(logs.unmerged(deck), ["S2"])
        self.assertEqual(logs.open_parks(deck, [], "LED"), [])
        deck.append(logs.entry("claimed", fairway="LED", slice="S1", t="2026-12-02T16:03:00Z"))
        self.assertEqual(logs.unmerged(deck), ["S2", "S1"])


class CaptainWithdrawsTest(Harbour):
    def test_the_captain_withdraws_only_what_no_chart_names(self) -> None:
        chart = self.root / CHART
        chart.parent.mkdir(parents=True, exist_ok=True)
        chart.write_text("feature: f\nslices:\n  S135: {fairway: LED}\n", encoding="utf-8")
        captain = self.load("captain")
        written: list = []
        captain.write = lambda feature, fairway, entry: written.append(entry)
        logs = captain.logs
        found = [logs.entry("claimed", fairway="LED", slice=one) for one in ("S120", "S135", "LED-careen")]
        self.assertEqual(captain.withdraw_uncharted("f", "LED", found), ["S120"])
        self.assertEqual([(e.kind, e.fields["slice"]) for e in written], [("withdrawn", "S120")])

    def test_with_no_chart_nothing_is_withdrawn(self) -> None:
        captain = self.load("captain")
        found = [captain.logs.entry("claimed", fairway="LED", slice="S120")]
        self.assertEqual(captain.withdraw_uncharted("f", "LED", found), [])


if __name__ == "__main__":
    unittest.main()
