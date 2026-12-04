"""`/streams`: every stream side by side, read off the chart, the claims and the deck logs, changing nothing.

A person sailing manda by hand asked for the streams at once and had `/claim`, a hundred and twenty-nine
lines of `/clearance` and the deck logs to put together. What is held here: a stream's slices are said by
where they are, the merged ones counted rather than listed; what a stream waits on a person for comes first;
a chart that cannot be read in time is said as that, never as streams with nothing in them.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

SCRIPT = Path(__file__).resolve().parents[1] / "assets/toolkit/scripts/agents/streams.py"
_spec = importlib.util.spec_from_file_location("streams_script", SCRIPT)
assert _spec is not None and _spec.loader is not None
streams = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(streams)

NOW = datetime(2026, 12, 4, 14, 0, 0, tzinfo=UTC)

READ = {"v": 1, "feature": "001-pir", "fairways": ["intake", "modelling"], "slots": 2, "held": "",
        "numbers": {"boilers": 3, "running": 1, "slots": 2},
        "states": {
            "S1": {"state": "done", "why": "merged at aaa", "fairway": "intake", "feature": "001-pir"},
            "S2": {"state": "done", "why": "merged at bbb", "fairway": "intake", "feature": "001-pir"},
            "S135": {"state": "running", "why": "claimed; implementing", "fairway": "modelling", "feature": "004-io"},
            "S146": {"state": "waiting", "why": "steers by DecisionRecorded", "fairway": "modelling",
                     "feature": "004-io"},
            "S147": {"state": "start", "why": "every mark it steers by is set", "fairway": "modelling",
                     "feature": "004-io"},
            "S10": {"state": "done", "why": "merged at ccc", "fairway": "modelling", "feature": "001-pir"}}}


def owes(**more: object) -> dict:
    return {"parks": [], "unread": 0, "unreviewed": 0, "last": {}, **more}


class StreamsTest(unittest.TestCase):
    def overview(self, only: str = "", read: dict | None = None, owed: dict | None = None) -> dict:
        with mock.patch.object(streams, "positions", return_value=read or READ), \
                mock.patch.object(streams, "holders", return_value={"intake": "", "modelling": "laptop since t"}), \
                mock.patch.object(streams, "owing", side_effect=lambda fairway: (owed or {}).get(fairway, owes())):
            return streams.overview(only)

    def test_each_stream_has_its_slices_by_where_they_are_and_its_merged_counted(self) -> None:
        found = self.overview()
        modelling = next(one for one in found["streams"] if one["fairway"] == "modelling")
        self.assertEqual([row["slice"] for row in modelling["open"]], ["S135", "S147", "S146"],
                         "running, then may start, then waiting")
        self.assertEqual(modelling["features"], [{"feature": "001-pir", "done": 1, "total": 1},
                                                 {"feature": "004-io", "done": 0, "total": 3}])
        self.assertEqual(modelling["held_by"], "laptop since t")
        intake = next(one for one in found["streams"] if one["fairway"] == "intake")
        self.assertEqual(intake["open"], [], "merged slices are counted, not listed")

    def test_said_is_a_block_a_feature_with_each_stream_s_share_under_it(self) -> None:
        """Asked for by the person reading manda's: the streams separated by feature."""
        text = "\n".join(streams.said(self.overview(), NOW))
        self.assertIn("2 stream(s) across 2 feature(s)", text)
        self.assertIn("001-pir — finished · 3/3 merged (intake 2, modelling 1)", text,
                      "a finished feature is one line")
        block = text[text.index("004-io — working · 0/3 merged · 3 to go"):text.index("\nstreams\n")]
        self.assertIn("  modelling  0/3 · 3 to go", block)
        self.assertLess(block.index("running"), block.index("may start"))
        self.assertLess(block.index("may start"), block.index("waiting"))
        self.assertNotIn("intake", block, "a stream with no slices in the feature is not under it")

    def test_what_a_stream_owes_comes_under_the_streams_after_the_features(self) -> None:
        park = {"why": "S118 used every run it is allowed", "slice": "S118", "minutes": 40}
        text = "\n".join(streams.said(self.overview(owed={"modelling": owes(
            parks=[park], unreviewed=3, last={"t": "2026-12-04T13:58:00Z", "kind": "dispatched", "slice": "S135"})}),
            NOW))
        tail = text[text.index("\nstreams\n"):]
        self.assertIn("  intake    — finished · held by nobody", tail)
        self.assertIn("  modelling — waiting on you · held by laptop since t · last line 2m ago (dispatched S135) · "
                      "3 decision(s) nobody has read", tail)
        self.assertIn("    waiting on you 40m · S118: S118 used every run", tail)

    def test_a_stream_with_nothing_running_and_nothing_to_start_is_blocked(self) -> None:
        read = json.loads(json.dumps(READ))
        read["states"]["S135"]["state"] = "waiting"
        read["states"]["S147"]["state"] = "queued"
        text = "\n".join(streams.said(self.overview(read=read), NOW))
        self.assertIn("004-io — blocked", text)
        self.assertIn("  modelling — blocked", text)

    def test_a_feature_is_asked_for_by_name_or_number(self) -> None:
        for named in ("004-io", "004"):
            found = self.overview(named)
            self.assertEqual([one["fairway"] for one in found["streams"]], ["modelling"], named)
            self.assertEqual({row["feature"] for row in found["streams"][0]["open"]}, {"004-io"})

    def test_one_stream_asked_for_by_name_and_a_name_the_chart_has_not_got(self) -> None:
        self.assertEqual([one["fairway"] for one in self.overview("modelling")["streams"]], ["modelling"])
        self.assertIn("no stream or feature called billing: the chart has streams intake, modelling and features "
                      "001-pir, 004-io", self.overview("billing")["error"])

    def test_a_chart_that_cannot_be_read_in_time_is_said_and_never_drawn_as_empty_streams(self) -> None:
        with mock.patch.object(streams.subprocess, "run",
                               side_effect=subprocess.TimeoutExpired("clearance.py", streams.LIMIT)):
            found = streams.overview()
        self.assertNotIn("streams", found)
        self.assertIn("too busy to answer", found["error"])
        self.assertTrue(streams.said(found)[0].startswith("streams: the chart could not be read"))

    def test_main_prints_json_for_a_program_and_fails_on_an_error(self) -> None:
        with mock.patch.object(streams, "overview", return_value={"error": "no chart"}), \
                mock.patch("builtins.print") as printed:
            self.assertEqual(streams.main(["--json"]), 1)
        self.assertEqual(json.loads(printed.call_args.args[0]), {"error": "no chart"})


@unittest.skipIf(sys.platform == "win32", "runs the script as a generated project would, under a POSIX shell")
class CommandTest(unittest.TestCase):
    def test_the_command_runs_the_script_and_reads_it_back(self) -> None:
        page = (SCRIPT.parents[2] / "commands/streams.md").read_text(encoding="utf-8")
        self.assertIn("python3 scripts/agents/streams.py", page)
        self.assertIn("in a fenced block", page)
        self.assertIn("Never report the streams as empty or finished", page)

    def test_every_generated_project_carries_it(self) -> None:
        from slipwai.project.commands import BASE_COMMANDS
        self.assertIn("streams", BASE_COMMANDS)


if __name__ == "__main__":
    unittest.main()
