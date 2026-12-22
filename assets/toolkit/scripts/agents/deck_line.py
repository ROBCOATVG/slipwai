#!/usr/bin/env python3
"""The deck lines a session owes for a slice and for a whole capability, written by a command and not by hand.

A captain holds a slice to three lines: a `mark-set` for every mark the chart says it sets, a `demo` with
its verdict, and — where it has a story — `seeded`. `seeded` always had a writer, `try_it.py seed --slice`.
The other two had none: a session wrote them by appending JSON to the fairway's log itself, and a harness
that judges each action read a session editing the record it is judged by as exactly that, and refused.
game-club-manager's TB1 was built, proven and accepted, and was dispatched about once a minute for two hours
because it could not write the line that says so; eighty-four notes under *Waiting on you* said the same
thing, and a person was asked to append two lines of JSON.

So the lines have a door, and the door checks what a hand could not be held to: the slice is on the chart,
the mark is one the chart says this slice sets, the verdict is one of the three a demo can have.

    python3 scripts/agents/deck_line.py mark-set --slice TB1 --mark ClubWeekSet
    python3 scripts/agents/deck_line.py demo --slice TB1 --verdict accepted --by sail-demo-hand \\
        --log specs/<feature>/slices/TB1/demo-log.md

A whole capability's two lines had no door either, and nothing wrote them: `accepted`, and `demo-due` where
a person accepts demos. Who accepts is `.specify/cruise.json`'s `demos` — the hand, by default, whose
verdict at the walk is the acceptance; or a person, whose demo is then due:

    python3 scripts/agents/deck_line.py accepted --capability place-an-order --by sail-demo-hand
    python3 scripts/agents/deck_line.py demo-due --capability place-an-order

Both are refused unless the capability is whole and its gates record says `Cleared:` (`capabilities.py`'s
`acceptable`), `accepted` under `person` and `demo-due` under `hand`. This door takes only the hand's
acceptance: a person's is written by the board when they press Accept, so no session can accept as them.

A stage's word to a person had no door either: the chart's context answer, a `decision` taken as it stands
or a `question` the evidence cannot settle, appended by hand as JSON. colleague-feed's launch wrote two
that way and then a third, a `park` — a harbour-log kind — that every reader refused, so its captain would
not start and the board could not count what was waiting. These two lines are the only ones a stage
writes, and this is where they are written:

    python3 scripts/agents/deck_line.py decision --fairway conversations --id D1 --what "..."
    python3 scripts/agents/deck_line.py question --fairway conversations --id D1 --what "..." --plain "..."

The feature is `--feature`, else `$SLIPWAI_DECK`, else the one under specs/ with a spec; a question's slice
is `chart` unless `--slice` says otherwise, so nothing waits on it. A stage never writes a park: it says
one, as the last line of its reply.

A stage over its budget stows what is left into its capability's `stowed.md` and says so in a `stowed` line,
which was also appended by hand. It is written here, against a slice the chart holds:

    python3 scripts/agents/deck_line.py stowed --slice TB1 --from implement --what "3 items; budget 40 min, spent 52"

A `read` is the receipt for a person's message to the stream, a `told`: proof it was read, not an assertion
that somebody looked. Under `/cruise` the session reading its inbox owes it, and it too was owed by hand.
It is written only for a `told` that fairway's log holds, and once:

    python3 scripts/agents/deck_line.py read --fairway conversations --told 2026-12-22T09:00:00Z

None is a claim the captain takes on trust: a merge is still the harbourmaster's, after the full gate.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import capabilities  # noqa: E402
import careen  # noqa: E402 — a fairway's careen is a slice no chart lists
import clearance  # noqa: E402
import logs  # noqa: E402


def project_root(script: Path) -> Path:
    for candidate in script.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return script.parents[2]


ROOT = project_root(Path(__file__).resolve())


class Refused(Exception):
    """The line was not written, and why."""


def charted(slice_id: str, feature: str = "") -> tuple[str, dict]:
    """The feature whose chart holds this slice, and the slice's own entry in it."""
    found, name = clearance.chart(feature)
    if not name and feature:
        # A further feature has no chart of its own: its slices are rows on the one chart, and their lines
        # go in the log under that chart's feature, where the captain reads them.
        found, name = clearance.chart()
    body = (found.get("slices") or {}).get(slice_id)
    if not name:
        raise Refused("no feature under specs/ has a chart.yaml, so nothing says which slices there are")
    closes = careen.fairway_of(slice_id)
    if closes and not isinstance(body, dict):
        # A fairway's careen is its last slice and no chart lists it, yet the captain closes it on a `demo`
        # line like any other and `/careen` says to write it here. Refused as uncharted, manda's
        # modelling-careen parked seven times with every row done (issue 170). It sets no mark, so a
        # `mark-set` for it is still refused below; its line goes in its own fairway's log.
        if not (ROOT / careen.careen_path(closes)).is_file():
            raise Refused(f"{slice_id} is the careen of {closes}, and there is no {careen.careen_path(closes)} "
                          f"for it to close")
        return name, {"fairway": closes, "sets": []}
    if not isinstance(body, dict):
        raise Refused(f"{slice_id} is not a slice on specs/{name}/chart.yaml")
    return name, body


