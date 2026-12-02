"""Each capability as the project's own `capabilities.py --json` reads it, normalised for the board's fold.

The board asked the project's script twice per read: `--gates --json` for the capabilities owed their gates,
and `--json` for every row. One answer holds both, so it is asked once (`demos.report`) and the board derives
the rest here. A project whose script is too old to answer has no rows at all — `None`, never an empty list,
so a feature can say *gates unknown* rather than *nothing owed*.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

#: Where a capability's gates are recorded, under the feature that holds its slices.
GATES = "gates.md"


@dataclass(frozen=True)
class Capability:
    """One capability: its slices, and the three facts the board reads about it."""

    name: str
    slices: tuple[str, ...]
    gated: bool = False
    accepted: bool = False
    blockers: tuple[str, ...] = ()
    #: Deck-merged, as the script counts it: every slice has a `merged` line.
    whole: bool = False


def rows(report: dict) -> list[Capability] | None:
    """Every capability the report names, or None where the project's script gave no report."""
    found = report.get("rows") if isinstance(report, dict) else None
    if not isinstance(found, list):
        return None
    return [Capability(str(row.get("capability") or ""), tuple(str(one) for one in row.get("slices") or []),
                       bool(row.get("gated")), bool(row.get("accepted")),
                       tuple(str(one) for one in row.get("blockers") or [] if isinstance(row.get("blockers"), list)),
                       bool(row.get("whole")))
            for row in found if isinstance(row, dict) and row.get("capability")]


def demos_of(report: dict) -> str:
    """Who accepts a capability, as the report says: `person` or `hand`."""
    return "person" if isinstance(report, dict) and report.get("demos") == "person" else "hand"


def gates_owed(report: dict) -> list[str]:
    """Whole, not gated and not accepted: what `capabilities.py --gates --json` answered as `owed`."""
    return [one.name for one in rows(report) or [] if one.whole and not one.gated and not one.accepted]


def gates_written(root: Path, features: set[str], name: str) -> bool:
    """Whether any of these features keeps a gates record for the capability."""
    return any((root / "specs" / feature / "capabilities" / name / GATES).is_file() for feature in features)
