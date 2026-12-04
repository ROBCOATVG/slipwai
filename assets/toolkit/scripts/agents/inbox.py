#!/usr/bin/env python3
"""What a fairway owes a person at this boundary: messages unread, decisions unreviewed, waits overrun.

Three rules, and all three exist because the first attempt failed the same way three times: something was
true and nothing said so.

**Messages were documented and not read.** "Read the inbox between stages" was written in command prose, and
under load it did not happen — one of four instructions in MANDA that were documented and all failed. So a
message is answered with a `read` line carrying the `told` line's own timestamp. That is a receipt rather
than an assertion that somebody looked, and a `told` older than its bound with no receipt forces a boundary
rather than waiting for the next one to come round.

**Decisions outran review.** 125 decisions, 105 never read by a person, 8 ADRs still at Proposed. That is
not a record of judgement, it is a backlog of it, and nobody saw it accumulate because nothing counted. So
the count of unreviewed decisions is capped, and over the cap the fairway parks instead of deciding a
126th thing nobody has looked at.

**Waits had no bound.** A run waiting on a mark, a person or a lock looked exactly like a run that had
stopped, which is how seventeen iterations produced no log line and nobody noticed for a fortnight. So
every wait carries a bound and ends as a `parked` line with a reason.

    python3 scripts/agents/inbox.py ORD            # what this fairway owes at this boundary
    python3 scripts/agents/inbox.py ORD --forced   # exit 1 where a boundary is owed now
"""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path


def project_root(script: Path) -> Path:
    for candidate in script.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return script.parents[2]


ROOT = project_root(Path(__file__).resolve())
sys.path.insert(0, str(Path(__file__).resolve().parent))
import logs  # noqa: E402 — carried beside this script; it owns where the run's state lives
LOGS = logs.logs_dir(ROOT)
#: Where each machine's harbourmaster writes its own log. One per machine since 11.3, so this is a
#: directory of files rather than one file, and it is not a feature's.
HARBOUR_LOGS = LOGS / "harbour"
HARBOUR = ROOT / "harbour.json"
#: What says whether this run is cruising, and how a product question is decided there. Read the way the
#: captain reads it (`captain.cruising`): `enabled: true`, and a `decide` under which nobody is asked.
CRUISE = ROOT / ".specify/cruise.json"
DECIDES = ("recommended-first", "skipper-always")
V = 1
#: Used where `harbour.json` is absent or unreadable. The file is the answer; these keep the rules working
#: in a project that has not got one yet rather than making them conditional on it.
DEFAULT_CEILING = 10
DEFAULT_WAIT = 60


