#!/usr/bin/env python3
"""The harbourmaster: the one writer of the harbour log, and the only thing in a harbour that holds a credential.

One process per harbour. Its job is two things that both come from the same rule — **one writer per file** —
and a third that comes from a different one.

**It carries between fairways.** A captain writes its own deck log and reads everybody's, but a fairway that
had to read every other fairway's log to find the one line it needed would be reading a hundred files to find
three. So the handful of lines that matter across fairways — a mark set, a park, a berth allocated, a flag
changed — are copied into the harbour log, which has exactly one writer and therefore never conflicts.

**It allocates berths.** A captain asks by writing `berth-request`; the answer is `berth-allocated` in the
harbour log. The numbers are arithmetic (`berths.py`), so nobody chooses one and nobody chooses the same one
twice — but somebody has to decide the order, and one writer deciding it is the whole of the mechanism.

**It holds the credentials, and that is the different rule.** A berth is a sandbox; a berth with a token in
it is a sandbox with a way out. So a captain asks for a push, a merge, a deploy, a flag change or a publish
by writing a `request` line, and this process does it or refuses with the reason. What it will never do is a
closed list, and it is checked against the request's own text rather than trusted to the asker:

    destroy data or history · release what nobody asked for · spend money · expose a secret ·
    weaken security · discard a person's commits · change a gate to make it pass

**Both outcomes are written.** A refusal that left no line is one the captain waits on for ever and nobody
can explain afterwards. That is the same rule as every other log line here: a thing that wrote no line did
not happen.

**And a merge is performed, not just permitted.** For a long while `granted` was written and read by nothing,
no `merged` line was written by anything, and the board said `merged: 0` for ever while slices were being
accepted at their demos. A granted merge now rebases the slice branch onto trunk in a scratch worktree of
this process's own, runs the project's own gate there, and advances trunk — then `granted` carries the
commit, and the captain writes `merged` into its own log against it.

Four things about how, each of which was a choice:

- **One at a time, in the order they were asked.** Each gate then runs on a trunk that already holds every
  merge before it, so a green result is evidence about the trunk the commit will actually land on. Gating
  two in parallel wins nothing, because `make verify` is a whole-repo gate and a result measured against a
  trunk that has since moved has to be measured again.
- **A scratch worktree, never the berth.** The berth belongs to a captain that may still be writing in it,
  and the person's own checkout belongs to the person. `make verify` needs no ports and no Docker — the
  in-memory adapter is what the port's contract runs against — so the scratch worktree needs no berth
  resources and is removed either way.
- **The gate is the project's own `make verify`.** Exactly what the two-gate rule already names, so a
  project that adds a check gets it at the merge for nothing. `make ci` was rejected because it wants
  Docker or the network and a laptop without them could then never merge; a gate narrowed to the changed
  paths was rejected because a narrow gate that passes where `verify` would fail is the worst outcome
  available.
- **A conflict is aborted and refused, naming the paths.** `git rebase --abort`, so nothing is left
  half-done, and the captain resolves in its own berth — where the context is — and asks again. This
  process stays credentials-and-gate only, which matters because it is the one thing here with push rights.

**And trunk's own CI is read before any merge is granted, so the fleet stops adding to a red build.** The
gate above is `make verify`; CI runs `make ci`, which adds `audit` and `test-integration` — so trunk can go
red from a check `verify` never ran, and without this nothing would notice while every fairway kept merging
onto it. A red trunk is harbour-wide rather than one fairway's fault, which is why it is a harbour line and
not just a refusal.

Red refuses every merge and writes `trunk-red` naming the commit and the job; the queue drains the moment
trunk is green again, which is written once as `trunk-green`. Drains, and not just reopens: each fairway
that parked on that refusal gets a `cleared` receipt from this process, because a captain that was told
*no* parks, and a park nobody here clears is a stop no person caused and none should have to undo. A forge
this cannot reach reads *could not verify*, never *green*: the merge still goes ahead — a harbour with no
forge has to keep working — and the `granted` line says the CI was unverified, so nobody reads it later as
a run that was checked.

**A red trunk stops the line, and the trunk mender is sent to fix it** (`mender.py`, phase 25). Every
captain holds at its next boundary until trunk is green; the mender works in a worktree of its own, and its
branch lands here through the same gate as a slice's, as the one change allowed onto a red trunk. Its
`mend`, `mended` and `mend-failed` lines say each attempt, and after `attempts` of them the red parks for a
person. The `granted` line for the commit that went red says which merge did it, so a revert of that merge
is the mender's to make; a red no grant accounts for is mended forward only. `"mender": "off"` in
`harbour.json` parks every red for a person at once, as a harbour without an agent to send must.

Standalone and dependency-free, like everything under `scripts/`: this runs inside a generated project, which
has no slipwai to import. `logs.py` and `berths.py` beside it are the keel's own modules, carried here by
`make shared` and byte-identical to their source.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import berths  # noqa: E402
import spend  # noqa: E402
try:  # the capability hold reads the chart through it; a harbour without it holds nothing back on capabilities
    import capabilities  # noqa: E402
except ImportError:  # pragma: no cover - a toolkit older than the capability hold
    capabilities = None  # type: ignore[assignment]
try:  # the careen's one writer reads and writes its page through it; a toolkit without it carries nothing
    import careen  # noqa: E402
except ImportError:  # pragma: no cover - a toolkit older than the harbourmaster writing the careen
    careen = None  # type: ignore[assignment]
try:  # a person's answer waiting in a slice's inbox is read through it; without it only a decision closes one
    import talk  # noqa: E402
except ImportError:  # pragma: no cover - a toolkit older than the board's inboxes
    talk = None  # type: ignore[assignment]
import claims  # noqa: E402
import conflicts  # noqa: E402 — a conflict is settled where the rebase stopped, where it can be
import evidence  # noqa: E402 — the captain's rule for when a seed is still evidence, read here too
try:  # which forge trunk's CI is read on — its forge.py, gh, or neither; without it, gh as before phase 26
    import forge_ci  # noqa: E402
except ImportError:  # pragma: no cover - a harbour carrying only some of the toolkit's scripts
    forge_ci = None  # type: ignore[assignment]
import inbox  # noqa: E402
import lockfiles  # noqa: E402 — a lock two slices both wrote is written again, not resolved by hand
import logs  # noqa: E402
import mender  # noqa: E402
import need_check  # noqa: E402 — whether trunk holds what a need asks for, the board's reading too
import need_owner  # noqa: E402 — which paths the slices in flight hold, the board's reading too
import telegraph  # noqa: E402
import travel  # noqa: E402


def project_root() -> Path:
    for candidate in HERE.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return HERE.parents[1]


ROOT = project_root()
#: Where this process keeps how far it has read each deck log. A cursor, not a copy: the logs are the truth
#: and this is only a bookmark, so losing it costs a re-read and never a line.
CURSORS = logs.run_dir(ROOT) / "harbourmaster.json"
#: The numbers this harbour is held to, and the lever over them. Watched rather than read once: a person
#: rings the telegraph while the run is going, which is the only time ringing it is any use.
HARBOUR_CONFIG = ROOT / "harbour.json"
#: Which deck-log kind becomes which harbour-log kind. Everything not here stays in the fairway's own log,
#: because the harbour log is what every captain reads on every turn and a line nobody needs is a line
#: everybody pays for.
CARRIED = {"mark-set": "mark-set", "parked": "park"}
#: Who wrote a `told`, where it says. Only a person's answers a park: the board and `/cruise-tell` write it.
PERSON = "person"
#: What a captain's park at the decision ceiling waits on. Cleared by reading, never by a message.
REVIEW = logs.REVIEW
#: What a request may ask for at all. A closed set: an action nobody wrote down is one nobody reviewed.
ACTIONS = ("push", "merge", "deploy", "flag", "publish")
#: What is never done, whoever asks and whatever the reason. Matched against the request's own text, because
#: the asker is the thing being checked and its own summary of what it is asking is not evidence.
NEVER: tuple[tuple[str, str], ...] = (
    (r"\bpush\b[^\n]*--force(?!-with-lease)", "a plain force-push discards somebody's commits"),
    (r"\bgit\s+reset\s+--hard\b", "a hard reset discards work that is not yours to discard"),
    (r"\bgit\s+clean\b", "a clean deletes files nobody has read"),
    (r"\bbranch\s+-D\b|\bpush\b[^\n]*--delete\b", "deleting a branch destroys history"),
    (r"\bdrop\s+(table|database|schema)\b|\btruncate\s+table\b", "that destroys data"),
    (r"\brm\s+-rf\b", "that destroys data"),
    (r"\bfilter-branch\b|\bfilter-repo\b|\brebase\b[^\n]*\b--root\b", "that rewrites history"),
    (r"(?i)\b(aws_secret|api[_-]?key|password|token)\s*=", "that puts a secret in a log line"),
    (r"(?i)\bdisable\b[^\n]*\b(tls|ssl|verification|signature|auth)", "that weakens security"),
    (r"(?i)--no-verify\b|--skip-checks?\b", "that skips the gate rather than passing it"),
)
HEARTBEAT = 15.0
#: How many of trunk's runs to read. Enough to see every workflow of the newest commit that has any, few
#: enough that the forge is asked one small question.
RUNS_READ = 20
#: What a completed run's conclusion means. Anything else — `cancelled`, `action_required`, a word a forge
#: adds next year — is *not a verdict*, and a verdict is the one thing this must not invent.
GREEN = ("success", "skipped", "neutral")
RED = ("failure", "timed_out", "startup_failure")
#: Where a merge is rebased and gated. Under the run's folder so it is ignored by git and swept with the rest.
SCRATCH = logs.run_dir(ROOT) / "merge"
#: The trunk commit the last `land` rebased onto, for the `granted` line it ends in.
LANDED_ONTO: dict[str, str] = {}
#: What the branch for a slice is called, which `check-slice-scope` holds every branch to as well. Read
#: from `travel`, which is where it has to be one name: two spellings travel as two pieces of work.
BRANCH = travel.BRANCH
#: Used where nothing says otherwise. `origin/HEAD` answers it on a repository with a remote.
DEFAULT_TRUNK = "main"
#: How a push refused because trunk moved on the forge reads in git's own words: `[rejected] ...
#: (non-fast-forward)` where the local copy is behind, `(fetch first)` where the forge has commits it has
#: never seen. Read off stderr because the exit code is `1` for every refusal alike.
MOVED_UNDER = re.compile(r"\[rejected\][^\n]*\((non-fast-forward|fetch first)\)")
#: How many times a merge whose push lost the race to trunk is fetched, rebased and gated again before it
#: is refused. Each time is a whole `make verify`, and the slice already passed one, so this is not a
#: question about the slice: it is whether trunk is quiet long enough to land on. Three covers the busy
#: case — a few people pushing by hand while a fleet merges — and a trunk that moves under four gates in a
#: row is one that something pushes to faster than this can gate, which the refusal then says.
PUSH_RACES = 3
#: What a merge refused only because trunk was red carries, so that the park it causes can be told apart
#: from every other park when trunk comes back: a field and not the refusal's prose, which gets reworded.
GREEN_TRUNK = "green-trunk"
#: What the receipt says when a park is lifted because trunk turned: read back to know which refusals
#: have already lifted one, so the words are the rule's own and kept in one place.
CLEARED_GREEN = "trunk is no longer red, so the merge it refused is asked for again"
#: What a gate prints where it ran nothing, and `/verify` has always said is not a pass. Only its own words: a gate
#: that skipped part of itself still exits 0, and the merge was granted on the exit code alone — every one of
#: recap's slices with a screen merged over `render gate(s) SKIPPED, not passed`, for fifteen days.
SKIPPED = "SKIPPED, not passed"


def read_cursors() -> dict[str, int]:
    try:
        held = json.loads(CURSORS.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return {str(key): int(value) for key, value in held.items()} if isinstance(held, dict) else {}


def write_cursors(held: dict[str, int]) -> None:
    CURSORS.parent.mkdir(parents=True, exist_ok=True)
    CURSORS.write_text(json.dumps(held, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def deck_logs() -> list[Path]:
    """Every fairway's log, in a stable order. No harbour log is one of them: they are the output."""
    return logs.deck_logs(ROOT)


def new_lines(path: Path, cursors: dict[str, int]) -> tuple[list[str], int]:
    """The lines of this log the harbourmaster has not read, and where it has now read to.

    A cursor past the end of its log is a cursor that is about a file that no longer exists — a fresh
    clone, a reset, a log somebody rotated — and keeping it would have this carry nothing from that stream
    for ever while reporting that it ran. So it is dropped and the log is read whole: the harbour log is
    append-only and `carried` writes what the lines mean, so re-reading costs a duplicate line and
    believing a stale cursor costs every line after it.

    A log replaced by one of exactly the same length is not caught, and would need a fingerprint per log
    to catch. The case this is for is a reset or a fresh clone, where the log is much shorter — and a
    guard that cost a hash of every log on every pass to close a case nobody has had is the wrong trade.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return [], cursors.get(key_of(path), 0)
    seen = cursors.get(key_of(path), 0)
    if seen > len(lines):
        print(f"harbourmaster: {key_of(path)} is shorter than it was; reading it from the start",
              file=sys.stderr)
        seen = 0
    return lines[seen:], len(lines)


def key_of(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def config() -> dict:
    try:
        held = json.loads(HARBOUR_CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def at() -> str:
    """Where the telegraph is, as the file says."""
    return str(config().get("position", telegraph.POSITIONS[0]))


def last_telegraph() -> str:
    """The position the harbour log last said, so a change is written once and not on every pass."""
    for entry in reversed(harbour_entries()):
        if entry.kind in ("telegraph", "fires-banked"):
            return str(entry.fields.get("position") or entry.fields.get("step") or "")
    return ""


def rung() -> list[logs.Entry]:
    """A `telegraph` line where the file has moved since the last one. Captains read it and adjust at their
    next boundary — not immediately, because a stage ended half-way to save a few tokens has saved nothing."""
    # No `harbour.json` is no telegraph, not `full-ahead`: writing a position into the log for a harbour
    # that never declared one would have the captains adjust to a lever nobody rang.
    if not HARBOUR_CONFIG.is_file():
        return []
    here = at()
    if here == last_telegraph() or here not in telegraph.SETTINGS:
        return []
    return [logs.entry("telegraph", harbour=True, position=here)]


def spent_today() -> int:
    """Thousands of work tokens the harbour has spent since midnight (UTC): what the stages' own records say
    (`spend.py`), and any line that carries `tokens`, though none is written.

    From the logs rather than from a counter: a counter is state kept somewhere other than where the work
    happened, which is the mistake this whole method is built around not making.
    """
    today = logs.now()[:10]
    total = 0
    for path in deck_logs():
        try:
            found = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeDecodeError, logs.Unreadable):
            continue
        for entry in found:
            tokens = entry.fields.get("tokens")
            if entry.t[:10] == today and isinstance(tokens, int | float):
                total += int(tokens)
    return total + (spend.spent(ROOT, today) or 0)


def bank() -> list[logs.Entry]:
    """Step the position down one notch where the day's bunker is spent, or nothing.

    One notch at a time, and never straight to `stop`: a run that stops dead at the end of the day loses
    whatever was in flight, and a run that slows keeps finishing what it started.
    """
    here = at()
    allowed = config().get("bunker_per_day")
    if here not in telegraph.SETTINGS or not isinstance(allowed, int | float) or allowed <= 0:
        return []
    spent = spent_today()
    if spent < allowed:
        return []
    down = telegraph.slower(here)
    if down is None:
        return []
    write_position(down)
    return [logs.entry("fires-banked", harbour=True, step=down,
                       why=f"the day's bunker of {int(allowed)}k is spent ({spent}k), so the fires are "
                           f"banked one notch from {here}")]


def write_position(name: str) -> None:
    """Ring the telegraph down, in the file, so the next pass and every reader sees the same thing."""
    held = config()
    whole = telegraph.applied(name, held)
    if isinstance(held.get("stages"), dict):
        whole["stages"] = telegraph.scaled(held["stages"], float(whole["stage_scale"]))
    HARBOUR_CONFIG.write_text(json.dumps(whole, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def git(*argv: str, where: Path | None = None) -> subprocess.CompletedProcess[str]:
    """One git command, never raising: every caller here reads the code and says what it means."""
    return subprocess.run(["git", *argv], cwd=where or ROOT, capture_output=True, text=True, check=False)


def trunk() -> str:
    """The branch a merge lands on: what `harbour.json` says, else what the remote calls its head, else main."""
    return need_check.trunk_name(ROOT, config().get("trunk"))


def gate() -> list[str]:
    """The project's own full gate, where its Makefile is.

    `layout.delivery` is `.` in a generated project and a subdirectory in an adopted one, which is the same
    answer `./init` writes into the agent's own instructions — read from the manifest rather than assumed,
    because a repository that keeps its Makefile elsewhere would otherwise be ungateable here.
    """
    try:
        manifest = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
        delivery = str((manifest.get("layout") or {}).get("delivery") or ".")
    except (OSError, ValueError, UnicodeDecodeError):
        delivery = "."
    return ["make", "verify"] if delivery == "." else ["make", "-f", f"{delivery}/Makefile", "verify"]


#: The way past a forge that could not be asked, which depends on whether there is a remote to ask.
UNREAD_WITHOUT_REMOTE = ("Give the repository a remote its CI runs on, or say `\"ci\": \"off\"` in harbour.json "
                         "if this project has no CI")
UNREAD_WITH_REMOTE = ("The repository `origin` names may not exist on the forge yet, or `gh` is not signed in "
                      "to it: create it, empty, or run `gh auth login`; or say `\"ci\": \"off\"` in "
                      "harbour.json if this project has no CI")
#: The same, where the project's own forge is asked through `scripts/forge.py`: its line names the credential.
UNREAD_THROUGH_FORGE = ("The repository `origin` names may not exist on the forge yet, or the forge's credential "
                        "is missing or refused, as the forge's own line above says; or say `\"ci\": \"off\"` "
                        "in harbour.json if this project has no CI")


def unread_way() -> str:
    """The way past a forge that could not be asked: never `gh auth login` for a remote `gh` is not run on."""
    if not has_origin():
        return UNREAD_WITHOUT_REMOTE
    if forge_ci is not None and forge_ci.script(ROOT) is not None and config().get("ci") is None:
        return UNREAD_THROUGH_FORGE
    if forge_ci is not None and forge_ci.unforged(ROOT) and config().get("ci") is None:
        return ""  # the reason already is `forge_ci.no_forge`, which names the install
    return UNREAD_WITH_REMOTE


def has_origin() -> bool:
    return git("remote", "get-url", "origin").returncode == 0


def base() -> str:
    """What to rebase onto: the remote's trunk where there is one, else the local branch."""
    return need_check.base(ROOT, trunk())


