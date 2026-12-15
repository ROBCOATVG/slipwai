"""Which feature the Voyage window is showing, carried in its address: `/voyage?feature=<name>` or `all`.

A project with one feature and no idea waiting sees the page it always saw: no rail, the same tabs, nothing
scoped. Once there is a second feature, or an idea on its way to being one, the window is about one feature
or about all of them, and which is in the address, as the seat already is — so a link to a feature's Work
tab is a link, a reload keeps it, and two windows can look at two features. The poll asks with the same
scope (`/live.json?feature=<name>`), so every band it sends is that feature's.

Without a `feature` in the address the window shows the one this browser last looked at, else all of them:
the page's script remembers it, since the server keeps nothing per window but the seat.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import quote, unquote

from .feature_fold import Feature
from .page_shell import esc
from .seats import parameter

ALL = "all"
#: The address's key.
PARAM = "feature"

STYLE = """
.by-feature{display:grid;grid-template-columns:minmax(190px,240px) minmax(0,1fr);gap:18px;align-items:start}
@media (max-width:900px){.by-feature{grid-template-columns:1fr}}
.feature-main{min-width:0}
.feature-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin:0 0 10px}
.feature-head h2{margin:0;font-size:1.05rem}
.feature-head .tag{font-family:var(--mono);font-size:.78rem;color:var(--ink-3)}
.feature-head .spacer{flex:1}
.pill{font-size:.72rem;padding:1px 8px;border-radius:999px;border:1px solid var(--rule);color:var(--ink-2);
  white-space:nowrap}
.pill.building{border-color:var(--brass);color:var(--brass)}
.pill.built{border-color:var(--warn);color:var(--warn)}
.pill.finished{border-color:var(--teal);color:var(--teal)}
.progress{display:inline-block;width:80px;height:6px;border-radius:3px;background:var(--rule-2);overflow:hidden;
  vertical-align:middle}
