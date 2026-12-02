"""The Carried over list: every debt a close handed to the project, for as long as its source says it is open.

It is not a second store. An item is a `carried` outcome in a close record (`features_closed`), and its state
stays where it always lived — the careen row's `State` cell, the capability's gates record, its stand-in or
unreached line, the `accepted` deck line — which the list reads again on every board read. An item leaves when
its source closes, or when a person writes it off here with a reason, which rewrites its outcome in the record.
An item a feature took up is marked *taken into* that idea (`docs/intake/<slug>/carries.json`) and leaves the
tile's count, though it stays listed until its source closes. A feature that reopens leaves its carried items
here: they were handed to the project, not to the feature.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .capability_rows import Capability
from .features_closed import load, save
from .logs import logs_dir
from .page_shell import esc

#: Beside an idea's brief: the keys of the carried items it was started from.
CARRIES = "carries.json"
#: The kinds, as the list groups them.
KIND_SAID = {"gates": "Capabilities owed their gates", "blocker": "Release blockers",
             "demo": "Demos not accepted", "careen": "Careen rows"}


@dataclass(frozen=True)
class Item:
    """One carried debt: what it is, which feature handed it over, and any idea that took it up."""

    key: str
    kind: str
    what: str
    came_from: str
    taken: str = ""


def still_open(kind: str, key: str, capabilities: list[Capability] | None, careen_keys: set[str]) -> bool:
    """Whether the debt's own source still says it is open. A source the board cannot read is open."""
    if kind == "careen":
        return key in careen_keys
    named, _, blocker = key.removeprefix("capability:").partition("#")
    if capabilities is None:
        return True
    row = next((one for one in capabilities if one.name == named), None)
    if row is None:
        return False
    if kind == "blocker":
        return blocker in row.blockers
    if kind == "gates":
        return not row.gated and not row.accepted
    if kind == "demo":
        return not row.accepted
    return True


def taken(root: Path) -> dict[str, str]:
    """Each carried key an idea was started from, with the idea's slug."""
    found: dict[str, str] = {}
    home = root / "docs/intake"
    for path in sorted(home.glob(f"*/{CARRIES}")) if home.is_dir() else []:
        try:
            keys = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeDecodeError):
            continue
        for key in keys if isinstance(keys, list) else []:
            found.setdefault(str(key), path.parent.name)
    return found


def items(root: Path, capabilities: list[Capability] | None, careen_keys: set[str]) -> list[Item]:
    """Every carried debt whose source is still open, oldest close first."""
    ideas = taken(root)
    found: list[Item] = []
    records = load(logs_dir(root))
    for feature, record in sorted(records.items(), key=lambda pair: str(pair[1].get("closed") or "")):
        for one in record.get("outcomes") or []:
            if one.get("outcome") != "carried":
                continue
            key, kind = str(one.get("key") or ""), str(one.get("kind") or "")
            if still_open(kind, key, capabilities, careen_keys):
                found.append(Item(key, kind, str(one.get("what") or key), feature, ideas.get(key, "")))
    return found


def write_off(root: Path, key: str, reason: str) -> str:
    """A person writes a carried item off on the list, with a reason: its outcome in the record is rewritten."""
    if not reason.strip():
        raise ValueError("say why it is written off")
    records = load(logs_dir(root))
    for record in records.values():
        for one in record.get("outcomes") or []:
            if one.get("key") == key and one.get("outcome") == "carried":
                one.update(outcome="written-off", reason=reason.strip())
                save(logs_dir(root), records)
                return f"written off: {one.get('what') or key}"
    raise ValueError(f"nothing carried over is called {key!r}")


def open_count(found: list[Item]) -> int:
    """The tile's number: what is carried and not yet taken into a feature."""
    return sum(1 for one in found if not one.taken)


def tile_html(found: list[Item]) -> str:
    """The Carried over tile on All features, which opens the list. Nothing where nothing was ever carried."""
    if not found:
        return ""
    return (f'<button type="button" class="tile" data-carried-open><b>{open_count(found)}</b>'
            "<span>carried over</span></button>")


def dialog_html(found: list[Item]) -> str:
    """The list, by kind and by the feature each came from: tick items to start a feature from them, or write
    one off with a reason. Outside every band, so the poll never repaints a choice half made."""
    if not found:
        return ""
    groups = ""
    for kind in [*KIND_SAID, *sorted({one.kind for one in found} - set(KIND_SAID))]:
        mine = [one for one in found if one.kind == kind]
        if not mine:
            continue
        rows = "".join(
            f'<li><label><input type="checkbox" data-carried-pick value="{esc(one.key)}" '
            f'data-what="{esc(one.what)}" data-from="{esc(one.came_from)}"> {esc(one.what)}</label> '
            f'<small class="empty">from {esc(one.came_from)}'
            f'{f" · taken into {esc(one.taken)}" if one.taken else ""}</small> '
            f'<input type="text" class="reason" placeholder="why write it off" data-carried-reason="{esc(one.key)}">'
            f'<button type="button" class="quiet-button" data-carried-off="{esc(one.key)}">Write off</button></li>'
            for one in mine)
        groups += f"<h3>{esc(KIND_SAID.get(kind, kind))} · {len(mine)}</h3><ul class=\"carried\">{rows}</ul>"
    return (f'<dialog id="carried-over" class="feature-dialog"><h2>Carried over · {open_count(found)}</h2>'
            '<p class="empty">What closing a feature handed to the project. Each stays here until its source '
            "closes, or until you write it off.</p>"
            f'{groups}<div class="actions"><button type="button" data-carried-start>Start a feature from these'
            '</button><button type="button" class="quiet-button" data-dialog-close>Close</button></div></dialog>')
