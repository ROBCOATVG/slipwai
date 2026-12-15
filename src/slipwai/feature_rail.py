"""The rail down the side of a project with several features: All features, those in progress, and the finished.

Each entry is a link that changes the address (`feature_scope`), so choosing a feature is a page of its own and
a reload keeps it. An entry says the feature's pill, how far its slices are, and how many things about it
wait on a person. The finished ones sit behind *Finished · n*, collapsed, because a list of everything ever
built is the noise a person opened the rail to get away from. An idea not yet a feature links to the Next
features tab, where it is being shaped.
"""
from __future__ import annotations

from .feature_fold import Feature
from .feature_scope import ALL, address, pill_html, progress_html
from .page_shell import esc

STYLE = """
.rail{display:grid;gap:4px;position:sticky;top:12px;font-size:.86rem}
.rail h3{font-size:.74rem;font-weight:500;color:var(--ink-3);margin:10px 0 2px;text-transform:none}
.rail a.entry{display:grid;gap:2px;padding:7px 9px;border:1px solid transparent;border-radius:8px;color:inherit;
  text-decoration:none}
.rail a.entry:hover{border-color:var(--rule)}
.rail a.entry[aria-current="page"]{background:var(--paper);border-color:var(--teal)}
.rail a.entry .line{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}
.rail a.entry .tag{font-family:var(--mono);font-size:.74rem;color:var(--ink-3)}
.rail a.entry b{font-weight:500;overflow-wrap:anywhere}
.rail .waits{font-size:.72rem;padding:0 6px;border-radius:999px;background:var(--brass-soft);color:var(--brass)}
.rail details summary{cursor:pointer;font-size:.74rem;color:var(--ink-3);margin:10px 0 2px}
"""


def waiting_of(features: list[Feature], slices: list[str] | set[str]) -> dict[str, int]:
    """How many of the slices the one list names as waiting on a person are each feature's."""
    held = set(slices)
    return {one.name: sum(1 for piece in one.slices if piece in held) for one in features}


def entry_html(feature: Feature, scope: str, waits: int) -> str:
    """One feature on the rail, a link to its own window. An idea has one too, from the moment it is handed in:
    it went to the tab where every idea is listed, so the one being assessed could not be followed."""
    href = address(feature.name)
    current = ' aria-current="page"' if feature.name == scope else ""
    tag = f'<span class="tag">{esc(feature.tag)}</span>' if feature.tag else ""
    said = f'<span class="waits">{waits} waiting</span>' if waits else ""
    return (f'<a class="entry" href="{esc(href)}"{current}><span class="line">{tag}<b>{esc(feature.name)}</b></span>'
            f'<span class="line">{pill_html(feature)}{progress_html(feature)}{said}</span></a>')


def rail_html(features: list[Feature], scope: str, waits: dict[str, int], total: int) -> str:
    """The whole rail. `total` is the All features waiting count, which is the one list's, and more than the
    features' own: what waits on a person and names no feature counts there."""
    current = ' aria-current="page"' if scope == ALL else ""
    said = f'<span class="waits">{total} waiting</span>' if total else ""
    first = (f'<a class="entry" href="{esc(address(ALL))}"{current}><span class="line"><b>All features</b>{said}'
             "</span></a>")
    going = [one for one in features if not one.finished]
    done = [one for one in features if one.finished]
    html = first
    if going:
        html += "<h3>In progress</h3>" + "".join(entry_html(one, scope, waits.get(one.name, 0)) for one in going)
    if done:
        opened = " open" if any(one.name == scope for one in done) else ""
        html += (f'<details class="rail-finished" data-card="rail-finished"{opened}><summary>Finished · {len(done)}'
                 f'</summary>{"".join(entry_html(one, scope, waits.get(one.name, 0)) for one in done)}</details>')
    return f'<nav class="rail" aria-label="Features">{html}</nav>'
