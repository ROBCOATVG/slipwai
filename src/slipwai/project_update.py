"""Update this project: `slipwai migrate` from the board, for a person who has no terminal to run it in.

A project records the slipwai that last wrote it, and a newer board says `slipwai migrate` brings it up to date
(`app_version.py`). On a hosted board nobody can type that. So the Voyage carries a card that runs it, and the
card is where the project stands from offer to push, read each time from the repository itself rather than from
anything this board remembers, so a restart, a second window or a person at a terminal never leaves it lying.
The states, and what moves between them, are here; the card that shows them and the routes, `update_card.py`:

- **offered** — the project is behind, and what the update brings is listed: the changes whose catch-up asks a
  project for something, the rest counted. **Not now** puts the offer away until the next version.
- **held** — something would change under it: the fleet, a step, a conversation, work nobody has committed, or
  an earlier update still to push. Each says which, and the button is off until it is gone.
- **updating** — `slipwai migrate` running as this board's step, its lines in the card.
- **conflicts** — the merge stopped where the project and the update changed the same lines. Nothing is
  committed. The project's agent may settle them (never committing), or the update is cancelled.
- **review** — every conflict settled, nothing committed: what the agent did is shown, then Keep or Cancel.
- **catching-up** — the project's agent running `/catch-up` straight after a clean merge: what the newer
  factory asks of code it never wrote (`commands/catch-up.md`), done before anything is pushed. What it changed
  is its own commit, and what it found is written down (`update-catch-up.md`) for the card to show.
- **updated** — one commit on this machine, not pushed. Pushing it changes the pipeline and the infrastructure,
  so it starts a deploy, and is a press of its own, held until catch-up has run and passed; until then Undo
  puts the project back where it was, catch-up and all. Run catch-up is here for an update it did not follow.
- **failed** — migrate stopped before it merged; nothing changed, and it says why.

Before anything runs, where the project stood is written down (`update.json` in the run folder), and Undo and
Cancel go back to exactly that commit, not to whatever `ORIG_HEAD` says by then.
"""
from __future__ import annotations

import dataclasses
import json
import re
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from . import changelog
from .app_version import recorded, standing
from .assets import ROOT, VERSION
from .catch_up import OWED, claim_of, collapse, crossed
from .init_run import Fitting, Step, outside_session, stage_step
from .logs import run_dir
from .run_folder import dirt
from .versions import base

# budget: 410 — every state of the update, from the offer to catch-up and the push it holds

#: What the update runs, in the project: the board's own slipwai, so the project comes up to exactly this board.
MIGRATE = [sys.executable, "-m", "slipwai", "migrate"]
RECORD = "update.json"
PUT_AWAY = "update-put-away"
RESOLUTION = "update-resolution.md"
#: What the agent's `/catch-up` found, written by it: `Result: passed|changed|failing`, then a `- ` line each.
CAUGHT = "update-catch-up.md"
RESULTS = ("passed", "changed", "failing")
#: The fitting each project's update runs as, so the card can show it from a page with no board to ask.
RUNNING: dict[Path, Fitting] = {}
MARKERS = re.compile(r"(?m)^(<{7}|>{7}|={7})( |$)")


def git(root: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *arguments], cwd=root, text=True, capture_output=True, check=False)