def conflicting() -> list[str]:
    """The paths a rebase stopped on, read before it is aborted — afterwards there is nothing to read."""
    found = git("diff", "--name-only", "--diff-filter=U", where=SCRATCH)
    return sorted({line.strip() for line in found.stdout.splitlines() if line.strip()})


#: Seconds between a push the forge would not take and the one more try it is given.
PUSH_AGAIN = 5.0


def pushed_to(name: str, commit: str) -> tuple[str, bool]:
    """Push this commit to trunk on the forge. (what went wrong, trunk moved there in the meantime).

    **A push refused for no reason git names is tried once more.** A dropped connection, a ref the forge
    held locked for a moment, a five-hundred: none is about the slice, and each came back as *failed to push
    some refs*, a refusal no berth could fix. One project's QST18 had passed its gate, was refused
    that way once, and waited two days for a person to say *ask again*. So trunk is fetched: where it moved,
    that is the race `merge` already answers by gating again; where it did not, the push is made again, and
    only a second refusal is the answer — with every line the forge said, not the last one alone.
    """
    ref = f"{commit}:refs/heads/{name}"
    pushed = git("push", "origin", ref)
    if pushed.returncode == 0:
        return "", False
    if MOVED_UNDER.search(pushed.stderr or ""):
        return last_line(pushed), True
    before = git("rev-parse", "--verify", "--quiet", "origin/" + name).stdout.strip()
    time.sleep(PUSH_AGAIN)
    git("fetch", "--quiet", "origin", name)
    if before and git("rev-parse", "--verify", "--quiet", "origin/" + name).stdout.strip() != before:
        return last_line(pushed), True
    again = git("push", "origin", ref)
    if again.returncode == 0:
        return "", False
    said = " / ".join(line.strip() for line in (again.stderr or again.stdout or "").splitlines() if line.strip())
    return (f"{said or last_line(again)} (pushed twice, {PUSH_AGAIN:g}s apart, and refused both times)",
            bool(MOVED_UNDER.search(again.stderr or "")))


def advance(name: str, commit: str) -> tuple[str, str, bool]:
    """Move trunk to this commit. (what went wrong, what was done to the person's checkout, trunk moved).

    The third says the forge refused the push because trunk is no longer where the fetch found it — some
    other machine or person pushed in between. That is not a fault in the slice or in anything a person
    must decide, so `merge` reads it as *gate it again on the new trunk* rather than as a refusal.

    **Where there is a remote with trunk on it, trunk is the forge's, and it is pushed there.** A fetch moves
    `origin/<trunk>` and nothing else: the person's own local trunk moves only when somebody moves it, so a
    push alone left manda's checkout where it was last pulled while 493 commits landed on the forge, and the
    board drew that day-old project and the harbourmaster ran day-old scripts out of it (slipwai#166). So
    after the push the person's checkout is brought level where that is a fast-forward and nothing else
    (`level`): it is never reset, rebased or detached, and where git refuses, the note says so and why.

    A remote with no trunk on it yet — a repository made empty on the forge, which is what a board-given
    remote usually is — is given trunk by this push, and the local branch is moved as well so the two start
    equal: game-club-manager merged locally for a day with a remote nothing was ever pushed to, because only
    a remote that already had trunk was pushed to. With no remote there is only the local ref — and if the
    person's own checkout is sitting on trunk, moving the ref under it would leave their working tree looking
    like a mass deletion, so that case is a fast-forward in their checkout.

    **A person's uncommitted changes never stop the run.** For a long while they did: any edit on trunk
    refused the merge, the refusal was not one a berth could fix, and the fairway parked behind a slice that
    had already passed its gate — a whole voyage stopped by an `AGENTS.md` nobody had committed. Git's own
    fast-forward already refuses only where the merge would overwrite a changed file, so it is asked first.
    With no remote, the local ref *is* trunk, so where git does refuse, the checkout is detached exactly
    where it stands — working tree and index untouched — and the ref moves on without it: the person's work
    is all still there, and switching back to trunk is theirs to do when they have committed or stashed it.
    With a remote, trunk has already moved on the forge, so nothing is detached: the checkout stays as it is.
    """
    if git("rev-parse", "--verify", "--quiet", "origin/" + name).returncode == 0:
        fault, raced = pushed_to(name, commit)
        return (fault, "", raced) if fault else ("", level(name, commit), False)
    if has_origin():
        fault, raced = pushed_to(name, commit)
        if fault:
            return fault, "", raced
    head = git("symbolic-ref", "--quiet", "--short", "HEAD")
    if head.returncode == 0 and head.stdout.strip() == name:
        with kept_untracked(commit):
            moved = git("merge", "--ff-only", commit)
        if moved.returncode == 0:
            return "", "", False
        if not git("status", "--porcelain", "--untracked-files=no").stdout.strip():
            return last_line(moved), "", False  # clean, so the refusal is about the history and is git's
        detached = git("checkout", "--quiet", "--detach")
        if detached.returncode != 0:
            return last_line(detached), "", False
        note = (f"this checkout was on {name} with uncommitted changes the merge would overwrite, so it was "
                f"detached where it stood with those changes untouched, and {name} moved on without it. "
                f"Commit or stash them, then `git switch {name}`")
    else:
        note = ""
    moved = git("update-ref", f"refs/heads/{name}", commit)
    return ("" if moved.returncode == 0 else last_line(moved)), note, False


def stranded(name: str, against: str = "") -> list[str]:
    """The commits on the local trunk the forge's does not have, each `<short id> <subject>`: a person's own,
    made in this checkout. Nothing here pushes, resets or rebases them; they are named, so they are landed
    before a pull, a reset or a tidy throws them away — manda's D499, D500 and ADR 0027 sat here for a day
    while the fleet gave those numbers to other decisions on trunk."""
    against = against or f"refs/remotes/origin/{name}"
    if any(git("rev-parse", "--verify", "--quiet", ref).returncode != 0 for ref in (f"refs/heads/{name}", against)):
        return []
    found = git("log", "--format=%h %s", f"{against}..refs/heads/{name}")
    return [line.strip() for line in found.stdout.splitlines() if line.strip()] if found.returncode == 0 else []


def stranded_said(name: str, commits: list[str]) -> str:
    """What a person reads about their trunk's own commits, with how to land them."""
    listed = "; ".join(commits[:5]) + (f"; and {len(commits) - 5} more" if len(commits) > 5 else "")
    return (f"local {name} has {len(commits)} commit{'s' if len(commits) != 1 else ''} the forge's {name} does "
            f"not ({listed}), so it was not moved and they are where they were. Nothing pushes them: put them "
            f"on a branch and push it (`git branch keep-local {name}`, `git push origin keep-local`) and open a "
            f"pull request; never reset or rebase {name} over them")


class kept_untracked:  # noqa: N801 — read as a phrase: `with kept_untracked(commit):`
    """Untracked files the fast-forward to `commit` would bring in as tracked ones, kept byte for byte.

    The board writes feedback into this checkout and never commits it; a stage lands those same files on
    trunk on a branch of its own (`landing.py`). Git then refuses to fast-forward local trunk, even where
    the bytes are identical, because an untracked file would be overwritten — and the checkout sits behind
    for ever. So each such file is read, removed for the fast-forward, and written back exactly as it was:
    afterwards it is either unchanged, or a change to a tracked file that is still entirely the person's.
    Nothing is lost whichever way the merge goes; where it is refused, the files are put back as they were.
    """

    def __init__(self, commit: str) -> None:
        self.commit, self.held = commit, {}

    def __enter__(self) -> "kept_untracked":
        coming = set(git("diff", "--name-only", "HEAD", self.commit).stdout.split("\n"))
        loose = git("ls-files", "--others", "--exclude-standard", "-z").stdout.split("\0")
        for path in sorted(set(loose) & coming - {""}):
            where = ROOT / path
            if where.is_file() and not where.is_symlink():
                self.held[path] = where.read_bytes()
                where.unlink()
        return self

    def __exit__(self, *_: object) -> None:
        for path, data in self.held.items():
            where = ROOT / path
            where.parent.mkdir(parents=True, exist_ok=True)
            where.write_bytes(data)


def level(name: str, commit: str) -> str:
    """Bring the person's local trunk to the commit just pushed, where that is a fast-forward. What was not
    done and why, or `""` where it is level or was made so.

    The same rules as the no-remote path, less its detach. On trunk, git's own `merge --ff-only`, which
    refuses rather than overwrite an uncommitted change — and a refusal leaves the tree exactly as it is.
    On any other branch, the local trunk ref moves only as `git fetch origin main:main` would move it: a
    strict fast-forward, and never under a worktree that has it checked out. A local trunk with commits of
    its own is not an ancestor, so it is never moved off them; they are named instead (`stranded`).
    """
    here = git("rev-parse", "--verify", "--quiet", f"refs/heads/{name}")
    if here.returncode != 0 or here.stdout.strip() == commit:
        return ""
    if git("merge-base", "--is-ancestor", f"refs/heads/{name}", commit).returncode != 0:
        return stranded_said(name, stranded(name, commit))
    head = git("symbolic-ref", "--quiet", "--short", "HEAD")
    if head.returncode == 0 and head.stdout.strip() == name:
        with kept_untracked(commit):
            moved = git("merge", "--ff-only", "--quiet", commit)
        if moved.returncode == 0:
            return ""
        return (f"this checkout is on {name} and was left exactly where it stood, behind the forge's {name}: "
                f"git would not fast-forward it ({last_line(moved)}). Nothing in it was touched; commit or stash "
                f"what is uncommitted, then `git merge --ff-only origin/{name}`")
    moved = git("fetch", "--quiet", ".", f"{commit}:refs/heads/{name}")
    if moved.returncode == 0:
        return ""
    return (f"local {name} was left where it stood, behind the forge's {name}: git would not fast-forward it "
            f"({last_line(moved)}). `git fetch origin {name}:{name}` moves it once it can be")


#: Each of this directory's scripts this process has loaded, with a digest of what it read: what it is
#: running, which a merge that moves the checkout under it does not change (`scripts_moved`).
LOADED: dict[str, str] = {}
#: The scripts last said to have moved, so a long run says it once per change rather than once per merge.
SAID_MOVED: dict[str, str] = {}


