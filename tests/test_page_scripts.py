"""Every page's script parses as JavaScript.

A page's script is a Python string, and a Python escape that is not a JavaScript one — a `\\n` that became
a real newline inside a quoted string — broke the Settings tab's every button on 2026-11-06 with nothing in
the suite to say so. Node reads each script the way a browser would; where there is no Node, this is skipped.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai import (
    adopt_page,
    attention,
    bridge_page,
    brief_page,
    captain_page,
    chandlery_page,
    console_page,
    feature_close,
    feature_scope,
    feature_swimlanes,
    fleet_page,
    landing_page,
    live_page,
    settings_page,
    storyboard_card,
    timeline_page,
    turn_cards,
    voyage_page,
)

SCRIPTS = {
    "adopt_page": adopt_page.SCRIPT, "attention": attention.SCRIPT, "bridge_page": bridge_page.SCRIPT,
    "brief_page": brief_page.SCRIPT,
    "captain_page": captain_page.SCRIPT, "chandlery_page": chandlery_page.SCRIPT, "console_page": console_page.SCRIPT,
    "fleet_page": fleet_page.SCRIPT, "landing_page": landing_page.SCRIPT,
    "live_page.window": live_page.WINDOW_SCRIPT, "settings_page": settings_page.SCRIPT,
    "storyboard_card": storyboard_card.SCRIPT,
    "timeline_page": timeline_page.SCRIPT, "turn_cards": turn_cards.SCRIPT, "voyage_page": voyage_page.SCRIPT,
    "voyage_page.model": voyage_page.MODEL_SCRIPT,
    "feature_scope": feature_scope.SCRIPT, "feature_swimlanes": feature_swimlanes.SCRIPT,
    "feature_close": feature_close.SCRIPT,
}


@unittest.skipUnless(shutil.which("node"), "no node on this machine to parse with")
class PageScriptsTest(unittest.TestCase):
    def test_every_page_script_parses(self) -> None:
        here = Path(tempfile.mkdtemp())
        for name, script in SCRIPTS.items():
            with self.subTest(name):
                file = here / f"{name}.js"
                file.write_text(script, encoding="utf-8")
                said = subprocess.run(["node", "--check", str(file)], capture_output=True, text=True, check=False)
                self.assertEqual(said.returncode, 0, f"{name}: {said.stderr[:400]}")

    def test_a_guarded_name_is_declared_hoisted(self) -> None:
        """`typeof name === 'function'` is how one block asks whether another has given it a function. A
        `const` is in its dead zone until its own line runs, and `typeof` on it throws rather than saying
        `undefined`: the Voyage's stage card asked for `drawTurn` that way on 2026-11-06, the throw ended
        the page's script there, and the console dock below it was never wired. A `function` is hoisted."""
        for name, script in SCRIPTS.items():
            for asked in set(re.findall(r"typeof (\w+) === 'function'", script)):
                with self.subTest(f"{name}: {asked}"):
                    self.assertIn(f"function {asked}(", script,
                                  f"{asked} is asked for before its line: declare it with `function`")

    def test_the_model_waits_for_a_viewer_drawn_in_a_hidden_tab(self) -> None:
        """In a hidden tab draw.io's viewer has no graph until the tab is shown and it says `render`. The
        model's script read the graph at once, threw on it, and the panel's controls were never wired until
        a reload landed on the Model tab (2026-12-01). A stub viewer here draws late, as the real one does."""
        stub = """
const listeners = {}, clicks = [];
const graph = {view: {scale: 1, translate: {x: 0, y: 0}, setTranslate(){}}, panningHandler: {},
  fit(){}, setPanning(on){ this.panned = on; }, zoomIn(){ this.zoomed = true; }, zoomOut(){}, zoomTo(){}};
globalThis.GraphViewer = function(){ this.addListener = (name, run) => { listeners[name] = run; }; };
globalThis.mxUtils = {parseXml: () => ({documentElement: null})};
globalThis.mxEvent = {addMouseWheelListener(){}, consume(){}};
const box = {dataset: {model: '{"xml": ""}'}, style: {}, offsetWidth: 0, textContent: '', addEventListener(){}};
const button = {dataset: {modelDo: 'in'}, addEventListener: (_, run) => clicks.push(run)};
globalThis.document = {getElementById: () => box, querySelectorAll: () => [button], addEventListener(){}};
"""
        check = """
if (!listeners.render) throw new Error('the script did not wait for the viewer to draw');
box.viewer.graph = graph; box.offsetWidth = 600; listeners.render();
clicks.forEach(run => run());
if (!graph.panned || !graph.zoomed) throw new Error('the controls were not wired once the viewer drew');
"""
        file = Path(tempfile.mkdtemp()) / "model.js"
        file.write_text(stub + voyage_page.MODEL_SCRIPT + check, encoding="utf-8")
        said = subprocess.run(["node", str(file)], capture_output=True, text=True, check=False)
        self.assertEqual(said.returncode, 0, said.stderr[:600])


if __name__ == "__main__":
    unittest.main()
