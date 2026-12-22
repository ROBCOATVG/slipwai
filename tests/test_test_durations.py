"""Reading a CI job log into each test module's seconds, for the record the gate's shards balance on.

What is proved: every gap between two timestamped lines goes to the module whose test was printing when
it began, a docstring line between a test's name and its result stays with that test's module, and what
comes after `Ran N tests` (the job's own steps) is nobody's.
"""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("test_durations_script", ROOT / "scripts/test-durations.py")
assert _spec is not None and _spec.loader is not None
durations = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(durations)

LOG = """\
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:28:40.0000000Z Run python -m unittest -v
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:28:48.0000000Z test_one (test_alpha.T.test_one) ... ok
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:28:50.5000000Z test_two (test_alpha.T.test_two)
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:28:51.0000000Z A docstring of the test. ... ok
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:28:52.0000000Z test_three (test_beta.T.test_three) ... ok
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:28:59.0000000Z Ran 3 tests in 11.000s
gate (windows-latest, 2)\tUNKNOWN STEP\t2026-12-21T17:29:30.0000000Z OK
"""


class DurationsTest(unittest.TestCase):
    def test_each_module_gets_the_time_its_tests_were_printing(self) -> None:
        took = durations.module_seconds(LOG)
        self.assertEqual(took, {"test_alpha": 4.0, "test_beta": 7.0})


if __name__ == "__main__":
    unittest.main()
