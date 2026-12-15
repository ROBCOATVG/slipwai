"""One thing that waits on a person, drawn as a question from the agent that owns it.

One project's *Waiting on you* asked its owner to open two levels of Details, work out which line a decision
number referred to, press Done beside it, and otherwise type a `fleet.py tell` command in a terminal. Every
row carried what was needed to ask plainly — who raised it, what it wants, what would finish it — and drew
it as instructions instead.

So a row is an **ask**: who asks, one question, what is known and what nobody could check, the buttons that
answer it, and a box whose words go to whoever asked. **No step here names a command.** The numbered steps
`block_actions` writes are the terminal's (`slipwai fleet`); the board's way is the button or the box.
The card the row used to be stays under *Show its own lines*, for the needs and what the stream wrote.

Every button is one of the board's own POSTs (`waiting_inbox.button`), and the box posts `/tell`, as the
card's box always did: to the slice that asked, carrying the park or the question it answers.
"""
from __future__ import annotations

import json
from typing import Any

from .page_shell import esc

STYLE = """
.ask-card{display:grid;gap:8px;padding:12px 14px;border-radius:10px;background:var(--paper);
  border:1px solid var(--rule)}
.ask-card.holds{border-color:var(--brass)}
.ask-who{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;color:var(--ink-3);font-size:.8rem}
.ask-who b{color:var(--ink-2);font-weight:500}
.ask-who i{width:8px;height:8px;border-radius:50%;background:var(--rule);flex:none}
.ask-card.holds .ask-who i{background:var(--brass)}
.ask-who .chip{margin-left:auto}
.ask-q{margin:0;font-weight:600;font-size:.98rem;overflow-wrap:anywhere}
.ask-more{margin:0;color:var(--ink-2);font-size:.9rem;overflow-wrap:anywhere}
.ask-found{margin:0;padding:0;list-style:none;display:grid;gap:3px;font-size:.86rem;color:var(--ink-2)}
.ask-found li{display:flex;gap:8px;align-items:baseline}
.ask-found li::before{content:"✓";color:var(--good);font-weight:600;flex:none}
.ask-found li.no::before{content:"?";color:var(--brass)}
.ask-act{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ask-say{display:flex;gap:8px}
.ask-say input{flex:1;min-width:0;font:inherit;font-size:.88rem;padding:7px 10px;border-radius:8px;
  border:1px solid var(--rule);background:var(--paper);color:var(--ink)}
.ask-prog{height:6px;border-radius:3px;background:var(--rule-2);overflow:hidden}
.ask-prog i{display:block;height:100%;background:var(--teal)}
.ask-foot{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline;color:var(--ink-3);font-size:.78rem}
.ask-card details{flex:1 1 100%}.ask-card details>summary{cursor:pointer;color:var(--ink-3);font-size:.8rem}
"""

#: The box: its words go to whoever asked, by `/tell`, with what the row's own box carried. *No, not yet*
#: moves to the box rather than posting, since a no without what is wrong tells the stream nothing.
SCRIPT = """
document.addEventListener('click', event => {
  const no = event.target.closest('[data-ask-no]');
  if (!no) return;
  const box = no.closest('.ask-card').querySelector('.ask-say input');
  if (box) { box.placeholder = no.dataset.askNo; box.focus(); }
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


def who_of(fairway: str, slice_id: str = "") -> str:
    """Who a person reads as asking: the stream by its name. The chart's question is the planner's."""
    if slice_id == "chart":
        return "Planner"
    return f"{fairway.capitalize()} stream" if fairway else "This project"


def no_button(face: str, ask: str) -> str:
    """*No*, which takes a person to the box with what to say there."""
    return f'<button type="button" class="install" data-ask-no="{esc(ask)}">{esc(face)}</button>'


def box_html(row: dict[str, Any]) -> str:
    """The box under an ask, or nothing where the row names nobody to hear it."""
    to = row.get("to") or {}
    if not to.get("fairway"):
        return ""
    name = str(row.get("who") or "the stream")
    name = "the " + name[0].lower() + name[1:]
    return (f"<form class=\"ask-say\" data-ask-to='{esc(json.dumps(to))}'><input placeholder=\"Or say anything to "
            f'{esc(name)}" aria-label="Message {esc(name)}"><button type="submit" class="install">Send</button></form>')


def card(row: dict[str, Any], controls: bool) -> str:
    """One ask. `row` is a waiting row as `waiting_inbox` places it: `question`, `detail`, `found`,
    `unproven`, `buttons`, `who`, `to`, `meta`, `tag`, `holds`, `done` and `more`, the card it used to be."""
    found = "".join(f"<li>{esc(one)}</li>" for one in row.get("found") or [])
    found += "".join(f'<li class="no">{esc(one)}</li>' for one in row.get("unproven") or [])
    done = row.get("done")  # (met, of): the bar a card with several needs always had
    tag = f'<span class="chip">{esc(row["tag"])}</span>' if row.get("tag") else ""
    return (f'<div class="ask-card w-row{" holds" if row.get("holds") else ""}">'
            f'<div class="ask-who"><i></i><b>{esc(row.get("who") or "This project")}</b>{tag}</div>'
            f'<p class="ask-q">{esc(row.get("question") or row.get("title") or "")}</p>'
            + (f'<p class="ask-more">{esc(row["detail"])}</p>' if row.get("detail") else "")
            + (f'<ul class="ask-found">{found}</ul>' if found else "")
            + (f'<div class="ask-prog" title="{int(done[0])} of {int(done[1])} done">'
               f'<i style="width:{round(100 * done[0] / done[1])}%"></i></div>' if done and done[1] > 1 else "")
            + (f'<div class="ask-act w-act">{row.get("buttons") or ""}</div>' if controls and row.get("buttons")
               else "")
            + (box_html(row) if controls else "")
            + f'<div class="ask-foot">{esc(row.get("meta") or "")}'
            + (f'<span>{esc(row["own"])}</span>' if row.get("own") else "")
            + f'<details><summary>Show its own lines</summary>{row.get("more") or ""}</details></div></div>')