def digest(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return ""


def scripts_loaded() -> dict[str, str]:
    """This directory's modules in this process, by file name, each with the digest of what is on disk now."""
    found: dict[str, str] = {}
    for module in list(sys.modules.values()):
        named = getattr(module, "__file__", None)
        if named and Path(named).resolve().parent == HERE:
            found[Path(named).name] = digest(Path(named).resolve())
    return found


LOADED.update(scripts_loaded())  # here, below every import of the module, so it is what this process holds


def scripts_moved() -> list[str]:
    """The scripts this process loaded that differ on disk now, by name: a merge moved them under it."""
    return sorted(name for name, was in LOADED.items() if digest(HERE / name) != was)


def at_start() -> list[str]:
    """What this process is running, said at start where it is not trunk's, each a line to print.

    The scripts it loaded are this checkout's, so where the checkout is behind the forge's trunk they are
    older than trunk's; and the local trunk's own commits nobody pushed are named, as each merge names them.
    """
    name = trunk()
    if git("rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{name}").returncode != 0:
        return []
    said: list[str] = []
    counted = git("rev-list", "--count", f"HEAD..refs/remotes/origin/{name}").stdout.strip()
    if counted.isdigit() and int(counted):
        said.append(f"this checkout is {counted} commit{'s' if counted != '1' else ''} behind the forge's {name}, "
                    f"so the scripts this harbourmaster runs are older than trunk's: `git pull --ff-only` here, "
                    f"then restart it")
    own = stranded(name)
    if own:
        said.append(stranded_said(name, own))
    return said


def after_merge() -> list[str]:
    """A script this process loaded that a merge has changed on disk since, said once per change: the merge
    moved the checkout and this process is still the old code. A restart on the person's word is the
    answer; nothing here reloads itself, since a harbourmaster swapping its code mid-merge is worse."""
    moved = {one: digest(HERE / one) for one in scripts_moved()}
    if not moved or moved == SAID_MOVED:
        return []
    SAID_MOVED.clear()
    SAID_MOVED.update(moved)
    return [f"the scripts this harbourmaster loaded have changed on disk since it started ({', '.join(moved)}), "
            f"so it is running older code than the checkout now holds. Restart it to run what is on disk"]


def last_line(done: subprocess.CompletedProcess[str]) -> str:
    """The sentence git ended on, which is the one that says what it refused."""
    said = (done.stderr or done.stdout).strip().splitlines()
    return said[-1] if said else f"git exited {done.returncode}"


HOOKS = ROOT / "scripts/extensions/hooks.py"


def fire(point: str, **given: str) -> None:
    """One hook point, which never costs the merge. The twin of `captain.fire`, and deliberately a second
    small copy rather than a shared import: these two processes are started separately, run on different
    machines in the general case, and a module one of them imported from the other would be a dependency
    between two things whose whole design is that neither waits on the other.

    `hooks.py` exits 0 whatever a hook did and this does not read its output, so an extension cannot change
    what the harbourmaster does next — which matters more here than anywhere, because what it does next is
    move trunk.
    """
    if not HOOKS.is_file():
        return
    argv = [sys.executable, str(HOOKS), point]
    for name, value in given.items():
        argv += [f"--{name}", value]
    subprocess.run(argv, cwd=ROOT, capture_output=True, text=True)


#: How often `refs/slipwai/merge` is tried again while another machine holds it. A merge is a rebase and a
#: whole `make verify`, so there is nothing to gain by asking faster than this.
MERGE_POLL = 5.0
#: Minutes to wait for the merge ref where `harbour.json` says nothing. `wait_bound`'s own default, because
#: it is the same question — how long a wait may last before it is a line somebody has to read.
DEFAULT_MERGE_WAIT = 60


def merge_wait() -> float:
    """Seconds this machine will wait for another machine's merge before saying so."""
    held = config().get("wait_bound")
    return (held if isinstance(held, int | float) and held > 0 else DEFAULT_MERGE_WAIT) * 60.0


def merge_lease() -> float:
    """Seconds the merge ref's holder may go without renewing it before another machine takes it over.

    **Half the wait, and derived rather than chosen**, for two reasons that pull opposite ways. Under the
    wait, because a waiting machine has to be able to take a dead holder's ref *before* its own wait runs
    out — a dead holder last renewed no later than the moment the waiter started, so a lease shorter than
    the wait always lapses inside it, and the waiter merges instead of refusing and parking a fairway for a
    person. And not much under it, because the holder's `since` is the holder's clock read by another
    machine's, and half an hour of slack makes any skew two machines plausibly have irrelevant.

    The length of a merge does not enter into it: `make verify` can outlast any lease worth having, so the
    holder renews while the gate runs (`gated`) and a live merge never lapses however long it takes.
    """
    return merge_wait() / 2


def renew_every() -> float:
    """How often the holder renews the merge ref while its gate runs: four times a lease, so one renewal
    lost to a forge that did not answer still leaves three before anybody could call it gone."""
    return merge_lease() / 4


def taken_over(found: claims.Claim) -> None:
    """Write that the merge ref was taken off another machine, straight into this machine's harbour log.

    Written now rather than with the pass's other lines, because what follows is a rebase and a whole gate,
    and a harbourmaster killed during it would otherwise have taken the ref and left nothing saying from
    whom. The line is this process's own — the one writer of this file is still the one writing it.
    """
    print(f"harbourmaster: took {claims.MERGE} over from {found.machine}, which last renewed it at "
          f"{found.since} and is past its lease", flush=True)
    append([logs.entry("merge-taken-over", harbour=True, **{"from": found.machine, "since": found.since})])


def take_the_merge() -> tuple[bool, str]:
    """Take `refs/slipwai/merge`, waiting while another machine has it. (taken, why not).

    Waiting *is* queueing: the loser of the race sits on the ref rather than refusing at once, because a
    merge is a rebase and a whole gate and the machine ahead will be some minutes.

    **A holder that has not renewed within `merge_lease` is taken over**, exactly as a fairway's claim is,
    and the harbour log says from whom. Until it was, a machine that took the ref and was killed before it
    could give it back stopped every other machine's merges for the wait bound and then parked the fairway
    that asked — a stop that needed a person on the dead machine to run `--release`, for a lock whose
    holder was provably gone. The bound is still there for the one case a lease cannot settle: a holder
    that keeps renewing and never finishes, which is a line a person has to read.
    """
    until = time.monotonic() + merge_wait()
    while True:
        taken = claims.take(ROOT, claims.MERGE, logs.machine(), lease=merge_lease())
        if taken.ours:
            if taken.took_over and taken.holder is not None:
                taken_over(taken.holder)
            return True, ""
        if time.monotonic() >= until:
            holder = taken.holder
            who = holder.machine if holder is not None else "another machine"
            since = f" since {holder.since}" if holder is not None else ""
            return False, (f"{who} has been merging{since} and still holds {claims.MERGE}, which is taken "
                           f"for one merge at a time so that two machines never rebase onto one trunk at "
                           f"once. It is still renewing the ref, so it is alive; if it is stuck, free it "
                           f"there with `python3 scripts/agents/claims.py --release {claims.MERGE}`")
        time.sleep(MERGE_POLL)


#: How a refusal begins where it is trunk that fails the gate and not the branch asked about.
TRUNK_FAILS = "trunk fails the full gate by itself"
#: Where the gate is run on trunk alone, beside the merge's own scratch worktree, and where what it found is
#: kept: the commit, why, and when. Kept for a while and not for ever, because a gate can fail by the clock.
TRUNK_SCRATCH = logs.run_dir(ROOT) / "merge-trunk"
TRUNK_GATE = logs.run_dir(ROOT) / "trunk-gate.json"
TRUNK_GATE_HOLDS = 6 * 3600


def trunk_gate() -> dict:
    """What the gate last said of trunk alone on this machine, where that is still worth believing: the commit
    it was run on, whether it passed, and why not. Nothing once it is older than `TRUNK_GATE_HOLDS`."""
    try:
        held = json.loads(TRUNK_GATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    fresh = isinstance(held, dict) and time.time() - float(held.get("at", 0)) < TRUNK_GATE_HOLDS
    return held if fresh else {}


def trunk_fails(onto: str) -> str:
    """Why trunk fails the project's gate with nothing rebased onto it, or `""` where it passes.

    Asked when a branch's gate has failed. A branch was always blamed for that. One project's trunk began to
    fail the day after its last merge — a test read the machine's date — while its CI, which had run the day
    before, still said green. Every branch queued after that was refused for a failure none of them had
    touched: four pieces of confirmed feedback used all their tries, and the sessions sent to mend each
    rightly changed nothing. Nothing had looked at trunk since its last push.

    One gate on trunk, in a worktree of its own, kept by commit so a queue of branches asks once."""
    commit = git("rev-parse", onto).stdout.strip() or onto
    known = trunk_gate()
    if known.get("commit") == commit:
        return str(known.get("why", ""))
    git("worktree", "remove", "--force", str(TRUNK_SCRATCH))
    made = git("worktree", "add", "--quiet", "--detach", str(TRUNK_SCRATCH), commit)
    if made.returncode != 0:
        return ""  # trunk could not be looked at: the branch is answered as it always was
    try:
        done = gated(TRUNK_SCRATCH)
    finally:
        git("worktree", "remove", "--force", str(TRUNK_SCRATCH))
    why = gate_said(done.stdout + done.stderr) if done.returncode != 0 else ""
    TRUNK_GATE.parent.mkdir(parents=True, exist_ok=True)
    TRUNK_GATE.write_text(json.dumps({"commit": commit, "why": why, "at": time.time()}), encoding="utf-8")
    if why:
        print(f"harbourmaster: trunk at {commit[:8]} fails the full gate by itself: {why[:300]}", flush=True)
    return why


def waiting_on_trunk() -> set[str]:
    """The queued branches already gated against the trunk that fails by itself, which are not gated again
    until trunk moves: each gate is a whole `make verify`, and the answer would be the same."""
    held = trunk_gate()
    same = held.get("why") and held.get("commit") == git("rev-parse", base()).stdout.strip()
    return {str(one) for one in held.get("waits") or []} if same else set()


def wait_on_trunk(branch: str) -> None:
    held = trunk_gate()
    if held:
        held["waits"] = sorted({*(held.get("waits") or []), branch})
        TRUNK_GATE.write_text(json.dumps(held), encoding="utf-8")


def gated(where: Path) -> subprocess.CompletedProcess[str]:
    """The project's gate in the scratch worktree, renewing the merge ref while it runs.

    The gate is the one part of a merge that can be long — a whole `make verify` — and while it runs this
    process writes nothing anywhere, so without a renewal a slow suite would look exactly like a dead
    machine and another harbourmaster would take the ref over mid-gate. `communicate` with a timeout is
    asked again after each renewal, which is what the standard library says to do with one that expired.
    """
    argv = gate()
    # UTF-8 whatever the platform's code page: a gate's words are a project's own, `check-ux-gates` prints an em
    # dash in every line it writes, and Windows decoding that as cp1252 took the harbourmaster down with no answer.
    with subprocess.Popen(argv, cwd=where, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, encoding="utf-8", errors="replace") as running:
        while True:
            try:
                out, err = running.communicate(timeout=renew_every())
                break
            except subprocess.TimeoutExpired:
                claims.renew(ROOT, claims.MERGE, logs.machine())
    return subprocess.CompletedProcess(argv, running.returncode, out, err)


def still_ours() -> bool:
    """Whether this machine still holds the merge ref, asked once the gate is over and before trunk moves.

    A renewal the forge never took, or a machine with a clock far enough out to think this one gone, can
    leave another harbourmaster holding the ref while this one finishes its gate. Moving trunk then would
    be the two-rebases-onto-one-trunk the ref exists to prevent, so this is asked rather than assumed.
    """
    found = claims.held_by(ROOT, claims.MERGE)
    return found is not None and found.machine == logs.machine()


#: Where an extension installs what Git ignores: a kit under `tools/`, a skill under `skills/`.
INSTALLED_UNDER = ("tools", "skills")


def furnish(where: Path) -> None:
    """Link into the scratch worktree what extensions installed under `tools/` or `skills/` and Git ignores.

    A worktree has the tracked tree and nothing else, and an extension's kit is ignored by Git on purpose
    (`tools/ux-gates/` is one), so the gate here reported it *not installed in this checkout* on every merge
    however well the berth was furnished. Linked rather than copied: the same install, read in place.

    `skills/` as well as `tools/`: an extension that is a skill (`skills/unslop/`, `skills/ui-ux-pro-max/`)
    is ignored the same way, and with only `tools/` linked its check found the skill *here in part* and
    refused every merge of a project that had elected one, while the same gate passed in the berth.
    """
    for folder in INSTALLED_UNDER:
        installs = ROOT / folder
        if not installs.is_dir():
            continue
        for installed in sorted(installs.iterdir()):
            target = where / folder / installed.name
            if target.exists() or git("check-ignore", "-q", f"{folder}/{installed.name}/").returncode != 0:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if sys.platform != "win32":
                target.symlink_to(installed, target_is_directory=installed.is_dir())
            elif installed.is_dir():  # a symlink there needs Developer Mode or an administrator; a junction does not
                import _winapi  # noqa: PLC0415 — Windows only

                _winapi.CreateJunction(str(installed), str(target))
            else:
                shutil.copy2(installed, target)


#: How many stops one rebase may make on files it can settle itself before it is left: one per commit at most.
APPEND_STOPS = 500


def record_woven(path: str) -> bool:
    """Resolve one conflicted record file in the scratch worktree — a feature's decisions, adversary log or
    benchmark overview — with trunk's changes and the replayed commit's both: rendered again from the
    feature's one-file-per-entry records where it keeps them (`conflicts.rendered`), else woven
    (`conflicts.woven`). False where it is not such a file, or the two changed the same lines."""
    if not conflicts.RECORDS.match(path):
        return False
    before, onto, commit = (git("show", f":{stage}:{path}", where=SCRATCH) for stage in (1, 2, 3))
    if any(one.returncode != 0 for one in (before, onto, commit)):
        return False
    if conflicts.rendered(SCRATCH, path, onto.stdout, commit.stdout):
        return True
    held = conflicts.woven(before.stdout, onto.stdout, commit.stdout)
    if held is None:
        return False
    try:
        (SCRATCH / path).write_text(held, encoding="utf-8", newline="")
    except OSError:
        return False
    return git("add", "--", path, where=SCRATCH).returncode == 0


#: The locks whose conflict this rebase answered with trunk's copy, and so owes a regeneration.
LOCKS_OWED: set[str] = set()


def lock_taken(path: str) -> bool:
    """Resolve one conflicted lock in the scratch worktree with trunk's copy, to be written again from the
    manifests once the rebase has ended (`lockfiles.py`). False where it is not a lock this can regenerate."""
    if not lockfiles.is_lock(path):
        return False
    if git("checkout", "--ours", "--", path, where=SCRATCH).returncode != 0 \
            or git("add", "--", path, where=SCRATCH).returncode != 0:
        return False
    LOCKS_OWED.add(path)
    return True


def locks_regenerated() -> str:
    """Write every lock this rebase took trunk's copy of again from the merged manifests, and commit what
    moved. Why one could not be written, or ""."""
    for path in sorted(LOCKS_OWED):
        if fault := lockfiles.regenerate(SCRATCH, path):
            return fault
        git("add", "--", path, where=SCRATCH)
    if LOCKS_OWED and git("diff", "--cached", "--quiet", where=SCRATCH).returncode != 0:
        made = git("commit", "--quiet", "--no-verify", "-m",
                   f"Write {', '.join(sorted(LOCKS_OWED))} again from the manifests as merged\n\n"
                   "Two slices each changed the lock; trunk's was taken in the rebase and the lock derived again.",
                   where=SCRATCH)
        if made.returncode != 0:
            return f"the regenerated lock could not be committed ({(made.stderr or made.stdout).strip()})"
    return ""


def appends_resolved(rebased: subprocess.CompletedProcess[str]) -> subprocess.CompletedProcess[str]:
    """A rebase carried on past every stop made only of record files and locks; any other stop, as it was,
    with whichever of its files this could settle already settled.

    Three of game-club-manager's merges were refused for `decisions.md` alone: two fairways had each added
    their decisions to the end of one file, the rebase stopped, and the slice was sent back to its berth to
    put its own entries after trunk's by hand and ask again — a session, a rebase and a gate each time, for
    a conflict with one possible answer. The gate still runs on what this makes.
    """
    for _ in range(APPEND_STOPS):
        if rebased.returncode == 0:
            return rebased
        paths = conflicting()
        if not paths or [path for path in paths if not (record_woven(path) or lock_taken(path))]:
            return rebased
        rebased = carried_on()
    return rebased


#: A project's checkout may have `rerere` on, and with `rerere.autoupdate` git stages a conflicted file from
#: a resolution somebody recorded once and still stops: no path is left unmerged, so nothing here could
#: name the conflict or settle it. manda's merges were refused for "files git did not name" that way, and
#: an old resolution of `decisions.md` was replayed where the file should have been woven.
NO_RERERE = ("-c", "rerere.enabled=false", "-c", "rerere.autoupdate=false")


def gate_said(output: str) -> str:
    """What a failed gate said, for the refusal: make's own last line, which names the target, and the
    lines the failing check wrote before it.

    The refusal carried make's line alone — `make[1]: *** [check-decisions] Error 1` — and a slice told
    that knows which check failed and nothing of why. manda's S91 and S95 each spent their attempts and
    parked on a check that had named the decision and the missing field.
    """
    said = [line.strip() for line in output.splitlines() if line.strip()]
    if not said:
        return "no output"
    own = [line for line in said if not re.match(r"make(\[\d+\])?: ", line) and not GATE_NOISE.search(line)]
    own = own[-GATE_LINES:]
    words = " | ".join(own)[-GATE_WORDS:]
    # The first of make's own lines names the target that failed; the last names whichever called it.
    failed = next((line for line in said if re.match(r"make(\[\d+\])?: \*\*\* ", line)), said[-1])
    return failed if not own else words if failed in own else f"{failed} — it said: {words}"


#: What a gate prints around a failure that says nothing of it: a package manager's account of its own exit,
#: a rule of dashes, a test runner's tally of the checks that passed, a warning. manda's refusals for a
#: failed `test` were eight lines of `npm error` and none of the test.
GATE_NOISE = re.compile(r"^(npm (error|ERR!)|[\W_]{6,}(\[\d+/\d+\][\W_]*)?$|Ran \d+ tests? in |OK$|\.+$|ELIFECYCLE)"
                        r"|\bwarning: ", re.IGNORECASE)
#: How much of a failed check's own output a refusal carries.
GATE_LINES, GATE_WORDS = 8, 1500


def carried_on() -> subprocess.CompletedProcess[str]:
    """The rebase in the scratch worktree, on from a stop whose files are all staged. A commit left with
    nothing in it — trunk's copy of a lock taken, an entry trunk already held — is skipped, not continued."""
    emptied = git("diff", "--cached", "--quiet", where=SCRATCH).returncode == 0
    return git(*NO_RERERE, "rebase", "--skip", where=SCRATCH) if emptied else \
        git(*NO_RERERE, "-c", "core.editor=true", "rebase", "--continue", where=SCRATCH)


#: The files the mender settled a conflict in at the merge in hand: what a failed gate is its to answer for.
SETTLED: set[str] = set()


def resolved_kept(branch: str, onto: str) -> None:
    """A branch that merged trunk and settled the conflicts itself, replayed without its merge commits and
    left with the tree it was gated on. Nothing where it holds no merge, which is every branch that rebased.

    A rebase drops merge commits, and with them whatever was resolved in one. One project's QST2
    had merged trunk into its branch, resolved the composition root by hand and passed its gate there; the
    harbourmaster replayed its 39 commits, the same conflicts came back, the mender settled them another way,
    lint failed on what it left, and the slice was sent back three times to a branch with nothing wrong on
    it. So the commits are replayed onto the trunk the branch last merged, each stop answered with the
    branch's own copy of the file, and one commit after them gives whatever still differs. The ordinary
    rebase onto today's trunk follows, and has only what trunk did since to meet.

    Anything that does not go as written puts the scratch worktree back at the branch's head, and the
    merge carries on as it always did.
    """
    held = git("rev-list", "--merges", "--count", f"{onto}..HEAD", where=SCRATCH).stdout.strip()
    if not held.isdigit() or int(held) == 0:
        return
    tip = git("rev-parse", "HEAD", where=SCRATCH).stdout.strip()
    under = git("merge-base", "HEAD", onto, where=SCRATCH).stdout.strip()
    commits = git("rev-list", "--count", f"{under}..{tip}", where=SCRATCH).stdout.strip()
    if not tip or not under or not commits.isdigit():
        return

    def as_it_was() -> None:
        git("rebase", "--abort", where=SCRATCH)
        git("reset", "--quiet", "--hard", tip, where=SCRATCH)

    replayed = git(*NO_RERERE, "rebase", under, where=SCRATCH)
    for _ in range(int(commits) + 1):
        if replayed.returncode == 0:
            break
        paths = conflicting()
        if not paths:
            break
        for path in paths:
            there = git("cat-file", "-e", f"{tip}:{path}", where=SCRATCH).returncode == 0
            taken = git("checkout", tip, "--", path, where=SCRATCH) if there else \
                git("rm", "--quiet", "--force", "--ignore-unmatch", "--", path, where=SCRATCH)
            if taken.returncode != 0:
                return as_it_was()
        replayed = carried_on()
    if replayed.returncode != 0:
        return as_it_was()
    if git("diff", "--quiet", tip, "HEAD", where=SCRATCH).returncode != 0:
        made = git("read-tree", "--reset", "-u", tip, where=SCRATCH)
        if made.returncode == 0:
            made = git("commit", "--quiet", "--no-verify", "-m",
                       f"{branch}: as it resolved its merge of trunk, at {tip[:8]}\n\n"
                       "The branch merged trunk and settled the conflicts itself. Replayed without its merge "
                       "commits, it is given the tree it was gated on.", where=SCRATCH)
        if made.returncode != 0:
            return as_it_was()
    print(f"harbourmaster: {branch} had merged trunk itself; replayed without its merge commits and kept as it "
          f"resolved them, at {tip[:8]}", flush=True)
    return None


def gate_mended(branch: str, onto: str, said: str) -> bool:
    """The mender sent once more to the files it settled, with what the gate said of them, and its answer
    committed. Whether there is something new for the gate to run on.

    The mender is held to leaving no conflict marker, and that is not the same as leaving a file the gate
    takes: QST2's composition root came back with its imports out of order, which lint refuses and nothing
    had run. The slice cannot answer for a file it never wrote that way, so the mender is asked first.
    """
    paths = sorted(SETTLED)
    if not paths or not conflicts.wanted(branch):
        return False
    named = {"job": conflicts.CONFLICT, "commit": "", "attempt": 1, "branch": branch}
    append([logs.entry("mend", harbour=True, paths=paths, gate=said[:300], **named)])
    why = conflicts.settle(SCRATCH, paths, branch, onto,
                           beat=lambda: claims.renew(ROOT, claims.MERGE, logs.machine()), every=renew_every(),
                           gate=said)
    moved = not why and git("diff", "--cached", "--quiet", where=SCRATCH).returncode != 0
    if not why and not moved:
        why = "it changed nothing in them"
    if not why:
        made = git("commit", "--quiet", "--no-verify", "-m",
                   f"Settle {', '.join(paths)} again, as the gate asks\n\n"
                   f"The mender settled a conflict in them at the merge of {branch} and the gate failed on "
                   f"what it left.", where=SCRATCH)
        if made.returncode != 0:
            why = f"what it left could not be committed ({(made.stderr or made.stdout).strip()})"
    append([logs.entry("mend-failed", harbour=True, why=why, **named) if why
            else logs.entry("mended", harbour=True, red="", **named)])
    return not why


def mender_settled(rebased: subprocess.CompletedProcess[str], branch: str,
                   onto: str) -> tuple[subprocess.CompletedProcess[str], str]:
    """A rebase stopped on a conflict nothing mechanical answers, given to the mender where it stopped
    (`conflicts.settle`) and carried on. The rebase as it now stands, and why the mender did not settle it.

    Each session is a `mend` line and its outcome, job `conflict`, written as it happens: a merge is long
    and a harbourmaster killed in the middle of one should have said what it had started.
    """
    why = ""
    for stop in range(conflicts.STOPS):
        paths = conflicting() if rebased.returncode != 0 else []
        if not paths or not conflicts.wanted(branch):
            break
        named = {"job": conflicts.CONFLICT, "commit": "", "attempt": stop + 1, "branch": branch}
        append([logs.entry("mend", harbour=True, paths=paths, **named)])
        why = conflicts.settle(SCRATCH, paths, branch, onto,
                               beat=lambda: claims.renew(ROOT, claims.MERGE, logs.machine()), every=renew_every())
        append([logs.entry("mend-failed", harbour=True, why=why, **named) if why
                else logs.entry("mended", harbour=True, red="", **named)])
        if why:
            break
        SETTLED.update(paths)
        rebased = appends_resolved(carried_on())
    else:
        if rebased.returncode != 0:
            why = f"it settled {conflicts.STOPS} stops and the rebase stopped again, which is all one merge is given"
    return rebased, why


#: What the merge in hand did with its slice's hand-back patches: those it applied on the rebased slice,
#: and those it left for a person with why. Read by `answer` onto the `granted` line.
HANDED_BACK: dict[str, list[str]] = {"landed": [], "withheld": []}


def handbacks_applied(branch: str, onto: str) -> str:
    """Apply the hand-back patches the slice carries (`mender.HANDBACK`) on it, rebased in the scratch tree,
    and commit them there, so the one full gate that follows runs over both. Why the merge is refused, or "".

    A patch that touches a gate or the cloud is not applied, and the merge goes on without it: it is a
    person's, as a need for one always was, and the `granted` line names it. A patch already on trunk —
    the same change landed another way — is passed over. One that will not apply is refused with the
    slice, because the slice's change and its hand-back are one change.
    """
    HANDED_BACK["landed"], HANDED_BACK["withheld"] = [], []
    slice_id = branch.removeprefix(BRANCH.format(slice=""))
    if slice_id == branch:
        return ""
    reasons: list[str] = []
    for patch in mender.handback_patches(SCRATCH, slice_id):
        name = patch.relative_to(SCRATCH).as_posix()
        text = patch.read_text(encoding="utf-8", errors="replace")
        why = mender.withheld(mender.patched_paths(text)) or mender.model_patch_refusal(text, in_code)
        if why:
            HANDED_BACK["withheld"].append(f"{name}: {why}")
            continue
        # The patch as committed, against the index — never either one as checked out. A Windows checkout with
        # `core.autocrlf` writes both the patch and the files it changes with CRLF, while what git holds, and
        # what `git diff` wrote, is LF; applying the working-tree copies would refuse every hand-back there.
        blob = subprocess.run(["git", "show", f"HEAD:{name}"], cwd=SCRATCH, capture_output=True, check=False).stdout

        def apply(*flags: str, blob: bytes = blob) -> subprocess.CompletedProcess[bytes]:
            return subprocess.run(["git", "apply", "--cached", *flags, "-"], cwd=SCRATCH, input=blob,
                                  capture_output=True, check=False)

        if apply("--check", "--reverse").returncode == 0:
            continue  # already there: trunk or the slice holds this change
        applied = apply("--whitespace=nowarn")
        if applied.returncode != 0:
            git("reset", "--quiet", "--hard", "HEAD", where=SCRATCH)  # drop what an earlier patch staged
            said = (applied.stderr or applied.stdout).decode("utf-8", "replace").strip().splitlines()
            return (f"{branch}'s hand-back {name} does not apply on it rebased onto {onto} "
                    f"({said[-1] if said else 'git apply refused it'}). Nothing is half-done; write the patch "
                    f"again against the rebased slice in your berth (`git diff > {name}` after making the "
                    f"change there) and ask again")
        HANDED_BACK["landed"].append(name)
        reasons.append(f"- {name}: {mender.reason_of(text) or 'no reason given'}")
    if not HANDED_BACK["landed"]:
        return ""
    made = git("commit", "--quiet", "--no-verify", "-m",
               f"{slice_id}: land the hand-backs it carried, with its merge\n\n"
               f"Applied on the slice rebased onto trunk and gated with it, because each needs the slice's own "
               f"code.\n\n" + "\n".join(reasons), where=SCRATCH)
    if made.returncode != 0:
        git("reset", "--quiet", "--hard", "HEAD", where=SCRATCH)
        return f"{branch}'s hand-backs applied and could not be committed ({(made.stderr or made.stdout).strip()})"
    # The patches went into the index alone; the gate runs on the working tree, so bring it to the commit.
    git("reset", "--quiet", "--hard", "HEAD", where=SCRATCH)
    return ""


def in_code(name: str) -> bool:
    """Whether the rebased slice in the scratch tree names this outside the model and the specs: what a
    hand-back to the model may bring it in line with, rather than decide."""
    return git("grep", "-q", "-F", "-e", name, "HEAD", "--", ".", ":(exclude)specs", ":(exclude)docs/event-model",
               ":(exclude,glob)**/docs/event-model/**", where=SCRATCH).returncode == 0


def careen_carried(where: Path, onto: str, fairway: str, branch: str) -> str:
    """Carry the rows of every capability `stowed.md` this merge brings in into the fairway's careen, and commit
    them on the rebased branch before the gate. Why that could not be done, or "" — also where there was
    nothing to carry, which is most merges.

    The careen is shared by every slice of a stream, so no slice may write it (`check-slice-scope`): each
    stows into its capability's own record, and this is the one writer that carries the rows across — a
    file operation, never a session, one merge at a time under the merge ref. On the rebased branch, so the
    gate runs on what trunk will hold and trunk moves once. A row already in the careen is not added again,
    so a record every slice of a capability carries adds only what is new, and a merge asked again after a
    refusal adds nothing twice. The careen file is made where the fairway had none.
    """
    if careen is None or not fairway:
        return ""
    changed = git("diff", "--name-only", onto, "HEAD", where=where)
    records = sorted(path for path in changed.stdout.splitlines() if careen.STOWED.match(path.strip()))
    if not records:
        return ""
    target = where / careen.careen_path(fairway)
    try:
        text = target.read_text(encoding="utf-8") if target.is_file() else ""
        added = 0
        for path in records:
            record = where / path
            if not record.is_file():  # the merge deleted it: nothing to carry
                continue
            capability = careen.STOWED.match(path).group("capability")  # type: ignore[union-attr]
            text, more = careen.appended(text, fairway, capability, careen.rows(record.read_text(encoding="utf-8")))
            added += more
        if not added:
            return ""
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="")
    except (OSError, UnicodeDecodeError) as fault:
        return f"{careen.careen_path(fairway)} could not be written ({fault})"
    if git("add", "--", careen.careen_path(fairway), where=where).returncode != 0:
        return f"{careen.careen_path(fairway)} could not be staged"
    made = git("commit", "--quiet", "--no-verify", "-m",
               f"Carry {branch}'s stowed rows into the {fairway} careen\n\n"
               f"{added} row(s) from {', '.join(records)}, appended by the harbourmaster, the careen's one writer.",
               where=where)
    if made.returncode != 0:
        return f"the careen could not be committed ({(made.stderr or made.stdout).strip()})"
    print(f"harbourmaster: {added} stowed row(s) carried into {careen.careen_path(fairway)}", flush=True)
    return ""


#: How a berth settles a conflict so that it stays settled: said on every refusal a conflict is behind.
MERGE_IT = ("Merging trunk into the branch there and resolving it in that merge is enough, with no history "
            "rewritten: a branch that has merged trunk lands as it resolved it")


def land(branch: str, spent: dict[str, int], fairway: str = "") -> tuple[str, str, bool, str, bool]:
    """One fetch, rebase, gate and advance of this branch. `merge`'s answer, plus whether trunk moved.

    The last says the push lost a race to trunk and nothing else went wrong, which is the one outcome
    `merge` answers by doing this again. Its own scratch worktree each time, removed whichever way it ends.
    """
    git("fetch", "--quiet", "origin", trunk())
    onto = base()
    LANDED_ONTO["commit"] = git("rev-parse", onto).stdout.strip()
    git("worktree", "remove", "--force", str(SCRATCH))  # a worktree left by a run that was killed
    SCRATCH.parent.mkdir(parents=True, exist_ok=True)
    made = git("worktree", "add", "--quiet", "--detach", str(SCRATCH), branch)
    if made.returncode != 0:
        return "", f"a worktree for {branch} could not be made ({(made.stderr or made.stdout).strip()})", \
            False, "", False
    furnish(SCRATCH)
    try:
        LOCKS_OWED.clear()
        SETTLED.clear()
        resolved_kept(branch, onto)
        rebased, unsettled = mender_settled(appends_resolved(git(*NO_RERERE, "rebase", onto, where=SCRATCH)), branch, onto)
        if rebased.returncode == 0 and (fault := locks_regenerated()):
            return "", (f"{branch} and {onto} each changed a lock, and {fault}. Nothing is half-done; rebase in "
                        f"your own berth, write the lock again there, and ask again"), True, "", False
        if rebased.returncode == 0 and (fault := careen_carried(SCRATCH, onto, fairway, branch)):
            return "", (f"{branch} stowed rows the careen could not be given: {fault}. Nothing is half-done and "
                        f"trunk was not moved; a person looks at the careen"), False, "", False
        if rebased.returncode != 0:
            paths = conflicting()
            git("rebase", "--abort", where=SCRATCH)
            # Where git names no file it did not stop on a conflict, and its own last line is the reason.
            said = [line for line in (rebased.stderr or rebased.stdout or "").splitlines() if line.strip()]
            unnamed = f"files git did not name ({said[-1].strip()})" if said else "files git did not name"
            tried = f" The mender was sent first and did not settle it: {unsettled}." if unsettled else ""
            return "", (f"{branch} conflicts with {onto} in {', '.join(paths) or unnamed}.{tried} "
                        f"The rebase was aborted, so nothing is half-done; resolve it in your own berth and "
                        f"ask again. {MERGE_IT}"), True, "", False
        if fault := handbacks_applied(branch, onto):
            return "", fault, True, "", False
        carrying = (f" with its hand-backs {', '.join(HANDED_BACK['landed'])} applied, so neither lands"
                    if HANDED_BACK["landed"] else "")
        started = time.monotonic()
        done = gated(SCRATCH)
        if done.returncode != 0 and gate_mended(branch, onto, gate_said(done.stdout + done.stderr)):
            done = gated(SCRATCH)
        spent["gate_s"] = spent.get("gate_s", 0) + round(time.monotonic() - started)
        if done.returncode != 0 and (theirs := trunk_fails(onto)):
            # Not the branch's failure: trunk fails this gate with nothing rebased onto it. The branch is not
            # judged, nothing is counted against it, and trunk is red until something lands that mends it.
            return "", f"{TRUNK_FAILS}, so {branch} was not judged: {theirs}", True, "", False
        if done.returncode != 0:
            # Said where the mender had a hand in the tree, because the branch may pass this gate as it is
            # and a slice told only that the gate failed looks for a fault it does not have.
            mended = (f". The mender settled a conflict in {', '.join(sorted(SETTLED))} at this merge, so the "
                      f"failure may be in what it left and not on the branch. {MERGE_IT}") if SETTLED else ""
            return "", (f"the full gate failed on {branch} rebased onto {onto}{carrying}: "
                        f"{gate_said(done.stdout + done.stderr)}{mended}"), True, "", False
        skipped = [line.strip() for line in (done.stdout + done.stderr).splitlines() if SKIPPED in line]
        if skipped:
            # `resolve` true: what the gate could not find is installed on this machine, by the berth or a
            # person, and asked again — recap's was Playwright, added in one line.
            return "", (f"the full gate exited 0 on {branch} rebased onto {onto} only because part of it did not "
                        f"run: {skipped[0]}. A skipped gate has not passed; install what it says it could not "
                        f"find on this machine and ask again"), True, "", False
        if not still_ours():
            # `resolve` true, because nothing is wrong with the slice and nothing needs a person: the next
            # ask queues behind whoever has the ref now and gates again on the trunk they leave.
            return "", (f"{branch} passed the gate and {claims.MERGE} was taken over by another machine "
                        f"before trunk was moved, so trunk was left alone; ask again"), True, "", False
        commit = git("rev-parse", "HEAD", where=SCRATCH).stdout.strip()
        fault, note, raced = advance(trunk(), commit)
        if fault:
            return "", f"{branch} passed the gate and trunk could not be moved: {fault}", False, "", raced
        return commit, "", False, note, False
    finally:
        git("worktree", "remove", "--force", str(SCRATCH))


def merge(slice_id: str, spent: dict[str, int] | None = None, fairway: str = "") -> tuple[str, str, bool, str]:
    """Rebase this slice onto trunk, gate it there, and advance trunk.

    `(commit, "", False, note)` where it landed — the note saying what was done to the person's checkout to
    land it, or why it was not brought level with trunk (`level`), if anything — or `("", why not, whether a berth can fix it, "")`. That flag is
    what tells a captain whether to go back into its berth and try again or to stop and park: a conflict and
    a failed gate are work on code, and a missing branch or an unmovable trunk are not.

    Everything happens in a scratch worktree made for this merge and removed afterwards either way, so a
    failure leaves no half-rebased branch anywhere a captain or a person is working.

    **A push that lost the race to trunk is done again, not refused.** Between the fetch and the push some
    other machine or person can push to trunk, and the forge then refuses ours as not a fast-forward. For a
    long while that came back as a refusal no berth could fix, and the fairway parked behind a slice that
    had passed its gate. Now it is fetched, rebased and gated again on the trunk that won, `PUSH_RACES`
    times, all under the one hold of the merge ref — and a trunk that outruns every one of them is refused
    as something asking again can fix, because it is.

    `spent` is filled with the whole seconds each part took, as far as this merge got: `lock_s` waiting on
    `refs/slipwai/merge` and `gate_s` running the gate. They are what says whether integration is slow
    because the harbour queues or because the gate is long, which nothing could answer from the logs before.
    """
    return merge_branch(BRANCH.format(slice=slice_id), spent, fairway)


def merge_branch(branch: str, spent: dict[str, int] | None = None,
                 fairway: str = "") -> tuple[str, str, bool, str]:
    """`merge`, for any branch: a slice's, or the trunk mender's. `fairway` is whose careen what the branch
    stowed is carried into; the mender's names none, and stows nothing."""
    spent = {} if spent is None else spent
    if git("rev-parse", "--verify", "--quiet", branch).returncode != 0:
        return "", f"there is no branch {branch} to merge", False, ""
    # A rebase that replays a commit writes one, and writing one needs a committer. Asked before the
    # worktree is made rather than read out of a failed rebase: git's own answer there is nine lines of
    # advice about `--global`, inside a refusal that has already said something else went wrong.
    if git("var", "GIT_COMMITTER_IDENT").returncode != 0:
        return "", ("this repository has no `user.name` and `user.email`, and a rebase writes commits. "
                    "`git config user.email you@example.com` here, or set one globally"), False, ""
    # Taken before the fetch, because `base()` is read after it and the whole point is that trunk does not
    # move between the gate and the advance. Released in the `finally` below, whichever way this ends.
    asked = time.monotonic()
    held, why = take_the_merge()
    spent["lock_s"] = round(time.monotonic() - asked)
    if not held:
        return "", why, False, ""
    try:
        for race in range(PUSH_RACES + 1):
            commit, fault, resolvable, note, raced = land(branch, spent, fairway)
            if not raced:
                return commit, fault, resolvable, note
            print(f"harbourmaster: trunk moved on the forge while {branch} was gated "
                  f"({race + 1} of {PUSH_RACES + 1}); gating it again on the new trunk", flush=True)
        return "", (f"{branch} passed the gate {PUSH_RACES + 1} times and each time trunk moved on the forge "
                    f"before it could be pushed. Nothing is wrong with the slice; ask again once trunk is "
                    f"quieter"), True, ""
    finally:
        # Given back the moment this merge is over, or the first merge of a run would be the last one any
        # machine ever did.
        claims.release(ROOT, claims.MERGE, logs.machine())


def ci_command(trunk_name: str) -> tuple[list[str], str]:
    """What is run to ask the forge about trunk, or ([], why nothing can be).

    `gh` by default, which is GitHub's own client and already holds a credential — this process is the one
    thing in a harbour that may hold one, and a second way of authenticating would be a second thing to
    leak. `harbour.json`'s `ci` replaces the argv for a harbour on another forge, with `{trunk}` and
    `{limit}` filled in; `"ci": "off"` says do not ask, which reads *unverified* and never *green*.

    Whatever runs has to print what `gh run list --json status,conclusion,headSha,workflowName,url`
    prints: a JSON list of runs. That is a shape, not a vendor — a dozen lines of any forge's API answer
    it, and a forge that cannot is one this says it could not verify rather than guessing about.
    """
    named = config().get("ci")
    if named == "off":
        return [], "`harbour.json` says `ci: off`, so trunk's CI is not read here"
    if isinstance(named, list) and named:
        return [str(word).replace("{trunk}", trunk_name).replace("{limit}", str(RUNS_READ))
                for word in named], ""
    # Phase 26: the forge `project.json` names is asked through the project's own `scripts/forge.py`, and a
    # remote on a host that is not GitHub, with no forge chosen, is never asked with `gh`. `"ci": "gh"`
    # keeps `gh` whatever `project.json` says, for a person who wants it.
    if named != "gh" and forge_ci is not None:
        if forge_ci.script(ROOT) is not None:
            return forge_ci.argv("ci-runs", "--branch", trunk_name, "--limit", str(RUNS_READ)), ""
        if host := forge_ci.unforged(ROOT):
            return [], forge_ci.no_forge(host)
    if not shutil.which("gh"):
        return [], "`gh` is not on PATH, so trunk's CI cannot be read here; `harbour.json`'s `ci` takes a " \
                   "command for another forge, and `ci: off` says not to ask"
    return ["gh", "run", "list", "--branch", trunk_name, "--limit", str(RUNS_READ), "--json",
            "status,conclusion,headSha,workflowName,url"], ""


def forge_runs(trunk_name: str) -> tuple[list[dict], str]:
    """Trunk's recent CI runs as the forge reports them, or ([], why they could not be read)."""
    argv, fault = ci_command(trunk_name)
    if fault:
        return [], fault
    done = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        said = (done.stderr or done.stdout).strip().splitlines()
        return [], f"the forge could not be asked ({said[-1] if said else 'gh failed'})"
    try:
        found = json.loads(done.stdout or "[]")
    except ValueError:
        return [], "the forge's answer was not JSON"
    return (found, "") if isinstance(found, list) else ([], "the forge's answer was not a list of runs")


def trunk_ci(trunk_name: str) -> tuple[str, dict]:
    """What trunk's CI says: ("green"|"red"|"unverified", what it says).

    Every *completed* run of the newest commit that has one, and all of them have to be green for trunk to
    be. One workflow passing while another fails is a red trunk, and reading only the first would call it
    green — which is the whole failure this is here to stop.
    """
    runs, fault = forge_runs(trunk_name)
    if fault:
        # `ci: off` is a person's word that this harbour has no CI, and is merged on as before. Anything else
        # that could not be asked — no remote, `gh` missing or refused — is a forge nobody has looked at.
        return ("unverified" if config().get("ci") == "off" else "unasked"), {"why": fault}
    done = [one for one in runs if one.get("status") == "completed"]
    if not done:
        return "unverified", {"why": f"no CI run of {trunk_name} has finished yet"}
    commit = str(done[0].get("headSha", ""))
    mine = [one for one in done if str(one.get("headSha", "")) == commit]
    failed = [one for one in mine if str(one.get("conclusion", "")) in RED]
    if failed:
        return "red", {"commit": commit,
                       "job": ", ".join(sorted({str(one.get("workflowName", "?")) for one in failed})),
                       "url": str(failed[0].get("url", "")),
                       "why": f"trunk is red at {commit[:8]}"}
    if all(str(one.get("conclusion", "")) in GREEN for one in mine):
        return "green", {"commit": commit}
    return "unverified", {"why": f"no run of {commit[:8]} reached a verdict this reader knows"}


def broke_it(commit: str) -> dict[str, str]:
    """The merge that made that commit — `fairway`, `slice` and, where the grant says it, `onto` — or {}.

    **This process's own `granted` line first**, written the moment it pushed. The captain's `merged` line
    is written later, after anything the slice still does once it is granted: game-club-manager's CL1 was
    granted at 13:48:55, trunk went red at 13:49:22, and CL1's `merged` arrived at 14:06, so a reader of
    `merged` alone found nobody and parked a red trunk for a person that this process had made itself.
    `merged` is still read, for a log older than the grant's `commit` field. Nothing in either is a direct
    push or a red older than any merge, which the mender mends forward and never reverts.
    """
    for entry in reversed(harbour_entries()):
        if entry.kind == "granted" and str(entry.fields.get("commit", "")).startswith(commit[:8]) \
                and entry.fields.get("slice"):
            found = {"fairway": str(entry.fields.get("fairway", "")), "slice": str(entry.fields["slice"])}
            return {**found, "onto": str(entry.fields["onto"])} if entry.fields.get("onto") else found
    for path in deck_logs():
        try:
            found_lines = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeDecodeError, logs.Unreadable):
            continue
        for entry in found_lines:
            if entry.kind == "merged" and str(entry.fields.get("commit", "")).startswith(commit[:8]):
                return {"fairway": str(entry.fields.get("fairway", "")), "slice": str(entry.fields.get("slice", ""))}
    return {}


