"""Each feature of a project, and where it stands: building, built with what it still owes, or finished.

A feature is a directory under `specs/` with a `spec.md`, or an idea handed over and not yet specified. Its
slices are the chart rows naming it (`chart_rows`), never the log directory a line sits in: one chart and one
log per stream hold every feature's lines. Nothing here is stored; every field is folded from what the board
already read, on every read, which is the board's rule.

**Two levels of done.** *Built* is automatic: every slice is done by the project's own clearance. *Finished*
is built with nothing owed, or built and closed by a person (`features_closed`). What a built feature owes is
a list a person can read, by kind:

1. `gates` — a capability of it, whole and not gated. `predates` says none of its slices has a `demo` or
   `stowed` line and it has no `gates.md`: built before gating existed. It changes the close dialog's default,
   never the done logic.
2. `blocker` — a capability of it built on a stand-in, an unreached screen or an empty story.
3. `demo` — under `demos: person` only, a capability whole and gated and not accepted.
4. `careen` — an open careen row a slice of it stowed.
5. `held` — an open park or unanswered question naming a slice of it. Work waits on it.
6. `decisions` — its unread decisions taken with medium or low confidence.

A capability spanning two features is owed by each that has a slice of it. *Whole* is computed from clearance
here, not taken from the script, which counts deck `merged` lines only and calls a slice merged in git with
no line unmerged.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import chart_rows, feature_stages
from .capability_rows import Capability, demos_of, gates_written
from .capability_rows import rows as capability_rows
from .careen import by_slice, cells, key, open_rows
from .chart_rows import Row
from .decision_log import Decision, decisions
from .features_closed import closed_now, load
from .logs import logs_dir
from .project.intake import Idea, ideas

#: The kinds of debt, in the order the close dialog lists them.
KINDS = ("held", "gates", "blocker", "demo", "careen", "decisions")
#: What a project's toolkit cannot say where its `capabilities.py` is too old to answer.
UNKNOWN = "unknown"
#: Each state's word on the page.
WORDS = {"captured": "Captured", "assessing": "Assessing", "shaping": "Shaping", "building": "Building",
         "built": "Built", "finished": "Finished"}
_SURE = {"low": 0, "medium": 1, "high": 2}


@dataclass(frozen=True)
class Owed:
    """One thing a built feature still owes, with the key that names its source."""

    kind: str
    key: str
    what: str
    predates: bool = False
    count: int = 0
    keys: tuple[str, ...] = ()


@dataclass(frozen=True)
class Feature:
    """One feature as the board reads it."""

    name: str
    tag: str
    state: str
    slices: tuple[str, ...] = ()
    done: int = 0
    owed: tuple[Owed, ...] = ()
    closed: dict = field(default_factory=dict)
    reopened: bool = False
    detail: str = ""
    idea: str = ""

    @property
    def finished(self) -> bool:
        return self.state == "finished"

    @property
    def built(self) -> bool:
        return self.state in ("built", "finished")

    @property
    def pill(self) -> str:
        """The word on its pill: `Built · 3 owed`, `Building · Reopened`, `Finished`."""
        word = WORDS.get(self.state, self.state.title())
        if self.state == "built" and self.owed:
            return f"{word} · {len(self.owed)} owed"
        return f"{word} · Reopened" if self.reopened and self.state in ("building", "built") else word


@dataclass(frozen=True)
class Facts:
    """Everything the fold reads, already read: the board's one read of the project and a few files."""

    rows: list[dict[str, str]]
    chart: dict[str, Row] = field(default_factory=dict)
    capabilities: list[Capability] | None = None
    demos: str = "hand"
    careen: list[dict[str, str]] = field(default_factory=list)
    inbox: list[dict] = field(default_factory=list)
    decisions: list[Decision] = field(default_factory=list)
    records: dict[str, dict] = field(default_factory=dict)
    specified: list[str] = field(default_factory=list)
    ideas: list[Idea] = field(default_factory=list)
    evidence: set[str] = field(default_factory=set)
    gates_files: set[str] = field(default_factory=set)
    shaping: dict[str, str] = field(default_factory=dict)


def tag_of(name: str) -> str:
    """`F003` for `003-make-manda-usable`; the name's first letters where it has no number."""
    digits = re.match(r"^(\d+)", name)
    return f"F{digits.group(1)}" if digits else name[:4].upper()


def sure(one: Decision) -> int:
    """How sure the entry says it was, as the Decisions tab reads it: an entry that says nothing is medium."""
    said = re.sub(r"[*_`]", "", one.parts.get("Confidence", "")).lower().split()
    return _SURE.get(said[0].strip(".,;") if said else "", 1)


