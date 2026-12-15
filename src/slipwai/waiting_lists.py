"""The two lists beside *Waiting on you*: what is only to be read, and what the check cleared.

Neither is a question. One project's list of what waited on its owner was six cards, five of them *N decisions
were taken for you. Read them?*; none held anything up, and together they pushed the one real question off
the screen. So what is only to be read has a tab of its own (`reading`), and what a check of trunk found done
and cleared is said under the questions, with a way to put it back (`cleared_html`).
"""
from __future__ import annotations

from typing import Any

from .ask_card import who_of
from .ask_check import cleared
from .fleet_page import first_sentence
from .page_shell import esc
from .waiting_inbox import button, to_read

STYLE = """
.w-read-head{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between}
.w-read-head h2,.w-read-head p{margin:0}
.w-read{margin:10px 0 0;padding:0;list-style:none;display:grid}
.w-read li{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between;
  padding:8px 2px;border-top:1px solid var(--rule-2);font-size:.9rem}
.w-read li>span:first-child{flex:1 1 18rem;min-width:0;overflow-wrap:anywhere}
.w-cleared{margin:0;padding:0;list-style:none;display:grid;gap:6px}
.w-cleared li{display:flex;gap:10px;align-items:center;justify-content:space-between;padding:8px 12px;
  border-radius:8px;border:1px solid var(--rule-2);font-size:.88rem}
.w-cleared li span{min-width:0;display:grid;gap:2px}.w-cleared small{color:var(--ink-3);font-size:.78rem}
.w-cleared li span::before{content:"✓ done";color:var(--good);font-size:.74rem;font-weight:600}
"""


def reading(fleet: dict[str, Any], controls: bool = True) -> tuple[int, str]:
    """The reading list: how many things are on it, and its card — or `(0, "")`.

    One project's list of what waited on its owner was six cards, five of them *N decisions were taken for
    you. Read them?*. None held anything up, and together they pushed the one real question off the screen.
    So what is only to be read has a tab of its own: a line a stream with how many, *Read* to open them in
    the decision log, *Mark read*, and one button for all of it. Notes are here too, each with *Done*."""
    rows = [one for one in fleet.get("inbox") or [] if to_read(one)]
    lines, every, count = "", [], 0
    for one in rows:
        fairway = str(one.get("fairway") or "")
        if one.get("kind") == "decisions":
            stamps = [str(each.get("t") if isinstance(each, dict) else each) for each in one.get("decisions") or []]
            call = ("/read", {"fairway": fairway, "decisions": stamps})
            every.append(call)
            count += len(stamps)
            lines += (f'<li><span><b>{esc(fairway)}</b> · {len(stamps)} decision{"s" if len(stamps) != 1 else ""}'
                      f'</span><span class="w-act"><a class="quiet" href="#decisions">Read</a>'
                      + (button("Mark read", [call], primary=False) if controls else "") + "</span></li>")
        else:
            count += 1
            said = first_sentence(str(one.get("what") or ""), 200)
            lines += (f'<li><span><b>{esc(who_of(fairway))}</b> · {esc(said)}</span><span class="w-act">'
                      + (button("Done", [("/dismiss", {"fairway": fairway, "told": one["t"]})], primary=False)
                         if controls else "") + "</span></li>")
    if not rows:
        return 0, ""
    all_read = button(f"Mark all {sum(len(call[1]['decisions']) for call in every)} decisions read", every) \
        if controls and len(every) > 1 else ""
    return count, (f'<div class="card" id="to-read" data-count="{count}"><div class="w-read-head"><div>'
                   f'<h2>To read</h2><p class="empty">'
                   f"Decisions taken for you while you were away, and notes. Nothing waits on these.</p></div>"
                   f'{all_read}</div><ul class="w-read">{lines}</ul></div>')


def cleared_html(fleet: dict[str, Any], controls: bool) -> str:
    """What the check found done on trunk today and cleared, each with *Put it back*: said, so that a row
    leaving by itself is never a row a person wonders about."""
    rows = cleared(fleet.get("checks") or {})
    if not rows:
        return ""
    lines = "".join(
        f'<li><span>{esc(one.get("title") or "")}<small>{esc("; ".join(one.get("found") or []))}</small></span>'
        + (button("Put it back", [("/ask/back", {"key": key})], primary=False) if controls else "") + "</li>"
        for key, one in rows)
    return (f'<section class="w-section" id="w-cleared"><header><h3>Cleared by the check · {len(rows)}</h3>'
            f"<p>A read of trunk found each of these done, so nobody was asked. Put one back if it is not.</p>"
            f'</header><ul class="w-cleared">{lines}</ul></section>')
