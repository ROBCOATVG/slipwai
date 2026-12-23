"""A folder, on a board whose machine nobody at it can see.

A board on a person's own machine asks that machine for a folder (`folder_choice.py`): the dialog every
other program there opens, and the answer is a path. A board an organisation hosts has no such dialog, and
the path it fell back to asking for is a path on a machine the person has never seen. Their brief is on
their laptop. Their repository is on a forge. And where the project is made is not their decision at all.

So where the machine's policy names a `projects` folder (`machine_policy.projects`), each thing that was a
path becomes what it actually is for somebody at a browser:

- **A folder of theirs is uploaded.** The browser hands the page every file in a chosen folder with its
  place in it; the page sends them here a piece at a time, and they are put under `.uploads/<id>/` in the
  projects folder. What comes back is that path, so everything after it — the brief's check, `generate` —
  reads a folder exactly as it always did. The same door takes one file, for the one field that is a file.
- **A repository is cloned.** A git URL, cloned into the projects folder under its own name.
- **A project is picked by name**, from the ones in the projects folder.
- **Where a project is made is not asked.** It is the projects folder.

**What an upload is held to.** The limits a brief is already held to (`design_docs.FILES`, `BYTES`), so a
home directory chosen by mistake is a refusal naming the size rather than a disk filling. Every path is
relative and stays inside its upload: no `..`, nothing absolute. A dotfile or a file under a dot-directory
is dropped without a word, which is what a brief does with one. Uploads older than a day are cleared when
the next begins; a brief is copied into its project when the project is generated, so nothing reads them
after that.

**Sent as JSON, a piece at a time.** `post_guard.py` takes only JSON, and that is a protection this keeps:
a file is base64 in a body, in pieces small enough for the board's own limit on one.
"""
from __future__ import annotations

import base64
import binascii
import os
import re
import shutil
import subprocess
import time
from pathlib import Path, PurePosixPath
from typing import Any

from .design_docs import BYTES, FILES
from .machine_policy import projects

#: Where uploads are put, under the projects folder. A dot-directory, so it is no project.
UPLOADS = ".uploads"
#: What an upload is called: made up by the page, and the only part of a staged path it chooses.
ID = re.compile(r"[A-Za-z0-9]{8,40}")
#: How long an upload is kept, in seconds.
KEPT = 24 * 60 * 60
#: A repository's address: `https://host/owner/name(.git)` or `git@host:owner/name(.git)`. Nothing with a
#: leading dash, a local path or another scheme: the address goes to `git clone` as an argument.
ADDRESS = re.compile(r"(?:https://[\w.-]+(?::\d+)?/|git@[\w.-]+:)[\w./~-]+")
#: How long a clone may take.
PATIENCE = 600.0


def home() -> Path:
    """The projects folder, made if it is not there. Refuses where the policy names none: every caller
    here is a route a page only draws on a hosted board."""
    found = projects()
    if found is None:
        raise ValueError("this machine's policy names no projects folder, so there is nowhere to put that")
    found.mkdir(parents=True, exist_ok=True)
    return found


def cleared(uploads: Path, now: float | None = None) -> None:
    """Uploads nobody has touched for a day, removed."""
    now = time.time() if now is None else now
    for one in uploads.iterdir() if uploads.is_dir() else []:
        try:
            if one.is_dir() and now - one.stat().st_mtime > KEPT:
                shutil.rmtree(one, ignore_errors=True)
        except OSError:
            continue


def inside(relative: str) -> PurePosixPath | None:
    """A file's place in its upload, or `None` for one that does not travel: a dotfile, or under a
    dot-directory. Raises for a place that is not inside the upload at all."""
    path = PurePosixPath(relative.replace("\\", "/"))
    if not path.parts or path.is_absolute() or ".." in path.parts or ":" in path.parts[0]:
        raise ValueError(f"{relative!r} is not a place inside the folder being uploaded")
    return None if any(part.startswith(".") for part in path.parts) else path


def size(folder: Path) -> tuple[int, int]:
    """How many files an upload holds, and their bytes."""
    found = [one for one in folder.rglob("*") if one.is_file()]
    return len(found), sum(one.stat().st_size for one in found)


