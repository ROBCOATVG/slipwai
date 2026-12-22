"""The shard watchdog: a test command that hangs is stopped inside the job's limit, and says where it hung.

What is proved: a command that finishes is passed through with its own output and status; one that runs
past the deadline fails with GNU `timeout`'s status and names the last test `unittest -v` started; on
Linux and macOS its threads' places are printed before it is stopped; and a call without a deadline and a
`--` is a usage line.
"""
from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WATCHDOG = ROOT / "scripts/watchdog.py"
HANGS = (
    "import sys, time\n"
    "print('test_quick (test_demo.DemoTest.test_quick) ... ok', file=sys.stderr, flush=True)\n"
    "print('test_waits (test_demo.DemoTest.test_waits) ... ', end='', file=sys.stderr, flush=True)\n"
    "time.sleep(120)\n"
)


def watch(minutes: str, *command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(WATCHDOG), minutes, "--", *command],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False,
    )


class WatchdogTest(unittest.TestCase):
    def test_a_command_that_finishes_keeps_its_output_and_status(self) -> None:
        done = watch("1", sys.executable, "-c", "print('all well'); raise SystemExit(3)")
        self.assertEqual(done.returncode, 3)
        self.assertIn("all well", done.stdout)

    def test_a_hang_is_stopped_and_names_the_test_it_was_in(self) -> None:
        done = watch("0.05", sys.executable, "-c", HANGS)
        self.assertEqual(done.returncode, 124)
        self.assertIn("The last test to start was: test_demo.DemoTest.test_waits", done.stdout)
        if os.name != "nt":
            self.assertIn('File "<string>", line 4', done.stdout)

    def test_a_call_without_a_deadline_is_a_usage_line(self) -> None:
        done = watch("soon", "true")
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage", done.stderr)


if __name__ == "__main__":
    unittest.main()
