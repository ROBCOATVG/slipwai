"""Feedback a person confirmed about merged work reaches the chart with nobody pressing anything.

One project's three confirmed items were sent to the captain of a stream that had finished. No captain was
running to read them, a captain can chart nothing, and the board said each had been handed on.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT

CHART = "v: 1\nfeature: ordering\nfairways:\n  ORD:\n    context: ordering\nslices:\n  L01:\n    fairway: ORD\n"
CHARTED = CHART + "  L02:\n    fairway: ORD\n    feature: ordering\n    intake: closing-date\n"
#: A stage's script, standing in: it does what the stage is for and says so.
STAGE = "import pathlib, sys\nroot = pathlib.Path(__file__).resolve().parents[2]\n{does}\nprint('{name} done')\n"


class MoreWorkTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(TOOLKIT_ROOT / "scripts/agents", self.root / "scripts/agents")
        (self.root / "project.json").write_text(json.dumps({"layout": {"delivery": "."}}), encoding="utf-8")
        (self.root / "specs/ordering").mkdir(parents=True)
        (self.root / "specs/ordering/spec.md").write_text("# Ordering\n", encoding="utf-8")
        (self.root / "specs/ordering/chart.yaml").write_text(CHART, encoding="utf-8")
        self.idea("closing-date", feedback="0001")
        self.stage("model.py", "sys.exit(2)")
        self.stage("launch.py", f"(root / 'specs/ordering/chart.yaml').write_text({CHARTED!r}, encoding='utf-8')")
        self.more = self.load()

    def idea(self, slug: str, feedback: str = "") -> None:
        folder = self.root / "docs/intake" / slug
        folder.mkdir(parents=True)
        (folder / "brief.md").write_text("# Closing shows the wrong date\n", encoding="utf-8")
        (folder / "extends").write_text("ordering\n", encoding="utf-8")
        if feedback:
            (folder / "feedback").write_text(f"{feedback}\n", encoding="utf-8")

    def stage(self, script: str, does: str) -> None:
        (self.root / "scripts/agents" / script).write_text(STAGE.format(does=does, name=script), encoding="utf-8")

    def load(self) -> Any:
        agents = self.root / "scripts/agents"
        held = [name for name in sys.modules if name in ("harness", "logs", "feature_stages", "landing", "fleet")]
        saved = {name: sys.modules.pop(name) for name in held}
        self.addCleanup(sys.modules.update, saved)
        sys.path.insert(0, str(agents))
        self.addCleanup(sys.path.remove, str(agents))
        spec = importlib.util.spec_from_file_location("more_work_under_test", agents / "more_work.py")
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_an_idea_from_confirmed_feedback_is_due_and_one_a_person_ingested_is_theirs(self) -> None:
        self.assertEqual(self.more.due(), ("ordering", "closing-date", "carry"))
        (self.root / "docs/intake/closing-date/feedback").unlink()
        self.assertEqual(self.more.waiting(), [])
        self.assertEqual(self.more.due(), ("", "", ""))

    def test_it_is_carried_to_the_chart_and_then_waits_for_nothing(self) -> None:
        self.assertEqual(self.more.carry(), 0)
        self.assertEqual(self.more.start(), "")
        self.assertEqual(self.more.state()["closing-date"]["at"], "charted", "no fleet: the chart is here")
        self.assertEqual(self.more.waiting(), [], "the chart holds its slice")

    def test_what_a_person_keeps_uncommitted_here_is_put_back_after_a_stage_took_it(self) -> None:
        """A launch session committed two of a person's three feedback records with its chart. They left the
        checkout with the branch, and the board listed one."""
        record = self.root / "docs/feedback/0002-bigger-buttons.md"
        record.parent.mkdir(parents=True)
        record.write_text("---\nby: person\n---\nBigger buttons.\n", encoding="utf-8")
        self.idea("later-idea", feedback="0002")
        self.stage("launch.py", f"(root / 'specs/ordering/chart.yaml').write_text({CHARTED!r}, encoding='utf-8')\n"
                                "import shutil\n(root / 'docs/feedback/0002-bigger-buttons.md').unlink()\n"
                                "shutil.rmtree(root / 'docs/intake/later-idea')")
        self.assertEqual(self.more.carry(), 0)
        self.assertIn("Bigger buttons.", record.read_text(encoding="utf-8"))
        self.assertTrue((self.root / "docs/intake/later-idea/feedback").is_file(), "the idea still waiting")

    def handed_on(self, slug: str = "closing-date") -> None:
        """As a fleet leaves it: the idea's folder gone with its chart onto a branch the harbourmaster has."""
        shutil.rmtree(self.root / "docs/intake" / slug)
        self.more.note(slug, tries=1, feature="ordering", at="landing", branch=f"launch/{slug}",
                       handed="2026-12-14T14:21:00Z")

    def harbour(self, kind: str, **fields: str) -> Any:
        return mock.patch.object(self.more.logs, "harbour_fold", return_value=[
            SimpleNamespace(kind=kind, t="2026-12-14T14:22:10Z", fields={"branch": "launch/closing-date", **fields})])

    def test_the_next_idea_waits_until_the_one_before_it_is_on_trunk(self) -> None:
        """Two modelled side by side took the same slice ids."""
        self.idea("later-idea", feedback="0002")
        self.handed_on()
        with mock.patch.object(self.more.logs, "harbour_fold", return_value=[]):
            self.assertEqual(self.more.due(), ("", "", ""))
        with self.harbour("landed", commit="abc"):
            self.assertEqual(self.more.due(), ("ordering", "later-idea", "carry"))
        self.assertEqual(self.more.state()["closing-date"]["at"], "charted")

    def test_a_chart_trunk_s_gate_refused_is_mended_on_its_branch_and_not_lost(self) -> None:
        """Its folder had gone onto the branch with its chart, so nothing here listed it any more."""
        self.handed_on()
        with self.harbour("land-refused", why="make: *** [check-surfaces] Error 1"):
            self.assertEqual(self.more.due(), ("ordering", "closing-date", "repair"))
            self.assertEqual(self.more.waiting(), ["closing-date"], "still owed, though its folder is not here")
        said = self.more.state()["closing-date"]
        self.assertEqual(said["at"], "refused")
        self.assertIn("check-surfaces", said["why"])
        self.assertIn("{why}", self.more.REPAIR)

    def test_one_that_keeps_failing_is_left_for_a_person_with_why_and_never_dropped(self) -> None:
        self.stage("launch.py", "print('the session ended without a split'); sys.exit(1)")
        for _ in range(self.more.TRIES):
            self.assertEqual(self.more.due(), ("ordering", "closing-date", "carry"))
            self.assertEqual(self.more.carry(), 1)
        self.assertEqual(self.more.due(), ("", "", ""), "its tries are spent")
        said = self.more.state()["closing-date"]
        self.assertEqual(said["tries"], self.more.TRIES)
        self.assertIn("the session ended without a split", said["why"])
        self.assertEqual(self.more.waiting(), ["closing-date"], "still owed")
        with mock.patch.object(self.more, "start", return_value=""):
            self.more.main(["--again", "closing-date"])
        self.assertEqual(self.more.state()["closing-date"]["tries"], 0)

    def test_plan_it_again_on_a_refused_chart_sends_the_chart_back_to_the_gate_and_no_session(self) -> None:
        """One idea was asked for again and spent within minutes: its reason had been wiped, so three sessions
        were sent to mend a chart with nothing said to be wrong with it."""
        self.handed_on()
        with self.harbour("land-refused", why="make: *** [test] Error 1"):
            self.assertEqual(self.more.due()[2], "repair")
        handed: list[str] = []

        def hand_on(branch: str, message: str) -> str:
            handed.append(branch)
            return "queued again"
        landing = SimpleNamespace(git=lambda *argv: SimpleNamespace(returncode=0, stdout="", stderr=""),
                                  hand_on=hand_on)
        with mock.patch.dict(sys.modules, {"landing": landing}), \
                mock.patch.object(self.more, "session", side_effect=AssertionError("no session is sent")):
            said = self.more.again("closing-date")
        self.assertIn("queued again", said)
        self.assertEqual(handed, [self.more.state()["closing-date"]["branch"]])
        kept = self.more.state()["closing-date"]
        self.assertEqual((kept["at"], kept["tries"], kept["why"]), (self.more.LANDING, 0, ""))
        self.assertEqual(self.more.due(), ("", "", ""), "the gate's answer is waited for")


