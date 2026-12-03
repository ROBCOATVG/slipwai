"""The fleet board: every column folded from the logs, and nothing kept anywhere else.

The first attempt had a checkpoint file that was the single source of status. It died at iteration two and
said "iteration 2" while twenty slices merged. MANDA had the same shape fail the other way: `model.yaml`
said `planned` for eight slices that were built and merged, because the field was written at plan time and
never reconciled.

**So the board stores nothing.** Every column is computed from the deck logs and the harbour log each time
it is drawn. A board that can be wrong about what happened is worse than no board, because it is believed.

**A stalled berth is told from a finished one.** They look identical in a status field — neither is writing
anything — and they are the two states it matters most to tell apart. The log tells them apart for free: a
berth whose last line is a `merged` has finished, and one whose last line is anything else and whose
heartbeat is older than the bound has stalled. That is the whole reason `heartbeat` is a line.

**What it does not have, it says it does not have.** A fairway with no lines is `not started`, not `0%`. A
number nobody wrote is `—`, not `0`. Both of those are the same rule as the rest: the board reports the log,
and where the log is silent the board is silent too.
"""
# budget: 741 — a fairway the split holds to one slice while sessions are free, said in words;
# who acts on each need (#172), each park's held answer, its action line,
# needs trunk already has and an obsolete park,
# the clearance answers one read of the board
# shares, a `read` tied to its `told` by inbox id,
# and today's tokens; every column of the
# board folded from the logs, an instant read in either shape it is written, including what waits on a person: a park,
# a deck log nobody can read, a last-seen age said in the unit a person reads it in,
# a told, the decisions nobody has read, a question a headless stage posted and nobody has answered, and the
# capabilities whole and owed their gates
# yet, beside a stream that was stopped and the several slices one stream now has in flight at once, and
# which `told` an answer or a claim has already taken up, which one is a session's note for another session
# rather than for the person, and whether unread decisions hold anything up
# and which slices in flight a session is on now, and which are claimed and waiting for a slot, and the
# lines of its own slice each park opens onto
# and one row a stream where two files hold its lines, and the severity bar beside the position
from __future__ import annotations

import ast
import json
import re
import subprocess
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from . import capability_rows, spend
from .block_actions import acted
from .chart_rows import closed_slices
from .deck import recent, said
from .demos import on_board, release_blockers, report
from .fleet_record import (  # noqa: F401 - RUNNING and GROUPED are read by name through this module
    FEED,
    GROUPED,
    NOTHING,
    RUNNING,
    STALL_MINUTES,
    clock_of,
    counts,
    crossing,
    groups,
    need_rows,
    on_trunk,
    processes,
    said_again,
    stale,
)
from .logs import (
    Entry,
    Unreadable,
    answer_held,
    answers,
    cause_of,
    fairway_parks,
    fold,
    harbour_logs,
    held_slices,
    open_parks,
    over_ceiling,
    paused,
    stream_lines,
    streams,
    unanswered,
    unmerged,
)
from .need_check import trunk_commit
from .need_owner import cruising
from .need_who import who_acts
from .shell_environment import login_environment, project_python
from .talk_placed import placed
from .telegraph import bar_of
from .timeline import spans


