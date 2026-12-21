#!/usr/bin/env python3
"""The trunk mender: what the harbourmaster sends when trunk is red, and to land a shared surface a slice
handed back.

**A red trunk stops the line, and mending it is the next job** — minimumCD's rule, the owner's since phase 25
(`docs/stop-the-line-plan.md`). Until then a red trunk refused every merge and sent `fix-trunk` to the captain
whose merge made it, while every other fairway kept building on top. In game-club-manager that found nobody:
the red came from the scaffold's own workflow (`actions/upload-artifact@v3`, refused at *Set up job*), the
captain it would have gone to had parked and left, and the order was never written because the reader of
`merged` ran eighteen minutes before the captain wrote it. Trunk stayed red overnight with four slices
built and waiting. The scaffold no longer names that ref, and a gate test holds every generated workflow to
it, so a fresh project needs no mend for it; the permission to move a refused ref stays, for a project
generated before.

So the harbourmaster sends one agent, `agents/harbour-trunk-mender.md`, into a worktree of its own made from
trunk, with the red commit, the failed job and its log. It fixes forward or reverts the merge that went red,
commits on its branch, and ends. Nothing it does reaches trunk except through the harbourmaster: its branch
is held to `refusal` below, then rebased and gated by `make verify` exactly like a slice's, and landed as the
one change allowed onto a red trunk. Every attempt is a harbour line — `mend`, then `mended` or
`mend-failed` — and after `attempts` of them the red parks for a person, which is the only point a person is
asked at all.

**Between reds it lands what slices hand back.** A `need` naming a shared surface — the `.env.example` lines,
a section of `docs/design.md`, a typed `post` in `packages/api-client`, a client in the local sign-in realm
under `docker/` — had nobody to do it unless a person
did. game-club-manager's five slices left eleven of them. The mender takes one at a time while trunk is
green: a need written `by: fleet`, and under `/cruise` one written `by: person` as well when its check is a
shared surface's text, because the person asked not to be waited on. The receipt is the need's own check
passing on trunk, which `needs_met` already writes; nothing here ticks anything.

**What the mender may change is held mechanically, not by its brief.** A gate passes on its own merits, so
no gate is the mender's to edit: `scripts/`, `tools/`, the hooks, the Makefile, the controlled files and the
agents' own material are refused outright. A workflow under `.github/workflows/` may change only by moving
an action's `uses:` to another ref of the same action — which is what a deprecated action refused at *Set
up job* needs, and which cannot remove, skip or weaken a step. A revert is allowed to touch what the merge
it reverts touched. A need's change touches shared surfaces only, and has to touch the file its check reads.

Standalone and dependency-free, like everything under `scripts/`. The harbourmaster drives it and passes in
the three things that are its own — the trunk it measures, the base it rebases onto, and the merge.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:  # the forge's own failed-log, and never `gh` off GitHub; without it, gh as before phase 26
    import forge_ci  # noqa: E402
except ImportError:  # pragma: no cover - a harbour carrying only some of the toolkit's scripts
    forge_ci = None  # type: ignore[assignment]
import logs  # noqa: E402
import need_check  # noqa: E402 — a text check is read without the quotes round it, as trunk is asked
import need_owner  # noqa: E402 — where a need's change may land, which the board asks too


def project_root() -> Path:
    for candidate in HERE.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return HERE.parents[1]


ROOT = project_root()
#: The brief the session is started from, as every harness projects it.
BRIEF = "agents/harbour-trunk-mender.md"
#: What is mended: a red trunk, or a need a slice handed back.
TRUNK, NEED = "trunk", "need"
#: Where each attempt's worktree is made, and the failed run's log written beside it. Ignored with the rest
#: of the run's state, and removed when the attempt is over.
PLACE = logs.run_dir(ROOT) / "mend"
#: What this machine's harbourmaster knows about the attempt in flight, so a restart can find it again.
RECORD = logs.run_dir(ROOT) / "running/mender.json"
#: The branch an attempt commits on. Not `slice/<id>`, so `check-slice-scope` has nothing to hold it to;
#: `refusal` below is what holds it.
BRANCH = "mend/{job}-{key}"
#: Used where `harbour.json` names neither.
DEFAULT_ATTEMPTS, DEFAULT_MINUTES = 3, 60
LANDED_AT_MOST = 3  # fixes of the mender's own that may land and leave trunk red before a person is asked
#: Never the mender's, whatever the job. A gate passes on its own merits, so nothing that is a gate, runs
#: one, or decides what an agent may do is a file it may edit. Held in `need_owner`, which the board asks too.
NEVER = need_owner.NEVER
#: Where a need's change may land is everywhere but four things, and not a list of places. It was a list —
#: `.env.example`, `docs/`, `docker/`, three more — and whatever a slice handed back outside it was nobody's:
#: the slice may not write it, the mender might not, and it stood on the board for a person who, under
#: `/cruise`, is not there. lean-coffee-club had sixteen such needs open after two days: a compose file's
#: environment line, each fairway's `careen.md`, a flag's declaration, a service's build file. The four:
#: `NEVER` above; the cloud, which is a person's because a change there spends money and reaches production;
#: a slice's own folder while it is being built; and source and tests an open slice's branch is changing,
#: which are that slice's work. manda's flaky test and a merged slice's demo story were neither, and stood on
#: the board for good because the rule said every test and every slice folder was a slice's (#172).
#: The skill that says how this project's app is run is the project's own record, kept up as the app
#: changes, so it is the one thing under `skills/` a need may change.
KEPT_UP = need_owner.KEPT_UP
#: A flag's declaration is the one file under `infra/` a need may change: additive, and seeded `off`.
FLAGS = need_owner.FLAGS
PERSONS = need_owner.PERSONS
#: A slice's own record, and code: `src/` and the test folders, wherever a deployable keeps them. Each is the
#: mender's where no open slice holds it (`need_owner.path_refusal`).
SLICES_OWN = re.compile(f"{need_owner.SLICE_FOLDER.pattern}|{need_owner.CODE.pattern}")
#: What a need's attempt is told of the slices in flight: each path an open slice's branch changes, against
#: that slice, or None where nothing could say; and the slices that have merged.
Owners = tuple[dict[str, str] | None, frozenset[str]]
WORKFLOWS = ".github/workflows/"


def workflows() -> tuple[str, ...]:
    """Where a workflow may change only by its setup steps: `WORKFLOWS`, and the chosen forge's CI paths."""
    extra = forge_ci.ci_paths(ROOT) if forge_ci is not None else ()
    return (WORKFLOWS, *(f"{path}/" for path in extra if f"{path}/" != WORKFLOWS))
