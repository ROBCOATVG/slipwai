"""All features at once: the tiles a person reads first, a row per feature, and Decisions and Screens by feature.

The tiles are what waits on a person, what is working now, the decisions worth a person's eye, and how many
features are in progress. The table is a row per feature — its stage, its progress, what waits on a person,
its decisions and its screens — and every cell is a link to that feature's own tab, so the overview is a
way in and never a second place to act.

**A finished feature leaves the shared views by scope, and nothing moves.** Decisions and Screens on All
features list the open features' only, with a line saying how many finished features are left out; a
finished feature's own tabs still show everything of it. No file is moved or archived to make it so.
"""
from __future__ import annotations

from collections.abc import Callable

from .decision_cards import listing, worth
from .decision_log import Decision
from .feature_fold import Feature
from .feature_scope import address, pill_html, progress_html
from .page_shell import esc

STYLE = """
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:0 0 14px}
.tile{display:grid;gap:2px;padding:10px 12px;border:1px solid var(--rule);border-radius:8px;background:var(--paper);
  color:inherit;text-decoration:none;font:inherit;text-align:left;cursor:pointer}
.tile:hover{border-color:var(--teal)}
.tile b{font-size:1.3rem;font-weight:500}.tile span{font-size:.8rem;color:var(--ink-2)}
.features{width:100%;border-collapse:collapse;font-size:.86rem}
.features th{font-weight:500;color:var(--ink-3);text-align:left;font-size:.76rem;padding:4px 8px;
  border-bottom:1px solid var(--rule)}
.features td{padding:6px 8px;border-bottom:1px solid var(--rule-2);vertical-align:middle}
.features td a{color:inherit}
.left-out{font-size:.8rem;color:var(--ink-3);margin:0 0 10px}
"""


def tile(count: int, said: str, href: str) -> str:
    return f'<a class="tile" href="{esc(href)}"><b>{count}</b><span>{esc(said)}</span></a>'


def worth_of(decisions: list[Decision], name: str) -> int:
    return sum(1 for one in decisions if one.feature == name and worth(one))


def overview_card(features: list[Feature], decisions: list[Decision], waits: dict[str, int], total: int,
                  working: int, screens: dict[str, int], more_tiles: str = "") -> str:
    """The Overview tab: the tiles, then a row per feature with a link from each cell to that feature's tab."""
    going = [one for one in features if not one.finished and not one.idea]
    eye = sum(worth_of(decisions, one.name) for one in features if not one.finished)
    tiles = (tile(total, "waiting on you", "#tab-work") + tile(working, "working now", "#tab-work")
             + tile(eye, "decisions worth your eye", "#tab-decisions")
             + tile(len(going), "features in progress", "#features") + more_tiles)
    rows = ""
    for one in features:
        if one.idea:
            continue
        cells = [(one.name, "work", f"<b>{esc(one.name)}</b>"), ("", "work", pill_html(one)),
                 ("", "work", progress_html(one) or "—"), ("", "work", str(waits.get(one.name, 0) or "—")),
                 ("", "decisions", str(worth_of(decisions, one.name) or "—")),
                 ("", "screens", str(screens.get(one.name, 0) or "—"))]
        rows += "<tr>" + "".join(f'<td><a href="{esc(address(one.name, tab))}">{inner}</a></td>'
                                 for _, tab, inner in cells) + "</tr>"
    table = ('<table class="features" id="features"><thead><tr><th>Feature</th><th>Stage</th><th>Progress</th>'
             f"<th>Waiting on you</th><th>Decisions</th><th>Screens</th></tr></thead><tbody>{rows}</tbody></table>")
    return f'<div class="card" id="overview"><h2>All features</h2><div class="tiles">{tiles}</div>{table}</div>'


def left_out(features: list[Feature], what: str) -> str:
    """The line saying how many finished features a shared view leaves out, or nothing."""
    done = sum(1 for one in features if one.finished)
    if not done:
        return ""
    return (f'<p class="left-out">{done} finished feature{"s" if done != 1 else ""} left out of {esc(what)}: each '
            "finished feature's own tab still shows them.</p>")


def open_names(features: list[Feature]) -> set[str]:
    return {one.name for one in features if not one.finished}


def in_open(features: list[Feature]) -> Callable[[Decision], bool]:
    """Which decisions All features shows: the open features', and any no feature can be said to own."""
    known = {one.name for one in features}
    going = open_names(features)
    return lambda one: one.feature in going or one.feature not in known


def by_feature(features: list[Feature]) -> Callable[[list[Decision]], str]:
    """The Decisions band on All features: the open features' decisions under a heading each."""
    def draw(found: list[Decision]) -> str:
        order = [one.name for one in features] + sorted({one.feature for one in found} - {f.name for f in features})
        html = left_out(features, "Decisions")
        for name in order:
            mine = [one for one in found if one.feature == name]
            if mine:
                html += f'<h3 class="part">{esc(name or "No feature named")}</h3>{listing(mine)}'
        return html
    return draw
