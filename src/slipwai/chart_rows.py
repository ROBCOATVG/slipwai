"""Each charted slice's feature, capability and fairway, read off the charts as text.

The board keys everything about a slice by the feature its chart row names, never by which log directory a
line sits in or which chart it was read from: a project has one chart, written under its first feature, and
every further feature's slices are rows on it, each saying `feature: <the directory under specs/>`. A row
that says nothing is the chart's own feature's, which is every row written before rows named one.

Read as text, as `feature_stages.claims` and `decision_log` read a chart, because the keel reads no YAML; the
reading is kept until the file changes (`file_memo`), since every poll asks it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from . import file_memo

_TOP = re.compile(r"^feature:\s*['\"]?(?P<name>[^'\"#\s]+)['\"]?\s*$")
_ID = re.compile(r"^  (?P<id>[A-Za-z0-9_.-]+):\s*$")
_KEY = re.compile(r"^    (?P<key>feature|capability|fairway|observed):\s*['\"]?(?P<value>[^'\"#]*?)['\"]?\s*$")


@dataclass(frozen=True)
class Row:
    """One slice as its chart row says: whose it is, which capability it builds, which stream works it."""

    feature: str
    capability: str = ""
    fairway: str = ""
    observed: bool = False


def parse(text: str) -> tuple[str, dict[str, dict[str, str]]]:
    """The chart's own `feature:` and each slice's keys, as written. Exposed for the memo and the tests."""
    own = ""
    found: dict[str, dict[str, str]] = {}
    inside, current = False, ""
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            inside, current = line.startswith("slices:"), ""
            if (top := _TOP.match(line)) is not None:
                own = top.group("name")
            continue
        if not inside:
            continue
        if (named := _ID.match(line)) is not None:
            current = named.group("id")
            found[current] = {}
        elif current and (held := _KEY.match(line)) is not None:
            found[current].setdefault(held.group("key"), held.group("value").strip())
    return own, found


def charted(root: Path) -> dict[str, Row]:
    """Every slice on every chart, by id, the first chart's row where two charts name one id."""
    specs = root / "specs"
    rows: dict[str, Row] = {}
    for chart in sorted(specs.glob("*/chart.yaml")) if specs.is_dir() else []:
        try:
            own, found = file_memo.read(chart, parse, "chart_rows")
        except (OSError, UnicodeDecodeError):
            continue
        home = own or chart.parent.name
        for slice_id, keys in found.items():
            rows.setdefault(slice_id, Row(keys.get("feature") or home, keys.get("capability", ""),
                                          keys.get("fairway", ""), keys.get("observed", "") == "true"))
    return rows


def feature_of(root: Path) -> dict[str, str]:
    """Each charted slice's feature."""
    return {slice_id: row.feature for slice_id, row in charted(root).items()}