def place(root: Path) -> Path:
    folder = run_dir(root)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def kept(root: Path) -> dict:
    try:
        return json.loads((run_dir(root) / RECORD).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def forget(root: Path) -> None:
    (run_dir(root) / RECORD).unlink(missing_ok=True)
    (run_dir(root) / RESOLUTION).unlink(missing_ok=True)
    (run_dir(root) / CAUGHT).unlink(missing_ok=True)


def merging(root: Path) -> bool:
    found = git(root, "rev-parse", "--git-path", "MERGE_HEAD").stdout.strip()
    return bool(found) and (root / found).is_file()


def unmerged(root: Path) -> list[str]:
    return git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()


def head(root: Path) -> str:
    return git(root, "rev-parse", "HEAD").stdout.strip()


def pushed(root: Path) -> bool:
    """Whether HEAD is on a branch of a remote: an update there is everyone's, and Undo is no longer this board's."""
    return bool(git(root, "branch", "-r", "--contains", "HEAD").stdout.strip())


def running(root: Path) -> Fitting | None:
    fitting = RUNNING.get(root.resolve())
    return fitting if fitting is not None and not fitting.said()["done"] else None


def changes(was: str) -> tuple[list[tuple[str, str]], int, bool]:
    """What the update brings: each change whose catch-up asks a project for something, as (claim, what it asks),
    how many more need nothing, and whether the list is a whole release's so far (two builds of one release,
    which the changelog cannot tell apart)."""
    pairs: list[tuple[str, str]] = []
    partial = not crossed(was, VERSION) and base(was) == base(VERSION)
    for version, _level, claim, owed in crossed(was, VERSION):
        if version != base(VERSION):
            pairs.append((claim, owed or ""))
    if partial or any(version == base(VERSION) for version, *_ in crossed(was, VERSION)):
        for _path, _level, body in changelog.fragments(ROOT, tolerant=True):
            note = OWED.search(body)
            pairs.append((claim_of(body) or "", collapse(note.group(1)) if note else ""))
    asking = [(claim, owed) for claim, owed in pairs if claim and "migrate" in owed]
    return asking, len([one for one in pairs if one[0]]) - len(asking), partial


def uncommitted(root: Path) -> list[str]:
    """The paths with changes nobody has committed, as `git status` names them (a rename by its new name)."""
    return [line[3:].split(" -> ")[-1].strip().strip('"') for line in dirt(git(root, "status", "--porcelain").stdout)]


def held(root: Path, bench: Any = None, *, committing: bool = False) -> str:
    """Why the update cannot start now, in words that say what clears it; `""` where it can. `committing`: as
    though the uncommitted work were committed first, which Commit them and update does."""
    from .voyage import fleet_running  # noqa: PLC0415 — read at the press, not at import
    if fleet_running(root):
        return "The fleet is out. Update once it has stopped, so nothing changes under it."
    if (step := outside_session(root)) is not None:
        return f"{step['step']} is running. Update once it has finished."
    fitting = bench.outfit(root).fitting if bench is not None else None
    if fitting is not None and not fitting.said()["done"]:
        return f"This board is running {fitting.said()['step'] or 'a step'}. Update once it has finished."
    if merging(root):
        return "A merge is in progress in this project. Finish or abort it first."
    if not committing and (dirty := uncommitted(root)):
        return (f"{len(dirty)} file{'' if len(dirty) == 1 else 's'} {'has' if len(dirty) == 1 else 'have'} changes "
                "nobody has committed. Commit or discard them first, so the update can be undone on its own.")
    return ""


def phase(root: Path) -> str:
    """Where the update stands, read off the repository: one of the states the module names, or "" for none."""
    record = kept(root)
    fitting = running(root)
    if fitting is not None:
        return {"update-resolve": "resolving", "update-catch-up": "catching-up"}.get(fitting.said()["step"],
                                                                                   "updating")
    if merging(root) and record:
        return "conflicts" if unmerged(root) else "review"
    if record and head(root) != record.get("from"):
        if pushed(root):
            forget(root)
            return ""
        return "updated"
    last = RUNNING.get(root.resolve())
    if record and last is not None and last.said()["code"]:
        return "failed"
    if record and last is not None and last.said()["done"]:
        # Ended well and merged nothing: the project already had all this slipwai writes. `migrate` leaves its
        # record where it was then, so the offer is put away for this version rather than made for ever.
        put_away(root)
        forget(root)
        return ""
    if standing(root) == "older":
        aside = run_dir(root) / PUT_AWAY
        if aside.is_file() and aside.read_text(encoding="utf-8").strip() == VERSION:
            return ""
        return "offered"
    return ""


def resolution(root: Path) -> list[str]:
    """What the agent says it did with each file, a line each, from the file its prompt asks it to write."""
    try:
        text = (run_dir(root) / RESOLUTION).read_text(encoding="utf-8")
    except OSError:
        return []
    return [line.lstrip("-* ").strip() for line in text.splitlines() if line.strip().startswith(("-", "*"))]


def resolve_prompt(files: list[str]) -> str:
    listed = "\n".join(f"- {one}" for one in files)
    return (
        f"This project is part-way through `slipwai migrate` to slipwai {VERSION}: the merge stopped because these "
        f"files were changed both by this project and by the update, in the same places:\n\n{listed}\n\n"
        "Settle each one. Keep what this project meant (its own additions, settings and wording) and take "
        "slipwai's mechanics (the structure, targets, rules and infrastructure the update brings). Remove every "
        "conflict marker, then `git add` each file. Do not commit, do not abort the merge, and do not change any "
        "other file. Then write `.slipwai/run/update-resolution.md` with one line per file, starting `- `, saying "
        "in plain words what you kept from the project and what you took from the update."
    )


def caught(root: Path) -> tuple[str, list[str]] | None:
    """What `/catch-up` found after this update, as (passed|changed|failing, its lines); `None` where it has not
    run, or ended without saying."""
    try:
        text = (run_dir(root) / CAUGHT).read_text(encoding="utf-8")
    except OSError:
        return None
    found = re.search(r"(?im)^\W*result:\W*(passed|changed|failing)\b", text)
    if found is None:
        return None
    lines = [line.lstrip("-* ").strip() for line in text.splitlines() if line.strip().startswith(("-", "*"))]
    return found.group(1).lower(), lines


def catch_up_prompt() -> str:
    from .stage_session import prompt_for  # noqa: PLC0415 — the edge tier, reached from here only
    return (
        f"{prompt_for('catch-up')}\n\nThis project has just been updated to slipwai {VERSION} from the board, "
        "by a person with no terminal, so this session is the only one that will do the catch-up. Work through "
        "every section of `.slipwai/run/catch-up.md`, then run `make check-agents` and `make verify`. Fix what "
        "they fail in this project's own code, keeping what it means. Commit what you changed as one commit of "
        "its own (never amend, never push, never undo the update's commits). Then write "
        f"`.slipwai/run/{CAUGHT}`: a first line `Result: passed` (nothing needed changing and everything passes), "
        "`Result: changed` (you changed something, and everything passes now) or `Result: failing` (something "
        "still fails), then one line per thing you did or found, starting `- `, in plain words a person who "
        "does not read code follows, naming what still fails where something does."
    )


def catch_up_session(root: Path) -> Step | None:
    """`/catch-up` over the protocol, as a step; `None` where this board cannot run the project's agent."""
    from .stage_session import launchable  # noqa: PLC0415 — the edge tier, reached from here only
    if launchable(root) is None:
        return None
    step = stage_step(root, "catch-up", "", [], "Catching up: the agent works through what the update asks…",
                      "Catching up: the agent works through what the update asks…", caught_said(root),
                      "update-catch-up", limit=2400.0, prompt=catch_up_prompt(), done=lambda: caught_said(root)(0),
                      undone="Catch-up stopped before it finished. Run catch-up again from the card.")
    return step if step.session is not None else None


def caught_said(root: Path) -> Callable[[int], str]:
    def ended(code: int) -> str:
        found = caught(root)
        if not code and head(root) == kept(root).get("from"):
            return "Nothing merged, so nothing to catch up on."
        if code or found is None:
            return "Catch-up stopped before it said what it found. Run catch-up again from the card."
        return {"passed": "Caught up: nothing needed changing, and the project's checks pass.",
                "changed": "Caught up: the agent changed what the update asked for, and the checks pass.",
                "failing": "Catch-up finished, but something still fails. The card says what."}[found[0]]
    return ended


def catch_up_step(root: Path) -> Step | None:
    """`/catch-up` as the update's last step. After a migration that merged nothing there is nothing to catch up
    on, and it passes at once; an agent that ends without saying what it found has not caught up."""
    step = catch_up_session(root)
    if step is None or step.session is None:
        return None
    session = step.session

    def run(fitting: Any) -> int:
        if head(root) == kept(root).get("from"):
            return 0
        (run_dir(root) / CAUGHT).unlink(missing_ok=True)
        code = session(fitting)
        return code or (0 if caught(root) is not None else 1)
    return dataclasses.replace(step, session=run, ended=caught_said(root))


def start(root: Path, said: list[str] | None = None, bench: Any = None) -> Fitting:
    """The update, run as the board's step: where the project stands written down first, then `slipwai migrate`."""
    if phase(root) != "offered":
        raise ValueError("there is no update to start here: this project is up to date, or one is under way")
    if refused := held(root, bench):
        raise ValueError(refused)
    record = {"from": head(root), "was": recorded(root), "to": VERSION, "at": time.time()}
    (place(root) / RECORD).write_text(json.dumps(record), encoding="utf-8")
    return launch(root, said)


def commit_and_start(root: Path, said: list[str] | None = None, bench: Any = None) -> Fitting:
    """Commit them and update: on a hosted board nobody can commit the work a stage left uncommitted, and the
    update needs a clean tree to be undoable on its own. So that work is committed first, as work in progress,
    with the project's own hooks, and Undo comes back to it, never to before it."""
    if phase(root) != "offered":
        raise ValueError("there is no update to start here: this project is up to date, or one is under way")
    if refused := held(root, bench, committing=True):
        raise ValueError(refused)
    if files := uncommitted(root):
        git(root, "add", "--", *files)
        committed = git(root, "commit", "-m", f"Work in progress before updating to slipwai {VERSION}")
        if committed.returncode:
            git(root, "reset", "--quiet", "--", *files)
            raise ValueError("the work could not be committed: "
                             + (committed.stderr.strip() or committed.stdout.strip())[:400])
    return start(root, said, bench)


def launch(root: Path, said: list[str] | None = None) -> Fitting:
    def ended(code: int) -> str:
        if code == 0 and head(root) == kept(root).get("from"):
            return f"Nothing to update: this project already has everything slipwai {VERSION} writes."
        if code == 0:
            return f"Updated to slipwai {VERSION} on this machine, not pushed."
        return ("The update stopped where the project and slipwai changed the same lines; nothing is committed."
                if merging(root) else f"The update stopped (exit {code}); nothing was changed. Its lines say why.")
    steps = [Step(list(MIGRATE), f"Updating this project to slipwai {VERSION}…", ended, "update")]
    if (catching := catch_up_step(root)) is not None:
        steps.append(catching)
    fitting = Fitting(root, steps, said)
    RUNNING[root.resolve()] = fitting
    fitting.thread.start()
    return fitting


def catch_up(root: Path, said: list[str] | None = None, bench: Any = None) -> Fitting:
    """Run catch-up: `/catch-up` again, or for the first time, on an update already made: one that came before the
    board ran it, or whose catch-up stopped or left something failing."""
    if phase(root) != "updated":
        raise ValueError("there is no update here to catch up on")
    if refused := held(root, bench, committing=True):
        raise ValueError(refused)
    if (step := catch_up_step(root)) is None:
        raise ValueError("this board cannot run the project's agent here; run /catch-up in the project instead")
    fitting = Fitting(root, [step], said)
    RUNNING[root.resolve()] = fitting
    fitting.thread.start()
    return fitting


def resolve(root: Path, said: list[str] | None = None) -> Fitting:
    """The project's agent settling the conflicts, over the protocol so the board can see it work."""
    from .stage_session import launchable  # noqa: PLC0415 — the edge tier, reached from here only
    files = unmerged(root)
    if phase(root) != "conflicts" or not files:
        raise ValueError("there are no conflicts to settle here")
    if launchable(root) is None:
        raise ValueError("this board cannot run the project's agent here; cancel the update instead")
    step = stage_step(root, "update", "", [], "The agent is settling the conflicts…",
                      "The agent is settling the conflicts…",
                      lambda code: "" if code == 0 else "The agent stopped before it settled every file.",
                      "update-resolve", limit=900.0, prompt=resolve_prompt(files),
                      done="The agent settled them. Check what it did, then keep the update or cancel it.",
                      undone="The agent stopped before it settled every file. Cancel the update, or try again.")
    fitting = Fitting(root, [step], said)
    RUNNING[root.resolve()] = fitting
    fitting.thread.start()
    return fitting


def keep(root: Path, said: list[str] | None = None) -> Fitting:
    """The settled merge committed, then `slipwai migrate` once more, which finds nothing to merge and brings the
    agent's commands, rules and skills up to what was merged — the step a conflicted migration leaves owed."""
    if phase(root) != "review":
        raise ValueError("there is nothing settled to keep here")
    files = git(root, "diff", "--name-only", "HEAD").stdout.split()
    marked = [one for one in files if (root / one).is_file() and MARKERS.search(
        (root / one).read_text(encoding="utf-8", errors="replace"))]
    if marked:
        raise ValueError(f"{', '.join(marked)} still {'has' if len(marked) == 1 else 'have'} conflict markers")
    committed = git(root, "commit", "--no-edit")
    if committed.returncode:
        raise ValueError(f"the merge could not be committed: {committed.stderr.strip() or committed.stdout.strip()}")
    (run_dir(root) / RESOLUTION).unlink(missing_ok=True)
    return launch(root, said)


def back(root: Path) -> str:
    """Undo or Cancel: the project put back on the commit it stood at before the update, and nothing kept of it."""
    record = kept(root)
    if not record or phase(root) not in ("conflicts", "review", "updated", "failed"):
        raise ValueError("there is no update here to undo")
    if merging(root):
        git(root, "merge", "--abort")
    if pushed(root):
        raise ValueError("this update is pushed already, so it is everyone's: undo it with a new commit instead")
    reset = git(root, "reset", "--hard", str(record["from"]))
    if reset.returncode:
        raise ValueError(f"the project could not be put back: {reset.stderr.strip()}")
    forget(root)
    RUNNING.pop(root.resolve(), None)
    return "the project is back where it was before the update"


def push(root: Path) -> str:
    if phase(root) != "updated":
        raise ValueError("there is no update here waiting to be pushed")
    found = caught(root)
    if found is None:
        raise ValueError("catch-up hasn't run on this update yet: run it first, so what goes out has passed")
    if found[0] == "failing":
        raise ValueError("catch-up left something failing: run it again once that's fixed")
    sent = git(root, "push", "origin", "HEAD")
    if sent.returncode:
        raise ValueError(f"the push was refused: {sent.stderr.strip()[:300]}")
    forget(root)
    return "pushed: the pipeline deploys it"


def put_away(root: Path) -> str:
    (place(root) / PUT_AWAY).write_text(VERSION, encoding="utf-8")
    return "put away until the next version"
