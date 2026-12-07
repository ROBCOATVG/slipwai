"""*Open as*: the app Try it runs, opened already signed in as one of its example people.

The Try it card said who to sign in as and gave a password to type, and the app then sent the browser to
the sign-in server Try it runs beside it. That server is on this machine. A browser on another machine —
which is every browser, on a board somebody hosts — is sent to its own `localhost`, where nothing answers.
And nobody trying a slice came to try the sign-in page.

**The board asks the project for that person's sign-in and hands it to the app.** The project's
`try_it.py session <who>` signs in at the server the way it already does to load example data, and prints
the tokens; this redirects the browser to the app with them in the address's fragment, which a browser
keeps to itself: it is not sent to any server and is not in any log. The app's own sign-in module reads it,
in a development build only (`docs/frontend-protocol.md`, *A sign-in handed to the app*). Nothing is
skipped: the service checks those tokens exactly as it checks any other.

**Only into the app Try it is running.** The address to open comes back through the browser, so one that
is not under the running app's own is refused: a link that carried a sign-in anywhere else would be a way
to send one to a stranger.

**Only where the app can take it.** The script says so in its state (`hands_sign_in`); an app from before
this keeps the name and the password, which still work wherever the browser can reach the sign-in server.
"""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

from .page_shell import esc
from .shell_environment import login_environment, project_python
from .try_card import script_of, status

#: The board's route: `/try/as?who=<username>&to=<an address under the running app>`.
ROUTE = "/try/as"
#: What the fragment is called, which is what the app's sign-in module looks for.
FRAGMENT = "handed-sign-in"
#: How long the project's script may take to sign one person in.
PATIENCE = 30.0


def within(app: str, to: str) -> bool:
    """Whether `to` is the running app or a page of it, and carries no fragment of its own."""
    return bool(app) and "#" not in to and (to == app or to.startswith((f"{app}/", f"{app}?")))


def session(root: Path, who: str) -> str:
    """One person's sign-in as the project's script prints it, or a refusal saying why there is none."""
    script = script_of(root)
    if script is None:
        raise ValueError("this project has no scripts/agents/try_it.py. Run `slipwai migrate` to add it")
    try:
        done = subprocess.run([project_python(), "-B", str(script), "session", who], cwd=root,
                              env=login_environment(root=root), capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=PATIENCE, check=False)
    except subprocess.TimeoutExpired:
        raise ValueError(f"signing in as {who} took longer than {PATIENCE:.0f} s") from None
    said = done.stdout.strip().splitlines()
    try:
        held = json.loads(said[-1]) if done.returncode == 0 and said else None
    except ValueError:
        held = None
    if not isinstance(held, dict) or not held.get("access_token"):
        why = (done.stderr.strip().splitlines() or said or ["the script said nothing"])[-1]
        raise ValueError(f"{who} could not be signed in: {why}")
    return json.dumps(held, separators=(",", ":"))


def address(to: str, handed: str) -> str:
    """The app's address with the sign-in in its fragment, where only the browser reads it."""
    return f"{to}#{FRAGMENT}={base64.urlsafe_b64encode(handed.encode('utf-8')).decode('ascii').rstrip('=')}"


def route_get(bridge: Any, where: str, query: str) -> bool:
    """Answer `/try/as` with a redirect into the app, signed in — or say it was not this route."""
    if where != ROUTE:
        return False
    asked = parse_qs(query)
    who, to = (asked.get("who") or [""])[0], (asked.get("to") or [""])[0]
    state = status(bridge.root)
    try:
        if state.get("state") != "ready" or not within(str(state.get("url") or ""), to):
            raise ValueError("Try it is not running an app at that address. Start it from the Voyage tab")
        bridge.sent_to(address(to, session(bridge.root, who)))
    except ValueError as refused:
        bridge.send(400, f'<div class="card"><h2>Could not open the app as {esc(who or "anybody")}</h2>'
                         f"<p>{esc(str(refused))}</p></div>")
    return True
