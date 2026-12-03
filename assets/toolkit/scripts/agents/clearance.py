#!/usr/bin/env python3
"""What may start now, in which band, and why the rest may not: the chart's marks against the logs.

Version 1's rule was "its own contract is settled", which a slice could only answer about itself. That
serialised a fresh fairway, because nothing said what a slice was waiting *for*. Issue #32 asked for this
one: a slice has clearance when every mark it steers by has been set, and a mark is set when some slice
wrote a `mark-set` line for it at its own first stage, in its own worktree.

So a sibling unblocks this slice by having **planned**, not by having merged. That is the whole of the
parallelism version 2 promises. If a merge were the signal, every fairway would wait on every other one.

**Clearance is one word, and one word hid a distinction that cost a run its afternoon.** A cleared slice may
*prepare* — its example map, the contract it sets, the gaps review — at once, because that is the stage
that writes its own `mark-set` lines; it may *implement* only once those are written and no product
question stands open against it. The page said "run every ready slice whose contract is settled", and a
slice settles its contract by preparing, so a host reading that waited for the one thing the wait was
stopping. The answer here is a **state** per slice rather than a yes: `blocked`, `migration-evidence-required`,
`awaiting-decision`, `preparation-ready`, `implementation-ready`, `running`, `awaiting-demo`, `done`, each
with the sentence that says why, and a **schedule** that says which slices start now, which are queued
and for what reason — no slot, claimed elsewhere, claims unreadable — so a host that has spare capacity and
eligible work left waiting has to have written down why.

**State comes from the log and never from a status field.** In the first attempt `model.yaml` said `planned`
for eight slices that were built and merged, because the field was written at plan time and never
reconciled. A log line is written by the thing that did the work at the moment it did it. The one place the
done marker is read is to *name* a wait, never to clear one: a prerequisite that shipped before marks were
logged has no line at all, and a slice waiting on it is told *migration evidence required* rather than
*blocked*, with the command that records the evidence — `--baseline-marks`, which writes, once, a `mark-set`
line carrying its provenance for every such slice, exactly as `check-decisions.py --adversary-baseline` does
for the adversary log. A reader can always tell a baselined mark from an earned one: the line says so.

This lives in the toolkit rather than in the keel because the things that ask it — a `/sail` session, and
the captain — run inside a generated project, which has no slipwai to import. That is the same reason
`check-chart` and `check-slice-scope` are scripts. The first version of this was a keel module, and it was
unreachable from everything that needed it.

    python3 scripts/agents/clearance.py                    # every slice, its state and why, and the schedule
    python3 scripts/agents/clearance.py BIL-01             # one slice: its state and what it waits on
    python3 scripts/agents/clearance.py --json             # the same, for a board; reaches no network
    python3 scripts/agents/clearance.py --baseline-marks   # once, after a crossing: record shipped marks

**Two pieces of evidence besides the logs, because a run showed what reading the logs alone cost.** Five
slices were being built and clearance said `0 running`, because the host had started them by hand and
written no `claimed` line; and a slice merged that morning still held a slot, because nothing wrote its
`merged` line. Both facts were already in places a reader can trust. A slice with a `dispatched` or
`taken-here` line in a committed dispatch ledger was started, and reads as running until it is done. A slice
whose `slice/<id>` branch trunk merged — a first-parent merge on trunk whose subject names that branch — is
done, whether or not anybody wrote it down. Neither is a status field: one is a line written at the
moment of dispatch, the other is git's own history. A claim made for the `prepare` band is spent once the
slice's own marks are set, so a prepared slice waiting for its implementation slot does not hold one.

**A free-disk floor.** `disk_floor_gb` in `harbour.json` holds every slot while the disk this checkout is on
has less free than that: each slice worktree is most of a gigabyte before its dependencies, and a run that
filled the disk twice lost the work in flight both times.
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import logs  # noqa: E402


def project_root(script: Path) -> Path:
    for candidate in script.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return script.parents[2]


ROOT = project_root(Path(__file__).resolve())
SPECS = ROOT / "specs"
LOGS = logs.logs_dir(ROOT)
#: Where each machine's harbourmaster writes its own log. A directory of files rather than one file since
#: 11.3, and never a feature's — a `feature` directory and this one are both under `.slipwai/run/logs`.
HARBOUR_LOGS = LOGS / "harbour"
#: The log format this reader knows. A newer line is refused rather than guessed at.
V = 1
MARK_SET = "mark-set"
#: Offline machine-readable query supported by this script, checked before a board invokes it. Still 1
#: after `states`, `schedule`, `slots` and `claims` were added beside `ready`: every v1 key is there and
#: means what it meant, and a version is bumped for a reader that would otherwise misread, not for one
#: that would merely see more.
QUERY_VERSION = 1
#: Every state a slice can be in, slowest-moving first — the order a slice walks them, so a board can treat
#: it as a scale. `awaiting-decision` sits before the two ready states because a slice with an open
#: question is one nothing may start on, whatever else is true of it.
STATES = ("blocked", "migration-evidence-required", "paused", "awaiting-decision", "preparation-ready",
          "implementation-ready", "running", "awaiting-demo", "done")
#: Which band of the ladder each ready state admits a slice to. Preparation is the example map, the
#: contract the slice sets and the gaps review — the stages that end with its `mark-set` lines.
#: Implementation is the plan onward. A delegate is handed exactly one of these.
BANDS = {"preparation-ready": "prepare", "implementation-ready": "implement"}
#: What a baselined `mark-set` line says about itself, so no reader mistakes it for one a stage earned.
BASELINE = "baseline"
#: A dispatch ledger outcome that means a slice was started: into a worktree, or here.
STARTED = ("dispatched", "taken-here")
#: The band whose claim ends at the slice's own `mark-set` lines rather than at its merge.
PREPARE = "prepare"
#: `.specify/cruise.json`'s `demos`: who accepts a whole capability. The hand by default.
HAND_DEMOS, PERSON_DEMOS = "hand", "person"
#: Who an `accepted` line names when the hand's verdict wrote it.
DEMO_HAND = "sail-demo-hand"
#: How many of trunk's first-parent merges are read for a slice branch. Enough for any run's history and
#: bounded, because this is asked at every boundary.
MERGES_READ = 5000


def load_yaml(text: str) -> object:
    try:
        import yaml  # type: ignore[import-not-found]
    except ImportError:  # pragma: no cover - exercised on a machine without PyYAML
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "PyYAML"], check=True)
        import yaml  # type: ignore[import-not-found]
    return yaml.safe_load(text)


def chart(feature: str = "") -> tuple[dict, str]:
    """The first feature with a chart, and its name. One feature is in flight at a time."""
    for path in sorted(SPECS.glob("*/chart.yaml")) if SPECS.is_dir() else []:
        if feature and path.parent.name != feature:
            continue
        loaded = load_yaml(path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            return loaded, path.parent.name
    return {}, ""


def features() -> list[str]:
    """Every feature under `specs/`, charted or not. What the chart covers is a subset of this."""
    return sorted(path.name for path in SPECS.iterdir() if path.is_dir()) if SPECS.is_dir() else []


def uncharted(answering: str, charted: dict | None = None) -> list[str]:
    """The features this answer is **not** about, and that no chart covers either.

    A project with two features and one chart answers for the charted one and says nothing about the
    other, which is how `/sail <feature>` on an uncharted feature got the charted feature's schedule:
    every slice it asked about came back queued or blocked, because they are in a chart that is not its.
    """
    charts = {path.parent.name for path in SPECS.glob("*/chart.yaml")} if SPECS.is_dir() else set()
    # A further feature's slices are rows on this chart, so the chart does cover it and the answer is about it.
    charts |= set(slice_features(charted)) if charted else set()
    return [name for name in features() if name != answering and name not in charts]


def log_paths(feature: str) -> list[Path]:
    """Every log a mark can be set in: the feature's deck logs, and every machine's harbour log.

    Every machine's, since there is one per machine: a mark another machine's harbourmaster carried is what
    clears a slice here, and reading only one of them would make clearance depend on which machine
    happened to carry it.
    """
    paths = [*(LOGS / feature).glob("*.jsonl")] if (LOGS / feature).is_dir() else []
    paths += [*HARBOUR_LOGS.glob("*.jsonl")] if HARBOUR_LOGS.is_dir() else []
    harbour = LOGS / "harbour.jsonl"
    if harbour.is_file():
        paths.append(harbour)
    return sorted(paths)


def lines(feature: str) -> list[dict]:
    """Every readable line of every log, in file order.

    A line of a kind this reader does not know is kept and ignored by whoever folds it: the logs hold a
    dozen kinds and will grow, and a reader that refused the unfamiliar would break every time one was
    added. A line in a *newer format* is a different matter and stops the read, because guessing which
    fields moved is how a reader reports a run that did not happen.

    **A stream's lines are read from every file that holds them.** A session working a further feature's
    slice once wrote its marks and questions to a file of the stream's name under that feature, which this
    never read: the marks stayed unset and every slice steering by them stayed blocked.
    """
    found: list[dict] = []
    held = logs.streams(ROOT)
    for path in log_paths(feature):
        beside = [one for one in held.get(path.stem, []) if one.parent != path.parent] \
            if path.parent == LOGS / feature else []
        for number, text in enumerate(logs.stream_lines([path, *beside]), start=1):
            if not text.strip():
                continue
            try:
                line = json.loads(text)
            except ValueError:
                raise SystemExit(f"clearance: {path.name}:{number} is not JSON. A log with a line nobody "
                                 f"can read is a log that answers wrongly rather than not at all.") from None
            if not isinstance(line, dict):
                continue
            if line.get("v") != V:
                raise SystemExit(f"clearance: {path.name}:{number} says v{line.get('v')} and this reader "
                                 f"knows v{V}. Run `slipwai upgrade`.")
            found.append(line)
    return found


def marks_set(feature: str) -> set[str]:
    """Every mark some slice has set, from every fairway's deck log and from the harbour log."""
    return folded(lines(feature)).marks