@dataclass
class Fairway:
    """One fairway as its own log says it is."""

    name: str
    feature: str
    entries: list[Entry] = field(default_factory=list)
    receipts: list[Entry] = field(default_factory=list)
    #: The slices of features a person closed, whose decisions the ceiling leaves out (`chart_rows.closed_slices`).
    finished: frozenset[str] = frozenset()

    @property
    def claimed(self) -> list[str]:
        return [str(e.fields["slice"]) for e in self.entries if e.kind == "claimed"]

    @property
    def merged(self) -> list[str]:
        return [str(e.fields["slice"]) for e in self.entries if e.kind == "merged"]

    @property
    def marks(self) -> list[str]:
        return [str(e.fields["mark"]) for e in self.entries if e.kind == "mark-set"]

    @property
    def parked(self) -> str:
        """Why the stream is parked: a park of the whole fairway, or slices parked on their own with nothing
        else of it in flight. One slice parked while its siblings run is a stream that is working."""
        parks = self.parks
        whole = fairway_parks(parks)
        if whole:
            return str(whole[-1].fields["why"])
        return str(parks[-1].fields["why"]) if parks and not self.slices_now else ""

    @property
    def parks(self) -> list[Entry]:
        return open_parks(self.entries, self.receipts, self.name)

    @property
    def paused(self) -> str:
        """The latest `until` of the parks that make this stream parked, where every one of them lifts by
        itself — a limit, or a time still ahead — and `""` where any of them waits on a person or the stream
        is not parked at all. One slice on a person beside seven on the harness is a stream on a person."""
        if not self.parked:
            return ""
        parks = self.parks
        whole = fairway_parks(parks)
        held = whole or parks
        lifting = paused(held)
        if len(lifting) != len(held):
            return ""
        return max((str(e.fields.get("until") or "") for e in lifting), default="") or "soon"

    def needs_met(self, park: Entry) -> set[int]:
        """Which of a park's needs have been ticked: a `need-met` receipt from the harbourmaster, or a
        person's `need-done` line the harbourmaster has not carried yet."""
        found = {int(e.fields.get("need", -1)) for e in self.receipts
                 if e.kind == "need-met" and str(e.fields.get("fairway", "")) == self.name
                 and str(e.fields.get("parked", "")) == park.t}
        found |= {int(e.fields.get("need", -1)) for e in self.entries
                  if e.kind == "need-done" and str(e.fields.get("parked", "")) == park.t}
        return found

    @property
    def slice_now(self) -> str:
        """The slice being worked: the last claimed that has not merged."""
        merged = set(self.merged)
        return next((one for one in reversed(self.claimed) if one not in merged), "")

    @property
    def slices_now(self) -> list[str]:
        """Every slice in flight — claimed, not merged, and not parked on its own — in the order claimed. A
        captain runs several of a stream's slices at once now, and a board that named the last of them
        drew the rest as nothing."""
        held = held_slices(self.parks)
        return [one for one in unmerged(self.entries) if one not in held]

    def at_work(self, bound: float = STALL_MINUTES, now: datetime | None = None) -> list[str]:
        """The slices in flight that a session is actually on: a line naming the slice — its `claimed`, a
        `heartbeat` the captain writes every minute while the session runs, a mark — within the stall bound.

        A claimed slice is carried on until it merges, so a fairway held to three abreast with seven claimed
        has four that are waiting for a slot and writing nothing. hr-test-2 drew all seven as working while
        only three had a session, and the slice nearest its merge was one of the four sitting idle.
        """
        heard: dict[str, str] = {}
        for entry in self.entries:
            named = str(entry.fields.get("slice", "") or "")
            if named:
                heard[named] = entry.t
        fresh = []
        for one in self.slices_now:
            since = minutes_since(heard.get(one, ""), now)
            if since is not None and since <= bound:
                fresh.append(one)
        return fresh

    def queued(self, bound: float = STALL_MINUTES, now: datetime | None = None) -> list[str]:
        """The slices in flight no session is on now: claimed, waiting for a slot to be carried on."""
        busy = set(self.at_work(bound, now))
        return [one for one in self.slices_now if one not in busy]

    @property
    def last(self) -> str:
        return self.entries[-1].t if self.entries else ""

    @property
    def tokens(self) -> int | None:
        """Thousands of input tokens this fairway's lines record, or None where none of them record any."""
        found = [e.fields["tokens"] for e in self.entries if isinstance(e.fields.get("tokens"), int | float)]
        return int(sum(found)) if found else None

    @property
    def asked(self) -> list[Entry]:
        """Every `question` still owed an answer, by `logs.unanswered`: the rule the captain and clearance read
        too. A headless `/launch` posts the chart's context question for a person and proceeds; a board
        showing only `told` and `parked` drew that as nothing."""
        return unanswered(self.entries, [*self.entries, *self.receipts], self.name)

    @property
    def unreviewed(self) -> list[Entry]:
        """Every `decision` a person has not read: no `read` names its instant, and no person took it. The
        rule `inbox.py` holds the ceiling to, so what the board offers to mark read is what the ceiling counts."""
        receipts = {str(e.fields["told"]) for e in self.entries if e.kind == "read" and not e.fields.get("inbox")}
        return [e for e in self.entries if e.kind == "decision" and e.fields.get("decided_by") != "human"
                and e.t not in receipts and str(e.fields.get("slice") or "-") not in self.finished]

    @property
    def unanswered(self) -> list[Entry]:
        """Every `told` nothing has answered: no `read` names it, no `decision` came after it, and it was not
        a person's answer to a park the captain has since taken up by claiming work again.

        A `read` receipt was the only way off this list and nothing wrote one, so every `go` and `decide for
        me` a person ever sent stayed under *Waiting on you* — and turned the Slices step red with "make
        cruise-tell answers a park" while the fleet ran and nothing was parked.
        """
        # A `read` naming an inbox id is that `told`'s alone (`inbox.unread`), never another line's in its second.
        receipts = {str(e.fields["told"]) for e in self.entries if e.kind == "read" and not e.fields.get("inbox")}
        answered = {str(e.fields["inbox"]) for e in self.entries if e.kind == "read" and e.fields.get("inbox")}
        # A hand-back with needs is answered by trunk, not by a reading: the harbourmaster's `told-met`.
        receipts |= {str(e.fields.get("told", "")) for e in self.receipts
                     if e.kind == "told-met" and str(e.fields.get("fairway", "")) == self.name}
        found: list[Entry] = []
        parked = False
        # The same note said again is one note: the newest stands for every earlier saying of it, read or
        # not, so answering it answers them all and none comes back when it leaves.
        again = said_again(self.entries)
        for index, entry in enumerate(self.entries):
            if entry.kind == "parked":
                parked = True
            elif entry.kind == "claimed":
                parked = False
            if entry.kind != "told" or entry.t in receipts or for_someone_else(entry) or \
                    str(entry.fields.get("inbox") or "-") in answered:
                continue
            if again[index][0] != index:
                continue
            if entry.fields.get("needs"):
                # Open until the last need is met, whatever the stream does meanwhile: a slice that ships a
                # stub around a missing dependency has not landed the dependency.
                found.append(entry)
                continue
            later = self.entries[index + 1:]
            if any(e.kind == "decision" for e in later):
                continue
            if parked and any(e.kind == "claimed" for e in later):
                continue
            found.append(entry)
        return found


