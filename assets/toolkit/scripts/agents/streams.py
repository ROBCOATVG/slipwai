#!/usr/bin/env python3
"""Every stream at once, by feature: what each feature has left in each stream, and what each stream owes.

A person sailing by hand asked for the streams side by side and had to put three answers together for it:
`/claim` for who holds each fairway, `/clearance` for a column of a hundred and twenty-nine slices in chart
order, and the deck logs for what a fairway is waiting on a person for. Each was right and none was the
overview. This reads the same three things — the chart's positions (`clearance.py --json`), the claims
(`claims.py`) and each fairway's owed boundary (`inbox.py`) — and says them once a stream, so the answer to
*where does each stream stand* is one read and not a session's worth of reading.

**It changes nothing.** No claim is taken, no line is written, and the claims are read with the fetch
`claims.py` itself makes, so a fairway another machine took is shown as that machine's.

**Done slices are counted, not listed.** A stream with forty merged slices and two to go is about the two:
the merged ones are a number for each feature the stream has slices in — every feature, finished or not,
since a project's further features are rows on its first feature's chart and naming that one alone read as
if it were the only one — and every slice not done is named with the reason the chart gives.

    python3 scripts/agents/streams.py            # every stream the chart has
    python3 scripts/agents/streams.py modelling  # one stream, every slice it has not done
    python3 scripts/agents/streams.py 004        # one feature, named whole or by its number
    python3 scripts/agents/streams.py --json     # the same, for a reader that is a program

Standalone, like the scripts beside it: this ships inside a generated project, which has no slipwai to import.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

#: What each position the chart gives a slice is called here, in the order a stream's slices are said.
ORDER = ("running", "awaiting-demo", "start", "queued", "waiting")
WORDS = {"running": "running", "awaiting-demo": "awaiting its demo", "start": "may start",
         "queued": "queued", "waiting": "waiting"}
#: How long one stream's lines are allowed to be before the rest are counted: an overview, not a log.
LISTED = 6
#: Seconds the chart's read may take. It is a few seconds on a large chart; past this the machine is too
#: busy to answer, and the overview says so rather than drawing every stream as empty.
LIMIT = 90


def positions() -> dict:
    """The chart's read, as `/clearance` gets it, or `{"error": ...}`. Never raises."""
    try:
        done = subprocess.run([sys.executable, "-B", str(HERE / "clearance.py"), "--json"], capture_output=True,
                              text=True, timeout=LIMIT, check=False)
    except subprocess.TimeoutExpired:
        return {"error": f"the chart could not be read in {LIMIT} seconds: this machine is too busy to answer. "
                         "Try again, or run `python3 scripts/agents/clearance.py` to see it slowly"}
    except OSError as fault:
        return {"error": f"the chart could not be read: {fault}"}
    try:
        found = json.loads(done.stdout or "{}")
    except ValueError:
        said = (done.stderr or done.stdout).strip().splitlines()
        return {"error": f"the chart's read said: {said[-1] if said else 'nothing'}"}
    return found if isinstance(found, dict) else {"error": "the chart's read was not an object"}


def holders(fairways: list[str]) -> dict[str, str]:
    """Who holds each fairway and since when, as `/claim` says it; `""` for one nobody holds."""
    try:
        import claims
        root = claims.project_root(Path(__file__).resolve())
        return {fairway: f"{claim.machine} since {claim.since}" if claim else ""
                for fairway, claim in claims.every(root, fairways).items()}
    except Exception:  # noqa: BLE001 — who holds a stream is one column of the overview, not a reason for none
        return dict.fromkeys(fairways, "")


