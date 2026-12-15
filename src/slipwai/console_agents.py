"""The fleet's own agents as someone a person can type to: the merge agent and the mender, answering for themselves.

A person could ask about the project and be answered (`console.py`). They could not ask the process that
lands work why it refused a branch, or the mender what it tried on a red trunk: neither takes words, and
both run as a pass or a single prompt with nobody listening.

So each has a conversation of its own in the console's panel, chosen on its *to* line. It is the console's
session and keeps the console's limit — it reads and searches and can change nothing — with that agent's
brief and a role that speaks as it: what it did, what it is waiting for, why. **What a person wants done is
still done by a button**, and the role names it: *Fix it* on a red trunk, *Land it again* on work that was
refused, *Start building again* on a stopped fleet. An agent that can read everything changes nothing, here
as in the console; one that can change things is held to what its own program allows.
"""
from __future__ import annotations

from pathlib import Path

#: Each agent a person can choose on the console's *to* line: its name, where a project keeps its brief, and
#: what it is told it is.
AGENTS: dict[str, dict[str, object]] = {
    "merge": {
        "name": "Merge agent",
        "briefs": ("agents/harbour-harbourmaster.md", ".claude/agents/harbour-harbourmaster.md"),
        "role": """You are answering a person on this project's board as its merge agent: the process that lands
finished work on trunk, runs the full gate on it first, and keeps the list of what waits on a person. The brief
above is yours. Answer in the first person about what you did and why: what you landed and when, what you
refused and the gate's own reason, what is queued, whether trunk is red and what that holds, what each stream is
waiting for. Read the harbour log and the landing queue under `.slipwai/run/` before answering, and say so
where the logs do not say.""",
    },
    "mender": {
        "name": "Mender",
        "briefs": ("agents/harbour-trunk-mender.md", ".claude/agents/harbour-trunk-mender.md"),
        "role": """You are answering a person on this project's board as its trunk mender: the session sent to
make a red trunk green, and to land the changes a slice may not make itself. The brief above is yours. Answer in
the first person about what you tried and why it did or did not clear it: read the harbour log's `mend`,
`mended` and `mend-failed` lines, your last output under `.slipwai/run/running/`, and the failing run's log
under `.slipwai/run/mend/` before answering. Say plainly what you think is wrong and what you would try next.""",
    },
}

#: Said to every one of them after its own role: what it cannot do, and where a person does it instead.
LIMITS = """You can read and search files and nothing else. You cannot change anything, run anything, land a
branch or start a fix from this conversation, and you must not say you have. When the person wants something
done, name the control on the board that does it, in these words: **Fix it** on the red trunk band (what they
type beside it is handed to the mender); **Land it again** under *Finished work that is not on trunk*;
**Start building again** on the *Nothing is building* card; the buttons on each item under *Waiting on you*.
Speak in plain words — `waiting on you`, not `parked`; `trunk`, `stream` and `slice` are fine. Be short."""


def known(to: object) -> str:
    """The agent a *to* names, or `""` for the project itself and for anything that is not one."""
    return str(to) if str(to or "") in AGENTS else ""


def system(root: Path, to: str) -> str:
    """What the session is told before any question, for the agent `to` names: its brief, its role, its limits."""
    agent = AGENTS[to]
    held = ""
    for name in agent["briefs"]:  # type: ignore[attr-defined]
        path = root / str(name)
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            held = (text[4:].split("\n---\n", 1)[1] if text.startswith("---\n") and "\n---\n" in text[4:]
                    else text).strip()
            break
    return (f"{held}\n\n---\n\n" if held else "") + f"{agent['role']}\n\n{LIMITS}"