#: How a session addresses a note: `For the host, from L03's captain: …`, `For L02's captain, from L06's: …`.
ADDRESSED = re.compile(r"^\s*for\s+([^:,]{1,60})[:,]", re.IGNORECASE)


def for_someone_else(entry: Entry) -> bool:
    """A note one session left for another — `For the captain: …`, `For L02's captain, from L06's: …`.

    Sessions in berths abreast talk to each other through the deck log, because it is the one thing they
    share, and every such line sat under *Waiting on you* and turned the Slices step red while three
    slices ran with nothing blocked. Only a session's line is read for an address, and only one addressed
    to somebody other than the host is left out: an unaddressed note is still shown, because a note for
    the person that is missed costs more than one that is shown and dismissed.
    """
    if entry.fields.get("by") == "person":
        return False
    addressed = ADDRESSED.match(str(entry.fields.get("message", "")))
    if addressed is None:
        return False
    return not re.match(r"the\s+(host|person|human|owner)\b", addressed.group(1).strip(), re.IGNORECASE)


def instant(stamp: str) -> datetime | None:
    """An ISO instant as the logs write it — `…Z` — or as another writer did, with an offset and
    microseconds; None where it is neither. A question a stage asked carried the second shape, and the
    page showed it raw."""
    try:
        return datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except (ValueError, TypeError):
        pass
    try:
        when = datetime.fromisoformat(str(stamp))
    except (ValueError, TypeError):
        return None
    return when if when.tzinfo else when.replace(tzinfo=UTC)


def minutes_since(stamp: str, now: datetime | None = None) -> float | None:
    """Minutes since an ISO instant, or None where it is not one this can read."""
    when = instant(stamp)
    if when is None:
        return None
    return ((now or datetime.now(UTC)) - when).total_seconds() / 60.0


def state_of(fairway: Fairway, bound: float = STALL_MINUTES, now: datetime | None = None,
             waiting: int | None = 0) -> str:
    """One word for what this fairway is doing, and `stalled` is the one that has to be earned.

    `finished` and `stalled` look identical in a status field — neither is writing anything — and they are
    the two it matters most to tell apart. The last line tells them apart for nothing.
    """
    if not fairway.parked and not any(e.kind in ("claimed", "heartbeat") for e in fairway.entries):
        return "not started"  # no captain has written here: a launch's decisions are not a captain gone quiet
    if fairway.parked:
        # Paused is parked on nobody: the harness said when it would run again, and the harbourmaster
        # lifts the park at that time. The word on the board has to say that nothing here needs a person.
        return "paused" if fairway.paused else "parked"
    last = fairway.entries[-1]
    if last.kind == "stopped":
        # Asked to stop and said so. Not `stalled`, which is a captain that went quiet without a word, and
        # not `parked`, which waits on a person: lighting the fleet again carries the slice on.
        return "stopped"
    # Everything it claimed is merged and nothing is in flight: finished, whatever was written after the last
    # merge. recap's catch-up took a person's read receipts after its fifteenth merge, and its row said
    # `stalled` — a captain gone quiet — about a stream with no work left in it.
    if not fairway.slices_now and fairway.merged and set(fairway.claimed) <= set(fairway.merged):
        if waiting is None:
            return "unknown"
        return "idle" if waiting else "finished"
    since = minutes_since(fairway.last, now)
    if since is not None and since > bound:
        return "stalled"
    return "working"