class Folded:
    """What the logs say about every slice, read once. Every field is folded from lines and none is a status.

    A plain class rather than a dataclass: this script is loaded by path, outside `sys.modules`, by the
    tests and by anything else that runs it without importing it, and a dataclass resolving its own
    annotations needs the module it is in to be registered.
    """

    def __init__(self) -> None:
        #: Each mark that is set, by whichever slice and whichever log.
        self.marks: set[str] = set()
        #: The `mark-set` line that set each mark, so a baselined one can be told from an earned one.
        self.set_by: dict[str, dict] = {}
        self.claimed: dict[str, str] = {}  # slice -> when
        #: The band each claim was for, where its line says. A `prepare` claim is spent at the slice's marks.
        self.claimed_band: dict[str, str] = {}
        #: Slices whose claim is read off a dispatch ledger line rather than a `claimed` one.
        self.ledgered: set[str] = set()
        self.merged: dict[str, str] = {}  # slice -> commit
        #: Slices whose merge is read off git rather than a `merged` line.
        self.merged_in_git: set[str] = set()
        self.verdict: dict[str, str] = {}  # slice -> the hand's last verdict
        #: Capabilities a person's demo is owed for and has not accepted: `demo-due` without a later `accepted`.
        #: Only where `demos` is `person`; under `hand` the hand's verdict was the acceptance and this stays empty.
        self.demo_due: set[str] = set()
        #: Open questions per slice: a `question` still owed an answer (`logs.unanswered`).
        self.questions: dict[str, list[tuple[str, str]]] = {}
        self.parked: dict[str, str] = {}  # fairway -> why
        #: Slices held by a park of their own — a `parked` line naming a `slice` — which hold no sibling.
        self.slice_parked: dict[str, str] = {}
        #: The parks above that lift by themselves — `cause: limit`, or an `until` still ahead — by the
        #: instant they lift. Nobody is asked anything by one of these, so a slice held by one is `paused`
        #: and not `awaiting-decision`: the fleet-status plan's one word for the recap voyage's eight parks.
        self.paused: dict[str, str] = {}  # fairway -> until
        self.slice_paused: dict[str, str] = {}  # slice -> until
        #: Every slice any line names at all. A done slice with none is one that shipped before marks were logged.
        self.mentioned: set[str] = set()
        #: Slices whose marks `--baseline-marks` recorded: shipped before the mark log, and never work again.
        self.baselined: set[str] = set()