def owed_by(name: str, mine: set[str], facts: Facts, done: set[str]) -> list[Owed]:
    """Everything this feature still owes, by kind."""
    found: list[Owed] = [
        Owed("held", f"park:{row.get('fairway', '')}:{row.get('t', '')}",
             f"{row.get('slice')}: {str(row.get('what') or '')[:160]}")
        for row in facts.inbox if row.get("kind") in ("parked", "question") and str(row.get("slice") or "") in mine]
    if facts.capabilities is None:
        found.append(Owed(UNKNOWN, "capabilities:unknown",
                          "gates unknown: this project's capabilities.py is too old to say; run `slipwai migrate`"))
    for one in facts.capabilities or []:
        if not mine & set(one.slices):
            continue
        whole = all(piece in done for piece in one.slices)
        if whole and not one.gated and not one.accepted:
            predates = not any(piece in facts.evidence for piece in one.slices) and one.name not in facts.gates_files
            found.append(Owed("gates", f"capability:{one.name}",
                              f"{one.name}: whole, and its gates have not cleared", predates=predates))
        found += [Owed("blocker", f"capability:{one.name}#{blocker}", f"{one.name}: {blocker}")
                  for blocker in one.blockers]
        if facts.demos == "person" and whole and one.gated and not one.accepted and not one.blockers:
            found.append(Owed("demo", f"capability:{one.name}", f"{one.name}: whole and gated, not accepted"))
    found += [Owed("careen", row["key"], f"{row['slice']} · {row['what']}") for row in facts.careen
              if row.get("slice") in mine]
    unsure = [one for one in facts.decisions if one.feature == name and not one.read and sure(one) < _SURE["high"]]
    if unsure:
        found.append(Owed("decisions", "decisions:medium-low",
                          f"{len(unsure)} decision{'s' if len(unsure) != 1 else ''} taken with medium or low "
                          "confidence nobody has read", count=len(unsure), keys=tuple(one.key for one in unsure)))
    return sorted(found, key=lambda one: KINDS.index(one.kind) if one.kind in KINDS else -1)


def fold(facts: Facts) -> list[Feature]:
    """Every feature, specified ones first in name order, then the ideas still on their way to one."""
    by_feature: dict[str, list[dict[str, str]]] = {}
    for row in facts.rows:
        by_feature.setdefault(str(row.get("feature") or ""), []).append(row)
    observed = {row.feature for slice_id, row in facts.chart.items() if row.observed}
    names = sorted(set(facts.specified) | {name for name in by_feature if name} | observed)
    done = {str(row["slice"]) for row in facts.rows if row.get("state") == "done"}
    done |= {slice_id for slice_id, row in facts.chart.items() if row.observed}
    found: list[Feature] = []
    for name in names:
        mine = by_feature.get(name, [])
        slices = tuple(sorted(str(row["slice"]) for row in mine))
        record = facts.records.get(name) or {}
        count = sum(1 for row in mine if row.get("state") == "done")
        if not slices:
            if name in observed:
                found.append(Feature(name, tag_of(name), "finished", detail="recorded, nothing to build"))
            else:
                found.append(Feature(name, tag_of(name), "shaping", detail=facts.shaping.get(name, "")))
            continue
        closed = closed_now(record, set(slices))
        reopened = bool(record) and not closed
        if count < len(slices):
            found.append(Feature(name, tag_of(name), "building", slices, count, closed=record, reopened=reopened))
            continue
        owed = tuple(owed_by(name, set(slices), facts, done))
        state = "finished" if closed or not owed else "built"
        found.append(Feature(name, tag_of(name), state, slices, count, owed, record, reopened))
    for idea in facts.ideas:
        if idea.state in ("confirm", "assessing", "go", "needs-clarification"):
            found.append(Feature(idea.slug, "", "captured" if idea.state == "confirm" else "assessing",
                                 detail=idea.detail, idea=idea.slug))
    return found


def careen_rows(root: Path) -> list[dict[str, str]]:
    """Every open careen row, with its fairway, the slice that stowed it and the key that names it."""
    found: list[dict[str, str]] = []
    for page in sorted((root / "fairways").glob("*/careen.md")) if (root / "fairways").is_dir() else []:
        try:
            text = page.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        fairway = page.parent.name
        for row in open_rows(text):
            parts = cells(row)
            found.append({"fairway": fairway, "slice": by_slice(row), "what": parts[4] if len(parts) > 4 else row,
                          "key": f"careen:{fairway}:" + "|".join(key(row))})
    return found


def shaping(root: Path, names: list[str]) -> dict[str, str]:
    """For a feature with no slice yet, the stage above the chart it is on."""
    said: dict[str, str] = {}
    for name in names:
        if not feature_stages.approved_for(root, name):
            said[name] = "storyboard"
        elif not feature_stages.modelled_for(root, name):
            said[name] = "model"
        else:
            said[name] = "chart and split"
    return said


def facts_of(root: Path, rows: list[dict[str, str]], inbox: list[dict], report: dict,
             evidence: set[str] | None = None) -> Facts:
    """The fold's facts for one project: the read the board already made, and the files only this reads."""
    chart = chart_rows.charted(root)
    capabilities = capability_rows(report)
    specified = [page.parent.name for page in feature_stages.specifications(root)]
    gated = {one.name for one in capabilities or [] if gates_written(
        root, {chart[piece].feature for piece in one.slices if piece in chart}, one.name)}
    unsliced = [name for name in specified if not any(row.get("feature") == name for row in rows)]
    return Facts(rows, chart, capabilities, demos_of(report), careen_rows(root), inbox, decisions(root),
                 load(logs_dir(root)), specified, ideas(root), evidence or set(), gated, shaping(root, unsliced))