def fairway_of(body: dict) -> str:
    """The fairway whose log the line belongs in: the captain's word for a session it dispatched, the
    chart's for one run by hand — as `try_it.py` reads it for `seeded`."""
    return os.environ.get("SLIPWAI_FAIRWAY", "") or str(body.get("fairway", ""))


def head() -> str:
    """The commit this checkout is at, or `""` where git cannot say.

    A `demo` line says which commit it was walked at, as `seeded` always has, so it stays evidence for a
    later run at the same code (`evidence.py`) instead of being owed again by every run. A line without
    one is read as before: evidence only for the turn that wrote it.
    """
    done = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True, check=False)
    return done.stdout.strip() if done.returncode == 0 else ""


def line(kind: str, slice_id: str, feature: str = "", mark: str = "", verdict: str = "",
         by: str = "", log: str = "", stowed: int = 0, stage: str = "", what: str = "") -> logs.Entry:
    """The entry, or a refusal that names what the chart or the vocabulary says instead."""
    name, body = charted(slice_id, feature)
    fairway = fairway_of(body)
    if not fairway:
        raise Refused(f"nothing says which fairway {slice_id} is in — set SLIPWAI_FAIRWAY or give the slice "
                      f"a `fairway` on specs/{name}/chart.yaml")
    if kind == "mark-set":
        sets = [str(one) for one in (body.get("sets") or [])]
        if mark not in sets:
            raise Refused(f"the chart says {slice_id} sets {', '.join(sets) or 'no mark'}, not {mark!r}. A "
                          f"mark another slice sets is that slice's line to write")
        return logs.entry("mark-set", fairway=fairway, slice=slice_id, mark=mark)
    if kind == "stowed":
        if not NAME.match(stage):
            raise Refused(f"{stage!r} is not a stage's name: the rung it stowed from, as implement or review")
        if not what.strip():
            raise Refused("--what says nothing: how many items, and the budget against what was spent")
        return logs.entry("stowed", fairway=fairway, slice=slice_id, **{"from": stage}, what=what.strip())
    if stowed and verdict != "accepted":
        raise Refused("`--stowed` is for an `accepted` verdict: it says how many findings the last walk allowed "
                      "left as tasks in the careen. A verdict that sends the slice back stows nothing")
    said = {name: value for name, value in (("by", by), ("log", log), ("stowed", stowed), ("commit", head()))
            if value}
    try:
        return logs.entry("demo", fairway=fairway, slice=slice_id, verdict=verdict, **said)
    except logs.Unreadable as fault:
        raise Refused(str(fault)) from fault


#: The lines about a whole capability rather than a slice, and the one accepter this door writes for.
CAPABILITY_KINDS = ("accepted", "demo-due")
HAND = "sail-demo-hand"


