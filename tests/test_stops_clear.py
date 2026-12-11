"""Stops that waited for a person on something the fleet could see for itself.

poop-acheivment-chart, 2026-12-09 to 11: five streams stood still for a day and a half. Two slices waited on a
third that had merged, two had committed only records after their evidence, one was run again from the top
after a red trunk and spent its last run, one was refused by a push that failed once, and three streams stood
behind a slice asking a person to accept an ADR nobody on a run may accept.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import checkout_packages  # noqa: F401
from captain_fixture import CHART
from harbourmaster_fixture import MergeFixture
from test_ids import ROOT, ids_module
from test_seed_demo_same_head import commit, demo, evidence, git, seeded

from slipwai import logs
from slipwai.assets import TOOLKIT_ROOT
from slipwai.need_owner import MERGE, whose

PLAIN = "The several-signatories screen cannot be tried, because the staff list has only two people."


class MergedNeedTest(MergeFixture):
    """A need that is another slice's merge is met when that slice merges, whichever stream merged it."""

    PARKED = "2026-12-09T19:30:05Z"
    NEED = {"what": "BIL-01 merged to trunk; then retry ORD-02", "by": "fleet",
            "check": {"kind": "merged", "slice": "BIL-01"}, "plain": "It waits for other work to merge."}

    def cleared(self) -> list[str]:
        return [str(e.fields["what"]) for e in self.harbour() if e.kind == "cleared"]

    def test_it_stands_while_the_slice_it_names_has_not_merged(self) -> None:
        self.deck("ordering", "ORD", logs.entry("parked", fairway="ORD", slice="ORD-02", why="ORD-02: waits",
                                                cause="gate", needs=[self.NEED], t=self.PARKED))
        self.run_once()
        self.assertEqual(self.cleared(), [])

    def test_it_is_met_by_another_stream_s_merge_and_the_park_clears(self) -> None:
        self.deck("ordering", "ORD", logs.entry("parked", fairway="ORD", slice="ORD-02", why="ORD-02: waits",
                                                cause="gate", needs=[self.NEED], t=self.PARKED))
        path = logs.harbour_path(self.root, logs.machine())
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(logs.entry("granted", harbour=True, fairway="BIL", request="merge-BIL-01", what="merge",
                                   slice="BIL-01", commit="abc1234").line(), encoding="utf-8")
        self.run_once()
        met = [str(e.fields["how"]) for e in self.harbour() if e.kind == "need-met"]
        self.assertEqual(met, ["BIL-01 has merged"])
        self.assertEqual(self.cleared(), ["needs met: 1 of 1"])

    def test_the_board_says_the_fleet_acts_on_it(self) -> None:
        who, why = whose(self.NEED, False, False)
        self.assertEqual(who, MERGE)
        self.assertIn("BIL-01", why)

    def test_a_merged_check_that_names_no_slice_is_unreadable(self) -> None:
        with self.assertRaises(logs.Unreadable):
            logs.entry("parked", fairway="ORD", why="x",
                       needs=[{"what": "y", "by": "fleet", "check": {"kind": "merged"}}])


