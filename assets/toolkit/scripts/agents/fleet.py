#!/usr/bin/env python3
"""Casting off: start the harbourmaster and one captain per fairway, and get out of the way.

`cruise.py` was a runner. It held the state of the run, decided what happened next, and died at iteration
two — after which seventeen iterations ran from interactive sessions and it knew about none of them. The
replacement is not a better runner. It is **no runner**: the state lives in the logs, the captains read them,
and the thing you type starts processes and exits.

That is the whole of this file, and the shortness is the point. Nothing here is in the loop, so nothing here
can be the thing that died.

**One captain per fairway the chart names**, under the telegraph's position — `boilers` is how many slice
sessions may run at once across them all, and a captain is at least one, so the rest wait for a berth rather
than all starting and competing for one machine. How the sessions are shared once they are lit is the
harbourmaster's, by `abreast.py`.

**Started detached, and recorded by their pid files.** `--stop` reads them back. A process this started that
is no longer running is said rather than cleaned up quietly: a captain that exited is a fact, and `stop`
pretending it tidied something is how a person stops believing the output.

**The two seat commands are here too, and they read the logs.** `watch` sits and prints every stream's lines
as they are written; `tell` writes one `told` line a stream reads at its next boundary. The runner had both,
reading and writing its own files — a single inbox, a single stream of output, one run's worth of state —
which is exactly what could not survive a second machine. Pointed at the deck logs they need nothing to be
running at all: a `told` written while nothing is lit is read by whatever is lit next.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import clearance  # noqa: E402
import logs  # noqa: E402
import need_owner  # noqa: E402 — a need that names its hand-back patch lands with the merge, not as a question
import moorings  # noqa: E402 — the berths of merged slices are cleared away at cast-off
import published  # noqa: E402 — the plan is on the trunk the slices are cut from, before any is lit
import talk  # noqa: E402


def project_root() -> Path:
    for candidate in HERE.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return HERE.parents[1]


ROOT = project_root()
RUNNING = logs.run_dir(ROOT) / "running"
HARBOUR_CONFIG = ROOT / "harbour.json"


def config() -> dict:
    try:
        held = json.loads(HARBOUR_CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def fairways() -> list[str]:
    """Every fairway the chart names, in the order their captains are lit — slice 18.2.

    `clearance.py` owns the rule and this asks it, because the same order decides two things that must not
    disagree: which captain is lit when there are fewer berths than fairways, and which stream a scarce
    slot goes to once they are running. Two copies of it would be two answers to one question, found on the
    day a person moved a stream up and only half the run noticed.
    """
    charted, _ = clearance.chart()
    return clearance.fairway_order(charted, clearance.preferred_fairways(HARBOUR_CONFIG))


def alive(pid: int) -> bool:
    """Whether that process is still running. Asked, never acted on.

    **`os.kill(pid, 0)` is not a question on Windows.** There `os.kill` is `TerminateProcess`, so the
    signal number is the exit code and 0 is as fatal as any other — this function killed every process it
    was asked about, which is why `fleet list` and a second `fleet start` reported nothing running: they
    had just ended it. So Windows is asked through the process handle instead.

    A process that exited with code 259 reads as running on Windows, because that is the same value as
    `STILL_ACTIVE` and the API has no way to tell them apart. Nothing here exits 259.
    """
    if sys.platform == "win32":  # pragma: no cover - the other platform's branch
        import ctypes  # noqa: PLC0415 - only this branch needs it

        query_limited_information, still_active = 0x1000, 259
        kernel = ctypes.windll.kernel32
        handle = kernel.OpenProcess(query_limited_information, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == still_active
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except (OSError, ProcessLookupError):
        return False
    return True


def read_pid(path: Path) -> int | None:
    """The pid a file in the run folder records, read through the one reader (`talk.read_bytes`): None where it is
    not a plain file holding a number — a pipe in its place is never waited on."""
    got = talk.read_bytes(path, 64)
    try:
        pid = int(got[0].decode("ascii").strip()) if got else 0
    except (ValueError, UnicodeDecodeError):
        return None
    return pid if pid > 0 else None


def recorded() -> dict[str, int]:
    """What was started last time, from the pid files, whether or not it is still running."""
    found: dict[str, int] = {}
    for path in sorted(RUNNING.glob("*.pid")) if RUNNING.is_dir() else []:
        pid = read_pid(path)
        if pid is not None:
            found[path.stem] = pid
    return found


def start(name: str, argv: list[str]) -> int:
    """One process, detached, with its own log, and its pid written down."""
    RUNNING.mkdir(parents=True, exist_ok=True)
    # The word the last process of this name left on its way out is that process's, not this one's.
    (RUNNING / f"{name}.exit").unlink(missing_ok=True)
    out = (RUNNING / f"{name}.out").open("a", encoding="utf-8")
    process = subprocess.Popen(argv, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                               start_new_session=True)
    (RUNNING / f"{name}.pid").write_text(f"{process.pid}\n", encoding="utf-8")
    return process.pid


#: Held while one process starts the harbourmaster again, so two captains that both find it gone start one
#: between them. A file made with `O_EXCL` rather than `flock`, because `flock` is not on Windows and this
#: file already pays for one platform's quirk in `alive`.
RESTARTING = RUNNING / "harbourmaster.restarting"
#: Seconds after which a `RESTARTING` nobody removed is a process that died holding it, not one starting.
#: Starting a process and writing its pid takes well under a second, so this is generous by two orders.
RESTART_STALE = 60.0


def relight_harbourmaster() -> int | None:
    """Start the harbourmaster again where its pid file names a process that has gone. Its new pid, or None.

    Called by every captain at the top of its turn and while it waits on a merge answer, because nothing
    else would: `relight` deliberately never starts one, and only the harbourmaster fills free berths, so
    a harbourmaster that died while any captain lived stayed dead — and the captain waiting on its answer
    sat out the wait bound and parked a slice that had passed its gate, for a person to restart a process.

    **Only a pid file naming a dead process is a harbourmaster to restart.** No pid file is a harbourmaster
    a person started by hand, or none ever started, and neither is this file's to answer: starting one
    beside a hand-started harbourmaster would be two writers to one machine's harbour log, the one rule the
    whole design rests on. The pid is read again under `RESTARTING`, so the second of two captains that
    both saw it gone finds the first one's harbourmaster alive and starts nothing.
    """
    def recorded_pid() -> int | None:
        return read_pid(RUNNING / "harbourmaster.pid")

    pid = recorded_pid()
    if pid is None or alive(pid):
        return None
    try:
        held = os.open(RESTARTING, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        # Another captain is starting it. Unless it died doing so, in which case the next turn tries again.
        try:
            if time.time() - RESTARTING.stat().st_mtime > RESTART_STALE:
                RESTARTING.unlink(missing_ok=True)
        except OSError:
            pass
        return None
    except OSError:
        return None
    try:
        pid = recorded_pid()
        if pid is not None and alive(pid):
            return None
        return start("harbourmaster", [sys.executable, str(HERE / "harbourmaster.py")])
    finally:
        os.close(held)
        RESTARTING.unlink(missing_ok=True)


def cleared_away(say: bool) -> list[str]:
    """`moorings.tidy` over what the logs and trunk say: the berths of merged slices removed, and — where
    `say` — every other one listed. Slices in flight are left alone, whatever else is true of them."""
    try:
        charted, feature = clearance.chart()
        state = clearance.with_evidence(charted, clearance.folded(clearance.lines(feature)))
    except (SystemExit, OSError, ValueError) as fault:
        return [f"tidy: the logs could not be read ({fault}), so no worktree was touched"]
    return moorings.tidy(ROOT, set(state.merged), set(state.claimed) - set(state.merged), say)


def cast_off(limit: int | None) -> int:
    """Start the harbourmaster and up to `limit` captains. Returns how many processes were started."""
    standing = {name: pid for name, pid in recorded().items() if alive(pid)}
    started = 0
    for line in cleared_away(say=False):  # merged slices' berths a stopped or refused captain left behind
        print(f"fleet: {line}")
    if "harbourmaster" not in standing:
        pid = start("harbourmaster", [sys.executable, str(HERE / "harbourmaster.py")])
        print(f"harbourmaster started, pid {pid}")
        started += 1
    else:
        print(f"harbourmaster already running, pid {standing['harbourmaster']}")
    return started + relight(limit, say=True)


def relight(limit: int | None, say: bool = False, wanted: list[str] | None = None) -> int:
    """Light the captains that should be lit and are not, up to `limit`. Returns how many were started.

    **Captains only, never the harbourmaster** — which is what separates this from `cast_off`, and the
    reason it exists rather than the harbourmaster calling that: this is called from inside the
    harbourmaster once a pass, and a harbourmaster that started a second harbourmaster would be the
    one-writer rule broken in the file the whole design promises cannot conflict. It has no pid file of its
    own when a person started it by hand, so "already running" is not a question this can answer.

    Once a pass is what makes a fairway priority take effect on a run that is going — slice 18.2. A captain
    that has dropped below the lit line writes `yielded` at its next slice boundary and exits; the berth is
    then free and nothing else would ever fill it, so moving a stream up would stop a run rather than
    reorder it. Idempotent by construction: a captain already running is left alone, and `fairways()` is
    re-read every time, so the order it lights in is the order as it stands now and not as it was at
    cast-off.

    **A parked fairway is not lit.** Its captain would read the park, say so and exit, and the berth it left
    would be lit again on the next pass: three parked streams were relit every fifteen seconds for three
    and a half hours, each turn a process and a line in its log saying what the line before it said. A park
    is a person's to clear, and the pass after it is cleared lights the captain.

    `wanted` is the harbourmaster's plan: the fairways given a session this pass, which is every fairway
    with work before any is given a second (`abreast.py`). Given, only those are lit — a fairway with
    nothing ready is not lit to say so and exit — and in the priority order all the same. None is every
    fairway, as before there was a plan.
    """
    standing = {name: pid for name, pid in recorded().items() if alive(pid)}
    started = 0
    lit = len([name for name in standing if name != "harbourmaster"])
    for fairway in fairways():
        if wanted is not None and fairway not in wanted:
            continue
        name = f"captain-{fairway}"
        if name in standing:
            if say:
                print(f"{fairway}: captain already running, pid {standing[name]}")
            continue
        why = parked(fairway)
        if why and word_waiting(fairway):
            why = ""  # a person has answered, or said something: the captain is lit to read it, and exits parked
        if why:
            if say:
                lifting = paused_until(fairway)
                print(f"{fairway}: paused until {lifting}, so not lit — {why}" if lifting
                      else f"{fairway}: parked, so not lit — {why}")
            continue
        if limit is not None and lit >= limit:
            if say:
                print(f"{fairway}: waiting for a berth — the telegraph lights {limit} at once")
            continue
        pid = start(name, [sys.executable, str(HERE / "captain.py"), fairway])
        if say:
            print(f"{fairway}: captain started, pid {pid}")
        started, lit = started + 1, lit + 1
    return started


def word_waiting(fairway: str) -> bool:
    """Whether a person's word waits for this fairway's captain (`abreast.word_waiting`). False where the
    rule's module is not carried or the log cannot be read: lighting is then as it was."""
    where = deck_of(fairway)
    try:
        import abreast  # noqa: PLC0415 — carried beside this in a project; a fixture may leave it out
        deck = logs.fold(where.read_text(encoding="utf-8").splitlines()) if where is not None else []
        return abreast.word_waiting(fairway, deck, logs.harbour_fold(ROOT))
    except (ImportError, logs.Unreadable, OSError, UnicodeDecodeError, ValueError):
        return False


