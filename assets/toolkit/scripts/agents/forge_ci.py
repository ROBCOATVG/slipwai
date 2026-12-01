"""Which forge trunk's CI is read on, as the harbourmaster and the mender ask it.

Phase 26 made the forge a package: a project that has chosen one carries its `scripts/forge.py` and names
it in `project.json` as `"forge"`, and that script is the one implementation of every call to the forge's
API. Before it, trunk's CI was read with `gh` whatever the remote was, so a project on a Gitea asked GitHub's
client about a repository GitHub had never heard of, read "unasked" at every merge, and was told to run
`gh auth login`, which could never have helped.

So the order is: `harbour.json`'s `ci` where a person set it; else the project's `forge.py`, where
`project.json` names a forge and the file is there; else `gh`, as always, **only** where `origin` is on
GitHub (or there is no remote to say otherwise). A remote on any other host with no forge chosen is not
guessed at: it reads "CI unread: no forge for <host>", naming the install that fixes it.

The standard library only: this runs inside a generated project, where no slipwai is installed.
"""
from __future__ import annotations

import functools
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

SCRIPT = "scripts/forge.py"
NO_FORGE = "none"
#: An scp-like remote, `git@host:owner/name.git`, which has no scheme for `urlsplit` to read.
SCP = re.compile(r"^(?:[^@/\s]+@)?(?P<host>[^:/\s]+):(?P<path>[^/\s].*)$")


def recorded(root: Path) -> str | None:
    """The forge `project.json` names, or None where it names none or cannot be read."""
    try:
        document = json.loads((root / "project.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    forge = document.get("forge") if isinstance(document, dict) else None
    return forge if isinstance(forge, str) and forge else None


def script(root: Path) -> Path | None:
    """The project's `scripts/forge.py`, where a forge is chosen and the file is there; else None."""
    named = recorded(root)
    found = root / SCRIPT
    return found if named not in (None, NO_FORGE) and found.is_file() else None


def origin_host(root: Path) -> str:
    """`origin`'s host as typed, lower-case; `""` for no remote or one on this disk."""
    try:
        done = subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=root, capture_output=True,
                              text=True, check=False)
    except OSError:
        return ""
    url = done.stdout.strip() if done.returncode == 0 else ""
    if not url or url.startswith(("/", ".", "file:")) or re.match(r"^[A-Za-z]:[\\/]", url):
        return ""
    try:
        host = urllib.parse.urlsplit(url).hostname
    except ValueError:
        host = None
    if host:
        return host.lower()
    found = SCP.match(url)
    return found["host"].lower() if found else ""


def on_github(host: str) -> bool:
    return host == "github.com" or host.endswith(".github.com")


def unforged(root: Path) -> str:
    """The host `origin` is on where no forge is chosen and it is not GitHub — where `gh` must not be run —
    else `""`. A project that said `"forge": "none"` keeps every path it had before forges were packages."""
    if recorded(root) == NO_FORGE or script(root) is not None:
        return ""
    host = origin_host(root)
    return host if host and not on_github(host) else ""


def no_forge(host: str) -> str:
    """What the harbour says for a remote no forge is chosen for: which host, and the two commands past it."""
    return (f"CI unread: no forge for {host}. Install the forge that host runs (`slipwai forge install gitea` "
            f"for a Gitea), then `slipwai forge use <name>` in this project; or say `\"ci\": \"off\"` in "
            f"harbour.json if this project has no CI")


@functools.cache
def ci_paths(root: Path) -> tuple[str, ...]:
    """Where the chosen forge says its CI lives — `describe`'s `ci.directory` and `ci.also` — or nothing where
    no forge is chosen or it will not say. A stage may write none of these, and a mender may change a workflow
    under them only as it may under `.github/workflows/`. Asked once per process: `describe` needs no network."""
    if script(root) is None:
        return ()
    try:
        done = subprocess.run(argv("describe"), cwd=root, capture_output=True, text=True, timeout=10, check=False)
        ci = json.loads(done.stdout).get("ci") if done.returncode == 0 else None
    except (OSError, ValueError, AttributeError, subprocess.TimeoutExpired):
        return ()
    if not isinstance(ci, dict):
        return ()
    found = [ci.get("directory"), *(ci.get("also") or [])]
    return tuple(path.strip("/") for path in found
                 if isinstance(path, str) and path and not path.startswith("/") and ".." not in path.split("/"))


def argv(*words: str) -> list[str]:
    """`scripts/forge.py` with these words, run by this interpreter: the toolkit's own Python on every OS."""
    return [sys.executable, SCRIPT, *words]
