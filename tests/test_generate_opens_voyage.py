"""Where the run is watched after a generate: this window goes there by itself."""
from __future__ import annotations

import unittest

import checkout_packages  # noqa: F401

from slipwai import interview_form


class GenerateOpensVoyageTest(unittest.TestCase):
    def test_the_window_goes_to_the_voyage_once_the_project_is_made(self) -> None:
        """A browser lets a page open a tab for a few seconds after the click that asked. A generate takes longer,
        so the voyage's tab was refused every time and a link was left to press: this window goes itself."""
        script = interview_form.SCRIPT
        self.assertIn("location.assign('/voyage?look=' + encodeURIComponent(receipt.root));", script)
        self.assertNotIn("window.open", script)
        self.assertLess(script.index("if (!answer.ok) { said.className = 'said bad'; return; }"),
                        script.index("location.assign("), "one that was refused stays where its reason is")


if __name__ == "__main__":
    unittest.main()
