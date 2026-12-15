"""What a person says or presses to an agent that is not a slice or a captain: the routes behind the agent view.

A slice and a captain are spoken to through their inboxes (`talk_routes`). The agents here have no inbox of
that kind: the feedback reader is a stage whose session the board keeps, and the check of an ask is a
session of the board's own. One router, chained from the bridge, so each agent added to the board is a
branch here and not a line there.
"""
from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from . import console_agents
from .ask_check import route_post as check_post
from .board_read import trunk_of, unlanded
from .feedback_reading import COMMAND as READER
from .fleet import harbour_log
from .logs import run_dir
from .planner_card import plan_again
from .storyboard_card import talking_to
from .trunk_story import fix_asked

TEXT = "text/plain; charset=utf-8"


#: A branch the landing queue takes: a stage's, as `landing.py` names them. Nothing else is ever queued from here.
BRANCH = re.compile(r"^(?:triage|assess|draft|launch|stage)/[A-Za-z0-9][\w.,-]*$")


def land_again(root: Path, branch: str) -> str:
    """Queue a branch the harbourmaster refused, for it to gate and land again: the file `landing.py` writes.
    Only a branch the harbour log says was refused and not landed since, so a press can queue nothing else."""
    refused = {one["branch"] for one in unlanded(harbour_log(root))}
    if not BRANCH.fullmatch(branch) or branch not in refused:
        raise ValueError("that branch is not one the merge agent refused, so there is nothing to land again")
    place = run_dir(root) / "landing"
    place.mkdir(parents=True, exist_ok=True)
    held = {"branch": branch, "message": f"Land {branch} again, asked from the board",
            "t": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}
    (place / f"{branch.replace('/', '__')}.json").write_text(json.dumps(held), encoding="utf-8")
    return f"{branch} is queued: the merge agent runs the full gate on it at its next pass"


def carry_out(root: Path, to: str, verb: str, argument: str) -> str:
    """An order one of the fleet's agents gave at the end of a reply (`console_agents.settle`), carried out as
    the button that does the same thing would be, with the same checks; `ValueError` says why it was not."""
    if (to, verb) == ("merge", "land-again"):
        return land_again(root, argument)
    if (to, verb) == ("planner", "plan-again"):
        return plan_again(root, argument)
    if (to, verb) == ("mender", "fix"):
        if trunk_of(harbour_log(root)).get("state") != "red":
            raise ValueError("trunk is not red, so there is nothing for the mender to fix")
        fix_asked(root, argument[:1000])
        return "the trunk mender is sent again, with what you said, on the merge agent's next pass"
    raise ValueError(f"{verb!r} is not an order the board carries out for the {to or 'project'}")


console_agents.CARRY = carry_out


def route_post(board: Any, where: str, held: dict) -> bool:
    """`/ask/check` and `/ask/back` (`ask_check`); `/feedback/say`, something said to the feedback reader, which
    is the triage stage's kept session carried on; and `/mender/fix`, a person's *Fix it* for a red trunk with
    what they know, placed in the mender's inbox for the harbourmaster; and `/merge/land`, a refused branch
    queued for the gate again; and `/planner/again`, a piece of feedback the planner gave up on given its
    tries afresh. `False` for anything else."""
    if check_post(board, where, held):
        return True
    if where not in ("/feedback/say", "/mender/fix", "/merge/land", "/planner/again"):
        return False
    message = str(held.get("message") or "").strip()
    try:
        if where == "/planner/again":
            board.send(200, plan_again(board.root, str(held.get("slug") or "")), TEXT)
            return True
        if where == "/merge/land":
            board.send(200, land_again(board.root, str(held.get("branch") or "")), TEXT)
            return True
        if where == "/mender/fix":
            fix_asked(board.root, str(held.get("note") or "")[:1000])
            board.send(200, "asked: the trunk mender starts afresh on the harbour's next pass", TEXT)
            return True
        if not message:
            raise ValueError("say something first")
        if refused := talking_to(board, READER):
            raise ValueError(refused if "no session" not in refused else
                             "nothing has been read yet, so there is no reader to say that to: send feedback first")
        board.send(200, board.fitting.tell(message) or "said", TEXT)
    except (ValueError, OSError) as refused:
        board.send(400, str(refused) or type(refused).__name__, TEXT)
    return True
