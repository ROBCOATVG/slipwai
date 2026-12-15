"""What a person says or presses to an agent that is not a slice or a captain: the routes behind the agent view.

A slice and a captain are spoken to through their inboxes (`talk_routes`). The agents here have no inbox of
that kind: the feedback reader is a stage whose session the board keeps, and the check of an ask is a
session of the board's own. One router, chained from the bridge, so each agent added to the board is a
branch here and not a line there.
"""
from __future__ import annotations

from typing import Any

from .ask_check import route_post as check_post
from .feedback_reading import COMMAND as READER
from .storyboard_card import talking_to

TEXT = "text/plain; charset=utf-8"


def route_post(board: Any, where: str, held: dict) -> bool:
    """`/ask/check` and `/ask/back` (`ask_check`), and `/feedback/say`: something said to the feedback reader,
    which is the triage stage's kept session carried on. `False` for anything else."""
    if check_post(board, where, held):
        return True
    if where != "/feedback/say":
        return False
    message = str(held.get("message") or "").strip()
    try:
        if not message:
            raise ValueError("say something first")
        if refused := talking_to(board, READER):
            raise ValueError(refused if "no session" not in refused else
                             "nothing has been read yet, so there is no reader to say that to: send feedback first")
        board.send(200, board.fitting.tell(message) or "said", TEXT)
    except (ValueError, OSError) as refused:
        board.send(400, str(refused) or type(refused).__name__, TEXT)
    return True
