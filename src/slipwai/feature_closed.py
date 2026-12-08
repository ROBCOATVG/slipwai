"""Closing a built feature: an outcome for each thing it owes, the record of them, and the receipts *Clear* writes.

**Close feature** is a person's act on a built feature. Each debt gets an outcome, from a default the person
can change per item (`choices`): *written off* with a reason, kept in the record and never written into the
source; *accepted*, which writes the `accepted` line through `demos.accept`, the one writer of it; *carried
over* to the project-wide list (`carried_over`); or *fix before closing*, which refuses the close, so the
feature stays Built. An open park or question holds work and can only be fixed. Unread decisions taken with
medium or low confidence can be *left* on the feature's page, *read* now, or *reviewed* first.

**Clear moves nothing.** It writes `read` receipts for the feature's own unread high-confidence decisions and
the plain notes about its slices, and adds its earlier high-confidence decisions to `decisions-read.json`. A
park, a question, a note with needs, a note for another session, `decisions-confirmed.json`, the harbour log
and every file a gate reads are never touched. Each deck receipt carries `cleared: <feature>@<instant>`, which
every reader keeps; the record lists exactly what was receipted, since a deck receipt cannot be taken back.

**Reopen** marks the record reopened; a feature given new slices is reopened by derivation (`feature_fold`).
Carried items stay carried, written-off items are offered written off again at the next close.
"""
from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from . import chart_rows
from .decision_log import Decision, mark, receipt_instant
from .deck import feature_of
from .demos import accept
from .feature_fold import Feature, Owed, sure
from .features_closed import load, save
from .logs import deck_path, entry, logs_dir

#: The outcomes, as the record and the page spell them.
WRITTEN_OFF, CARRIED, ACCEPTED, FIX, LEFT, READ, REVIEW = (
    "written-off", "carried", "accepted", "fix", "left", "read", "review")
#: What each outcome is called in the dialog.
SAID = {WRITTEN_OFF: "Write off", CARRIED: "Carry over", ACCEPTED: "Accept now", FIX: "Fix before closing",
        LEFT: "Leave them on the feature's page", READ: "Mark read", REVIEW: "Review now"}
#: The reason a capability built before gating existed is written off with, unless a person says another.
PREDATES = "predates gates"
#: The outcomes that hold the close back: the feature stays Built while any item has one.
HOLDING = (FIX, REVIEW)


