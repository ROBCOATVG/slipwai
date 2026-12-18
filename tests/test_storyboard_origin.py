"""A storyboard's frames keep their origin, so a mock is styled behind a sign-in as it is without one.

A bare `sandbox` takes a frame's origin away. The framed page then asks for its stylesheet as a site of its own,
and a browser sends no cookie with that request. On a board with no sign-in nothing needs one and the mock
renders; on a hosted board every request does, the stylesheet is refused, and the person was shown unstyled
text and asked for a verdict on it. `sandbox="allow-same-origin"` keeps the origin and still withholds scripts,
forms, popups, navigation and downloads: the skill teaches it, and `existing.py --check` refuses the bare one.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401
from crossed_project import FURTHER, crossed, storyboard

ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "assets/toolkit"


def loaded(name: str, alias: str) -> Any:
    spec = importlib.util.spec_from_file_location(alias, TOOLKIT / "scripts/agents" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # Python 3.11's dataclasses look a module up by name
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


class FrameTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = crossed(Path(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.module = loaded("existing", "existing_origin")

    def framed(self, frame: str) -> list[str]:
        home = storyboard(self.root)
        board = home / "storyboard.html"
        board.write_text(board.read_text(encoding="utf-8") + frame, encoding="utf-8")
        return self.module.held(FURTHER, self.root)[0]

    def test_a_frame_sandboxed_without_its_origin_is_refused_with_the_way_out(self) -> None:
        for frame in ('<iframe data-surface="changed" sandbox src="feed.html#populated"></iframe>',
                      '<iframe sandbox="" src="feed.html"></iframe>',
                      "<IFRAME SANDBOX=allow-forms SRC=feed.html></IFRAME>"):
            with self.subTest(frame=frame):
                found = self.framed(frame)
                self.assertEqual(len(found), 1, found)
                self.assertIn("feed.html", found[0])
                self.assertIn("sandboxed without its origin", found[0])
                self.assertIn('sandbox="allow-same-origin"', found[0])

    def test_a_frame_that_keeps_its_origin_runs_scripts_or_has_no_sandbox_passes(self) -> None:
        for frame in ('<iframe data-surface="changed" sandbox="allow-same-origin" src="feed.html"></iframe>',
                      "<iframe sandbox='allow-same-origin' src='feed.html'></iframe>",
                      '<iframe title="Playable sandbox" sandbox="allow-scripts" src="../prototype.html"></iframe>',
                      '<iframe title="a sandbox, said in a title" src="feed.html"></iframe>'):
            with self.subTest(frame=frame):
                self.assertEqual(self.framed(frame), [])

    def test_the_command_refuses_it(self) -> None:
        self.framed('<iframe data-surface="new" sandbox src="alerts.html"></iframe>')
        err = io.StringIO()
        with mock.patch.object(self.module, "ROOT", self.root), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            self.assertEqual(self.module.main([FURTHER, "--check"]), 1)
        self.assertIn("the frame for alerts.html is sandboxed without its origin", err.getvalue())
        self.assertIn(f"Run: python3 scripts/agents/existing.py {FURTHER} --check", err.getvalue())


class SkillTest(unittest.TestCase):
    def test_the_skill_frames_with_the_origin_kept_and_says_why(self) -> None:
        skill = (TOOLKIT / "skills/storyboard/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn(" sandbox src=", skill, "an example the drawing copies must not take the origin away")
        self.assertIn('sandbox="allow-same-origin" src=', skill)
        said = " ".join(skill.split())
        self.assertIn('A static mock gets `sandbox="allow-same-origin"`, never a bare `sandbox`', said)
        self.assertIn("existing.py <feature> --check` refuses a static frame without it", said)


if __name__ == "__main__":
    unittest.main()