class StageStartsNoOtherTest(unittest.TestCase):
    """One launch session asked `launch.py --help` what it takes. The script took `--help` for the fleet's
    flags and launched: a second session, which asked the same, and a third inside that."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(TOOLKIT_ROOT / "scripts/agents", self.root / "scripts/agents")
        (self.root / "project.json").write_text(json.dumps({"profile": "event-modelling"}), encoding="utf-8")
        (self.root / "specs/ordering").mkdir(parents=True)
        (self.root / "specs/ordering/spec.md").write_text("# Ordering\n", encoding="utf-8")

    def run_stage(self, script: str, *argv: str, stage: str = "") -> subprocess.CompletedProcess[str]:
        clean = {key: value for key, value in os.environ.items() if key != "SLIPWAI_STAGE"}
        return subprocess.run([sys.executable, str(self.root / "scripts/agents" / script), *argv], cwd=self.root,
                              capture_output=True, text=True, check=False, timeout=60,
                              env={**clean, **({"SLIPWAI_STAGE": stage} if stage else {})})

    def test_help_says_what_the_script_is_and_starts_nothing(self) -> None:
        for script in ("launch.py", "model.py"):
            done = self.run_stage(script, "--help")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("scripts/agents/" + script, done.stdout)
            self.assertNotIn("+ ", done.stdout, "no session was started")

    def test_the_stage_s_own_session_cannot_start_the_stage(self) -> None:
        for script, stage in (("launch.py", "launch"), ("model.py", "model")):
            done = self.run_stage(script, stage=stage)
            self.assertEqual(done.returncode, 2, done.stdout)
            self.assertIn("starts no other", done.stderr)


if __name__ == "__main__":
    unittest.main()