def parked(fairway: str) -> str:
    """Why that fairway is parked, from the latest park no `cleared` receipt answers. `""` where none is open.

    A log that cannot be read is not a park: lighting the captain is what gets that said, by the one process
    whose job is to read the log.
    """
    parks = open_fairway_parks(fairway)
    # A park naming one slice holds that slice, not the stream: its siblings are still work to light for.
    return (str(parks[-1].fields.get("why", "")) or "parked") if parks else ""


def open_fairway_parks(fairway: str) -> list[logs.Entry]:
    """The parks holding this whole fairway that no receipt has answered, oldest first. Empty where the log
    cannot be read: that is not a park, and lighting the captain is what gets it said."""
    where = deck_of(fairway)
    if where is None:
        return []
    try:
        deck = logs.fold(where.read_text(encoding="utf-8").splitlines())
        return logs.fairway_parks(logs.open_parks(deck, logs.harbour_fold(ROOT), fairway))
    except (logs.Unreadable, OSError, UnicodeDecodeError):
        return []


def paused_until(fairway: str) -> str:
    """When this fairway's pause lifts, as a clock on this machine, or `""` where it is parked on a person
    or not parked at all. Paused is every open park lifting by itself — a `limit`, or an `until` ahead."""
    parks = open_fairway_parks(fairway)
    lifting = logs.paused(parks) if parks else []
    if not parks or len(lifting) != len(parks):
        return ""
    latest = max(str(e.fields.get("until") or "") for e in lifting)
    if not latest:
        return "the harness says when"
    try:
        when = datetime.strptime(latest, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except ValueError:
        return latest
    return when.astimezone().strftime("%H:%M")


def stop_all() -> int:
    """Ask every process this started to stop, and say which were already gone."""
    stopped = 0
    for name, pid in recorded().items():
        if not alive(pid):
            print(f"{name}: not running (pid {pid} is gone)")
            (RUNNING / f"{name}.pid").unlink(missing_ok=True)
            continue
        os.kill(pid, signal.SIGTERM)
        # True because the captain makes it so: its SIGTERM handler ends the running stage, writes
        # `stopped` naming the slice, and gives the claim back once that line has travelled.
        print(f"{name}: asked to stop (pid {pid}). A captain ends the stage it is on, writes `stopped` "
              f"naming its slice, and carries that slice on when it is lit again")
        stopped += 1
    return stopped


def listing() -> list[str]:
    """What is running, and what was started and is not. `slipwai fleet` is where the work is shown; this
    is only about the processes, which is a different question and one `fleet` deliberately does not ask."""
    found = recorded()
    if not found:
        return ["nothing has been started here"]
    return [f"  {name:<22} pid {pid:<8} {'running' if alive(pid) else 'gone'}"
            for name, pid in sorted(found.items())]


def logs_root() -> Path:
    return logs.logs_dir(ROOT)


def deck_files() -> list[Path]:
    """Every log a stream writes, plus every machine's harbour log. Sorted, so two runs print alike."""
    return logs.deck_logs(ROOT) + logs.harbour_logs(ROOT)


def harbour_log(path: Path) -> bool:
    return path.parent.name == logs.harbour_dir(ROOT).name or path.name == logs.older_harbour(ROOT).name


def said(path: Path, entry: dict) -> str:
    """One line, in the words a person reads rather than the JSON a captain writes."""
    stream = str(entry.get("fairway") or (f"harbour/{path.stem}" if harbour_log(path) else path.stem))
    kind = str(entry.get("kind", "?"))
    rest = " ".join(f"{word}={value}" for word, value in entry.items()
                    if word not in ("v", "t", "kind", "fairway"))
    return f"{str(entry.get('t', ''))[11:19]}  {stream:<14} {kind:<13} {rest}".rstrip()


def watch(minutes: float) -> int:
    """Print every stream's lines as they are written, and return after `minutes`.

    What is watched is the logs, because the logs are the state: a captain that has died and one that is
    thinking hard look identical from the outside, and only the log tells them apart. The runner's `watch`
    read the runner's own output, so it could only ever see one machine's work — and when the runner died at
    iteration two it went on printing nothing, which is the same thing it printed when all was well.

    Nothing is held between calls: it starts at the end of every log and prints what arrives after. A person
    who wants what already happened reads `slipwai fleet <stream>`, which says the whole of one.
    """
    seen = {path: path.stat().st_size for path in deck_files() if path.is_file()}
    until = time.monotonic() + minutes * 60
    print(f"watching {len(seen) or 'no'} log(s) for {minutes:g} minute(s). Ctrl-C to stop; nothing is "
          f"interrupted by leaving.")
    while time.monotonic() < until:
        for path in deck_files():
            if not path.is_file():
                continue
            at = seen.get(path, 0)
            if path.stat().st_size <= at:
                continue
            with path.open("r", encoding="utf-8", errors="replace") as handle:
                handle.seek(at)
                for line in handle:
                    if not line.strip():
                        continue
                    try:
                        entry = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(entry, dict):
                        print(said(path, entry), flush=True)
                seen[path] = handle.tell()
        time.sleep(1.0)
    print("watch over. Nothing stopped — `slipwai fleet` is what is going on now.")
    return 0


def deck_of(stream: str) -> Path | None:
    """The one log that stream writes, or None where it has not written yet: the file under the chart's
    feature where two hold its lines, never whichever a directory listing happened to give first."""
    return next(iter(logs.streams(ROOT).get(stream, [])), None)


#: How a need's check is spelled on the command line: `text:<path>:<has>` or `make:<target>` — or `decide`,
#: for a need that is a product or model decision (a new slice, an event's name) rather than a change.
CHECK_SPELLINGS = "text:<path>:<has>, make:<target>, merged:<slice>, decide or person"
#: The check that says only a person can do it: a device in their hand, an account, a secret.
BY_PERSON = "person"
#: What a session is told when it hands back a need and does not say how it is proved done. One project's
#: sessions handed back fourteen of them — a make target, a test another slice owns, a status line — and each
#: waited for a person to tick it, though all but one was a change to a file the mender makes.
UNCHECKED = ("every --need a session hands back says how it is proved done, one --check per --need in order: "
             "`text:<path>:<has>` for a change to a file, which the mender then makes and the fleet ticks; "
             "`make:<target>`; `merged:<slice>`; `decide` for a product question; or `person` where only a "
             "person can do it — a device in their hand, an account, a secret — and nothing else. A need with "
             "no check waits for a person to tick it")
#: What a broadcast that carries a need, or names a slice, is told. One slice's session sent its hand-back with
#: `--everyone` and its stream's name after it: the name became the first word of the message, and every other
#: stream was given a copy of a question that was not its own, under an id its own log had already used.
ONE_STREAM = ("`--everyone` carries no `--need` and no `--slice`: a need, and a word about one slice, go to the "
              "stream that slice is in. Name that stream first — `fleet.py tell <stream> --slice <id> ...` — "
              "and say it once")
#: The spelling that makes a need a decision.
DECIDE = "decide"
#: A need that asks somebody to accept an ADR. Nobody on a run may, so a slice that raised one stopped for a
#: person and held every slice behind it: one project's FAM15 waited three days on *ADR 0005 is
#: Proposed: accept or reject it*, and two other streams' next slices waited on FAM15.
ADR_ACCEPTANCE = re.compile(r"\bADRs?\b.{0,160}\b(?:accept|reject|ratify)\b"
                            r"|\b(?:accept|reject|ratify)\b.{0,80}\bADRs?\b", re.IGNORECASE | re.DOTALL)
#: What the refusal says to do instead.
ADR_STAYS = ("an ADR an agent wrote stays `Proposed`, the slice builds on it and merges with it, and a person "
             "accepts it afterwards from the cruise report's list of proposed ADRs. Leave this need out; where "
             "the decision itself is open, hand back that question, in the product's words, with `--check decide`")


def need_of(what: str, check: str, by: str, plain: str = "") -> dict:
    """One need in the park's shape, from the words `tell --need`, `--check` and `--plain` were given, or a
    refusal. `plain` is what the board leads with: what is wrong and why it matters, for a person who reads
    only the board, held to the rule a decision's **In short** is (`logs.unplain`). manda's seven cards were
    each in the slice agent's words for another agent — paths, line numbers, `maxReceiveCount` — and the one
    person reading them could not tell what was asked or why it was theirs (#172)."""
    found: dict = {"what": what.strip(), "by": by}
    if not found["what"]:
        raise SystemExit("--need says what has to change, in a sentence")
    if ADR_ACCEPTANCE.search(found["what"]):
        raise SystemExit(f"--need {found['what'][:80]!r} asks for an ADR to be accepted, and that is not a need: "
                         f"{ADR_STAYS}")
    refused = logs.unplain(plain)
    if refused:
        raise SystemExit(f"--plain for the need {found['what'][:80]!r} is not plain: {refused}. Give each --need a "
                         f"--plain, in order: one or two sentences in plain English saying what is wrong and why it "
                         f"matters, with no paths, identifiers or line numbers")
    found["plain"] = " ".join(plain.split())
    if check == BY_PERSON:
        return found
    if check == DECIDE:
        # A person's to tick wherever nothing decides it, which is what any reader older than this reads.
        return {**found, "by": "person", "decide": True}
    if check:
        kind, _, rest = check.partition(":")
        if kind == "text" and ":" in rest:
            path, _, has = rest.partition(":")
            found["check"] = {"kind": "text", "path": path, "has": has}
        elif kind == "make" and rest:
            found["check"] = {"kind": "make", "target": rest}
        elif kind == "merged" and rest:
            found["check"] = {"kind": "merged", "slice": rest}
        else:
            raise SystemExit(f"--check is {CHECK_SPELLINGS}; {check!r} is neither")
    elif by == "fleet":
        raise SystemExit("a need the fleet ticks has a --check; without one it is a person's")
    return found


def said_through_inbox(streams: list[str], message: str, slice_id: str = "", feature: str = "") -> int:
    """A person's words to a stream, placed where the board places them: a signed message in the inbox of the
    slice named, or of the stream's captain (`talk.send`).

    They used to be written straight into the deck log as a `told`. That line had no receipt, was never put to
    the captain's agent and never delivered to a session held open, so the same sentence typed on the board
    and typed here went two ways and only one was answered. Now both go one way: the driver or the captain
    delivers it, writes the receipt, and writes the `told` the log has always had (`captain.heard_stream`).
    A hand-back, with its needs, is still the line it was: it is a record for trunk to be held to, not words
    to deliver. Nothing has to be running: an inbox is read by whatever is lit next.
    """
    for stream in streams:
        if deck_of(stream) is None:
            raise SystemExit(f"`{stream}` has no deck log here, so there is nowhere for this to go. A stream "
                             f"gets a log when its captain writes its first line.")
    for stream in streams:
        home = talk.place(logs.run_dir(ROOT), stream, slice_id or talk.CAPTAIN)
        talk.send(home, "say", message, "wait", talk.PERSON, feature=feature)
    who = f"{slice_id} in {streams[0]}" if slice_id else ", ".join(streams)
    print(f"sent to {who}. A slice at work hears it when its turn ends, a captain at its next step; "
          f"`slipwai bridge` shows where it stands and what was answered.")
    return 0


def tell(streams: list[str], words: list[str], needs: list[dict] | None = None, slice_id: str = "",
         dark: bool = False, feature: str = "") -> int:
    """Write one `told` line into each named stream's deck log, which its captain reads at its next boundary.

    With `needs`, the line is a hand-back that names a shared surface — a dependency the slice may not add,
    a realm user, a flag line — and carries each thing that has to land on trunk in the park's shape, so the
    harbourmaster ticks it against trunk and the board lists it under *Waiting on you* rather than as a note
    a person dismisses. recap's 59 notes held the four things that darkened every story.

    Into the deck log and nowhere else, which is the rule the bridge already keeps: the log is what a captain
    reads, so a message anywhere else is a message nothing is watching. Not the harbour log — that has one
    writer, the harbourmaster, and one shared file with two writers is how a log stops being evidence.

    The message is the words given, or standard input where there are none, so a command file hands it over
    in a heredoc and no quote inside it reaches the shell.

    Nothing has to be running. A `told` is a line in a log, not a signal to a process: the runner's version
    pushed onto a queue only its own iteration drained, so a message queued while nothing was running waited
    on a run that might never come. This one is read by whatever is lit next, on whichever machine.
    """
    # What the line is about, recorded on it, so the board files it in that feature's swimlane rather than the
    # project's: a session a captain dispatched is about its slice whether or not it says so (`SLIPWAI_SLICE`),
    # and a person says the slice or the feature (`--slice`, `--feature`).
    if not slice_id and os.environ.get("SLIPWAI_FAIRWAY"):
        slice_id = os.environ.get("SLIPWAI_SLICE", "").strip()
    if dark and not (slice_id and needs):
        raise SystemExit("--dark names the slice whose story the needs keep dark: it takes --slice and --need")
    # A need that names its hand-back patch lands with the slice's merge (`need_owner.whose`), not as a question.
    asked = [need for need in needs or [] if logs.asks_a_decision(need) and not need_owner.PATCH.search(need["what"])]
    if asked and not slice_id:
        raise SystemExit("a need that is a product or model decision — a new slice, an event's name, the "
                         "chart or the model — is asked against a slice: give --slice <id>")
    message = " ".join(words).strip() if words else ("" if sys.stdin.isatty() else sys.stdin.read().strip())
    if not message:
        raise SystemExit("tell takes the message as its words, or on standard input")
    # A session a captain dispatched runs this too, to say something to a person; only a person's line may
    # answer a park, so whose it is travels with it. The captain sets `SLIPWAI_FAIRWAY` on every session.
    by = "session" if os.environ.get("SLIPWAI_FAIRWAY") else "person"
    if by == "person" and not needs:
        return said_through_inbox(streams, message, slice_id, feature)
    written: list[str] = []
    for stream in streams:
        where = deck_of(stream)
        if where is None:
            raise SystemExit(f"`{stream}` has no deck log here, so there is nowhere for this to go. A stream "
                             f"gets a log when its captain writes its first line.")
        extra: dict = {}
        if needs:
            extra["needs"] = needs
        if slice_id:
            extra["slice"] = slice_id
        if feature:
            extra["feature"] = feature
        if dark:
            # The hand-back is why this slice's story cannot seed yet, named as the story it keeps dark: the
            # harbourmaster lets the slice merge on that, and on no other hand-back it happens to have.
            home = where.parent.name
            try:  # the slice's own feature where the chart names the slice, which is where its story is
                charted, feature = clearance.chart()
                home = clearance.feature_of_slice(slice_id, charted, feature) if slice_id in (
                    charted.get("slices") or {}) else home
            except Exception:  # noqa: BLE001 — no readable chart: the feature the stream's log is under, as before
                pass
            extra["story"] = f"specs/{home}/slices/{slice_id}/try-it.json"
        lines: list[logs.Entry] = []
        if asked:
            # The decision path, not the mender: each such need is also a `question` against the slice, which
            # the skipper decides under `/cruise` and a person under `/sail`, and its `decision` line is what
            # ticks the need (`harbourmaster.needs_met`). manda's mender refused six follow-up slices for
            # want of exactly that, a session each.
            deck = logs.fold(where.read_text(encoding="utf-8").splitlines())
            # A number no question and no decision here has had: a session's own decisions are written under
            # these ids with no `question` line before them, so counting questions alone gave a hand-back the
            # id of a decision already made, and the readers disagreed about whether it was answered.
            taken = {str(e.fields.get("id", "")) for e in deck if e.kind in ("question", "decision")}
            count = sum(1 for e in deck if e.kind == "question" and str(e.fields.get("slice", "")) == slice_id)
            for need in extra["needs"]:
                if not any(need is one for one in asked):
                    continue
                count += 1
                while f"{slice_id}-decide-{count}" in taken:
                    count += 1
                need.update({"by": "person", "decide": True, "question": f"{slice_id}-decide-{count}"})
                lines.append(logs.entry("question", fairway=stream, slice=slice_id, id=need["question"],
                                        what=f"{need['what']} (handed back: {message[:300]})",
                                        **({"plain": need["plain"]} if need.get("plain") else {})))
        with where.open("a", encoding="utf-8") as handle:
            handle.write(logs.entry("told", fairway=stream, message=message, by=by, **extra).line())
            for line in lines:
                handle.write(line.line())
        written.append(stream)
    if needs:
        print(f"told {', '.join(written)}, with {len(needs)} need(s). The harbourmaster ticks each against trunk, "
              f"and the board lists them under Waiting on you until the last is met.")
        return 0
    print(f"told {', '.join(written)}. Each reads it at its next boundary and answers with a `read` line; "
          f"`slipwai bridge` is where the answer comes back.")
    return 0


def go(stream: str, slice_id: str = "", note: str = "", read_decisions: bool = False) -> int:
    """A person's go-ahead to a parked slice or stream (`go_ahead.py`): every need a person owes ticked, the
    fleet's own checks left to it, and a word where nothing else answers the park. The harbourmaster's next
    pass clears the park and lights the stream; this starts nothing."""
    import go_ahead  # noqa: PLC0415 — beside this, and asked only here
    import inbox  # noqa: PLC0415 — the count the ceiling is held to, as the harbourmaster reads it
    where = deck_of(stream)
    if where is None:
        raise SystemExit(f"`{stream}` has no deck log here. There are: {', '.join(sorted(logs.streams(ROOT)))}")
    if os.environ.get("SLIPWAI_FAIRWAY"):
        raise SystemExit("a go-ahead is a person's: a session a captain dispatched may not give one")
    try:
        owed = inbox.owed(stream)
        over = False if owed.get("cruising") else bool(owed.get("over_ceiling"))
        unreviewed = [str(line.get("t", "")) for line in owed.get("unreviewed") or []]
    except (SystemExit, OSError, ValueError):
        over, unreviewed = None, []
    deck = logs.fold(where.read_text(encoding="utf-8").splitlines())
    done = go_ahead.plan(logs, deck, logs.harbour_fold(ROOT), stream, slice_id, note, over, unreviewed, read_decisions)
    if not done.held:
        with where.open("a", encoding="utf-8") as handle:
            for line in done.lines:
                handle.write(line.line())
    print(go_ahead.said(done, stream, slice_id), file=sys.stderr if done.held else sys.stdout)
    return 1 if done.held else 0


def telling(named: str | None, everyone: bool) -> list[str]:
    """Which streams a `tell` goes to, or a refusal naming the ones there are.

    A message with no stream is refused rather than guessed at: the runner had one inbox because it was one
    run, and the thing that replaced it is several captains who are each somewhere different in their work.
    `--everyone` is the deliberate broadcast, and it is spelled out because telling four streams the same
    thing is rarely what somebody means and always what they get by accident.
    """
    known = fairways()
    if everyone:
        return [name for name in known if deck_of(name) is not None] or known
    if not named:
        raise SystemExit(f"tell takes the stream first, then the message. There are {len(known)}: "
                         f"{', '.join(known) or 'none charted'}. `--everyone` tells all of them.")
    if named not in known:
        raise SystemExit(f"`{named}` is not a stream the chart names. There are {len(known)}: "
                         f"{', '.join(known) or 'none charted'}.")
    return [named]


def release_key(version: str) -> tuple[int, ...]:
    """`1.5.10` above `1.5.9`, and `2.1.0.dev3` below `2.1.0`: enough of `slipwai.versions.key` to compare two
    of slipwai's own releases, which is all this is asked. An unreadable one sorts below everything."""
    import re  # noqa: PLC0415 - only this comparison needs it

    found = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:\.dev(\d+))?", version.strip())
    if not found:
        return (0,)
    numbers = tuple(int(part) for part in found.groups()[:3])
    return (*numbers, 0, int(found.group(4))) if found.group(4) is not None else (*numbers, 1, 0)