def read_log(path: Path | list[Path], harbour: bool = False) -> tuple[list[Entry], str]:
    """One log's entries, or the fault that says why it could not be read.

    A log that cannot be read makes the board say so for that fairway rather than drawing it empty. An empty
    row and an unreadable one are different facts and a board that drew both the same would be guessing.
    """
    try:
        return fold(stream_lines([path] if isinstance(path, Path) else path), harbour=harbour), ""
    except (OSError, UnicodeDecodeError) as fault:
        return [], f"{type(fault).__name__}"
    except Unreadable as fault:
        return [], str(fault)


def fairways(root: Path, receipts: list[Entry] | None = None) -> tuple[list[Fairway], dict[str, str]]:
    """Every fairway with a deck log, in name order, and a line for each log that could not be read. One row
    a stream, whatever files hold its lines: a further feature's slice once wrote to a file of the stream's
    name under its own feature, and that drew as a second stream, not started, with its slices uncounted."""
    receipts = harbour_log(root) if receipts is None else receipts
    found: list[Fairway] = []
    faults: dict[str, str] = {}
    closed = closed_slices(root)
    for name, paths in streams(root).items():
        entries, fault = read_log(paths)
        if fault:
            faults[name] = fault
        found.append(Fairway(name, paths[0].parent.name, entries, receipts, closed))
    return found, faults


def harbour_log(root: Path) -> list[Entry]:
    """Every machine's harbour log, folded into one by the instant each line records.

    A board that read one machine's would show one machine's harbour and say nothing about the others,
    which is the failure mode the per-machine split exists to avoid rather than create. A log that cannot
    be read is skipped with its fault reported the way a deck log's is — one machine's broken file must not
    blank the board for all of them.
    """
    found: list[Entry] = []
    for path in harbour_logs(root):
        found.extend(read_log(path, harbour=True)[0])
    return sorted(found, key=lambda entry: entry.t)


def feed(found: list[Fairway], harbour: list[Entry], limit: int = FEED) -> list[tuple[str, str, str]]:
    """The last lines of both logs, merged by time. (when, who, what)."""
    lines = [(e.t, one.name, e.kind) for one in found for e in one.entries]
    lines += [(e.t, "harbour", e.kind) for e in harbour]
    return sorted(lines)[-limit:]


def spent(found: list[Fairway], day: datetime | None = None, root: Path | None = None) -> int | None:
    """Thousands of work tokens the harbour recorded — on `day`'s date only, where given — or None where nothing
    records any: the stages' own records (`spend.py`), and a log line carrying `tokens`, though none is written."""
    on = day.astimezone(UTC).strftime("%Y-%m-%d") if day is not None else ""
    counted = [e.fields["tokens"] for one in found for e in one.entries
               if isinstance(e.fields.get("tokens"), int | float) and e.t.startswith(on)]
    recorded = spend.spent(root, on) if root is not None else None
    if not counted and recorded is None:
        return None
    return int(sum(counted)) + (recorded or 0)


def pressure(config: dict, harbour: list[Entry]) -> dict[str, object]:
    """Where the telegraph is, and what it has lit. Read from the file, with the log's own last word on it."""
    at = str(config.get("position", "unset"))
    banked = next((e for e in reversed(harbour) if e.kind == "fires-banked"), None)
    return {
        "position": at,
        "boilers": config.get("boilers", NOTHING),
        "fanout": config.get("fanout", NOTHING),
        "browsers": config.get("browsers", NOTHING),
        "bunker_per_day": config.get("bunker_per_day", NOTHING),
        "bar": bar_of(config),
        "banked": str(banked.fields.get("why", "")) if banked else "",
    }


def ago(minutes: float) -> str:
    """`12622m ago` is a number nobody reads: minutes under an hour, hours under two days, days after that."""
    if minutes < 60:
        return f"{minutes:.0f}m ago"
    return f"{minutes / 60:.0f}h ago" if minutes < 48 * 60 else f"{minutes / 1440:.0f}d ago"


