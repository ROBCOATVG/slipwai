#!/usr/bin/env python3
"""The captain: the outer loop for one fairway, and the thing that believes the log rather than the agent.

`cruise.py` ran one iteration per checkout and trusted what the iteration said about itself. It died at
iteration two, and the seventeen iterations that followed ran from interactive sessions and wrote nothing —
so the checkpoint still said "iteration 2" while twenty slices merged. The inversion this file is built on
falls straight out of that: **a stage that wrote no line made no progress**, and every control here reads
lines rather than asking the thing being controlled how it is getting on.

Each turn it: fetches trunk and both logs; derives the fairway's state from its own `claimed` and `merged`
lines; takes a `fix-trunk` ahead of anything new where the harbourmaster has sent one, because a trunk this
fairway reddened is worth more than any slice it could start; otherwise picks the next slice in split order
that `clearance.py` allows; writes `claimed`; dispatches `/sail`
for that slice in its berth — a headless session of the installed harness, asked for `/sail <slice>
fairway=<name>`; watches the deck log while it runs; reads the inbox at every boundary and
enforces the receipt; asks the harbourmaster for the merge, because a captain holds no credential; and
writes `merged` against the commit the answer names.

**Nothing it relies on is in the agent's answer.** Progress is a new line in the deck log. A stage that has
written nothing for its wall budget is ended and `parked` with the reason — not because the agent said it was
stuck, which a stuck agent cannot say, but because the log stopped.

**And a slice is through its gate only when the log says so, in lines written during this turn.** That rule
was applied to the wall budget and nowhere else, so the first real run had `/sail` print a help message,
exit 0, and this file write `claimed`, then `request: merge`, and report the slice through its gate — with
no `mark-set` and no `demo` anywhere. What closes a slice now is every mark the chart says it `sets`, plus a
`demo`, all after the index this turn started at. *During this turn* is the whole of it: without it a retry
passes on the previous turn's lines, which is the same fault as a cursor that outlives its log.

A demo that came back `behaviour` or `implementation` is not a park, it is a retry. The person who sent it
back is present and has just written notes, and parking would ask them to come back and restart a fairway
before anything acts on them. `/sail` re-enters at the first incomplete stage, so a retry resumes at the
demo rung with the notes in the slice. `attempts` in `harbour.json` bounds it; when it is spent the fairway
parks naming the verdict and the count.

**An open question is a park with the question in it, and the answer becomes the decision.** A stage that
meets a product question it may not guess past writes a `question` line and ends; the gate used to read
that as *wrote no `mark-set`*, which sent a person to look for a slice that was never built. Now the park
names the question, `/cruise-tell` with the answer clears it, and the captain writes the `decision` line
carrying the question's `id` before it re-dispatches — so the resumed `/sail` finds the question answered
in the log rather than in somebody's memory, and clearance stops saying *awaiting decision*.

**A stop is a line, and the slice it interrupted is carried on.** `fleet.py stop` is a SIGTERM, and a captain
with no handler for it died where it stood: the `/sail` it had dispatched ran on with nothing watching it,
the claim stayed taken, and the log said nothing — so the next captain lit on the same machine took its own
claim back, found no park to resume from, stepped past the claimed slice and said *nothing to start* for
ever. Now the signal ends the running stage, `stopped` names the slice, the claim is given back once that
line has travelled, and a slice claimed and not merged is resumed whatever interrupted it.

**Every ready slice runs, each in a berth of its own, up to what the harbour gives this fairway.** The
captain used to dispatch `/sail <slice>` once a turn — the single-slice form, "that slice, and nothing
else" — so a fairway of twenty-two independent slices ran them one after another while a person typing
`/sail` had all twenty-two fanned out. Now a turn starts every slice `clearance.py` admits and the slice
graph lets run together, up to the `slots` the harbourmaster has given this fairway (`abreast.py` is the
rule; a fairway it has said nothing about runs one), and refills from the ready set as each one merges or
parks while any is still running. Each slice is a thread here with its own session, berth (`moorings.py`),
stage bound, retries, `.working` marker, gate and merge request; this process stays the one writer of the
fairway's log, under one lock, because the slices' threads are the only other hands on the file and a lock
in one process is the whole of what serialising them takes. Threads rather than a poll loop because the
slice's own path — dispatch, watch, retry, ask, wait — was already a sequence written for one slice, and
the wait in each step is a process or a file, never this interpreter. A park on one slice holds that slice
and not its siblings; a stop ends every one and writes a `stopped` line for each.

**A hook never costs the rung.** The extension hook points fire around each rung, at each boundary and before
a merge; `hooks.py` always exits 0 for them, and the captain does not read their output. A hook is a second
belt, and a second belt that can stop the run is the thing it was meant to be instead of.

Standalone and dependency-free: this runs inside a generated project, which has no slipwai to import.
"""
from __future__ import annotations

import argparse
import contextlib
import dataclasses
import fnmatch
import json
import os
import queue
import re
import shlex
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import abreast  # noqa: E402
import careen  # noqa: E402 — the fairway's last slice, and the list it closes
import captain_agent  # noqa: E402
import captain_events  # noqa: E402
import captain_orders  # noqa: E402
import captain_rules  # noqa: E402
import claims  # noqa: E402
import clearance  # noqa: E402
import drive  # noqa: E402
import evidence  # noqa: E402 — whether a demo and a seed are still evidence of the branch's head
import fleet  # noqa: E402
import harness  # noqa: E402
import inbox  # noqa: E402
import logs  # noqa: E402
import moorings  # noqa: E402
import stuck  # noqa: E402
import talk  # noqa: E402
import travel  # noqa: E402

try:  # the harbourmaster's predicate for a capability's last slice; without it the captain learns from the refusal
    import capabilities  # noqa: E402
except ImportError:  # pragma: no cover - a toolkit older than the capability hold
    capabilities = None  # type: ignore[assignment]


def project_root() -> Path:
    for candidate in HERE.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return HERE.parents[1]


ROOT = project_root()
HARBOUR = ROOT / "harbour.json"
HOOKS = ROOT / "scripts/extensions/hooks.py"
#: The ladder itself. A harness whose print mode resolves this project's slash commands is asked `/sail`;
#: every other is asked to read this file and follow it.
DRIVE_COMMAND = ROOT / "commands/sail.md"
#: What the careen slice runs instead: the fairway's hardening slice has its own command (`careen.py`).
CAREEN_COMMAND = ROOT / "commands/careen.md"
#: Whether this run is under `/cruise`, and who answers its product questions — `commands/cruise.md`.
CRUISE = ROOT / ".specify/cruise.json"
#: The `decide` values under which a product question is decided here rather than parked for a person.
DECIDES = ("recommended-first", "skipper-always")
#: The owner a cruising run puts an open question to, and the brief it decides by.
SKIPPER = "sail-decide-skipper"
SKIPPER_BRIEF = ROOT / f"agents/{SKIPPER}.md"
#: How often a heartbeat is written while a slice is being worked. Short enough that a fleet board can tell a
#: wedged berth from a slow one, long enough that it is not most of the log.
HEARTBEAT = 60.0
#: How often the deck log is re-read while `/sail` runs. The log is the only progress signal there is.
POLL = 2.0
#: Deck kinds that are never a slice's progress: what the captain program says about its own agent.
NOT_PROGRESS = ("noted",)
#: How often a turn with room to spare asks clearance again when nothing has woken it. A sibling's
#: `mark-set` clears a slice without ending anything, so it wakes nobody; asking at every poll would be
#: the chart parsed and trunk's history read every two seconds for an answer that changes by the minute.
LOOK = 15.0
#: Used where `harbour.json` is absent or unreadable — the file is the answer, and these keep the loop
#: bounded while somebody fixes it rather than letting an unbounded stage be the cost of a typo.
DEFAULT_STAGE_MINUTES = 30
#: Re-dispatches of `/sail` for one slice, where `harbour.json` does not say. `half-ahead`'s number, which
#: is what a fresh harbour is at.
DEFAULT_ATTEMPTS = 2
#: The verdict that closes a slice, and the two that send it back. `logs.VERDICTS` is the whole set.
ACCEPTED = "accepted"
#: How often the harbour log is re-read while waiting for an answer to a request.
ANSWER_POLL = 2.0
#: What a turn can say that ends the run rather than inviting another: a park is a person's to clear, there
#: is nothing to start, or another machine holds this fairway and nothing here changes that by waiting.
STOPS = (" is parked — ", " is paused until ", "nothing to start", " is held by ", " yields its berth to ")
#: What a park waits on, as `waiting` says it, against the one-word cause the record carries.
CAUSE_OF_WAIT = {"decision-review": "ceiling", "green-trunk": "trunk"}
#: What a park the captain writes says first to a person, by its cause: one or two sentences in plain UK
#: English with no paths or ids, held to `logs.unplain` by the tests as every `plain` line is where it is
#: written. Its `why` stays the captain's own words, under *Details*. Before these, every park the captain
#: wrote rendered with the note that its wording was the agent's own (#172).
PARK_PLAIN = {
    "question": "This slice has stopped on a product question that nobody here can decide. Once it is "
                "answered, the captain carries on with it.",
    "gate": "This slice has used every run it is allowed without finishing the work its step owes. A person "
            "needs to look at what went wrong before it runs again.",
    "silence": "The session working on this slice went quiet for too long, so the captain ended it. A person "
               "needs to look at what it was doing before it runs again.",
    "exit": "The session working on this slice stopped with an error before it finished. A person needs to "
            "look at what went wrong before it runs again.",
    "demo": "The demo of this slice was sent back, so it needs changing before it can merge. Say what should "
            "change, or that it is right as it is.",
    "limit": "The coding agent will not take on more work for now. This slice waits, and starts again by "
             "itself when the limit lifts.",
    "host": "This slice needs a change that only a person may make. It carries on once that change is in place.",
    "ceiling": "Too many of the fleet's decisions are waiting to be read. This slice carries on once a person "
               "has read enough of them.",
    "trunk": "The main branch is failing its checks, so nothing can merge yet. This slice carries on by itself "
             "once the checks pass again.",
    "budget": "This slice has used the time set aside for its step. A person decides whether it gets more.",
    "other": "The captain has stopped this slice for a person to look at. The details say why, in the "
             "captain's own words.",
}
#: The park a slice gets when it has been run as often as it may be between a person's words: `gate` by
#: cause, but not the same thing as running out of attempts at a gate, so it says what lets it run again.
SPENT_PLAIN = ("This slice has been run as many times as it may be without a person saying anything to it. "
               "Press Go ahead, or send it a word, and it runs again.")
#: Why a run costs no attempt where it only seeds a story again: the merge was refused because a commit
#: followed the seed, which is a minute's work and nothing the slice got wrong. One slice spent its last run
#: on exactly that and then had none left for the work its merge still owed.
SEED_BEHIND = "it only seeded its story again"
#: What the harbourmaster's refusal says where that is the reason (`harbourmaster.py`, the evidence check).
SEED_BEHIND_SAID = "is not evidence of the branch's head"
#: How many ceilings' worth of runs a slice may have between a person's words where every one of them moved
#: its branch: the bound on a slice that is always doing something and never done.
RUNS_AT_MOST = 4
#: Why the one run a stopped slice is given before a person is asked costs no attempt, and how that run is
#: known in the log: a `dispatched` line whose `free` says this.
SECOND_LOOK = "a second look after it stopped"
#: The causes a second look cannot answer, because nothing on the slice's branch changes them. A session
#: that went quiet or fell over is not one of them: the look is told that is what happened, and to find out
#: why before it does anything else, which no retry was.
NO_LOOK = ("question", "limit", "host", "ceiling", "trunk", "budget")
#: What the second look is told. Not the ladder again: the runs before it did that and stopped.
SECOND_LOOK_BRIEF = (
    "a second look, not another run of the ladder. The fleet stopped this slice: {why}. Before a person is "
    "asked, find out why it keeps stopping and put that right on this branch. Read what the earlier runs "
    "left: `git log` here, the slice's tasks.md, the last lines about it in the stream's log. Fix the cause "
    "and not the symptom: a seed behind the head is seeded again, a gate that fails is run and what it names "
    "is fixed, a record that is owed is written, a file the forge refuses is taken out of the branch's "
    "history. Then carry on to the merge. Stop only where no change on this branch can put it right, and "
    "then say in your last message exactly what is needed and from whom")
#: The park a slice gets when its merge was refused twice for one thing and its own run between them changed
#: nothing on the branch: asking a third time would be the same answer, and what the run said is the news.
UNMOVED_PLAIN = ("This slice's merge was turned down twice for the same reason, and the session sent to fix it "
                 "changed nothing. The details end with what that session said it needs.")
#: A park that holds a whole stream because its work did not travel with it from another machine.
STRANDED_PLAIN = ("This stream was taken over from another machine, and the work in progress there did not "
                  "come with it. A person needs to bring that work across, or say to start the slice again.")
#: A park that holds a stream because two of its slices wait on each other.
KNOT_PLAIN = ("Two slices in this stream each wait on the other, so neither can start. A person needs to "
              "change the split so that one of them can go first.")
#: What a need the captain carries says first, where the words it was given are not plain enough to lead with.
NEED_PLAIN = "A person needs to do what the details ask before this slice can go on."
#: A need's own words lead only where they are this short: one or two sentences, not a paragraph.
PLAIN_LONGEST = 240


def need_plain(said: str) -> str:
    """The plain line a need the captain carries leads with: the words it was given, where they pass
    `logs.unplain` and are a sentence or two, and otherwise `NEED_PLAIN`, the words staying its `what`."""
    said = " ".join(said.split())
    sentences = [one for one in re.split(r"(?<=[.!?])\s+", said) if one]
    return said if said and not logs.unplain(said) and len(said) <= PLAIN_LONGEST and len(sentences) <= 2 \
        else NEED_PLAIN


#: A need that is another slice's merge, as a captain writes one: `QST29 merged to trunk; then retry QST19`.
AFTER_MERGE = re.compile(r"^\s*(?:slice\s+)?`?([A-Za-z][\w.-]*)`?\s+(?:is\s+|has\s+)?(?:merged|landed|on trunk)\b",
                         re.IGNORECASE)
#: What the board leads such a need with.
AFTER_MERGE_PLAIN = ("This waits for another piece of work to be merged first. It carries on by itself once "
                     "that happens.")


def merge_awaited(said: str) -> str:
    """The slice whose merge these words wait for, where they open by naming one the chart holds; or `""`."""
    named = AFTER_MERGE.match(said)
    if named is None:
        return ""
    try:
        charted, _ = clearance.chart()
    except (SystemExit, OSError, AttributeError, ValueError):
        return ""
    return named.group(1) if named.group(1) in (charted.get("slices") or {}) else ""


def person_need(said: object) -> dict[str, object]:
    """A need as the captain carries it: its words, who ticks it, and its plain line. A person's — but for
    one that waits on another slice's merge, which the harbourmaster ticks when that slice lands.

    One project's captain parked QST19 and QST20 on *QST29 merged to trunk; then retry*: QST29
    merged five hours later and both waited a day and a half more, for a person to say what the log said."""
    awaited = merge_awaited(str(said))
    if awaited:
        return {"what": str(said), "by": "fleet", "check": {"kind": "merged", "slice": awaited},
                "plain": AFTER_MERGE_PLAIN}
    return {"what": str(said), "by": "person", "plain": need_plain(str(said))}


#: Minutes a harbour may be *silent* for before a wait on it is a park, where `harbour.json` does not say.
#: `half-ahead`'s number. Silence and not elapsed time: see `await_answer`.
DEFAULT_WAIT_MINUTES = 60
#: What a slice's branch is called, which `check-slice-scope` holds every branch to and the harbourmaster
#: rebases. A taken-over stream's branch arrives under this name, because that is the name `/sail` expects
#: to find its own work on.
BRANCH = "slice/{slice}"
#: The fairway and feature this captain is on, and whether a stop is being honoured.
ON: dict[str, str] = {}
#: What a captain's park at the decision ceiling says it waits on — the harbourmaster's word for it.
REVIEW = "decision-review"
#: Every slice in flight, each with the session running it, its berth, and whether it is waiting on a merge
#: answer — what a stop ends and names, and what back-pressure reads. Empty between slices: a captain that
#: has written no `claimed` has nothing to name and, until its claim is taken, no right to write at all.
FLIGHT: dict[str, dict[str, object]] = {}
#: Held around every read and append of the deck log. Several slices' threads write into one file, and the
#: rule that makes every reader safe is one writer per file — one process, and inside it one lock.
LOCK = threading.RLock()
#: Set by a stop, and read by every slice's thread at each poll, so each one ends its own session and
#: leaves without writing anything after the stop: the `stopped` lines are the main thread's to write.
STOP = threading.Event()
#: What a slice's next run is told before it starts: the questions the skipper decided while it was parked.
TOLD: dict[str, str] = {}
#: What wakes the turn between polls: a slice's thread finishing, or one leaving its merge wait, which is
#: when a fairway held back by its pending merge may start its next slice.
BOUNDARY: queue.Queue[str] = queue.Queue()


#: Slices a person stopped during this turn: back in the queue, and not started again by the turn that
#: stopped them — a stop that the next look undid at once would be a restart, which is not what was asked.
LET_GO: set[str] = set()
#: The stream's captain agent, where `harbour.json` says it has one (`captain.agent`); None is the program
#: alone, deciding every choice by `captain_rules` exactly as it did before there was an agent.
HELM: captain_events.Helm | None = None
#: What the captain program has said in the deck log about its agent, each once: its failure, once a process.
NOTED: set[str] = set()
#: Held while the agent is let go: the main thread and one of the agent's own can find it failed at once.
FAILING = threading.Lock()
#: The driver's own ruling on what a slice's session asks, put back wherever the agent is let go.
RULING = drive.ruling
#: The warnings each slice in flight has already woken the captain for, so one warning wakes it once.
STUCK: dict[str, dict[str, float]] = {}
#: How long a warning must have been clear before it wakes the captain again: a quiet slice that writes a line
#: and goes quiet again is one warning, not one every eight minutes.
CLEAR = 30 * 60.0


class Halted(Exception):
    """One slice was paused or stopped through its conversation, not the whole captain. (how, by, why)."""

    def __init__(self, how: str, by: str, why: str) -> None:
        super().__init__(f"{how} by {by}" + (f": {why}" if why else ""))
        self.how, self.by, self.why = how, by, why


class Stopped(BaseException):
    """The captain was asked to stop. Raised by the SIGTERM handler wherever the captain is, so that every
    `finally` between there and `main` runs — the one in `dispatch` that ends the stage, and the one in
    `main` that gives the claim back. Not an `Exception`, as `KeyboardInterrupt` is not: no `except Exception`
    anywhere — the boundary around the captain agent, a reader of the run folder, one yet to be written — can
    take a stop for a fault and carry on past it. What must run on the way out is in a `finally`."""


def on_term(signum: int, _frame: object) -> None:
    """The first SIGTERM is a stop; a second, while the first is being honoured, is *now*.

    The second matters because honouring the first waits for the final line to travel, up to the wait
    bound, and a person who asks twice has said they will not wait for it. The claim is then kept, which is
    what the lease is for.
    """
    if ON.get("stopping"):
        raise SystemExit(128 + signum)
    ON["stopping"] = "yes"
    STOP.set()
    raise Stopped()