.progress i{display:block;height:100%;background:var(--teal)}
.spec-frame{width:100%;height:70vh;border:1px solid var(--rule);border-radius:8px;background:#fff}
.parked-banner{border:1px solid var(--critical);border-radius:8px;padding:6px 12px;margin:0 0 10px;font-size:.86rem;
  color:var(--ink-2)}
"""

#: Keeps the scope on the one poll, and remembers the last one this browser looked at. The page's own
#: `fetch('/live.json')` is left as it is and given the scope here, as `SEATED` gives every fetch its seat.
SCRIPT = """
(function(){
  const params = new URLSearchParams(location.search);
  const FEATURE = params.get('feature') || '';
  if (!FEATURE) {
    let kept = '';
    try { kept = localStorage.getItem('voyage-feature') || ''; } catch (fault) {}
    if (kept && kept !== 'all') {
      params.set('feature', kept); location.replace(location.pathname + '?' + params); return;
    }
  } else { try { localStorage.setItem('voyage-feature', FEATURE); } catch (fault) {} }
  const plain = window.fetch.bind(window);
  window.fetch = (where, how) => {
    const path = typeof where === 'string' ? where.split('?')[0] : '';
    if (FEATURE && (path === '/live.json' || path === '/voyage.json')) {
      const url = new URL(where, location.href);
      if (!url.searchParams.has('feature')) url.searchParams.set('feature', FEATURE);
      where = url.pathname + url.search;
    }
    // What is said to a stream from a feature's window says which feature it is about.
    if (FEATURE && FEATURE !== 'all' && (path === '/tell' || path === '/talk/say') && how
        && typeof how.body === 'string') {
      try {
        const body = JSON.parse(how.body);
        if (!body.feature) body.feature = FEATURE;
        how = Object.assign({}, how, {body: JSON.stringify(body)});
      } catch (fault) {}
    }
    return plain(where, how);
  };
})();
"""


@dataclass(frozen=True)
class Scoped:
    """What a window scoped to a feature, or to all of them, adds to the page: drawn around the strip and tabs."""

    scope: str
    rail: str = ""
    head: str = ""
    tabs: Callable[[list[tuple[str, str, str]]], list[tuple[str, str, str]]] = field(default=lambda tabs: tabs)
    #: What stands in the Work tab in place of the one set of columns: on All features, the swimlanes.
    work: str = ""
    #: The bands this view adds, by name, which the poll sends beside the page's own.
    bands: dict[str, str] = field(default_factory=dict)
    style: str = ""
    script: str = ""
    #: Drawn outside every band, after the tabs: the close dialog and the Carried over list, never repainted.
    outside: str = ""


def multi(features: list[Feature]) -> bool:
    """Whether the window is about one feature among several: more than one, or any idea waiting to be one."""
    return len(features) > 1 or any(one.state in ("captured", "assessing") for one in features)


def scope_of(query: str, features: list[Feature]) -> str:
    """The feature the address names where it is one of these, else all of them."""
    named = unquote(parameter(query, PARAM)).strip()
    return named if any(one.name == named for one in features) else ALL


def chosen(features: list[Feature], scope: str) -> Feature | None:
    return next((one for one in features if one.name == scope), None)


def rows_in(rows: list[dict[str, str]], scope: str) -> list[dict[str, str]]:
    """The slices of the feature in view, or every slice."""
    return rows if scope in ("", ALL) else [row for row in rows if row.get("feature") == scope]


def of_feature(found: list[dict[str, str]], scope: str) -> list[dict[str, str]]:
    """Screenshots or mock-ups of the feature in view, or every one."""
    return found if scope in ("", ALL) else [one for one in found if one.get("feature") == scope]


def address(scope: str, tab: str = "") -> str:
    """Where a link to a feature, or to all of them, goes: the Voyage at that scope, on a tab where named."""
    return f"/voyage?{PARAM}={quote(scope, safe='')}" + (f"#tab-{tab}" if tab else "")


def progress_html(feature: Feature) -> str:
    """A bar of done slices over all of them, or nothing for a feature with no slice yet."""
    if not feature.slices:
        return ""
    share = round(100 * feature.done / len(feature.slices))
    return (f'<span class="progress" title="{feature.done} of {len(feature.slices)} slices done">'
            f'<i style="width:{share}%"></i></span> <small>{feature.done}/{len(feature.slices)}</small>')


def pill_html(feature: Feature) -> str:
    return f'<span class="pill {esc(feature.state)}">{esc(feature.pill)}</span>'


def head_html(feature: Feature, actions: str = "") -> str:
    """The line above a single feature's tabs: its tag, its name, its pill, its progress, and what can be done."""
    tag = f'<span class="tag">{esc(feature.tag)}</span>' if feature.tag else ""
    detail = f'<small class="empty">{esc(feature.detail)}</small>' if feature.detail else ""
    return (f'<div class="feature-head" id="feature-head">{tag}<h2>{esc(feature.name)}</h2>{pill_html(feature)}'
            f'{progress_html(feature)}{detail}<span class="spacer"></span>{actions}</div>')


def spec_card(feature: str, seat: str = "") -> str:
    """The feature's specification, as the board renders it, in a frame — a frame fetches without the page's
    script, so the seat goes on its address."""
    where = f"/spec/{quote(feature, safe='')}" + (f"?seat={quote(seat, safe='')}" if seat else "")
    return (f'<div class="card" id="spec"><div class="work-head"><h2>Specification</h2>'
            f'<a class="quiet" href="{esc(where)}" target="_blank" rel="noopener">Open in its own window</a></div>'
            f'<iframe class="spec-frame" src="{esc(where)}" title="The specification of {esc(feature)}">'
            "</iframe></div>")


def banner_html(feature: Feature, inbox: list[dict], fairway_of: dict[str, str], done: set[str]) -> str:
    """One slim line on a feature's window for each stream that works it and is parked as a whole, linked to
    the park. A stream works a feature where the chart gives it a slice of the feature that is not done."""
    working = {fairway_of[piece] for piece in feature.slices if piece not in done and fairway_of.get(piece)}
    parks = [row for row in inbox if row.get("kind") == "parked" and not row.get("slice")
             and row.get("fairway") in working and row.get("paused") != "yes"]
    return "".join(f'<p class="parked-banner" role="status">The {esc(str(row["fairway"]))} stream, which works this '
                   f'feature, is parked: {esc(str(row.get("what") or "")[:160])} — <a href="#from-streams">see the '
                   "park</a></p>" for row in parks)