def now_said(now: datetime | None = None) -> str:
    return (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")


def choices(owed: Owed) -> tuple[str, ...]:
    """Every outcome a person may give this debt, the default first."""
    if owed.kind == "gates":
        return (WRITTEN_OFF, CARRIED, FIX) if owed.predates else (CARRIED, WRITTEN_OFF, FIX)
    if owed.kind == "demo":
        return (ACCEPTED, CARRIED, FIX)
    if owed.kind in ("blocker", "careen"):
        return (CARRIED, WRITTEN_OFF, FIX)
    if owed.kind == "decisions":
        return (LEFT, READ, REVIEW)
    return (FIX,)  # a park or question holds work; a report the project cannot give is not one to write off


def default(owed: Owed, before: dict | None = None) -> tuple[str, str]:
    """The outcome and reason the dialog opens on: what a person wrote off at the last close stays written off."""
    for one in (before or {}).get("outcomes") or []:
        if one.get("key") == owed.key and one.get("outcome") == WRITTEN_OFF and WRITTEN_OFF in choices(owed):
            return WRITTEN_OFF, str(one.get("reason") or "")
    first = choices(owed)[0]
    return first, PREDATES if first == WRITTEN_OFF and owed.predates else ""


def capability_of(owed: Owed) -> str:
    return owed.key.removeprefix("capability:").partition("#")[0]


def receipts_due(feature: Feature, decisions: list[Decision], inbox: list[dict]) -> dict:
    """What clearing this feature would receipt: its unread high-confidence decisions, and its plain notes."""
    mine = set(feature.slices)
    sure_ones = [one for one in decisions if one.feature == feature.name and not one.read and sure(one) >= 2]
    notes = [row for row in inbox if row.get("kind") == "told" and not row.get("needs")
             and (str(row.get("slice") or "") in mine or row.get("feature") == feature.name)]
    crossed = [row for row in inbox if row.get("kind") == "parked" and row.get("obsolete")
               and str(row.get("slice") or "") in mine]
    return {"decisions": [one.key for one in sure_ones],
            "notes": [(str(row["fairway"]), str(row["t"])) for row in [*notes, *crossed]]}


def write_receipts(root: Path, feature: str, due: dict, at: str) -> dict:
    """Write the receipts `receipts_due` named: a deck `read` line for each, marked as this clearing's, and the
    upstream file for decisions with no deck line. Returns what was written, for the record."""
    deck: dict[str, list[str]] = {}
    upstream = [key[3:] for key in due["decisions"] if key.startswith("md:")]
    for key in due["decisions"]:
        if key.startswith("deck:"):
            fairway, _, stamp = key[5:].partition(":")
            deck.setdefault(fairway, []).append(receipt_instant(stamp))
    for fairway, stamp in due["notes"]:
        deck.setdefault(fairway, []).append(stamp)
    for fairway, stamps in deck.items():
        path = deck_path(root, feature_of(root, fairway), fairway)
        with path.open("a", encoding="utf-8") as handle:
            for stamp in dict.fromkeys(stamps):
                handle.write(entry("read", fairway=fairway, told=stamp, cleared=f"{feature}@{at}").line())
    if upstream:
        mark(root, [f"md:{one}" for one in upstream])
    return {"deck": {fairway: list(dict.fromkeys(stamps)) for fairway, stamps in deck.items()}, "upstream": upstream}


def charted_slices(root: Path, feature: str) -> list[str]:
    """Every slice the chart gives this feature, observed ones too: what the record must hold to close it."""
    return sorted(slice_id for slice_id, row in chart_rows.charted(root).items() if row.feature == feature)


def close(root: Path, feature: Feature, given: dict[str, dict], decisions: list[Decision], inbox: list[dict],
          now: datetime | None = None) -> str:
    """Close a built feature with an outcome per debt, or refuse and say which item holds it. `given` is each
    debt's outcome and reason by its key; a debt not named takes its default."""
    if not feature.built:
        raise ValueError(f"{feature.name} is not built: every slice has to be done before it can be closed")
    records = load(logs_dir(root))
    before = records.get(feature.name)
    outcomes: list[dict] = []
    holding: list[str] = []
    for owed in feature.owed:
        picked, reason = default(owed, before)
        said = given.get(owed.key) or {}
        picked = str(said.get("outcome") or picked)
        reason = str(said.get("reason") or reason).strip()
        if picked not in choices(owed):
            raise ValueError(f"{owed.what}: {picked!r} is not an outcome it can have")
        if picked in HOLDING:
            holding.append(owed.what)
        if picked == WRITTEN_OFF and not reason:
            raise ValueError(f"{owed.what}: say why it is written off")
        outcomes.append({"kind": owed.kind, "key": owed.key, "outcome": picked, "what": owed.what,
                         **({"reason": reason} if picked == WRITTEN_OFF else {}),
                         **({"count": owed.count} if owed.kind == "decisions" else {})})
    if holding:
        raise ValueError("Fix before closing: " + "; ".join(holding) + ". The feature stays Built until then")
    done: list[str] = []
    for owed, one in zip(feature.owed, outcomes, strict=True):
        if one["outcome"] == ACCEPTED:
            done.append(accept(root, capability_of(owed)))
        elif one["outcome"] == READ:
            done.append(mark(root, list(owed.keys)))
    at = now_said(now)
    cleared = write_receipts(root, feature.name, receipts_due(feature, decisions, inbox), at)
    records[feature.name] = {"closed": at, "by": "person", "reopened": "", "slices": charted_slices(root, feature.name),
                             "outcomes": outcomes, "cleared": cleared}
    save(logs_dir(root), records)
    carried = sum(1 for one in outcomes if one["outcome"] == CARRIED)
    return "; ".join([f"{feature.name} closed", *done] + ([f"{carried} carried over"] if carried else []))


def clear(root: Path, feature: Feature, decisions: list[Decision], inbox: list[dict],
          now: datetime | None = None) -> str:
    """*Clear* a finished feature that owes nothing: its record, and the receipts that take its noise away."""
    if not feature.finished or feature.owed:
        raise ValueError(f"{feature.name} is not finished with nothing owed; close it, with an outcome for each debt")
    return close(root, feature, {}, decisions, inbox, now).replace(" closed", " cleared", 1)


def reopen(root: Path, name: str, now: datetime | None = None) -> str:
    """Mark a feature's close record reopened. Its carried items stay on the Carried over list."""
    records = load(logs_dir(root))
    if name not in records:
        raise ValueError(f"{name} has no close record to reopen")
    records[name]["reopened"] = now_said(now)
    save(logs_dir(root), records)
    return f"{name} reopened"
