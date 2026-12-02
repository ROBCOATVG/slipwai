# Written by scripts/shared-modules.py from src/slipwai/features_closed.py. Do not edit: edit the keel's module,
# run `make shared`, and commit both. A generated project has no slipwai to import, and both runtimes need
# this one — so there is one source and this copy, and `make check-shared` refuses a copy that has drifted.
"""The record of each feature a person closed, kept beside the logs, and which slices that finishes.

A feature is *built* when every slice of it is done, and *finished* when nothing is owed or a person closed it
with an outcome for each debt. The board derives the first from the logs on every read and stores nothing;
the second is a person's act, so it has a record: `features-closed.json`, beside the logs, where
`decisions-read.json` is and for the same reason — Git ignores it, and the board commits nothing.

    {"<feature>": {"closed": "<instant>", "by": "person", "reopened": "", "slices": [...],
                   "outcomes": [{"kind": ..., "key": ..., "outcome": ..., "reason": ..., "what": ...}],
                   "cleared": {"deck": {"<fairway>": ["<instant>", ...]}, "upstream": ["<feature>/D<n>"]}}}

**Which slices it finishes is one rule, read by the board and the captain alike.** A decision of a finished
feature's slice is not counted against the decision ceiling, so a feature somebody closed never parks a
stream still at work. Finished, for that, is: a record that is not marked reopened, and a chart that gives the
feature no slice the record does not hold — a slice added since is open work, and the feature with it. A
decision naming no slice is always counted. Carried into a project as `scripts/agents/features_closed.py`
(`scripts/shared-modules.py`), so the two counts cannot drift; this imports nothing but the standard library.
"""
from __future__ import annotations

import json
from pathlib import Path

#: The record's file, beside the logs.
RECORD = "features-closed.json"


def load(logs: Path) -> dict[str, dict]:
    """Every close record, by feature. Nothing where there is no file or it does not read."""
    try:
        held = json.loads((logs / RECORD).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    if not isinstance(held, dict):
        return {}
    return {str(name): record for name, record in held.items() if isinstance(record, dict)}


def save(logs: Path, records: dict[str, dict]) -> None:
    """Write every close record back, whole: one writer, the board, after a person's act."""
    logs.mkdir(parents=True, exist_ok=True)
    (logs / RECORD).write_text(json.dumps(records, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def closed_now(record: dict | None, charted: set[str] | frozenset[str]) -> bool:
    """Whether this record still closes its feature: not reopened, and holding every slice the chart gives it."""
    if not isinstance(record, dict) or not record.get("closed") or record.get("reopened"):
        return False
    held = {str(one) for one in record.get("slices") or []}
    return set(charted) <= held


def finished_slices(records: dict[str, dict], charted: dict[str, set[str]]) -> set[str]:
    """Every slice of a feature a person closed and that is still closed. `charted` is each feature's slices
    as the chart gives them now."""
    found: set[str] = set()
    for feature, record in records.items():
        mine = charted.get(feature, set())
        if closed_now(record, mine):
            found |= mine
    return found


def counted(decisions: list[dict], finished: set[str] | frozenset[str]) -> list[dict]:
    """The decisions the ceiling counts: every one but those of a finished feature's slices."""
    return [line for line in decisions if not line.get("slice") or str(line.get("slice")) not in finished]
