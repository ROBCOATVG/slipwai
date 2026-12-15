"""One thing that waits on a person, drawn as a question from the agent that owns it.

One project's *Waiting on you* asked its owner to open two levels of Details, work out which line a decision
number referred to, press Done beside it, and otherwise type a `fleet.py tell` command in a terminal. Every
row carried what was needed to ask plainly — who raised it, what it wants, what would finish it — and drew
it as instructions instead.

So a row is an **ask**: who asks, one question, the buttons that answer it, and *Open*, which opens the
agent view (`agent_view`) on whoever asked. **The card is short on purpose**: what is known and what nobody
could check, the box whose words go to whoever asked, and the card the row used to be — its needs and what
the stream wrote — are in the ask's `<template>`, which the agent view shows above the conversation.

**No step here names a command.** The numbered steps `block_actions` writes are the terminal's
(`slipwai fleet`); the board's way is the button or the box. Every button is one of the board's own POSTs
(`waiting_inbox.button`), and the box posts `/tell`, as the card's box always did: to the slice that asked,
carrying the park or the question it answers.
"""
from __future__ import annotations

import json
from typing import Any

from .agent_view import SCRIPT as VIEW_SCRIPT
from .agent_view import STYLE as VIEW_STYLE
from .agent_view import opener
from .page_shell import esc
from .talk_waits import captain_window, window

STYLE = VIEW_STYLE + """
.ask-card{display:grid;gap:8px;padding:12px 14px;border-radius:10px;background:var(--paper);
  border:1px solid var(--rule)}
.ask-card.holds{border-color:var(--brass)}
.ask-who{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;color:var(--ink-3);font-size:.8rem}
.ask-who b{color:var(--ink-2);font-weight:500}
.ask-who i{width:8px;height:8px;border-radius:50%;background:var(--rule);flex:none}
.ask-card.holds .ask-who i{background:var(--brass)}
.ask-who .chip{margin-left:auto}
.ask-q{margin:0;font-weight:600;font-size:.98rem;overflow-wrap:anywhere}
.ask-about{margin:-4px 0 0;color:var(--ink-2);font-size:.9rem;overflow-wrap:anywhere}
.ask-more{margin:0;color:var(--ink-2);font-size:.9rem;overflow-wrap:anywhere}
.ask-found{margin:0;padding:0;list-style:none;display:grid;gap:3px;font-size:.86rem;color:var(--ink-2)}
.ask-found li{display:flex;gap:8px;align-items:baseline}
.ask-found li::before{content:"✓";color:var(--good);font-weight:600;flex:none}
.ask-found li.no::before{content:"?";color:var(--brass)}
.ask-act{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ask-act .open{margin-left:auto}
.ask-say{display:flex;gap:8px}
.ask-say input{flex:1;min-width:0;font:inherit;font-size:.88rem;padding:7px 10px;border-radius:8px;
  border:1px solid var(--rule);background:var(--paper);color:var(--ink)}
.ask-prog{height:6px;border-radius:3px;background:var(--rule-2);overflow:hidden}
.ask-prog i{display:block;height:100%;background:var(--teal)}
.ask-foot{color:var(--ink-3);font-size:.78rem;margin:0}
.ask-own>summary{cursor:pointer;color:var(--ink-3);font-size:.8rem}
"""

#: The box: its words go to whoever asked, by `/tell`, with what the row's own box carried. *No, not yet*
#: opens the agent view on its box rather than posting, since a no without what is wrong tells the stream
#: nothing.
SCRIPT = VIEW_SCRIPT + """
document.addEventListener('click', event => {
  const no = event.target.closest('[data-ask-no]');
  if (!no) return;
  const card = no.closest('.ask-card'), open = card && card.querySelector('[data-agent-open]');
  if (open && window.openAgent) openAgent(open, no.dataset.askNo);
});
// Fix it, on a red trunk the mender gave up on (`trunk_card`): the note goes with it, and the band repaints.
document.addEventListener('submit', async event => {
  const fix = event.target.closest('[data-fix-it]');
  if (!fix) return;
  event.preventDefault();
  const press = fix.querySelector('button');
  press.disabled = true;
  const answer = await fetch('/mender/fix', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                             body: JSON.stringify({note: fix.querySelector('input').value.trim()})});
  if (answer.ok) location.reload(); else { press.disabled = false; alert(await answer.text()); }
});
document.addEventListener('submit', async event => {
  const form = event.target.closest('.ask-say');
  if (!form) return;
  event.preventDefault();
  const box = form.querySelector('input'), words = box.value.trim();
  if (!words) { box.focus(); return; }
  const send = form.querySelector('button');
  send.disabled = true;
  const answer = await fetch('/tell', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                       body: JSON.stringify({...JSON.parse(form.dataset.askTo), message: words})});
  if (answer.ok) location.reload(); else { send.disabled = false; alert(await answer.text()); }
});
"""