def take(held: dict) -> str:
    """One piece of one file of an upload, written where it belongs. Answers the path the upload is at —
    the folder, or the file itself where `file` says the upload is one file — which is what the field on
    the page then holds.

    `{"id", "path", "data", "offset", "file"}`: `data` is base64, and `offset` is where in the file this
    piece starts, so a piece sent twice lands in the same place and a file's first piece starts it again.
    """
    name = str(held.get("id") or "")
    if not ID.fullmatch(name):
        raise ValueError("an upload is named by 8 to 40 letters and digits")
    uploads = home() / UPLOADS
    folder = uploads / name
    if not folder.is_dir():
        cleared(uploads)
        folder.mkdir(parents=True)
    place = inside(str(held.get("path") or ""))
    try:
        data = base64.b64decode(str(held.get("data") or ""), validate=True)
        offset = int(held.get("offset") or 0)
    except (binascii.Error, ValueError):
        raise ValueError("a piece of an upload is base64, and starts at a whole number") from None
    if place is None:
        return str(folder)
    target = folder / place
    count, total = size(folder)
    if not target.exists() and count >= FILES:
        raise ValueError(f"that folder holds more than {FILES} files, which is more than a brief carries. "
                         "Choose the folder the brief is in, not one above it")
    if total + len(data) > BYTES:
        raise ValueError(f"that folder is more than {BYTES // (1024 * 1024)} MB, which is more than a brief "
                         "carries. Choose the folder the brief is in, not one above it")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("r+b" if offset and target.exists() else "wb") as out:
        out.seek(offset)
        out.truncate()
        out.write(data)
    folder.touch()
    return str(target if held.get("file") else folder)


def uploaded(value: str) -> str:
    """What a field holding an upload says about it — `'12 files'`, or a file's name — or `''` where
    `value` is not an upload of this board's."""
    found = projects()
    path = Path(value) if value else None
    if found is None or path is None or (found / UPLOADS) not in path.parents:
        return ""
    if path.is_file():
        return path.name
    count = size(path)[0] if path.is_dir() else 0
    return f"{count} file{'' if count == 1 else 's'}" if count else ""


def listed() -> list[tuple[str, str]]:
    """Every project in the projects folder, as (name, path), by name. A project is a folder there that
    is not hidden: one being made has no `project.json` yet and is still somebody's. A slice's worktree is
    not one: the fleet checks a slice out beside its project (`colleague-feed-S1`), and a linked worktree's
    `.git` is a file pointing back at the project's repository, where a project's own is a directory."""
    found = projects()
    if found is None or not found.is_dir():
        return []
    return sorted((one.name, str(one)) for one in found.iterdir()
                  if one.is_dir() and not one.name.startswith(".") and not (one / ".git").is_file())


def clone(address: str) -> str:
    """A repository cloned into the projects folder under its own name, and where it landed. One already
    there from the same address is that one, not a second copy and not a refusal."""
    address = address.strip()
    if not ADDRESS.fullmatch(address):
        raise ValueError("a repository is named by its address: https://<host>/<owner>/<name>, or "
                         "git@<host>:<owner>/<name>")
    name = re.sub(r"\.git$", "", address.rstrip("/").rsplit("/", 1)[-1].rsplit(":", 1)[-1])
    if not name or name.startswith("."):
        raise ValueError(f"{address} names no repository")
    target = home() / name
    if target.exists():
        origin = subprocess.run(["git", "-C", str(target), "remote", "get-url", "origin"],
                                capture_output=True, text=True, check=False).stdout.strip()
        if re.sub(r"\.git$", "", origin) == re.sub(r"\.git$", "", address):
            return str(target)
        raise ValueError(f"there is already a project called {name} here, and it is not a clone of {address}")
    try:
        done = subprocess.run(["git", "clone", "--quiet", address, str(target)], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=PATIENCE, check=False,
                              env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except subprocess.TimeoutExpired:
        shutil.rmtree(target, ignore_errors=True)
        raise ValueError(f"cloning {address} took longer than {PATIENCE:.0f} s") from None
    if done.returncode != 0:
        shutil.rmtree(target, ignore_errors=True)
        said = (done.stderr or done.stdout).strip().splitlines()
        raise ValueError(f"{address} could not be cloned: {said[-1] if said else 'git failed'}")
    return str(target)


def route_post(bridge: Any, where: str, held: dict) -> bool:
    """Answer `/upload` or `/clone` with the path it made, or say it was neither."""
    if where not in ("/upload", "/clone"):
        return False
    try:
        said = take(held) if where == "/upload" else clone(str(held.get("url") or ""))
    except ValueError as refused:
        bridge.send(400, str(refused), "text/plain; charset=utf-8")
        return True
    bridge.send(200, said, "text/plain; charset=utf-8")
    return True
