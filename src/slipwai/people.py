"""Who is at the board, on a board several people share.

A board on somebody's own machine has one person at it, and every record says "you". A hosted board is
shared: the gateway in front of it signs people in and names the login on every request it forwards
(`machine_policy.person`). Here that name is read, believed only from the gateway, and kept for as long
as the request is answered, so that

- a record a person's action writes says whose it was (`PERSON`, beside what the record already says);
- a page says "you" for the person reading it and the login for anybody else (`named`);
- an agent the action starts names that person on every commit it makes (`environment`, and the
  project's `.githooks/prepare-commit-msg`).

Where no gateway is named, nobody is: no record carries a login, every page says "you" as it always did, and
no commit gains a line.
"""
from __future__ import annotations

import json
import re
import threading
import urllib.request
from contextvars import ContextVar
from pathlib import Path
from typing import Any

from .logs import Entry
from .machine_policy import person as gateway

#: The field a record carries the login in, beside what it already said (`by`, `from`).
PERSON = "person"
#: A GitHub login: what the gateway signs people in with.
LOGIN = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,37}[a-z0-9])?")

#: Who the request being answered on this thread is from.
_current: ContextVar[str] = ContextVar("person", default="")
#: Who last acted in each project, for what that action starts on a thread of its own.
_last: dict[Path, str] = {}
#: Each login's GitHub address for commits, once looked up.
_addresses: dict[str, str] = {}
_lock = threading.Lock()


def heard(headers: Any, peer: str) -> str:
    """The login a request names, where it came from the gateway; `''` otherwise."""
    named = gateway()
    if named is None or peer != named[1]:
        return ""
    login = str(headers.get(named[0]) or "").strip().lower()
    return login if LOGIN.fullmatch(login) else ""


def hear(handler: Any, root: Path | None = None) -> None:
    """Who the request `handler` answers is from, kept for as long as it is answered; with the project it
    acts in, remembered there too, before the action is taken: what it starts asks who as it starts."""
    at(heard(handler.headers, handler.client_address[0]))
    if root is not None:
        acted(root)


def at(login: str) -> None:
    """The person this thread's request is from, until the next request on it says otherwise."""
    _current.set(login)


def who() -> str:
    """The person this thread's request is from, or `''` where nobody is named."""
    return _current.get()


def acted(root: Path) -> None:
    """Remember who acted in this project, for anything their action starts after the request has ended."""
    if login := who():
        with _lock:
            _last[Path(root).resolve()] = login


def forget(root: Path) -> None:
    """Who last acted in a project, let go of: the project was deleted, and one made again in its place
    starts with nobody (`project_removal.py`)."""
    with _lock:
        _last.pop(Path(root).resolve(), None)


def starter(root: Path | None) -> str:
    """Who an agent started in this project is started for: whoever's request this is, else the last
    person to act there."""
    if login := who():
        return login
    if root is None:
        return ""
    with _lock:
        return _last.get(Path(root).resolve(), "")


def stamped(record: dict[str, Any]) -> dict[str, Any]:
    """`record` with the person this request is from, where one is named and the record names nobody."""
    login = who()
    return {**record, PERSON: login} if login and PERSON not in record else record


def mark() -> dict[str, str]:
    """The field a record carries the person this request is from in, or nothing where nobody is named."""
    login = who()
    return {PERSON: login} if login else {}


def theirs(one: Entry) -> Entry:
    """A line a person's action writes, with that person on it where a board people share names one."""
    one.fields.update(mark())
    return one


def named(login: object, you: str = "you") -> str:
    """A record's person as the reader sees it: `you` for themselves, and for a record that names nobody,
    which is every record on a machine one person sits at; `@login` for anybody else."""
    login = str(login or "")
    return you if not login or login == who() else f"@{login}"


def address(login: str) -> str:
    """The address GitHub credits a login's commits to: `<id>+<login>@users.noreply.github.com`, looked up
    once, or the login's bare noreply address where GitHub cannot be asked."""
    with _lock:
        if login in _addresses:
            return _addresses[login]
    found = f"{login}@users.noreply.github.com"
    try:
        request = urllib.request.Request(f"https://api.github.com/users/{login}",
                                         headers={"Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(request, timeout=5) as answer:  # noqa: S310 — a fixed https address
            number = json.load(answer).get("id")
        if isinstance(number, int):
            found = f"{number}+{login}@users.noreply.github.com"
    except (OSError, ValueError):
        pass
    with _lock:
        _addresses[login] = found
    return found


def environment(root: Path | None) -> dict[str, str]:
    """What a child started in this project is told about the person it is started for, if anyone: the
    project's `prepare-commit-msg` hook names them on every commit."""
    login = starter(root)
    if not login:
        return {}
    return {"SLIPWAI_PERSON": login, "SLIPWAI_PERSON_EMAIL": address(login)}