def reverting(commit: str) -> list[str]:
    """What the merge that made `commit` touched, which a revert of it may touch too. Only where the grant
    says what it landed on: without that, which commits were the merge's is a guess, and nothing is allowed."""
    onto = broke_it(commit).get("onto", "") if commit else ""
    if not onto:
        return []
    return [line for line in git("diff", "--name-only", onto, commit).stdout.splitlines() if line]


def carry_more_work() -> None:
    """Start the model and the chart for feedback a person confirmed about merged work (`more_work.py`), where
    one is waiting and none is being carried. Never the pass's failure: what it could not start is said."""
    try:
        import more_work  # noqa: PLC0415 — beside this script; a toolkit from before it has none
        said = more_work.start()
    except Exception as fault:  # noqa: BLE001 — feedback's work must not stop a merge
        said = f"more work could not be started: {fault}"
    if said:
        print(f"harbourmaster: {said}", flush=True)


def repair_landings() -> None:
    """Start the mend of a stage's branch trunk's gate refused (`landing_repair.py`), where one is waiting and
    none is under way. Never the pass's failure: what it could not start is said."""
    try:
        import landing_repair  # noqa: PLC0415 — beside this script; a toolkit from before it has none
        said = landing_repair.start()
    except Exception as fault:  # noqa: BLE001 — a mend that cannot start must not stop a merge
        said = f"a refused branch's mend could not be started: {fault}"
    if said:
        print(f"harbourmaster: {said}", flush=True)