#: A `uses:` line, as a workflow's step names an action: its indent and dash, the action, and its ref.
USES = re.compile(r"^(\s*-?\s*)uses:\s*['\"]?([^@\s'\"]+)@([^\s'\"#]+)")
#: The attempt in flight in this process, by job. A process that exited is not asked again by pid, which
#: would find its zombie and call it alive.
FLYING: dict[str, subprocess.Popen] = {}


def config() -> dict:
    try:
        held = json.loads((ROOT / "harbour.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def attempts() -> int:
    held = config().get("attempts")
    return held if isinstance(held, int) and held > 0 else DEFAULT_ATTEMPTS


def bound() -> float:
    """Seconds one attempt may run before it is ended and counted as failed."""
    held = config().get("mend_minutes")
    return (held if isinstance(held, int | float) and held > 0 else DEFAULT_MINUTES) * 60.0


def cruising() -> bool:
    """Whether the fleet runs with nobody at the wheel, so a person's need checked on a file is the mender's."""
    return need_owner.cruising(ROOT)


def git(*argv: str, where: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *argv], cwd=where or ROOT, capture_output=True, text=True, check=False)


# What is in flight.

def record() -> dict:
    try:
        held = json.loads(RECORD.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def running() -> bool:
    """Whether an attempt is still going: this process's own child by `poll`, or a recorded pid."""
    held = record()
    if not held:
        return False
    child = FLYING.get(str(held.get("job", "")))
    if child is not None:
        return child.poll() is None
    pid = held.get("pid")
    return isinstance(pid, int) and alive(pid)


def alive(pid: int) -> bool:
    """`fleet.alive`, which this cannot import without the chart: asked through the process handle on
    Windows, where `os.kill(pid, 0)` ends the process it asks about."""
    if sys.platform == "win32":  # pragma: no cover - the other platform's branch
        import ctypes  # noqa: PLC0415 - only this branch needs it

        kernel = ctypes.windll.kernel32
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(kernel.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == 259
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except (OSError, ProcessLookupError):
        return False
    # A finished attempt whose parent has gone is a zombie until something reaps it, and `kill` still finds
    # a zombie. Where `/proc` says so, it has ended.
    try:
        state = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return True
    return state != "Z"


def end(child: subprocess.Popen) -> None:
    try:
        child.terminate()
        child.wait(timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        child.kill()


# What the mender may change.

def workflow_refusal(diff: str, path: str) -> str:
    """Why this change to a workflow is refused, or "": every changed line must be a `uses:` moving the same
    action to another ref, so no step is removed, skipped, added or weakened."""
    gone = [line[1:] for line in diff.splitlines() if line.startswith("-") and not line.startswith("---")]
    came = [line[1:] for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")]
    if len(gone) != len(came) or not gone:
        return (f"{path} changes more than an action's ref ({len(gone)} line(s) out, {len(came)} in); a "
                f"workflow is the mender's only to move a `uses:` to another ref of the same action")
    for before, after in zip(gone, came, strict=True):
        was, now = USES.match(before), USES.match(after)
        if not was or not now or was.group(1) != now.group(1) or was.group(2) != now.group(2) \
                or before[was.end():].strip() != after[now.end():].strip():
            return (f"{path} changes `{before.strip()}` to `{after.strip()}`, which is not one action moved to "
                    f"another ref; nothing else in a workflow is the mender's")
    return ""


def changed(onto: str, branch: str) -> list[str]:
    return [line for line in git("diff", "--name-only", f"{onto}...{branch}").stdout.splitlines() if line]


def refusal(job: str, onto: str, branch: str, reverting: list[str], reads: str = "",
            owners: Owners = (None, frozenset())) -> str:
    """Why this attempt's branch may not land, or "".

    `reverting` is what the merge that went red touched, which a revert of it may touch too; `reads` is the
    file a need's check reads, which a need's change has to touch; `owners` is what holds code and slice
    folders (`Owners`).
    """
    paths = changed(onto, branch)
    if not paths:
        return "the mender ended without committing anything on its branch"
    for path in paths:
        if path.startswith(workflows()) and job == TRUNK:
            why = workflow_refusal(git("diff", "-U0", f"{onto}...{branch}", "--", path).stdout, path)
            if why:
                return why
            continue
        if job == TRUNK and path in reverting:
            continue
        if job == NEED and shared(path, *owners):
            continue
        if never(path):
            return f"{path} is never the mender's to change: a gate passes on its own merits"
        if job == NEED:
            return (f"{path} is not a need's to change: the cloud is a person's, and a slice in flight owns its "
                    f"own folder and the code its branch changes ({need_owner.path_refusal(path, *owners)})")
    if job == NEED and reads and reads not in paths:
        return f"the need is checked in {reads}, and the change does not touch it"
    return ""


# Starting an attempt.

def prompt(job: str, worktree: Path, branch: str, told: dict) -> str:
    """What the session is asked. The brief is the standing part; this is the task."""
    head = (f"You are the trunk mender: read `{BRIEF}` first, and work only as it says. You are in a worktree "
            f"made from trunk at {worktree}, on branch {branch}. Commit on that branch and end. Never push and "
            f"never merge: the harbourmaster gates your branch and lands it.")
    if job == "conflict" and told.get("gate"):
        return (f"You are the trunk mender: read `{BRIEF}` first; its *A conflict at a merge* is this job. You "
                f"are in the harbourmaster's scratch worktree at {worktree}, where its rebase of {told['slice']} "
                f"onto {told['onto']} has ended. A conflict was settled there in: {', '.join(told['paths'])}. "
                f"The project's gate then failed on the result, and said: {told['gate']}\n\nMake those files "
                f"pass it with both changes still holding — the order of imports, the formatting, a name one "
                f"side moved. The slice's branch passed this gate before the rebase, so `git show "
                f"{told['slice']}:<file>` is a copy that did. Change no other file, and do not commit or "
                f"`git add`: the harbourmaster does that and runs the whole gate again. If the failure is not "
                f"in those files, change nothing and end.")
    if job == "conflict":
        return (f"You are the trunk mender: read `{BRIEF}` first; its *A conflict at a merge* is this job. You "
                f"are in the harbourmaster's scratch worktree at {worktree}, in the middle of its rebase of "
                f"{told['slice']} onto {told['onto']}. The rebase stopped replaying `{told.get('replaying', '')}` "
                f"on: {', '.join(told['paths'])}. Resolve those files so that both changes hold — trunk's and "
                f"the slice's — leave no conflict marker in them, and end. Change no other file. Do not commit, "
                f"`git add`, continue, skip or abort the rebase: the harbourmaster does that, and runs the whole "
                f"gate on what you leave. If the two changes cannot both hold, change nothing and end.")
    if job == TRUNK:
        said = (f"\n\nTrunk is red at {told['commit']}: the `{told.get('job', '?')}` workflow failed"
                f"{' (' + told['url'] + ')' if told.get('url') else ''}. This is attempt {told['attempt']}.")
        if told.get("log"):
            said += f" The failed run's log is at {told['log']}."
        if told.get("gate"):
            # No CI run to read: trunk's CI was green when it was pushed, and the project's own gate, run on
            # this machine since, fails with nothing new on trunk.
            said += (f" No CI run shows this: it is the project's own full gate (`make verify`), run on this "
                     f"machine, that fails on trunk as it stands, and it said: {told['gate']} Run that check "
                     f"here to see it fail. A gate that passed when trunk was pushed and fails now is often a "
                     f"test that reads the machine's date or clock, or one timed on a busy machine: make the "
                     f"test hold whatever the day and the load, without weakening what it asserts.")
        if told.get("slice"):
            said += (f" It went red with the merge of slice {told['slice']} (fairway {told.get('fairway')})"
                     f"{', which moved trunk from ' + told['onto'] if told.get('onto') else ''}; reverting that "
                     f"merge is allowed, and touches only what it touched.")
        else:
            said += " No merge the harbour granted accounts for it, so fix forward; revert nothing."
        if told.get("before"):
            said += f" The last attempt did not clear it: {told['before']}."
        if told.get("note"):
            said += (f" A person who knows this project asked for it to be fixed and said: \"{told['note']}\". "
                     f"Take it as what they know, not as leave to do what your brief forbids.")
        return head + said
    plain = f" In plain words: {told['plain']}" if told.get("plain") else ""
    return head + (f"\n\nSlice work on fairway {told['fairway']} handed this back to the host: "
                   f"\"{told.get('said', '')}\". The need: \"{told['what']}\".{plain} It is met when "
                   f"{told['check']}. Land exactly that from what the slice left, which the need or the note "
                   f"names. {CODE_IS_YOURS} If it is not a change to a file — it waits on another slice's "
                   f"merge, a secret or a person — change nothing, write one or two plain sentences saying why "
                   f"to {told.get('why_file', 'the file beside your worktree named after it with .why')}, and "
                   f"end: that reason goes on the person's card, and you are not sent again to say it twice.")


#: What a need's attempt may change beyond the shared surfaces, said in its brief. manda's staff-directory
#: need was tried twelve times and every attempt ended with nothing committed, each saying the same thing:
#: the seed file it had to change was pinned by a test, and a test was a slice's, so the seed could not land
#: without turning trunk red (#172). A test no slice in flight is changing is nobody else's, and the change
#: the need cannot land without goes in the same commit; the full gate is still what lets it land.
CODE_IS_YOURS = ("Source and tests no slice in flight is changing are yours for this need, and so is a merged "
                 "slice's own folder: where the change cannot land without another file changing with it — a "
                 "test that pins the file's contents, say — change that file in the same commit. The full gate "
                 "runs on your branch before anything lands.")


def command(job: str, worktree: Path, branch: str, told: dict) -> tuple[list[str], dict[str, str]]:
    """The session's argv and environment. `SLIPWAI_MENDER` replaces the argv and takes `<job> <told.json>`
    after it, as `SLIPWAI_SAIL` does for the ladder — which is how the suite drives a fake mender."""
    environment = {**os.environ, "SLIPWAI_STAGE": "mend", "SLIPWAI_MEND": job}
    environment.pop("SLIPWAI_FAIRWAY", None)
    named = os.environ.get("SLIPWAI_MENDER")
    if named:
        brief = worktree.parent / f"{worktree.name}.json"
        brief.write_text(json.dumps({**told, "branch": branch}), encoding="utf-8")
        # Split on whitespace, as `SLIPWAI_SAIL` and `SLIPWAI_SKIPPER` are: `shlex` reads a Windows path's
        # backslashes as escapes, and the suite's own `python.exe` was then a file that did not exist.
        return [*named.split(), job, str(brief)], environment
    import harness  # noqa: PLC0415 - only a real attempt needs the registry

    chosen, _said = harness.choose()
    template, _ = harness.template(chosen)
    line = template.replace("{prompt}", shlex.quote(prompt(job, worktree, branch, told)))
    line += harness.model_flags(chosen, harness.session_model(chosen))
    return shlex.split(line), {**environment, **harness.child_environment(chosen)}


def failed_log(url: str, worktree: Path) -> str:
    """The failed run's log, written beside the worktree: asked of the project's own forge (`forge.py
    failed-log`) where one is chosen, else of `gh` where the forge is GitHub's — never of `gh` for a remote on
    another host, where it could only fail or, worse, answer about a different repository."""
    named = config().get("ci")
    if named not in (None, "gh") or not url:
        return ""
    asks = named is None and forge_ci is not None
    if asks and forge_ci.script(ROOT) is not None:
        argv = forge_ci.argv("failed-log", "--url", url)
    elif asks and forge_ci.unforged(ROOT):
        return ""
    else:
        run = re.search(r"/runs/(\d+)", url)
        if not run:
            return ""
        argv = ["gh", "run", "view", run.group(1), "--log-failed"]
    done = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, check=False)
    if done.returncode != 0 or not done.stdout.strip():
        return ""
    where = worktree.parent / f"{worktree.name}.log"
    where.write_text(done.stdout[-200_000:], encoding="utf-8")
    return str(where)


def start(job: str, key: str, onto: str, told: dict) -> tuple[logs.Entry, str]:
    """Make the worktree and start the session. (the `mend` line, why it could not start or "")."""
    branch = BRANCH.format(job=job, key=key)
    worktree = PLACE / f"{job}-{key}"
    if job == NEED:
        told = {**told, "why_file": str(worktree.parent / f"{worktree.name}.why")}
    git("worktree", "remove", "--force", str(worktree))
    PLACE.mkdir(parents=True, exist_ok=True)
    # `-B`, not `-b`: the name carries the need's own park and the attempt, so a branch already there is
    # this very attempt's from a pass that died, and one nobody can start over is worth nothing kept.
    made = git("worktree", "add", "--quiet", "-B", branch, str(worktree), onto)
    line = logs.entry("mend", harbour=True, job=job, commit=str(told.get("commit", "")),
                      attempt=int(told.get("attempt", 1)), branch=branch,
                      **{name: told[name] for name in ("fairway", "parked", "need", "slice") if name in told})
    if made.returncode != 0:
        return line, f"no worktree could be made from {onto} ({(made.stderr or made.stdout).strip()})"
    if job == TRUNK:
        told = {**told, "log": failed_log(str(told.get("url", "")), worktree)}
    try:
        argv, environment = command(job, worktree, branch, told)
        out = (logs.run_dir(ROOT) / "running/mender.out")
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("a", encoding="utf-8") as handle:
            child = subprocess.Popen(argv, cwd=worktree, env=environment, stdout=handle, stderr=subprocess.STDOUT,
                                     stdin=subprocess.DEVNULL, start_new_session=True)
    except (OSError, RuntimeError, ImportError) as refused:
        return line, f"the mender could not be started: {refused}"
    FLYING[job] = child
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    held = {**told, "job": job, "pid": child.pid, "branch": branch, "onto": onto, "worktree": str(worktree),
            "started": time.time()}
    RECORD.write_text(json.dumps(held), encoding="utf-8")
    return line, ""


def declined(held: dict, onto: str, branch: str) -> str:
    """What an attempt that changed nothing said about why, from the file its brief named, or ""."""
    if not held.get("why_file") or changed(onto, branch):
        return ""
    try:
        said = Path(str(held["why_file"])).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""
    return " ".join(said.split())[:600]


def finish(held: dict, land: Callable[[str], tuple[str, str]], onto: str, reverting: list[str],
           owners: Owners = (None, frozenset())) -> logs.Entry:
    """The attempt is over: hold its branch to `refusal`, land it, say which, and clear up.

    An attempt that changed nothing and said why has **declined**: its `mend-failed` carries the reason and
    `declined`, and the need is not sent again — manda's staff-directory need was sent twelve times to say the
    same thing twelve times. The person's card says why instead, and *Have the mender try again* asks afresh."""
    job, branch = str(held.get("job", TRUNK)), str(held.get("branch", ""))
    named = {name: held[name] for name in ("fairway", "parked", "need") if name in held}
    child = FLYING.pop(job, None)
    code = child.returncode if child is not None else None
    try:
        reason = declined(held, onto, branch) if job == NEED else ""
        if reason:
            return logs.entry("mend-failed", harbour=True, job=job, declined=True,
                              why=f"the mender changed nothing, and said why: {reason}",
                              commit=str(held.get("commit", "")), attempt=int(held.get("attempt", 1)), **named)
        why = refusal(job, onto, branch, reverting, str(held.get("reads", "")), owners)
        if not why and code not in (None, 0):
            why = f"the mender's session exited {code}"
        if why:
            return logs.entry("mend-failed", harbour=True, job=job, why=why,
                              commit=str(held.get("commit", "")), attempt=int(held.get("attempt", 1)), **named)
        landed, fault = land(branch)
        if fault:
            return logs.entry("mend-failed", harbour=True, job=job, why=fault,
                              commit=str(held.get("commit", "")), attempt=int(held.get("attempt", 1)), **named)
        # Its commits are trunk's now, so the branch is only a second name for them. A branch that did not
        # land is kept, so a person can read what the attempt tried. The worktree goes first: git will not
        # delete a branch a worktree still has checked out, and for want of that every landed branch
        # stayed — game-club-manager kept twenty-nine, and each stood in the way of the next need that
        # happened to share its name.
        if str(held.get("worktree", "")):
            git("worktree", "remove", "--force", str(held["worktree"]))
        git("branch", "-D", branch)
        return logs.entry("mended", harbour=True, job=job, commit=landed, red=str(held.get("commit", "")),
                          attempt=int(held.get("attempt", 1)), **named)
    finally:
        worktree = Path(str(held.get("worktree", "")))
        if str(held.get("worktree", "")):
            git("worktree", "remove", "--force", str(worktree))
            for left in (worktree.parent / f"{worktree.name}.json", worktree.parent / f"{worktree.name}.log",
                         worktree.parent / f"{worktree.name}.why"):
                left.unlink(missing_ok=True)
        RECORD.unlink(missing_ok=True)


def overdue(held: dict) -> bool:
    started = held.get("started")
    return isinstance(started, int | float) and time.time() - started > bound()


# The two jobs, one pass at a time.

def since_red(harbour: list[logs.Entry]) -> list[logs.Entry]:
    """Every harbour line since trunk last went red, or [] where it is not red now."""
    for index in range(len(harbour) - 1, -1, -1):
        if harbour[index].kind == "trunk-green":
            return []
        if harbour[index].kind == "trunk-red":
            return harbour[index:]
    return []


def carries(red: str, landed: str) -> bool:
    """Whether the commit CI calls red has the mender's landed fix in it: the fix itself, or one after it."""
    if not red or not landed:
        return False
    return red.startswith(landed[:8]) or git("merge-base", "--is-ancestor", landed, red).returncode == 0


def trunk_turn(state: str, said: dict, harbour: list[logs.Entry], broke: Callable[[str], dict]) -> dict | None:
    """What a red trunk needs started now — the attempt's `told` — or None. A `park` line, as `told["park"]`,
    once every attempt is spent."""
    if state != "red":
        return None
    after = since_red(harbour)
    # A person's *Fix it* (`harbourmaster.fixes_asked`): the attempts count from it, the park that stood before
    # it holds nothing, and what the person said goes to the session. They asked for it fixed, not for a
    # choice of how: whether to fix forward or revert is the mender's, as its brief says.
    asked = [index for index, e in enumerate(after) if e.kind == "mend-again" and e.fields.get("parked") == TRUNK]
    note = str(after[asked[-1]].fields.get("note") or "") if asked else ""
    after = after[asked[-1] + 1:] if asked else after
    mends = [index for index, e in enumerate(after) if e.kind == "mend" and e.fields.get("job") == TRUNK]
    red = str(said.get("commit", ""))
    # A person holds the commit their park named and no other: trunk red at a later commit is a fix that
    # landed after the park was written, or one a person pushed, and is looked at like any other.
    if any(e.kind == "park" and e.fields.get("mend") and f"red at {red[:8]}" in str(e.fields.get("why", ""))
           for e in after):
        return None
    before = "a person asked for it to be fixed" if asked else ""
    attempt = 1
    if mends:
        # The attempt's outcome is the first one written after it, by its place in the log. Lines carry
        # the second they were written in, and one attempt's failure and the next one's start share a
        # second, so reading by time gave the second attempt the first one's failure: it was counted as
        # spent while it was still at work, and its fix landed onto a trunk already handed to a person.
        last = after[mends[-1]]
        outcome = next((e for e in after[mends[-1] + 1:] if e.kind in ("mended", "mend-failed")
                        and e.fields.get("job") == TRUNK), None)
        if outcome is None:
            # Nothing is in flight by now (`turn` finishes one first), so an attempt with no word is one that
            # vanished with the process that started it, and counts as tried.
            attempt, before = int(last.fields.get("attempt", 1)) + 1, "the last attempt ended with no word"
        elif outcome.kind == "mended" and red.startswith(str(last.fields.get("commit", ""))[:8]):
            return None  # the fix has landed; trunk's CI has not finished with it yet
        elif outcome.kind == "mended" and not carries(red, str(outcome.fields.get("commit", ""))):
            return None  # red at a commit pushed before the fix landed; CI has not reached the fix yet
        elif outcome.kind == "mended":
            # Its fix landed and trunk is red at a later commit: another failure, or the same one seen
            # where only CI shows it. That is the mender's too, with its attempts afresh, until
            # `LANDED_AT_MOST` fixes have landed and left trunk red.
            landed = [e for e in after if e.kind == "mended" and e.fields.get("job") == TRUNK]
            before = f"its fix landed as {str(outcome.fields.get('commit', ''))[:8]} and trunk is still red"
            attempt = 1 if len(landed) < LANDED_AT_MOST else attempts() + 1
        else:
            attempt = int(last.fields.get("attempt", 1)) + 1
            before = str(outcome.fields.get("why", ""))
    if attempt > attempts():
        return {"park": logs.entry("park", harbour=True, fairway="", mend=True,
                                   why=f"trunk is red at {red[:8]} ({said.get('job', 'a job')}) and the trunk "
                                       f"mender's {attempts()} attempt(s) did not clear it; the last: {before}. "
                                       f"A person decides what happens; no merge is granted until trunk is green")}
    return {"commit": red, "job": said.get("job", ""), "url": said.get("url", ""), "attempt": attempt,
            "before": before, **({"note": note} if note else {}),
            **({"gate": str(said["gate"])[:4000]} if said.get("gate") else {}), **broke(red)}


def stamp(instant: str) -> str:
    """A park's instant as a branch name can carry it: its digits, month to second."""
    return re.sub(r"\D", "", instant)[4:14] or "0"


def never(path: str) -> bool:
    """Whether a path is one no mend may change: a gate, what runs one, or what decides what an agent may do."""
    return need_owner.never(path)


def shared(path: str, busy: dict[str, str] | None = None, merged: frozenset[str] = frozenset()) -> bool:
    """Whether a need's change may land on this path: anywhere but the four things `KEPT_UP` is written under,
    with code and a slice's folder free where no slice in flight holds them (`need_owner.path_refusal`)."""
    return not need_owner.path_refusal(path, busy, merged)


def eligible(need: object, by_person: bool, busy: dict[str, str] | None = None,
             merged: frozenset[str] = frozenset()) -> str:
    """The path a need's check reads where the mender may land it, or "": `need_owner.whose`, the rule the
    board says who acts by, so a card never says *the mender will do this* of a need it will not take."""
    if not isinstance(need, dict) or not isinstance(need.get("check"), dict):
        return ""
    who, _why = need_owner.whose(need, logs.asks_a_decision(need), by_person, busy, merged)
    return str(need["check"].get("path", "")) if who == need_owner.MENDER else ""


# Hand-backs that land with the slice's merge.

#: Where a slice hands back a change it may not write and that needs its own unmerged code: one patch per
#: change in its own record, `specs/<feature>/slices/<id>/handback/<name>.patch`, with its reason as the
#: prose before the first `diff --git`. The harbourmaster applies them on the slice rebased onto trunk, in
#: its merge's scratch tree, and runs the one full gate over both: both land, or neither does.
#:
#: Sent to the mender as a need instead, manda's were 43 failed jobs: about twenty needed the slice's own
#: code and said "they have to land together", fifteen landed on a trunk without the slice and then failed
#: the full gate, and a few cited what only the slice's branch held.
HANDBACK = "handback"


def handback_patches(where: Path, slice_id: str) -> list[Path]:
    """The patches a slice carries in its own record, in name order, in the tree at `where`."""
    return sorted(path for path in where.glob(f"specs/*/slices/{slice_id}/{HANDBACK}/*.patch") if path.is_file())


def patched_paths(text: str) -> list[str]:
    """Every path a patch touches, from its `diff --git` headers and its `---`/`+++` lines."""
    found: list[str] = []
    for line in text.splitlines():
        named: list[str] = []
        if line.startswith("diff --git "):
            named = re.findall(r"(?:^| )[ab]/(\S+)", line[len("diff --git"):])
        elif line.startswith(("--- a/", "+++ b/")):
            named = [line[6:].split("\t")[0].strip()]
        elif line.startswith(("rename from ", "rename to ", "copy from ", "copy to ")):
            named = [line.split(" ", 2)[2].strip()]
        for path in named:
            if path and path != "/dev/null" and path not in found:
                found.append(path)
    return found


def reason_of(text: str) -> str:
    """What a patch says it is for: its prose before the first diff, as one line."""
    head = re.split(r"^(?:diff --git |--- |Index: )", text, maxsplit=1, flags=re.MULTILINE)[0]
    return " ".join(line.strip() for line in head.splitlines() if line.strip() and not line.startswith("#"))[:300]


def withheld(paths: list[str]) -> str:
    """Why a hand-back patch may not land with its slice's merge, or "": a gate, or what runs one or decides
    what an agent may do, is never the mender's, and the cloud under `infra/` is a person's — a change there
    spends money and reaches production — but for the flag declaration, which is additive and seeded off."""
    for path in paths:
        if any(path.startswith(one) for one in KEPT_UP) or path == FLAGS:
            continue
        if never(path):
            return f"{path} is never a hand-back's to change: a gate passes on its own merits"
        if any(path.startswith(one) for one in PERSONS):
            return f"{path} is the cloud's, which is a person's: a change there spends money and reaches production"
    return ""


#: A line of the model or the chart that names something: an event's, a command's or a view's `name:`, a slice's
#: `id:`. What a hand-back may add to those files is a name trunk's code already has, and nothing it may take away.
NAMED = re.compile(r"^[+-]\s*-?\s*(?:\{\s*)?(?:type:\s*\w+,\s*)?(?:name|id):\s*['\"]?([A-Za-z][\w.-]*)")


def model_patch_refusal(text: str, in_code: Callable[[str], bool]) -> str:
    """Why a hand-back patch to the model or the chart is a decision rather than a patch, or "".

    A patch that only brings the model in line with code already on trunk lands with its slice's merge, as
    every hand-back patch does: manda's careen carried the frame of `RequiredItemUnsatisfied`, an event
    `events.ts` already had, and it was asked as a decision because the model is where decisions are
    recorded. One that removes or renames a name, or adds one no code outside the model and the specs has
    (`in_code`), is a new event, slice or rename, which is somebody's decision and not a patch's."""
    section, added, removed = "", set(), set()
    for line in text.splitlines():
        if line.startswith("diff --git "):
            named = re.findall(r" b/(\S+)", line)
            section = named[-1] if named else ""
            continue
        if not logs.DECIDED_IN.match(section) or line.startswith(("+++", "---")):
            continue
        found = NAMED.match(line)
        if found:
            (added if line.startswith("+") else removed).add(found.group(1))
    gone = sorted(removed - added)
    if gone:
        return f"it removes or renames {', '.join(gone)} in the model or the chart, which is a decision"
    new = sorted(name for name in added - removed if not in_code(name))
    if new:
        return f"it adds {', '.join(new)}, which no code on trunk has yet: a new event or slice is a decision"
    return ""


def need_turn(state: str, open_needs: list[tuple[str, logs.Entry, int]], harbour: list[logs.Entry],
              owners: Owners = (None, frozenset())) -> dict | None:
    """The next need to land — its `told` — or None. One at a time, oldest first, only while trunk is green,
    and each one at most `attempts` times, or once where its attempt declined (`finish`).

    A need that landed is not owed again (`need_owner.tally`): its tick is the need's own check passing on
    trunk, written a pass later, and until then every need that landed was sent a second mender in the same
    second, which found nothing to do — ten of game-club-manager's twenty-six, each a session paid for. A
    person's `mend-again` from the board counts the attempts afresh from where it was written."""
    if state == "red":
        return None
    done = need_owner.tally(harbour)
    by_person = cruising()
    for fairway, park, index in open_needs:
        need = (park.fields.get("needs") or [])[index]
        reads = eligible(need, by_person, *owners)
        held = done.get((fairway, park.t, index)) or {}
        if not reads or held.get("landed") or need_owner.spent(held, attempts()):
            continue
        check = need["check"]
        return {"commit": "", "attempt": int(held.get("tried", 0)) + 1, "fairway": fairway,
                "parked": park.t, "need": index, "what": str(need.get("what", "")), "reads": reads,
                "plain": str(need.get("plain", "")),
                "check": f"{check.get('path')} holds `{need_check.unquoted(str(check.get('has', '')))}` on trunk",
                "said": str(park.fields.get("message") or park.fields.get("why") or "")[:600]}
    return None


def turn(state: str, said: dict, harbour: list[logs.Entry], open_needs: list[tuple[str, logs.Entry, int]],
         onto: Callable[[], str], land: Callable[[str], tuple[str, str]], broke: Callable[[str], dict],
         reverting: Callable[[str], list[str]], owned: Callable[[], Owners] | None = None) -> list[logs.Entry]:
    """One pass: finish an attempt that is over, start the next thing owed. The lines to write. `owned` says
    what the slices in flight hold (`Owners`); without it code and every slice folder are a slice's."""
    owners: Owners = owned() if owned is not None else (None, frozenset())
    written: list[logs.Entry] = []
    held = record()
    if held:
        if running():
            if not overdue(held):
                return []
            child = FLYING.get(str(held.get("job", "")))
            if child is not None:
                end(child)
        red = str(held.get("commit", ""))
        written.append(finish(held, land, onto(), reverting(red) if held.get("job") == TRUNK else [], owners))
    seen = [*harbour, *written]
    wanted = trunk_turn(state, said, seen, broke)
    job = TRUNK
    if wanted is None:
        wanted, job = need_turn(state, open_needs, seen, owners), NEED
    if wanted is None:
        return written
    if "park" in wanted:
        return [*written, wanted["park"]]
    # A need is named by its park as well as its place in it: `clubs-0` was three different needs in
    # game-club-manager, one per hand-back, and the second and third could never start because the first
    # one's branch was already called that.
    key = (str(wanted["commit"])[:8] if job == TRUNK
           else f"{wanted['fairway']}-{stamp(str(wanted['parked']))}-{int(wanted['need'])}") + f"-{wanted['attempt']}"
    line, fault = start(job, key, onto(), wanted)
    written.append(line)
    if fault:
        written.append(logs.entry("mend-failed", harbour=True, job=job, why=fault,
                                  commit=str(wanted.get("commit", "")), attempt=int(wanted["attempt"]),
                                  **{n: wanted[n] for n in ("fairway", "parked", "need") if n in wanted}))
    return written
