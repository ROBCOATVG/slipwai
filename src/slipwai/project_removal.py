"""A project deleted, so the same project can be started again from nothing.

`generate` refuses a name that is already there. A project that has gone wrong in a way nobody can repair
from the board — a log a stage wrote by hand that every reader refuses, say — could then only be left, and
its name with it. On a hosted board the person cannot reach the folder any other way; on their own machine
they can, but the board is where they are looking at it, and the worktrees beside it are not obvious.

**What may be deleted.** On a hosted board, a project in its projects folder (`machine_policy.projects`) and
nothing else: exactly what the board lists. On a person's own machine, a folder with a `project.json` — a
board can be pointed at any folder, and one without is not a project of slipwai's to delete — and never
their home folder, anything above it, or a filesystem's root.

**The name typed out is the confirmation.** Nothing deleted here comes back, and a button pressed by mistake
on the wrong window is the likeliest way to lose a project; typing its name is not.

**Nothing is deleted under something running.** The fleet, a model or drawing step, a draft, launch or
`./init` a board started, a conversation answering, or Try it's apps: each is a process writing into the
tree, and each refusal says which and what stops it.

**What goes with it.** The folder, and the worktrees git made for it beside the folder — each slice's and
Try it's — because they are this project's checkouts. Nothing else beside it: a folder whose name merely
starts with this one's is another project. A board's memory of the path goes too, so a project made again
under the same name starts with nothing of the old one. A repository it was pushed to is not touched.
"""
from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any

from . import console, intake_talk, people, talk, voyage
from .init_run import outside_session
from .logs import run_dir
from .machine_policy import projects
from .page_shell import esc
from .process_alive import alive
from .seats import Bench


class Busy(Exception):
    """Something is still running in the project, said in words that name what stops it."""