def demos_setting(root: Path | None = None) -> str:
    """`.specify/cruise.json`'s `demos`: `hand`, the default, or `person`. Under `hand` the hand's verdict at
    a capability's walk is its acceptance, so no slice ever waits on a person's demo; under `person` one
    does, until an `accepted` line a person's word wrote — one the hand wrote is the last reading before it."""
    try:
        held = json.loads(((root or ROOT) / ".specify" / "cruise.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return HAND_DEMOS
    return PERSON_DEMOS if isinstance(held, dict) and held.get("demos") == PERSON_DEMOS else HAND_DEMOS


def folded(found: list[dict], demos: str | None = None) -> Folded:
    """The fold. Order matters for every pair that answers each other — an `accepted` closes the `demo-due`
    for its capability, a `claimed` lifts its fairway's park — but not for a question, which is open by
    `logs.unanswered` whatever came first. `demos` is who accepts a capability, read from the project where it
    is not given."""
    person = (demos or demos_setting()) == PERSON_DEMOS
    state = Folded()
    slice_park_at: dict[str, tuple[str, str]] = {}
    park_at: dict[str, str] = {}
    receipts: set[tuple[str, str]] = set()
    for line in found:
        kind, slice_id = line.get("kind"), str(line.get("slice") or "")
        if slice_id:
            state.mentioned.add(slice_id)
        if kind == MARK_SET and line.get("mark"):
            state.marks.add(str(line["mark"]))
            state.set_by[str(line["mark"])] = line
            if line.get("provenance") == BASELINE and slice_id:
                state.baselined.add(slice_id)
        elif kind == "claimed" and slice_id:
            state.claimed[slice_id] = str(line.get("t", ""))
            state.claimed_band[slice_id] = str(line.get("band") or "")
            state.slice_parked.pop(slice_id, None)
            state.parked.pop(str(line.get("fairway", "")), None)
            state.slice_paused.pop(slice_id, None)
            state.paused.pop(str(line.get("fairway", "")), None)
        elif kind == "merged" and slice_id:
            state.merged[slice_id] = str(line.get("commit", ""))
        elif kind == "demo" and slice_id:
            state.verdict[slice_id] = str(line.get("verdict", ""))
        elif kind == "demo-due" and person:
            state.demo_due.add(str(line.get("capability", "")))
        elif kind == "accepted" and line.get("by") != DEMO_HAND:
            state.demo_due.discard(str(line.get("capability", "")))
        elif kind == "parked" and slice_id:
            state.slice_parked[slice_id] = str(line.get("why", ""))
            slice_park_at[slice_id] = (str(line.get("fairway", "")), str(line.get("t", "")))
            if resting(line):
                state.slice_paused[slice_id] = str(line.get("until") or "")
            else:
                state.slice_paused.pop(slice_id, None)
        elif kind == "parked":
            state.parked[str(line.get("fairway", ""))] = str(line.get("why", ""))
            park_at[str(line.get("fairway", ""))] = str(line.get("t", ""))
            if resting(line):
                state.paused[str(line.get("fairway", ""))] = str(line.get("until") or "")
            else:
                state.paused.pop(str(line.get("fairway", "")), None)
        elif kind == "cleared":
            receipts.add((str(line.get("fairway", "")), str(line.get("parked", ""))))
    # The questions still owed an answer, by `logs.unanswered`, the rule the board and the captain read: a
    # `decision` carrying the id, or the harbourmaster's `question-met`. Only a decision closed one here
    # before, so a question met another way held its slice and its capability's gates for good (#172).
    read = [logs.Entry(kind=str(line.get("kind") or ""), fields=line, t=str(line.get("t") or "")) for line in found
            if line.get("kind") in ("question", "decision", "question-met")]
    for asked in logs.unanswered([e for e in read if e.fields.get("slice") and e.fields.get("id")], read):
        state.questions.setdefault(str(asked.fields["slice"]), []).append(
            (str(asked.fields["id"]), str(asked.fields.get("what", ""))))
    # A park the harbourmaster has receipted is answered, as `logs.open_parks` reads it for the captain. After
    # the loop, because the receipt is in the harbour log and that is read after every deck log.
    for slice_id, at in slice_park_at.items():
        if at in receipts:
            state.slice_parked.pop(slice_id, None)
            state.slice_paused.pop(slice_id, None)
    for fairway, t in park_at.items():
        if (fairway, t) in receipts:
            state.parked.pop(fairway, None)
            state.paused.pop(fairway, None)
    return state


def resting(line: dict) -> bool:
    """Whether a park lifts by itself: the harness refused the run (`cause: limit`), or it carries an
    `until` still ahead. The clock is read once per fold, which is what the board does too."""
    if str(line.get("cause") or "") == "limit":
        return True
    until = str(line.get("until") or "")
    return bool(until) and until > datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(*argv: str) -> str:
    """One git query against this checkout, or nothing where there is no git or no answer."""
    try:
        done = subprocess.run(["git", *argv], cwd=ROOT, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout if done.returncode == 0 else ""


def trunk() -> str:
    for candidate in ("origin/main", "origin/master", "main", "master"):
        if git("rev-parse", "--verify", "--quiet", candidate).strip():
            return candidate
    return ""


def dispatch_starts() -> dict[str, dict]:
    """The latest line per slice saying it was started, from every committed dispatch ledger.

    Every feature's ledger and not only the charted one, because a ledger is named for the feature the run
    was dispatched under and a slice id means one thing on the chart that holds it. A line that cannot be
    read is skipped here rather than stopping the answer: `check-dispatch` is the gate on the ledger's
    shape, and this only asks it whether something was started.
    """
    paths = sorted((ROOT / ".slipwai/dispatch").rglob("*.jsonl")) if (ROOT / ".slipwai/dispatch").is_dir() else []
    paths += sorted(SPECS.glob("*/dispatch-ledger.jsonl")) if SPECS.is_dir() else []
    rows: list[dict] = []
    for path in paths:
        for text in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                row = json.loads(text)
            except ValueError:
                continue
            if isinstance(row, dict) and row.get("slice") and row.get("outcome") in STARTED:
                rows.append(row)
    found: dict[str, dict] = {}
    for row in sorted(rows, key=lambda one: str(one.get("t", ""))):
        found[str(row["slice"])] = row
    return found


def merged_branches(slice_ids: list[str]) -> dict[str, str]:
    """The slices whose `slice/<id>` branch trunk merged, each with the merge commit. Read from git alone.

    A first-parent merge on trunk whose subject names the branch — `Merge pull request #39 from
    owner/slice/SB10B`, `Merge branch 'slice/SB10B'` — which still holds after the forge deletes the branch.
    First-parent only, so a merge of trunk *into* a slice branch, which trunk's history also holds once the
    slice lands, is never read as the slice landing. **The subject and not the branch tip**: a slice branch
    cut from another one and not yet worked on has that one's tip, and reading tips marked it merged with
    its parent the first time this ran against a real run.
    """
    base = trunk()
    if not base or not slice_ids:
        return {}
    patterns = {slice_id: re.compile(rf"(?<![\w-])slice/{re.escape(slice_id)}(?![\w-])") for slice_id in slice_ids}
    found: dict[str, str] = {}
    for line in git("log", "--first-parent", "--merges", f"-n{MERGES_READ}", "--format=%H%x1f%s",
                    base).splitlines():
        commit, _, subject = line.partition("\x1f")
        for slice_id, pattern in patterns.items():
            if slice_id not in found and pattern.search(subject):
                found[slice_id] = commit.strip()
    return found


def with_evidence(charted: dict, state: Folded) -> Folded:
    """The fold with what git and the dispatch ledgers say added, where no log line already says it."""
    slices = [str(slice_id) for slice_id in (charted.get("slices") or {})]
    for slice_id, commit in merged_branches([one for one in slices if one not in state.merged]).items():
        state.merged[slice_id] = commit
        state.merged_in_git.add(slice_id)
    for slice_id, row in dispatch_starts().items():
        if slice_id not in slices or slice_id in state.merged or slice_id in state.claimed:
            continue
        state.claimed[slice_id] = str(row.get("t", ""))
        state.claimed_band[slice_id] = str(row.get("band") or "")
        state.ledgered.add(slice_id)
    return state


def observed(charted: dict) -> set[str]:
    """Every slice the chart records as `observed`, which is every slice that is not work.

    An `observed` slice says *this is what the code already does*. Nobody builds it, so nobody is offered
    it — and a later slice that steers by what it sets is cleared the moment the chart is drawn, because
    the behaviour it waits on shipped before this model existed. It owes the model gate the same evidence
    an implemented slice owes — code and scenarios that exist — which is what makes it a record and not a
    way past clearance.
    """
    return {str(slice_id) for slice_id, entry in (charted.get("slices") or {}).items()
            if isinstance(entry, dict) and entry.get("observed") is True}


def already_set(charted: dict) -> set[str]:
    """The marks an `observed` slice sets, which no deck log will ever carry a `mark-set` line for."""
    return {str(mark) for slice_id in observed(charted)
            for mark in (charted.get("slices") or {}).get(slice_id, {}).get("sets") or []}


#: The patterns that fold whatever exists: a view or an automation reads many events and renders — or
#: acts on — the ones that have happened, so it has clearance when one mark it steers by is set, and a mark
#: its story gives (feedback-points plan, D4) is not waited on at all. recap's LB12 steered by fifteen marks
#: and sat at row 17 of 34 behind every one of them; PR1's two `reads` meant *either* and were read as
#: *both*. A `state-change` and a `translation` are unchanged: what they read, they read whole.
ANY_OF = ("state-view", "automation")
#: What a wait says where two slices wait on each other, which a captain reads to raise it with a person.
KNOT = "each waits on the other, so neither can ever start"
#: Where each berth's worktrees are listed from, once per query: a story is written in the berth at the
#: preparation band and is not on trunk until the slice merges, so it is read from wherever it is.
CHECKOUTS: list[Path] = []


def article(word: str) -> str:
    return "an" if word[:1].lower() in "aeiou" else "a"


def pattern_of(charted: dict, slice_id: str) -> str:
    entry = (charted.get("slices") or {}).get(slice_id)
    return str(entry.get("pattern") or "") if isinstance(entry, dict) else ""


def checkouts() -> list[Path]:
    """This checkout first, then every other worktree of the same repository — the berths."""
    if not CHECKOUTS:
        listed = git("worktree", "list", "--porcelain")
        others = [Path(line[9:]) for line in listed.splitlines() if line.startswith("worktree ")]
        CHECKOUTS.extend([ROOT, *(one for one in others if one.resolve() != ROOT.resolve())])
    return CHECKOUTS


def given_by(charted: dict, slice_id: str) -> set[str]:
    """The marks this slice's story gives — `given[].event` in its `try-it.json`, read from the checkout or
    from the berth that holds it — which it therefore does not wait for. A story not yet written gives
    nothing, and a story that cannot be read gives nothing either: `check-try` is where that is refused."""
    feature = feature_of_slice(slice_id, charted)
    for where in checkouts():
        path = where / f"specs/{feature}/slices/{slice_id}/try-it.json"
        if not path.is_file():
            continue
        try:
            story = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return set()
        given = story.get("given") if isinstance(story, dict) else None
        return {str(one.get("event")) for one in given if isinstance(one, dict) and one.get("event")} \
            if isinstance(given, list) else set()
    return set()


def fold_note(charted: dict, settled: set[str], slice_id: str) -> str:
    """For a view or an automation, which of its marks are set, given and unset — so a reader sees why the
    slice may start before everything it folds exists. Empty for every other pattern."""
    pattern = pattern_of(charted, slice_id)
    if pattern not in ANY_OF:
        return ""
    marks = steered_by(charted, slice_id)
    is_set = [mark for mark in marks if mark in settled]
    given = [mark for mark in marks if mark not in settled and mark in given_by(charted, slice_id)]
    unset = [mark for mark in marks if mark not in settled and mark not in given]
    owed = set_behind(charted, slice_id, unset)
    unset = [mark for mark in unset if mark not in owed]
    said = [f"{article(pattern)} {pattern} folding {len(marks)} marks: {len(is_set)} set"
            + (f" ({said_list(is_set)})" if is_set else "")]
    if given:
        said.append(f"{len(given)} given by its story ({said_list(given)})")
    if owed:
        said.append(f"{len(owed)} set only by a slice that waits on this one ({said_list(owed)}), so its "
                    f"story has to give {'it' if len(owed) == 1 else 'them'}")
    if unset:
        said.append(f"{len(unset)} unset and folded once they exist ({said_list(unset)})")
    return "; ".join(said)


def steered_by(charted: dict, slice_id: str) -> list[str]:
    entry = (charted.get("slices") or {}).get(slice_id)
    steers = entry.get("steers_by") if isinstance(entry, dict) else None
    return [str(mark) for mark in steers] if isinstance(steers, list) else []


def sets_of(charted: dict, slice_id: str) -> list[str]:
    entry = (charted.get("slices") or {}).get(slice_id)
    sets = entry.get("sets") if isinstance(entry, dict) else None
    return [str(mark) for mark in sets] if isinstance(sets, list) else []


def setter_of(charted: dict, mark: str) -> str | None:
    for slice_id, entry in (charted.get("slices") or {}).items():
        if isinstance(entry, dict) and mark in [str(name) for name in entry.get("sets") or []]:
            return str(slice_id)
    return None


def behind(charted: dict, slice_id: str) -> set[str]:
    """Every slice that waits on this one in the slice graph, at any remove."""
    depends, _ = slice_graph(charted)
    found: set[str] = set()
    reach = [slice_id]
    while reach:
        at = reach.pop()
        for other, needs in depends.items():
            if at in needs and other not in found and other != slice_id:
                found.add(other)
                reach.append(other)
    return found


def set_behind(charted: dict, slice_id: str, marks: list[str]) -> list[str]:
    """The marks of these whose setter waits on this slice in the slice graph, so cannot set them first.

    manda's S146 was the view that created a screen and S135 the state-change that extended it, so the split
    made S135 depend on S146; S146 steered by the one mark S135 sets. Each waited on the other, both captains
    said *nothing to start*, and nothing said why. A mark set behind a slice is never set before it."""
    waiting = behind(charted, slice_id)
    return [mark for mark in marks if setter_of(charted, mark) in waiting] if waiting else []


def migration_hold(charted: dict, slice_id: str) -> str | None:
    """The sentence a crossing's record holds this slice with, or None. A record that cannot be read is a
    hold too: an unreadable migration is not one that is finished."""
    # Resolved here and not at import: a test, and a board reading another checkout, point `ROOT` elsewhere.
    migration = ROOT / ".slipwai/migration.json"
    if not migration.is_file():
        return None
    try:
        state = json.loads(migration.read_text(encoding="utf-8"))
        if state.get("v") != 1 or not isinstance(state.get("features"), dict):
            return "migration state is newer or unreadable; run `slipwai upgrade` then `python3 scripts/check-migration.py`"
        record = state["features"].get(str(charted.get("feature") or ""), {"proposed": [], "unplaced": []})
        if not isinstance(record, dict) or not all(isinstance(record.get(key), list) and
                all(isinstance(name, str) and name for name in record[key]) for key in ("proposed", "unplaced")):
            raise ValueError("malformed migration feature")
        fairway = (charted.get("slices") or {})[slice_id].get("fairway")
        if fairway in (record.get("proposed") or []) or slice_id in (record.get("unplaced") or []):
            return f"{slice_id}'s fairway needs confirmation; run `python3 scripts/check-migration.py --confirm`"
    except (OSError, ValueError, TypeError, AttributeError):
        return "migration state is unreadable; restore .slipwai/migration.json then run `python3 scripts/check-migration.py`"
    return None


#: Where the slice graph is read from, cached against each file's mtime: `position` asks once per slice,
#: and a chart of twenty-three slices re-parsing the model twenty-three times is a board that is slow for
#: nothing. Keyed by path and mtime, so a model edited mid-run is read again at the next question.
GRAPHS: dict[tuple[str, float, float], tuple[dict[str, list[str]], dict[str, set[str] | None]]] = {}
#: How a row of the split's slice graph names a run of slices — `L02–L23` — and how it names the rest.
#: An en dash or the word `to` and never a hyphen, because a hyphen is inside ids like `ORD-01`.
RUN = re.compile(r"([A-Za-z][\w.-]*?)(\d+)\s*(?:–|—|\bto\b)\s*\1?(\d+)")
#: What a cell of either column says when it declares nothing: no dependency in `depends_on`, and no
#: restriction in `parallel_ok_with` — the same meaning in both, because the template offers one placeholder
#: for both and an agent filling it in will use it in both. A 38-slice fairway ran one slice at a time all
#: night because this file once read `—` in `parallel_ok_with` as *runs beside nothing* while the template
#: offered it as *none*.
NONE_CELLS = ("", "—", "-", "–", "none", "n/a")
#: The one word for *runs beside nothing*. A word and never a placeholder, so that the cautious answer is
#: written on purpose — and `check-chart` asks for the decision that says why.
ALONE = "alone"


def feature_of(charted: dict) -> str:
    """The feature this chart is for: its own `feature` key, which `make chart` writes, else the first
    charted feature — the one `chart()` would have read, which is the one every caller here was handed."""
    named = str(charted.get("feature") or "")
    return named or chart()[1]


def feature_of_slice(slice_id: str, charted: dict | None = None, chart_feature: str = "") -> str:
    """The feature that holds this slice's own files: its chart row's `feature` key, else the chart's.

    There is one chart, written under the first feature, and a further feature's slices are rows on it, each
    naming its feature. Everything a slice keeps — its story, its plan, its stage record — is under that
    feature, and a reader that took the chart's found none of it. Read off the row and never searched for.
    `chart_feature` is the chart's, for a caller that was handed it with the chart and need not ask again.
    """
    charted = chart()[0] if charted is None else charted
    entry = (charted.get("slices") or {}).get(slice_id)
    named = str(entry.get("feature") or "") if isinstance(entry, dict) else ""
    return named or chart_feature or feature_of(charted)


def slice_features(charted: dict) -> list[str]:
    """Every feature with a slice on this chart, the chart's own first, then in the order the rows name them."""
    home = feature_of(charted)
    return list(dict.fromkeys([home, *(feature_of_slice(str(slice_id), charted, home)
                                       for slice_id in charted.get("slices") or {})]))


def ids_in(cell: str, known: list[str], rest: list[str]) -> list[str]:
    """The slice ids one cell of the slice graph names, in chart order: each id written, each run written
    as `A–B`, and `all others` as every slice no other row's first cell named."""
    found: set[str] = set()
    for slice_id in known:
        if re.search(rf"(?<![\w-]){re.escape(slice_id)}(?![\w-])", cell):
            found.add(slice_id)
    for prefix, low, high in RUN.findall(cell):
        for slice_id in known:
            tail = slice_id[len(prefix):] if slice_id.startswith(prefix) else ""
            if tail.isdigit() and int(low) <= int(tail) <= int(high):
                found.add(slice_id)
    if "all others" in cell.lower() or "all other" in cell.lower():
        found.update(rest)
    return [slice_id for slice_id in known if slice_id in found]


class GraphRow(NamedTuple):
    """One row of a split's `## Slice graph`, read: the slices its first cell names, what they depend on,
    whom they may run beside (None where the cell restricts nothing), and the cells as written."""

    feature: str
    slices: list[str]
    depends: list[str]
    beside: set[str] | None
    cells: list[str]


def parallel_cell(said: str, mine: list[str], known: list[str], rest: list[str]) -> set[str] | None:
    """What one `parallel_ok_with` cell allows: None for a placeholder, which restricts nothing; the empty
    set for `alone`; the row's own slices for `each other`; else the ids it names."""
    lowered = said.strip().strip("`").lower()
    if lowered in NONE_CELLS:
        return None
    if lowered == ALONE:
        return set()
    if "each other" in lowered:
        return set(mine)
    return set(ids_in(said, known, rest))


def graph_rows(charted: dict) -> list[GraphRow]:
    """Every row of every split's `## Slice graph` this chart has slices in, read the one way the fleet,
    the gate and the filler all read it. Uncached: `slice_graph` caches what it folds from these."""
    home = feature_of(charted)
    known = [str(slice_id) for slice_id in (charted.get("slices") or {})]
    found: list[GraphRow] = []
    for feature in slice_features(charted):
        split = SPECS / feature / "story-split.md"
        if not split.is_file():
            continue
        own = [slice_id for slice_id in known if feature_of_slice(slice_id, charted, home) == feature]
        rows = table_rows(split.read_text(encoding="utf-8", errors="replace"))
        named = {slice_id for cells in rows if "all other" not in cells[0].lower()
                 for slice_id in ids_in(cells[0], own, [])}
        rest = [slice_id for slice_id in own if slice_id not in named]
        for cells in rows:
            mine = ids_in(cells[0], own, rest)
            deps = [] if cells[1].lower() in NONE_CELLS else ids_in(cells[1], known, [])
            beside = parallel_cell(cells[2], mine, known, rest) if len(cells) > 2 else None
            found.append(GraphRow(feature, mine, deps, beside, cells))
    return found


def table_rows(text: str) -> list[list[str]]:
    """The body rows of the `## Slice graph` table in a split's text, each as its stripped cells."""
    rows: list[list[str]] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("#"):
            inside = line.strip().lstrip("#").strip().lower() == "slice graph"
            continue
        if inside and line.strip().startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0].lower() != "slice" and not set(cells[0]) <= set("-: "):
                rows.append(cells)
    return rows


#: What marks the decision that a fairway's slices run one at a time, or that the column was filled for a
#: reviewer: its heading or `Question` names the column or the question it answers.
BESIDE_QUESTION = re.compile(r"parallel[_ ]ok[_ ]with|run (?:beside|alongside|together|at once)|one at a time",
                             re.IGNORECASE)


def beside_decisions(feature: str) -> list[str]:
    """The entries in a feature's `decisions.md` that answer which of its slices may run beside which."""
    log = SPECS / feature / "decisions.md"
    if not log.is_file():
        return []
    found = []
    for entry in re.split(r"^(?=## )", log.read_text(encoding="utf-8", errors="replace"), flags=re.M):
        heading = entry.split("\n", 1)[0]
        question = next((line for line in entry.splitlines() if line.startswith("- **Question:**")), "")
        if entry.startswith("## ") and BESIDE_QUESTION.search(heading + question):
            found.append(entry)
    return found


class Serialised(NamedTuple):
    """A fairway the slice graph keeps to one slice at a time, and why: `unfilled` where every row's
    `parallel_ok_with` is a placeholder (the column was never filled in), `barred` where it is filled and
    no two of the fairway's slices may run together."""

    feature: str
    fairway: str
    slices: list[str]
    rows: list[str]
    why: str


def serialised(charted: dict) -> list[Serialised]:
    """Every fairway of two or more slices whose split either never filled `parallel_ok_with` or bars every
    pair of its slices from running together — the two ways a fairway runs one slice at a time without
    anyone having decided it. `check-chart` refuses each unless `beside_decisions` holds an entry for it."""
    fairway_of_slice = {str(one): str((body or {}).get("fairway", ""))
                        for one, body in (charted.get("slices") or {}).items()}
    rows = graph_rows(charted)
    _, parallel = slice_graph(charted)
    found: list[Serialised] = []
    for fairway in dict.fromkeys(fairway_of_slice.values()):
        mine = [one for one, named in fairway_of_slice.items() if named == fairway]
        if len(mine) < 2:
            continue
        written = [row for row in rows if set(row.slices) & set(mine)]
        if not written:
            continue
        features = sorted({row.feature for row in written})
        cells = [" | ".join(row.cells[:3]) for row in written]
        if all(len(row.cells) > 2 and row.beside is None and row.cells[2].strip().strip("`").lower() in NONE_CELLS
               for row in written):
            found.append(Serialised(", ".join(features), fairway, mine, cells, "unfilled"))
        elif not any(independent(parallel, one, other) for index, one in enumerate(mine) for other in mine[index + 1:]):
            found.append(Serialised(", ".join(features), fairway, mine, cells, "barred"))
    return found


def held_to_one(charted: dict, states: dict[str, tuple[str, str]], claimed: set[str]) -> dict[str, list[str]]:
    """Each fairway with a slice in flight and ready slices waiting only because the slice graph will not let
    them run beside it: the fairway, and the slices it is holding back. The board says this in words, since
    a fairway doing this looks exactly like one working normally."""
    _, parallel = slice_graph(charted)
    fairway_of_slice = {str(one): str((body or {}).get("fairway", ""))
                        for one, body in (charted.get("slices") or {}).items()}
    held: dict[str, list[str]] = {}
    for fairway in dict.fromkeys(fairway_of_slice.values()):
        mine = [one for one, named in fairway_of_slice.items() if named == fairway]
        flying = [one for one in mine if (states.get(one) or ("",))[0] in ("running", "awaiting-demo")
                  or (one in claimed and (states.get(one) or ("",))[0] in BANDS)]
        waiting = [one for one in mine if one not in flying and (states.get(one) or ("",))[0] in BANDS]
        if flying and waiting and all(any(not independent(parallel, one, other) for other in flying)
                                      for one in waiting):
            held[fairway] = waiting
    return held


def slice_graph(charted: dict) -> tuple[dict[str, list[str]], dict[str, set[str] | None]]:
    """(each slice's `depends_on`, each slice's `parallel_ok_with` or None where nothing declares one).

    Read where `commands/sail.md`'s *Ready-set selection* says the graph is — each slice's `depends_on` in
    `docs/event-model/model.yaml` on the event profile, or `## Slice graph` in the split — and from nowhere
    else, so the rule a person reads and the rule the fleet runs are one rule. The model wins for a slice it
    lists, being structured and checked by `check-model`; the split's table answers for the rest, and is the
    only place `parallel_ok_with` is written at all. A table row may name one slice, several, a run of them
    (`L02–L23`) or `all others`; its `parallel_ok_with` may name ids, `each other` (the row's own slices),
    `alone` (runs beside nothing), or `—`, which restricts nothing — exactly as `—` in `depends_on` depends on
    nothing. One symbol, one meaning, in both columns and in the template that offers it.

    **Absent is not a refusal.** A slice no row names has no dependencies here and declares no
    `parallel_ok_with`, so the page's own rule answers for it — slices that share only a contract are
    independent — which is what this file did before it read the graph at all.

    **Each feature with slices on the chart has a split of its own**, and a row's first cell names that
    feature's slices: `all others` in a later feature's split is the rest of that feature, never of the chart.
    What a row depends on may be any slice on the chart, since a later feature builds on an earlier one's.
    """
    known = [str(slice_id) for slice_id in (charted.get("slices") or {})]
    model = ROOT / "docs/event-model/model.yaml"
    splits = {feature: SPECS / feature / "story-split.md" for feature in slice_features(charted)}

    def stamp(path: Path) -> float:
        try:
            return path.stat().st_mtime
        except OSError:
            return 0.0

    key = (f"{'|'.join(map(str, splits.values()))}|{','.join(known)}", stamp(model),
           sum(stamp(split) for split in splits.values()))
    if key in GRAPHS:
        return GRAPHS[key]
    depends: dict[str, list[str]] = {}
    parallel: dict[str, set[str] | None] = {}
    for row in graph_rows(charted):
        for slice_id in row.slices:
            depends[slice_id] = [dep for dep in row.depends if dep != slice_id]
            parallel[slice_id] = None if row.beside is None else row.beside - {slice_id}
    if model.is_file():
        try:
            loaded = load_yaml(model.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - a model that will not parse is `check-model`'s to refuse
            loaded = None
        for item in (loaded.get("slices") if isinstance(loaded, dict) else None) or []:
            if isinstance(item, dict) and str(item.get("id", "")) in known and "depends_on" in item:
                listed = item.get("depends_on")
                depends[str(item["id"])] = [str(dep) for dep in listed] if isinstance(listed, list) else []
    GRAPHS[key] = (depends, parallel)
    return depends, parallel


def is_done(folded_logs: Folded, done: frozenset[str] | set[str], slice_id: str) -> bool:
    """Whether a slice is done by the same evidence `position` reads: merged, baselined, or shipped
    before the mark log. What a `depends_on` waits for."""
    return (slice_id in folded_logs.merged or slice_id in folded_logs.baselined
            or (slice_id in done and slice_id not in folded_logs.mentioned))


def independent(parallel: dict[str, set[str] | None], one: str, other: str) -> bool:
    """Whether two ready slices may run at once: neither's `parallel_ok_with` leaves the other out.

    Undeclared is independent, which is the page's rule — slices that share only a contract need not wait
    for each other. A declaration narrows that and never widens it: a slice whose row says `alone` runs
    beside nothing, and one that names its siblings runs beside those alone. A row saying `—` declares
    nothing, as `—` in `depends_on` does.
    """
    mine, theirs = parallel.get(one), parallel.get(other)
    return (mine is None or other in mine) and (theirs is None or one in theirs)


def cleared(charted: dict, settled: set[str], slice_id: str) -> bool | str:
    """`True`, or the sentence saying what this slice waits on and who owes it.

    Every missing mark, not the first: a fairway told one blocker at a time is a fairway blocked once per
    blocker. A slice the chart does not name is refused rather than cleared, because answering yes for an
    uncharted slice would clear anything anybody asked about.
    """
    if slice_id not in (charted.get("slices") or {}):
        return f"{slice_id} is not on the chart, so nothing says what it steers by"
    held = migration_hold(charted, slice_id)
    if held:
        return held
    marks = steered_by(charted, slice_id)
    waiting = [mark for mark in marks if mark not in settled]
    if not waiting:
        return True
    pattern = pattern_of(charted, slice_id)
    if pattern in ANY_OF:
        # One set, or every waiting one given: a view folds what exists and its story seeds the rest.
        # A mark set behind this slice is never set before it, so it is the story's to give, not a wait.
        given = given_by(charted, slice_id)
        seeded = given | set(set_behind(charted, slice_id, waiting))
        if len(waiting) < len(marks) or all(mark in seeded for mark in waiting):
            return True
        owed = [f"{mark} (set by {setter_of(charted, mark)})" if setter_of(charted, mark)
                else f"{mark} (no slice sets it — the chart is wrong)" for mark in waiting]
        return (f"{slice_id} is {article(pattern)} {pattern} steering by {', '.join(owed)}; none is set yet and its story gives "
                f"{said_list(sorted(given & set(waiting))) or 'none of them'}. It has clearance once one is set, "
                f"or once its try-it.json gives the rest")
    owed = [f"{mark} (set by {setter_of(charted, mark)})" if setter_of(charted, mark)
            else f"{mark} (no slice sets it — the chart is wrong)" for mark in waiting]
    knot = set_behind(charted, slice_id, waiting)
    if knot:
        who = said_list(sorted({str(setter_of(charted, mark)) for mark in knot}))
        return (f"{slice_id} steers by {', '.join(owed)}, and {who} waits on {slice_id} in the slice graph: "
                f"{KNOT}. The split has to change — drop the `depends_on`, or move what {slice_id} needs")
    return f"{slice_id} steers by {', '.join(owed)}, and none of those is set yet"


def preferred_fairways(config: Path) -> list[str]:
    """The fairway order the harbour holds — `fairways` in `harbour.json`, set while a run is going.

    Read on every query rather than once, because that is the point of it: a person moves a stream up at
    half past three and the next boundary is where it takes effect.
    """
    try:
        held = json.loads(config.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return []
    wanted = held.get("fairways") if isinstance(held, dict) else None
    return [str(name) for name in wanted] if isinstance(wanted, list) else []


def fairway_order(charted: dict, preferred: list[str]) -> list[str]:
    """Every fairway the chart names, in the order their captains are lit — slice 18.2.

    **The `fairways` block's order, and the harbour's answer over it.** With fewer berths than fairways,
    which captain is lit is which stream the run makes progress on at all, so it is a priority and is read
    from the block the split wrote rather than from wherever a fairway's first slice happens to fall. Both
    profiles write that block deliberately: `/chart` with a person present, the renderer from the model.

    `preferred` is `fairways` in `harbour.json`, which `slipwai telegraph --set fairways=billing` writes. It
    moves the names it holds to the front and does nothing else. It is **not** the list of fairways to run:
    one that silently stopped the streams it did not name would be a way to park a fairway nobody meant to
    park, and a name left behind after the chart changed would then park the lot. So the chart says which
    fairways there are, and the harbour says which of them goes first.
    """
    named = [str(name) for name in (charted.get("fairways") or {})]
    if not named:
        # A chart without the block, which `check-chart` refuses but a half-written feature can be holding.
        for body in (charted.get("slices") or {}).values():
            name = str((body or {}).get("fairway", "")) if isinstance(body, dict) else ""
            if name and name not in named:
                named.append(name)
    first = [name for name in preferred if name in named]
    return first + [name for name in named if name not in first]


def fairway_of(charted: dict) -> dict[str, str]:
    """Which fairway each slice belongs to, for a reader that has the states and not the chart."""
    return {str(slice_id): str((body or {}).get("fairway", ""))
            for slice_id, body in (charted.get("slices") or {}).items()}


def order_reasons(charted: dict) -> list[tuple[str, str]]:
    """Every slice in the chart's own order, with what that position is read off — slice 18.1.

    The order of the `slices` block is the order every captain takes them in: `next_slice` walks it top to
    bottom, the ready set is in it, and merges inside a fairway are in it. It was written by the split as a
    side effect of writing the rows, so the one decision that governs what the whole loop does next was the
    only one nobody argued. This is what the split reads out to propose it, and a proposal is an order with
    a reason per row — the `/chart` rule, applied to the stage that commits the running order.

    Three clauses, in the order a person weighs them. **What holds it** is the hard constraint and comes
    first: a row cannot go above the slices that set the marks it steers by, whatever anybody prefers.
    **What waits on it** is the judgement the proposal is actually about — a slice four siblings steer by
    is a slice that unblocks a fairway by going early. **Where it falls in its capability** is last and is
    the reason not to shuffle rows purely by weight: a capability is what a person's demo is of, so a
    capability's slices finishing together is worth more than the odd slice starting sooner.
    """
    slices = charted.get("slices") or {}
    waited_on: dict[str, int] = {}
    for body in slices.values():
        for mark in (body or {}).get("steers_by") or []:
            waited_on[str(mark)] = waited_on.get(str(mark), 0) + 1
    seen: dict[str, str] = {}
    found: list[tuple[str, str]] = []
    for slice_id, body in slices.items():
        slice_id, body = str(slice_id), body or {}
        if body.get("observed"):
            found.append((slice_id, "observed — already in the tree, so it is a record and not work"))
            continue
        holds = [f"{mark} ({setter_of(charted, str(mark)) or 'nobody — the chart is wrong'})"
                 for mark in body.get("steers_by") or []]
        sets = [str(mark) for mark in body.get("sets") or []]
        waiting = sum(waited_on.get(mark, 0) for mark in sets)
        capability = str(body.get("capability") or "")
        pattern = str(body.get("pattern") or "")
        said = [f"steers by {said_list(holds)}" if holds else "steers by nothing"]
        if pattern in ANY_OF and holds:
            said[0] = (f"{article(pattern)} {pattern} folding {len(holds)}: cleared when one is set or its story "
                       f"gives the rest — "
                       f"{said_list(holds)}")
        said.append(f"sets {said_list(sets)}, which "
                    f"{'nothing' if not waiting else f'{waiting} slice' + ('s' if waiting > 1 else '')} "
                    f"steers by" if sets else "sets nothing")
        if capability:
            said.append(f"first of {capability}" if capability not in seen
                        else f"{capability}, after {seen[capability]}")
            seen.setdefault(capability, slice_id)
        found.append((slice_id, "; ".join(said)))
    return found


def said_list(names: list[str]) -> str:
    """`a`, `a and b`, `a, b and c` — a list a person reads rather than one a parser does."""
    if len(names) <= 1:
        return names[0] if names else ""
    return f"{', '.join(names[:-1])} and {names[-1]}"


def cleared_slices(charted: dict, settled: set[str]) -> list[str]:
    """Every slice that may start now, in the chart's own order, which is split order.

    An `observed` slice is never among them: it is a record of what the code does, not work somebody takes,
    and a ready set that offered one would send a captain to build what is already built.
    """
    never = observed(charted)
    settled = settled | already_set(charted)
    return [str(slice_id) for slice_id in (charted.get("slices") or {})
            if str(slice_id) not in never
            and cleared(charted, settled, str(slice_id)) is True]


def reaches(charted: dict, folded_logs: Folded, slice_id: str) -> list[str]:
    """The siblings a wait on this slice reaches: every slice steering by a mark it has not set yet."""
    unset = {mark for mark in sets_of(charted, slice_id) if mark not in folded_logs.marks}
    return [str(other) for other in (charted.get("slices") or {})
            if str(other) != slice_id and unset & set(steered_by(charted, str(other)))]


def position(charted: dict, folded_logs: Folded, slice_id: str,
             done: frozenset[str] | set[str] = frozenset()) -> tuple[str, str]:
    """This slice's state, and the sentence that says why.

    `done` is the done marker's set — a register row or `status: implemented` — and it is read for two
    purposes only: to say *migration evidence required* instead of *blocked* when the setter a slice waits
    on has shipped and has no line in any log, and to keep such a slice out of the ready set, because a
    slice that shipped before the mark log is a record and not work. It never clears anything. A reader
    that cleared on a status field is the reader the first attempt had, and it said `planned` for eight
    merged slices; a slice the marker names *and* a log mentions is read from the log.
    """
    entry = (charted.get("slices") or {}).get(slice_id)
    if not isinstance(entry, dict):
        return "blocked", f"{slice_id} is not on the chart, so nothing says what it steers by"
    if slice_id in folded_logs.merged:
        source = " (read from git: trunk merged its slice branch)" if slice_id in folded_logs.merged_in_git else ""
        return "done", f"merged at {folded_logs.merged[slice_id][:8] or 'an unrecorded commit'}{source}"
    if slice_id in folded_logs.baselined:
        return "done", "shipped before the mark log; its marks were recorded by --baseline-marks, not earned by a stage"
    if slice_id in done and slice_id not in folded_logs.mentioned:
        return "done", ("the done marker says it shipped and no log has a line for it — a record from before the "
                        "mark log, not work; `--baseline-marks` records the marks it sets")
    fairway = str(entry.get("fairway", ""))
    if fairway in folded_logs.parked:
        if fairway in folded_logs.paused:
            until = folded_logs.paused[fairway] or "the harness runs sessions again"
            return "paused", f"its fairway {fairway} is paused until {until} — {folded_logs.parked[fairway]}"
        return "awaiting-decision", f"its fairway {fairway} is parked — {folded_logs.parked[fairway]}"
    if slice_id in folded_logs.slice_parked:
        if slice_id in folded_logs.slice_paused:
            until = folded_logs.slice_paused[slice_id] or "the harness runs sessions again"
            return "paused", f"it is paused until {until} — {folded_logs.slice_parked[slice_id]}"
        return "awaiting-decision", f"it is parked on its own — {folded_logs.slice_parked[slice_id]}"
    depends, _ = slice_graph(charted)
    waiting_for = [dep for dep in depends.get(slice_id, []) if dep not in observed(charted)
                   and not is_done(folded_logs, done, dep)]
    if waiting_for:
        # Rule 3 of *Ready-set selection*: ready is every `depends_on` done. Before this the fleet read
        # marks alone, and a split whose slices steer by nothing but depend on a walking skeleton offered
        # all twenty-two of them while the skeleton was still being planned.
        return "blocked", (f"{slice_id} depends on {', '.join(waiting_for)} in the slice graph, and "
                           f"{'that is' if len(waiting_for) == 1 else 'those are'} not merged yet")
    asked = folded_logs.questions.get(slice_id) or []
    if asked:
        held = ", ".join(f"{ident}: {what}" for ident, what in asked)
        reached = reaches(charted, folded_logs, slice_id)
        tail = f"; the answer unblocks {', '.join(reached)}" if reached else "; no sibling waits on it"
        return "awaiting-decision", f"a question stands open ({held}){tail}"
    settled = folded_logs.marks | already_set(charted)
    answer = cleared(charted, settled, slice_id)
    if answer is not True:
        if "migration" in answer or "check-migration" in answer:
            return "migration-evidence-required", answer
        waiting = [mark for mark in steered_by(charted, slice_id) if mark not in settled]
        unlogged = [mark for mark in waiting
                    if (who := setter_of(charted, mark)) and who in done and who not in folded_logs.mentioned]
        if unlogged:
            who = ", ".join(sorted({str(setter_of(charted, mark)) for mark in unlogged}))
            return ("migration-evidence-required",
                    f"{slice_id} steers by {', '.join(unlogged)}, set by {who}, which the done marker says shipped "
                    f"and no log has a line for — it predates the mark log. Record the evidence once with "
                    f"`python3 scripts/agents/clearance.py --baseline-marks`; nothing is cleared on the marker alone")
        asking = [f"{mark} (set by {who}, which is awaiting decision)" for mark in waiting
                  if (who := setter_of(charted, mark)) and folded_logs.questions.get(who)]
        if asking:
            return "blocked", f"{slice_id} steers by {', '.join(asking)}"
        return "blocked", answer
    own = sets_of(charted, slice_id)
    unset = [mark for mark in own if mark not in settled]
    spent = folded_logs.claimed_band.get(slice_id) == PREPARE and not unset
    if slice_id in folded_logs.claimed and not spent:
        capability = str(entry.get("capability", ""))
        if capability and capability in folded_logs.demo_due:
            return "awaiting-demo", f"its capability {capability} is due a person's demo; nothing else of it waits"
        verdict = folded_logs.verdict.get(slice_id, "")
        if verdict and verdict != "accepted":
            return "running", f"sent back at the hand's demo ({verdict}); its delegate is retrying"
        band = f"preparing — its own {', '.join(unset)} not set yet" if unset else "implementing — its own marks set"
        source = " by its dispatch ledger line" if slice_id in folded_logs.ledgered else ""
        return "running", f"claimed{source} at {folded_logs.claimed[slice_id] or 'an unrecorded instant'}; {band}"
    folding = fold_note(charted, settled, slice_id)
    folding = f" — {folding}" if folding else ""
    if unset:
        return ("preparation-ready",
                f"cleared; may prepare now — example map, the contract it sets, gaps — and implementation waits "
                f"on its own mark-set for {', '.join(unset)}{folding}")
    provenance = [mark for mark in own if (folded_logs.set_by.get(mark) or {}).get("provenance") == BASELINE]
    said = f" ({', '.join(provenance)} recorded by baseline, not earned by a stage)" if provenance else ""
    return "implementation-ready", (f"cleared and its own marks set{said}{folding}" if own
                                    else f"cleared and sets nothing, so there is nothing to settle{folding}")


def positions(charted: dict, folded_logs: Folded,
              done: frozenset[str] | set[str] = frozenset(),
              fairways: list[str] | None = None) -> dict[str, tuple[str, str]]:
    """Every slice that is work, in the order it is offered, with its state. `observed` ones are not.

    Split order, under the fairway priority — slice 18.2. `fairways` is that priority, and the sort by it
    is stable, so **within one fairway the chart's own order is untouched**: across streams the priority
    decides which gets a scarce slot, and inside one the split's order is the whole rule, which is what
    makes the merge order predictable. None leaves the rows exactly as the chart has them, which is what
    every caller that has no fairway question gets and what this did before there was one.
    """
    never = observed(charted)
    found = {str(slice_id): position(charted, folded_logs, str(slice_id), done)
             for slice_id in (charted.get("slices") or {}) if str(slice_id) not in never}
    if not fairways:
        return found
    place = {name: number for number, name in enumerate(fairways)}
    of_fairway = fairway_of(charted)
    return dict(sorted(found.items(),
                       key=lambda row: place.get(of_fairway.get(row[0], ""), len(place))))


def schedule(found: dict[str, tuple[str, str]], slots: int | None,
             claims: set[str] | None, held: str = "") -> dict[str, list[dict[str, str]]]:
    """Which slices start now, in which band, and — for every eligible slice that does not — why.

    `slots` is how many more delegates may be in flight; None is unbounded, which is a harness that said
    nothing. `claims` is what the forge's `slice/<id>` branches say is taken elsewhere; **None means the
    read failed**, and a failed read starts nothing: every slice reading as unclaimed is exactly the answer
    that lets two sessions take one, so the queue says *claims could not be read* and the host fixes the
    read before it fills a slot. Running and waiting slices are listed so the host answers the question
    that is always asked next — why is this one not going — without a second query.

    The rows are walked in the order they come in, which is the order `positions` put them in: the chart's
    own, under the fairway priority of slice 18.2. So a scarce slot goes to the stream that is meant to have
    it without this having to know what a fairway is.
    """
    start: list[dict[str, str]] = []
    queued: list[dict[str, str]] = []
    waiting: list[dict[str, str]] = []
    running: list[dict[str, str]] = []
    done: list[dict[str, str]] = []
    for slice_id, (state, why) in found.items():
        band = BANDS.get(state)
        if band is None:
            row = {"slice": slice_id, "state": state, "why": why}
            (done if state == "done" else running if state in ("running", "awaiting-demo") else waiting).append(row)
            continue
        row = {"slice": slice_id, "band": band, "state": state}
        if claims is None:
            queued.append({**row, "why": "claims could not be read — nothing is started on the strength of it"})
        elif slice_id in claims:
            queued.append({**row, "why": "claimed on the forge by another session"})
        elif held:
            queued.append({**row, "why": held})
        elif slots is not None and len(start) >= slots:
            queued.append({**row, "why": f"no slot: {slots} may start this turn and {len(start)} already have"})
        else:
            start.append({**row, "why": why})
    return {"start": start, "queued": queued, "waiting": waiting, "running": running, "done": done}


def done_marked(feature: str) -> set[str]:
    """The done marker's set, as the ladder writes it: a register row, or `status: implemented` in the model.

    Read in two places and for one reason each: to *name* a wait as migration evidence required, and to
    say which slices `--baseline-marks` may record. Never to clear a slice.
    """
    found: set[str] = set()
    # Each feature keeps a register of its own slices, so every feature with a slice on this chart is read.
    charted = chart(feature)[0]
    for home in dict.fromkeys([feature, *(slice_features(charted) if charted else [])]):
        register = SPECS / home / "slices/README.md"
        if not register.is_file():
            continue
        for text in register.read_text(encoding="utf-8").splitlines():
            if text.strip().startswith("|"):
                first = text.strip().strip("|").split("|")[0].strip().strip("`")
                if first and first[0].isalpha() and any(ch.isdigit() for ch in first) and first.lower() != "slice":
                    found.add(first.split()[0])
    model = ROOT / "docs/event-model/model.yaml"
    if model.is_file():
        loaded = load_yaml(model.read_text(encoding="utf-8"))
        slices = loaded.get("slices") if isinstance(loaded, dict) else None
        for item in slices if isinstance(slices, list) else []:
            if isinstance(item, dict) and item.get("status") == "implemented" and item.get("id"):
                found.add(str(item["id"]))
    return found


def baseline(charted: dict, done: set[str], found: list[dict], machine: str,
             write: Path | None = None) -> tuple[list[logs.Entry], str]:
    """The `mark-set` lines a crossing owes, each carrying its provenance, and the sentence for a person.

    For every done slice no log has a line for, one line per mark its `sets` names, saying `baseline` and
    what the evidence was. Written to this machine's harbour log — the log that carries marks between
    fairways, and the one place a mark set by nobody's stage belongs — and refused outright where any
    baselined line already exists: a baseline is the done set at one moment, not a way past the gate later.
    """
    if any(line.get("kind") == MARK_SET and line.get("provenance") == BASELINE for line in found):
        return [], ("a baseline was already taken; a slice finished since writes its own mark-set at its first "
                    "stage, and a second baseline would be a way past that")
    folded_logs = folded(found)
    owed: list[logs.Entry] = []
    for slice_id, entry in (charted.get("slices") or {}).items():
        slice_id = str(slice_id)
        if slice_id not in done or slice_id in folded_logs.mentioned or not isinstance(entry, dict):
            continue
        for mark in sets_of(charted, slice_id):
            if mark in folded_logs.marks:
                continue
            owed.append(logs.entry(MARK_SET, harbour=True, fairway=str(entry.get("fairway", "")), slice=slice_id,
                                   mark=mark, provenance=BASELINE, by=machine,
                                   evidence="done marker: a register row or status: implemented, read once "
                                            "by --baseline-marks"))
    if not owed:
        return [], "every done slice already has a line — nothing to baseline"
    if write is not None:
        write.parent.mkdir(parents=True, exist_ok=True)
        with open(write, "a", encoding="utf-8") as handle:
            for row in owed:
                handle.write(row.line())
    return owed, f"baselined {len(owed)} mark(s) for {len({row.fields['slice'] for row in owed})} shipped slice(s)"


def numbers_from(config: Path, running: int) -> dict[str, int | None]:
    """The telegraph's two concurrency numbers and what they bound this turn, read from `harbour.json`.

    Two numbers, because they bound two different things and a run confused them once: `boilers` is how
    many slices may run at once — one `sail-slice-watch` delegate each — and `fanout` is how many delegates
    may run *inside* one slice, the `[P]` siblings a whole-slice delegate hands to `sail-implement-shipwright`.
    `slots` is boilers less the slices already running; `tree` is the most agents the harness is asked for
    at the fan-out's widest, boilers × (1 + fanout). None where no harbour.json says — a harness that said
    nothing is not bounded here, and the page says what to do with that.
    """
    try:
        held = json.loads(config.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        held = {}
    held = held if isinstance(held, dict) else {}
    boilers = held.get("boilers") if isinstance(held.get("boilers"), int) else None
    fanout = held.get("fanout") if isinstance(held.get("fanout"), int) else None
    found: dict = {"boilers": boilers, "fanout": fanout, "running": running,
                   "slots": max(0, boilers - running) if boilers is not None else None,
                   "tree": boilers * (1 + fanout) if boilers is not None and fanout is not None else None}
    floor = held.get("disk_floor_gb")
    if isinstance(floor, (int, float)) and not isinstance(floor, bool) and floor > 0:
        try:
            free = shutil.disk_usage(config.parent).free / 1e9
        except OSError:
            free = None
        if free is not None and free < floor:
            found["slots"] = 0
            found["held"] = (f"no slot: {free:.1f} GB free is under harbour.json's disk_floor_gb {floor:g}. "
                             f"Remove a merged slice's worktree (`git worktree remove ../<project>-<id>`) "
                             f"or its dependencies, then ask again")
    return found


def slots_from(config: Path, running: int) -> int | None:
    """How many more slices this turn may start: the telegraph's `boilers` less what is already running."""
    return numbers_from(config, running)["slots"]


def numbers_line(numbers: dict[str, int | None]) -> str:
    """The one line that says what bounds what, so a host never again reads one number as the other.

    Every character in it is one cp1252 has: a Windows pipe encodes stdout with it, and a minus sign or a
    `≤` there raised mid-print and lost every line after the first.
    """
    if numbers["boilers"] is None:
        return "slots: unbounded — no `boilers` in harbour.json"
    inside = (f" · fanout {numbers['fanout']} delegate(s) inside each slice · tree <= {numbers['tree']} agents"
              if numbers["fanout"] is not None else " · no `fanout` in harbour.json")
    return (f"slots: {numbers['slots']} slice(s) may start (boilers {numbers['boilers']} - {numbers['running']} "
            f"running){inside}")


def say_order(charted: dict, feature: str, ranked: list[dict] | None = None,
              folded_logs: Folded | None = None) -> int:
    """The chart's running order with what each row is read off, for the split to propose from — 18.1.

    Reads the chart and the ranking `--feedback` makes: this is asked before any slice has started, by the
    stage that is deciding what the order should be. Everything else here answers *what may start now*,
    which is a question about a run; this one is about the decision the run will then follow. After the
    rows it says where an observable scores above the rows placed over it that add nothing a person can
    judge — recap's LB12 sat at row 17 behind twelve state-changes nothing on the chart read yet.
    """
    import feedback  # noqa: PLC0415

    rows = order_reasons(charted)
    scores = {row["slice"]: row for row in ranked or []}
    print(f"clearance: {feature} — {len(rows)} slices in the chart's order, "
          f"which is the order every captain takes them in")
    width = max((len(slice_id) for slice_id, _ in rows), default=0)
    for place, (slice_id, why) in enumerate(rows, start=1):
        fairway = str(((charted.get("slices") or {}).get(slice_id) or {}).get("fairway", ""))
        through = feedback.seen_through(charted, slice_id)
        if through and through != slice_id:
            why += f"; seen through {through}"
        elif not through and slice_id in scores:
            pass
        elif not through and not (charted.get("slices") or {}).get(slice_id, {}).get("observed"):
            why += "; seen through nothing — no observable reads what it sets"
        if slice_id in scores and scores[slice_id]["score"] is not None:
            why += f"; feedback score {scores[slice_id]['score']:g}"
        print(f"  {place:>3}  {slice_id:<{width}}  {fairway}  — {why}")
    order = [slice_id for slice_id, _ in rows]
    merged = folded_logs.merged if folded_logs is not None else {}
    for row in ranked or []:
        if row["merged"] or row["score"] is None:
            continue
        # The unmerged rows placed over it that are not observables and are not seen through it: each is
        # a slice built before anyone can judge anything, and this one could have gone first.
        above = [one for one in order[:order.index(row["slice"])]
                 if one not in merged and not feedback.is_observable(charted, one)
                 and feedback.seen_through(charted, one) != row["slice"]]
        if above:
            print(f"  feedback: {row['slice']} scores {row['score']:g} at row {order.index(row['slice']) + 1}; "
                  f"{len(above)} unmerged row{'s' if len(above) != 1 else ''} above it "
                  f"({said_list(above[:6])}{'…' if len(above) > 6 else ''}) add{'s' if len(above) == 1 else ''} "
                  f"nothing a person can judge before it")
    print("\nPropose this order or a better one, a reason per row, and write what the person confirms: the "
          "`slices` block's order is the decision. `--feedback` has every observable's score and its sources.")
    return 0


def main(argv: list[str]) -> int:
    if "--json" in argv:
        # A board's read query never installs a dependency or reaches the network.
        try:
            import yaml  # noqa: F401
        except ImportError:
            print(json.dumps({"v": QUERY_VERSION, "error": "PyYAML is not installed. Run `python3 -m pip install PyYAML` "
                                       "in this project's Python environment"}))
            return 1
    requested = ""
    if "--feature" in argv:
        index = argv.index("--feature") + 1
        if index >= len(argv) or argv[index].startswith("--"):
            print(json.dumps({"v": QUERY_VERSION, "error": "give a feature name. Run "
                             "`python3 scripts/agents/clearance.py --json --feature <feature>`"}))
            return 1
        requested = argv[index]
    charted, feature = chart(requested)
    # A further feature has no chart of its own: its slices are rows on the project's one chart, each naming
    # it. Asked about that feature, the answer is those rows — read against the whole chart, since what they
    # steer by and the slots they wait for are the chart's — and never a refusal that it has no chart.
    only: set[str] | None = None
    if requested and not charted:
        whole, home = chart()
        mine = {str(one) for one in (whole.get("slices") or {}) if feature_of_slice(str(one), whole, home) == requested}
        if mine:
            charted, feature, only = whole, home, mine
    # **Cannot schedule, rather than a calm nothing.** A feature somebody named and no chart covers is the
    # one case where silence is worst: the answer that came back was the *other* feature's, every slice in
    # it read as queued or blocked, and a run took that for "nothing may start" and went its own way.
    if requested and not charted:
        known = ", ".join(path.parent.name for path in sorted(SPECS.glob("*/chart.yaml"))) or "none"
        said = (f"cannot schedule {requested}: it has no specs/{requested}/chart.yaml, so nothing says what "
                f"its slices set or steer by. Run `make chart` for it. Charted here: {known}")
        print(json.dumps({"v": QUERY_VERSION, "error": said}) if "--json" in argv
              else f"clearance: {said}", file=None if "--json" in argv else sys.stderr)
        return 1
    if "--json" in argv and not charted:
        print(json.dumps({"v": QUERY_VERSION, "error": "no readable chart exists. Run `make chart`"}))
        return 1
    if not charted:
        print("clearance: no chart yet, so nothing is waiting on anything")
        return 0
    if "--order" in argv or "--feedback" in argv:
        found = lines(feature)
        folded_logs = with_evidence(charted, folded(found))
        import feedback  # noqa: PLC0415 — beside this script, loaded only for the two questions it answers
        rows = feedback.rank(feature, charted, folded_logs, folded_logs.marks | already_set(charted))
        if "--feedback" in argv:
            return feedback.say(feature, rows, charted, folded_logs)
        return say_order(charted, feature, rows, folded_logs)
    found = lines(feature)
    done = done_marked(feature)
    if "--baseline-marks" in argv:
        machine = logs.machine()
        written, said = baseline(charted, done, found, machine, logs.harbour_path(ROOT, machine))
        for row in written:
            print(f"  {row.fields['slice']} sets {row.fields['mark']} — recorded, provenance {BASELINE}")
        print(f"clearance: {said}")
        return 0 if written or "nothing to baseline" in said else 1
    folded_logs = with_evidence(charted, folded(found))
    order = fairway_order(charted, preferred_fairways(ROOT / "harbour.json"))
    states = positions(charted, folded_logs, done, order)
    # A spent claim — a `prepare` band whose marks are set — reads as ready, and is no claim on the slice.
    claims: set[str] | None = {slice_id for slice_id in folded_logs.claimed
                               if (states.get(slice_id) or ("",))[0] not in BANDS}
    if "--claims-unreadable" in argv:
        claims = None
    elif "--claims" in argv:
        index = argv.index("--claims") + 1
        claims = {name for name in (argv[index] if index < len(argv) else "").split(",") if name}
    in_flight = sum(1 for state, _ in states.values() if state in ("running", "awaiting-demo"))
    numbers = numbers_from(ROOT / "harbour.json", in_flight)
    held = str(numbers.pop("held", "") or "")
    slots = numbers["slots"]
    if "--slots" in argv:
        index = argv.index("--slots") + 1
        slots = int(argv[index]) if index < len(argv) and argv[index].lstrip("-").isdigit() else slots
        numbers = {**numbers, "slots": slots}
    planned = schedule(states, slots, claims, held)
    if only is not None:
        # Scheduled with the rest of the chart and then narrowed, so a slot another feature's slice took is
        # not offered twice.
        states = {slice_id: row for slice_id, row in states.items() if slice_id in only}
        planned = {name: [row for row in rows if row["slice"] in only] for name, rows in planned.items()}
    if "--json" in argv:
        settled = folded_logs.marks | already_set(charted)
        # Keyed in the fairway priority, so a reader takes the first key and has the stream that is
        # meant to go first rather than the one the chart happens to name first.
        ready: dict[str, list[str]] = {}
        of_fairway = fairway_of(charted)
        for slice_id in sorted((one for one in cleared_slices(charted, settled) if only is None or one in only),
                               key=lambda one: order.index(of_fairway.get(one, ""))
                               if of_fairway.get(one, "") in order else len(order)):
            ready.setdefault(of_fairway.get(slice_id, ""), []).append(slice_id)
        try:
            import feedback  # noqa: PLC0415
            points = [row for row in feedback.rank(feature, charted, folded_logs, settled)
                      if not row["merged"] and (only is None or row["slice"] in only)][:3]
        except Exception:  # noqa: BLE001 — the board's read is never refused for a ranking it can do without
            points = []
        # `feature` is the one asked about; `chart` says whose chart answered, where that is another's.
        print(json.dumps({"v": QUERY_VERSION, "feature": requested if only is not None else feature,
                          **({"chart": feature} if only is not None else {}), "ready": ready, "fairways": order,
                          # Each row's `feature` is where the slice's own files are, for a board that has no chart.
                          "states": {slice_id: {"state": state, "why": why, "band": BANDS.get(state),
                                                "fairway": of_fairway.get(slice_id, ""),
                                                "feature": feature_of_slice(slice_id, charted, feature)}
                                     for slice_id, (state, why) in states.items()},
                          "slots": slots, "numbers": numbers, "held": held,
                          "claims": "unreadable" if claims is None else sorted(claims),
                          "schedule": planned,
                          # Each fairway with ready slices held back only because the slice graph will not
                          # let them run beside what is in flight: the board says so rather than `working`.
                          "held_to_one": held_to_one(charted, states, set(folded_logs.claimed)
                                                     - set(folded_logs.merged)),
                          # The next three feedback points: the observables a person is asked to look at
                          # first, by what delaying their judgement would cost (feedback-points plan, D6).
                          "feedback": points}))
        return 0
    asked = [arg for arg in argv if not arg.startswith("--") and arg not in (requested,)
             and (argv.index(arg) == 0 or argv[argv.index(arg) - 1] not in ("--feature", "--claims", "--slots"))]
    if asked:
        slice_id = asked[0]
        state, why = position(charted, folded_logs, slice_id, done)
        print(f"clearance: {slice_id} is {state} — {why}")
        return 0 if state in BANDS else 1
    print(f"clearance: {len(planned['start'])} of {len(states)} slices start now in "
          f"{f'{requested}, on the chart of {feature}' if only is not None else feature}"
          f" (slots: {'unbounded' if slots is None else slots})")
    if only is None and (elsewhere := uncharted(feature, charted)):
        print(f"  this answer is about {feature} alone; {', '.join(elsewhere)} "
              f"{'has' if len(elsewhere) == 1 else 'have'} no chart and nothing here is about "
              f"{'it' if len(elsewhere) == 1 else 'them'}")
    print(f"  {numbers_line(numbers)}")
    if held:
        print(f"  {held}")
    for row in planned["start"]:
        print(f"  start  {row['slice']}  {row['band']}  — {row['why']}")
    for row in planned["queued"]:
        print(f"  queued {row['slice']}  {row['band']}  — {row['why']}")
    for row in planned["running"]:
        print(f"  {row['state']:<9} {row['slice']}  — {row['why']}")
    for row in planned["waiting"]:
        print(f"  {row['state']:<9} {row['slice']}  — {row['why']}")
    for row in planned["done"]:
        print(f"  done   {row['slice']}  — {row['why']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
