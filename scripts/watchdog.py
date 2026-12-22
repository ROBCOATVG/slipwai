#!/usr/bin/env python3
"""Run a test command, and if it is still running after a deadline, say which test it was stuck in.

    python3 scripts/watchdog.py <minutes> -- make test TESTS="…"

A shard that hangs used to hold its job to the job's own limit, and a job cancelled at its limit keeps no
log: the run said only that a shard was cancelled, never which test. Under this the command's output passes
through as it is, and at the deadline the watchdog names the last test that started (`unittest -v` prints a
test's name before it runs it), asks every Python process of the command to print where each of its
threads is (on Linux and macOS, through `faulthandler`), stops the command, and fails the step itself, so
the job ends inside its limit and its log is kept.
"""
from __future__ import annotations

import contextlib
import os
import re
import signal
import subprocess
import sys
import threading
import time

#: Seconds the processes get to print their threads before they are stopped outright.
GRACE = 10.0
#: The status a timed-out command reports, as GNU `timeout` reports one.
TIMED_OUT = 124
STARTED = re.compile(r"\((test_\w+\.[\w.]+)\)")


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "--":
        print("usage: watchdog.py <minutes> -- <command> [args...]", file=sys.stderr)
        return 2
    try:
        deadline = float(argv[0]) * 60
    except ValueError:
        print("usage: watchdog.py <minutes> -- <command> [args...]", file=sys.stderr)
        return 2
    env = {**os.environ, "PYTHONFAULTHANDLER": "1", "PYTHONUNBUFFERED": "1"}
    apart: dict = (
        {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
        if os.name == "nt"
        else {"start_new_session": True}
    )
    child = subprocess.Popen(
        argv[2:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, **apart  # noqa: S603
    )
    last: list[str] = []

    def relay() -> None:
        """Pass the output on as it comes, not a line at a time: `unittest -v` ends a test's line only when
        the test ends, so the one that hangs is the one line that never completes."""
        assert child.stdout is not None
        tail = ""
        while chunk := os.read(child.stdout.fileno(), 65536):
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            tail = (tail + chunk.decode("utf-8", "replace"))[-4096:]
            names = STARTED.findall(tail)
            if names:
                last[:] = [names[-1]]

    reader = threading.Thread(target=relay, daemon=True)
    reader.start()
    try:
        return child.wait(timeout=deadline)
    except subprocess.TimeoutExpired:
        pass
    finally:
        if child.poll() is not None:
            reader.join(timeout=GRACE)
    stuck = last[0] if last else "none had started"
    minutes = f"{deadline / 60:g}"
    print(f"\n::error::Still running after {minutes} minutes. The last test to start was: {stuck}", flush=True)
    stop(child)
    reader.join(timeout=GRACE)
    print(f"::error::Stopped after {minutes} minutes in {stuck}", flush=True)
    return TIMED_OUT


def stop(child: subprocess.Popen) -> None:
    """Ask for every thread's place, give it a moment to print, then end the command and what it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True, check=False)  # noqa: S603, S607
        return
    group = os.getpgid(child.pid)
    os.killpg(group, signal.SIGABRT)
    end = time.monotonic() + GRACE
    while child.poll() is None and time.monotonic() < end:
        time.sleep(0.2)
    with contextlib.suppress(ProcessLookupError):
        os.killpg(group, signal.SIGKILL)
    child.wait()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