#: How soon each kind of agent hears what a person types, said in the agent view.
HEARS = {"slice": "It hears at the end of its turn, or at once if you interrupt.",
         "captain": "It hears at its next wake-up.",
         "none": "Nothing here can be typed to yet; the buttons are how it is answered."}


def who_of(fairway: str, slice_id: str = "") -> str:
    """Who a person reads as asking: the stream's captain, as the strip names it. The chart's is the planner's."""
    if slice_id == "chart":
        return "Planner"
    return f"Captain · {fairway}" if fairway else "This project"


def no_button(face: str, ask: str) -> str:
    """*No*, which takes a person to the box with what to say there."""
    return f'<button type="button" class="install" data-ask-no="{esc(ask)}">{esc(face)}</button>'


def view_of(row: dict[str, Any]) -> str:
    """The opener for whoever asked: the slice's conversation where the row names a slice in flight, its
    captain's otherwise, and a line where there is nobody to type to."""
    to = row.get("to") or {}
    fairway, slice_id = str(to.get("fairway") or ""), str(to.get("slice") or "")
    who = str(row.get("who") or "This project")
    if fairway and slice_id and slice_id != "chart":
        return opener(f"{slice_id} · {who}", window(fairway, slice_id), HEARS["slice"])
    if fairway:
        return opener(who, captain_window(fairway), HEARS["captain"])
    return opener(who, none=HEARS["none"])


def box_html(row: dict[str, Any]) -> str:
    """The box under an ask, or nothing where the row names nobody to hear it."""
    to = row.get("to") or {}
    if not to.get("fairway"):
        return ""
    name = str(to.get("slice") or "") or f"the {to['fairway']} captain"
    name = "the planner" if name == "chart" else name
    return (f"<form class=\"ask-say\" data-ask-to='{esc(json.dumps(to))}'><input placeholder=\"Say anything to "
            f'{esc(name)}" aria-label="Message {esc(name)}"><button type="submit" class="go">Send</button></form>')


def card(row: dict[str, Any], controls: bool) -> str:
    """One ask. `row` is a waiting row as `waiting_inbox` places it: `question`, `detail`, `found`,
    `unproven`, `buttons`, `who`, `to`, `meta`, `tag`, `holds`, `done` and `more`, the card it used to be."""
    found = "".join(f"<li>{esc(one)}</li>" for one in row.get("found") or [])
    found += "".join(f'<li class="no">{esc(one)}</li>' for one in row.get("unproven") or [])
    done = row.get("done")  # (met, of): the bar a card with several needs always had
    tag = f'<span class="chip">{esc(row["tag"])}</span>' if row.get("tag") else ""
    key = f'{row.get("who")}|{row.get("meta")}|{row.get("question")}'
    # One line of what it is about, where the question alone does not say: the rest is a press away.
    detail = str(row.get("detail") or "")
    about = "" if detail in str(row.get("question") or "") else detail[:180] + ("…" if len(detail) > 180 else "")
    full = ((f'<p class="ask-more">{esc(row["detail"])}</p>' if row.get("detail") else "")
            + (f'<ul class="ask-found">{found}</ul>' if found else "")
            + (box_html(row) if controls else "")
            + (f'<p class="ask-foot">{esc(row["own"])}</p>' if row.get("own") else "")
            + f'<details class="ask-own"><summary>Show its own lines</summary>{row.get("more") or ""}</details>')
    return (f'<div class="ask-card w-row{" holds" if row.get("holds") else ""}" data-ask-key="{esc(key)}">'
            f'<div class="ask-who"><i></i><b>{esc(row.get("who") or "This project")}</b>'
            f'<span>{esc(row.get("meta") or "")}</span>{tag}</div>'
            f'<p class="ask-q">{esc(row.get("question") or row.get("title") or "")}</p>'
            + (f'<p class="ask-about">{esc(about)}</p>' if about else "")
            + (f'<div class="ask-prog" title="{int(done[0])} of {int(done[1])} done">'
               f'<i style="width:{round(100 * done[0] / done[1])}%"></i></div>' if done and done[1] > 1 else "")
            + f'<div class="ask-act w-act">{(row.get("buttons") or "") if controls else ""}'
            + ("</div></div>" if row.get("plain") else
               f'<button type="button" class="install open" {view_of(row)}>Open</button></div>'
               f"<template>{full}</template></div>"))
