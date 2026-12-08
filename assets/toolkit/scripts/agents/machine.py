#!/usr/bin/env python3
"""What this machine's owner allows, read by the project's own scripts.

A machine an organisation hosts a board on carries one file, `/etc/slipwai/policy.json`
(`%ProgramData%\\slipwai\\policy.json` on Windows), naming the harnesses and models that may run there and
what a port on it is called from a browser somewhere else. slipwai reads it for the board; these scripts
cannot import slipwai, so this reads the same file for them. No file is no policy, which is every laptop and
every CI runner: nothing here changes what a project does anywhere else.

    python3 scripts/agents/machine.py     # what the policy says, or that there is none
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def where() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "slipwai" / "policy.json"
    return Path("/etc/slipwai/policy.json")


def policy() -> dict | None:
    """The policy, `{}` with no file, or `None` where there is one nobody can read — which allows nothing."""
    try:
        held = json.loads(where().read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None
    return held if isinstance(held, dict) else None


def allows_harness(key: str) -> bool:
    held = policy()
    if held is None:
        return False
    listed = held.get("harnesses")
    return not isinstance(listed, list) or key in listed


def allows_model(harness: str, model: str) -> bool:
    held = policy()
    if held is None:
        return False
    listed = held.get("models")
    mine = listed.get(harness) if isinstance(listed, dict) else None
    return not isinstance(mine, list) or model in mine


def preview(port: int) -> str:
    """What a browser calls a port on this machine: the policy's `preview` with the number in it, else
    `http://localhost:<port>`."""
    template = str((policy() or {}).get("preview") or "")
    if "{port}" in template and template.startswith(("http://", "https://")):
        return template.replace("{port}", str(port)).rstrip("/")
    return f"http://localhost:{port}"


def hosted() -> bool:
    """Whether a browser reaches this machine's ports by another name."""
    return preview(1) != "http://localhost:1"


#: The ports a browser is given on a hosted machine: what its gateway forwards, and its network rule lets in.
PREVIEW_PORTS = range(3000, 10000)


def previews(port: int) -> bool:
    """Whether a browser can be given this port: any on a machine it sits at, one of `PREVIEW_PORTS` on a
    hosted one, so whoever runs the gateway opens one known range and no more."""
    return not hosted() or port in PREVIEW_PORTS


def host_of(address: str) -> str:
    """The host name in an address, for a dev server told which names it may answer to."""
    return address.split("://", 1)[-1].split("/", 1)[0].rsplit(":", 1)[0] if "://" in address else ""


if __name__ == "__main__":
    found = policy()
    print(f"{where()}: " + ("unreadable, so nothing is allowed" if found is None
                             else json.dumps(found, indent=2) if found else "no policy on this machine"))
