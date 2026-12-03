"""A stop asked of the harbourmaster is not something a pass can catch and carry on from.

`fleet stop` signals it wherever its pass happens to be, and its pass guards each part with `except
Exception` so one fault never costs the rest. While the stop was an `Exception` too, one that landed inside
such a guard was reported as that part's fault and forgotten: on manda the harbourmaster stayed up and lit
the captains again a minute after they had stopped.
"""
from __future__ import annotations

import ast
import unittest

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT

SOURCE = TOOLKIT_ROOT / "scripts/agents/harbourmaster.py"


class StopIsNotAFaultTest(unittest.TestCase):
    def test_the_stop_is_raised_as_something_no_except_exception_catches(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        stopping = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Stopping")
        self.assertEqual([ast.unparse(base) for base in stopping.bases], ["BaseException"])

    def test_the_main_loop_still_catches_it_to_see_the_captains_off(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
        caught = [ast.unparse(handler.type) for node in ast.walk(main) if isinstance(node, ast.Try)
                  for handler in node.handlers if handler.type is not None]
        self.assertIn("Stopping", caught)


if __name__ == "__main__":
    unittest.main()
