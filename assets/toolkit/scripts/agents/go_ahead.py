# Written by scripts/shared-modules.py from src/slipwai/go_ahead.py. Do not edit: edit the keel's module,
# run `make shared`, and commit both. A generated project has no slipwai to import, and both runtimes need
# this one — so there is one source and this copy, and `make check-shared` refuses a copy that has drifted.
"""A person's go-ahead to a parked slice or stream: one act, whatever the park waits on.

A park a person must answer said, by its cause, what would let it go on — *send it a word*, *say it is right
as it is*, *a person needs to do what the details ask* — and each was a different thing to find and do: a
message typed into a box, a need ticked, a terminal command for a park of the whole stream. manda's modelling
stream parked on S149's run limit at 00:42 and stayed parked all night with the answer one word away; the
word, once sent, was held because more decisions stood unread than the ceiling allows, under a `/cruise` whose
own inbox says the ceiling parks nothing there. And intake's S141 waited on a fix to the toolkit that only a
person could land, with nothing on its card to say *that is done, carry on*.

So going ahead is one act, planned here and written by whoever offers it — `fleet.py go` from a terminal, the
board's **Go ahead** button — so the two cannot drift:

1. **A need a person ticks is ticked** (`need-done`), for every open park the go-ahead is aimed at. A park
   whose needs are then all met is cleared by the harbourmaster's `needs_met`, as it always was.
2. **A need the fleet checks is left to the fleet.** Its check runs against trunk on the harbourmaster's pass,
   and the park clears when it passes. No word is written past such a need: a `told` clears a park whatever
   its needs (`harbourmaster.told_after_parks`), which would run the slice again before what it waits on had
   landed — S141 would have failed its story a fourth time.
3. **Otherwise a person's `told`**, aimed at the slice or the stream, which the harbourmaster turns into the
   park's `cleared` receipt on its next pass and the captain reads as the answer (`captain.park_answer`).
4. **Held by the decision ceiling**, outside `/cruise`, the go-ahead says so and writes nothing — unless the
   person also marks the decisions read, which is the reading the ceiling asks for, written as the board's
   *Mark read* writes it: a `read` receipt each, never a quiet way round the guardrail.

The pass that clears the park relights the stream (`fleet.relight`). Nothing here starts a process or writes
the harbour log, which has one writer. Both runtimes plan with it, so it imports nothing but the standard
library: the log module is handed in (`logs`, byte-identical in the keel and the toolkit).

    python3 scripts/agents/fleet.py go <stream> [--slice <id>] [--read-decisions] [<note>]
"""
from __future__ import annotations

from dataclasses import dataclass, field
from types import ModuleType
from typing import Any

#: What the told says where a person gave no note of their own.
SAID = "Go ahead"


@dataclass
class Plan:
    """What a go-ahead writes, and what it leaves for whom. `lines` are deck lines, in order."""

    lines: list[Any] = field(default_factory=list)
    #: Parks that clear once the fleet's own check passes on trunk, each with what it waits on.
    waiting_on_fleet: list[tuple[str, str]] = field(default_factory=list)
    #: Why nothing can be written now, or `""`.
    held: str = ""
    #: The parks the go-ahead answers, by timestamp.
    answered: list[str] = field(default_factory=list)


def aimed(logs: ModuleType, park: Any, slice_id: str) -> bool:
    """Whether a go-ahead to `slice_id` (or to the stream, where `""`) is meant for this park: a slice's
    go-ahead answers the parks about that slice — its own, and the stream's written about it — and the
    stream's answers every park of the stream."""
    return not slice_id or logs.about(park, slice_id)


def plan(logs: ModuleType, deck: list[Any], harbour: list[Any], fairway: str, slice_id: str = "", note: str = "",
         over: bool | None = False, unreviewed: list[str] | None = None, read_decisions: bool = False) -> Plan:
    """The lines a person's go-ahead writes into this stream's deck log, from the logs as they stand.

    `over` is whether the decision ceiling holds an answer now (False under `/cruise`, where it parks
    nothing); `unreviewed` the timestamps of the decisions it counts, which `read_decisions` marks read."""
    done = Plan()
    parks = [park for park in logs.open_parks(deck, harbour, fairway) if aimed(logs, park, slice_id)]
    if not parks:
        done.held = (f"nothing of {slice_id} is parked in {fairway}" if slice_id
                     else f"nothing in {fairway} is parked")
        return done
    met = {(str(e.fields.get("parked", "")), int(e.fields.get("need", -1)))
           for e in [*harbour, *deck] if e.kind in ("need-met", "need-done")}
    word = False
    for park in parks:
        done.answered.append(park.t)
        needs = park.fields.get("needs")
        needs = needs if isinstance(needs, list) else []
        fleet_owed = []
        for index, need in enumerate(needs):
            if (park.t, index) in met:
                continue
            if isinstance(need, dict) and need.get("by") == "fleet":
                fleet_owed.append(str(need.get("plain") or need.get("what") or "its check"))
                continue
            done.lines.append(logs.entry("need-done", fairway=fairway, parked=park.t, need=index))
        if fleet_owed:
            done.waiting_on_fleet.append((park.t, "; ".join(fleet_owed)))
        elif not needs:
            word = True
    if word and done.waiting_on_fleet:
        # One told answers every park it is aimed at, the ones still owed a check among them.
        word = False
    if word:
        held = next((logs.answer_held(park, over) for park in parks if logs.answer_held(park, over)), "")
        if held and not (held == "ceiling" and read_decisions):
            done.held = {
                "ceiling": "more of the fleet's decisions stand unread than the ceiling allows, so a go-ahead "
                           "would be held: read them, or mark them read with the go-ahead",
                "review": "this park waits on the fleet's decisions being read, which only the reading lifts",
                "uncounted": "the unread decisions could not be counted, so a go-ahead would be held",
            }[held]
            done.lines = []
            return done
        if held == "ceiling":
            done.lines += [logs.entry("read", fairway=fairway, told=t) for t in unreviewed or []]
        done.lines.append(logs.entry("told", fairway=fairway, message=note.strip() or SAID, by="person",
                                     **({"slice": slice_id} if slice_id else {})))
    return done


def said(done: Plan, fairway: str, slice_id: str = "") -> str:
    """What a go-ahead did, in words for the person who gave it."""
    whom = slice_id or fairway
    if done.held:
        return f"go: {whom} — {done.held}"
    parts = []
    ticks = sum(1 for line in done.lines if line.kind == "need-done")
    reads = sum(1 for line in done.lines if line.kind == "read")
    if reads:
        parts.append(f"marked {reads} decision(s) read")
    if ticks:
        parts.append(f"ticked {ticks} need(s) a person owed")
    if any(line.kind == "told" for line in done.lines):
        parts.append("told it to go ahead")
    for _, what in done.waiting_on_fleet:
        parts.append(f"it goes on once the fleet's check passes on trunk: {what}")
    parts.append("the harbourmaster clears the park and lights the stream on its next pass")
    return f"go: {whom} — " + "; ".join(parts)