def berths(found: list[Fairway], bound: float = STALL_MINUTES,
           now: datetime | None = None, ready: dict[tuple[str, str], list[str]] | None = None,
           clearance_faults: set[str] | None = None,
           alone: dict[tuple[str, str], list[str]] | None = None) -> list[dict[str, object]]:
    """The berth table: one row per fairway, each saying what it is on and when it last said anything.

    `alone` is each fairway the slice graph keeps to one slice while a session is free, with the slices it
    holds back; its row says so in words, under `alone`, wherever it would otherwise read `working`."""
    rows: list[dict[str, object]] = []
    for one in found:
        since = minutes_since(one.last, now)
        pending = [slice_id for slice_id in (ready or {}).get((one.feature, one.name), [])
                   if slice_id not in set(one.claimed) | set(one.merged)]
        count = None if one.feature in (clearance_faults or set()) else len(pending)
        parks = one.parks
        lifting = paused(parks)
        rows.append({
            "fairway": one.name,
            "feature": one.feature,
            "slice": ", ".join(one.at_work(bound, now)) or NOTHING,
            "queued": ", ".join(one.queued(bound, now)) or NOTHING,
            "state": state_of(one, bound, now, count),
            "waiting": count if count is not None else NOTHING,
            "last": ago(since) if since is not None else NOTHING,
            "tokens": one.tokens if one.tokens is not None else NOTHING,
            "merged": len(one.merged),
            "marks": len(one.marks),
            # The parks split by who lifts them: the harbourmaster, at a time, or a person.
            "paused": len(lifting),
            "parked": len(parks) - len(lifting),
            "until": clock_of(one.paused) if one.paused and one.paused != "soon" else "",
            "alone": (f"{HELD_TO_ONE}: {', '.join((alone or {})[(one.feature, one.name)])} wait"
                      if (one.feature, one.name) in (alone or {}) and state_of(one, bound, now, count) == "working"
                      else ""),
        })
    return rows


#: How many of a park's own lines its drawer on the board shows.
DRAWER = 20


def inbox(found: list[Fairway], bound: float = STALL_MINUTES, now: datetime | None = None,
          ceiling: int | None = None, root: Path | None = None, commit: str = "") -> list[dict[str, Any]]:
    """Every open message, question and park: the things waiting on a person, which is what a board is for.

    Unread decisions are listed for reading, and say whether they hold anything up: `blocking` is `yes` only
    past the decision ceiling, where the captain parks. Below it they are a thing to read, not a wait, and
    the Slices step reads them that way."""
    calm = root is not None and cruising(root)  # under `/cruise` the ceiling parks nothing and holds no answer
    waiting: list[dict[str, Any]] = []
    for one in found:
        for e in one.unanswered:
            row: dict[str, Any] = {"fairway": one.name, "kind": "told", "what": str(e.fields.get("message", "")),
                                   "t": e.t, "slice": str(e.fields.get("slice") or ""),
                                   "feature": str(e.fields.get("feature") or "")}
            if e.fields.get("needs"):
                # A hand-back with needs is a park's shape without the park: the board draws its checklist,
                # groups it with the parks under *Waiting on you*, and offers Done only once trunk has it —
                # gone once trunk has it all, and asked to be confirmed where its slice merged unchecked.
                met = one.needs_met(e) | on_trunk(root, commit, e)
                said = stale(e, met, one.merged)
                if said == "met":
                    continue
                row.update(needs=need_rows(e, met), cause="host", grouped="yes", by="told",
                           **({"probably": "yes"} if said else {}))
            said_times = said_again(one.entries)[one.entries.index(e)][1]
            if said_times > 1:
                row["times"] = str(said_times)
            waiting.append(row)
        waiting += [{"fairway": one.name, "kind": "question",
                     "what": f"{e.fields.get('id')} ({e.fields.get('slice')}): {e.fields.get('what')}", "t": e.t,
                     "asked": str(e.fields.get("what") or ""), "id": str(e.fields.get("id") or ""),
                     "plain": str(e.fields.get("plain") or ""),
                     "slice": str(e.fields.get("slice") or "")}
                    for e in one.asked]
        if one.unreviewed:
            # One row per stream, not one per decision: twenty decisions are one thing a person sits down
            # to read, and twenty rows would bury the park that is waiting behind them.
            over = bool(over_ceiling(len(one.unreviewed), ceiling)) and not calm
            waiting.append({"fairway": one.name, "kind": "decisions", "t": one.unreviewed[0].t,
                            "what": f"{len(one.unreviewed)} decision(s) nobody has read yet"
                                    + (f", over the ceiling of {ceiling}" if over else ""),
                            "blocking": "yes" if over else "no", "ceiling": ceiling,
                            "decisions": [{"t": e.t, "id": str(e.fields.get("id", "")),
                                           "what": str(e.fields.get("what", ""))} for e in one.unreviewed]})
        lifting = paused(one.parks)
        crossed = crossing(root)
        for park in one.parks:
            row = park_row(one, park, park in lifting, bound, now, ceiling, on_trunk(root, commit, park), calm)
            if row["needs"] and all(need["met"] == "yes" for need in row["needs"]):
                continue  # trunk has every need: the harbourmaster clears it on its next pass
            waiting.append({**row, "obsolete": crossed or "an earlier slipwai"} if park.fields.get("crossed") else row)
    return sorted(waiting, key=lambda row: row["t"])


