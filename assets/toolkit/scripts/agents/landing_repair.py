#!/usr/bin/env python3
"""A stage's branch that trunk's gate refused is mended and handed on again, with nobody pressing.

A stage's work — an assessment, a draft, a chart — is committed on a branch and queued for the harbourmaster,
which lands it through the full gate or refuses it once, with why (`landing.py`, `harbourmaster.landings`).
A refusal ended there. One project's second feature was assessed, its branch refused because one rendered
file was not what its records render to, and nothing looked again: the feature existed on that branch and
nowhere else, the project's folder went back to one feature, and its owner noticed when a control vanished
from the board. The mend was one `make` target the gate itself had named.

So each pass, where a refused branch is waiting and none is being mended, the harbourmaster starts this:

1. **What the gate named.** Where the refusal says `Run: make <target>` and the target only renders files
   from their sources, it is run in a worktree of the branch and the result committed. No session.
2. **Otherwise a session**, in that worktree, told what the gate said and held to what the branch added.
3. **Handed on again** (`landing.hand_on`), to the same gate. A branch is tried `TRIES` times and then left,
   with why, for a person: the board lists it with *Land it again*.

A branch that charts more work from feedback is `more_work.py`'s, which mends its own, and is not taken here.

    python3 scripts/agents/landing_repair.py           # start the next one in the background, if one is due
    python3 scripts/agents/landing_repair.py --run     # mend the next one here, to its end
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import harness  # noqa: E402
import logs  # noqa: E402 — it owns where the run's state lives

ROOT = harness.ROOT
#: How many times one branch is mended before it is left for a person.
TRIES = 2
#: A stage's own branch, as the landing queue takes them.
BRANCH = re.compile(r"^(?:triage|assess|draft|launch|stage)/[A-Za-z0-9][\w.,-]*$")
#: What a gate says when a rendered file is stale, and the targets that only render: run without a session.
NAMED = re.compile(r"\bRun: make ([a-z][a-z-]*)")
RENDERS = ("decisions", "chart", "fairways", "render")
#: What the session that mends a refused branch is asked.
REPAIR = (
    "This worktree is on {branch}: the work of a {kind} stage of this project, committed beside trunk. The "
    "harbourmaster ran the full gate on it rebased onto trunk and refused to land it: {why} Run the check the "
    "refusal names to see it fail. Change what this branch added until that check passes. Never edit a gate or "
    "a script, never change anything that was on trunk before this branch, and change nothing this branch did "
    "not add or amend. Where the only way through is something a person has to draw, approve or decide, say "
    "exactly what in your last line and commit nothing. Otherwise commit on this branch and stop: do not push, "
    "land or start anything else."
)


def home() -> Path:
    return logs.run_dir(ROOT)


def state_path() -> Path:
    return home() / "landing-repair.json"


def pid_path() -> Path:
    return home() / "landing-repair.pid"


def state() -> dict:
    try:
        held = json.loads(state_path().read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def note(branch: str, **said: object) -> None:
    held = state()
    held[branch] = {**held.get(branch, {}), **said, "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    state_path().parent.mkdir(parents=True, exist_ok=True)
    state_path().write_text(json.dumps(held, indent=1) + "\n", encoding="utf-8")


def git(*argv: str, where: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *argv], cwd=where or ROOT, capture_output=True, text=True, check=False)


def refused() -> dict[str, dict[str, str]]:
    """Each branch the harbour log last said it refused, with why and when: one landed since is not one."""
    last: dict[str, logs.Entry] = {}
    place = home() / "logs/harbour"
    for path in sorted(place.glob("*.jsonl")) if place.is_dir() else []:
        try:
            lines = logs.fold(path.read_text(encoding="utf-8").splitlines(), harbour=True)
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        for one in lines:
            if one.kind in ("landed", "land-refused"):
                branch = str(one.fields.get("branch", ""))
                if branch not in last or one.t >= last[branch].t:
                    last[branch] = one
    return {branch: {"why": str(one.fields.get("why", "")), "t": one.t}
            for branch, one in last.items() if one.kind == "land-refused" and BRANCH.match(branch)}


def theirs() -> set[str]:
    """The branches `more_work.py` carries, which it mends itself."""
    try:
        held = json.loads((home() / "more-work.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return set()
    return {str(said.get("branch")) for said in held.values() if isinstance(said, dict) and said.get("branch")} \
        if isinstance(held, dict) else set()


def due() -> tuple[str, str]:
    """(the branch, why it was refused) to mend now, or two empty strings: nothing refused, its tries spent,
    one handed on and not yet answered, or a branch that is no longer there."""
    held, taken = state(), theirs()
    for branch, said in sorted(refused().items(), key=lambda pair: pair[1]["t"]):
        mine = held.get(branch, {})
        if branch in taken or int(mine.get("tries", 0)) >= TRIES:
            continue
        if str(mine.get("handed", "")) >= said["t"]:
            continue  # handed on since that refusal: the harbourmaster has not answered it yet
        if git("rev-parse", "--verify", "--quiet", branch).returncode:
            continue
        return branch, said["why"]
    return "", ""


def running() -> bool:
    try:
        pid = int(pid_path().read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return False
    try:
        import fleet  # noqa: PLC0415 — beside this script, and heavy; its `alive` is the one right on Windows
        return bool(fleet.alive(pid))
    except Exception:  # noqa: BLE001 — a checkout whose fleet will not load: say nothing is running
        return False


def start() -> str:
    """Start the next mend in the background where one is due and none is under way. What was done."""
    branch, _ = due()
    if not branch or running():
        return ""
    home().mkdir(parents=True, exist_ok=True)
    with (home() / "landing-repair.log").open("a", encoding="utf-8") as out:
        child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--run"], cwd=ROOT, stdout=out,
                                 stderr=subprocess.STDOUT, start_new_session=True)
    pid_path().write_text(f"{child.pid}\n", encoding="utf-8")
    return f"landing repair: mending {branch}, which trunk's gate refused, pid {child.pid}"


def rendered(berth: Path, why: str) -> bool:
    """Run the render the gate named, where it named one, and commit what it changed. Whether it changed
    anything."""
    named = NAMED.search(why)
    if not named or named.group(1) not in RENDERS:
        return False
    target = named.group(1)
    made = subprocess.run(["make", target], cwd=berth, capture_output=True, text=True, check=False)
    if made.returncode or not git("status", "--porcelain", where=berth).stdout.strip():
        return False
    git("add", "-A", where=berth)
    done = git("commit", "--quiet", "-m", f"Render what `make {target}` renders, as the gate asked", where=berth)
    return done.returncode == 0


def session(asked: str, where: Path) -> int:
    """One headless session in the worktree. Its exit status, or 2 where none can run."""
    try:
        chosen, _ = harness.choose()
    except harness.NoHarness as refusal:
        print(f"landing repair: {refusal}", file=sys.stderr)
        return 2
    template, _ = harness.template(chosen)
    line = template.replace("{prompt}", shlex.quote(asked))
    line += harness.model_flags(chosen, harness.session_model(chosen))
    environment = {**harness.child_environment(chosen), "SLIPWAI_STAGE": "repair"}
    return harness.run_session(shlex.split(line), where, environment)


def repair() -> int:
    """Mend the branch that is due, in a worktree of it, and hand it on again. 0 where it was handed on.

    A worktree, because this checkout is a person's and the board is drawn from it: nothing here moves."""
    import landing  # noqa: PLC0415 — beside this script; asked only by the process that mends

    branch, why = due()
    if not branch:
        return 0
    tries = int(state().get(branch, {}).get("tries", 0)) + 1
    note(branch, tries=tries, why=why, at="mending")
    before = git("rev-parse", branch).stdout.strip()
    berth = home() / f"landing-repair-{re.sub(r'[^A-Za-z0-9.-]+', '-', branch)}"
    git("worktree", "remove", "--force", str(berth))
    made = git("worktree", "add", "--force", str(berth), branch)
    if made.returncode:
        note(branch, at="left", why=f"{why} — and {branch} could not be checked out to mend it: "
                                    f"{(made.stderr or made.stdout).strip()[:300]}")
        return 1
    try:
        if not rendered(berth, why):
            code = session(REPAIR.format(branch=branch, kind=branch.partition("/")[0], why=why[:3000]), berth)
            if code or git("rev-parse", branch).stdout.strip() == before:
                note(branch, at="left" if tries >= TRIES else "waiting",
                     why=f"{why} — and a session sent to mend it committed nothing")
                return code or 1
        note(branch, at="handed", handed=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        print(f"landing repair: {landing.hand_on(branch, f'Mend {branch}')}", flush=True)
        return 0
    finally:
        git("worktree", "remove", "--force", str(berth))


def main(argv: list[str]) -> int:
    if argv == ["--run"]:
        try:
            return repair()
        finally:
            if pid_path().is_file() and pid_path().read_text(encoding="utf-8").strip() == str(os.getpid()):
                pid_path().unlink()
    print(start() or "landing repair: nothing to mend")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