def capability_line(kind: str, capability: str, feature: str = "", by: str = "") -> tuple[str, logs.Entry]:
    """The feature and the entry for a capability's line, or a refusal saying why not.

    Held to `capabilities.acceptable` — whole and cleared — and to the setting: `accepted` is the hand's
    under `hand`, `demo-due` a person's under `person`. A capability spanning fairways logs to the last of
    them in split order, where its last slice merged; every reader folds every fairway's log of the feature
    (`capabilities.lines`, `clearance.lines`, the board's fold), so the line is seen from all of them."""
    found, name = clearance.chart(feature)
    if not name and feature:
        found, name = clearance.chart()  # as for a slice's line: the one chart, whichever feature was named
    if not name:
        raise Refused("no feature under specs/ has a chart.yaml, so nothing says which capabilities there are")
    row = next((one for one in capabilities.rows_of(name, found) if one["capability"] == capability), None)
    if row is None:
        raise Refused(f"no slice on specs/{name}/chart.yaml names the capability {capability!r}")
    if not row["fairways"]:
        raise Refused(f"nothing says which fairway {capability} is in — give its slices a `fairway` on "
                      f"specs/{name}/chart.yaml")
    person = capabilities.demos_setting() == capabilities.PERSON
    if kind == "demo-due" and not person:
        raise Refused("`demos` is `hand` in .specify/cruise.json, so no person is owed a demo: the hand's verdict "
                      "accepts it — write `accepted --by sail-demo-hand` instead")
    if kind == "accepted" and by != HAND:
        raise Refused(f"this command writes only the hand's acceptance (`--by {HAND}`); a person's is written "
                      f"by the board when they press Accept")
    if kind == "accepted" and person:
        raise Refused("`demos` is `person` in .specify/cruise.json, so the hand's verdict is not the acceptance: "
                      "write `demo-due` and a person accepts it on the board")
    refused = capabilities.acceptable(row)
    if refused:
        raise Refused(refused)
    if row.get("unfilmed"):
        raise Refused(f"{capability} has a screen and no film of its walk, and the film is what a person watches: "
                      f"walk it again in a browser with the film running — `python3 scripts/agents/try_it.py film "
                      f"start {name} '{capability}'`, a `film chapter` at each example, `film stop` — then write "
                      f"this line. Where no browser can be driven here, say so and stop: a person accepts it on "
                      f"the board")
    fairway = row["fairways"][-1]
    if kind == "demo-due":
        return name, logs.entry("demo-due", fairway=fairway, capability=capability)
    return name, logs.entry("accepted", fairway=fairway, capability=capability, by=by)


#: A stage's word to a person: what it decided as it stands, or what only the person can settle.
STAGE_KINDS = ("decision", "question")
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
ID = re.compile(r"^[A-Za-z][\w.-]*$")


def stage_feature(feature: str = "") -> str:
    """The feature a stage's line is about: named, or the captain's deck, or the only one with a spec."""
    named = feature or os.environ.get("SLIPWAI_DECK", "")
    if named:
        if not (ROOT / "specs" / named).is_dir():
            raise Refused(f"there is no specs/{named}/ to say anything about")
        return named
    specced = sorted(path.parent.name for path in (ROOT / "specs").glob("*/spec.md"))
    if len(specced) != 1:
        raise Refused("name the feature with --feature: " + (f"specs/ has {', '.join(specced)}" if specced
                                                           else "no feature under specs/ has a spec.md"))
    return specced[0]


def stage_line(kind: str, fairway: str, ident: str, what: str, slice_id: str = "", plain: str = "") -> logs.Entry:
    """A `decision` or a `question`, or a refusal naming the field a reader could not use."""
    if not NAME.match(fairway):
        raise Refused(f"{fairway!r} is not a fairway's name: lower case, digits and hyphens, as the chart names it")
    if not ID.match(ident):
        raise Refused(f"{ident!r} is not an id: one word, as D1 or Q1, that the answer names back")
    if not what.strip():
        raise Refused("--what says nothing")
    said: dict[str, str] = {}
    if kind == "question":
        said["slice"] = slice_id or "chart"
        if plain:
            if why := logs.unplain(plain):
                raise Refused(f"--plain is the sentence a person reads first, and {why}")
            said["plain"] = plain
    try:
        return logs.entry(kind, fairway=fairway, id=ident, what=what.strip(), **said)
    except logs.Unreadable as fault:
        raise Refused(str(fault)) from fault


def receipt(feature: str, fairway: str, told: str) -> logs.Entry | None:
    """The `read` for the `told` at `told` in this fairway's log, `None` where one is written already, or a
    refusal where the log holds no such `told`."""
    if not NAME.match(fairway):
        raise Refused(f"{fairway!r} is not a fairway's name: lower case, digits and hyphens, as the chart names it")
    path = logs.deck_path(ROOT, feature, fairway)
    try:
        found = logs.fold(path.read_text(encoding="utf-8").splitlines()) if path.is_file() else []
    except logs.Unreadable as fault:
        raise Refused(f"{path.relative_to(ROOT).as_posix()} cannot be read: {fault}") from fault
    if not any(one.kind == "told" and one.t == told for one in found):
        raise Refused(f"{fairway}'s log has no `told` at {told}: a receipt answers a message that was sent")
    if any(one.kind == "read" and str(one.fields.get("told", "")) == told for one in found):
        return None
    return logs.entry("read", fairway=fairway, told=told)