def park_row(one: Fairway, park: Entry, resting: bool, bound: float = STALL_MINUTES, now: datetime | None = None,
             ceiling: int | None = None, landed: set[int] | None = None, calm: bool = False) -> dict[str, Any]:
    """One park as the board lists it, with whether a person's answer to it is held and the newest such answer.

    *Held* is `logs.answer_held`, the rule the harbourmaster clears a park by, asked of this stream's unread
    count against the ceiling the harbour runs to, so the board says HELD exactly where the answer would wait —
    never under `/cruise` (`calm`), where the ceiling parks nothing and the harbourmaster holds no answer.
    """
    waited = minutes_since(park.t, now)
    named = str(park.fields.get("slice") or "")
    # The drawer under a park is that slice's own story. The fairway's tail with three slices
    # running was every other slice's heartbeats, which drew a parked L04 as if it were going.
    own = [e for e in one.entries if e.kind != "heartbeat" and (not named or str(e.fields.get("slice") or "") == named)]
    answered = [e for e in one.entries if answers(e, park)]
    unread = len(one.unreviewed)
    # Waiting on you: the harbourmaster only writes the receipt once a person has answered — or,
    # for a park that lifts by itself, once its time comes, which is `paused` and not a wait on you.
    return {"fairway": one.name, "feature": one.feature, "kind": "parked", "what": str(park.fields["why"]),
            "t": park.t, "waited": f"{max(0.0, waited):.0f}m" if waited is not None else NOTHING,
            "slice": named, "lines": [(e.t, said(e)) for e in own[-DRAWER:]],
            "waiting_on": "the harness" if resting else "you",
            "overdue": "yes" if waited is not None and waited > bound and not resting else "no",
            # The record, where the park carries one: see `logs.OPTIONAL`.
            "cause": cause_of(park), "until": str(park.fields.get("until") or ""),
            "then": str(park.fields.get("then") or ""), "waiting": str(park.fields.get("waiting") or ""),
            "plain": str(park.fields.get("plain") or ""),
            "needs": need_rows(park, one.needs_met(park) | (landed or set())), "paused": "yes" if resting else "no",
            "held": answer_held(park, False if calm else over_ceiling(unread, ceiling)),
            "unread": unread, "ceiling": ceiling,
            "answered": {"text": str(answered[-1].fields.get("message", "")), "t": answered[-1].t} if answered else {}}


def unreadable_rows(faults: dict[str, str]) -> list[dict[str, Any]]:
    """A deck log nobody can fold, as the thing waiting on a person that it is.

    Its captain refuses the log and exits at every relight, so nothing it was waiting on can reach the board:
    recap's library row said nothing was waiting while LB10's park sat behind the one line that could not be
    read. Only a person can repair the line — anything said to the stream lands in the same file."""
    return [{"fairway": name, "kind": "unreadable", "t": "",
             "what": f"The {name} log cannot be read, so its captain stops at every start and the board cannot "
                     f"see what it is waiting on ({fault}). Repair that line, and the "
                     f"harbourmaster relights the captain on its next pass"}
            for name, fault in sorted(faults.items()) if name != "clearance"]


def inbox_detail(row: dict) -> str:
    """The same wait clock in the terminal, page and agent inbox, with the age visible first."""
    if not row.get("waited"):
        return str(row["what"])
    if row.get("paused") == "yes":
        lifts = clock_of(str(row.get("until") or ""))
        return f"paused{' until ' + lifts if lifts else ''}, nothing for you to do: {row['what']}"
    overdue = " (past wait bound)" if row.get("overdue") == "yes" else ""
    return f"waiting on {row['waiting_on']} for {row['waited']}{overdue}: {row['what']}"