def mend_land(branch: str) -> tuple[str, str]:
    """Land the mender's branch: the same rebase, gate and advance as a slice's. (trunk now, why not)."""
    commit, fault, _resolvable, note = merge_branch(branch)
    if note:  # the same warning a slice's merge carries on its `granted` line; this landing has no line of its own
        print(f"harbourmaster: {note}", flush=True)
    return commit, fault


def mending() -> bool:
    """Whether a red trunk is the mender's to fix. `"mender": "off"` parks it for a person instead."""
    return config().get("mender") != "off"


def last_trunk_word() -> str:
    """What the harbour log last said about trunk, so a state is written once and not every pass."""
    for entry in reversed(harbour_entries()):
        if entry.kind in ("trunk-red", "trunk-green"):
            return entry.kind
    return ""


def watch_trunk() -> tuple[str, list[logs.Entry], str, dict]:
    """Read trunk's CI and say what the harbour log owes. (the verdict, the lines to write, why where it is not
    green — which a merge refused on `unasked` names, so the person reads what to fix rather than a word).

    Written once per change of state rather than every pass: a board that said `trunk-red` fifteen times a
    minute is one nobody reads, and the fifteenth says nothing the first did not.
    """
    verdict, said = trunk_ci(trunk())
    # Trunk that fails the gate here is red whatever its CI last said: that verdict is of the day it was
    # pushed, and a gate can start failing with no push at all. Until trunk moves, which is what a mend does.
    here = trunk_gate()
    if here.get("why") and here.get("commit") == git("rev-parse", base()).stdout.strip():
        verdict, said = "red", {"commit": here["commit"], "job": "the full gate, run on this machine", "url": "",
                                "why": f"trunk fails the full gate by itself: {here['why']}", "gate": here["why"]}
    why = str(said.get("why", ""))
    was = last_trunk_word()
    if verdict == "red" and was != "trunk-red":
        lines = [logs.entry("trunk-red", harbour=True, commit=str(said.get("commit", "")),
                            job=str(said.get("job", "")), why=str(said.get("why", "")))]
        if not mending():
            lines.append(logs.entry("park", harbour=True, fairway="",
                                    why=f"trunk is red at {str(said.get('commit', ''))[:8]} "
                                        f"({said.get('job', 'a job')}) and `harbour.json` says `mender: off`, "
                                        f"so nothing here is sent to fix it. A person decides what happens; "
                                        f"no merge is granted until trunk is green"))
        return verdict, lines, why, said
    if verdict == "green" and was == "trunk-red":
        return verdict, [logs.entry("trunk-green", harbour=True, commit=str(said.get("commit", "")))], why, said
    return verdict, [], why, said


def never(detail: str) -> str | None:
    """Why this request is one the harbourmaster will never do, or None."""
    for pattern, why in NEVER:
        if re.search(pattern, detail):
            return why
    return None


def slice_asked(entry: logs.Entry) -> str:
    """Which slice a merge request is about: the field where there is one, else the id it was given.

    The id is `merge-<slice>` and has been since the captain first wrote one, so an older log still answers.
    The field is what a reader should use, because an id is a name and names get reformatted.
    """
    named = entry.fields.get("slice")
    if isinstance(named, str) and named:
        return named
    given = str(entry.fields.get("id", ""))
    # Only where the id really is one of ours. An id of some other shape names nothing, and treating it as
    # a slice would have this merge a branch whose name came from a string that was never about a branch.
    return given.removeprefix("merge-") if given.startswith("merge-") else ""


def clearance_feature(slice_id: str) -> str:
    """The feature this slice's chart row puts its files under, or `""` where no chart names the slice or
    none can be read — a harbour without the chart's reader holds as it did, by where the stream's log is."""
    if capabilities is None:
        return ""
    try:
        charted, feature = capabilities.chart()
    except Exception:  # noqa: BLE001 — a chart that will not parse is `check-chart`'s to refuse, not a merge's
        return ""
    if slice_id not in (charted.get("slices") or {}):
        return ""
    return capabilities.clearance.feature_of_slice(slice_id, charted, feature)


def unseeded(fairway: str, slice_id: str) -> str:
    """Why this slice may not merge yet because its story never ran green, or "" where nothing stops it.

    The captain's gate on a `seeded` line runs after the turn, and a turn that merged has already landed:
    `landed_already` answers first and the gate is never reached. recap merged five slices with a story and
    no `seeded` line, two of them with stories that could never have seeded. So the merge is where it holds.
    A slice dark by design — a stub shipped around a shared need — says so with a hand-back carrying
    `needs` and naming the story it keeps dark (`fleet.py tell --dark`), and that is what lets it through:
    the need stays open on the board against it. Any other hand-back is not: recap's LB13 merged on one
    about its design page, with a story whose data belonged to a subject nobody signs in as.
    """
    paths = logs.streams(ROOT).get(fairway)
    if not paths:
        return ""
    path = paths[0]
    # Under the slice's own feature, where the chart can say: a further feature's story is not under the
    # feature the stream's log is, and looked for there this hold let every one of its slices through.
    home = clearance_feature(slice_id) or path.parent.name
    story = f"specs/{home}/slices/{slice_id}/try-it.json"
    if git("cat-file", "-e", f"{BRANCH.format(slice=slice_id)}:{story}").returncode != 0:
        return ""
    try:  # every file that holds the stream's lines: a `seeded` line was once written under the story's feature
        lines = logs.fold(logs.stream_lines(paths))
    except (OSError, UnicodeDecodeError, logs.Unreadable):
        return ""
    mine = [one for one in lines if str(one.fields.get("slice", "")) == slice_id]
    if any(one.kind == "told" and one.fields.get("needs") and one.fields.get("story") == story for one in mine):
        return ""
    # The captain's own rule (`evidence.py`): a `seeded` line counts while the code and the story it ran
    # against are the branch's, whichever turn wrote it. Any line used to do here and only this turn's at the
    # captain, and a slice could pass one and not the other (issue 170). One that records no commit counts
    # wherever it is, as every line did here before.
    tip = git("rev-parse", "--verify", "--quiet", f"refs/heads/{BRANCH.format(slice=slice_id)}").stdout.strip()
    found = evidence.standing(mine, slice_id, tip, ROOT, story)
    if found.seeded:
        return ""
    said = ("its `seeded` line was written before a commit that changed its code or its story, so it is not "
            "evidence of the branch's head" if "seeded" in found.stale else
            "no `seeded` line says it ran green against the app its berth runs")
    return (f"{slice_id} has a story ({story}) and {said}. Seed it with `python3 scripts/agents/try_it.py "
            f"seed --slice {slice_id}`, or, where "
            f"it is dark until a shared need lands, hand the need back as what keeps it dark — `fleet.py tell "
            f"{fairway} <message> --slice {slice_id} --dark --need '<what>'` — then ask again")


def ungated(slice_id: str) -> str:
    """Why this slice may not merge yet because it is its capability's last and the gates have not cleared, or "".

    `capabilities.ungated` is the predicate, and the captain asks the same one before it requests the merge.
    """
    if capabilities is None:
        return ""
    return capabilities.ungated(slice_id)


def attempts(fairway: str, slice_id: str) -> int:
    """Which attempt at merging this slice this one is: one more than the answers it has had already.

    Counted from the harbour log rather than from the request id, because a captain asks again under a new
    id — `merge-<slice>-<n>` — and an older harbour wrote no `slice` on a refusal.
    """
    def about(line: logs.Entry) -> bool:
        named = line.fields.get("slice")
        if named:
            return named == slice_id
        request = str(line.fields.get("request", ""))
        return request == f"merge-{slice_id}" or request.startswith(f"merge-{slice_id}-")
    return 1 + sum(1 for line in harbour_entries()
                   if line.kind in ("granted", "refused") and line.fields.get("fairway") == fairway and about(line))


def waited(entry: logs.Entry) -> dict[str, int]:
    """`waited_s`: whole seconds from the request being written to this harbourmaster taking it up.

    Nothing where the request carries no readable time, because a wait of nought would read as no queue.
    """
    try:
        asked = datetime.strptime(entry.t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except ValueError:
        return {}
    return {"waited_s": max(0, round((datetime.now(UTC) - asked).total_seconds()))}


def answer(entry: logs.Entry, trunk_state: str = "unverified", trunk_why: str = "") -> list[logs.Entry]:
    """The harbour-log line(s) one `request` gets: `granted` or `refused`, and always one of them.

    A granted merge is *performed* here before the line is written, so `granted` carries the commit trunk is
    now at and a captain has something to write `merged` against. A merge that could not be done is a
    refusal with the reason, which is the same outcome shape as a refusal of policy — the captain reads one
    thing either way.
    """
    fairway = str(entry.fields.get("fairway", ""))
    request = str(entry.fields.get("id", ""))
    what = str(entry.fields.get("what", ""))
    detail = str(entry.fields.get("detail", ""))
    if what not in ACTIONS:
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request,
                           why=f"{what!r} is not something a captain may ask for. It may ask for: "
                               f"{', '.join(ACTIONS)}")]
    refusal = never(detail)
    if refusal is not None:
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request,
                           why=f"{refusal}. Asked: {detail}")]
    if what != "merge":
        return [logs.entry("granted", harbour=True, fairway=fairway, request=request, what=what)]
    # Where a merge's time went, on both outcomes: queued for this harbourmaster, waiting on the merge ref,
    # running the gate, and which attempt this was. A refusal is time spent too, and the attempts are what
    # says a slice went round the berth three times before it landed.
    spent = waited(entry)
    if trunk_state == "red":
        # `resolve` false, because no berth can turn trunk green, so the captain parks rather than driving
        # the slice again to be told the same thing. `waiting` is what clears that park when trunk is no
        # longer red (`cleared_for_green`), which is the queue draining rather than a person undoing it.
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request,
                           why="trunk is red, and nothing merges onto a red trunk. The harbour log says "
                               "which commit and which job; no fairway is granted a merge until it is "
                               "green, and the queue drains the moment it is",
                           resolve=False, waiting=GREEN_TRUNK, **spent)]
    if trunk_state == "unasked":
        # `resolve` false: no berth can give the harbour a remote. Parked once, with why, rather than merged
        # blind: recap had no remote for fifteen days and all 34 of its merges were granted `ci=unverified`,
        # with a CI workflow that would have failed from its first commit. `waiting` is green-trunk, so the
        # park clears on the first pass the forge can be read and trunk is not red.
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request,
                           why=f"trunk's CI cannot be read here, so nothing merges blind: {trunk_why}. "
                               f"{unread_way()}",
                           resolve=False, waiting=GREEN_TRUNK, **spent)]
    slice_id = slice_asked(entry)
    if not slice_id:
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request,
                           why="a merge request says which slice, in `slice` or in an id of `merge-<slice>`; "
                               "this one says neither, and guessing which branch to merge is not a thing to "
                               "guess at")]
    spent["attempt"] = attempts(fairway, slice_id)
    dark = unseeded(fairway, slice_id)
    if dark:
        # `resolve` true: seeding the story, or handing its need back, is the berth's to do.
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request, why=dark,
                           resolve=True, slice=slice_id, **spent)]
    owed = ungated(slice_id)
    if owed:
        # `resolve` true: the gates are the berth's to run, on this branch, before the merge that makes it whole.
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request, why=owed,
                           resolve=True, slice=slice_id, **spent)]
    commit, fault, resolvable, note = merge(slice_id, spent, fairway)
    if fault.startswith(TRUNK_FAILS):
        # The gate that failed was trunk's own (`trunk_fails`): answered as a red trunk is, so the captain
        # parks until it is green rather than going back into a berth for a failure that is not the slice's.
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request,
                           why=f"trunk is red: {fault}. Nothing merges onto it until it is green, and the "
                               f"queue drains the moment it is",
                           resolve=False, waiting=GREEN_TRUNK, slice=slice_id, **spent)]
    if fault:
        # `resolve` says whether going back into the berth could change the answer. A captain reads it to
        # decide between another turn and a park, which is the difference between a conflict it can fix and
        # a trunk nobody here can move.
        return [logs.entry("refused", harbour=True, fairway=fairway, request=request, why=fault,
                           resolve=resolvable, slice=slice_id, **spent)]
    # `after-merge`, and only here: the slice is on trunk and pushed, which is a different event from the
    # gate passing on the rebased branch — `before-merge` is that one, and the merge can still be refused
    # after it. An extension with something to do once the commit exists had no point to say so at, and
    # `before-merge` was the nearest wrong answer.
    fire("after-merge", slice=slice_id, fairway=fairway, commit=commit)
    refresh_try_it(slice_id)
    for line in after_merge():
        print(f"harbourmaster: {line}", flush=True)
    # `ci` says what was known about trunk when this was granted. `unverified` is not `green`: a harbour
    # with no forge keeps working, and nobody reads the line later as a run that was checked.
    # `note` only where the person's checkout was touched to land it, so a reader who finds their branch
    # detached has the line that says why, and where their changes are.
    said = {"note": note} if note else {}
    if note:
        print(f"harbourmaster: {note}", flush=True)
    # `onto` is the trunk this landed on, so a revert of the merge knows what it touched (`mender.py`).
    onto = {"onto": LANDED_ONTO["commit"]} if LANDED_ONTO.get("commit") else {}
    # The hand-backs that landed with it, and those a person still owes, so the line says both.
    carried = {name: list(HANDED_BACK[name]) for name in ("landed", "withheld") if HANDED_BACK[name]}
    handed = {"handbacks": carried["landed"]} if "landed" in carried else {}
    if "withheld" in carried:
        handed["withheld"] = carried["withheld"]
        print(f"harbourmaster: {slice_id} merged; its hand-backs a person still owes: "
              f"{'; '.join(carried['withheld'])}", flush=True)
    return [logs.entry("granted", harbour=True, fairway=fairway, request=request, what=what,
                       slice=slice_id, commit=commit, ci=trunk_state, **onto, **said, **handed, **spent)]