class RecordsAfterEvidenceTest(unittest.TestCase):
    """QST23 and QST32 committed the event model and the design guide after an accepted demo and a green seed."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        git(self.root, "init", "--quiet", "--initial-branch=main")
        self.built = commit(self.root, {"apps/chart/src/quest.ts": "export const quest = 1;\n"}, "built")

    def standing(self, head: str) -> Any:
        return evidence.standing([demo(self.built), seeded(self.built)], "ORD-01", head, self.root)

    def test_a_commit_to_the_docs_alone_leaves_the_demo_and_the_seed_standing(self) -> None:
        head = commit(self.root, {"docs/event-model/model.yaml": "implemented: true\n",
                                  "docs/design.md": "## Celebration screen\n"}, "model block marked built")
        found = self.standing(head)
        self.assertEqual((found.verdict, found.seeded, found.stale), ("accepted", True, ()))

    def test_a_commit_to_the_code_still_makes_both_stale(self) -> None:
        head = commit(self.root, {"apps/chart/src/quest.ts": "export const quest = 2;\n"}, "changed")
        found = self.standing(head)
        self.assertEqual((found.verdict, found.seeded, found.stale), ("", False, ("demo", "seeded")))


class AdrNumberTest(unittest.TestCase):
    """Trunk came to hold two 0004s and two 0007s, each berth taking the next after the last it could see."""

    def setUp(self) -> None:
        self.tree = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tree, True)
        (self.tree / "scripts/agents").mkdir(parents=True)
        for name in ("ids.py", "logs.py"):
            shutil.copy(ROOT / "assets/toolkit/scripts/agents" / name, self.tree / "scripts/agents" / name)
        (self.tree / "project.json").write_text("{}", encoding="utf-8")
        git(self.tree, "init", "--quiet", "--initial-branch=main")
        commit(self.tree, {"docs/adr/0001-record-architecture-decisions.md": "# 0001\n",
                           "docs/adr/0004-the-store.md": "# 0004\n"}, "trunk")
        git(self.tree, "checkout", "--quiet", "-b", "slice/FAM15")
        commit(self.tree, {"docs/adr/0005-the-device-entry.md": "# 0005\n"}, "FAM15 proposes one")
        git(self.tree, "checkout", "--quiet", "main")
        self.ids = ids_module(self.tree)

    def test_a_number_on_a_sibling_s_branch_is_not_handed_out_again(self) -> None:
        self.assertEqual(self.ids.reserve(1, "QST26", "adr"), ["0006"])

    def test_two_reservations_never_share_a_number_and_decisions_are_counted_apart(self) -> None:
        first, second = self.ids.reserve(1, "QST26", "adr"), self.ids.reserve(2, "LOG7", "adr")
        self.assertEqual(first + second, ["0006", "0007", "0008"])
        self.assertEqual(self.ids.reserve(1, "QST26"), ["D1"])

    def test_the_command_prints_the_number(self) -> None:
        ids = str(self.tree / "scripts/agents/ids.py")
        done = subprocess.run([sys.executable, ids, "reserve", "adr", "1", "QST26"],
                              capture_output=True, text=True, cwd=self.tree, check=False)
        self.assertEqual(done.stdout.strip(), "0006", done.stderr)


class AdrAcceptanceTest(unittest.TestCase):
    """FAM15 handed back *ADR 0005 is Proposed: accept or reject it*, and three streams waited three days."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(TOOLKIT_ROOT / "scripts/agents", self.root / "scripts/agents")
        (self.root / "project.json").write_text(json.dumps({"layout": {"delivery": "."}}), encoding="utf-8")
        (self.root / "specs/ordering").mkdir(parents=True)
        (self.root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        self.log = logs.deck_path(self.root, "ordering", "ORD")
        self.log.parent.mkdir(parents=True)
        self.log.write_text(logs.entry("claimed", fairway="ORD", slice="ORD-01").line(), encoding="utf-8")

    def tell(self, *argv: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.root / "scripts/agents/fleet.py"), "tell", "ORD", *argv],
                              capture_output=True, text=True, cwd=self.root, check=False)

    def lines(self, kind: str) -> list[logs.Entry]:
        return [e for e in logs.fold(self.log.read_text(encoding="utf-8").splitlines()) if e.kind == kind]

    def test_a_need_that_asks_for_an_adr_to_be_accepted_is_refused_and_says_what_to_do(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need",
                         "ADR 0005 (the installed app reaches the service through an in-process device entry) is "
                         "Proposed: accept or reject it", "--plain", PLAIN, "--check", "decide", "handed back")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("stays `Proposed`", done.stderr)
        self.assertEqual(self.lines("told") + self.lines("question"), [])

    def test_a_need_that_only_cites_an_accepted_adr_is_taken(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "the accepted ADR 0002 names the store; add the dependency",
                         "--plain", PLAIN, "--check", "text:package.json:better-sqlite3", "handed back")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_need_may_wait_on_another_slice_s_merge(self) -> None:
        done = self.tell("--slice", "ORD-01", "--need", "ORD-02 on trunk", "--plain", PLAIN, "--check",
                         "merged:ORD-02", "handed back")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.lines("told")[-1].fields["needs"][0]["check"], {"kind": "merged", "slice": "ORD-02"})


if __name__ == "__main__":
    unittest.main()