#: What the board says for a fairway the slice graph keeps to one slice while sessions are free beside it.
#: An ordinary `working` there is the board hiding the one thing that is costing the run hours.
HELD_TO_ONE = "can only run one slice at a time because the split says so"


def held_to_one(root: Path, feature: str = "") -> dict[str, list[str]]:
    """Each fairway the slice graph holds to one slice, with the ready slices it holds back; from the same
    clearance query the ready set comes from, and empty where that query has nothing to say."""
    _, result, fault = clearance_query(root, feature)
    held = result.get("held_to_one") if not fault and isinstance(result, dict) else None
    if not isinstance(held, dict):
        return {}
    return {str(f): [str(s) for s in ids] for f, ids in held.items() if isinstance(ids, list) and ids}


def free_sessions(held: dict, found: list[Fairway], bound: float, now: datetime | None) -> bool:
    """Whether a session is free in this harbour: `boilers` above every slice at work, or no `boilers` set.
    A fairway a person set to `abreast: 1` is one at a time by their choice, not the split's."""
    boilers = held.get("boilers")
    if not isinstance(boilers, int) or isinstance(boilers, bool) or boilers <= 0:
        return True
    return sum(len(one.at_work(bound, now)) for one in found) < boilers


def clearance_ready(root: Path, feature: str = "") -> tuple[str, dict[str, list[str]], str]:
    """The ready set, by fairway: the one answer the berth table needs out of the clearance query."""
    feature, result, fault = clearance_query(root, feature)
    if fault or not result:
        return feature, {}, fault
    ready = result.get("ready")
    if not isinstance(ready, dict) or any(not isinstance(ids, list) for ids in ready.values()):
        return feature, {}, "clearance returned no ready set"
    return feature, {str(f): [str(s) for s in ids] for f, ids in ready.items()}, ""


#: The answers the clearance script has given inside one read of the board, by feature. `board_read` opens
#: one around its fold, so the columns and the berths ask the project's script once between them, not twice.
ASKED: ContextVar[dict[str, tuple[str, dict, str]] | None] = ContextVar("asked", default=None)


def clearance_query(root: Path, feature: str = "") -> tuple[str, dict, str]:
    """Read the project's existing clearance rule through its offline JSON port, never duplicate it: the
    whole answer — the ready set, every slice's state, the schedule — and a fault where it could not be."""
    charts = [path for path in sorted((root / "specs").glob("*/chart.yaml"))
              if not feature or path.parent.name == feature]
    if not charts:
        return feature, {}, ""
    feature, memo = charts[0].parent.name, ASKED.get()
    if memo is not None and feature in memo:
        return memo[feature]
    found = asked_of(root, feature)
    if memo is not None:
        memo[feature] = found
    return found


def asked_of(root: Path, feature: str) -> tuple[str, dict, str]:
    """One run of the project's clearance script for one charted feature."""
    try:
        manifest = json.loads((root / "project.json").read_text(encoding="utf-8"))
        delivery = str((manifest.get("layout") or {}).get("delivery") or ".")
    except (OSError, ValueError, UnicodeDecodeError, AttributeError):
        delivery = "."
    script = root / delivery / "scripts/agents/clearance.py"
    if not script.resolve().is_relative_to(root.resolve()) or not script.is_file():
        return feature, {}, ("the project's clearance script is missing or outside the checkout. "
                             "Run `slipwai migrate` to restore it")
    try:
        parsed = ast.parse(script.read_text(encoding="utf-8"))
        supported = any(isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "QUERY_VERSION" for target in node.targets)
            and isinstance(node.value, ast.Constant) and node.value.value == 1 for node in parsed.body)
        if not supported:
            return feature, {}, ("the project's clearance script has no offline JSON query port. "
                                 "Run `slipwai migrate` to update it")
        done = subprocess.run([project_python(root), "-B", str(script.resolve()), "--json", "--feature", feature],
                              capture_output=True, text=True, timeout=15, env=login_environment(root=root))
        try:
            result = json.loads(done.stdout)
        except ValueError as fault:
            raise ValueError((done.stderr or done.stdout).strip() or str(fault)) from None
        if not isinstance(result, dict) or result.get("v") != 1:
            raise ValueError("clearance returned no v1 object")
        if done.returncode != 0 or result.get("error"):
            return feature, {}, str(result.get("error") or done.stderr or "clearance query failed")
        if result.get("feature") != feature:
            raise ValueError(f"clearance returned {result.get('feature')!r} instead of {feature!r}")
        return feature, result, ""
    except (OSError, ValueError, SyntaxError, subprocess.TimeoutExpired) as fault:
        return feature, {}, (f"clearance could not be read ({fault}). Run "
                             f"`python3 {script} --json --feature {feature}` and repair the reported fault")


