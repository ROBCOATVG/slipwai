"""The All features Work tab: a swimlane per feature, each holding that feature's five columns.

Each swimlane is a band of its own (`work-<feature>`), so one whose slices did not move is not swapped and a
person typing an answer into a card of one does not hold the others still. A swimlane is sent closed; the
script opens the features in progress on first paint, remembers what a person opened or collapsed in this
browser, and puts that back after each swap. A finished feature is one line: what it built and that it is
finished, with a link to its own window — its columns are all *Done*, and drawing them is the noise.
"""
from __future__ import annotations

from .feature_fold import Feature
from .feature_scope import address, pill_html, progress_html
from .page_shell import esc
from .screens_card import TITLES
from .slice_card import slice_html
from .voyage import COLUMNS

STYLE = """
.swimlane{border:1px solid var(--rule);border-radius:10px;padding:8px 12px;margin:0 0 10px;background:var(--ground)}
.swimlane>summary{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;cursor:pointer;list-style:none}
.swimlane>summary::-webkit-details-marker{display:none}
.swimlane .tag{font-family:var(--mono);font-size:.76rem;color:var(--ink-3)}
.swimlane .spacer{flex:1}
.swimlane .columns{margin-top:10px}
.swimlane.finished{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;opacity:.85}
.swimlane .waits{font-size:.72rem;padding:0 6px;border-radius:999px;background:var(--brass-soft);color:var(--brass)}
"""

#: Opens the swimlanes a person has not chosen for, by whether the feature is in progress, and keeps a choice.
SCRIPT = """
(function(){
  const key = 'voyage-swimlanes';
  let kept = {};
  try { kept = JSON.parse(localStorage.getItem(key) || '{}') || {}; } catch (fault) {}
  const apply = () => document.querySelectorAll('details.swimlane').forEach(one => {
    const name = one.dataset.swimlane;
    const want = Object.prototype.hasOwnProperty.call(kept, name) ? kept[name] : one.dataset.going === '1';
    if (one.open !== want) one.open = want;
  });
  document.addEventListener('click', event => {
    const summary = event.target.closest('details.swimlane > summary');
    if (!summary || event.target.closest('a')) return;
    const one = summary.parentElement;
    kept[one.dataset.swimlane] = !one.open;
    try { localStorage.setItem(key, JSON.stringify(kept)); } catch (fault) {}
  }, true);
  apply();
  new MutationObserver(apply).observe(document.body, {childList: true, subtree: true});
})();
"""


def summary_html(feature: Feature, waits: int) -> str:
    tag = f'<span class="tag">{esc(feature.tag)}</span>' if feature.tag else ""
    said = f'<span class="waits">{waits} waiting</span>' if waits else ""
    return (f"{tag}<b>{esc(feature.name)}</b>{pill_html(feature)}{progress_html(feature)}{said}"
            f'<span class="spacer"></span><a class="quiet" href="{esc(address(feature.name, "work"))}">Open</a>')


def columns_html(rows: list[dict[str, str]], held: set[str]) -> str:
    """The five columns for one feature's slices: the Work tab's columns, without the ids that name the one."""
    html = ""
    for state in COLUMNS:
        mine = [row for row in rows if ("waiting" if row["slice"] in held
                                        else "queued" if row["state"] == "waiting" else row["state"]) == state]
        cards = "".join(slice_html(row) for row in mine) or '<p class="empty">none</p>'
        html += f'<div class="col {esc(state)}"><h3>{esc(TITLES[state])} · {len(mine)}</h3>{cards}</div>'
    return f'<div class="columns">{html}</div>'


def swimlane_html(feature: Feature, rows: list[dict[str, str]], held: set[str], waits: int) -> str:
    """One feature's swimlane: a line for a finished feature, else its columns behind its summary."""
    if feature.finished:
        return f'<div class="swimlane finished" id="swimlane-{esc(feature.name)}">{summary_html(feature, waits)}</div>'
    going = "1" if feature.state in ("building", "built") else "0"
    body = columns_html(rows, held) if rows else '<p class="empty">No slices yet: ' \
        f'{esc(feature.detail or "the chart and the split are where they come from")}.</p>'
    return (f'<details class="swimlane {esc(feature.state)}" data-card="swimlane-{esc(feature.name)}" '
            f'data-swimlane="{esc(feature.name)}" data-going="{going}"><summary>{summary_html(feature, waits)}'
            f"</summary>{body}</details>")


def band_name(feature: str) -> str:
    """The band a feature's swimlane is swapped as."""
    return f"work-{feature}"


def swimlanes(features: list[Feature], rows: list[dict[str, str]], held: set[str],
              waits: dict[str, int]) -> dict[str, str]:
    """Every feature's swimlane, by the band it is swapped as. An idea not yet a feature has none."""
    return {band_name(one.name): swimlane_html(one, [row for row in rows if row.get("feature") == one.name], held,
                                               waits.get(one.name, 0))
            for one in features if not one.idea}