def owing(fairway: str) -> dict:
    """What the fairway owes a person now, and the last line it wrote: `inbox.owed`, read and not acted on."""
    try:
        import inbox
        state = inbox.owed(fairway)
        written = [line for line in inbox.lines(fairway) if str(line.get("fairway") or "") == fairway
                   and line.get("kind") not in ("heartbeat", "tokens")]
    except (Exception, SystemExit) as fault:  # noqa: BLE001 — an unreadable log is said, not a crash
        return {"error": str(fault)}
    last = max(written, key=lambda line: str(line.get("t") or ""), default={})
    return {"parks": [{"why": str(line.get("plain") or line.get("why") or ""), "slice": str(line.get("slice") or ""),
                       "minutes": round(float(line.get("waited") or 0))} for line in state["parks"]],
            "unread": len(state["unread"]), "unreviewed": len(state["unreviewed"]),
            "last": {"t": str(last.get("t") or ""), "kind": str(last.get("kind") or ""),
                     "slice": str(last.get("slice") or "")} if last else {}}


def overview(only: str = "") -> dict:
    """Every stream, or the one named: its holder, its slices by position, and what it owes."""
    read = positions()
    if read.get("error"):
        return {"error": str(read["error"])}
    states: dict[str, dict] = read.get("states") or {}
    fairways = [str(one) for one in read.get("fairways") or []]
    fairways += sorted({str(row.get("fairway") or "") for row in states.values()} - set(fairways) - {""})
    if only and only not in fairways:
        # A feature, named whole or by its number (`004`): its slices, in every stream that has some.
        named = sorted({str(row.get("feature") or "") for row in states.values()} - {""})
        matched = [name for name in named if name == only or name.split("-", 1)[0] == only]
        if len(matched) != 1:
            return {"error": f"no stream or feature called {only}: the chart has streams "
                             f"{', '.join(fairways) or 'none'} and features {', '.join(named) or 'none'}"}
        states = {slice_id: row for slice_id, row in states.items() if row.get("feature") == matched[0]}
        fairways = [fairway for fairway in fairways
                    if any(str(row.get("fairway") or "") == fairway for row in states.values())]
    elif only:
        fairways = [only]
    held = holders(fairways)
    streams = []
    for fairway in fairways:
        mine = {slice_id: row for slice_id, row in states.items() if str(row.get("fairway") or "") == fairway}
        features: dict[str, list[int]] = {}
        for row in mine.values():
            counted = features.setdefault(str(row.get("feature") or ""), [0, 0])
            counted[0] += row.get("state") == "done"
            counted[1] += 1
        open_ = [{"slice": slice_id, "state": str(row.get("state") or ""), "why": str(row.get("why") or ""),
                  "feature": str(row.get("feature") or "")}
                 for slice_id, row in mine.items() if row.get("state") != "done"]
        open_.sort(key=lambda row: ORDER.index(row["state"]) if row["state"] in ORDER else len(ORDER))
        streams.append({"fairway": fairway, "held_by": held.get(fairway, ""),
                        "features": [{"feature": name, "done": done, "total": total}
                                     for name, (done, total) in sorted(features.items())],
                        "open": open_, "owes": owing(fairway)})
    return {"chart": str(read.get("feature") or ""), "slots": read.get("slots"), "numbers": read.get("numbers") or {},
            "held": str(read.get("held") or ""), "streams": streams}