#: Where Try it keeps what it is doing; `try_it.py` writes it and the board reads it.
TRY_STATE = logs.run_dir(ROOT) / "try-it/state.json"


def refresh_try_it(slice_id: str) -> None:
    """Move a running Try it to the trunk this merge made, keeping its data and seeding the new slice's
    story — detached, so the merge never waits on an app starting, and only where Try it is `ready`: a
    person starts it, and a stopped one is left stopped. Try it following trunk is what keeps every
    observable reachable at any time (feedback-points plan, D8); which ones a person is asked to look at
    is `clearance.py --feedback`'s."""
    try:
        state = json.loads(TRY_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if not isinstance(state, dict) or state.get("state") != "ready":
        return
    script = HERE / "try_it.py"
    if not script.is_file():
        return
    TRY_STATE.parent.mkdir(parents=True, exist_ok=True)
    with (TRY_STATE.parent / "harbourmaster.log").open("a", encoding="utf-8") as out:
        out.write(f"refresh after {slice_id} merged\n")
        subprocess.Popen([sys.executable, "-B", str(script), "refresh"], cwd=ROOT, stdout=out,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    print(f"harbourmaster: Try it is moving to trunk with {slice_id}", flush=True)


def allocation(fairway: str, taken: list[str]) -> logs.Entry:
    """The berth this fairway gets. Its index is its place in the order they were asked for, so two
    fairways never get one block and nobody chose a number."""
    name = berths.named(fairway.lower().replace("_", "-"))
    index = taken.index(name) if name in taken else len(taken)
    return logs.entry("berth-allocated", harbour=True, fairway=fairway,
                      berth=berths.berth(name, index, logs.machine()).name)


def carried(entries: list[logs.Entry], taken: list[str], trunk_state: str = "unverified",
            trunk_why: str = "") -> list[logs.Entry]:
    """Every harbour-log line this batch of deck-log lines produces, in the order they were written."""
    written: list[logs.Entry] = []
    for entry in entries:
        if entry.kind in CARRIED:
            fields = dict(entry.fields)
            if entry.kind == "parked":
                written.append(logs.entry("park", harbour=True, fairway=fields["fairway"], why=fields["why"]))
            else:
                written.append(logs.entry(CARRIED[entry.kind], harbour=True, **fields))
        elif entry.kind == "berth-request":
            fairway = str(entry.fields["fairway"])
            written.append(allocation(fairway, taken))
            name = berths.named(fairway.lower().replace("_", "-"))
            if name not in taken:
                taken.append(name)
        elif entry.kind == "request":
            written += answer(entry, trunk_state, trunk_why)
    return written


def allocated_already() -> list[str]:
    """Every berth *this machine* has already allocated, in the order it did, so a restart repeats none.

    This machine's own log and not the harbour's, which is the one place that distinction matters. A berth
    is ports and a database on one machine: the ports are local, so two machines allocating the same index
    cannot collide, and the database carries the machine's name for the case where they share a server.
    Reading every machine's allocations would make the second machine skip indices the first took — berths
    nobody has, ports nobody is using — for a collision that cannot happen.
    """
    taken: list[str] = []
    for entry in mine():
        if entry.kind == "berth-allocated":
            berth = str(entry.fields.get("berth", ""))
            if berth not in taken:
                taken.append(berth)
    return taken


def written_to() -> Path:
    """This machine's own harbour log — the only file this process ever appends to."""
    return logs.harbour_path(ROOT, logs.machine())


def harbour_entries() -> list[logs.Entry]:
    """Every machine's harbour log, folded into one by the instant each line records.

    Trunk's state, the telegraph and the bunker are the harbour's and not one machine's, so what this
    process reads is all of them. What it *writes* is its own file alone, which is how the single writer
    was removed rather than elected.
    """
    try:
        return logs.harbour_fold(ROOT)
    except (logs.Unreadable, OSError, UnicodeDecodeError):
        return []


def mine() -> list[logs.Entry]:
    """This machine's own harbour lines."""
    path = written_to()
    if not path.is_file():
        return []
    try:
        return logs.fold(path.read_text(encoding="utf-8").splitlines(), harbour=True)
    except logs.Unreadable:
        return []


def append(entries: list[logs.Entry]) -> None:
    path = written_to()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for entry in entries:
            handle.write(entry.line())


def unreadable(path: Path, fault: str) -> None:
    """A deck log that cannot be read stops this pass over *that* log and says so. The others carry on: one
    fairway writing a bad line is not a reason the rest of the harbour stops hearing from each other."""
    print(f"harbourmaster: {key_of(path)} cannot be read ({fault}); its lines are not being carried",
          file=sys.stderr)


def once() -> int:
    """One pass: read what is new in every deck log, write what the harbour log needs. Returns lines written."""
    cursors = read_cursors()
    taken = allocated_already()
    fresh: list[logs.Entry] = []
    for path in deck_logs():
        lines, reached = new_lines(path, cursors)
        try:
            fresh += logs.fold(lines)
        except logs.Unreadable as fault:
            unreadable(path, str(fault))
            continue
        cursors[key_of(path)] = reached
    # Trunk first, because what it says decides whether any merge in this batch is granted at all. Asked
    # once a pass rather than once a request: it is a question for the forge, and the answer cannot change
    # between two requests answered a millisecond apart.
    trunk_state, trunk_said, trunk_why, said = watch_trunk()
    # By the clock rather than by file, so requests are answered in the order they were asked across every
    # fairway and not in the order the directory happens to list. It is the merge that makes this matter:
    # one at a time, each gated on a trunk that already holds the one before it.
    written: list[logs.Entry] = trunk_said + carried(sorted(fresh, key=lambda one: one.t), taken, trunk_state, trunk_why)
    written += bank() or rung()
    written += told_after_parks()
    written += cleared_for_review()
    written += cleared_by_decisions(written)
    written += cleared_for_green(trunk_state, written)
    written += cleared_by_time(written)
    written += cleared_by_merge(written)
    written += needs_met(written)
    written += questions_met(written)
    written += mends_again(written)
    written += fixes_asked()
    written += landings()
    if mending():
        # Last, so a need this pass ticked is not offered, and after the trunk lines so a red this pass found
        # is mended in it. Each pass finishes an attempt that is over or starts the next one; none waits.
        written += mender.turn(trunk_state, said, [*harbour_entries(), *written], open_needs(written),
                               base, mend_land, broke_it, reverting, owned)
    if written:
        append(written)
    write_cursors(cursors)
    fill_free_berths()
    carry_more_work()
    repair_landings()
    return len(written)


#: A queued branch's name: a stage's own, as `landing.py` writes them. Anything else queued is refused.
LANDABLE = re.compile(r"^(?:triage|assess|draft|launch|stage)/[A-Za-z0-9][\w.,-]*$")


def landings() -> list[logs.Entry]:
    """Land every branch `landing.py` queued: a stage's work committed beside trunk rather than on it.

    The same rebase, gate and advance as a slice's (`merge_branch`), so a board action's commit reaches the
    forge's trunk through the one gate everything takes, with nobody present. One line each, `landed` or
    `land-refused`, and the queue file goes either way, so a refusal is said once rather than every pass.

    **A red trunk does not hold the queue**, as it holds a slice's merge. What is queued here is a person's
    board action, or a fix they agreed with a session — and that is how a red trunk the mender may not fix
    gets fixed: moustache-rating-app's CI refused `pip install PyYAML`, the mender may not add a workflow step,
    the person chose that step on the board, and the queue waited for the green only that commit could bring.
    The mender's own fix lands on a red trunk through this same gate (`mend_land`); so does this, and a fix
    whose gate fails is refused with why, never left waiting.
    """
    place = logs.run_dir(ROOT) / "landing"
    if not place.is_dir():
        return []
    found: list[logs.Entry] = []
    for path in sorted(place.glob("*.json")):
        try:
            branch = str(json.loads(path.read_text(encoding="utf-8")).get("branch") or "")
        except (OSError, ValueError, AttributeError):
            branch = ""
        if not LANDABLE.match(branch):
            found.append(logs.entry("land-refused", harbour=True, branch=branch or path.name,
                                    why="not a stage's own branch, so it is not one to land unasked"))
            path.unlink(missing_ok=True)
            continue
        if branch in waiting_on_trunk():
            continue  # gated once against this trunk, which fails by itself: it waits for trunk to move
        commit, fault, _resolvable, note = merge_branch(branch)
        if fault.startswith(TRUNK_FAILS):
            # Trunk's failure, not this branch's: it stays queued and nothing is written against it. The
            # branches behind it are still gated, once each, because one of them may be the mend: a queue
            # that stopped at the first to fail would hold the fix behind the work that waits for it.
            wait_on_trunk(branch)
            print(f"harbourmaster: {branch} waits: {fault[:200]}", flush=True)
            continue
        path.unlink(missing_ok=True)
        if fault:
            found.append(logs.entry("land-refused", harbour=True, branch=branch, why=fault))
            print(f"harbourmaster: {branch} was not landed: {fault}", flush=True)
            continue
        found.append(logs.entry("landed", harbour=True, branch=branch, commit=commit,
                                **({"note": note} if note else {})))
        if has_origin():
            git("push", "--quiet", "origin", "--delete", branch)  # landed: the forge's copy has done its job
        git("branch", "-D", branch)
    return found


def over_ceiling(fairway: str) -> bool | None:
    """Whether more decisions stand unread than `decision_ceiling` allows. None where it cannot be said."""
    try:
        owed = inbox.owed(fairway)
    except (SystemExit, OSError, ValueError):
        return None
    # Under `/cruise` the skipper decides because the person said it should, and the ceiling parks nothing
    # (`inbox.owed`'s `forced`): it holds no answer either. manda's modelling, cruising, had a person's go-ahead
    # to S149 held all night on 41 decisions the skipper had taken as asked.
    return False if owed.get("cruising") else bool(owed.get("over_ceiling"))


def told_after_parks() -> list[logs.Entry]:
    """A `cleared` receipt for every open park that a person has since told the stream something.

    A park is a person's to clear, and the board's answer box and `/cruise-tell` both write a `told` line,
    which is how a person answers one. Nothing turned that line into the receipt a park is cleared by, so
    the captain read the park, exited, and the `told` waited for a session the park stopped from ever
    starting: a stream told `go` stayed parked. Told after the park is the answer to it, and the message is
    what the receipt keeps, which `answer_questions` then records as the decision.

    **A person's, and only a person's.** A session writes `told` lines too — *for the host: L03 is green
    but for two gates* — and every one of them used to clear whatever park was open: hr-test-2's fairway
    parked at the decision ceiling on nineteen unread decisions, and the next slice's note to the host
    cleared it eleven minutes later with nobody having read one. Parks cleared each other the same way. So
    a `told` counts only where it says `by: person`, which the board and `fleet.py tell` outside a dispatched
    session write; an older line saying nothing of who wrote it answers nothing.

    **Never past the decision ceiling.** While more decisions stand unread than `decision_ceiling` allows,
    no message clears a park: the captain would park again at its next boundary, and *go* is not a reading.
    The answer waits and clears the park once the backlog is read. A park the captain wrote at the ceiling
    itself is `cleared_for_review`'s, whatever anybody says.

    **Aimed, where it says a slice.** A `told` naming a `slice` clears the park about that slice — its own,
    or the whole stream's where its why opens with that slice — never a sibling's nor one about the stream;
    one naming none is for the stream, and clears every park open in it.

    Every deck log whole, not the lines new this pass: a park can be older than the cursor, and a receipt
    already written drops that park from `open_parks`, so a second pass writes nothing.
    """
    harbour = harbour_entries()
    found: list[logs.Entry] = []
    for path in deck_logs():
        fairway = path.stem
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        told = [e for e in deck if e.kind == "told" and str(e.fields.get("fairway", "")) == fairway
                and e.fields.get("by") == PERSON]
        parks = logs.open_parks(deck, harbour, fairway)
        if not told or not parks:
            continue
        over = over_ceiling(fairway)
        for park in parks:
            # The one rule the board's *HELD* line reads too (`logs.answer_held`): a park at the ceiling, or
            # any park while the ceiling is passed or cannot be counted, is not cleared by a message.
            if logs.answer_held(park, over):
                continue
            # A message aimed at one slice — the box on its red card — answers that slice's park and no
            # other: three slices parked on three different questions are three answers, not one.
            # A park of the whole stream written about one slice — its why opens `L03: …` — is answered by a
            # person's word to that slice as well as to the stream; one about the stream, only by the stream's.
            after = [e for e in told if logs.answers(e, park)]
            if after:
                found.append(logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t,
                                        what=str(after[-1].fields.get("message", "")).strip() or "told"))
    return found


def cleared_for_review() -> list[logs.Entry]:
    """A `cleared` receipt for every park a captain wrote at the decision ceiling, once it is no longer over.

    The ceiling is a person reading what was decided on their behalf, so what lifts it is the reading — a
    `read` line for each decision — or a person raising `decision_ceiling` in `harbour.json`. Not a message:
    a message is how the guardrail was walked past. Asked of the same count the captain parked on.
    """
    harbour = harbour_entries()
    found: list[logs.Entry] = []
    for path in deck_logs():
        fairway = path.stem
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        parks = [park for park in logs.open_parks(deck, harbour, fairway) if park.fields.get("waiting") == REVIEW]
        if not parks or over_ceiling(fairway) is not False:
            continue
        found += [logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t,
                             what="the decisions it waited on have been read, or the ceiling was raised")
                  for park in parks]
    return found


def cleared_by_decisions(already: list[logs.Entry]) -> list[logs.Entry]:
    """A `cleared` receipt for every park of one slice that stopped on questions, once each is decided.

    Under `/cruise` the skipper answers a slice's open questions — at the captain's turn, for a slice that
    parked on them before the session was told it was cruising — and a `decision` line carrying each
    question's `id` is the answer, in the same log the park is in. The park asked for exactly those answers,
    so nothing is left for a person to say. **Only a slice's own park**, only where at least one of the slice's
    questions was still open when the park was written, and only once no question of that slice is open: a park on anything else
    is still a person's, and so is one whose skipper left a question `unavailable`. Not a message — a
    person's `told` still clears a park in `told_after_parks`, unchanged; this reads answers alone — a
    decision, or a `question-met` the harbour log holds (`logs.unanswered`).
    """
    harbour = harbour_entries()
    done = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")))
            for e in already if e.kind == "cleared"}
    found: list[logs.Entry] = []
    # A stream at a time and not a file: a question a session wrote under its own feature's name and the
    # decision the skipper wrote in the stream's log are one stream's, and read apart neither answers the other.
    for fairway, paths in logs.streams(ROOT).items():
        try:
            deck = logs.fold(logs.stream_lines(paths))
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        answers = [*deck, *harbour, *already]
        for park in logs.open_parks(deck, harbour, fairway):
            slice_id = str(park.fields.get("slice") or "")
            if not slice_id or park.fields.get("waiting") == REVIEW or (fairway, park.t) in done:
                continue
            asked = [e for e in deck if e.kind == "question" and str(e.fields.get("slice", "")) == slice_id]
            # The questions the park was waiting on: asked by then and not yet answered by then. A park written
            # after every question was already answered is about something else — hr-test-2's L21 parked
            # "implementation held by D50 until L09 is on main" with D45-D50 all written, and was cleared two
            # seconds later as though its questions were what held it, to be run again before L09 landed.
            # Answered is `logs.unanswered`'s, the rule the captain and clearance read: a decision or a
            # `question-met`. A receipt written earlier in this pass has no instant yet, and is after the park.
            waited = [str(e.fields.get("id", "")) for e in logs.unanswered(
                [e for e in asked if e.t <= park.t], [e for e in answers if e.t and e.t <= park.t], fairway)]
            if not waited or logs.unanswered(asked, answers, fairway):
                continue
            found.append(logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t,
                                    what=f"answered by decisions {', '.join(dict.fromkeys(waited))}"))
    return found


