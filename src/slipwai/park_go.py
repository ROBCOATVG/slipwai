"""The board's **Go ahead**: a person's go-ahead to a parked slice or stream, from its card.

What it writes is `go_ahead.plan`'s, the same plan `fleet.py go` writes from a terminal, so the button and the
command cannot answer one park two ways: a person's needs ticked, the fleet's own checks left to it, the
decisions marked read where the person asked and the ceiling would otherwise hold the answer, and a person's
`told` where nothing else answers the park. Into the stream's deck log, where the board already writes its
`read` receipts and `need-done` ticks; the harbourmaster's next pass clears the park and lights the stream.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import go_ahead, logs
from .deck import feature_of
from .fleet import ceiling_of, fairways, harbour_log
from .need_owner import cruising
from .people import mark


def harbour_settings(root: Path) -> dict:
    try:
        held = json.loads((root / "harbour.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def give(root: Path, fairway: str, slice_id: str = "", note: str = "", read_decisions: bool = False) -> str:
    """Write a person's go-ahead and say what it did; `ValueError` says why nothing could be written."""
    harbour = harbour_log(root)
    found, faults = fairways(root, harbour)
    one = next((stream for stream in found if stream.name == fairway), None)
    if one is None:
        raise ValueError(faults.get(fairway) or f"{fairway} has no log here, so there is nothing of it to go ahead")
    ceiling = ceiling_of(harbour_settings(root))
    over = False if cruising(root) else logs.over_ceiling(len(one.unreviewed), ceiling)
    done = go_ahead.plan(logs, one.entries, harbour, fairway, slice_id, note, over,
                         [e.t for e in one.unreviewed], read_decisions)
    if done.held:
        raise ValueError(go_ahead.said(done, fairway, slice_id))
    with logs.deck_path(root, feature_of(root, fairway), fairway).open("a", encoding="utf-8") as handle:
        for line in done.lines:
            handle.write(logs.Entry(line.kind, {**line.fields, **mark()}, line.t, line.v).line())
    return go_ahead.said(done, fairway, slice_id)