def gates_owed(reported: dict) -> list[str]:
    """The capabilities that are whole and whose gates have not cleared, out of the project's own report.

    The headline said *Built* once every claimed slice had merged, and recap's eight capabilities had never been
    gated: nothing on the board said a whole capability is not a finished one. Read off the one
    `capabilities.py --json` report the read asks for (`capability_rows`); empty where the script is too old.
    """
    return capability_rows.gates_owed(reported)


def ceiling_of(held: dict) -> int | None:
    """The decision ceiling the harbour runs to, or None where it says none a reader can use."""
    try:
        return int(held["decision_ceiling"])
    except (KeyError, TypeError, ValueError):
        return None


def board(root: Path, config: dict | None = None, now: datetime | None = None) -> dict[str, object]:
    """Everything the board shows, folded from the logs. Nothing here is stored anywhere."""
    harbour = harbour_log(root)
    found, faults = fairways(root, harbour)
    held = config or {}
    bound = float(held.get("wait_bound", STALL_MINUTES) or STALL_MINUTES)
    ready: dict[tuple[str, str], list[str]] = {}
    clearance_faults: set[str] = set()
    alone: dict[tuple[str, str], list[str]] = {}
    for chart in sorted((root / "specs").glob("*/chart.yaml")):
        feature, cleared, fault = clearance_ready(root, chart.parent.name)
        ready.update({(feature, fairway): slices for fairway, slices in cleared.items()})
        if not fault and held.get("abreast") != 1 and free_sessions(held, found, bound, now):
            alone.update({(feature, fairway): slices for fairway, slices in held_to_one(root, feature).items()})
        if fault:
            clearance_faults.add(feature)
            faults["clearance"] = str(faults.get("clearance", "")) + f"{feature}: {fault}\n"
    reported = report(root)  # the project's one capabilities report, which the feature fold reads too
    demos, accepted, due_in = on_board(root, [(one.name, one.entries) for one in found], reported)
    # Each park and question with the slice it is about and any answer a person has placed: `talk_placed`.
    listed = inbox(found, bound, now, ceiling_of(held), root, trunk_commit(root, held.get("trunk")))
    # Who acts on each need — the mender, a slice's merge, whoever decides, a person — and why (`need_who`).
    waiting = acted(placed(root, who_acts(root, found, listed + unreadable_rows(faults), harbour, held.get("trunk"))))
    return {
        "berths": berths(found, bound, now, ready, clearance_faults, alone),
        # The parks folded by what they wait on, and the numbers under the headline: both from the same
        # rows the inbox lists one by one, so the two never disagree.
        "groups": groups(waiting),
        "counts": counts(found, held, bound, now),
        "processes": processes(root, found, now),
        "timeline": spans(found, now.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if now else ""),
        # The acceptance facts, for the voyage's last stage: a demo owed is a capability due and not yet
        # accepted, and accepted is the only line a capability ends on. Who accepts is `demos` (`demos.py`):
        # under `hand`, the default, nothing is ever owed a person.
        "demos": demos,
        "accepted": accepted,
        "gates_owed": gates_owed(reported),
        "release_blockers": release_blockers(reported),  # built on a stand-in: not done, whatever merged
        "capabilities": reported,
        "demo_due": sorted(due_in),
        "demo_due_in": due_in,  # each against the fairway whose log said it
        # Each stream's own lines, said rather than printed. The board answers "is anything stuck"; the
        # next question is always "what has this one been doing", and that is forty lines of one file.
        "streams": {one.name: recent(root, one.name)[0] for one in found},
        "pressure": pressure(held, harbour),
        "bunker": {"spent": spent(found, root=root), "allowed": held.get("bunker_per_day", NOTHING),
                   "today": spent(found, now or datetime.now(UTC), root),
                   **spend.day(root, (now or datetime.now(UTC)).astimezone(UTC).strftime("%Y-%m-%d"),
                               held.get("prices"))},
        "inbox": waiting,
        "feed": feed(found, harbour),
        "unreadable": faults,
    }
