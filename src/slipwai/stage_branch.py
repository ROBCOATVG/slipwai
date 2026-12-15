"""A stage the board runs itself works on a branch of its own, which is handed on when it ends.

Run from a terminal, a stage's script steps the checkout onto `<kind>/<slug>` before its session and, after
it, pushes whatever was committed there, queues it for the harbourmaster and goes back to trunk
(`landing.step_aside`, `landing.step_back`). Run from the board over the protocol, the session was started
with none of that round it. One project's planning session found itself on trunk, which it is told never to
commit on, made a branch itself, committed the chart there, was refused the push, and ended by telling its
owner to run a script. The checkout stayed on that branch for an hour and a half; the next migration was
committed there too.

So the board makes the same two calls round a stage it runs, through the project's own `landing.py`:
`--aside` before the session and `--back` after it, whatever way the session ended. `--back` hands on the
branch the checkout is actually on, where that is a stage's, so a session that makes its own is covered as
well. A project whose toolkit is older than the calls answers neither, and the stage runs as it did.
"""
from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable
from pathlib import Path

from .shell_environment import login_environment, project_python, with_tools

#: The stages whose scripts step aside when run from a terminal, and so the ones the board does it for.
STAGES = ("draft", "assess", "launch")
SCRIPT = "scripts/agents/landing.py"


def landing(root: Path, *argv: str) -> str:
    """What the project's `landing.py` printed for one of the two calls; nothing where it could not be asked."""
    if not (root / SCRIPT).is_file():
        return ""
    try:
        done = subprocess.run([project_python(root), SCRIPT, *argv], cwd=root, capture_output=True, text=True,
                              check=False, timeout=180, env=with_tools(login_environment(os.environ)))
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def aside(root: Path, command: str, slug: str) -> dict[str, object]:
    """Step onto the stage's branch, where one is needed: what `landing.step_aside` answered, or nothing."""
    try:
        found = json.loads(landing(root, "--aside", command, slug or "work") or "{}")
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def back(root: Path, held: dict[str, object], message: str) -> str:
    """Hand on what the stage committed and return to trunk: what was done, in the script's own words."""
    extra = ["adopted"] if held.get("adopted") else []
    return landing(root, "--back", str(held.get("branch") or ""), str(held.get("left") or ""), message, *extra)


def beside(root: Path, command: str, slug: str, say: Callable[[str], object], work: Callable[[], int]) -> int:
    """Run `work`, a stage's session, on a branch of its own: stepped onto before, handed on and left after,
    however the session ended. A stage that commits nothing in the checkout is run as it is."""
    if command not in STAGES:
        return work()
    held = aside(root, command, slug)
    try:
        return work()
    finally:
        said = back(root, held, f"{command.capitalize()} {slug}".strip())
        if said:
            say(said)