def app_too_old() -> str:
    """Why the app that started this may not change the run, or "".

    The app says which release it is in `SLIPWAI_APP_VERSION`; this project says which release last wrote it
    in `project.json`. An app older than the project writes where the project no longer reads — 2.1 moved the
    run's state under `.slipwai/run/` — so a message, a tick or a cast-off from it would be lost without a
    word. A person at the terminal sets nothing and is never refused here.
    """
    app = os.environ.get("SLIPWAI_APP_VERSION", "")
    try:
        generator = json.loads((ROOT / "project.json").read_text(encoding="utf-8")).get("generator") or {}
    except (OSError, ValueError, AttributeError):
        return ""
    project = str(generator.get("updatedWith") or generator.get("generatedWith") or "")
    if not app or not project or release_key(project) <= release_key(app):
        return ""
    return (f"fleet: this project was last updated by slipwai {project} and the app that asked is {app}, so "
            f"nothing was changed: what it would write goes where the project no longer reads. Update the app "
            f"to {project} or later")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="fleet", description="Start the harbourmaster and a captain per fairway, and exit",
        epilog="This is not a runner. The state of the run is in the logs, the captains read them, and this "
               "starts processes and gets out of the way — so nothing here can be the thing that died.")
    parser.add_argument("verb", nargs="?", choices=("start", "relight", "stop", "list", "watch", "tell", "go", "tidy"),
                        default="start",
                        help="`relight` lights whatever should be lit now and starts no harbourmaster — "
                             "what the harbourmaster itself calls once a pass, so a fairway moved up while "
                             "a run is going gets the berth the captain below it gave up")
    parser.add_argument("words", nargs="*", help="for `tell` and `go`: the stream, then the message")
    parser.add_argument("--boilers", type=int, default=None,
                        help="how many captains may run at once (default: the telegraph's)")
    parser.add_argument("--minutes", type=float, default=1.5,
                        help="for `watch`: how long to sit before returning (default: 1.5)")
    parser.add_argument("--everyone", action="store_true",
                        help="for `tell`: the message goes to the harbour log, which every captain reads")
    parser.add_argument("--need", action="append", default=[],
                        help="for `tell`: one thing that has to land on trunk; repeat for several")
    parser.add_argument("--check", action="append", default=[],
                        help=f"for `tell --need`: how the fleet proves it landed, {CHECK_SPELLINGS}, one per --need "
                             f"in order; a need with none is a person's to tick")
    parser.add_argument("--plain", action="append", default=[],
                        help="for `tell --need`: what is wrong and why it matters, in a sentence or two of plain "
                             "English with no paths, ids or line numbers — the line the board leads with; one "
                             "per --need, in order, and required")
    parser.add_argument("--slice", default="", help="for `tell` and `go`: the slice the message is about")
    parser.add_argument("--read-decisions", action="store_true",
                        help="for `go`: mark the decisions the ceiling counts read, so the go-ahead is not held")
    parser.add_argument("--feature", default="", help="for `tell`: the feature (its specs/ directory) it is about")
    parser.add_argument("--dark", action="store_true",
                        help="for `tell --slice --need`: these needs are why the slice's story cannot seed yet")
    # Intermixed, so a message may follow the options: `sail.md` spells `tell <fairway> --need … <message>`,
    # and with the plain parse that form was refused as unrecognized arguments.
    parsed = parser.parse_intermixed_args(argv)
    # Stopping, listing and watching change nothing an older app could misplace; the rest write the run.
    if parsed.verb in ("start", "relight", "tell", "go") and (refused := app_too_old()):
        print(refused, file=sys.stderr)
        return 2
    if parsed.verb == "stop":
        stop_all()
        return 0
    if parsed.verb == "list":
        print("\n".join(listing()))
        return 0
    if parsed.verb == "tidy":
        said = cleared_away(say=True)
        print("\n".join(said) if said else "tidy: no slice's worktree is beside this project")
        return 0
    if parsed.verb == "watch":
        return watch(parsed.minutes)
    if parsed.verb == "go":
        words = list(parsed.words)
        if not words:
            raise SystemExit(f"go takes the stream first. There are: {', '.join(sorted(logs.streams(ROOT)))}")
        return go(words[0], parsed.slice, " ".join(words[1:]), parsed.read_decisions)
    if parsed.verb == "tell":
        words = list(parsed.words)
        named = words.pop(0) if words and not parsed.everyone else None
        if parsed.everyone and (parsed.need or parsed.slice):
            raise SystemExit(ONE_STREAM)
        checks = list(parsed.check) + [""] * (len(parsed.need) - len(parsed.check))
        if parsed.plain and len(parsed.plain) != len(parsed.need):
            raise SystemExit(f"--plain is one per --need, in order: {len(parsed.need)} need(s) and "
                             f"{len(parsed.plain)} --plain")
        plains = list(parsed.plain) + [""] * (len(parsed.need) - len(parsed.plain))
        if os.environ.get("SLIPWAI_FAIRWAY") and not all(checks):
            raise SystemExit(UNCHECKED)
        needs = [need_of(what, check, "fleet" if check and check != BY_PERSON else "person", plain)
                 for what, check, plain in zip(parsed.need, checks, plains, strict=True)]
        return tell(telling(named, parsed.everyone), words, needs, parsed.slice, parsed.dark, parsed.feature)
    held = config()
    limit = parsed.boilers if parsed.boilers is not None else held.get("boilers")
    if isinstance(limit, int) and limit <= 0:
        print(f"the telegraph is at {held.get('position', 'stop')}, which lights no captains. "
              f"`slipwai telegraph half-ahead` casts off again")
        return 0
    bound = limit if isinstance(limit, int) else None
    if parsed.verb == "relight":
        started = relight(bound, say=True)
        print(f"relight: {started} captain(s) started" if started else "relight: nothing to light")
        return 0
    # Before anything is lit: a chart committed here and not pushed is a chart no slice's worktree holds.
    fine, said = published.publish(HERE.parents[1])
    if said:
        print(f"fleet: {said}", file=sys.stdout if fine else sys.stderr, flush=True)
    if not fine:
        return 2
    cast_off(bound)
    print("`slipwai fleet` shows what they are doing; `slipwai bridge` is the page you answer from")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