def target(root: Path) -> Path:
    """The project at `root`, resolved, where it is one that may be deleted here; refuses, saying why, where
    it is not."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"there is no project at {root}")
    found = root.resolve()
    folder = projects()
    if folder is not None:
        if found.parent != folder.resolve() or found.name.startswith("."):
            raise ValueError(f"on this board only a project in {folder} can be deleted")
        return found
    home = Path.home().resolve()
    if found == Path(found.anchor) or found == home or found in home.parents:
        raise ValueError(f"{found} is not a project folder, and is never deleted")
    if not (found / "project.json").is_file():
        raise ValueError(f"{found} has no project.json, so it is not a slipwai project: delete it yourself if "
                         "you mean to")
    return found


def named(name: str) -> Path:
    """A project named on the command line: a path, or on a hosted machine a name in its projects folder."""
    folder = projects()
    if folder is not None and name and "/" not in name and "\\" not in name and name not in (".", ".."):
        return folder / name
    return Path(name or ".").expanduser()


def worktrees(root: Path) -> list[Path]:
    """The worktrees git made for this project beside it: a slice's, Try it's."""
    done = subprocess.run(["git", "-C", str(root), "worktree", "list", "--porcelain"], capture_output=True,
                          text=True, check=False, stdin=subprocess.DEVNULL)
    found = [Path(line.removeprefix("worktree ")) for line in done.stdout.splitlines()
             if line.startswith("worktree ")] if done.returncode == 0 else []
    slices = (root.parent / f".{root.name}_slices").resolve()
    return [one for one in found if one.resolve() != root and one.is_dir()
            and ((one.resolve().parent == root.parent and one.name.startswith(f"{root.name}-"))
                 or one.resolve().parent == slices)]


def try_apps(root: Path) -> bool:
    """Whether Try it has apps of this project's still running."""
    try:
        state = json.loads((run_dir(root) / "try-it" / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    pids = state.get("pids") if isinstance(state, dict) else None
    return any(alive(int(pid)) for pid in (pids or {}).values() if str(pid).isdigit())


def busy(root: Path, bench: Bench | None = None) -> str:
    """What is still running in the project, and what stops it; `""` where nothing is. Without a board,
    only what its files say: the command line cannot see a board's own children."""
    name = root.name
    if voyage.fleet_running(root):
        return f"the fleet is still running in {name}: press Stop on its voyage, wait for it to stop, then delete it"
    if (step := outside_session(root)) is not None:
        return f"{step['step']} is still running in {name}: let it finish, or stop it, then delete it"
    fitting = bench.outfit(root).fitting if bench is not None else None
    if fitting is not None and not fitting.said()["done"]:
        return f"{fitting.said()['step'] or 'a step'} is still running in {name}: stop it, then delete it"
    if any(held.child is not None for (at, _), held in list(console.CONSOLES.items()) if at == root):
        return f"a conversation is answering in {name}: stop it, then delete it"
    if (handover := intake_talk.TALKS.get(root)) is not None and handover.busy:
        return f"the hand-over is answering in {name}: stop it, then delete it"
    if try_apps(root):
        return f"Try it's apps are running in {name}: stop Try it, then delete it"
    return ""


def forgotten(root: Path, bench: Bench | None = None) -> None:
    """Everything held in memory for that path, let go of, so a project made again there starts from
    nothing: what a board started, its conversations, its hand-over, who last acted, and the folds kept. A
    board started on the project starts its new windows at the folder that held it."""
    if bench is not None:
        with bench.lock:
            bench.outfits.pop(root, None)
            if bench.start.resolve() == root:
                bench.start = root.parent
    for key in [key for key in list(console.CONSOLES) if key[0] == root]:
        console.CONSOLES.pop(key, None)
    intake_talk.TALKS.pop(root, None)
    people.forget(root)
    for path in [path for path in list(talk.READ) if root in path.parents]:
        talk.READ.pop(path, None)
    for kept in (voyage.POINTS, voyage.EVIDENCE, voyage.CAREENS):
        kept.pop(str(root), None)


def is_link(path: Path) -> bool:
    """Whether `path` is a link to a folder elsewhere: a symlink, or on Windows a junction, which Python 3.11
    does not call a link and would walk into."""
    if path.is_symlink():
        return True
    if (is_junction := getattr(os.path, "isjunction", None)) is not None:  # Python 3.12 and later
        return bool(is_junction(path))
    try:
        return bool(getattr(os.lstat(path), "st_file_attributes", 0) & 0x400)  # a reparse point
    except OSError:
        return False


def removed(folder: Path) -> None:
    """A folder removed, links inside it taken as links and never followed — a worktree's deck logs reach into
    the project — and on Windows a read-only file, which is every object git writes, made writable first."""
    for here, folders, _ in os.walk(folder):
        for name in list(folders):
            if is_link(one := Path(here) / name):
                try:
                    one.unlink()
                except OSError:
                    one.rmdir()  # a junction, or a link to a folder on Windows
                folders.remove(name)

    def writable(function: Any, path: str, _: Any) -> None:
        os.chmod(path, stat.S_IWRITE)
        function(path)

    if sys.version_info >= (3, 12):
        shutil.rmtree(folder, onexc=writable)
    else:  # pragma: no cover - the older interpreter's spelling
        shutil.rmtree(folder, onerror=writable)


def delete(root: Path, typed: str, bench: Bench | None = None) -> str:
    """Delete the project at `root`, its worktrees with it, where `typed` is its name and nothing is running
    there. Answers what was deleted."""
    found = target(root)
    if typed.strip() != found.name:
        raise ValueError(f"type {found.name} to delete it")
    if refused := busy(found, bench):
        raise Busy(refused)
    gone = worktrees(found)
    for one in [*gone, found]:
        removed(one)
    slices = found.parent / f".{found.name}_slices"
    if slices.is_dir() and not any(slices.iterdir()):
        slices.rmdir()
    forgotten(found, bench)
    also = f", and its {len(gone)} worktree{'' if len(gone) == 1 else 's'}" if gone else ""
    return f"deleted {found.name}{also}"


def project_card(root: Path) -> str:
    """The Project tab of the voyage: the way to delete this project, or why this one cannot be."""
    try:
        found = target(root)
    except ValueError as refused:
        return f'<div class="card"><h2>Delete this project</h2><p class="empty">{esc(str(refused))}.</p></div>'
    name = esc(found.name)
    return (f'<div class="card" id="removal"><h2>Delete this project</h2>'
            f'<p class="empty">Deletes {name} at <code>{esc(str(found))}</code>: its folder, each slice’s '
            "and Try it’s checkout beside it, and what the board remembers of it, so it can be started again "
            "under the same name. It cannot be undone. A repository it was pushed to is not touched. Stop "
            "anything running here first.</p>"
            f'<div class="ask"><input id="removal-typed" placeholder="Type {name} to delete it" autocomplete="off" '
            f'spellcheck="false"><button class="go" id="removal-go" data-remove="{name}" '
            'style="background:var(--critical);border-color:var(--critical)">Delete</button></div>'
            '<p class="empty" id="removal-said" role="status"></p></div>')


#: The page half: the typed name goes with the press, and a refusal is said under the box. Once the project
#: is gone this window goes to the Board's start page, as its voyage has nothing left to show.
SCRIPT = """
document.addEventListener('click', async event => {
  const button = event.target.closest('#removal-go');
  if (!button) return;
  const said = document.getElementById('removal-said');
  const typed = document.getElementById('removal-typed').value.trim();
  if (typed !== button.dataset.remove) { said.textContent = `Type ${button.dataset.remove} to delete it.`; return; }
  button.disabled = true;
  said.textContent = 'Deleting\\u2026';
  try {
    const answer = await fetch('/project/delete', {method:'POST', headers:{'Content-Type':'application/json'},
                                                   body: JSON.stringify({typed})});
    if (answer.ok) { location.href = seated('/'); return; }
    said.textContent = await answer.text();
  } catch (fault) { said.textContent = `Not deleted: ${fault.message}`; }
  button.disabled = false;
});
"""


def route_post(bridge: Any, where: str, held: dict) -> bool:
    """`/project/delete`: `{"typed": <the name>}`, for the project this window is looking at. The window is
    then where the board starts, as a window whose project was deleted under it already is."""
    if where != "/project/delete":
        return False
    try:
        said = delete(bridge.root, str(held.get("typed") or ""), bridge.bench)
    except Busy as refused:
        bridge.send(409, str(refused), "text/plain; charset=utf-8")
        return True
    except (ValueError, OSError) as refused:
        bridge.send(400, str(refused), "text/plain; charset=utf-8")
        return True
    bridge.send(200, said, "text/plain; charset=utf-8")
    return True