def ago(instant: str, now: datetime | None = None) -> str:
    try:
        then = datetime.strptime(instant, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except ValueError:
        return instant
    minutes = int(((now or datetime.now(UTC)) - then).total_seconds() // 60)
    if minutes < 60:
        return f"{max(minutes, 0)}m ago"
    return f"{minutes // 60}h ago" if minutes < 48 * 60 else f"{minutes // 1440}d ago"


def state_of(rows: list[dict]) -> str:
    """One word for a set of open slices, a stream's or a feature's: what the reader does about it."""
    states = {row["state"] for row in rows}
    return ("working" if states & {"running", "awaiting-demo"} else "ready to start" if "start" in states
            else "finished" if not rows else "blocked")


def said(found: dict, now: datetime | None = None) -> list[str]:
    """The overview as lines for a person: a block a feature, each stream's share of it under it, and then the
    streams themselves — who holds each, what it last did and what it waits on you for, which is a stream's
    and not a feature's."""
    if found.get("error"):
        return [f"streams: {found['error']}"]
    numbers = found.get("numbers") or {}
    by_feature: dict[str, dict[str, dict]] = {}
    for stream in found["streams"]:
        for one in stream["features"]:
            by_feature.setdefault(one["feature"], {})[stream["fairway"]] = {
                **one, "open": [row for row in stream["open"] if row["feature"] == one["feature"]]}
    lines = [f"{len(found['streams'])} stream(s) across {len(by_feature)} feature(s) · "
             f"{numbers.get('running', 0)} running · {found.get('slots', 0)} slot(s) free of "
             f"{numbers.get('boilers', '?')}" + (f" · held: {found['held']}" if found.get("held") else "")]
    width = max((len(stream["fairway"]) for stream in found["streams"]), default=0)
    for feature, shares in sorted(by_feature.items()):
        done = sum(one["done"] for one in shares.values())
        total = sum(one["total"] for one in shares.values())
        open_ = [row for one in shares.values() for row in one["open"]]
        lines.append("")
        if not open_:
            # A finished feature is one line: nothing in it is anybody's to do.
            split = ", ".join(f"{fairway} {one['total']}" for fairway, one in shares.items())
            lines.append(f"{feature} — finished · {done}/{total} merged ({split})")
            continue
        lines.append(f"{feature} — {state_of(open_)} · {done}/{total} merged · {total - done} to go")
        for fairway, one in shares.items():
            rows = sorted(one["open"], key=lambda row: ORDER.index(row["state"]) if row["state"] in ORDER
                          else len(ORDER))
            left = one["total"] - one["done"]
            lines.append(f"  {fairway:<{width}}  {one['done']}/{one['total']}" + (f" · {left} to go" if left else ""))
            for row in rows[:LISTED]:
                lines.append(f"    {WORDS.get(row['state'], row['state']):<17} {row['slice']:<6} {row['why'][:140]}")
            if len(rows) > LISTED:
                counts = {WORDS.get(state, state): sum(1 for row in rows if row["state"] == state) for state in ORDER}
                lines.append(f"    … {len(rows) - LISTED} more ({', '.join(f'{n} {w}' for w, n in counts.items() if n)});"
                             f" `python3 scripts/agents/streams.py {fairway}` lists them")
    lines += ["", "streams"]
    for stream in found["streams"]:
        owes = stream["owes"]
        state = "waiting on you" if owes.get("parks") else state_of(stream["open"])
        last = owes.get("last") or {}
        bits = [f"held by {stream['held_by'] or 'nobody'}",
                f"last line {ago(last['t'], now)} ({last['kind']}{' ' + last['slice'] if last.get('slice') else ''})"
                if last.get("t") else "",
                f"{owes['unread']} message(s) unread" if owes.get("unread") else "",
                f"{owes['unreviewed']} decision(s) nobody has read" if owes.get("unreviewed") else "",
                f"its log could not be read: {owes['error']}" if owes.get("error") else ""]
        lines.append(f"  {stream['fairway']:<{width}} — {state} · " + " · ".join(bit for bit in bits if bit))
        for park in owes.get("parks") or []:
            lines.append(f"    waiting on you {park['minutes']}m{' · ' + park['slice'] if park['slice'] else ''}: "
                         f"{park['why'][:150]}")
    return lines


def main(argv: list[str]) -> int:
    named = [word for word in argv if not word.startswith("--")]
    found = overview(named[0] if named else "")
    if named and not found.get("error"):
        # One stream: every slice not done, not the first few.
        global LISTED  # noqa: PLW0603 — a stream asked for by name is listed whole
        LISTED = 10 ** 6
    if "--json" in argv:
        print(json.dumps(found, indent=2))
    else:
        print("\n".join(said(found)))
    return 1 if found.get("error") else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