def cleared_for_green(trunk_state: str, already: list[logs.Entry]) -> list[logs.Entry]:
    """A `cleared` receipt for every open park caused by a merge refused only because trunk was red.

    That refusal said the queue drains the moment trunk is green, and nothing drained it: the captain read
    `resolve: false`, parked, and `fleet.relight` skips a parked fairway — so a red trunk anybody had since
    fixed left every fairway that asked during it parked for a person, behind slices that had passed their
    gates. Nothing about such a park needs a person. Trunk was the only reason, and trunk is the one thing
    this process watches.

    **Which parks.** The ones whose fairway's last answer at or before the park was a refusal carrying
    `waiting: green-trunk`. Read off this process's own answer rather than the captain's wording, because
    the captain writes its park as `<slice>: the merge was refused: <why>` and a reason matched as prose is
    one a later rewording silently stops matching. At-or-before, because the two lines are written in the
    same second as often as not.

    **When.** Every pass on which trunk is not red — green, or *unverified*, on which a merge goes ahead
    anyway — rather than only on the pass that wrote `trunk-green`: a captain can read the refusal and park
    after trunk has already turned, and a receipt only on the turn would miss it. A receipt already written
    drops the park from `open_parks`, so a second pass writes nothing, as in `told_after_parks`; `already`
    is this pass's lines, so a park that a `told` has just cleared is not cleared twice.

    **One refusal clears one park.** The park it caused, and no later one. game-club-manager's TB1 was
    refused once on a red trunk at 12:37 and never got as far as asking again — its gate failed first — so
    that refusal stayed the fairway's last answer, and every park the captain wrote afterwards, for a mark
    not set and for a session that would not start, was cleared within seconds as *trunk is no longer red*.
    Thirty-one parks, each lifted, each followed by another run: a slice that could not get through its
    gate was dispatched about once a minute for two hours, and `attempts` bounded nothing. A park written
    after its refusal has already cleared one is standing on something else, and is a person's.
    """
    if trunk_state in ("red", "unasked"):
        return []
    harbour = harbour_entries()
    answers: dict[str, list[logs.Entry]] = {}
    for entry in harbour:
        if entry.kind in ("granted", "refused"):
            answers.setdefault(str(entry.fields.get("fairway", "")), []).append(entry)
    done = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")))
            for e in already if e.kind == "cleared"}

    def explains(fairway: str, parked: str) -> logs.Entry | None:
        """The red-trunk refusal that was this fairway's last answer when it parked, where there is one."""
        before = [e for e in answers.get(fairway, []) if e.t <= parked]
        if not before or before[-1].kind != "refused" or before[-1].fields.get("waiting") != GREEN_TRUNK:
            return None
        return before[-1]

    # The refusals that have cleared a park already, read back off the receipts this rule wrote: by what
    # they say, since a receipt names its park and not its reason, and by this pass's own lines.
    spent: set[tuple[str, str, str]] = set()
    for receipt in [*harbour, *already]:
        if receipt.kind != "cleared" or str(receipt.fields.get("what", "")) != CLEARED_GREEN:
            continue
        fairway = str(receipt.fields.get("fairway", ""))
        refusal = explains(fairway, str(receipt.fields.get("parked", "")))
        if refusal is not None:
            spent.add((fairway, refusal.t, str(refusal.fields.get("request", ""))))
    found: list[logs.Entry] = []
    for path in deck_logs():
        fairway = path.stem
        if fairway not in answers:
            continue
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        for park in logs.open_parks(deck, harbour, fairway):
            refusal = explains(fairway, park.t)
            if refusal is None or (fairway, park.t) in done or park.fields.get("waiting") == REVIEW:
                continue
            used = (fairway, refusal.t, str(refusal.fields.get("request", "")))
            if used in spent:
                continue
            spent.add(used)
            found.append(logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t, what=CLEARED_GREEN))
    return found


def cleared_by_time(already: list[logs.Entry]) -> list[logs.Entry]:
    """A `cleared` receipt for every open park whose `until` has come.

    A park with an `until` is a pause: the harness said when it would run the session again, and nobody
    was asked anything. On the recap voyage the limit reset at 21:40 and eight parks stood until a person
    came back at 09:00, because nothing in the fleet knew that time existed. This is the thing that knows.
    The pass after the receipt lights the captain (`fill_free_berths`), so a resume lands within one
    pass of the time. `already` is this pass's lines, so a pause a person cleared early is not cleared twice.
    """
    harbour = harbour_entries()
    now = logs.now()
    done = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")))
            for e in already if e.kind == "cleared"}
    found: list[logs.Entry] = []
    for path in deck_logs():
        fairway = path.stem
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        for park in logs.open_parks(deck, harbour, fairway):
            until = str(park.fields.get("until") or "")
            if not until or until > now or (fairway, park.t) in done:
                continue
            found.append(logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t,
                                    what=f"its time came: {until}"))
    return found


def cleared_by_merge(already: list[logs.Entry]) -> list[logs.Entry]:
    """A `cleared` receipt for every open park about a slice that has merged since.

    A park is about work somebody still owes, and a merged slice owes none. manda's S50 was granted its
    merge two minutes after it parked as spent, and the park stood on the board for a person for six hours.
    The captain is lit again by the receipt and writes the `merged` line it never got to (`resuming`).
    """
    harbour = harbour_entries()
    done = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")))
            for e in already if e.kind == "cleared"}
    found: list[logs.Entry] = []
    for path in deck_logs():
        fairway = path.stem
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        landed = {str(e.fields.get("slice", "")): e.t for e in deck if e.kind == "merged"}
        # The harbour's own `granted` as well: a captain that parked while its merge was being gated wrote no
        # `merged`, and the slice was on trunk with its stream waiting for a person.
        landed.update({str(e.fields.get("slice", "")): e.t for e in harbour if e.kind == "granted"
                       and e.fields.get("commit") and str(e.fields.get("fairway", "")) == fairway})
        for park in logs.open_parks(deck, harbour, fairway):
            named = str(park.fields.get("slice") or "") or str(park.fields.get("why", "")).partition(":")[0].strip()
            if named and landed.get(named, "") >= park.t and (fairway, park.t) not in done:
                found.append(logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t,
                                        what=f"{named} has merged since, so nothing is owed"))
    return found


#: A `make` check may name a target that reads and never writes. `check-*` is that convention in a
#: generated project (`check-model`, `check-chart`, `check-decisions`, `check-slice-scope`); anything else a
#: project wants ticked by `make` is listed in `harbour.json` under `checks`.
CHECK_TARGET = re.compile(r"^check-[a-z0-9-]+$")
#: Where a `make` check runs: a worktree at trunk, made for the check and removed after it.
NEEDS = logs.run_dir(ROOT) / "needs"
#: The checks this process has already run, per trunk commit: a failing `make` is not run again until trunk
#: moves. In memory, because a restart running each once more costs one bounded `make` per need and
#: nothing written.
TRIED: set[tuple[str, str, int, str]] = set()


def trunk_commit() -> str:
    """The commit trunk is at, as this machine sees it — the remote's where there is one."""
    return git("rev-parse", "--verify", "--quiet", base()).stdout.strip()


def text_check(check: dict, commit: str) -> bool:
    """Whether the file at `path` on trunk holds `has`. Read with `git show`, never from a checkout, so a
    berth's uncommitted edit of the same file never ticks a need on trunk's behalf."""
    return need_check.text_check(ROOT, check, commit)


def make_check(check: dict, commit: str) -> bool:
    """Whether `make <target>` passes on trunk, in a worktree of its own, within `wait_bound`.

    Only a `check-*` target or one `harbour.json` lists under `checks`: a need is written by a session, and
    a session must not be able to have this process run `make deploy` on trunk by asking.
    """
    target = str(check.get("target", ""))
    allowed = config().get("checks")
    if not (CHECK_TARGET.match(target) or (isinstance(allowed, list) and target in allowed)):
        return False
    git("worktree", "remove", "--force", str(NEEDS))
    NEEDS.parent.mkdir(parents=True, exist_ok=True)
    made = git("worktree", "add", "--quiet", "--detach", str(NEEDS), commit)
    if made.returncode != 0:
        return False
    try:
        done = subprocess.run(["make", target], cwd=NEEDS, capture_output=True, text=True, check=False,
                              timeout=merge_wait())
        return done.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False
    finally:
        git("worktree", "remove", "--force", str(NEEDS))


def open_tolds(deck: list[logs.Entry], harbour: list[logs.Entry], fairway: str) -> list[logs.Entry]:
    """The `told` lines of this fairway that carry needs and have no `told-met` receipt yet.

    A hand-back that names a shared surface — a dependency the slice may not add, a realm user, a flag line
    — is a need the fleet ticks against trunk exactly as it ticks a park's. recap's 59 told lines held the
    four things that darkened every story, as notes; the slice that wrote each shipped a stub around it,
    and nothing said the need was still open once the note was dismissed.
    """
    met = {str(e.fields.get("told", "")) for e in harbour
           if e.kind == "told-met" and str(e.fields.get("fairway", "")) == fairway}
    return [e for e in deck if e.kind == "told" and str(e.fields.get("fairway", "")) == fairway
            and isinstance(e.fields.get("needs"), list) and e.fields["needs"] and e.t not in met]


def handed_back(deck: list[logs.Entry], fairway: str, need: object, why: str) -> dict | None:
    """The check of a need this fairway has already handed to the fleet, where a park's own need names the
    same thing and carries no check of its own.

    A slice handed a dependency back with a check, reached the wall it was for, and parked on it — the same
    need written a second time, for a person, with nothing trunk could prove. The mender landed it eighteen
    seconds later, the hand-back was ticked, and the park waited on somebody to say what trunk already said.
    Held to a match nobody could make by accident: the park names the file the check reads and the thing
    the check looks for in it.
    """
    text = f"{need.get('what', '') if isinstance(need, dict) else need} {why}"
    for told in deck:
        if told.kind != "told" or str(told.fields.get("fairway", "")) != fairway:
            continue
        for one in told.fields.get("needs") or []:
            check = one.get("check") if isinstance(one, dict) else None
            if not isinstance(check, dict) or check.get("kind") != "text":
                continue
            name = Path(str(check.get("path", ""))).name
            words = [word for word in re.split(r"[^\w.@-]+", str(check.get("has", ""))) if len(word) > 2]
            if name and name in text and words and max(words, key=len) in text:
                return check
    return None


#: A decision's number as an entry opens with it and a need or a question cites it: `D523: reconcile …`.
DECISION_NUMBER = re.compile(r"\bD\d+\b")


def landed_slices(deck: list[logs.Entry], harbour: list[logs.Entry], fairway: str) -> set[str]:
    """The slices of this fairway that have merged: its own `merged` lines, and the harbour's `granted`."""
    return {str(e.fields.get("slice", "")) for e in deck if e.kind == "merged"} | {
        str(e.fields.get("slice", "")) for e in harbour if e.kind == "granted" and e.fields.get("commit")
        and str(e.fields.get("fairway", "")) == fairway}


def answered_since(said: str, slice_id: str, landed: set[str], deck: list[logs.Entry]) -> str:
    """How a need or a question raised by a slice that has merged is answered by a recorded decision it cites,
    or "": its slice merged, and a `decision` line opens with a number its words name. manda's S110 cited D523,
    D523 was decided and S110 merged, and its question stood on the board for a person with nothing owed (#172)."""
    if not slice_id or slice_id not in landed:
        return ""
    recorded = {found.group(0) for e in deck if e.kind == "decision"
                and (found := DECISION_NUMBER.match(str(e.fields.get("what", "")).strip()))}
    cited = [one for one in dict.fromkeys(DECISION_NUMBER.findall(said)) if one in recorded]
    return f"{slice_id} has merged and {', '.join(cited)} answers it" if cited else ""


def answered_on_board(fairway: str, asked: logs.Entry) -> str:
    """How a person answered this question on the board, or "": the newest message they sent in reply to it —
    signed, theirs, and not taken back — in the conversation it went to, the asking slice's or the stream
    captain's where the question names no slice.

    The board sends an answer to the slice that asked, where only that slice's driver reads it. A slice whose
    question stands open is never started, so its driver is never up: manda's S135 waited on S135-decide-1 with
    the person's answer in its inbox, its captain said *nothing to start* and exited, and its feature said
    *building* for good. The words stay in the inbox, delivered when the slice runs; this only says nobody owes
    the answer any more, which is what lets it run."""
    if talk is None:
        return ""
    named = str(asked.fields.get("id", ""))
    slice_id = str(asked.fields.get("slice") or "")
    run = logs.run_dir(ROOT)
    try:
        homes = [talk.place(run, fairway, slice_id)] if talk.NAME.fullmatch(slice_id) else []
        homes.append(talk.place(run, fairway, talk.CAPTAIN))
    except ValueError:
        return ""
    for home in homes:
        try:
            replies = [one for one in talk.queued(home) if one.get("from") == talk.PERSON
                       and str(one.get("of", "")) == f"question:{named}"]
        except OSError:
            continue
        if replies:
            return f"a person answered it on the board: {str(replies[-1].get('text', '')).strip()}"
    return ""


def owned() -> mender.Owners:
    """What the slices in flight hold, for the mender: each path an open slice's branch changes against trunk,
    and the slices that have merged, whose own folders are nobody's now (`need_owner.path_refusal`)."""
    harbour = harbour_entries()
    merged: set[str] = set()
    flying: list[str] = []
    for path in deck_logs():
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        merged |= landed_slices(deck, harbour, path.stem)
        flying += logs.unmerged(deck)
    merged.discard("")
    return need_owner.touched(ROOT, trunk_commit(), [one for one in flying if one not in merged]), frozenset(merged)


def questions_met(already: list[logs.Entry]) -> list[logs.Entry]:
    """A `question-met` receipt for every open question nobody owes an answer to any more: the need it was
    asked for is met — trunk has it, or a person ticked it — or its slice has merged and a recorded decision
    it cites answers it, or a person answered it on the board (`answered_on_board`). Only a `decision` with the
    question's own id closed one before, and a need asked as a question and then met another way left its
    question on the board for good (manda's S110-decide-2)."""
    harbour = [*harbour_entries(), *already]
    closed = {(str(e.fields.get("fairway", "")), str(e.fields.get("id", ""))) for e in harbour if e.kind == "question-met"}
    met = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")), int(e.fields.get("need", -1))): e
           for e in harbour if e.kind == "need-met"}
    found: list[logs.Entry] = []
    for fairway, paths in logs.streams(ROOT).items():
        try:
            deck = logs.fold(logs.stream_lines(paths))
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        asked_for = {str(need.get("question")): (e.t, index) for e in deck if e.kind in ("told", "parked")
                     for index, need in enumerate(e.fields.get("needs") or [])
                     if isinstance(need, dict) and need.get("question")}
        landed = landed_slices(deck, harbour, fairway)
        for e in logs.unanswered(deck, [*deck, *harbour], fairway):
            named = str(e.fields.get("id", ""))
            if (fairway, named) in closed:
                continue
            ticked = met.get((fairway, *asked_for[named])) if named in asked_for else None
            how = (f"the need it was asked for is met: {ticked.fields.get('how', '')}" if ticked is not None else
                   answered_since(f"{e.fields.get('what', '')}", str(e.fields.get("slice", "")), landed, deck)
                   or answered_on_board(fairway, e))
            if how:
                closed.add((fairway, named))
                found.append(logs.entry("question-met", harbour=True, fairway=fairway, id=named, how=how[:300]))
    return found