def write(entry: logs.Entry, feature: str) -> Path:
    path = logs.deck_path(ROOT, feature, str(entry.fields["fairway"]))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(entry.line())
    return path


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="deck_line", description=__doc__.splitlines()[0])
    parser.add_argument("kind", choices=("mark-set", "demo", "stowed", *CAPABILITY_KINDS, *STAGE_KINDS, "read"))
    parser.add_argument("--slice", default="", dest="slice_id", metavar="ID")
    parser.add_argument("--capability", default="", help="for `accepted` and `demo-due`: as the chart names it")
    parser.add_argument("--mark", default="", help="for `mark-set`: the mark, as the chart names it")
    parser.add_argument("--verdict", default="", help=f"for `demo`: one of {', '.join(logs.VERDICTS)}")
    parser.add_argument("--by", default="", help="for `demo`: who walked it, as `sail-demo-hand`; for "
                                                 "`accepted`: `sail-demo-hand`, the only one it takes")
    parser.add_argument("--log", default="", help="for `demo`: the demo log the verdict is recorded in")
    parser.add_argument("--stowed", type=int, default=0, metavar="N",
                        help="for an `accepted` demo: how many findings were left as tasks in the careen "
                             "because `walks` in harbour.json was reached and none was critical")
    parser.add_argument("--feature", default="", help="the feature, where more than one has a chart")
    parser.add_argument("--fairway", default="", help="for `decision`, `question` and `read`: whose deck log "
                                                      "it goes in")
    parser.add_argument("--told", default="", help="for `read`: the instant of the `told` it is the receipt for")
    parser.add_argument("--id", default="", dest="ident", help="for `decision` and `question`: as D1 or Q1")
    parser.add_argument("--what", default="", help="for `decision` and `question`: what was decided or is asked; "
                                                   "for `stowed`: how many items, and the budget against the spend")
    parser.add_argument("--from", default="", dest="stage", help="for `stowed`: the stage it stowed from")
    parser.add_argument("--plain", default="", help="for `question`: the sentence a person reads first")
    parsed = parser.parse_args(argv)
    if parsed.kind == "read":
        if not (parsed.fairway and parsed.told):
            parser.error("read needs --fairway and --told")
        try:
            feature = stage_feature(parsed.feature)
            entry = receipt(feature, parsed.fairway, parsed.told)
            if entry is None:
                print(f"read: {parsed.told} has its receipt already")
                return 0
            path = write(entry, feature)
        except Refused as refused:
            print(f"deck_line: no `read` line for {parsed.told}: {refused}", file=sys.stderr)
            return 1
        print(f"read: {parsed.told}; the line is in {path.relative_to(ROOT).as_posix()}")
        return 0
    if parsed.kind in STAGE_KINDS:
        if not (parsed.fairway and parsed.ident and parsed.what):
            parser.error(f"{parsed.kind} needs --fairway, --id and --what")
        try:
            feature = stage_feature(parsed.feature)
            entry = stage_line(parsed.kind, parsed.fairway, parsed.ident, parsed.what, parsed.slice_id,
                               parsed.plain)
            path = write(entry, feature)
        except Refused as refused:
            print(f"deck_line: no `{parsed.kind}` line for {parsed.ident}: {refused}", file=sys.stderr)
            return 1
        print(f"{parsed.kind}: {parsed.ident}; the line is in {path.relative_to(ROOT).as_posix()}")
        return 0
    if parsed.kind in CAPABILITY_KINDS:
        if not parsed.capability:
            parser.error(f"{parsed.kind} needs --capability")
        try:
            feature, entry = capability_line(parsed.kind, parsed.capability, parsed.feature, parsed.by)
            path = write(entry, feature)
        except (Refused, logs.Unreadable) as refused:
            print(f"deck_line: no `{parsed.kind}` line for {parsed.capability}: {refused}", file=sys.stderr)
            return 1
        print(f"{parsed.kind}: {parsed.capability}; the line is in {path.relative_to(ROOT).as_posix()}")
        return 0
    if not parsed.slice_id:
        parser.error(f"{parsed.kind} needs --slice")
    if parsed.kind == "mark-set" and not parsed.mark:
        parser.error("mark-set needs --mark")
    if parsed.kind == "demo" and not parsed.verdict:
        parser.error("demo needs --verdict")
    if parsed.kind == "stowed" and not (parsed.stage and parsed.what):
        parser.error("stowed needs --from and --what")
    try:
        feature, _ = charted(parsed.slice_id, parsed.feature)
        entry = line(parsed.kind, parsed.slice_id, parsed.feature, parsed.mark, parsed.verdict,
                     parsed.by, parsed.log, parsed.stowed, parsed.stage, parsed.what)
        path = write(entry, feature)
    except Refused as refused:
        print(f"deck_line: no `{parsed.kind}` line for {parsed.slice_id}: {refused}", file=sys.stderr)
        return 1
    said = {"mark-set": parsed.mark, "stowed": parsed.stage}.get(parsed.kind, parsed.verdict)
    print(f"{parsed.kind}: {parsed.slice_id} — {said}; the line is in {path.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