def settings() -> tuple[int, float]:
    try:
        document = json.loads(HARBOUR.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return DEFAULT_CEILING, DEFAULT_WAIT
    return (int(document.get("decision_ceiling", DEFAULT_CEILING)),
            float(document.get("wait_bound", DEFAULT_WAIT)))


def cruising() -> bool:
    """Whether this run is under `/cruise` with a `decide` that answers its own questions.

    Then nobody is at the wheel by the person's own choice, and a boundary forced to wait for them is a
    stop they asked not to have. game-club-manager's clubs fairway parked overnight on a slice's own note
    about an ignore file, sent an hour before, with `decide: recommended-first` in this file.
    """
    try:
        held = json.loads(CRUISE.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return False
    return isinstance(held, dict) and held.get("enabled") is True \
        and str(held.get("decide") or "recommended-first") in DECIDES


def lines(fairway: str) -> list[dict]:
    """This fairway's deck log and every harbour log, which is where a person's messages arrive.

    Every machine's, since the harbour log became one file per machine: a message that reached the harbour
    on one of them is still a message to this fairway, and reading only this machine's would make whether a
    person is waiting depend on which machine happened to be running when they wrote.
    """
    paths = [path for path in LOGS.glob(f"*/{fairway}.jsonl")
             if path.parent.name != HARBOUR_LOGS.name] if LOGS.is_dir() else []
    paths += sorted(HARBOUR_LOGS.glob("*.jsonl")) if HARBOUR_LOGS.is_dir() else []
    older = LOGS / "harbour.jsonl"
    if older.is_file():
        paths.append(older)
    found: list[dict] = []
    for path in sorted(paths):
        for number, text in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not text.strip():
                continue
            try:
                line = json.loads(text)
            except (ValueError, RecursionError):
                raise SystemExit(f"inbox: {path.name}:{number} is not JSON. Reading past it would report an "
                                 f"empty inbox that is not empty.") from None
            if isinstance(line, dict) and line.get("v") != V:
                raise SystemExit(f"inbox: {path.name}:{number} says v{line.get('v')} and this reader knows "
                                 f"v{V}. Run `slipwai upgrade`.")
            if isinstance(line, dict):
                found.append(line)
    return found


def minutes_since(instant: str, now: datetime | None = None) -> float:
    """How long ago, in minutes. An unparseable instant reads as *now*, which never forces a boundary on
    the strength of a timestamp nobody can read."""
    try:
        when = datetime.strptime(instant, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except (TypeError, ValueError):
        return 0.0
    return (( now or datetime.now(UTC)) - when).total_seconds() / 60


def unread(written: list[dict]) -> list[dict]:
    """Every `told` nothing has answered. The receipt is the timestamp, not the count; a later `decision`, or
    a captain claiming work again after a `told` sent while the fairway was parked, answers it too — the
    board's `Fairway.unanswered` reads it the same way, because nothing wrote the receipt and every `go` a
    person sent stayed owed for ever."""
    # A `read` the captain program wrote for words its captain acted on names the `told` by its inbox id as well,
    # and is that `told`'s alone: an instant can be shared by two lines in one second.
    receipts = {str(line.get("told")) for line in written
                if line.get("kind") in ("read", "told-met") and not line.get("inbox")}
    answered = {str(line.get("inbox")) for line in written if line.get("kind") == "read" and line.get("inbox")}
    found: list[dict] = []
    parked = False
    for index, line in enumerate(written):
        kind = line.get("kind")
        if kind == "parked":
            parked = True
        elif kind == "claimed":
            parked = False
        if kind != "told" or str(line.get("t")) in receipts or str(line.get("inbox") or "-") in answered:
            continue
        if line.get("needs"):
            found.append(line)  # open until trunk has the last need, whatever happens in the stream meanwhile
            continue
        later = written[index + 1:]
        if any(one.get("kind") == "decision" for one in later):
            continue
        if parked and any(one.get("kind") == "claimed" for one in later):
            continue
        found.append(line)
    return found


def unreviewed(written: list[dict], finished: set[str] | frozenset[str] = frozenset()) -> list[dict]:
    """Every `decision` a person has not read. The same receipt rule, for the same reason.

    A decision a person took is not one: `decided_by: human` is the captain recording a person's own answer
    to a park — `decide for me` among them, which is a person handing the choice over knowingly. Counting
    those held hr-test-2 over its ceiling on five answers its owner had typed, and nothing on the board could
    write the receipt that would have let it go on. The board's *Mark read* writes the receipt for the rest.

    Nor is a decision of a finished feature's slice: `finished` is every slice of a feature a person closed
    (`finished_slices`), so a feature somebody closed never parks a stream still at work. A decision naming no
    slice is always counted.
    """
    receipts = {str(line.get("told")) for line in written if line.get("kind") == "read" and not line.get("inbox")}
    return [line for line in written if line.get("kind") == "decision" and line.get("decided_by") != "human"
            and str(line.get("t")) not in receipts
            and not (line.get("slice") and str(line.get("slice")) in finished)]


def finished_slices() -> set[str]:
    """Every slice of a feature a person closed on the board and that is still closed, by the rule the board
    counts with (`features_closed.py`, carried beside this). Nothing where there is no close record, or where
    the record or the chart cannot be read: counting every decision is the safe answer, never fewer."""
    try:
        import features_closed  # noqa: PLC0415 — carried beside this; absent in a project not yet migrated
        records = features_closed.load(LOGS)
        if not records:
            return set()
        import clearance  # noqa: PLC0415 — it reads the charts
        mine: dict[str, set[str]] = {}
        for chart in sorted((ROOT / "specs").glob("*/chart.yaml")):
            charted, _ = clearance.chart(chart.parent.name)
            # A row's own `feature`, else the chart's, else the directory it is under: the board's reading.
            home = str(charted.get("feature") or "") or chart.parent.name
            for slice_id, entry in (charted.get("slices") or {}).items():
                named = str(entry.get("feature") or "") if isinstance(entry, dict) else ""
                mine.setdefault(named or home, set()).add(str(slice_id))
        return features_closed.finished_slices(records, mine)
    except Exception:  # noqa: BLE001 — a ceiling that cannot read the record counts everything, and parks sooner
        return set()


def overrun(written: list[dict], bound: float, now: datetime | None = None) -> list[dict]:
    """Every wait past its bound: a `told` nobody answered, which is the wait a person can end."""
    return [line for line in unread(written) if minutes_since(str(line.get("t", "")), now) > bound]


def open_parks(written: list[dict], fairway: str) -> list[dict]:
    """The original parks with no matching harbour receipt, never another fairway's receipt.

    A park of one slice is also answered by a later `claimed` of that slice by this fairway: the captain
    took it up again, so it is not waiting on anyone. Later by place, so a claim in the same second counts.
    And by a later `withdrawn`, as `logs.open_parks` has it: a slice no chart names any more waits on nobody.
    manda's S118, S120 and S127 were withdrawn and still read here as waiting on a person two days later.
    """
    receipts = {(str(line.get("fairway")), str(line.get("parked")))
                for line in written if line.get("kind") == "cleared"}
    last_claim = {str(line["slice"]): index for index, line in enumerate(written)
                  if line.get("kind") in ("claimed", "withdrawn") and line.get("slice")
                  and str(line.get("fairway", fairway)) == fairway}
    # A park an earlier slipwai wrote and a person dismissed as obsolete, as `logs.open_parks` reads it.
    dismissed = {str(line.get("told")) for line in written if line.get("kind") == "read" and not line.get("inbox")}
    return [line for index, line in enumerate(written) if line.get("kind") == "parked"
            and str(line.get("fairway")) == fairway
            and (fairway, str(line.get("t"))) not in receipts
            and not (line.get("crossed") and str(line.get("t")) in dismissed)
            and last_claim.get(str(line.get("slice") or ""), -1) < index]


def owed(fairway: str, now: datetime | None = None) -> dict:
    """What this fairway owes at this boundary, and whether one is forced before the next stage starts."""
    ceiling, bound = settings()
    quiet = cruising()
    written = lines(fairway)
    waiting, backlog = unread(written), unreviewed(written, finished_slices())
    late = overrun(written, bound, now)
    parks = [{**line, "waited": max(0.0, minutes_since(str(line.get("t", "")), now)),
              "waiting_on": "you"} for line in open_parks(written, fairway)]
    overdue_parks = [line for line in parks if line["waited"] > bound]
    return {
        "unread": waiting,
        "unreviewed": backlog,
        "overrun": late,
        "parks": parks,
        "overdue_parks": overdue_parks,
        "ceiling": ceiling,
        "over_ceiling": bool(logs.over_ceiling(len(backlog), ceiling)),
        # A boundary is forced by a message nobody answered in time, or by a backlog of judgement nobody
        # has looked at. Either way the next thing to happen is a person, not another stage.
        # A park of one slice holds that slice alone — its siblings were never waiting on it — so only a
        # park of the whole fairway forces their boundary: hr-test-2's three question parks, past the bound,
        # would otherwise have stopped every sibling at its next boundary with a reason about something else.
        #
        # **Under `/cruise`, neither a message nor the count forces anything.** The skipper takes the
        # decisions because the person said it should, so a ceiling on decisions nobody read parks the run
        # for doing what it was asked; and a `told` is a note for the board, which waits there to be read
        # without stopping the fairway. What still stops a cruising fairway is a park of the whole of it,
        # which is a thing no agent may supply — and that is a park already, not a forced boundary.
        "forced": bool(not quiet and (late or len(backlog) > ceiling)
                       or [line for line in overdue_parks if not line.get("slice")]),
        "cruising": quiet,
    }


def main(argv: list[str]) -> int:
    if not argv:
        print("inbox: give a fairway, as `inbox.py ORD`", file=sys.stderr)
        return 1
    state = owed(argv[0])
    if "--forced" in argv:
        print("inbox: a boundary is owed now" if state["forced"] else "inbox: nothing forces a boundary")
        return 1 if state["forced"] else 0
    print(f"inbox: {len(state['unread'])} unread, {len(state['unreviewed'])} decisions unreviewed "
          f"(ceiling {state['ceiling']}), {len(state['overrun'])} past their bound")
    for line in state["unread"]:
        print(f"  told {line.get('t')}: {line.get('message')}")
    for line in state["parks"]:
        overdue = " — past its bound" if line in state["overdue_parks"] else ""
        print(f"  parked {line.get('t')}: {line.get('why')} — waiting on you "
              f"{line['waited']:.0f}m{overdue}")
    if state["over_ceiling"]:
        print("  over the decision ceiling — under /cruise this is for reading, and parks nothing"
              if state["cruising"] else "  over the decision ceiling — this fairway parks until a person reads them")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