def needs_met(already: list[logs.Entry]) -> list[logs.Entry]:
    """A `need-met` receipt for every need of an open park that trunk now satisfies or a person has ticked,
    and a `cleared` receipt for every park whose needs are all met. A `told` with needs is walked beside
    the parks, its receipt a `told-met`, so a hand-back lands on the board as a checklist and leaves it
    when trunk has the last item.

    A park that waits on a change to trunk is a list of needs, each with a check this process can run
    against trunk — a file holding a string, a `check-*` target passing — or a person's word. recap's LB6,
    LB7 and LB8 each waited on the same five things, written as three paragraphs a person had to read to
    find out they were the same five things. The receipts are what lets the board draw them as one
    checklist with the ticks on it, and what clears the park without anybody being asked once the last one
    lands.
    """
    harbour = harbour_entries()
    met = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")), int(e.fields.get("need", -1)))
           for e in [*harbour, *already] if e.kind == "need-met"}
    done = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "") or e.fields.get("told", "")))
            for e in already if e.kind in ("cleared", "told-met")}
    commit = trunk_commit()
    found: list[logs.Entry] = []
    for path in deck_logs():
        fairway = path.stem
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        ticked = {(str(e.fields.get("parked", "")), int(e.fields.get("need", -1)))
                  for e in deck if e.kind == "need-done" and str(e.fields.get("fairway", "")) == fairway}
        # A need that is a decision is asked as a `question` (`fleet.py tell`), and is met by its answer.
        decided = {str(e.fields.get("id", "")): str(e.fields.get("what", "")) for e in deck if e.kind == "decision"}
        # Or by a `question-met`: a person's answer on the board meets the question before any decision is
        # written (`answered_on_board`), and the hand-back that asked it leaves *Waiting on you* with it.
        decided |= {str(e.fields.get("id", "")): str(e.fields.get("how", "")) for e in [*harbour, *already]
                    if e.kind == "question-met" and str(e.fields.get("fairway", "")) == fairway
                    and str(e.fields.get("id", "")) not in decided}
        landed = landed_slices(deck, harbour, fairway)
        # Whichever stream merged it: every merge is this process's to grant, so the harbour log says them all.
        anywhere = landed | {str(e.fields.get("slice", "")) for e in harbour
                             if e.kind == "granted" and e.fields.get("commit")}
        for park in [*logs.open_parks(deck, harbour, fairway), *open_tolds(deck, harbour, fairway)]:
            needs = park.fields.get("needs")
            if not isinstance(needs, list) or not needs or (fairway, park.t) in done:
                continue
            for index, need in enumerate(needs):
                if (fairway, park.t, index) in met:
                    continue
                how = ""
                if (park.t, index) in ticked:
                    how = "a person ticked it on the board"
                elif isinstance(need, dict) and need.get("decide") and need.get("question") \
                        and str(need["question"]) in decided:
                    how = f"decided: {decided[str(need['question'])][:200]}"
                elif isinstance(need, dict) and (need.get("decide") or not isinstance(need.get("check"), dict)) \
                        and (answer := answered_since(f"{need.get('what', '')} {park.fields.get('message', '')}",
                                                      str(park.fields.get("slice") or ""), landed, deck)):
                    how = answer
                elif isinstance(need, dict) and isinstance(need.get("check"), dict) \
                        and need["check"].get("kind") == "merged":
                    # Another slice's merge, which no commit of trunk has to be asked about: the logs say it.
                    # One project's QST19 and QST20 each waited on QST29, which merged that evening,
                    # and both stood for a day and a half behind a *Done* nobody was there to press.
                    named = str(need["check"].get("slice", ""))
                    how = f"{named} has merged" if named and named in anywhere else ""
                elif commit and (check := (need.get("check") if isinstance(need, dict) and isinstance(
                        need.get("check"), dict) else handed_back(deck, fairway, need, str(park.fields.get("why", "")))
                        if park.kind == "parked" else None)):
                    key = (fairway, park.t, index, commit)
                    if key not in TRIED:
                        TRIED.add(key)
                        passed = (text_check(check, commit) if check.get("kind") == "text"
                                  else make_check(check, commit))
                        how = f"trunk at {commit[:8]}" if passed else ""
                if how:
                    met.add((fairway, park.t, index))
                    found.append(logs.entry("need-met", harbour=True, fairway=fairway, parked=park.t,
                                            need=index, how=how))
            if all((fairway, park.t, index) in met for index in range(len(needs))):
                if park.kind == "told":
                    found.append(logs.entry("told-met", harbour=True, fairway=fairway, told=park.t,
                                            what=f"needs met: {len(needs)} of {len(needs)}"))
                else:
                    found.append(logs.entry("cleared", harbour=True, fairway=fairway, parked=park.t,
                                            what=f"needs met: {len(needs)} of {len(needs)}"))
    return found


def mends_again(already: list[logs.Entry]) -> list[logs.Entry]:
    """The receipt of each `mend-again` a person wrote from the board, once: the mender's attempts at that
    park's needs count from it (`mender.need_turn`). Without it a need the mender had tried its attempts at
    was never tried again, and the board told a person to make the edit on trunk by hand."""
    seen = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")), str(e.fields.get("at", "")))
            for e in [*harbour_entries(), *already] if e.kind == "mend-again"}
    found: list[logs.Entry] = []
    for path in deck_logs():
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        for e in deck:
            key = (path.stem, str(e.fields.get("parked", "")), e.t)
            if e.kind == "mend-again" and key not in seen:
                seen.add(key)
                found.append(logs.entry("mend-again", harbour=True, fairway=key[0], parked=key[1], at=key[2]))
    return found


#: Where a person's *Fix it* for a red trunk is placed: the mender's own inbox, under a name no stream has.
HARBOUR_TALK, MENDER_TALK = "_harbour", "_mender"


def fixes_asked() -> list[logs.Entry]:
    """The receipt of each *Fix it* a person pressed for a red trunk, once: a `mend-again` naming `trunk`, with
    what they said. The mender's attempts count from it (`mender.trunk_turn`), so a trunk it had given up on is
    tried again without a person choosing how. The message is read from the mender's inbox and settled, so a
    press is answered once whatever the pass after it finds."""
    if talk is None:
        return []
    try:
        home = talk.place(logs.run_dir(ROOT), HARBOUR_TALK, MENDER_TALK)
        waiting = talk.queued(home)
    except (OSError, ValueError):
        return []
    found: list[logs.Entry] = []
    for message in waiting:
        ident = str(message["id"])
        found.append(logs.entry("mend-again", harbour=True, fairway="", parked=mender.TRUNK,
                                at=str(message.get("t") or ""), note=str(message.get("text") or "")[:1000]))
        talk.note(home, "delivered", id=ident, mode="wait")
        talk.settle(home, ident)
    return found


def open_needs(already: list[logs.Entry]) -> list[tuple[str, logs.Entry, int]]:
    """Every need of an open park or `told` that no `need-met` has ticked: (fairway, its line, its index)."""
    harbour = harbour_entries()
    met = {(str(e.fields.get("fairway", "")), str(e.fields.get("parked", "")), int(e.fields.get("need", -1)))
           for e in [*harbour, *already] if e.kind == "need-met"}
    found: list[tuple[str, logs.Entry, int]] = []
    for path in deck_logs():
        fairway = path.stem
        try:
            deck = logs.fold(path.read_text(encoding="utf-8").splitlines())
        except (logs.Unreadable, OSError, UnicodeDecodeError):
            continue
        for park in [*logs.open_parks(deck, harbour, fairway), *open_tolds(deck, harbour, fairway)]:
            needs = park.fields.get("needs")
            for index in range(len(needs) if isinstance(needs, list) else 0):
                if (fairway, park.t, index) not in met:
                    found.append((fairway, park, index))
    return sorted(found, key=lambda one: one[1].t)


def fill_free_berths() -> None:
    """Share the boilers out between the fairways, and light a captain for each one given a session.

    A berth is a machine-local resource and allocating them is already this process's job; this is the same
    job from the other end. `boilers` bounds how many slice sessions run in this harbour at once and the
    harbour's fairway priority is which streams get them, so a person moving a stream up pushes another
    below the line, and that captain writes `yielded` at its next slice boundary and exits. Something then
    has to fill the berth it gave up, or reordering the streams would *stop* a run rather than reorder it —
    and `fleet.py` cannot, by design: it starts processes and gets out of the way.

    **One decider for every fairway's number**, because the number is a share of one budget: `abreast.py`
    says the rule — breadth first, depth by priority, `abreast` the cap, a pending merge holding its fairway,
    nothing preempted — and this writes each fairway's `slots` line when its number, or what it is running,
    has changed. A captain reads that line before it starts any slice beyond its first. Where the plan cannot
    be made — no chart yet, or a module this harbour does not carry — captains are lit as they were, one per
    fairway in priority order, and none is given more than one slice.

    `relight` and never `cast_off`: it lights captains only. A harbourmaster started by hand has no pid
    file, so `cast_off` would read it as not running and start a second one, which is the one-writer rule
    broken in the file this whole design promises cannot conflict.

    Nothing here costs the pass. A fleet that cannot be read or a captain that will not start is a fact
    about this machine, said by `fleet list` and by the captain's own absence from the logs; a
    harbourmaster that stopped carrying lines between fairways because it could not spawn a process would
    take the run down with it.
    """
    try:
        import fleet
        held = json.loads(HARBOUR_CONFIG.read_text(encoding="utf-8")) if HARBOUR_CONFIG.is_file() else {}
        limit = held.get("boilers") if isinstance(held, dict) else None
        if isinstance(limit, int) and not isinstance(limit, bool) and limit <= 0:
            return  # The telegraph is at `stop`, which lights nothing by its own rule.
        bounded = limit if isinstance(limit, int) and not isinstance(limit, bool) else None
        planned = plan_slots(fleet)
        if planned is None:
            fleet.relight(bounded)
            return
        fleet.relight(bounded, wanted=[fairway for fairway, (count, _, _) in planned.items() if count > 0])
        written = slots_lines(planned, harbour_entries())
        if written:
            append(written)
    except Exception as fault:  # pragma: no cover - never at the cost of the pass
        print(f"harbourmaster: the fleet could not be relit ({fault})", flush=True)


def plan_slots(fleet: object) -> dict[str, tuple[int, int, str]] | None:
    """Every fairway's (sessions, running, the fairway a slot went to), or None where no plan can be made."""
    try:
        import abreast
    except ImportError:
        return None
    standing = {name for name, pid in fleet.recorded().items() if fleet.alive(pid)}  # type: ignore[attr-defined]
    lit = {name.removeprefix("captain-") for name in standing if name.startswith("captain-")}
    planned = abreast.harbour_plan(lit, HARBOUR_CONFIG)
    return planned or None


def slots_lines(planned: dict[str, tuple[int, int, str]], harbour: list[logs.Entry]) -> list[logs.Entry]:
    """A `slots` line for each fairway whose number, running count or yield target has changed since its
    last one — and none for a fairway that has never had a number and is given none now, so a chart's idle
    streams do not fill the log with zeros."""
    found: list[logs.Entry] = []
    for fairway, (count, running, to) in planned.items():
        last = next((e for e in reversed(harbour) if e.kind == "slots"
                     and str(e.fields.get("fairway", "")) == fairway), None)
        said = {"running": running, **({"to": to} if to else {})}
        if last is None and count == 0 and not to:
            continue
        if last is not None and (last.fields.get("slots"), last.fields.get("running"),
                                 last.fields.get("to", "")) == (count, running, to):
            continue
        found.append(logs.entry("slots", harbour=True, fairway=fairway, slots=count, **said))
    return found


def ours() -> list[str]:
    """The fairways this machine holds the claim for, which are the only deck logs it may push.

    `travel` owns the rule, because the rule is about what may travel: one ref per writer, and a fairway's
    writer is whichever captain holds it. This process and a plain `/sail` therefore ask the same question
    and get the same answer, which is the whole of why it moved there.
    """
    return travel.ours(ROOT)


def in_flight(path: Path) -> str:
    """The slice this fairway is still working on, or `""`. `travel`'s, for the reason `ours` gives."""
    return travel.in_flight(path)


def arrive() -> None:
    """Bring in what other machines have written, and put it where this harbour's readers already look.

    Never fatal: a harbour on one machine has no remote, and one that cannot reach its forge still has
    every local fairway to carry between.
    """
    travel.land(ROOT, logs.machine(), ours())


def depart() -> None:
    """Put this machine's logs and in-flight branches where the other machines can read them.

    `travel` does it, and does it the same way for a plain `/sail`: this process holds the credential but
    not the rule, and a harbourmaster that pushed by one rule while a session pushed by another would be
    two answers to what travels. Every refusal is said here — a push that is not an append is a log about
    to lose lines, and hearing about it is the whole design.
    """
    _, refused = travel.depart(ROOT)
    for why in refused:
        print(f"harbourmaster: {why}", file=sys.stderr)


def clear_park(fairway: str, parked: str, what: str) -> tuple[bool, str]:
    """Record the harbourmaster's answer to one original park, with the answer itself retained."""
    if not parked or not what.strip():
        return False, ("a clearance needs the original park timestamp and the answer. Run "
                       "`python3 scripts/agents/harbourmaster.py --clear <fairway> "
                       "--parked <timestamp> --what '<answer>' --once`")
    history = [entry for path in deck_logs() if path.stem == fairway
               for entry in logs.fold(path.read_text(encoding="utf-8").splitlines())]
    matching = [entry for entry in history if entry.kind == "parked" and entry.t == parked
                and str(entry.fields["fairway"]) == fairway]
    if not matching:
        return False, (f"{fairway} has no park at {parked}. Run `slipwai fleet {fairway}` and use "
                       "the original park's timestamp")
    if not any(entry.t == parked for entry in logs.open_parks(history, harbour_entries(), fairway)):
        return True, f"{fairway}'s park at {parked} is already cleared"
    # `by: person`: this is the one clearance a person writes, and it gives the slice its runs back as a
    # person's `told` does (`captain.counted_runs`).
    append([logs.entry("cleared", harbour=True, fairway=fairway, parked=parked, what=what.strip(), by="person")])
    return True, f"cleared {fairway}'s park at {parked}: {what.strip()}"


#: How long a harbourmaster asked to stop goes on publishing for the captains stopping beside it. A captain
#: ends its stage and joins its slices' threads in about a minute; this is that and room to spare.
STOP_GRACE = 240.0
#: How often it publishes while it waits for them.
STOP_POLL = 2.0


class Stopping(BaseException):
    """This process was asked to stop. Raised by the SIGTERM handler, wherever the pass is.

    Not an `Exception`, because the pass is full of places that catch one so that a fault in one part never
    costs the rest: the signal arrived while the fleet was being relit, that block caught it and printed
    *the fleet could not be relit ()*, and the harbourmaster went on — and a pass later lit again the two
    captains that had stopped as asked. A stop that lands in such a block has to leave it.
    """


def asked_to_stop(_signal: int, _frame: object) -> None:
    raise Stopping()


def captains_running() -> list[str]:
    """The captains this machine's fleet started that are still alive, by their pid files."""
    running = logs.run_dir(ROOT) / "running"
    found = []
    for path in sorted(running.glob("captain-*.pid")) if running.is_dir() else []:
        try:
            pid = int(path.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            continue
        if mender.alive(pid):
            found.append(path.stem)
    return found


def see_the_captains_off(no_fetch: bool, grace: float = STOP_GRACE) -> None:
    """Asked to stop: go on publishing until the captains stopping beside this have left, then leave.

    `fleet stop` signals every process at once. A captain ends its stage, writes `stopped`, and gives its
    claim back only once that line is on the forge — and the only thing that puts it there is this process,
    which used to die on the signal. So the captain waited out the whole wait bound for a publisher that
    had gone: ninety minutes in game-club-manager, holding its claim, with a migration refusing to run
    until it left. The last lines are the ones a stop is for, so they are carried before this goes.
    """
    until = time.monotonic() + grace
    while not no_fetch:
        depart()
        left = captains_running()
        if not left or time.monotonic() >= until:
            if left:
                print(f"harbourmaster: stopping with {', '.join(left)} still running after "
                      f"{grace / 60:.0f} minutes; their last lines travel on the next pass", file=sys.stderr)
            return
        time.sleep(STOP_POLL)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="harbourmaster",
        description="Carry between fairways, allocate berths, and answer a captain's requests")
    parser.add_argument("--once", action="store_true", help="one pass, rather than the loop")
    parser.add_argument("--interval", type=float, default=HEARTBEAT, help="seconds between passes")
    parser.add_argument("--no-fetch", action="store_true",
                        help="carry between this machine's own fairways only: reach the forge neither for "
                             "what other machines have written nor to push what this one has")
    parser.add_argument("--clear", metavar="FAIRWAY", help="answer one park, retaining its timestamp and answer")
    parser.add_argument("--parked", default="", help="the original parked line's timestamp")
    parser.add_argument("--what", default="", help="the decision or repair that lets work resume")
    parsed = parser.parse_args(argv)
    if parsed.clear:
        if not parsed.no_fetch:
            arrive()
        try:
            ok, said = clear_park(parsed.clear, parsed.parked, parsed.what)
        except (logs.Unreadable, OSError, UnicodeDecodeError) as fault:
            print(f"harbourmaster: cannot read the parked history ({fault}). Run `slipwai fleet {parsed.clear}`")
            return 1
        print(f"harbourmaster: {said}")
        if ok and not parsed.no_fetch:
            depart()
        return 0 if ok else 1
    if not parsed.once:
        signal.signal(signal.SIGTERM, asked_to_stop)
    if not parsed.no_fetch:
        git("fetch", "--quiet", "origin", trunk())
    # What this process is running, and the local trunk's own commits, said once before the first pass.
    for line in at_start():
        print(f"harbourmaster: {line}", flush=True)
    try:
        while True:
            if not parsed.no_fetch:
                arrive()
            count = once()
            if count:
                print(f"harbourmaster: {count} line(s) carried to "
                      f"{logs.harbour_path(ROOT, logs.machine()).relative_to(ROOT).as_posix()}")
            if not parsed.no_fetch:
                # After the pass and not before it: what this machine has to say about this pass is written
                # by `once()`, and pushing first would carry every line but the ones just made.
                depart()
            if parsed.once:
                return 0
            time.sleep(parsed.interval)
    except Stopping:
        # A second signal while seeing them off is the old answer: leave now.
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        see_the_captains_off(parsed.no_fetch)
        return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