def harbour() -> dict:
    try:
        held = json.loads(HARBOUR.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def cruising() -> str:
    """The `decide` a cruising run answers product questions by, or `""` where nobody decides them here.

    The captain dispatches `/sail` — the ladder a person drives — and `/sail` hands an open question back to
    whoever is at the wheel. Under `/cruise` nobody is: `.specify/cruise.json` says the skipper is the owner,
    and hr-test-2 parked three slices on thirteen questions for a person with `enabled: true` and
    `decide: recommended-first` in that file, because nothing told the session which run it was in.
    """
    try:
        held = json.loads(CRUISE.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return ""
    if not isinstance(held, dict) or held.get("enabled") is not True:
        return ""
    decide = str(held.get("decide") or "recommended-first")
    return decide if decide in DECIDES else ""


def cruise_note(decide: str) -> str:
    """What a cruising session is told about the questions it meets, in the words `commands/cruise.md` uses."""
    return (f"\n\nThis run is under /cruise, with `decide: {decide}`: nobody is at the wheel, so a product "
            f"question the artifacts do not settle is not parked for a person. Decide it as "
            f"`commands/cruise.md` *Decisions* says — "
            + ("the host where the stage recommends an answer or a standing decision covers it, otherwise "
               if decide == "recommended-first" else "")
            + f"a fresh `{SKIPPER}` delegate — write the entry as its own decisions/D<n>.md under a number "
              f"from `python3 scripts/agents/ids.py reserve decision`, write the decision into the artifact "
              f"the stage owns, write the `decision` line carrying the question's `id` with `decided_by` "
              f"naming who decided, and carry on. Park only on a question the skipper answers `unavailable` "
              f"— a fact nobody here has — or one a constitution MUST rules out.")


def stage_bound() -> float:
    """Seconds a stage may write nothing before it is ended. The longest stage's budget, because the captain
    cannot tell from outside which stage is running — only that the log has stopped."""
    stages = harbour().get("stages")
    minutes = [row.get("minutes") for row in stages.values()
               if isinstance(row, dict)] if isinstance(stages, dict) else []
    found = [one for one in minutes if isinstance(one, int | float) and one > 0]
    return (max(found) if found else DEFAULT_STAGE_MINUTES) * 60.0


def attempts() -> int:
    """Re-dispatches of `/sail` one slice may have. `0` means one run and no retry."""
    held = harbour().get("attempts")
    return held if isinstance(held, int) and held >= 0 else DEFAULT_ATTEMPTS


def wait_bound() -> float:
    """Seconds a wait may go with the harbour log silent before it is a parked line with a reason."""
    held = harbour().get("wait_bound")
    return (held if isinstance(held, int | float) and held > 0 else DEFAULT_WAIT_MINUTES) * 60.0


def harbour_entries() -> list[logs.Entry]:
    """Every machine's harbour log as one history, or nothing where it cannot be read.

    Read rather than refused, unlike this fairway's own deck log: a harbour log is somebody else's file and
    a captain that stopped dead because of a line in one would be stopped by another machine's fault.
    """
    try:
        return logs.harbour_fold(ROOT)
    except (logs.Unreadable, OSError, UnicodeDecodeError):
        return []


def fix_owed(fairway: str, found: list[logs.Entry]) -> logs.Entry | None:
    """A `fix-trunk` for this fairway that it has not answered, or None — `abreast.fix_owed` is the rule.

    The harbourmaster sends the order because it wrote the `merged` line for the commit that went red, so it
    knows whose it was. A captain takes it at its next turn, ahead of any new slice, because a trunk this
    fairway reddened is worth more than anything else it could start.
    """
    return abreast.fix_owed(fairway, found, harbour_entries())


def red_trunk() -> logs.Entry | None:
    """The `trunk-red` line where trunk is red now, by the harbour's last word on it, or None.

    **A red trunk stops the line** (phase 25, minimumCD's rule): nothing new starts and nothing carried
    over is taken up again until it is green, because everything built meanwhile is built on a trunk that
    does not pass. The harbourmaster sends the trunk mender; a captain holds. A slice already under way is
    left to finish its run and waits at the merge, which is refused on red, because ending a session
    mid-stage throws away work the green trunk will want.
    """
    for entry in reversed(harbour_entries()):
        if entry.kind == "trunk-green":
            return None
        if entry.kind == "trunk-red":
            return entry
    return None


def answered(request: str, since: str = "") -> logs.Entry | None:
    """The harbourmaster's answer to this request, or None while there is not one yet.

    `since` is when the request was written, given where this id has been asked before: an answer older
    than that is the answer to the earlier asking. A slice's merge requests are numbered from nought at
    every run, so lean-coffee-club's MT5, refused on a red trunk one evening, was told *refused: trunk is
    red* the next morning by the same line, in the second it asked — while the harbourmaster gated and
    merged it. The stream parked for a person on a slice that was on trunk.
    """
    return next((e for e in reversed(harbour_entries())
                 if e.kind in ("granted", "refused") and str(e.fields.get("request", "")) == request
                 and e.t >= since), None)


def await_answer(request: str, bound: float, since: str = "") -> logs.Entry | None:
    """Wait for the answer to one request. None where the harbour went silent for the bound.

    A captain holds no credential, so this is the one place its own progress depends on another process —
    and a wait with no bound is indistinguishable from a run that has stopped, which is why there is one.

    **What the bound is on is silence, not elapsed time**, which is the same inversion as everything else
    here: a process that wrote a line made progress. A harbourmaster's answer to a merge is on the far side
    of a fetch, a rebase and the project's whole `make verify`, and every one of those is a different length
    on a different machine — so a clock started at the request is a clock measuring the gate rather than the
    harbourmaster's health, and the number that works on a laptop parks a merge that is being gated at that
    moment on a loaded runner. Any new line in the harbour log is the harbour saying it is still there, and
    it starts the bound again. What still parks is a harbour that has stopped writing altogether, which is
    the failure the bound exists for and the only one it can honestly detect.
    """
    seen = len(harbour_entries())
    until = time.monotonic() + bound
    while True:
        # Every poll, because the answer can only come from a harbourmaster that is running, and one that
        # died while this waited would otherwise cost the slice its gate at the end of the bound.
        if STOP.is_set():
            raise Stopped()
        keep_harbourmaster()
        found = answered(request, since)
        if found is not None:
            return found
        count = len(harbour_entries())
        if count > seen:
            seen, until = count, time.monotonic() + bound
        if time.monotonic() >= until:
            return None
        time.sleep(ANSWER_POLL)


def keep_harbourmaster() -> None:
    """Start the harbourmaster again where it has died, and say so.

    Every captain checks, because nothing else would: `fleet.py relight` never starts one, and the
    harbourmaster is the only thing that fills free berths and answers a merge. `fleet.relight_harbourmaster`
    holds the one-harbourmaster rule — it restarts only what a pid file says was started and is now gone,
    and only one of two captains that both noticed does it.
    """
    pid = fleet.relight_harbourmaster()
    if pid is not None:
        print(f"captain: the harbourmaster had stopped, so it was started again, pid {pid}. Its output is "
              f"in .slipwai/run/running/harbourmaster.out", flush=True)


def deck(feature: str, fairway: str) -> Path:
    return logs.deck_path(ROOT, feature, fairway)


def stream_log(fairway: str) -> str:
    """The stream's one log, from the project's root, which is a path a berth reads too: under the chart's
    feature, where this captain writes its claims, whatever feature the slice in hand is of."""
    feature = ON.get("feature") or clearance.chart()[1]
    return deck(feature, fairway).relative_to(ROOT).as_posix() if feature else ""


def strays() -> list[logs.Entry]:
    """What sessions wrote to a file of this stream's name under another feature, before they were told where
    the stream's log is: read for the questions and decisions in it, never written. One nobody can read is none."""
    fairway = ON.get("fairway", "")
    if not fairway:
        return []
    own, found = deck(ON.get("feature", ""), fairway).resolve(), []
    for path in logs.streams(ROOT).get(fairway, []):
        if path.resolve() != own:
            try:
                found += logs.fold(path.read_text(encoding="utf-8").splitlines())
            except (OSError, UnicodeDecodeError, logs.Unreadable):
                continue
    return found


def entries(feature: str, fairway: str) -> list[logs.Entry]:
    path = deck(feature, fairway)
    if not path.is_file():
        return []
    try:
        with LOCK:
            text = path.read_text(encoding="utf-8")
        return logs.fold(text.splitlines())
    except logs.Unreadable as fault:
        raise SystemExit(f"captain: {path} cannot be read ({fault}). The log is the state, so this is not "
                         f"something to carry on past: fix the line and start the captain again")


def write(feature: str, fairway: str, entry: logs.Entry) -> None:
    """Append one line to this fairway's own log. One writer per file — this process — and inside it one lock,
    because several slices' threads append at once and an interleaved half-line is a log nobody can fold."""
    path = deck(feature, fairway)
    path.parent.mkdir(parents=True, exist_ok=True)
    with LOCK, path.open("a", encoding="utf-8") as handle:
        handle.write(entry.line())


def state(found: list[logs.Entry], fairway: str = "") -> tuple[str, dict[str, str]]:
    """(why the whole fairway is parked, each slice parked on its own) — as its own lines say.

    A park naming a `slice` holds that slice alone: its siblings were never waiting on its question, and a
    fairway that stopped for it would be one person's answer costing every other slice its afternoon.
    """
    name = fairway or next((str(e.fields.get("fairway", "")) for e in found), "")
    parks = logs.open_parks(found, harbour_entries(), name)
    whole = logs.fairway_parks(parks)
    return (str(whole[-1].fields["why"]) if whole else ""), logs.held_slices(parks)


def paused_until(found: list[logs.Entry], fairway: str, whole: bool = False) -> str:
    """When this fairway's pause lifts, as a clock, or `""` where it is not paused.

    `whole` asks about the park that holds the fairway itself; otherwise about the slices parked on their
    own. Paused is every open park lifting by itself — a `limit`, or an `until` still ahead — and none
    standing on a person: one slice waiting on a person beside seven waiting on the harness is a stream
    that is parked, and saying paused would hide the one that needs somebody.
    """
    parks = logs.open_parks(found, harbour_entries(), fairway)
    parks = logs.fairway_parks(parks) if whole else [e for e in parks if e.fields.get("slice")]
    if not parks:
        return ""
    lifting = logs.paused(parks)
    if len(lifting) != len(parks):
        return ""
    latest = max(str(e.fields.get("until") or "") for e in lifting)
    return local_clock(latest) if latest else "the harness says when"


def displaced_by(fairway: str) -> str:
    """The fairway holding the berth this one would have had, or `""` while it still has one — slice 18.2.

    `boilers` is how many berths are lit at once and the harbour's fairway priority is which streams get
    them, so a person who moves a stream up while a run is going pushes another one below the line. This is
    what that captain reads to find out, and it reads it at a slice boundary rather than at once: a stage
    ended half-way to free a berth has freed nothing and lost the work.

    **Only where another fairway is actually holding a berth.** An unbounded harbour lights everything and
    displaces nobody; `boilers: 0` lights nothing, which is the telegraph at `stop` and is a different
    question from priority — a captain stopping because the whole harbour stopped is not a captain yielding
    to a stream, and writing a `yielded` line naming nobody would say it was.
    """
    given = abreast.granted(harbour_entries(), fairway)
    if given is not None:
        # The harbourmaster has shared the boilers out, and its line is the answer: a fairway it gave
        # nothing, with work, names the fairway the slot went to. Read before the older rule below, which
        # assumed one session per captain and would yield a berth the allocation had just given it.
        return str(given.fields.get("to", "")) if not given.fields.get("slots") else ""
    held = harbour().get("boilers")
    if not isinstance(held, int) or isinstance(held, bool) or held <= 0:
        return ""
    charted, _ = clearance.chart()
    order = clearance.fairway_order(charted, clearance.preferred_fairways(HARBOUR))
    lit = order[:held]
    return "" if not lit or fairway in lit or fairway not in order else lit[-1]


def next_slices(fairway: str, beside: list[str]) -> tuple[list[str], str]:
    """Every slice this fairway may start now beside the ones in flight, in split order, and why there is
    none where there is none.

    Split order, not sorted order: wiring is the one place two slices can depend on each other's having run,
    and the chart's own order is the order the split agreed. **Which slices may start is clearance's
    answer** — every `depends_on` merged, every mark steered by set, no question open, no park — and which of
    them may run *together* is the slice graph's `parallel_ok_with`, read by `abreast.ready`. Nothing here is
    a second definition of either.
    """
    charted, feature = clearance.chart()
    mine = [str(slice_id) for slice_id, body in (charted.get("slices") or {}).items()
            if str((body or {}).get("fairway", "")) == fairway]
    if not mine:
        return [], f"the chart gives {fairway} no slices"
    folded_logs = clearance.with_evidence(charted, clearance.folded(clearance.lines(feature)))
    done = clearance.done_marked(feature)
    found = abreast.ready(charted, folded_logs, done, fairway, beside)
    unlanded = unpublished(feature, found)
    found = [one for one in found if one not in unlanded]
    if found:
        return found, ""
    if unlanded:
        return [], (f"{', '.join(unlanded)} {'is' if len(unlanded) == 1 else 'are'} in this checkout's chart "
                    f"and not yet on {clearance.trunk()}, which every slice's worktree is cut from: "
                    f"{'it waits' if len(unlanded) == 1 else 'they wait'} for the plan to land")
    # An `observed` slice is what the code already does: nobody builds it, so it is never left to start.
    observed = clearance.observed(charted)
    left = [one for one in mine if one not in folded_logs.merged and one not in folded_logs.claimed
            and one not in beside and one not in observed]
    if not left:
        last = careen_due(fairway, charted, folded_logs, beside)
        if last:
            return [last], ""
        return [], f"every slice of {fairway} is claimed or merged"
    state, why = clearance.position(charted, folded_logs, left[0], done)
    # Two slices waiting on each other are what holds the stream, whichever slice comes first in the list.
    for one in left[1:]:
        tied = clearance.position(charted, folded_logs, one, done)
        if clearance.KNOT in tied[1]:
            return [], f"{one} waits on {tied[1]}"
    return [], (f"{left[0]} may run, and not beside {', '.join(beside)}, which the slice graph's "
                f"parallel_ok_with leaves out" if state in abreast.READY else f"{left[0]} waits on {why}")


def parked_first(found: list[logs.Entry], fairway: str, why: str) -> str:
    """`why`, led by every slice of this stream parked for a person, where any is: that is what holds it.
    Said as the slice waiting, never as a park of the stream, which goes on with its other slices.

    manda's intake had S141 parked on a fix to the toolkit only a person could land, and its captain exited
    twice saying "S2 waits on shipped before the mark log": the first slice not claimed, from a feature long
    finished, and not what anybody had to act on. A slice's own open park is named first, in its plain words."""
    try:
        parks = [park for park in logs.open_parks(found, harbour_entries(), fairway) if park.fields.get("slice")]
    except (logs.Unreadable, OSError, ValueError):
        return why
    named = {str(park.fields["slice"]): park for park in parks}
    if not named:
        return why
    said = "; ".join(f"{one} waits for a person: "
                     f"{str(park.fields.get('plain') or park.fields.get('why') or 'see its park')[:200]}"
                     for one, park in named.items())
    return f"{said} (otherwise {why})"


def unpublished(feature: str, offered: list[str]) -> list[str]:
    """The slices offered here that the remote trunk's chart does not hold. `[]` where there is no remote.

    A captain reads the chart in this checkout and cuts each slice's worktree from the remote trunk. Casting
    off pushes the plan first (`published.py`), but a captain is also lit by the harbourmaster's pass, which
    does not cast off, and it reads the chart as the checkout has it, uncommitted lines included. So a
    launch still writing its chart, or one committed on a stage branch nothing had landed, had its slices
    claimed into worktrees that held no definition of them: every session found nothing to build, and the
    first parked for a person. A slice is offered only once trunk holds it; until then the captain says it
    waits for the plan, which is a turn with nothing to start and not a park.
    """
    held = clearance.trunk()
    if not offered or not feature or not held.startswith("origin/"):
        return []
    shown = clearance.git("show", f"{held}:specs/{feature}/chart.yaml")
    try:
        landed = clearance.load_yaml(shown) if shown else {}
    except Exception:  # noqa: BLE001 — a trunk chart that will not parse holds nothing yet
        landed = {}
    slices = landed.get("slices") if isinstance(landed, dict) else None
    there = {str(one) for one in slices} if isinstance(slices, dict) else set()
    return [one for one in offered if one not in there]


def careen_due(fairway: str, charted: dict, folded_logs: clearance.Folded, beside: list[str]) -> str:
    """The careen slice of this fairway, where it is the one thing left to start; `""` where it is not.

    Its moment is every planned slice of the fairway merged — not claimed, merged, and nothing beside it in
    flight — with a row of `fairways/<fairway>/careen.md` on trunk still open. Whatever the release state:
    the careen was said to run "before the flag is hoisted", which on a pre-launch product never comes, and
    the stream reported every slice claimed or merged and went idle on a list nobody worked (issue 154). A
    careen already claimed is resumed like any claimed slice, and one already merged is not offered again.
    """
    last = careen.careen_slice(fairway)
    if beside or last in folded_logs.merged or last in folded_logs.claimed:
        return ""
    observed = clearance.observed(charted)  # what the code already does is nobody's to build, so never merged
    planned = [str(slice_id) for slice_id, body in (charted.get("slices") or {}).items()
               if str((body or {}).get("fairway", "")) == fairway and str(slice_id) not in observed]
    if not planned or any(one not in folded_logs.merged for one in planned):
        return ""
    return last if careen.open_rows(careen_on_trunk(fairway)) else ""


def careen_on_trunk(fairway: str) -> str:
    """This fairway's careen as trunk holds it, which is where the harbourmaster wrote it; the checkout's
    copy where there is no trunk to read, and nothing where neither has one."""
    path = careen.careen_path(fairway)
    held = clearance.trunk()
    shown = clearance.git("show", f"{held}:{path}") if held else ""
    if shown:
        return shown
    got = talk.read_bytes(ROOT / path)
    return got[0].decode("utf-8", errors="replace") if got is not None else ""


def fire(point: str, **given: str) -> None:
    """One hook point, which never costs the rung. `hooks.py` exits 0 whatever a hook did; this does not
    even read its output, so an extension cannot change what the captain does next."""
    if not HOOKS.is_file():
        return
    argv = [sys.executable, str(HOOKS), point]
    for name, value in given.items():
        argv += [f"--{name}", value]
    subprocess.run(argv, cwd=ROOT, capture_output=True, text=True)


def sail_command(slice_id: str, fairway: str, retry: str = "", berth: Path | None = None,
                 told: list[dict] | None = None) -> tuple[list[str], dict[str, str], str]:
    """What runs the ladder for one slice: (argv, the environment it runs under, what was chosen).

    A headless session of the installed harness, asked for `/sail <slice> fairway=<name>`. The one slice is
    deliberate: the gate below is per slice — every mark *that slice's* `sets` names, plus *its* demo — and a
    dispatch handed a whole fairway would make the completion lines unattributable, which is the check that
    caught `/sail` printing a help message and exiting 0.

    `SLIPWAI_SAIL` replaces the whole thing and takes `<slice> <fairway>` after it, which is how the suite
    drives a fake and how a harness the registry does not know is pointed at. It used to fall back to
    `scripts/agents/sail.py` — the *settings reader* for `/sail`, which prints its table and exits 0 — and
    that stood in for the ladder in the first real run this loop ever did.

    `retry` is why the run before this one did not close the gate, where there was one. It is said to the
    session in its prompt and in `SLIPWAI_RETRY`, as a demo sent back says its notes in the slice: a retry
    told nothing re-runs the ladder blind and meets the same wall the same way.

    `berth` is the slice's own worktree, where the session is started. It is told so, because the ladder
    otherwise makes a worktree for the slice it is given, and `slice/<id>` is already checked out here.
    """
    named = os.environ.get("SLIPWAI_SAIL")
    if named:
        return [*named.split(), slice_id, fairway], {**os.environ, **naming(slice_id, fairway, retry, berth, told)}, \
            f"SLIPWAI_SAIL: {named}"
    chosen, said = harness.choose()
    template, _ = harness.template(chosen)
    prompt = sail_prompt(chosen, slice_id, fairway, retry, berth, told)
    line = template.replace("{prompt}", shlex.quote(prompt)) + harness.model_flags(chosen, sail_model(chosen))
    return harness.program(shlex.split(line)), {**harness.child_environment(chosen), **naming(slice_id, fairway, retry, berth, told)}, \
        said


#: How many times one slice may end a run at a handover before its runs are counted as attempts again: the
#: two the prompt names, and one over for a slice that re-entered above its plan.
HANDOVERS = 3
#: What a dispatched session is told about where its turn ends. A person's own `/sail` is told nothing of the
#: kind and runs the ladder through.
HANDOVER_NOTE = (
    "\n\n**This session is one part of the slice, and it ends at a handover.** There are two: once `tasks.md` "
    "is written and committed, and once the implementation is committed with its review findings closed. At "
    "each, close the stage's `benchmark.py` bracket, commit, say which rung is next, and end the turn — the "
    "captain starts the next part at once, in a new session that re-enters the ladder from the slice's files. "
    "So what the next part needs is written into the slice — `plan.md`, `tasks.md`, the review's notes — and "
    "never left in this conversation. A session that begins past the second handover runs to the slice's gate. "
    "Read what a rung needs and no more: a requirement, a decision or a rung of `commands/sail.md` is found by "
    "its id or its heading with a search and read as that passage, or asked of a delegate that answers in a "
    "paragraph — a whole specification read into this session is paid for again on every call after it.")


def slice_home(slice_id: str) -> str:
    """Where a slice keeps its own files, from the project's root: under the feature its chart row names."""
    return f"specs/{clearance.feature_of_slice(slice_id)}/slices/{slice_id}"


def stages_closed(slice_id: str, feature: str) -> int:
    """How many stages this slice's benchmark record holds that were ended by the session that opened them."""
    held = FLIGHT.get(slice_id, {}).get("berth")
    where = held if isinstance(held, Path) else ROOT
    # Under the slice's own feature: a further feature's record was looked for under the chart's, found
    # nowhere, and every hand-over it made was counted as a run that did nothing.
    record = talk.read_json(where / slice_home(slice_id) / "benchmark.json")
    stages = record.get("stages") if isinstance(record, dict) else None
    return sum(1 for one in stages if isinstance(one, dict) and "ended" in one and not one.get("cut_off")) \
        if isinstance(stages, list) else 0


def handed_over(slice_id: str, wrote: list[logs.Entry], before: int, after: int) -> bool:
    """Whether a run that finished ended at a handover rather than short of its gate: it closed a stage, and
    wrote no demo, no park and no question for its slice. The stage is the evidence — a run that says it
    handed over and closed nothing is a run that did nothing, and costs what any such run costs."""
    mine = [e for e in wrote if str(e.fields.get("slice", "")) == slice_id]
    return after > before and not any(e.kind in ("demo", "parked", "question") for e in mine)


def sail_prompt(chosen: dict | None, slice_id: str, fairway: str, retry: str = "",
                berth: Path | None = None, told: list[dict] | None = None) -> str:
    """What the ladder's session is asked, whichever way it is started: `/sail <slice> fairway=<name>`, the
    berth it is already in, the cruise's rule, and why the run before did not close the gate."""
    # `sail`, the command's name: it was `drive` until the rename and the word stayed here, so a harness
    # that takes slash commands was sent `/drive`, which no project has had since.
    closes = careen.fairway_of(slice_id)
    # The careen is the fairway's last slice and has a command of its own: `/careen <fairway>`, run in its berth.
    prompt = harness.prompt_for(chosen, "careen", CAREEN_COMMAND, closes) if closes == fairway else \
        harness.prompt_for(chosen, "sail", DRIVE_COMMAND, f"{slice_id} fairway={fairway}")
    if berth is not None:
        prompt += (f"\n\nYou are already in this slice's berth: the worktree at {berth}, on branch "
                   f"{BRANCH.format(slice=slice_id)}. Work there, and make no other worktree for it; its "
                   f"`.slipwai/run/logs` is the project's own.")
    if (where := stream_log(fairway)):
        prompt += (f"\n\nThis stream's deck log is `{where}` (`$SLIPWAI_DECK`), under the chart's feature "
                   f"whichever feature this slice is of: every line this slice writes goes there.")
    if (decide := cruising()):
        prompt += cruise_note(decide)
    for asked in owed_in_this_fairway(fairway):
        prompt += (f"\n\nAnother slice is waiting on this fairway's own code, which no other fairway and no "
                   f"mender may change: {asked}. Where it fits beside this slice's work, land it on this "
                   f"branch as a commit of its own; where it does not, leave it and say so in a `told`.")
    prompt += HANDOVER_NOTE
    if retry:
        prompt += (f"\n\nThe last run of this slice did not close its gate: {retry}. Re-enter at the first "
                   f"incomplete stage and close what it left.")
    if told:
        prompt += "\n\n" + said_to(told)
    if (helm := HELM) is not None and helm.settings.get("answers") is True:
        prompt += ("\n\nA question you ask mid-turn may be answered by this stream's captain, and every answer it "
                   "gives is recorded as a decision a person reviews. A product question the artifacts do not "
                   "settle is a `question` line in the deck log, as the ladder says, never a mid-turn question.")
    return prompt


def said_to(told: list[dict]) -> str:
    """The messages a print-mode session is handed at its dispatch, which is how it is told them: a session
    in print mode cannot be spoken to while it runs."""
    return ("Said to this slice since its last run — answer each in a sentence where you report, and where one "
            "asks for a change to this slice's work, make it as the ladder says:\n"
            + "\n".join(f"- from {one.get('from') or 'person'}: {one.get('text', '')}"
                        + (f" (quoting what {one.get('quote_from') or 'someone'} said: {one['quote']})" if one.get("quote") else "")
                        for one in told))


def conversation(fairway: str, slice_id: str) -> Path:
    """The slice's conversation folder, in the main checkout's run folder, which the board reads."""
    return talk.place(logs.run_dir(ROOT), fairway, slice_id)


def owed_in_this_fairway(fairway: str) -> list[str]:
    """The needs other slices handed to this fairway that only it can land: unmet, the fleet's to tick, and
    checked against a path this fairway owns on the chart.

    A hand-back naming a shared surface is the mender's. One naming a fairway's own code was nobody's:
    game-club-manager's TB1 needed the clubs install configuration to accept a `week`, wrote the need into
    the clubs log `by: fleet`, and it stood for a day — the mender may not touch application code, and no
    clubs session was ever told. The fairway that owns the path is the one that can, so its next session
    is.
    """
    try:
        charted, feature = clearance.chart()
        owns = [str(one) for one in (((charted.get("fairways") or {}).get(fairway) or {}).get("owns") or [])]
        found = entries(feature, fairway) if owns and feature else []
    except (SystemExit, OSError, AttributeError):
        return []
    met = {(str(e.fields.get("parked", "")), int(e.fields.get("need", -1))) for e in harbour_entries()
           if e.kind == "need-met" and str(e.fields.get("fairway", "")) == fairway}
    asked: list[str] = []
    for told in found:
        needs = told.fields.get("needs") if told.kind == "told" else None
        for index, need in enumerate(needs if isinstance(needs, list) else []):
            check = need.get("check") if isinstance(need, dict) else None
            if not isinstance(check, dict) or need.get("by") != "fleet" or check.get("kind") != "text":
                continue
            path = str(check.get("path", ""))
            if (told.t, index) in met or not any(fnmatch.fnmatch(path, glob) for glob in owns):
                continue
            asked.append(f"{need.get('what')} (asked by {told.fields.get('slice') or 'a slice'}; met once "
                         f"`{path}` holds `{check.get('has')}` on trunk)")
    return asked


def starter(slice_id: str, fairway: str, retry: str = "",
            berth: Path | None = None) -> Callable[[], subprocess.Popen | drive.Drive]:
    """What starts the ladder for one slice, chosen now so that a harness nobody can start is said before
    anything is fired: a session over the Agent Client Protocol where `drive.protocol` takes it, which the
    watch below drives the same way, or one of the installed harness's print mode. `SLIPWAI_SAIL` wins over
    both: it is the suite's fake and the way a command the registry does not know is pointed at.

    **Over the protocol each run of the ladder is a new session**, which reads the slice from its files: a
    drive still up from this slice's last run is closed first. The one exception is a turn cut short for a
    message, which carries on in the session it was in (`carry`, set by `through_its_gate`). **In print mode what was said to the slice is handed to it here**, in the prompt, and its
    receipt written as the session starts: the lesser form, with no interrupt, because a session in print
    mode cannot be spoken to while it runs."""
    # A slice whose agent could not be started over the protocol runs in print mode from then on (`dispatch`).
    unlaunchable = bool(FLIGHT.get(slice_id, {}).get("print"))
    over = None if os.environ.get("SLIPWAI_SAIL") or unlaunchable else drive.protocol()
    home = conversation(fairway, slice_id)
    if over is None:
        told = talk.queued(home)
        argv, environment, _said = sail_command(slice_id, fairway, retry, berth, told)

        def headless() -> subprocess.Popen:
            session = harness.Session(argv, berth or ROOT, environment)
            # Written once the session is up with the messages in its prompt, never before: a harness that
            # would not start leaves them queued, and `dispatch` puts back any a refused run never read.
            for one in told:
                talk.note(home, "seen", id=str(one["id"]))
                talk.note(home, "delivered", id=str(one["id"]), mode="wait")
            session.told = [str(one["id"]) for one in told]  # type: ignore[attr-defined]
            return session
        return headless
    launch, row, said = over
    prompt = sail_prompt(row, slice_id, fairway, retry, berth)
    environment = {**harness.child_environment(row), **drive.acp_environment(row),
                   **naming(slice_id, fairway, retry, berth)}
    print(f"captain: {slice_id}: {said}", flush=True)

    def held() -> drive.Drive:
        open_already = FLIGHT.get(slice_id, {}).get("driver")
        carried = bool(FLIGHT.get(slice_id, {}).pop("carry", False))
        if isinstance(open_already, drive.Drive) and open_already.alive:
            if carried:
                open_already.prompt(prompt)
                return open_already
            close_driver(slice_id)
        # Every run of the ladder is a session of its own. `/sail` re-enters from the slice's files, which is
        # what makes that safe, and the conversation it would otherwise load is the dear part of a slice:
        # lean-coffee-club's MT1 was resumed the next morning at 390,000 tokens of context and read all of
        # it again on each of 156 calls, ending at 740,000 — more spent re-reading the day before than on
        # everything it wrote. Only a turn cut short for a message carries on in the session it was in.
        return drive.Drive(launch, berth or ROOT, environment, prompt, model=sail_model(row),
                           kept=logs.run_dir(berth or ROOT) / "acp" / slice_id, conversation=home,
                           activity=logs.run_dir(ROOT) / "activity" / fairway / f"{slice_id}.jsonl",
                           fresh=True, harness_key=str((row or {}).get("key") or ""))
    return held


def naming(slice_id: str, fairway: str, retry: str = "", berth: Path | None = None,
           told: list[dict] | None = None) -> dict[str, str]:
    """What the session is told about itself, for `scripts/agents/session.py` to read at the harness's own
    moments — the guards it may be refused at and the hooks it fires.

    A session carries no argument into a hook: a hook is a command the harness runs, and the only thing it
    and the session have in common is the environment. So the four facts `session.py` needs are put there,
    and the *absence* of `SLIPWAI_FAIRWAY` is what tells a person's own `/sail` from one the captain
    dispatched — which is the difference between a control-file edit being refused and being allowed.

    `SLIPWAI_SINCE` is the instant the session opened. `before-stop` holds a turn that has written no deck
    log line, and "no line" has to mean *none since this session began*: a fairway with a hundred lines
    behind it would otherwise satisfy the test for ever.

    `SLIPWAI_DECK` is the stream's one log. A session working a further feature's slice took the log to be
    under that feature, and wrote its questions and marks to a file no captain reads.
    """
    named = {"SLIPWAI_RETRY": retry} if retry else {}
    if berth is not None:
        named["SLIPWAI_BERTH"] = str(berth)
    if (decide := cruising()):
        named["SLIPWAI_CRUISE"] = decide
    if told:
        named["SLIPWAI_MESSAGES"] = said_to(told)  # as `SLIPWAI_RETRY` carries the retry: said twice, read once
    if (where := stream_log(fairway)):
        named["SLIPWAI_DECK"] = where
    return {"SLIPWAI_FAIRWAY": fairway, "SLIPWAI_SLICE": slice_id, "SLIPWAI_STAGE": "drive",
            "SLIPWAI_SINCE": logs.now(), **test_workers(), **browser_share(), **named}


def browser_share() -> dict[str, str]:
    """Each session's share of `browsers`, `SLIPWAI_BROWSERS`, and the trunk it merges into, `SLIPWAI_TRUNK`.

    `browsers` was on the telegraph and the board and bound nothing: an extension that renders previews ran a
    browser per core in every session, and hr-test-2's L18 had twenty Chromes open at once in one verify, at a
    load of two hundred. The share is `browsers` over `boilers`, never below one, so a session that renders
    renders, and it is named for no tool: an extension that drives a browser reads it as its default bound.
    The trunk is what a slice's work is measured against, so an extension may check only what the slice
    changed and leave the whole to trunk's own run. One a person set already is theirs and stands.
    """
    held = harbour()
    told: dict[str, str] = {}
    browsers, boilers = abreast.whole(held.get("browsers")), abreast.whole(held.get("boilers"))
    if not os.environ.get("SLIPWAI_BROWSERS") and browsers is not None and browsers > 0:
        told["SLIPWAI_BROWSERS"] = str(max(1, browsers // max(1, boilers or 1)))
    if not os.environ.get("SLIPWAI_TRUNK") and (trunk := clearance.trunk()):
        told["SLIPWAI_TRUNK"] = trunk
    return told


def test_workers() -> dict[str, str]:
    """Each session's share of this machine's cores, `SLIPWAI_TEST_WORKERS`, where several sessions are lit.

    A test runner that starts a worker per core whatever else is running makes `boilers` sessions testing at
    once `boilers` times the machine: hr-test-2 at three berths on eighteen cores sat at a load of eighty, a
    20-second `make unit-service` took 280, and a guard check outran the harness's tool timeout and was
    polled from the background for seven minutes. `boilers` is the machine's bound on sessions, every
    fairway's together, so a share of it is a share no other captain here is also handed. The share is
    named for no runner: each language package's own test configuration reads it, as the runner it chose
    takes a bound. One a person set already is theirs and stands.
    """
    boilers = abreast.whole(harbour().get("boilers"))
    if os.environ.get("SLIPWAI_TEST_WORKERS") or boilers is None or boilers <= 1:
        return {}
    return {"SLIPWAI_TEST_WORKERS": str(max(1, (os.cpu_count() or 1) // boilers))}


def sail_model(row: dict[str, Any] | None) -> str | None:
    """The model the ladder's own session runs on, or None for the harness's default.

    `.specify/cruise.json`'s `model`, and deliberately not `models.json`'s: that file maps a *role* to a
    model per harness for the stages `/sail` delegates, and the session running `/sail` itself is the
    `host` it is all relative to. Under `/sail` typed by a person the host is whatever they opened; nobody
    opens this one, so the same value `/cruise` uses for the same question answers it. Unset means the
    harness's own default, which is a fact about the run and is said in the turn's line rather than left to
    be inferred from a transcript.
    """
    return harness.session_model(row, ROOT)


def head(branch: str) -> str:
    """The commit that branch is at, or `""` where it does not exist yet."""
    found = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"],
                           cwd=ROOT, capture_output=True, text=True)
    return found.stdout.strip() if found.returncode == 0 else ""


def end(process: subprocess.Popen | drive.Drive) -> None:
    """End a dispatched stage, and everything it started.

    The session is started in a process group of its own so that this can reach its delegates as well: a
    harness that is told to stop and leaves a delegate running leaves an agent writing into a berth nobody
    is watching, which is the untracked work a stop exists to prevent. Windows has no process groups to
    signal, so there it is the session itself.

    A drive over the protocol is ended whether or not its turn has: a turn that has ended leaves the agent
    up and the session open, which is what holding the driver open means, and ending it closes both.
    """
    if isinstance(process, drive.Drive):  # over the protocol the stop is a cancel, and the agent's own end
        process.end()
        return
    if process.poll() is not None:
        return
    group = getattr(os, "killpg", None)
    try:
        if group is not None:
            group(process.pid, signal.SIGTERM)
        else:  # pragma: no cover - the other platform's branch
            process.terminate()
        process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        if group is not None:
            group(process.pid, getattr(signal, "SIGKILL", signal.SIGTERM))
        else:  # pragma: no cover - the other platform's branch
            process.kill()
        process.wait()
    except (ProcessLookupError, PermissionError):
        # Gone already. `PermissionError` is the same answer said another way: signalling a group whose only
        # member has exited and not been collected yet is refused on macOS, and a stage that ended a moment
        # before its captain ended it was parking its slice on "the captain met PermissionError".
        with contextlib.suppress(Exception):
            process.wait(timeout=5)


def mine(found: list[logs.Entry], slice_id: str) -> list[logs.Entry]:
    """The lines that are this slice's: those naming it, and — while it is the only slice in flight — those
    naming none, which is every line a session wrote before a fairway ran several slices at once.

    With siblings in flight a line naming no slice is nobody's in particular, so it counts for none of them:
    a session that stopped writing is not kept alive by a sibling's heartbeat, which is the one mistake a
    shared log invites and the reason every line that matters carries `slice`.

    A line the captain program writes about its own agent (`noted`) is nobody's work, alone or not: counted,
    a session that had stopped writing would be kept alive by the program saying its agent failed.
    """
    alone = len(FLIGHT) <= 1
    return [e for e in found if e.kind not in NOT_PROGRESS and (str(e.fields.get("slice", "")) == slice_id
                                                                or (alone and not e.fields.get("slice")))]


def watched(process: subprocess.Popen | drive.Drive, feature: str, fairway: str, slice_id: str, bound: float,
            started: int, branch: str = "") -> tuple[bool, str]:
    """Wait for `/sail`, writing a heartbeat and ending it if the log stops. (finished, why it was ended).

    What is watched is the log and not the process: a process that is alive and writing nothing is exactly
    the failure that cost the first attempt seventeen iterations, and it looks identical from the outside to
    one that is working hard. **The log as this slice's lines**, by their `slice` field: several slices now
    write into one fairway's log, and a silent one must not be kept alive by its siblings.

    **A commit on the slice's branch is progress too.** It is evidence in git, not the agent's account of
    itself, and the implement rung writes one per example and no deck line until its mark: an S1 that
    committed fourteen times in ninety minutes was ended fifty-one seconds after the last of them, as a
    stage that "made no progress".

    **A turn's end is what is waited for, not the agent's.** Over the protocol the driver is held open, so
    `poll` answers once the captain's prompt has been answered and the agent stays up; a driver that is up
    and idle is not a stage being watched at all. A driver answering a person's message is not silent
    either, whatever the deck log says. In print mode the slice's conversation is read here, so a pause or
    a stop sent to it is honoured between polls, as a driver honours them.
    """
    last_line, last_beat = time.monotonic(), time.monotonic()
    seen = len(mine(entries(feature, fairway)[started:], slice_id))
    at = head(branch) if branch else ""
    pausing: tuple[str, str] | None = None
    home = conversation(fairway, slice_id) if branch and not isinstance(process, drive.Drive) else None
    talked = False
    while process.poll() is None:
        time.sleep(POLL)
        if STOP.is_set():
            end(process)
            raise Stopped()
        now = time.monotonic()
        if home is not None:
            pausing = steered(home, process, pausing)
        count = len(mine(entries(feature, fairway)[started:], slice_id))
        if count > seen:
            seen, last_line = count, now
        moved = head(branch) if branch else ""
        if moved != at:
            at, last_line = moved, now
        if now - last_beat >= HEARTBEAT:
            write(feature, fairway, logs.entry("heartbeat", fairway=fairway, slice=slice_id))
            last_beat, seen = now, len(mine(entries(feature, fairway)[started:], slice_id))
        # A message's turn may rightly write no deck line and make no commit — it answers a person — so it is
        # bounded by the clock from its delivery instead, and the captain's own turn by its lines alone.
        since = getattr(process, "message_since", None)
        if isinstance(since, float):
            talked = True
            if time.monotonic() - since < bound:
                continue
            why = (f"a message's turn ran for {bound / 60:.0f} minutes, the stage's bound, and nothing was written "
                   f"to the deck log meanwhile, so the stage was ended")
            process.silenced(why)
            end(process)
            return False, why
        if talked:
            talked, last_line = False, now
        if now - last_line >= bound:
            why = (f"nothing was written to the deck log for {bound / 60:.0f} minutes, so the stage "
                   f"was ended. A stage that wrote no line made no progress")
            if isinstance(process, drive.Drive):
                process.silenced(why)  # a message under way fails with the reason, and the drive closes
            end(process)
            return False, why
    if home is not None:
        pausing = steered(home, process, pausing)
    if home is not None and pausing is not None:
        talk.note(home, "paused", by=pausing[0], why=pausing[1] or None)
        raise Halted("paused", *pausing)
    return process.returncode == 0, ("" if process.returncode == 0
                                     else f"`/sail` exited {process.returncode}")


def steered(home: Path, process: subprocess.Popen | None, pausing: tuple[str, str] | None,
            flying: bool = True) -> tuple[str, str] | None:
    """Act on what steers a slice whose session no driver holds — print mode, or no session at all: a stop
    ends it now, a pause is honoured when it ends, a resume undoes a pause, a withdrawal takes a message back
    before it is handed over. A message itself is left queued for the next dispatch. The pause still to be
    honoured, if any."""
    for path, refusal in talk.refused(home):
        talk.reject(home, path, refusal)
    for message in talk.unseen(home):
        kind = str(message.get("kind"))
        if kind == "say":
            continue
        by, why = str(message.get("from") or ""), str(message.get("text") or "")
        talk.note(home, "seen", id=str(message["id"]))
        talk.settle(home, str(message["id"]))
        if not talk.genuine(home, message):
            talk.note(home, "failed", id=str(message["id"]),
                      why="it says it is from a person and is not signed by the board")
            continue
        if kind in ("stop", "pause") and pausing is not None and pausing[0] == talk.PERSON and by != talk.PERSON:
            # A person's pause stands from the moment it is heard: nobody else's stop or pause replaces it.
            talk.note(home, "failed", id=str(message["id"]), why="a person's pause is waiting for this run to end, "
                                                                 "and stands")
            continue
        if kind == "stop":
            # Held by its line on the thread where a person sent it: not claimed again until they resume it.
            talk.note(home, "stopped", by=by, why=why or None)
            talk.forget_session(home)
            if process is not None:
                end(process)
            if flying:
                raise Halted("stopped", by, why)
            continue
        if kind == "pause" and process is not None:
            pausing = (by, why)
            talk.note(home, "pausing", by=by, why=why or None)
        elif kind == "pause" and not talk.paused(home):
            talk.note(home, "paused", by=by, why=why or None)
        elif kind == "resume" and pausing is not None and (pausing[0] != talk.PERSON or by == talk.PERSON):
            pausing = None
            talk.note(home, "resumed", by=by)
        elif kind == "resume" and drive.lifts(home, by):
            talk.note(home, "resumed", by=by)
        elif kind == "resume" and talk.halted(home)[0]:
            talk.note(home, "failed", id=str(message["id"]), why="only a person lifts a hold a person placed")
        elif kind == "withdraw":
            of = str(message.get("of") or "")
            if of not in talk.handed(talk.thread(home)):
                talk.note(home, "withdrawn", id=of)
                talk.settle(home, of)
    return pausing


def halted(slice_id: str, fairway: str) -> None:
    """Raise `Halted` where this slice was paused or stopped through its conversation: by its driver, which
    reads its own inbox while it is up, or — with none up — by what the inbox says now."""
    held = FLIGHT.get(slice_id, {}).get("driver")
    if isinstance(held, drive.Drive):
        held.paused_now()  # a pause still waiting on a turn the bound ended holds as surely as one that landed
        if held.halted is not None:
            FLIGHT[slice_id].pop("driver", None)
            raise Halted(*held.halted)
        if held.alive:
            return
    home = conversation(fairway, slice_id)
    steered(home, None, None)
    how, by, why = talk.halted(home)
    if how:
        raise Halted(how, by, why)


def hold_talk(fairway: str, slice_id: str, why: str) -> None:
    """Keep what is said to the slice back from now until its next prompt: from its merge request to the
    answer, a commit a message's turn made would ride to trunk on a branch whose gate had already passed.
    The receipt says why. A refusal sends the slice back to its berth, and what was held goes with it."""
    held = FLIGHT.get(slice_id, {}).get("driver")
    if isinstance(held, drive.Drive) and held.alive:
        held.hold(why)
        return
    home = conversation(fairway, slice_id)
    for message in talk.queued(home):
        talk.note(home, "held", id=str(message["id"]), why=why)


def landed_talk(fairway: str, slice_id: str) -> None:
    """The slice is on trunk: its driver closes, and what was held for the merge — a message, a pause, a
    stop — is answered with that, so no receipt waits for a session that will never open again."""
    held = FLIGHT.get(slice_id, {}).get("driver")
    late = held.halted_by if isinstance(held, drive.Drive) and held.halted is not None else ""
    close_driver(slice_id)
    home = conversation(fairway, slice_id)
    for message in talk.queued(home):
        talk.note(home, "failed", id=str(message["id"]), why="the slice merged before this was delivered")
        talk.settle(home, str(message["id"]))
    for message in talk.unseen(home):
        if message.get("kind") in ("pause", "stop"):
            talk.note(home, "seen", id=str(message["id"]))
            talk.settle(home, str(message["id"]))
            late = late or str(message["id"])
    if late:
        talk.note(home, "failed", id=late, why="the slice merged before this took effect")
    if late or talk.halted(home)[0]:
        # Whatever held it — the driver's pause, a pause heard and not yet in force, a person's `pausing` line
        # standing with no driver at all — a merged slice is held by nothing, and the thread says so.
        talk.note(home, "resumed", by="merge", why="the slice merged")
    talk.note(home, "merged")


def close_driver(slice_id: str) -> None:
    """Close the slice's driver. Its session is saved, for a message said to the slice between runs."""
    held = FLIGHT.get(slice_id, {}).pop("driver", None)
    if isinstance(held, drive.Drive):
        held.end()


def boundary(feature: str, fairway: str) -> tuple[str, str]:
    """The inbox at a boundary, and why the fairway stops where it does.

    `inbox.owed` says a boundary is forced; this says what the next thing to happen is. Either way it is a
    person — a message nobody answered inside its bound, or a backlog of decisions nobody has read. The
    experiment reached 125 decisions with 105 of them never reviewed, which is not a record of judgement.

    The second value is what the park waits on: `decision-review` at the ceiling, which the harbourmaster
    clears when the decisions are read or the ceiling raised and never on a message, because a message is
    how the guardrail was walked past.
    """
    fire("boundary", slice="", fairway=fairway)
    owed = inbox.owed(fairway)
    if not owed.get("forced"):
        return "", ""
    # Under `/cruise` only a park of the whole fairway forces a boundary (`inbox.owed`), so a late message
    # or the count beside it is never what this one is about, and naming either would send a person to
    # read the wrong thing.
    quiet = bool(owed.get("cruising"))
    late = [] if quiet else (owed.get("overrun") or [])
    if late:
        said = str(late[0].get("message", ""))[:120]
        # Who wrote it, which the line says: a person's message waits on this fairway to read it, and a
        # slice's note waits on a person to. game-club-manager's park called its own slice's note about an
        # ignore file "a message from a person", and sent the person looking for something they had written.
        notes = sum(1 for line in late if line.get("by") != "person")
        whose = ("message(s) from a person" if not notes else "note(s) this fairway's slices left for a person"
                 if notes == len(late) else "message(s) and slice note(s)")
        return (f"{len(late)} {whose} have gone past the wait bound unanswered, the oldest being {said!r}. "
                f"`/told` reads them, and a read line is the receipt"), ""
    if quiet or not owed.get("over_ceiling"):
        parks = owed.get("overdue_parks") or []
        said = str((parks[0] if parks else {}).get("why", ""))[:120]
        return f"a park has gone past the wait bound unanswered: {said!r}", ""
    return (f"{len(owed.get('unreviewed') or [])} decisions stand unread, over the ceiling of "
            f"{owed.get('ceiling')}. A backlog of judgement nobody has looked at is not judgement. Read "
            f"them under *Waiting on you* on the board and press Mark read, which writes each receipt, or "
            f"raise `decision_ceiling` in harbour.json"), REVIEW


def sets_of(slice_id: str) -> list[str]:
    """The marks the chart says this slice publishes, which is what its gate is.

    An absent `sets` reads as none here and is refused by `make check-chart` once the split has run, where
    it can say which slice and what to write. This is the reader, not the gate.
    """
    charted, _ = clearance.chart()
    body = (charted.get("slices") or {}).get(slice_id) or {}
    return [str(mark) for mark in (body.get("sets") or [])]


def owed(fresh: list[logs.Entry], slice_id: str, promised: list[str],
         standing: list[logs.Entry] | None = None) -> tuple[list[str], evidence.Standing]:
    """What this slice still owes: (marks not set, what its `demo` and `seeded` lines are evidence of now).

    The verdict is `""` where no demo counts at all, which is a different fault from one that was written
    and sent back — the first says the rung never ran, the second says a person watched it and wanted
    something changed, and they get different answers.

    **A mark is set once.** It is a contract a sibling steers by from the moment its line is written, and
    nothing un-sets it, so a `mark-set` anywhere in the slice's own log (`standing`) counts. game-club-manager's
    TB1 set its mark at 08:59, was refused its merge on a red trunk, and was then parked twenty-four times for
    *wrote no `mark-set`* — a line it had written, asked for again, for a contract that had not moved.

    **A demo and a seed count while the code they were written against is the branch's** (`evidence.py`, the
    rule the harbourmaster's hold reads too), whichever turn wrote them. Counting only this turn's lost manda's
    S114 its three attempts at one commit, each run writing what the last was told it lacked and losing what
    the last had written (issue 170). A line that records no commit counts only where this turn wrote it, as
    every line did before.
    """
    held = [e for e in (standing if standing is not None else fresh) if str(e.fields.get("slice", "")) == slice_id]
    done = {str(e.fields["mark"]) for e in held if e.kind == "mark-set"}
    lines = held + [e for e in fresh if str(e.fields.get("slice", "")) == slice_id and e not in held]
    found = evidence.standing(lines, slice_id, head(BRANCH.format(slice=slice_id)), ROOT,
                              f"{slice_home(slice_id)}/try-it.json", turn=fresh)
    return [mark for mark in promised if mark not in done], found


def closed_gate(missing: list[str], found: evidence.Standing, dark: bool) -> bool:
    """Whether a slice's gate is closed: every mark set, a demo accepted and, with a story, a seed, at its head."""
    return not missing and found.verdict == ACCEPTED and not dark


def story_of(slice_id: str, feature: str) -> Path | None:
    """The slice's `try-it.json`, in its berth where it has one and in the checkout otherwise, or None.

    The story is written at the Demo rung in the berth and is not on trunk until the slice merges, so the
    berth is asked first; the checkout answers for a slice worked there.
    """
    held = FLIGHT.get(slice_id, {}).get("berth")
    for where in ([held] if isinstance(held, Path) else []) + [ROOT]:
        path = where / slice_home(slice_id) / "try-it.json"
        if path.is_file():
            return path
    return None


def unseeded(found: evidence.Standing, slice_id: str, feature: str) -> bool:
    """Whether this slice has a story and no `seeded` line that counts at its head (`owed`).

    The third thing a turn owes, beside its marks and its demo, and the one recap had no gate for: fifteen
    slices merged with a story each and every story refused at its first call, each saying *this step
    records 401*. A story the service refused is fixed at the Demo rung, and the line says it was.
    """
    if story_of(slice_id, feature) is None:
        return False
    return not found.seeded


def seed_need(slice_id: str, feature: str) -> list[dict]:
    """The need a park on an unseeded story carries: the static half `check-try` can tick, the live half
    the next run's."""
    return [{"what": f"the story in {slice_home(slice_id)}/try-it.json seeds green against the app "
                     f"this berth runs", "by": "fleet", "check": {"kind": "make", "target": "check-try"},
             "plain": "The slice's demo story has to run cleanly against the app before the slice can merge. "
                      "It ticks itself once it does."}]


def open_questions(found: list[logs.Entry], slice_id: str) -> list[logs.Entry]:
    """The `question` lines against this slice somebody still owes an answer, by `logs.unanswered`: open until
    a `decision` carries the `id` or the harbourmaster writes a `question-met` for it — the rule the board and
    clearance read too. Before it, a question met another way stood open here, and was put to the skipper.

    A question a session wrote to a file of the stream's name under its own feature is asked all the same —
    it was never seen here, so the slice stopped on it and nothing was put to anyone — and is answered by a
    decision anywhere in the stream's log, since `found` may be one turn's lines."""
    elsewhere = strays()
    known = [*elsewhere, *entries(ON.get("feature", ""), ON.get("fairway", ""))] if elsewhere else []
    asked = [e for e in [*elsewhere, *found] if e.kind == "question" and str(e.fields.get("slice", "")) == slice_id]
    return logs.unanswered(asked, [*known, *found, *harbour_entries()]) if asked else []


def about(park: logs.Entry, slice_id: str) -> bool:
    """Whether a park is about this slice: it names it, in its field or at the head of its why. A park of the
    whole stream that names no slice is about the stream, and only a word to the stream answers it."""
    return logs.about(park, slice_id)


def aimed(told: logs.Entry, park: logs.Entry) -> bool:
    """Whether a person's `told` is aimed at what this park is about: the stream's word answers any park, a
    word to a slice only the park about that slice."""
    named = str(told.fields.get("slice", ""))
    return not named or about(park, named)


def park_answer(found: list[logs.Entry], fairway: str, slice_id: str = "") -> str:
    """What a person answered the latest park on this slice with: the `what` of the harbour `cleared`
    receipt that names that park's timestamp — a park naming this slice, or the stream's naming it at the head of
    its why.
    `""` where the park is still open or there never was one."""
    # About this slice, by its whole id: a stream park opening `GN1: …` is GN1's, never GN10's.
    parks = [e for e in found if e.kind == "parked" and str(e.fields.get("fairway", "")) == fairway
             and about(e, slice_id)]
    if not parks:
        return ""
    for receipt in reversed(harbour_entries()):
        if (receipt.kind == "cleared" and str(receipt.fields.get("fairway", "")) == fairway
                and str(receipt.fields.get("parked", "")) == parks[-1].t):
            # The newest word a person gave after the park, aimed at this slice or the stream: a second
            # answer before the first was carried replaces it, rather than the receipt's first one standing.
            later = [e for e in found if e.kind == "told" and e.fields.get("by") == talk.PERSON
                     and e.t > parks[-1].t and aimed(e, parks[-1])]
            return str(later[-1].fields.get("message", "")) if later else str(receipt.fields.get("what", ""))
    return ""


def answer_questions(feature: str, fairway: str, slice_id: str, found: list[logs.Entry]) -> list[str]:
    """Turn the answer to a park into the `decision` lines the open questions owe, and say which.

    One answer may close several questions: the park listed every one of them, and the person answered the
    park. A question answered this way carries `decided by: human`, which is what it was.
    """
    what = park_answer(found, fairway, slice_id)
    if not what:
        return []
    closed = []
    for asked in open_questions(found, slice_id):
        ident = str(asked.fields.get("id", ""))
        write(feature, fairway, logs.entry("decision", fairway=fairway, id=ident, what=what,
                                           slice=slice_id, decided_by="human"))
        closed.append(ident)
    return closed


class NeverRan(Exception):
    """No session could be started at all. Not a run that failed, so not one a retry is spent on."""


class Spent(NeverRan):
    """The slice has had every run it may have before a person says something to it, so it is not run."""


def ceiling() -> int:
    """The runs one slice may have between a person's words to it, whoever asks for them.

    The rules alone give a slice `attempts + 1` runs to close its gate and `attempts` more to resolve its merge
    (`through_its_gate`, `merged`): `2 × attempts + 1`, five at `half-ahead`'s two. That is the worst case per
    slice, and it is held here, at the dispatch, rather than by a count a turn keeps, because a turn starts its
    count afresh: a captain that stopped every run and let the slice be taken up again had a new set of
    attempts each time. Runs that cost nothing are not counted — one a person interrupted, the re-read a
    person's message earns, one the harness refused, one a stop of the fleet ended — and those are a person's
    doing or nobody's."""
    return 2 * attempts() + 1


def spoken_to(feature: str, fairway: str, slice_id: str) -> str:
    """When a person last spoke to this slice, or `""` — a word to it, or a word to the stream after a park
    about it, or a resume of it — read from the log and the slice's conversation, never held in this process. A person's word is a `told` saying `by: person` — the same line that clears a park,
    whoever wrote it: the board, `fleet.py tell`, the MCP `tell`, or this program from a person's message. A
    `decision` is not a person's word — the skipper writes them — and resets nothing. (A process of the same
    user can append a `told` line, as it could clear a park: that is inside the plan's trust boundary.)"""
    found = entries(feature, fairway)
    parks = [e for e in found if e.kind == "parked" and about(e, slice_id)]
    since = [e.t for e in found if e.kind == "told" and e.fields.get("by") == talk.PERSON
             and (str(e.fields.get("slice", "")) == slice_id
                  or (not e.fields.get("slice") and any(park.t < e.t for park in parks)))]
    since += [str(one.get("t", "")) for one in talk.thread(conversation(fairway, slice_id))
              if one.get("kind") == "resumed" and one.get("by") == talk.PERSON]
    # A park about it answered from the harbourmaster's `--clear` is a person's word too: it is how a person
    # answers one from a terminal, and manda's S92 was cleared that way and parked on its next run as spent.
    answered = {park.t for park in parks}
    since += [e.t for e in harbour_entries() if e.kind == "cleared" and e.fields.get("by") == talk.PERSON
              and str(e.fields.get("parked", "")) in answered]
    return max(since, default="")


def counted_runs(feature: str, fairway: str, slice_id: str) -> int:
    """The runs of this slice that cost an attempt since a person last spoke to it — read from the log, never
    held in this process."""
    return runs_since(feature, fairway, slice_id)[0]


def runs_since(feature: str, fairway: str, slice_id: str) -> tuple[int, int]:
    """(the runs that count against the ceiling, every run that cost an attempt) since a person last spoke.

    **A run that moved the slice's branch does not count against the ceiling.** The ceiling is there to catch
    a slice going round in circles, and it counted every run: one project's slice was built over four runs,
    each of which left commits, and had none left for the work its merge then asked for. Its `dispatched`
    line says `moved`, and such a run is held to `RUNS_AT_MOST` ceilings instead, so a session that commits
    something every time and never finishes is still stopped."""
    found = entries(feature, fairway)
    last = spoken_to(feature, fairway, slice_id)
    cost = [e for e in found if e.kind == "dispatched" and str(e.fields.get("slice", "")) == slice_id
            and e.t >= last and not e.fields.get("free")]
    return sum(1 for e in cost if not e.fields.get("moved")), len(cost)


def runs_allowed(feature: str, fairway: str, slice_id: str) -> int:
    """How many counted runs this slice may have since a person last spoke to it: `ceiling()` — or, once it
    has had its second look, what it had had by then and `attempts` more, so the look's fix can be carried
    to the merge and a slice that cannot be put right still stops soon."""
    found = entries(feature, fairway)
    said = spoken_to(feature, fairway, slice_id)
    looked = max((at for at in looks(found, slice_id) if at >= said), default="")
    if not looked:
        return ceiling()
    before = sum(1 for e in found if e.kind == "dispatched" and str(e.fields.get("slice", "")) == slice_id
                 and said <= e.t <= looked and not e.fields.get("free") and not e.fields.get("moved"))
    return before + attempts()


def looks(found: list[logs.Entry], slice_id: str) -> list[str]:
    """When this slice was given a second look: its `dispatched` lines that say so."""
    return [e.t for e in found if e.kind == "dispatched" and str(e.fields.get("slice", "")) == slice_id
            and e.fields.get("free") == SECOND_LOOK]


def second_look(slice_id: str, feature: str, fairway: str, why: str) -> str:
    """What a stopped slice's second look is told, or `""` where it gets none and the stop stands.

    **A slice that keeps failing is looked at before a person is asked.** Every stop the captain decides for
    itself — the runs spent, a gate missed `attempts` times, a merge refused the same way again — used to go
    straight to a person, and most were a minute's fix a fresh pair of eyes would have made: a seed behind
    the head, a record not written, a file too big to push. So the slice gets one more session, told what
    stopped it and told not to climb the ladder again, and its gate and merge are tried once more after it.

    One look between a person's words, so a slice that cannot be put right still stops. None where the stop
    is not the branch's to answer (`NO_LOOK`, a wait, an open question, a need the fleet ticks or a decider
    answers), where a person or the captain's agent stopped it mid-run, or where the session parked itself:
    its own park says what it needs. A need written for a person is told to the look, because most were
    *run it once more and seed*: one project's captain parked four slices on exactly that.
    """
    flying = FLIGHT.get(slice_id, {})
    cause = str((flying.get("park") or {}).get("cause") or "")
    if STOP.is_set() or cause in NO_LOOK or any(flying.get(one) for one in ("waiting", "halted", "parking",
                                                                            "unanswerable")):
        return ""
    needs = [need for need in (flying.get("park") or {}).get("needs") or [] if isinstance(need, dict)]
    if any(need.get("check") or need.get("decide") for need in needs):
        return ""  # the fleet ticks it, or whoever decides answers it: neither is this branch's to do
    found = entries(feature, fairway)
    said = spoken_to(feature, fairway, slice_id)
    if any(at >= said for at in looks(found, slice_id)) or open_questions(found, slice_id):
        return ""
    claimed = max((index for index, e in enumerate(found)
                   if e.kind == "claimed" and str(e.fields.get("slice", "")) == slice_id), default=0)
    if own_parks(found[claimed:], fairway, slice_id):
        return ""
    asked = "".join(f" It was said to need: {need.get('what')}." for need in needs)
    return SECOND_LOOK_BRIEF.format(why=" ".join((why.rstrip(". ") + "." + asked).split())[:1800].rstrip("."))


def dispatch(slice_id: str, feature: str, fairway: str, retry: str = "",
             free: str = "") -> tuple[bool, str, list[logs.Entry]]:
    """One run of `/sail`, with its `dispatched` line written whatever ends it, and the ceiling held before it
    starts: past `ceiling()` runs since a person last spoke to the slice, it is not run. `free` is why this run
    costs no attempt, where it does not."""
    stuck, had = runs_since(feature, fairway, slice_id)
    if free != SECOND_LOOK and (stuck >= runs_allowed(feature, fairway, slice_id)
                                or had >= RUNS_AT_MOST * ceiling()):
        record(slice_id, cause="gate", plain=SPENT_PLAIN)
        raise Spent(f"{slice_id} has had {had} runs since a person last said anything to it, which is every "
                    f"run `attempts` allows between them: it waits for a person, whoever asks for another")
    note = {"why": "", "free": free}
    closed = stages_closed(slice_id, feature)
    before = head(BRANCH.format(slice=slice_id))
    try:
        finished, why, wrote = ran(slice_id, feature, fairway, retry, note)
        flying = FLIGHT.setdefault(slice_id, {})
        if (finished and not note["free"] and int(flying.get("handovers", 0)) < HANDOVERS  # type: ignore[call-overload]
                and handed_over(slice_id, wrote, closed, stages_closed(slice_id, feature))):
            note["free"] = "it ended at a handover"
            flying["handover"] = True
            flying["handovers"] = int(flying.get("handovers", 0)) + 1  # type: ignore[call-overload]
        return finished, why, wrote
    finally:
        if note.get("started"):
            costless = note["free"] or ("a stop of the fleet" if STOP.is_set() else "")
            moved = head(BRANCH.format(slice=slice_id)) != before
            write(feature, fairway, logs.entry("dispatched", fairway=fairway, slice=slice_id,
                                               **({"free": costless} if costless else {}),
                                               **({"moved": True} if moved and not costless else {})))


def ran(slice_id: str, feature: str, fairway: str, retry: str,
        note: dict) -> tuple[bool, str, list[logs.Entry]]:
    """One run of `/sail`, in the slice's berth, and the lines it wrote. (finished, why not, the lines
    written during it — every slice's, for the caller to read its own out of by `slice`). `note` is told
    whether a session started and whether its run costs nothing."""
    flying = FLIGHT.setdefault(slice_id, {})
    held = flying.get("berth")
    berth = held if isinstance(held, Path) and held.resolve() != ROOT.resolve() else None
    halted(slice_id, fairway)
    try:
        begin = starter(slice_id, fairway, retry, berth)
    except harness.NoHarness as refused:
        # Not a park with a mark missing: the ladder never ran, and saying "no `mark-set` was written" about
        # a session nobody could start would send somebody to read a slice that is fine.
        raise NeverRan(f"{refused}. Or set SLIPWAI_SAIL to a command taking <slice> <fairway>") from refused
    fire("before-stage", stage="drive", slice=slice_id, fairway=fairway)
    started = len(entries(feature, fairway))
    if STOP.is_set():
        raise Stopped()
    refurnish(slice_id, berth)
    # A session of its own, so that `end` reaches the delegates it starts as well as the session; and a
    # `Session`, so that one which said it was finished and stayed is ended rather than waited out.
    process = begin()
    note["started"] = True
    flying["process"] = process
    if isinstance(process, drive.Drive):
        flying["driver"] = process
    try:
        finished, why = watched(process, feature, fairway, slice_id, stage_bound(), started,
                                BRANCH.format(slice=slice_id))
    except Halted as asked:
        if asked.by == talk.PERSON:
            note["free"] = "a person paused or stopped it"
        raise
    finally:
        # A stop, a Ctrl-C, anything that leaves mid-stage: the stage ends with the captain, never after it.
        # A driver whose turn ended is the exception: it is held open for the slice's next prompt, and closed
        # with the slice (`work`), or ended here by anything that left mid-turn.
        if not (isinstance(process, drive.Drive) and process.poll() is not None and not STOP.is_set()):
            end(process)
        flying.pop("process", None)
    if isinstance(process, drive.Drive) and process.unlaunched:
        # The launcher was found and the agent would not start — a first fetch with no network, mostly. That
        # is not the harness refusing the slice, and it is not an attempt: this slice runs in print mode.
        flying.pop("driver", None)
        flying["print"] = process.unlaunched
        print(f"captain: {slice_id}: the agent could not be started over the protocol ({process.unlaunched}); "
              f"this slice runs in print mode", flush=True)
        note["started"] = False  # it never ran: the print-mode run below is the one written down
        return ran(slice_id, feature, fairway, retry, note)
    if isinstance(process, drive.Drive):
        if process.halted is not None and process.halted[1] == talk.PERSON:
            note["free"] = "a person paused or stopped it"
        halted(slice_id, fairway)
        if process.interrupted:
            note["free"] = "a person interrupted it"
            flying["interrupted"] = True
        if process.message_commits:
            process.message_commits = False
            flying["message_commits"] = True
            flying["message_commits_person"] = process.message_commits_person
            process.message_commits_person = False
    # A harness that would not run the session at all exits 1 exactly as a session that ran and failed
    # does. What it said is the only difference, and it is left here for `through_its_gate` to read before
    # it counts this as a run: recap's eight slices were each refused three times in a second.
    refused = process.refusal
    if refused is not None:
        note["free"] = "the harness would not run it"
        flying["refusal"] = refused
    flying["said_park"] = parked_said(process)
    home = conversation(fairway, slice_id)
    for ident in getattr(process, "told", []):
        if refused is not None:
            talk.note(home, "returned", id=ident, why="the harness would not run the session it was handed in")
        else:
            talk.settle(home, ident)
    fire("after-stage", stage="drive", slice=slice_id, fairway=fairway)
    return finished, why, entries(feature, fairway)[started:]


#: How a session says it stopped on what only a person can decide, as `/cruise` tells it to: the last line of
#: its reply, `cruise: parked: <why>` or `parked: <why>`. The board reads a stage's park the same way.
PARKED_SAID = re.compile(r"^[\W_]*(?:[\w-]+:\s*)?parked:\s*(?P<why>\S.*)$", re.IGNORECASE)


def parked_said(process: object) -> str:
    """What a session's last words say it parked on, or `''`: an ACP driver's text of its last turn, or a
    print session's last `result`. Only the reply's last line counts, as a park is how a reply ends.

    `/cruise` tells a slice's session to park by saying so and never by writing a log line, and nothing read
    what it said: a session that stopped on purpose missed its gate, was run again for the attempts it had,
    and was parked at last on a missing mark rather than on what it asked a person for."""
    text = getattr(process, "text", None)
    if not isinstance(text, str):
        text = str(getattr(getattr(process, "ending", None), "said", "") or "")
    last = next((line.strip() for line in reversed(text.splitlines()) if line.strip()), "")
    found = PARKED_SAID.match(last)
    return found.group("why").strip() if found else ""


def record(slice_id: str, **fields: object) -> None:
    """What the park this slice ends on will carry beyond its `why`: a cause, an `until`, needs, then."""
    FLIGHT.setdefault(slice_id, {}).setdefault("park", {}).update(fields)


def local_clock(until: str) -> str:
    """An instant from the log as a person reads a clock on this machine: `21:40`, or the instant itself
    where it is not one this can read."""
    try:
        when = datetime.strptime(until, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except ValueError:
        return until
    return when.astimezone().strftime("%H:%M")


def cause_for(why: str) -> str:
    """The one word for why a run missed its gate, read off the sentence `watched` and `gate_missed` say."""
    if "nothing was written to the deck log" in why:
        return "silence"
    if "`/sail` exited" in why:
        return "exit"
    if "the demo came back" in why:
        return "demo"
    return "gate"


def refurnish(slice_id: str, berth: Path | None) -> None:
    """Bring the berth's projections up to its tree before a session starts in it.

    A berth was furnished once, when it was made, and a migration can land on trunk while its slice is in
    flight: `moorings.caught_up` merges it in here, the canonical agent files change, the berth's ignored
    projection keeps the old ones, and `check-agents` refuses the slice — which a session may not fix, because
    `make agents` writes a control file. hr-test-2's L04 parked on exactly that after a migration, for a
    person to run one command. Projecting again is idempotent and takes seconds.
    """
    if berth is None:
        return
    # And its deck logs, for the same reason: a migration moves the project's, and a link made before it
    # reaches a folder that is gone. A session may not mend that either.
    # First, because the projection below is of whatever tree the merge leaves.
    for said in (moorings.caught_up(ROOT, berth, clearance.trunk()), moorings.linked(ROOT, berth),
                 moorings.furnished(ROOT, berth)):
        if said:
            print(f"captain: {slice_id}: {said}", flush=True)


def own_parks(fresh: list[logs.Entry], fairway: str, slice_id: str) -> list[logs.Entry]:
    """The parks a run of this slice wrote about itself: naming it, or — written by a session that named no
    slice — naming the whole fairway while this was the only slice in flight or saying its id in the why."""
    return [e for e in fresh if e.kind == "parked" and str(e.fields.get("fairway", "")) == fairway
            and (str(e.fields.get("slice", "")) == slice_id
                 or (not e.fields.get("slice") and (len(FLIGHT) <= 1 or slice_id in str(e.fields.get("why", "")))))]


def landed_already(slice_id: str, feature: str, fairway: str) -> bool:
    """Whether this slice is on trunk already: a `merged` line in this fairway's log, or a `granted` merge for
    it in the harbour log — a session may ask for its own merge, and the harbourmaster's answer is the fact.

    Without this a slice merged during a run was judged by the run's gate like any other, found to have set
    no mark *this* turn (its mark was set turns earlier), and driven again — three more sessions on a slice
    already on trunk, then a park on it (hr-test-2). A grant found here is written as this fairway's
    `merged` line, the one every reader closes a claim on; otherwise the slice is claimed and never merged,
    and the next captain resumes it.

    Only a grant answering a `request` in this fairway's own log counts: the answer to a question nobody
    here asked is not evidence the slice was ever sent anywhere.
    """
    own = entries(feature, fairway)
    if any(e.kind == "merged" and str(e.fields.get("slice", "")) == slice_id for e in own):
        return True
    asked = {str(e.fields.get("id", "")) for e in own if e.kind == "request" and e.fields.get("what") == "merge"}
    grant = next((e for e in harbour_entries() if e.kind == "granted" and e.fields.get("what") == "merge"
                  and str(e.fields.get("slice", "")) == slice_id and str(e.fields.get("fairway", "")) == fairway
                  and str(e.fields.get("request", "")) in asked and e.fields.get("commit")), None)
    if grant is None:
        return False
    write(feature, fairway, logs.entry("merged", fairway=fairway, slice=slice_id, commit=str(grant.fields["commit"])))
    return True


def skipper_command(slice_id: str, feature: str, fairway: str, asked: list[logs.Entry],
                    berth: Path | None) -> tuple[list[str], dict[str, str]]:
    """What decides a slice's open questions under `/cruise`: (argv, the environment it runs under).

    `SLIPWAI_SKIPPER` replaces the whole thing and takes `<slice> <fairway> <ids>` after it, as `SLIPWAI_SAIL`
    does for the ladder — which is how the suite drives a fake owner.
    """
    ids = [str(e.fields.get("id", "")) for e in asked]
    told = {**naming(slice_id, fairway, "", berth), "SLIPWAI_STAGE": "decide"}
    named = os.environ.get("SLIPWAI_SKIPPER")
    if named:
        return [*named.split(), slice_id, fairway, ",".join(ids)], {**os.environ, **told}
    chosen, _said = harness.choose()
    template, _ = harness.template(chosen)
    prompt = skipper_prompt(slice_id, feature, fairway, asked, berth)
    line = template.replace("{prompt}", shlex.quote(prompt)) + harness.model_flags(chosen, sail_model(chosen))
    return harness.program(shlex.split(line)), {**harness.child_environment(chosen), **told}


def skipper_prompt(slice_id: str, feature: str, fairway: str, asked: list[logs.Entry],
                   berth: Path | None = None) -> str:
    """What the skipper's session is asked: decide these questions as `/cruise` says, and end."""
    listed = "\n".join(f"- {e.fields.get('id')}: {e.fields.get('what')}" for e in asked)
    where = deck(feature, fairway).relative_to(ROOT).as_posix()
    prompt = (f"This run is under /cruise, with `decide: {cruising()}`. Slice {slice_id} on fairway {fairway} "
              f"stopped on these open product questions:\n{listed}\n\nDecide each one as "
              f"`commands/cruise.md` *Decisions* says: put it to a fresh `{SKIPPER}` delegate "
              f"(`agents/{SKIPPER}.md` is its brief; where this harness cannot delegate, read the brief and "
              f"decide exactly as it says), under a number from `python3 scripts/agents/ids.py reserve "
              f"decision <count> {slice_id}`. Write each entry as its own file, "
              f"`specs/{clearance.feature_of_slice(slice_id)}/decisions/D<n>.md`, run `make decisions`, write the "
              f"decision into the artifact the stage owns, and append one JSON line per decided question to "
              f"`{where}`: {{\"v\": 1, \"t\": <now, UTC, ...Z>, \"kind\": \"decision\", \"fairway\": "
              f"\"{fairway}\", \"slice\": \"{slice_id}\", \"id\": <the question's id>, \"what\": \"D<n>: <the "
              f"decision>\", \"decided_by\": \"{SKIPPER}\"}}. A question the brief answers `unavailable` is not "
              f"decided: write nothing for it. Decide only these, build nothing, and end.")
    if berth is not None:
        prompt += f"\n\nYou are in this slice's berth, the worktree at {berth}; work there."
    return prompt


def skipper_starter(slice_id: str, feature: str, fairway: str, asked: list[logs.Entry],
                    berth: Path | None = None) -> Callable[[], subprocess.Popen | drive.Drive]:
    """What starts the skipper's round, as `starter` is to the ladder's: `SLIPWAI_SKIPPER` first, then the
    protocol where `SLIPWAI_ACP` says so, then the print mode."""
    over = None if os.environ.get("SLIPWAI_SKIPPER") else drive.protocol()
    if over is None:
        argv, environment = skipper_command(slice_id, feature, fairway, asked, berth)
        return lambda: harness.Session(argv, berth or ROOT, environment)
    launch, row, _said = over
    told = {**naming(slice_id, fairway, "", berth), "SLIPWAI_STAGE": "decide"}
    environment = {**harness.child_environment(row), **drive.acp_environment(row), **told}
    prompt = skipper_prompt(slice_id, feature, fairway, asked, berth)
    return lambda: drive.Drive(launch, berth or ROOT, environment, prompt, model=sail_model(row),
                               kept=logs.run_dir(berth or ROOT) / "acp" / f"{slice_id}-decide")


def skipper_round(slice_id: str, feature: str, fairway: str, asked: list[logs.Entry]) -> list[str]:
    """Put a cruising slice's open questions to the skipper. The ids still open after it, every one where it
    could not run.

    The session's own prompt says to decide under `/cruise`, and a session can still stop to ask — the rule
    is prose. This is the same rule as a step the captain takes: one owner's round, in the slice's berth,
    before anything is parked for a person. Only what the owner cannot decide reaches the board.
    """
    ids = [str(e.fields.get("id", "")) for e in asked]
    flying = FLIGHT.setdefault(slice_id, {})
    held = flying.get("berth")
    berth = held if isinstance(held, Path) and held.resolve() != ROOT.resolve() else None
    try:
        begin = skipper_starter(slice_id, feature, fairway, asked, berth)
    except harness.NoHarness as refused:
        print(f"captain: {slice_id}'s questions were not put to the skipper: {refused}", flush=True)
        return ids
    if STOP.is_set():
        raise Stopped()
    print(f"captain: {slice_id} stopped on {', '.join(ids)}; putting them to {SKIPPER}", flush=True)
    fire("before-stage", stage="decide", slice=slice_id, fairway=fairway)
    started = len(entries(feature, fairway))
    refurnish(slice_id, berth)
    process = begin()
    flying["process"] = process
    try:
        watched(process, feature, fairway, slice_id, stage_bound(), started)
    finally:
        end(process)
        flying.pop("process", None)
    fire("after-stage", stage="decide", slice=slice_id, fairway=fairway)
    still = {str(e.fields.get("id", "")) for e in logs.unanswered(asked, [*entries(feature, fairway), *harbour_entries()])}
    return [one for one in ids if one in still]


def put_already(fairway: str, slice_id: str) -> Path:
    """Where this machine records which of a parked slice's questions were put to the skipper, so a question
    it left open — `unavailable`, a fact nobody here has — is not put to it again on every turn."""
    return fleet.RUNNING / f"skipper-{fairway}--{slice_id}.put"


def settled(found: list[logs.Entry], slice_id: str) -> bool:
    """Whether a slice parked on questions has had every one of them answered (`open_questions`)."""
    return any(e.kind == "question" and str(e.fields.get("slice", "")) == slice_id for e in found) \
        and not open_questions(found, slice_id)


def park_waited_on_questions(found: list[logs.Entry], parks: list[logs.Entry]) -> bool:
    """Whether the newest of a slice's open parks was waiting on its questions: one asked by then and not yet
    decided by then, the rule the harbourmaster clears such a park by.

    A park written after every question was decided is about something else. game-club-manager's CL-01,
    DS-03 and PE-01 were built and waiting on a merge, and every turn resumed them as answered by decisions
    taken the day before: the session re-entered, found nothing to do, parked on the host again, and was
    resumed again — over a hundred claims a stream, a paid session each time.
    """
    if not parks:
        return False
    park = parks[-1]
    slice_id = str(park.fields.get("slice", ""))
    asked = [e for e in found if e.kind == "question" and e.t <= park.t and str(e.fields.get("slice", "")) == slice_id]
    return bool(asked) and bool(logs.unanswered(asked, [e for e in [*found, *harbour_entries()] if e.t <= park.t]))


def decide_parked(feature: str, fairway: str, held: dict[str, str]) -> list[str]:
    """Put the open questions of every slice parked on its own to the skipper, once each, under `/cruise`.
    The slices whose every question is now decided.

    A restart found L07, L09, L13 and L21 parked on questions for a person that a cruising run should never
    have asked one, and the fix to the session's prompt reaches only slices dispatched after it. So a turn
    starts with the parks already standing: each one's questions go to the skipper in its berth, the rounds
    side by side, and a slice whose questions are all decided is resumed, told the decisions. The park
    itself is the harbourmaster's to clear, which it does on the same evidence — the `decision` lines.
    """
    if not cruising():
        return []
    found = entries(feature, fairway)
    rounds: dict[str, list[logs.Entry]] = {}
    for slice_id in held:
        got = talk.read_bytes(put_already(fairway, slice_id))
        done = set(got[0].decode("utf-8", errors="replace").split()) if got else set()
        asked = [e for e in open_questions(found, slice_id) if str(e.fields.get("id", "")) not in done]
        if asked:
            rounds[slice_id] = asked

    def one(slice_id: str, asked: list[logs.Entry]) -> None:
        berth, _why = moored(slice_id)
        FLIGHT[slice_id] = {"berth": berth} if berth is not None else {}
        try:
            skipper_round(slice_id, feature, fairway, asked)
        finally:
            FLIGHT.pop(slice_id, None)
        mark = put_already(fairway, slice_id)
        mark.parent.mkdir(parents=True, exist_ok=True)
        with mark.open("a", encoding="utf-8") as handle:
            handle.write("".join(f"{e.fields.get('id')}\n" for e in asked))

    threads = [threading.Thread(target=one, args=(slice_id, asked), name=f"decide-{slice_id}", daemon=True)
               for slice_id, asked in rounds.items()]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    found = entries(feature, fairway)
    parks = logs.open_parks(found, harbour_entries(), fairway)
    answered = [slice_id for slice_id in held if settled(found, slice_id) and park_waited_on_questions(
        found, [e for e in parks if str(e.fields.get("slice", "")) == slice_id])]
    for slice_id in answered:
        ids = sorted({str(e.fields.get("id", "")) for e in found
                      if e.kind == "question" and str(e.fields.get("slice", "")) == slice_id})
        TOLD[slice_id] = (f"it was parked on {', '.join(ids)}, and those are now decided: the `decision` lines "
                          f"and the decisions.md entries carry the answers. Carry on from them")
    return answered


def through_its_gate(slice_id: str, feature: str, fairway: str, bound: int) -> tuple[bool, str]:
    """Drive the slice until its gate is satisfied, or say why it will not be. (satisfied, why not).

    The gate is every mark the chart says this slice `sets`, plus a `demo`, written during the turn that
    just ran. **Every run that misses it is a retry, up to `attempts`** — a demo sent back, a mark not set,
    no demo, a stage ended for silence, `/sail` exiting non-zero. Only the sent-back demo used to be one,
    and the rest parked on the first run, so a session that fell over once cost a person a visit to a slice
    a second run would have finished. Each retry is told why the last did not close, and the park, when
    `attempts` is spent, carries the last reason and the count.

    Two things are not retried, because a second run cannot change them: an open question, which only a
    person answers, and a session that parked itself, whose reason is already the newest line. **Under
    `/cruise` an open question is the skipper's first**: one round of it, and the slice is run again on its
    decisions as a retry; only a question it leaves open is parked for a person.
    """
    tried, retry = 0, TOLD.pop(slice_id, "")
    costless = ""  # why the next run costs no attempt, where it does not
    put: set[str] = set()  # the questions already put to the skipper, so a round is never repeated
    promised = sets_of(slice_id)
    while True:
        try:
            finished, why, fresh = dispatch(slice_id, feature, fairway, retry, costless)
        except Spent as spent_all:
            return False, str(spent_all)
        except NeverRan as refused:
            record(slice_id, cause="exit")
            return False, str(refused)
        costless = ""
        refused_run = FLIGHT.get(slice_id, {}).pop("refusal", None)
        if refused_run is not None:
            # Not a run: the harness said no before the ladder started. A pause with the time on it, no
            # attempt spent, nobody asked anything — the harbourmaster clears it when the time comes.
            record(slice_id, cause=refused_run.cause, until=refused_run.until)
            return False, (f"the harness would not run {slice_id} ({refused_run.said}). Paused until "
                           f"{local_clock(refused_run.until)}, no attempt spent")
        person = FLIGHT.get(slice_id, {}).pop("message_commits_person", False)
        if FLIGHT.get(slice_id, {}).pop("message_commits", False) and finished:
            # A message's turn committed after the ladder's own turn ended, so the lines this run wrote may
            # be about the head before it: once more to close the gate on this head — at no attempt's cost
            # only where the message was a person's; a captain's message that commits buys no free run.
            costless = "a person's message committed after its run" if person else ""
            retry = "a message committed to the slice after its demo; close the gate again on this head"
            FLIGHT.setdefault(slice_id, {})["carry"] = True
            print(f"captain: {slice_id}: a message's turn committed after the run; its gate is read again", flush=True)
            continue
        if FLIGHT.get(slice_id, {}).pop("interrupted", False):
            # A person interrupted the run and was answered: the turn was cancelled, not failed, so it costs
            # no attempt. The slice is through if the lines say so, and otherwise carries on where it was.
            if landed_already(slice_id, feature, fairway):
                return True, ""
            missing, found = owed(fresh, slice_id, promised, entries(feature, fairway))
            if closed_gate(missing, found, unseeded(found, slice_id, feature)):
                return True, ""
            retry = "a person interrupted it to say something, and was answered; carry on from where it was"
            FLIGHT.setdefault(slice_id, {})["carry"] = True
            print(f"captain: {slice_id} was interrupted by a message; carrying on, no attempt spent", flush=True)
            continue
        if FLIGHT.get(slice_id, {}).pop("handover", False) and not landed_already(slice_id, feature, fairway):
            # The session ended where it was asked to, with a stage closed: the next part of the slice, in a
            # new session, at no attempt's cost. `dispatch` counts them, so a slice cannot hand over for ever.
            retry = ""
            print(f"captain: {slice_id} ended a part at a handover; starting the next in a new session", flush=True)
            continue
        tried += 1
        own = own_parks(fresh, fairway, slice_id)
        asked = open_questions(entries(feature, fairway), slice_id) if own or finished else []
        fresh_asks = [e for e in asked if str(e.fields.get("id", "")) not in put]
        if fresh_asks and cruising():
            put |= {str(e.fields.get("id", "")) for e in asked}
            left = skipper_round(slice_id, feature, fairway, asked)
            if not left and tried <= bound:
                retry = (f"the questions it stopped on ({', '.join(sorted(put))}) were decided by {SKIPPER}; "
                         f"the `decision` lines and the decisions.md entries carry the answers. Carry on from "
                         f"them")
                print(f"captain: {slice_id}'s questions are decided; running it again", flush=True)
                continue
            if left:
                asked = [e for e in asked if str(e.fields.get("id", "")) in left]
        if own:
            return False, str(own[-1].fields.get("why", ""))
        if landed_already(slice_id, feature, fairway):
            return True, ""
        if finished:
            missing, found = owed(fresh, slice_id, promised, entries(feature, fairway))
            dark = unseeded(found, slice_id, feature)
            if closed_gate(missing, found, dark):
                # Whichever turn wrote the lines: the evidence is whole at this head, so this run is not a
                # failed attempt and nothing more is asked of it. A run that ended for silence or an exit
                # still answers for how it ended — a message turn that hung is held to the stage bound.
                return True, ""
            asked = open_questions(fresh, slice_id) if not asked else asked
            if asked:
                # Before the mark check: a stage that stopped to ask is not a stage that wrote nothing, and
                # the park has to carry the question, because the person reading it answers it.
                said = "; ".join(f"{e.fields.get('id')}: {e.fields.get('what')}" for e in asked)
                record(slice_id, cause="question")
                return False, (f"{slice_id} is awaiting a decision — {said}. A person answers with "
                               f"`/cruise-tell {fairway} <answer>`; the captain records the decision and "
                               f"resumes {slice_id}")
            why = gate_missed(slice_id, promised, missing, found, dark)
        said = str(FLIGHT.get(slice_id, {}).pop("said_park", "") or "")
        if said:
            # The session parked on purpose, in its reply's last line: park on its words, with a need a person
            # answers, rather than spend another run on a session that said why it stopped.
            record(slice_id, cause="other", needs=[person_need(said)])
            return False, f"{slice_id} parked, saying: {said}"
        chosen = gate_failed(slice_id, feature, fairway, why, tried, bound)
        if chosen["verb"] == "retry":
            retry = str(chosen["note"])
            print(f"captain: {slice_id} run {tried} did not close its gate — {why}. Running it again",
                  flush=True)
            continue
        carried: dict[str, object] = {"cause": cause_for(why)}
        if "`seeded`" in why:
            carried["needs"] = seed_need(slice_id, feature)
        if chosen.get("needs"):
            carried["needs"] = [*carried.get("needs", []), person_need(chosen["needs"])]  # type: ignore[list-item]
        record(slice_id, **carried)
        return False, str(chosen["why"])


def agent_failed(fault: BaseException, during: str) -> None:
    """The one path by which the captain program lets its agent go — from the main thread, and from a thread of
    the agent's own (`Helm.later`) alike: whatever its machinery raised, the stream carries on as the program
    alone. `HELM` is dropped first, so nothing new is put to it while it is let go; then every event still
    open is closed by the rule with its closing record, every ask put in the background is answered — a
    message to the stream marked unaddressed — and the captain's session ended (`Helm.fail`); `captain.json`
    says `agent: false`, why and when; the slices' sessions are ruled on by the fixed rule again; and it is said
    once, as a `noted` line nothing waits on. The next start of the program tries the agent again, which the
    status and that line say."""
    global HELM
    with FAILING:
        if "agent-failed" in NOTED:
            return
        NOTED.add("agent-failed")
        held, HELM = HELM, None
    drive.ruling = RULING
    feature, fairway = ON.get("feature", ""), ON.get("fairway", "")
    why = f"the captain agent failed while {during} ({type(fault).__name__}: {str(fault)[:200]})"
    print(f"captain: {why}; {fairway} runs on the program alone", flush=True)
    try:
        if held is not None:
            held.fail(why)
    except Exception as failing:  # noqa: BLE001 — letting it go must not be what fails
        print(f"captain: letting the captain agent go met {type(failing).__name__}: {failing}", flush=True)
    if fairway:
        try:
            captain_agent.say_status(logs.run_dir(ROOT) / "events" / fairway, False, why)
        except OSError:
            pass  # the folder is what failed, as often as not: the deck line below says it
    if feature and fairway:
        try:
            write(feature, fairway, logs.entry("noted", fairway=fairway, by="captain program",
                                               what=f"{why[0].upper()}{why[1:]}; the stream runs on the program "
                                                    f"alone until the captain is started again"))
        except (OSError, logs.Unreadable):
            pass


def guarded(during: str, call: Callable[[], Any], fallback: Any = None) -> Any:
    """`call` with the agent's failure turned into the rule: `fallback` where it raised. A stop is not a failure
    (`Stopped` is no `Exception`) and goes through."""
    try:
        return call()
    except Exception as fault:  # noqa: BLE001 — the boundary itself
        agent_failed(fault, during)
        return fallback


def facts_or_rule(kind: str, facts: Callable[[], dict]) -> dict | None:
    """The facts a choice is put with, gathered by the program outside the boundary: a fault here is the
    program's, said as its own, and that one choice is the rule's — the agent is not let go for it."""
    try:
        return facts()
    except Exception as fault:  # noqa: BLE001 — the program alone never gathers these, so they never stop it
        print(f"captain: {kind} decided by the rule — the captain program could not gather its facts "
              f"({type(fault).__name__}: {fault})", flush=True)
        return None


def decided(kind: str, slice_id: str, facts: Callable[[], dict], may: list[str],
            default: list[dict], check: captain_events.Check | None = None) -> list[dict]:
    """The one seam every choice the captain makes goes through: the facts the choice needs, the orders it
    may take, and the order the fixed rule gives (`captain_rules`). On the program alone the rule's order is
    the answer, and nothing is asked or written; `facts` is a callable so that path never pays for it. With
    an agent, `captain_events.Helm` puts it as an event and holds what comes back to `check` and the rules."""
    helm = HELM
    if helm is None:
        return default
    known = facts_or_rule(kind, facts)
    if known is None:
        return default
    return guarded(f"deciding {kind}", lambda: helm.decide(kind, slice_id, known, may, default, check)[0], default)


def gate_failed(slice_id: str, feature: str, fairway: str, why: str, tried: int, bound: int) -> dict:
    """After a run that did not close its gate: retry with what note, or park with what reason."""
    default = captain_rules.after_gate(slice_id, why, tried, bound)
    may = ["retry", "park", "say", "ask", "none"] if tried <= bound else ["park", "say", "ask", "none"]
    facts = lambda: {"slice": slice_id, "why": why, "cause": cause_for(why), "tried": tried,  # noqa: E731
                     "attempts": bound, "sets": sets_of(slice_id)}

    def check(order: dict, done: list[dict]) -> str:
        if order.get("slice") != slice_id:
            return f"this event is about {slice_id}, not {order.get('slice')}"
        if any(one["verb"] in ("retry", "park") for one in done):
            return f"{slice_id} has its decision already"
        if order["verb"] == "retry" and tried > bound:
            return f"{slice_id} has had {tried} run(s), which is every one `attempts` allows: it parks"
        return ""
    chosen = [one for one in decided("gate-failed", slice_id, facts, may, [default], check)
              if one.get("verb") in ("retry", "park")]
    return chosen[0] if chosen else default


def choice(feature: str, candidates: list[str], free: int,
           flying: list[str]) -> tuple[list[dict], Callable[[], dict], captain_events.Check]:
    """A choice of which slices start: the rule's order, the facts, and the check an agent's order is held to."""
    default = captain_rules.choose_next(candidates, free)
    facts = lambda: next_facts(feature, candidates, free, flying)  # noqa: E731

    def check(order: dict, done: list[dict]) -> str:
        started = [str(one.get("slice")) for one in done if one["verb"] == "start"]
        if order.get("slice") not in candidates:
            return (f"{order.get('slice')} is not one clearance lets start now: "
                    f"{', '.join(candidates)} {'is' if len(candidates) == 1 else 'are'}")
        if order.get("slice") in started:
            return f"{order.get('slice')} is started already"
        if len(started) >= free:
            return f"the stream has {free} free slot(s), and they are taken"
        return ""
    return default, facts, check


def choose(feature: str, fairway: str, candidates: list[str], free: int, flying: list[str],
           now: Callable[[], tuple[list[str], int]] | None = None) -> list[str]:
    """Which of the slices that may start now do start: every one where there is room for them all, and
    otherwise the choice — the first `free` of them by the fixed rule, or the agent's. An agent's choice can
    take up to its bound, so `now` reads clearance and the free slots again once it is made, and what has
    stopped being allowed meanwhile is not started."""
    default, facts, check = choice(feature, candidates, free, flying)
    if free <= 0 or len(candidates) <= free:
        return [str(one["slice"]) for one in default]
    asked = HELM is not None
    orders = [one for one in decided("choose-next", "", facts, ["start", "say", "none"], default, check)
              if one.get("verb") == "start"]
    chosen = [str(one["slice"]) for one in orders]
    if asked and now is not None:
        still, room = now()
        chosen = [one for one in chosen if one in still][:max(0, room)]
    said_started({"orders": [one for one in orders if one.get("id")]}, chosen,
                 "it may no longer start: held, parked, or no slot free")
    return chosen


def ask_choice(feature: str, candidates: list[str], free: int, flying: list[str], pending: dict) -> None:
    """Put the choice of the next slices to the agent without waiting for it: `pending` is filled with what it
    chose, or the rule's order at the bound, for the loop to start once it is there."""
    helm = HELM
    default, facts, check = choice(feature, candidates, free, flying)

    def then(orders: list[dict], _by: str) -> None:
        pending.update(chosen=[str(one["slice"]) for one in orders if one.get("verb") == "start"], done=True,
                       orders=[one for one in orders if one.get("verb") == "start" and one.get("id")])
    pending["asked"] = True
    known = facts_or_rule("choose-next", facts) if helm is not None else None
    if known is None or guarded("putting choose-next", lambda: helm.later(  # type: ignore[union-attr]
            "choose-next", "", known, ["start", "say", "none"], default, then, check)) is None:
        then(default, "rule")  # let go meanwhile, its facts not gathered, or failed before it was asked: the rule's choice, at once


def said_started(pending: dict, starting: list[str], why: str) -> None:
    """Each start the captain ordered, carried out or not, on its result: accepted is not the same as started."""
    helm = HELM
    for one in pending.get("orders") or []:
        if helm is not None:
            helm.carried(one, str(one.get("slice")) in starting, why)


def still_startable(feature: str, fairway: str, queued: list[str], flying: list[str]) -> tuple[list[str], int]:
    """Of the slices waiting to start, those that still may — clearance's new ones and the stream's own
    claimed ones, none held through its conversation, and none at all while the stream is parked — and the
    slots free now, read afresh rather than as they were when the choice was put."""
    found = entries(feature, fairway)
    parked, _ = state(found, fairway)
    fresh, _ = next_slices(fairway, flying)
    claimed = set(logs.unmerged(found))
    still = [] if parked else [one for one in queued if (one in fresh or one in claimed)
                               and not held_by_talk(fairway, [one])]
    return still, allowed(fairway, len(flying), found) - len(flying)


def stuck_check(fairway: str, slice_id: str) -> captain_events.Check:
    """What an order answering a stuck slice is held to: it is about that slice, and a park is refused — with a
    result saying so — where a person holds the slice."""
    def check(order: dict, done: list[dict]) -> str:
        if order.get("slice") != slice_id:
            return f"this event is about {slice_id}"
        home = conversation(fairway, slice_id)
        if order.get("verb") == "park" and (talk.halted(home)[1] == talk.PERSON or captain_orders.person_asked(home)):
            return f"a person holds {slice_id}, and their hold stands until they lift it"
        return ""
    return check


def look_stuck(feature: str, fairway: str, flying: list[str]) -> None:
    """Wake the captain once for each new warning on a slice in flight — taking long, going in circles, gone
    quiet — read off its activity log by `stuck`, the fold the board's card shows. The rule does nothing
    here, as the program did before: the stage bound still ends a slice that writes nothing."""
    for slice_id in flying:
        got = talk.read_bytes(logs.run_dir(ROOT) / "activity" / fairway / f"{slice_id}.jsonl", stuck.TAIL, -stuck.TAIL)
        found = stuck.stuck(stuck.parsed(got[0], got[1] > stuck.TAIL) if got else [], slice_id)
        kinds = {one["kind"] for one in found}
        seen = STUCK.setdefault(slice_id, {})
        moment = time.monotonic()
        fresh = {kind for kind in kinds if moment - seen.get(kind, -CLEAR) >= CLEAR}
        seen.update({kind: moment for kind in kinds})
        helm = HELM
        if not fresh or helm is None:
            continue

        check = stuck_check(fairway, slice_id)

        def then(chosen: list[dict], _by: str, slice_id: str = slice_id) -> None:
            for one in chosen:
                home = conversation(fairway, slice_id)
                person = talk.halted(home)[1] == talk.PERSON or captain_orders.person_asked(home)
                if one.get("verb") == "park" and helm is not None and one.get("id"):
                    helm.carried(one, slice_id in FLIGHT and not person,
                                 "a person holds it" if person else "its turn had already ended")
                if one.get("verb") == "park" and slice_id in FLIGHT and not person:
                    # Ended through its conversation, as a person's stop is, and parked where it ends.
                    FLIGHT[slice_id]["parking"] = str(one.get("why") or "its captain parked it")
                    if one.get("needs"):  # what would let it go on, carried as the gate-failed park carries it
                        FLIGHT[slice_id]["parking_needs"] = [person_need(one["needs"])]
                    talk.send(conversation(fairway, slice_id), "stop", str(one.get("why") or ""),
                              by=f"captain:{fairway}")
        guarded("putting stuck", lambda: helm.later("stuck", slice_id, {"slice": slice_id, "warnings": found},
                                                    ["message", "pause", "stop", "park", "say", "ask", "none"],
                                                    [captain_rules.none("stuck")], then, check))


#: How many earlier messages go with a new one to the captain's agent.
EARLIER = 10


def said_before(home: Path, ident: str) -> list[dict[str, str]]:
    """The conversation so far, for an agent that remembers none of it: the last `EARLIER` things said to this
    captain before the message `ident`, each with what was answered, oldest first."""
    found = [{"t": one["t"], "from": one["from"], "text": one["text"][:600],
              **({"you answered": one["reply"][:600]} if one["reply"] else {})}
             for one in talk.receipts(home) if one["kind"] == "say" and one["id"] != ident and one["text"]]
    return found[-EARLIER:]


def heard_captain(fairway: str, feature: str = "") -> None:
    """Put what was said to this stream's captain to its agent, one event a message: where it goes is the
    captain's to decide. With no agent `heard_stream` is the whole of it. Each is put once: one a silent agent
    left is closed by the rule — its `told` has already done what a `told` does — and not put again."""
    helm = HELM
    if helm is None:
        return
    home = talk.place(logs.run_dir(ROOT), fairway, talk.CAPTAIN)
    for message in [one for one in talk.queued(home) if str(one["id"]) not in handed_to_captain(home)]:
        ident = str(message["id"])
        talk.note(home, "delivered", id=ident, mode=str(message.get("mode") or "wait"))
        facts = {"inbox": ident, "from": str(message.get("from") or ""), "text": str(message.get("text") or ""),
                 "mode": str(message.get("mode") or "wait"), "t": str(message.get("t") or ""),
                 # What it answers, where it answers something: a person's answer to the captain's own `ask`.
                 **({"of": str(message["of"])} if message.get("of") else {}),
                 # What was said here before and what the captain answered: each wake-up starts with no memory
                 # of the last, and a reply that does not know the conversation reads as a stranger's.
                 **({"earlier": earlier} if (earlier := said_before(home, ident)) else {})}

        def then(orders: list[dict], by: str, ident: str = ident) -> None:
            # Read only where an order answers these words — a `say` or an `ask` to the person, or the message
            # routed on — never because the captain did something else on the same event, such as a pause.
            addressed = by == "captain" and any(
                one.get("verb") in ("say", "ask") or (one.get("verb") == "message" and str(one.get("of")) == ident)
                for one in orders)
            if not addressed:
                talk.note(home, "unaddressed", id=ident, why="its captain did not answer it; the stream's log has it "
                                                            "as a `told`, which answers a park it has")
            elif feature:
                read_told(feature, fairway, ident)
            talk.settle(home, ident)
        guarded("putting a message", lambda: helm.later("message", "", facts,
                                                        ["message", "pause", "resume", "stop", "say", "ask", "none"],
                                                        [captain_rules.none("message")], then))


def read_told(feature: str, fairway: str, inbox_id: str) -> None:
    """The `told` a person's words to the stream became is read once its captain has acted on them: a `read`
    naming the `told`'s instant, as every reader honours, and its inbox id, which ties it to that `told` alone
    where another line shares its second. Without it the words stayed unread after the captain had answered,
    and an hour later a person at the wheel was told their message had gone unanswered."""
    found = entries(feature, fairway)
    if any(e.kind == "read" and str(e.fields.get("inbox", "")) == inbox_id for e in found):
        return
    told = next((e for e in found if e.kind == "told" and str(e.fields.get("inbox", "")) == inbox_id), None)
    if told is not None:
        write(feature, fairway, logs.entry("read", fairway=fairway, told=told.t, inbox=inbox_id))


def handed_to_captain(home: Path) -> set[str]:
    """The messages already put to the captain's agent once: a silent agent's are put again only at a turn."""
    return {str(one.get("id", "")) for one in talk.thread(home) if one.get("kind") in ("delivered", "returned")}


def trunk_red(fairway: str, red: logs.Entry) -> None:
    """Tell the captain once per red commit that trunk is red: the hold is the program's, whatever it says."""
    helm = HELM
    if helm is None:
        return
    commit = str(red.fields.get("commit", ""))
    told = helm.events / f"trunk-red-{commit[:12] or 'unknown'}"
    if told.exists():
        return
    told.parent.mkdir(parents=True, exist_ok=True)
    told.write_text(red.t + "\n", encoding="utf-8")
    guarded("deciding trunk-red", lambda: helm.decide(
        "trunk-red", "", {"commit": commit, "job": str(red.fields.get("job", "")), "t": red.t},
        ["say", "ask", "message", "pause", "none"], [captain_rules.none("trunk-red")]))


class Stream:
    """What the helm asks of this program about the stream it is captain of."""

    def __init__(self, feature: str, fairway: str) -> None:
        self.feature, self.fairway = feature, fairway

    def slices(self) -> set[str]:
        charted, _ = clearance.chart()
        return {str(one) for one, body in (charted.get("slices") or {}).items()
                if str((body or {}).get("fairway", "")) == self.fairway}

    def fairways(self) -> set[str]:
        charted, _ = clearance.chart()
        named = {str((body or {}).get("fairway", "")) for body in (charted.get("slices") or {}).values()}
        return {one for one in named | {str(one) for one in (charted.get("fairways") or {})} if one}

    def merged(self, slice_id: str) -> bool:
        return any(e.kind == "merged" and str(e.fields.get("slice", "")) == slice_id
                   for e in entries(self.feature, self.fairway))

    def merging(self, slice_id: str) -> bool:
        return bool(FLIGHT.get(slice_id, {}).get("merging"))

    def hold(self, slice_id: str, why: str) -> None:
        hold_talk(self.fairway, slice_id, why)

    def noted(self, why: str) -> None:
        """Say in the deck log something about the captain agent a person should know — the commands its session
        was refused while it answered one event, counted, the first named — as a `noted` line nothing waits on.
        At most one an event, which `captain.per_hour` bounds."""
        write(self.feature, self.fairway, logs.entry("noted", fairway=self.fairway, by="captain program",
                                                     what=why[:400]))

    def decided(self, slice_id: str, question: str, answer: str) -> str:
        """Write the captain's answer to a slice's mid-turn question as a `decision`: in the log for a person to
        review, and counted toward the ceiling on unreviewed decisions like any decision nobody has read."""
        ident = f"captain-{slice_id}-{logs.now().replace('-', '').replace(':', '')}"
        write(self.feature, self.fairway, logs.entry("decision", fairway=self.fairway, id=ident, slice=slice_id,
                                                     what=f"{question} — {answer}", decided_by=f"captain:{self.fairway}"))
        return ident

    def state(self) -> dict:
        """The stream as its log says it now: what is in flight, claimed, merged and parked, and its newest
        lines. Never what the agent remembers: a cold start reads the same."""
        found = entries(self.feature, self.fairway)
        whole, held = state(found, self.fairway)
        return {"feature": self.feature, "in_flight": sorted(FLIGHT), "unmerged": logs.unmerged(found),
                "merged": sorted({str(e.fields.get("slice", "")) for e in found if e.kind == "merged"}),
                "parked": held, "stream_parked": whole, "attempts": attempts(),
                "trunk_red": bool(red_trunk()),
                "recent": [{"t": e.t, "kind": e.kind, **{k: v for k, v in e.fields.items() if k != "fairway"}}
                           for e in found[-40:]]}


def helm(feature: str, fairway: str) -> captain_events.Helm | None:
    """The stream's captain agent, where `harbour.json` asks for one and its session can be held over the
    protocol, with the ruling of what a slice's session asks mid-turn handed to it. Where the harness has no
    proven launch over the protocol there is none, the stream runs on the program alone, and it says so
    once — on its output, and beside its events for the board's reader."""
    held = captain_agent.settings(harbour())
    run = logs.run_dir(ROOT)
    events = run / "events" / fairway
    overriding = captain_agent.overridden(harbour())
    if overriding and "captain-env" not in NOTED:
        # Said once: a variable left in a shell is otherwise invisible, and the stream is not what its file says.
        # On its output and beside its events for the board's reader — never in the deck log, which a run on
        # the program alone must leave exactly as it always did.
        NOTED.add("captain-env")
        print(f"captain: {fairway}: {overriding}", flush=True)
    if not held["agent"]:
        if overriding:
            captain_agent.say_status(events, False, overriding)
        return None
    started = captain_agent.launch()
    if isinstance(started, str):
        captain_agent.say_status(events, False, started)
        print(f"captain: {fairway} has {started}; it runs on the program alone", flush=True)
        return None
    captain_agent.say_status(events, True, overriding)
    found = captain_events.Helm(run, fairway, captain_agent.Runner(fairway, run, held, started),
                                Stream(feature, fairway), say=lambda line: print(line, flush=True), settings=held,
                                failed=agent_failed)
    drive.ruling = lambda ask: guarded("ruling on an ask", lambda: found.ruling(ask, captain_rules.on_ask(ask)),
                                       RULING(ask))
    return found


def next_facts(feature: str, candidates: list[str], free: int, flying: list[str]) -> dict:
    """What a choice of the next slice needs: the free slots, each cleared slice with what it steers by,
    what it sets and how far along it is, and what is in flight."""
    charted, _ = clearance.chart()
    slices = charted.get("slices") or {}
    found = entries(feature, ON.get("fairway", "")) if ON.get("fairway") else []
    return {"free": free, "in_flight": list(flying),
            "cleared": [{"slice": one, "steers_by": [str(m) for m in ((slices.get(one) or {}).get("steers_by") or [])],
                         "sets": [str(m) for m in ((slices.get(one) or {}).get("sets") or [])],
                         "progress": progress(feature, one, found)} for one in candidates]}


def gate_missed(slice_id: str, promised: list[str], missing: list[str], found: evidence.Standing,
                dark: bool = False) -> str:
    """Why a run that finished did not close the gate, in the words the park and the retry carry.

    **Everything still owed, in one sentence.** It was an if/else chain that named the first thing missing,
    so a turn that lacked both its demo and its seed was told of one, wrote it, and was told of the other
    on the next run — which, with the lines counted only for the turn that wrote them, lost the first again.
    manda's S114 spent its three attempts that way (issue 170). A demo sent back leads, because a person or
    the hand said why, and what else is owed follows it.
    """
    owes = []
    if missing:
        owes.append(f"the chart says {slice_id} sets {', '.join(promised)}, and its log holds no `mark-set` "
                    f"for {', '.join(missing)}. A stage that wrote no line made no progress, so nothing here is "
                    f"evidence the slice was built. `python3 scripts/agents/deck_line.py mark-set --slice "
                    f"{slice_id} --mark <mark>` writes the line once the contract exists")
    if not found.verdict:
        lead = (f"the `demo` line for {slice_id} was written before a commit that changed its code, so it is "
                f"not evidence of this head" if "demo" in found.stale else
                f"no `demo` line for {slice_id} was written at this head, so nothing says a person watched it "
                f"work. `/sail` exiting 0 is the agent's account of itself, which is the one thing this loop "
                f"does not read")
        owes.append(f"{lead}. `python3 scripts/agents/deck_line.py demo --slice {slice_id} --verdict <verdict>` "
                    f"writes the line once the demo has been walked on this head")
    if dark:
        lead = (f"{slice_id} has a try-it.json, and its `seeded` line was written before a commit that changed "
                f"its code or its story, so it is not evidence of this head" if "seeded" in found.stale else
                f"{slice_id} has a try-it.json and no `seeded` line for it was written at this head")
        owes.append(f"{lead}, so nothing says its story seeded green against the app this berth runs — a story "
                    f"the service refused is what a person would have seen first. Fix the refused step at the "
                    f"Demo rung; `python3 scripts/agents/try_it.py seed --slice {slice_id} --api <the berth's "
                    f"service>` writes the line on a green run")
    if found.verdict and found.verdict != ACCEPTED:
        sent = f"the demo came back {found.verdict!r}. The notes are in the slice; a person decides what happens next"
        return sent if not owes else f"{sent}. It also owes: " + "; and ".join(owes)
    if len(owes) == 1:
        return owes[0]
    return (f"{slice_id} owes {len(owes)} things at this head, and a run that writes one of them keeps the "
            f"others it has: " + "; ".join(f"({n}) {one}" for n, one in enumerate(owes, 1))
            + ". Each line counts while the code it was written against is the branch's, whichever run wrote "
              "it, so write the ones still owed after the last commit")


#: How many times one turn asks for a slice's merge whatever the refusals were; `ceiling` holds the runs.
MERGE_ASKS = 12


def refusal_cause(why: str) -> str:
    """What a merge was refused for, as far as telling one refusal from the next needs: a conflict, the
    capability's gates, or the gate's target that failed."""
    if "conflicts with" in why:
        return "conflict"
    if "gates have not cleared" in why:
        return "capability gates"
    target = re.search(r"\*\*\* \[([^\]]+)\]", why)
    return f"gate {target.group(1)}" if target else why[:80]


def resolve_in_berth(slice_id: str, feature: str, fairway: str, why: str) -> str:
    """Send the slice back into its berth to act on `why` before its merge is asked for again; why it stopped, or "".

    What a refusal the berth can fix asks of it — a conflict, a failed gate, its capability's gates — is work on
    code, so `/sail` is dispatched in this fairway's own berth, where the context is.
    """
    # Back into its berth to resolve, which is work on code and no longer a wait on the queue.
    FLIGHT.setdefault(slice_id, {})["merging"] = False
    try:
        finished, fault, fresh = dispatch(slice_id, feature, fairway, why,
                                          **({"free": SEED_BEHIND} if SEED_BEHIND_SAID in why else {}))
    except Spent as spent_all:
        return str(spent_all)
    except NeverRan as refused:
        return str(refused)
    FLIGHT.setdefault(slice_id, {})["merging"] = True
    refused_run = FLIGHT.get(slice_id, {}).pop("refusal", None)
    if refused_run is not None:
        # The harness said no to the run that would have resolved the merge — a usage limit — which is
        # a pause with its time on it, as it is at a slice's first run. Read as a run that failed, it
        # parked lean-coffee-club's access stream on `/sail exited 1` for ten hours, for a person,
        # while the two streams beside it paused and started again by themselves.
        record(slice_id, cause=refused_run.cause, until=refused_run.until)
        return (f"the harness would not run {slice_id} ({refused_run.said}). Paused until "
                f"{local_clock(refused_run.until)}, no attempt spent")
    if not finished:
        return fault or f"{slice_id}'s run in its berth did not finish"
    if FLIGHT.get(slice_id, {}).pop("message_commits", False):
        # What was held for the merge was delivered ahead of the resolve, and a message's turn committed:
        # the slice's own gate is read again, on this run's lines, before the merge is asked for.
        promised = sets_of(slice_id)
        missing, found = owed(fresh, slice_id, promised, entries(feature, fairway))
        dark = unseeded(found, slice_id, feature)
        if not closed_gate(missing, found, dark):
            record(slice_id, cause="gate")
            return ("a message's turn committed to the slice while it was resolving its merge, and "
                    "its gate was not closed again on that head — "
                    + gate_missed(slice_id, promised, missing, found, dark))
    return ""


#: How much of a session's closing words a park carries: the end of them, where a question or a refusal is.
LAST_SAID = 1200


def last_said(slice_id: str) -> str:
    """What the slice's session said as its last turn ended, as a sentence to end a park's reason with.

    A run that could not do what a refusal asked says so, and asks, in the only place it can: its own
    closing message. Nothing read that, so the park that followed carried the gate's output and a person
    saw a lint error where the session had written what it needed. Nothing where the session is not driven
    over the protocol, or said nothing.
    """
    words = str(getattr(FLIGHT.get(slice_id, {}).get("driver"), "text", "") or "").strip()
    if not words:
        return ""
    if len(words) > LAST_SAID:
        words = words[-LAST_SAID:]
        words = "… " + (words.split("\n\n", 1)[1] if "\n\n" in words else words)
    return f". Its session ended saying: {words}"


def merged(slice_id: str, feature: str, fairway: str, bound: int) -> tuple[bool, str]:
    """Ask for the merge until it lands or until asking again cannot change the answer.

    A refusal says whether a berth could fix it. A conflict and a failed gate are work on code, so `/sail`
    is dispatched again — in this fairway's own berth, where the context is — and the merge asked for
    afresh, because trunk may have moved again in the meantime. A refusal nothing here can act on stops at
    once rather than driving a slice four more times to be told the same thing.
    """
    cause, same, unmoved = "", 0, False
    gates_owed = capabilities.ungated(slice_id) if capabilities is not None else ""
    if gates_owed:
        # The harbourmaster's own predicate, asked before the merge rather than learned from its refusal: the
        # last slice of a capability whose record has no `Cleared:` is refused every time, so its gates are
        # dispatched first and the merge asked for once it could be granted. manda's captains asked, were
        # refused and only then dispatched the gates, 23 times. Counted as the first answer to that cause.
        hold_talk(fairway, slice_id, "held: this slice is at its merge")
        fault = resolve_in_berth(slice_id, feature, fairway, f"its merge would be refused: {gates_owed}")
        if fault:
            return False, fault
        cause, same = refusal_cause(gates_owed), 1
    for asked in range(MERGE_ASKS):
        hold_talk(fairway, slice_id, "held: this slice is at its merge")
        landed, why, resolvable = ask_to_merge(slice_id, feature, fairway, asked)
        if landed:
            return True, ""
        if not resolvable:
            # Nothing in a berth answers it — a red trunk, a silent harbour, a branch that is not there — so
            # no second look is spent on it either.
            FLIGHT.setdefault(slice_id, {})["unanswerable"] = True
            return False, why
        # Counted per cause, not per ask: a slice refused for its capability gates, then for a conflict, then
        # for a check, has answered each and is not going round. manda's S91 was refused three times for its
        # gates, once for `check-decisions`, and parked for a person on its first sight of that.
        same = same + 1 if refusal_cause(why) == cause else 1
        cause = refusal_cause(why)
        if same > bound:
            return False, (f"{why}. That is {same} attempt(s) at the same refusal, which is what `attempts` "
                           f"allows{last_said(slice_id)}")
        if same > 1 and unmoved:
            # Refused again for the same thing, and the run sent to answer the first refusal left the branch
            # where it was: a third asking is the same merge of the same commit. QST2 went round three times
            # in ten minutes that way while its session said, each time and to nobody, what it needed.
            record(slice_id, cause="gate", plain=UNMOVED_PLAIN)
            return False, (f"{why}. The run sent to resolve it changed nothing on the branch, so asking again "
                           f"would be refused the same way{last_said(slice_id)}")
        before = head(BRANCH.format(slice=slice_id))
        fault = resolve_in_berth(slice_id, feature, fairway, why)
        if fault:
            return False, fault
        unmoved = bool(before) and head(BRANCH.format(slice=slice_id)) == before
    return False, f"{slice_id} asked for its merge {MERGE_ASKS} times and each was refused for something new"


def working(fairway: str, slice_id: str) -> Path:
    """Where this machine records which captain process is working one of the fairway's slices right now.

    One file per slice, because one per fairway held one pid for one slice and a fairway now has several in
    flight: a second captain reading it would have resumed every slice but the one it named.
    """
    return fleet.RUNNING / f"captain-{fairway}--{slice_id}.working"


def worked_here(fairway: str, slice_id: str) -> int | None:
    """Another live captain process on this machine that is on this slice, or None.

    The claim names a machine, not a process, so a captain a person runs by hand beside one the fleet lit
    takes the same claim and reads the same log. Before every claimed slice was resumed that cost nothing:
    the second skipped what the first had claimed. Now it would resume a slice that is being worked, so a
    claimed slice is carried on only when the process recorded as working it has gone — which is every
    case a resume is for, since a stop, a kill and a reboot all leave a dead pid behind or none at all.
    """
    for path in (working(fairway, slice_id), fleet.RUNNING / f"captain-{fairway}.working"):
        # The second is the one file per fairway a captain from before kept, for its one slice: honoured
        # while such a captain is still alive here, so an upgrade mid-run does not resume what it is on.
        got = talk.read_bytes(path, 64)
        try:
            pid = int(got[0].decode("ascii").strip()) if got else 0
        except (ValueError, UnicodeDecodeError):
            continue
        if pid <= 0:
            continue
        if pid != os.getpid() and fleet.alive(pid):
            return pid
    return None


def moored(slice_id: str) -> tuple[Path | None, str]:
    """The slice's berth, or the project's checkout where it may stand in for one. (where, why not).

    **A fairway held to one slice at a time — `abreast: 1` — is worked in the checkout**, exactly as every
    slice was before a fairway ran several: one session, so nothing to collide with, and the ladder makes
    the slice its worktree as *Running ready slices concurrently* says. Otherwise every slice gets a berth,
    the first as much as the rest, because the first is the one the others are about to join. The
    checkout also stands in while nothing else is in flight where no berth can be made — a harbour with no
    commit yet. With a sibling running, the checkout is the one place two sessions would collide, so a
    slice with no berth of its own does not start.
    """
    if abreast.width(harbour()) == 1:
        return ROOT, ""
    base = clearance.trunk() or "HEAD"
    found, why = moorings.berth(ROOT, slice_id, BRANCH.format(slice=slice_id), base)
    if found is not None:
        if why:
            print(f"captain: {slice_id}: {why}", flush=True)
        return found, ""
    if len(FLIGHT) <= 1:
        return ROOT, ""
    return None, f"it has no berth of its own and a sibling is in flight, so it did not start: {why}"


def ledgered(feature: str, slice_id: str, berth: Path) -> str:
    """Write the slice's dispatch-ledger line into its berth and commit it there; say what failed, or nothing.

    `check-dispatch` refuses every commit naming a slice no ledger line accounts for, and the line was the
    session's to write with `make dispatch` — which then refused, because the `claimed` line this captain had
    just written makes clearance read the slice as running, not startable. hr-test-2's L03 and L06 were built
    and could never pass the gate. The captain is the one that dispatched the slice, so it writes the line,
    on the slice's own branch, where it rides to trunk with the work as every slice's line does.
    """
    path = berth / ".slipwai/dispatch" / feature / f"{slice_id}.jsonl"
    held = path.read_text(encoding="utf-8") if path.is_file() else ""
    if f'"slice": "{slice_id}"' in held:
        return ""
    row = {"v": 1, "t": logs.now(), "feature": feature, "slice": slice_id, "band": "", "slot": 0,
           "outcome": "dispatched", "why": "dispatched by the captain into its berth", "delegate": "captain",
           "harness": harness.current_key(), "machine": logs.machine(), "worktree": Path(os.path.relpath(berth.resolve(), ROOT.resolve())).as_posix()}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(row, sort_keys=True) + "\n")
    # Forced, because a project may ignore `.slipwai/` whole, and this one file is meant to be committed.
    for argv in (["add", "--force", "--", str(path)],
                 ["commit", "--quiet", "--no-verify", "-m", "Dispatch ledger: the captain's line for this slice",
                  "--", str(path)]):
        done = subprocess.run(["git", *argv], cwd=berth, capture_output=True, text=True)
        if done.returncode != 0:
            said = (done.stderr or done.stdout).strip().splitlines()
            return (f"its dispatch-ledger line is written at {path} and not committed "
                    f"({said[-1] if said else 'git failed'}); the session's commits must carry it")
    return ""


def left_berth(berth: Path) -> str:
    """Leave a merged slice's berth, and clear away the delegates' worktrees that are done with; what was kept.

    The delegates' were cleared only at cast-off, so a run of days held every one its sessions had made:
    one project's 91, 56 GB, between two restarts. A merge is when a slice's delegates are over."""
    kept = moorings.leave(ROOT, berth)
    try:
        moorings.delegates(ROOT, say=False)
    except (OSError, subprocess.SubprocessError) as fault:
        print(f"captain: the delegates' worktrees were not cleared ({fault})", flush=True)
    return kept


def gate_stands(slice_id: str, feature: str, fairway: str) -> bool:
    """Whether a slice taken up again was at its merge and has nothing left to do before it but ask.

    A slice whose merge was refused for something no berth can fix — a red trunk, a push the forge would not
    take — parks, and is taken up again when that lifts. It was then run again from the top, on a branch with
    every mark set and its demo and seed standing: a whole session to be told nothing was owed, and one of
    the runs it may have. One project's QST30 spent its fifth that way after trunk turned green,
    and waited a day and a half for a person on a merge that needed nobody.

    So it goes straight back to its merge where it asked for one before, nobody has said anything it has yet
    to hear, no question of its own is open, and its lines are still evidence of its head (`owed`). A refusal
    its berth can fix is still answered in its berth, by `merged`.
    """
    if slice_id in TOLD:
        return False
    found = entries(feature, fairway)
    if not any(e.kind == "request" and e.fields.get("what") == "merge"
               and str(e.fields.get("slice", "")) == slice_id for e in found):
        return False
    if open_questions(found, slice_id):
        return False
    missing, standing = owed([], slice_id, sets_of(slice_id), found)
    return closed_gate(missing, standing, unseeded(standing, slice_id, feature))


def gate_and_merge(slice_id: str, feature: str, fairway: str, berth: Path, bound: int) -> tuple[bool, str]:
    """A claimed slice from where it stands to trunk: through its gate, then its merge. (landed, why not)."""
    if gate_stands(slice_id, feature, fairway):
        print(f"captain: {slice_id} was at its merge and its gate stands at its head; asking again, "
              f"no run spent", flush=True)
    else:
        ok, why = through_its_gate(slice_id, feature, fairway, bound)
        if not ok:
            return False, why
    if landed_already(slice_id, feature, fairway):
        landed_talk(fairway, slice_id)
        kept = left_berth(berth)
        if kept:
            print(f"captain: {slice_id} merged; {kept}", flush=True)
        return True, ""
    # Through its gate is already on its way to the merge queue, and holds the fairway's next slice back
    # from here rather than from the request line: the inbox and the hook in between take a moment, and a
    # sibling started in it would meet the trunk this slice is about to move.
    FLIGHT.setdefault(slice_id, {})["merging"] = True
    held, waiting = boundary(feature, fairway)
    if held:
        FLIGHT.setdefault(slice_id, {})["unanswerable"] = True
        if waiting:
            FLIGHT.setdefault(slice_id, {})["waiting"] = waiting
        return False, held
    fire("before-merge", slice=slice_id, fairway=fairway)
    landed, why = merged(slice_id, feature, fairway, bound)
    if landed:
        # The driver closes and what was held is answered before the berth is left: nothing may be
        # running in a worktree that is being taken away.
        landed_talk(fairway, slice_id)
        kept = left_berth(berth)
        if kept:
            print(f"captain: {slice_id} merged; {kept}", flush=True)
    return landed, why


def work(slice_id: str, feature: str, fairway: str) -> tuple[bool, str]:
    """One slice, start to finish. (did it finish, why it did not). Run in a thread of its own."""
    # Recorded before the `claimed` line, so a captain that reads the line also finds whose it is.
    # Written aside and renamed into place: whatever stood at the path — a pipe a session planted among them —
    # is replaced, never opened, so the write cannot wait on it.
    mark = working(fairway, slice_id)
    mark.parent.mkdir(parents=True, exist_ok=True)
    aside = mark.with_name(f".{mark.name}.{os.getpid()}.part")
    aside.write_text(f"{os.getpid()}\n", encoding="utf-8")
    os.replace(aside, mark)
    try:
        berth, why = moored(slice_id)
        if berth is None:
            return False, why
        FLIGHT.setdefault(slice_id, {})["berth"] = berth
        if landed_already(slice_id, feature, fairway):
            return True, ""
        write(feature, fairway, logs.entry("claimed", fairway=fairway, slice=slice_id))
        if berth.resolve() != ROOT.resolve():
            unledgered = ledgered(feature, slice_id, berth)
            if unledgered:
                print(f"captain: {slice_id}: {unledgered}", flush=True)
        bound = attempts()
        done, why = gate_and_merge(slice_id, feature, fairway, berth, bound)
        brief = "" if done else second_look(slice_id, feature, fairway, why)
        if brief:
            print(f"captain: {slice_id} stopped — {why[:200]}; it gets a second look before a person is asked",
                  flush=True)
            flying = FLIGHT.setdefault(slice_id, {})
            first, carried, at_merge = why, flying.pop("park", None), bool(flying.pop("merging", False))
            before = head(BRANCH.format(slice=slice_id))
            _, _, wrote = dispatch(slice_id, feature, fairway, brief, free=SECOND_LOOK)
            # What the look changed: the branch, or — for a slice that had not reached its merge — the
            # evidence its gate reads. A merge is of a commit, so a look that left the branch where it was
            # is asked for nothing again: the same merge would be refused the same way.
            moved = head(BRANCH.format(slice=slice_id)) != before or (not at_merge and any(
                e.kind in ("seeded", "demo", "mark-set") and str(e.fields.get("slice", "")) == slice_id
                for e in wrote))
            if moved:
                done, why = gate_and_merge(slice_id, feature, fairway, berth, bound)
            spent = (FLIGHT.get(slice_id, {}).get("park") or {}).get("plain") == SPENT_PLAIN
            if not done and (not moved or spent):
                # The stop stands as it was first said: that is what a person can act on, and *it has had
                # its runs* after a look would hide it.
                why = first
                flying = FLIGHT.setdefault(slice_id, {})
                flying.pop("park", None)
                if carried:
                    flying["park"] = carried
                if at_merge:
                    flying["merging"] = True
        return done, why
    finally:
        # The slice is done with, one way or another: its driver closes, keeping its session for a resume.
        close_driver(slice_id)
        if worked_here(fairway, slice_id) is None:
            working(fairway, slice_id).unlink(missing_ok=True)


def ask_to_merge(slice_id: str, feature: str, fairway: str,
                 asked: int) -> tuple[bool, str, bool]:
    """Ask the harbourmaster to merge, and wait for its answer. (it landed, why not, worth another turn).

    A captain holds no credential, so it asks; the harbourmaster rebases, gates and advances trunk, and its
    `granted` carries the commit. `merged` is written here, in this fairway's own log, because one writer
    per file is the rule that makes every other reader safe — and because the fairway's own log is where a
    reader looks for what this fairway did.
    """
    request = f"merge-{slice_id}-{asked}" if asked else f"merge-{slice_id}"
    # Waiting on a merge answer is what holds the fairway's next slice back: the harbourmaster gates one
    # merge at a time, and a slice started now would only meet the trunk this one is about to move.
    FLIGHT.setdefault(slice_id, {})["merging"] = True
    # Asked before under this id — an earlier run of this slice — so only an answer from now on is this
    # asking's. A first asking takes any answer, as it always has.
    again = any(e.kind == "request" and str(e.fields.get("id", "")) == request
                for e in entries(feature, fairway))
    # Stamped here, not at the write: an entry has no time until its line is made, so `asking.t` below was
    # always empty and every answer ever given under this id was newer than it. manda's S91 asked as
    # `merge-S91-1` at 16:18, was handed 13:07's refusal in the same second, and parked as spent two minutes
    # before the harbourmaster granted the merge it had just asked for.
    asking = dataclasses.replace(logs.entry(
        "request", fairway=fairway, id=request, what="merge", slice=slice_id,
        detail=f"merge slice/{slice_id} into trunk after the full gate"), t=logs.now())
    write(feature, fairway, asking)
    try:
        found = await_answer(request, wait_bound(), asking.t if again else "")
    finally:
        BOUNDARY.put(slice_id)
    if found is None:
        return False, (f"the harbourmaster did not answer {request}, and the harbour log has been silent for "
                       f"the wait bound. Nothing merges without it, and a wait with no end is "
                       f"indistinguishable from a run that stopped"), False
    if found.kind == "refused":
        why = str(found.fields.get("why", "no reason given"))
        # What the harbourmaster says the refusal waits on rides to the park: a merge refused only because
        # trunk was red is cleared by the harbourmaster when trunk turns, and a park with no word for that
        # was listed as waiting on a person who had nothing to do (lean-coffee-club's MT2 and MT5).
        if found.fields.get("waiting"):
            FLIGHT.setdefault(slice_id, {})["waiting"] = str(found.fields["waiting"])
        return False, f"the merge was refused: {why}", bool(found.fields.get("resolve"))
    commit = str(found.fields.get("commit", ""))
    if not commit:
        return False, (f"the merge of {slice_id} was granted and the answer names no commit, so nothing here "
                       f"can say what trunk is at"), False
    write(feature, fairway, logs.entry("merged", fairway=fairway, slice=slice_id, commit=commit))
    return True, "", False


def fetch() -> None:
    """Trunk, every log and every in-flight branch. Never fatal: a harbour on one machine has no remote."""
    subprocess.run(["git", "fetch", "--quiet", "origin"], cwd=ROOT, capture_output=True, text=True)
    travel.fetch(ROOT)


def lease() -> float:
    """Seconds this fairway's holder may go unheard from before this captain may take it over.

    Derived from `stage_bound` and never chosen, which is the berth rule: a captain that writes nothing for
    `stage_bound` ends that stage itself and says so, so a lease above it cannot take a stream from a
    captain that is working — the guarantee falls out rather than being asserted — and it moves with the
    telegraph for free, because `stage_scale` multiplies every stage budget.
    """
    return travel.lease(stage_bound())


def heard(feature: str, fairway: str) -> str:
    """When this fairway's holder was last heard from: the later of its pushed log and the one here.

    The pushed log is the honest evidence across machines — what one machine can know about another is
    exactly what the other has pushed — and it is the only evidence where the holder is somewhere else.
    But a harbour with no forge pushes nothing, and there two captains under two names share one file: the
    local log is then the only evidence there is, and a lease judged without it would take a stream off a
    captain writing into the very file this one is reading.

    So the later of the two, always. More evidence of life can only make a lease *less* likely to fire,
    which is the safe direction: the one thing a lease may never do is take a stream from somebody working.
    """
    found = entries(feature, fairway)
    return max(travel.last_heard(ROOT, travel.deck_ref(fairway)), found[-1].t if found else "")


def withdraw_uncharted(feature: str, fairway: str, found: list[logs.Entry]) -> list[str]:
    """Let go of every claim of this stream whose slice no chart names any more, with a `withdrawn` line each.

    A claim is otherwise let go only by merging, so a feature charted again under new ids left its old
    claims to be resumed for ever: on manda, 004 was rewound and charted as S135-S152, and the captains
    carried S118, S120, S121 and S127 on into worktrees that held no definition of them, each parking for a
    person the moment it started. A slice no chart names has nothing to build. Its park goes with the claim
    (`logs.open_parks`); a later claim of the same id takes it up again. Nothing is withdrawn where no chart
    can be read, and a careen, which no chart lists, is never withdrawn.
    """
    named: set[str] = set()
    for name in clearance.features():
        try:
            loaded, charted = clearance.chart(name)
        except Exception:  # noqa: BLE001 — a chart that will not read names nothing, so withdraw nothing
            return []
        if not charted:
            continue
        slices = loaded.get("slices") if isinstance(loaded, dict) else None
        named |= {str(one) for one in slices} if isinstance(slices, dict) else set()
    if not named:
        return []
    gone = [one for one in logs.unmerged(found) if one not in named and not careen.fairway_of(one)]
    for one in gone:
        write(feature, fairway, logs.entry("withdrawn", fairway=fairway, slice=one,
                                           why=f"no chart names {one} any more; it has nothing to build"))
    return gone


def resuming(found: list[logs.Entry]) -> list[str]:
    """The slices this stream was in the middle of: claimed, and not merged — every one of them.

    Whatever stopped them — a lapsed lease, a park since cleared, a `stopped` line, or a machine that went
    down mid-stage and wrote nothing at all. The last is why this asks only the claim: a captain relit on
    the same machine takes its own claim back, so nothing says *taken over*, and with no park either the
    slice used to be stepped past as claimed — *nothing to start* for ever, with four rungs of work on it.
    A slice is let go only by merging; nothing else in a fairway's log hands one back. **Every one**, since a
    fairway runs several at once: the reader this replaced took the last claimed, and a fairway stopped with
    three in flight came back to one of them.
    """
    return logs.unmerged(found)


def cleared_back(feature: str, fairway: str, found: list[logs.Entry], beside: list[str]) -> list[str]:
    """The slices this stream holds whose own park a person has cleared since, to carry on mid-turn.

    `resuming` is read once, where a turn starts, and the refill reads `next_slices`, which steps past
    anything claimed. So a slice parked during a turn stayed claimed and unstarted until every sibling had
    ended: hr-test-2 had nine parks cleared, every unclaimed slice steering by marks three of them set, and
    two slots of three working for an hour. Only a slice whose newest claim-or-park line is its park —
    nothing has claimed it since — and whose park is no longer open; one in flight here or worked by
    another captain is left where it is.

    A `stopped` line after the park is the same slice, not a later claim: the fleet was stopped while it
    was parked, and the captain that ended wrote it. game-club-manager's SI-01 was parked on the merge gate,
    the fleet was stopped to repair it and cast off again, and the cleared park was stepped past for the
    rest of the turn with a finished slice one merge request from trunk.
    """
    _, held = state(found, fairway)
    last: dict[str, str] = {}
    mine = resuming(found)
    for e in found:
        # A park may name its slice only at the head of its why, as the captain's own parks of one do: read
        # as `about` reads it, or such a slice, once cleared, was never carried on until the turn ended.
        named = str(e.fields.get("slice") or "") or next((one for one in mine if e.kind == "parked"
                                                          and about(e, one)), "")
        if e.kind in ("claimed", "parked", "stopped") and named:
            last[named] = e.kind
    back = [one for one in mine if last.get(one) in ("parked", "stopped") and one not in held
            and one not in beside and worked_here(fairway, one) is None]
    return furthest_first(feature, back, found) if back else []


#: How far along a slice is, by what its own log says it reached. A merge asked for is past every gate; a demo
#: is past the build; a finding stowed is a review that ran.
LOG_RUNGS = {"request": 8, "demo": 7, "stowed": 5}
#: The same, by what the slice's branch has under `specs/<feature>/slices/<id>/` — the ladder's artifacts,
#: which say a stage ran where the log does not: hr-test-2's L11 had its review recorded and no line said so.
FILE_RUNGS = {"review.md": 6, "tasks.md": 4, "plan.md": 3, "examples.md": 2}


def progress(feature: str, slice_id: str, found: list[logs.Entry]) -> int:
    """How far along one claimed slice is: the furthest rung its log or its branch shows, 0 for none."""
    logged = [LOG_RUNGS.get(e.kind, 0) for e in found if str(e.fields.get("slice", "")) == slice_id
              and (e.kind != "request" or e.fields.get("what") == "merge")]
    listed = subprocess.run(["git", "ls-tree", "--name-only", f"refs/heads/{BRANCH.format(slice=slice_id)}",
                             f"{slice_home(slice_id)}/"], cwd=ROOT, capture_output=True, text=True)
    filed = [FILE_RUNGS.get(Path(line).name, 0) for line in listed.stdout.splitlines()]
    return max([0, *logged, *filed])


def furthest_first(feature: str, slices: list[str], found: list[logs.Entry]) -> list[str]:
    """The slices to carry on, the one nearest its merge first, then in the order they were claimed.

    Every claimed slice is carried on, but only as many at once as the harbour gives this fairway, so the
    order is who waits. It was claim order, and hr-test-2's L11 — reviewed, one step from its merge request —
    sat idle behind three slices still planning. The furthest along frees its slot soonest and moves trunk
    for everything behind it.
    """
    rank = {one: progress(feature, one, found) for one in slices}
    return sorted(slices, key=lambda one: -rank[one])


def take_over(feature: str, fairway: str, from_machine: str) -> tuple[list[str], str]:
    """Bring a lapsed stream's work over before anything is dispatched. (the slices to resume, why not).

    Two things travel and both have to arrive. **The lines**, so that this captain knows what the stream
    was on and so that nothing it appends is written over the top of a log the ref is ahead of — a deck log
    is one chain per fairway, and taking the claim is taking the pen. **The branches**, one per slice in
    flight, because a captain holds no credential and a slice branch lives only on the machine that built
    it: a lapsed claim whose work never travelled leaves four rungs of it unreachable, and carrying on as
    though it had not would discard them in silence. That is why the lease was refused on its own.
    """
    for ref in travel.stream_refs(ROOT, fairway):  # the stream's log, and any further file of its name
        travel.land_ref(ROOT, ref)
    slices = resuming(entries(feature, fairway))
    for slice_id in slices:
        ref = travel.wip_ref(fairway, slice_id)
        if not travel.tip(ROOT, ref) and len(slices) == 1:
            ref = travel.wip_ref(fairway)  # pushed by a machine from before a branch travelled per slice
        landed, why = travel.land_wip(ROOT, ref, BRANCH.format(slice=slice_id))
        if not landed:
            return [], (f"{fairway} was taken over from {from_machine}, which was working {slice_id}, and its "
                        f"work did not come with it: {why}")
    for slice_id in slices:
        write(feature, fairway, logs.entry("taken-over", fairway=fairway, slice=slice_id,
                                           **{"from": from_machine}))
    return slices, ""


def allowed(fairway: str, flying: int, found: list[logs.Entry]) -> int:
    """How many slices this fairway may have in flight now. One while none is; more only on the
    harbourmaster's word.

    The first slice is the captain's by being lit, which is what `boilers` gave it before it meant
    sessions. A slice beyond that needs a `slots` line, and one written **since the fairway's last slice
    ended**: a merge or a park frees a session the harbourmaster re-offers by its own rules — breadth
    first, so a fairway with nothing running may be owed it — and a captain that refilled from the number
    it held before would take a slot that was never its own to take again. With no `slots` line at all the
    answer is one, which is exactly what every captain did before there was one.
    """
    if flying == 0:
        return 1
    given = abreast.granted(harbour_entries(), fairway)
    if given is None:
        return 1
    ended = max((e.t for e in found if e.kind in ("merged", "stopped", "parked")), default="")
    # Older than the last end, and counting more running than are: the number from before that slice ended.
    # One that already counts it out is the harbourmaster's word since, whichever line was written first —
    # manda's modelling stream was told `slots 2, running 1` twenty seconds before its captain wrote the
    # `merged` that freed the slot, took the line for a stale one, and left a cleared slice unstarted beside
    # a free slot until the fleet was stopped.
    running = given.fields.get("running")
    if given.t < ended and not (isinstance(running, int) and running <= flying):
        return flying
    count = given.fields.get("slots")
    return min(count if isinstance(count, int) else 1, abreast.width(harbour()))


def finished(feature: str, fairway: str, slice_id: str, done: bool, fault: str, since: int, alone: bool,
             waiting: str = "", carried: dict | None = None) -> str:
    """The line a slice's end prints, and the park it writes where it did not merge.

    The session parked itself, with the reason it met: a second park on top of it would say what the gate
    missed (no `demo`, a mark not set), which is true of every stage that stops early and hides the reason
    it stopped behind the newest line a person reads. **A parked slice holds itself alone** — the park names
    its `slice` — whether or not siblings were running: a slice parked as the only one in flight used to hold
    the whole fairway, and one project's stream sat for three hours with four slices ready behind one that
    had run out of runs. Only a `limit` still holds the fairway, because it is the account's and the next
    slice would meet it too.
    """
    if done:
        return f"captain: {slice_id} is through its gate and merged"
    own = own_parks(entries(feature, fairway)[since:], fairway, slice_id)
    if own:
        return f"captain: {fairway} parked at {slice_id} — {own[-1].fields.get('why', '')}"
    whole = alone and str((carried or {}).get("cause", "")) == "limit"
    named: dict[str, object] = {} if whole else {"slice": slice_id}
    if waiting:
        named["waiting"] = waiting
    # The record: what the run left for its park to carry — a cause, an `until`, needs, then. A wait the
    # harbourmaster answers by rule names its cause by what it waits on, so no park is left as `other`
    # that this process knew the word for.
    named.update(carried or {})
    if "cause" not in named and waiting in CAUSE_OF_WAIT:
        named["cause"] = CAUSE_OF_WAIT[waiting]
    # What a person reads first, by its cause, where the run did not leave a plainer one (#172).
    named.setdefault("plain", PARK_PLAIN.get(str(named.get("cause") or "other"), PARK_PLAIN["other"]))
    write(feature, fairway, logs.entry("parked", fairway=fairway, why=f"{slice_id}: {fault}", **named))
    if str(named.get("cause", "")) == "limit" and named.get("until"):
        return f"captain: {fairway} paused at {slice_id} until {local_clock(str(named['until']))} — {fault}"
    return f"captain: {fairway} parked at {slice_id} — {fault}"


def let_go(feature: str, fairway: str, slice_id: str, how: str, by: str, why: str) -> str:
    """The line a slice paused or stopped through its conversation ends on: `stopped`, naming who and why, so
    its session slot is given back and its claim kept — the branch and the berth are left exactly as they
    are. A pause says so and is carried on once resumed. A person's stop holds the slice until a person
    resumes it, across turns and a restart, because its line on the thread says so; anyone else's puts it
    back in the queue, though not in front of this turn's next look, or the stop would be a restart."""
    write(feature, fairway, logs.entry("stopped", fairway=fairway, slice=slice_id, by=by,
                                       **({"why": why} if why else {}), **({"paused": True} if how == "paused" else {})))
    if how == "stopped" and by != talk.PERSON:
        LET_GO.add(slice_id)
    return f"captain: {slice_id} {how} by {by}" + (f" — {why}" if why else "")


def held_by_talk(fairway: str, slices: list[str]) -> list[str]:
    """The slices paused, or stopped by a person, or stopped by anyone this turn: none is started until that
    changes."""
    return [one for one in slices if one in LET_GO or talk.halted(conversation(fairway, one))[0]]


def held_said(fairway: str, slices: list[str]) -> str:
    """The slices held through their conversations, each with who holds it and why, said for the line a turn
    with nothing to start ends on: a person's hold lifts when they resume it, a captain's when it or a person does."""
    named = []
    for one in dict.fromkeys(slices):
        how, by, why = talk.halted(conversation(fairway, one))
        if not how:
            continue
        who = "a person" if by == talk.PERSON else f"its captain ({by})" if by.startswith("captain:") else by or "its captain"
        lifts = "until they resume it" if by == talk.PERSON else "until its captain or a person resumes it"
        named.append(f"{one} is {how} by {who} {lifts}" + (f": {why}" if why else ""))
    return "; ".join(named)


def heard_closed(feature: str, fairway: str, found: list[logs.Entry]) -> None:
    """Read the conversation of every slice of this stream that no driver holds: act on a pause, a resume, a
    stop or a withdrawal, and leave a message queued for the slice's next dispatch — except one a person
    sent a slice whose park waits on a person, which is that person's answer to it. That one becomes the
    `told` the harbourmaster clears a park on, written by the one writer this log has, with the message's
    id so it is written once; the receipt is the delivery when the slice's driver opens again."""
    run = logs.run_dir(ROOT) / talk.TALK / fairway
    if not run.is_dir():
        return
    told = {str(e.fields.get("inbox", "")) for e in found if e.kind == "told"}
    heard_stream(feature, fairway, told)
    parks = logs.open_parks(found, harbour_entries(), fairway)
    landed = {str(e.fields.get("slice", "")) for e in found if e.kind == "merged"}
    for slice_id in talk.conversations(logs.run_dir(ROOT), fairway):
        if slice_id == talk.CAPTAIN or slice_id in FLIGHT:
            continue
        home = conversation(fairway, slice_id)
        steered(home, None, None, flying=False)
        if slice_id in landed:
            for message in talk.queued(home):
                talk.note(home, "failed", id=str(message["id"]), why="this slice has merged")
                talk.settle(home, str(message["id"]))
            continue
        park = uncarried(found, parks, slice_id)
        if park is None:
            continue
        for message in talk.queued(home):
            # Only what was said after the park can be the answer to it: a message sent before the question
            # was asked is delivered as what it was, an ordinary message, when the driver opens again.
            if message.get("from") != talk.PERSON or str(message["id"]) in told or str(message.get("t", "")) <= park.t:
                continue
            talk.note(home, "seen", id=str(message["id"]))
            write(feature, fairway, logs.entry("told", fairway=fairway, message=str(message.get("text", "")),
                                               by="person", inbox=str(message["id"]), slice=slice_id))
            print(f"captain: {slice_id} was told something while parked; it is the answer to the park", flush=True)


def uncarried(found: list[logs.Entry], parks: list[logs.Entry], slice_id: str) -> logs.Entry | None:
    """The park a person's word to this slice answers, or None: the slice's own park or the stream's,
    open — or cleared, and not yet carried on, since nothing has claimed the slice after it. Until the
    captain carries the answer a later one replaces it (`park_answer` takes the newest); once it has, a
    word to the slice is an ordinary message, delivered at its next run, never a second decision."""
    mine = [park for park in parks if about(park, slice_id)]
    if mine:
        return mine[-1]
    last = next((e for e in reversed(found) if e.kind == "parked" and about(e, slice_id)), None)
    if last is None:
        return None
    carried = any(e.kind == "claimed" and str(e.fields.get("slice", "")) == slice_id and e.t >= last.t for e in found)
    answered = any(e.kind == "told" and e.fields.get("by") == talk.PERSON and e.t > last.t
                   and str(e.fields.get("slice", "")) in ("", slice_id) for e in found)
    return last if answered and not carried else None


#: What the captain program says of a word to the stream it has read and has no agent to act on.
NO_AGENT = ("read by the captain program; this stream has no captain agent, so nothing acts on it beyond what a "
            "`told` does: it answers the stream's park, if it has one, and is in its log for whoever reads it")


def heard_stream(feature: str, fairway: str, told: set[str]) -> None:
    """Read what was said to the stream itself — `talk/<fairway>/_captain/` — with or without an agent. A
    person's words become the stream's `told` line, carrying the inbox id, which is what the harbourmaster
    clears a park on, as the board's line always was; a resume ("try now") is a `told` saying so, which lifts
    a pause the same way. With an agent the same words are then its `message` event (`heard_captain`);
    without one the receipt says the captain program read it."""
    home = talk.place(logs.run_dir(ROOT), fairway, talk.CAPTAIN)
    if not (home / "inbox").is_dir():
        return
    for path, refusal in talk.refused(home):
        talk.reject(home, path, refusal)
    for message in talk.unseen(home):
        ident, kind, by = str(message["id"]), str(message.get("kind")), str(message.get("from") or talk.PERSON)
        talk.note(home, "seen", id=ident)
        if kind == "withdraw":
            of = str(message.get("of") or "")
            if of not in talk.handed(talk.thread(home)) and of not in told:
                talk.note(home, "withdrawn", id=of)
                talk.settle(home, of)
        elif kind in ("say", "resume") and ident not in told:
            text = str(message.get("text") or "") or ("try the paused slices now" if kind == "resume" else "")
            # The feature the person was looking at when they said it, where the board said, so the line is
            # filed in that feature's swimlane rather than the project's.
            about = {"feature": str(message["feature"])} if message.get("feature") else {}
            write(feature, fairway, logs.entry("told", fairway=fairway, message=text, by=by, inbox=ident, **about))
            print(f"captain: {fairway} was told something by {by}", flush=True)
        if kind in ("pause", "stop"):
            talk.note(home, "failed", id=ident, why="a stream is paused or stopped one slice at a time, in its own")
        if kind != "say":
            talk.settle(home, ident)
        elif HELM is None:
            talk.note(home, "delivered", id=ident, mode=str(message.get("mode") or "wait"), by="captain program",
                      why=NO_AGENT)
            talk.settle(home, ident)


def sail_out(feature: str, fairway: str, first: list[str], fresh: bool) -> list[str]:
    """Run slices until none is in flight: `first` before anything new, then the ready set, refilled at
    every boundary while any slice is still running. What each one's end said, in the order they ended.

    A turn ends when the last slice in flight ends, so with one slice allowed a turn is one slice — the
    captain as it was. `fresh` says whether new slices may be started at all, which a fix owed to trunk
    and a fairway past the lit line both say they may not.
    """
    threads: dict[str, threading.Thread] = {}
    results: dict[str, tuple[bool, str, bool]] = {}
    said: list[str] = []
    queued = list(first)
    since = len(entries(feature, fairway))
    looked, woken, was = 0.0, True, 0
    looked_stuck = 0.0
    pending: dict = {}  # a choice put to the captain and not yet answered: the loop carries on meanwhile
    while True:
        found = entries(feature, fairway)
        heard_closed(feature, fairway, found)
        # Every pass, while there is an agent: putting an event costs the loop nothing, since it does not wait.
        if HELM is not None and time.monotonic() - looked_stuck >= POLL:
            looked_stuck = time.monotonic()
            heard_captain(fairway, feature)
            look_stuck(feature, fairway, list(threads))
        if not ON.get("drained"):
            limit = allowed(fairway, len(threads), found)
            # A new number from the harbourmaster is a boundary too: it is the room a merge elsewhere freed.
            woken, was = woken or limit != was, limit
            merging = any(bool(flying.get("merging")) for flying in list(FLIGHT.values()))
            parked, _ = state(found, fairway)
            if not merging and not parked and len(threads) < limit:
                if fresh and len(queued) < limit - len(threads) and (woken or time.monotonic() - looked >= LOOK):
                    looked, woken = time.monotonic(), False
                    # Claimed work whose park was cleared goes ahead of anything new, as it does where a
                    # turn starts: it is this stream's own, and nearer its merge.
                    back = cleared_back(feature, fairway, found, [*threads, *queued])
                    back = [one for one in back if one not in held_by_talk(fairway, back)]
                    for slice_id in back:
                        for ident in answer_questions(feature, fairway, slice_id, found):
                            print(f"captain: {ident} on {slice_id} is decided by the answer to the park", flush=True)
                    more, _ = next_slices(fairway, [*threads, *queued, *back])
                    more = [one for one in more if one not in held_by_talk(fairway, more)]
                    queued += [*back, *more]
                free = limit - len(threads)
                starting = []
                if pending.get("done"):
                    still, room = still_startable(feature, fairway, queued, list(threads))
                    starting = [one for one in pending["chosen"] if one in still][:max(0, min(room, free))]
                    said_started(pending, starting, "it may no longer start: held, parked, or no slot free")
                    pending.clear()
                elif not pending and queued:
                    if HELM is not None and 0 < free < len(queued):
                        ask_choice(feature, list(queued), free, list(threads), pending)
                    else:
                        starting = choose(feature, fairway, queued, free, list(threads))
                for slice_id in starting:
                    alone = not threads
                    FLIGHT[slice_id] = {}
                    thread = threading.Thread(target=run_one, args=(slice_id, feature, fairway, alone, results),
                                              name=f"slice-{slice_id}", daemon=True)
                    threads[slice_id] = thread
                    thread.start()
                queued = [one for one in queued if one not in threads]
                if starting:
                    # The allowance is read again at once: the first slice was the lit right, the rest are slots.
                    woken = True
                    continue
        if pending.get("done"):
            # The captain answered when nothing could start — the turn drained, the stream parked or merging, no
            # slot free: its choice is closed and dropped, and the loop can end. A pending choice is always
            # answered, by the captain or by the rule at the bound (`captain_events.Helm.later`).
            said_started(pending, [], "nothing could start when it came: the turn had drained, or the stream was "
                                      "parked or merging")
            pending.clear()
        if not threads and not pending:
            return said
        try:
            BOUNDARY.get(timeout=POLL)
            woken = True
        except queue.Empty:
            pass
        for slice_id in [one for one, thread in threads.items() if not thread.is_alive()]:
            threads.pop(slice_id).join()
            done, fault, alone = results.pop(slice_id, (False, "the slice's thread ended without a word", True))
            held = FLIGHT.pop(slice_id, None) or {}
            waiting = str(held.get("waiting") or "")
            how = ended(held, done, talk.halted(conversation(fairway, slice_id)))
            # A captain's park is `other` in the deck log's closed set of causes: no rule clears it, and a cause
            # the set has not got is a line every reader refuses, so writing it raised here and ended the turn.
            line = (let_go(feature, fairway, slice_id, *held["halted"]) if how == "held" else
                    finished(feature, fairway, slice_id, False, str(held["parking"]), since, alone and not threads,
                             carried={"cause": "other", **({"needs": held["parking_needs"]}
                                                           if held.get("parking_needs") else {})}) if how == "parked" else
                    let_go(feature, fairway, slice_id, *held["halted"]) if held.get("halted") else
                    finished(feature, fairway, slice_id, done, fault, since, alone and not threads, waiting,
                             held.get("park") or {}))
            STUCK.pop(slice_id, None)
            print(line, flush=True)
            said.append(line)
        if not threads and not pending:
            # The last one has ended, and no choice is waiting on the captain: the turn is over, as a single slice's turn always was. Nothing more
            # is started from here — the next turn reads the log afresh, and with one slice allowed that is
            # exactly the captain this was.
            ON["drained"] = "yes"


def ended(held: dict, done: bool, hold: tuple[str, str, str] = ("", "", "")) -> str:
    """How a slice's thread ended, for the line it ends on: `held` where a person paused or stopped it — which
    wins over a park its captain ordered meanwhile — `parked` where its captain parked it, otherwise `''`.
    `hold` is the thread's word as the thread ends (`talk.halted`): a person's pause that landed after the
    captain's park was checked, and before it took effect, is still theirs, and wins the same way."""
    if held.get("halted") and held["halted"][1] == talk.PERSON:
        return "held"
    if held.get("parking") and not done and hold[0] and hold[1] == talk.PERSON:
        held["halted"] = hold
        return "held"
    return "parked" if held.get("parking") and not done else ""


def run_one(slice_id: str, feature: str, fairway: str, alone: bool,
            results: dict[str, tuple[bool, str, bool]]) -> None:
    """One slice's thread: its whole path, and its answer left where the turn reads it. A stop ends it
    with nothing written — the `stopped` line is the main thread's, once every session is ended."""
    try:
        done, fault = work(slice_id, feature, fairway)
        results[slice_id] = (done, fault, alone)
    except NeverRan as refused:
        results[slice_id] = (False, str(refused), alone)
    except Halted as asked:
        FLIGHT.setdefault(slice_id, {})["halted"] = (asked.how, asked.by, asked.why)
        results[slice_id] = (False, str(asked), alone)
    except Stopped:
        results[slice_id] = (False, "stopped", alone)
    except Exception as fault:  # noqa: BLE001 - a slice's fault is its own park, never its siblings' end
        results[slice_id] = (False, f"the captain met {type(fault).__name__}: {fault}", alone)
    finally:
        BOUNDARY.put(slice_id)


def turn(fairway: str) -> str:
    """One turn: what happened, as the lines the command prints.

    **The claim comes before anything is written.** A fairway's deck log has one writer by rule, and
    nothing enforced it across machines: two captains for `ordering` were two processes appending to one
    file through two worktrees, which is a conflict in the file the design promised would never have one.
    So the claim ref is taken here, before the first line of the turn, and a captain that cannot take it
    writes nothing at all — not even its reason, which would be the damage done while explaining it.
    """
    keep_harbourmaster()
    fetch()
    ON.pop("drained", None)
    # The chart before the claim, because working out whether the holder is still alive means reading this
    # fairway's log, and reading it means knowing which feature it is under. Nothing is written by either.
    _, feature = clearance.chart()
    taken = claims.take(ROOT, fairway, logs.machine(), lease=lease(), heard=heard(feature, fairway))
    if not taken.ours:
        return f"captain: {taken.why}"
    ON.update(feature=feature, fairway=fairway)
    global HELM
    if HELM is None and "agent-failed" not in NOTED:  # once let go, the program alone until it is started again
        HELM = guarded("starting", lambda: helm(feature, fairway))
    if taken.why:
        # Taken, with something to say about it — a harbour that is not a git repository, where nothing can
        # hold a fairway and a second captain cannot be refused; or a stream taken over past its lease.
        # Said and carried on from, because a project without git has no berths and no merges either, and
        # this is not where that is refused.
        print(f"captain: {taken.why}", flush=True)
    resume: list[str] = []
    stranded = ""
    if taken.took_over:
        resume, stranded = take_over(feature, fairway,
                                     taken.holder.machine if taken.holder else "another machine")
    found = entries(feature, fairway)
    LET_GO.clear()
    heard_closed(feature, fairway, found)
    heard_captain(fairway, feature)
    withdraw_uncharted(feature, fairway, entries(feature, fairway))
    found = entries(feature, fairway)
    parked, held = state(found, fairway)
    if parked:
        lifting = paused_until(found, fairway, whole=True)
        if lifting:
            return f"captain: {fairway} is paused until {lifting} — {parked}"
        return f"captain: {fairway} is parked — {parked}"
    if stranded:
        write(feature, fairway, logs.entry("parked", fairway=fairway, why=stranded, plain=STRANDED_PLAIN))
        return f"captain: {fairway} parked — {stranded}"
    # Claimed and not merged is this stream's own work, whatever left it there: a cleared park, a stop, a
    # reboot. A slice still parked on its own is left until it is cleared, and one another captain on this
    # machine is working is left to it — except, under `/cruise`, one whose questions the skipper has now
    # decided: its park is answered by the decisions, and the harbourmaster's receipt only says so.
    for slice_id in decide_parked(feature, fairway, held):
        held.pop(slice_id, None)
    found = entries(feature, fairway)
    resume = furthest_first(feature, [one for one in (resume or resuming(found))
                                      if one not in held and worked_here(fairway, one) is None], found)
    resume = [one for one in resume if one not in held_by_talk(fairway, resume)]
    fix = fix_owed(fairway, found)
    if fix is not None:
        slice_id = str(fix.fields["slice"])
        print(f"captain: trunk is red at {str(fix.fields['commit'])[:8]} ({fix.fields['job']}) and "
              f"{fairway} merged it; fixing {slice_id} before anything new", flush=True)
        said = sail_out(feature, fairway, [slice_id], fresh=False)
    elif (red := red_trunk()) is not None:
        trunk_red(fairway, red)
        # Not a stop: the loop turns again at its interval and carries on the turn trunk is green.
        return (f"captain: {fairway} holds — trunk is red at {str(red.fields.get('commit', ''))[:8]} "
                f"({red.fields.get('job', 'a job')}), so nothing new starts until it is green; the trunk "
                f"mender is sent to fix it")
    elif resume:
        # The stream was mid-slice when it stopped, and the ready set steps past a slice that is claimed —
        # which is exactly the four rungs of work each of these exists to carry over.
        for slice_id in resume:
            for ident in answer_questions(feature, fairway, slice_id, found):
                print(f"captain: {ident} on {slice_id} is decided by the answer to the park", flush=True)
        said = sail_out(feature, fairway, resume, fresh=True)
    else:
        # The boundary a yield is taken at — slice 18.2. Here and nowhere else: a fix owed to trunk is
        # still owed, and a slice carried over from a park is claimed work this stream is holding, so
        # both are above it. What is below it is starting something *new* in a berth the run wants for
        # another stream, which is the one thing giving the berth up actually saves.
        giving_up = displaced_by(fairway)
        if giving_up:
            write(feature, fairway, logs.entry("yielded", fairway=fairway, to=giving_up))
            return f"captain: {fairway} yields its berth to {giving_up}"
        offered, why = next_slices(fairway, [])
        first = [one for one in offered if one not in held_by_talk(fairway, offered)]
        if not first:
            lifting = paused_until(found, fairway)
            if lifting:
                # Nothing new and every slice this stream holds is waiting for the harness: a pause, with
                # the time, rather than "nothing to start", which reads as a fairway with nothing to do.
                return (f"captain: {fairway} is paused until {lifting} — {len(held)} claimed slice(s) wait "
                        f"for the harness, and {why}")
            holding = held_said(fairway, [*offered, *resuming(found)])
            why = why or ("every slice that may start is held" if offered else "nothing is cleared to start")
            if clearance.KNOT in why and not held:
                # Nothing a turn can change: the split has to, and only a person may say how.
                write(feature, fairway, logs.entry("parked", fairway=fairway, why=why, plain=KNOT_PLAIN))
                return f"captain: {fairway} parked — {why}"
            why = parked_first(found, fairway, why)
            return f"captain: nothing to start in {fairway} — {why}" + (f"; {holding}" if holding else "")
        said = sail_out(feature, fairway, choose(feature, fairway, first, 1, [],
                                                 lambda: (next_slices(fairway, [])[0], 1)), fresh=True)
    # Nothing started at all is a turn with nothing to start, said in the words that end the loop: a turn
    # that printed nothing would go round again for ever, saying nothing each time.
    return "\n".join(said) or f"captain: nothing to start in {fairway} — nothing could be started this turn"


def release_after_publication(fairway: str) -> None:
    """Give the pen back only after the final local suffix is durable on the forge.

    Publication stays the harbourmaster's job. Releasing first lets a new captain take the free claim
    and read a log missing the final merged or parked line. A timeout retains the claim and names the
    publisher to restart, so the next pass can publish before another captain is handed the pen.
    """
    machine = logs.machine()
    found = claims.holder(ROOT, fairway)
    if found is None or found.machine != machine or not found.held():
        return
    if travel.forge(ROOT):
        _, feature = clearance.chart()
        path = deck(feature, fairway)
        local = path.read_text(encoding="utf-8") if path.is_file() else ""
        until = time.monotonic() + wait_bound()
        while local:
            travel.fetch(ROOT)
            published = travel.held(ROOT, travel.deck_ref(fairway)) or ""
            if travel.appends(local, published):
                break
            if time.monotonic() >= until:
                print(f"captain: {fairway}'s final deck lines have not travelled, so its claim is "
                      f"retained. Run `python3 scripts/agents/harbourmaster.py --once` on {machine}, "
                      f"then `python3 scripts/agents/captain.py {fairway} --once` to publish and release",
                      flush=True)
                return
            time.sleep(min(ANSWER_POLL, max(0.0, until - time.monotonic())))
    claims.release(ROOT, fairway, machine)


def stopped(fairway: str) -> None:
    """End every slice in flight and say so in the log, one `stopped` line each, before the claim is given
    back.

    Every session is ended here as well as by its own thread's `finally`, because a thread that is waiting
    on a merge answer or a hook has no session to end and would otherwise be what the stop waits for. Only
    slices that were in flight are named: between slices this captain has written nothing this turn and may
    not hold the claim at all, and a line written without it is the second writer the claim exists to refuse.
    """
    STOP.set()
    flying = list(FLIGHT)
    for slice_id in flying:
        process = FLIGHT.get(slice_id, {}).get("process")
        if isinstance(process, subprocess.Popen):
            end(process)
        held = FLIGHT.get(slice_id, {}).get("driver")
        if isinstance(held, drive.Drive):  # held open between turns, so no watch is there to end it
            held.end()
    for thread in [one for one in threading.enumerate() if one.name.startswith("slice-")]:
        thread.join(timeout=60)
    feature = ON.get("feature", "")
    if flying and ON.get("fairway") == fairway:
        for slice_id in flying:
            write(feature, fairway, logs.entry("stopped", fairway=fairway, slice=slice_id))
        print(f"captain: {fairway} stopped mid-way through {', '.join(flying)}; "
              f"{'it is' if len(flying) == 1 else 'they are'} carried on when the fairway is lit again", flush=True)
    else:
        print(f"captain: {fairway} stopped between slices", flush=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="captain", description="Run one fairway: claim, dispatch, watch the log, ask for the merge")
    parser.add_argument("fairway", help="the fairway this captain is for, as the chart names it")
    parser.add_argument("--once", action="store_true", help="one slice, rather than the loop")
    parser.add_argument("--interval", type=float, default=30.0, help="seconds between turns")
    parsed = parser.parse_args(argv)
    signal.signal(signal.SIGTERM, on_term)
    # The conversations' key, made before any session runs so none can plant one first; one already there
    # that this captain cannot believe is said, loudly, and not used.
    trouble = talk.ready(logs.run_dir(ROOT))
    if trouble:
        print(f"captain: WARNING — the conversation key is not trustworthy, so nothing said to a slice will be "
              f"delivered: {trouble}. Remove it and start the fleet again", flush=True)
    # A captain killed outright runs no exit handler, so its agents can outlive it: the next one ends them.
    for pid in drive.reap(logs.run_dir(ROOT) / talk.TALK / parsed.fairway):
        print(f"captain: ended agent {pid}, left running by a captain that is gone", flush=True)
    # What this prints is the harness's own words as often as its own, and a Windows pipe is the console's
    # code page: a character the page has not got — the replacement mark a refusal arrived with — would end
    # the captain in a traceback at the moment it had something to say. Said with a mark instead.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    last = ""
    try:
        while True:
            said = turn(parsed.fairway)
            last = said
            # The turn's slices are merged or parked by now, so a stop while sleeping interrupts nothing.
            FLIGHT.clear()
            print(said, flush=True)
            if parsed.once or any(mark in said for mark in STOPS):
                return 0
            time.sleep(parsed.interval)
    except Stopped:
        stopped(parsed.fairway)
        last = f"captain: {parsed.fairway} was asked to stop"
        return 0
    finally:
        helm = HELM
        if helm is not None:
            guarded("closing", lambda: (helm.drain(), helm.runner.close()))  # type: ignore[attr-defined]
        left(parsed.fairway, last)
        # The final line must travel while this captain still holds the pen. A captain killed outright
        # still leaves its claim behind, which is what 11.2's lease is for.
        release_after_publication(parsed.fairway)


def left(fairway: str, why: str) -> None:
    """Write why this captain is leaving, beside its pid file, for the board to read.

    A captain that exits is a fact a board has to show, and until this the only trace was the last line
    of a 29 MB output file. recap's person restarted the fleet at 09:00 and watched two captains leave
    within a second, each having read eleven standing parks, with nothing on the board saying so. The file
    is this process's own word on its own exit, written at the moment of it, and `fleet.start` removes it
    when the captain is lit again.
    """
    try:
        fleet.RUNNING.mkdir(parents=True, exist_ok=True)
        last = (why.strip().splitlines() or [""])[-1].removeprefix("captain: ").strip()
        said = json.dumps({"at": logs.now(), "why": last, "code": 0}) + "\n"
        (fleet.RUNNING / f"captain-{fairway}.exit").write_text(said, encoding="utf-8")
    except OSError:
        pass


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
