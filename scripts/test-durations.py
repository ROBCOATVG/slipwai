#!/usr/bin/env python3
"""Refresh `tests/fixtures/test-durations.json` from a CI run: `test-durations.py <run-id>`.

`scripts/test-shard.py` balances the gate's shards on what each test module took on each platform, and a
record nobody refreshes drifts: a month after the last one, modules written since weighed a guess and one
Windows shard ran four minutes longer than another. This reads the record off a finished `verify` run's
`gate` jobs instead of anyone timing modules by hand.

A module's seconds are the gaps between the timestamped lines of `unittest -v` while that module's tests
were printing, so they are the module's own time and none of the job's set-up. A module a run did not
reach (a failed or cancelled job) keeps the seconds the record already had for it.

It also records each platform's head start: what shard 0's checks that are not tests (lint, types,
structure, the installed command) cost over the other shards' set-up, which `test-shard.py` gives shard 0
fewer tests to make up for.

Needs `gh`, signed in to an account that can read the repository's Actions logs.
"""
from __future__ import annotations

import json
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DURATIONS = ROOT / "tests/fixtures/test-durations.json"
REPO = "ROBCOATVG/slipwai"
PLATFORMS = {"ubuntu": "linux", "macos": "darwin", "windows": "win32"}
STAMP = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z) ?(.*)")
MODULE = re.compile(r"\((test_\w+)\.")
JOB = re.compile(r"gate \((\w+)-latest, (\d+)\)")


def when(stamp: str) -> datetime:
    """A log or API timestamp, to the microsecond: logs carry seven decimals, which Python reads six of."""
    whole, _, fraction = stamp.rstrip("Z").partition(".")
    return datetime.fromisoformat(f"{whole}.{(fraction + '000000')[:6]}+00:00")


def module_seconds(log: str) -> dict[str, float]:
    """Each module's share of a job log: every gap between two timestamped lines goes to the module whose
    test was printing when the gap began."""
    took: dict[str, float] = defaultdict(float)
    current: str | None = None
    before: datetime | None = None
    for line in log.splitlines():
        found = STAMP.search(line)
        if not found:
            continue
        at, text = when(found.group(1)), found.group(2)
        if current and before:
            took[current] += (at - before).total_seconds()
        named = MODULE.search(text)
        if named:
            current = named.group(1)
        elif text.startswith("Ran ") and " test" in text:
            current = None
        before = at
    return dict(took)


def seconds(step: dict) -> float:
    return (when(step["completed_at"]) - when(step["started_at"])).total_seconds()


def head_starts(jobs: list[dict]) -> dict[str, float]:
    """What shard 0 spends outside its tests beyond what the other shards of its platform spend there."""
    outside: dict[str, dict[int, float]] = defaultdict(dict)
    for job in jobs:
        named = JOB.fullmatch(job["name"])
        if not named or job.get("conclusion") != "success":
            continue
        tests = [step for step in job["steps"] if "test-shard.py" in step["name"]]
        if tests:
            outside[PLATFORMS[named.group(1)]][int(named.group(2))] = seconds(job) - seconds(tests[0])
    return {
        platform: round(max(0.0, shards[0] - statistics.median(others)), 1)
        for platform, shards in outside.items()
        if 0 in shards and (others := [took for index, took in shards.items() if index != 0])
    }


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not argv[0].isdigit():
        print("usage: test-durations.py <run-id of a finished verify run>", file=sys.stderr)
        return 2
    run = argv[0]
    jobs = json.loads(gh("api", f"repos/{REPO}/actions/runs/{run}/jobs?per_page=100"))["jobs"]
    record = json.loads(DURATIONS.read_text(encoding="utf-8"))
    measured: dict[str, dict[str, float]] = defaultdict(dict)
    for job in jobs:
        named = JOB.fullmatch(job["name"])
        if named:
            log = gh("run", "view", "-R", REPO, "--job", str(job["id"]), "--log")
            measured[PLATFORMS[named.group(1)]].update(module_seconds(log))
    modules = {path.stem for path in (ROOT / "tests").glob("test_*.py")}
    for platform, took in measured.items():
        kept = {name: value for name, value in (record.get(platform) or {}).items() if name in modules}
        kept.update({name: round(value, 1) for name, value in took.items() if name in modules})
        record[platform] = dict(sorted(kept.items()))
    record["_head_start"] = {**record.get("_head_start", {}), **head_starts(jobs)}
    started = min((job["started_at"] for job in jobs if job.get("started_at")), default="")[:10]
    record["_"] = (
        f"Seconds each test module took in CI run {run} ({started}), per platform, read off the job logs' "
        "timestamps by scripts/test-durations.py; `_head_start` is what shard 0's other checks cost. "
        "scripts/test-shard.py balances on these; refresh them when the shards drift apart."
    )
    DURATIONS.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for platform, took in sorted(measured.items()):
        print(f"{platform}: {len(took)} modules, {sum(took.values()) / 60:.1f} minutes of tests")
    print(f"head start: {record['_head_start']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
