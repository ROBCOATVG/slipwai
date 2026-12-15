"""The two lists beside *Waiting on you*: what is only to be read, and what the check cleared.

Neither is a question. One project's list of what waited on its owner was six cards, five of them *N decisions
were taken for you. Read them?*; none held anything up, and together they pushed the one real question off
the screen. So what is only to be read has a tab of its own (`reading`), and what a check of trunk found done
and cleared is said under the questions, with a way to put it back (`cleared_html`).
"""
from __future__ import annotations

from typing import Any

from .ask_card import card as ask
from .ask_card import who_of
from .ask_check import SETTINGS, cleared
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
.w-decisions{flex:1 1 100%;order:3}.w-decisions summary{cursor:pointer;color:var(--teal);font-size:.86rem}
.w-decisions ol{margin:8px 0 4px;padding-left:1.4rem;display:grid;gap:6px;color:var(--ink-2);font-size:.88rem}
.w-switches{margin-top:12px;font-size:.86rem;color:var(--ink-2)}.w-switches summary{cursor:pointer;color:var(--ink-3)}
.w-switches ul{margin:8px 0 0;padding:0;list-style:none;display:grid;gap:6px}
.w-switches li{display:flex;gap:10px;align-items:center;justify-content:space-between}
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
            # Read opens them here, in the row. It was a link to the Decisions tab, which a project with
            # several features does not draw on this page: the press went nowhere.
            said = "".join(
                f'<li><b>{esc(each.get("id") or "")}</b> {esc(each.get("what") or "")}</li>'
                for each in one.get("decisions") or [] if isinstance(each, dict) and each.get("what"))
            opened = (f'<details class="w-decisions"><summary>Read</summary><ol>{said}</ol></details>' if said
                      else "")
            lines += (f'<li><span><b>{esc(fairway)}</b> · {len(stamps)} decision{"s" if len(stamps) != 1 else ""}'
                      f'</span><span class="w-act">'
                      + (button("Mark read", [call], primary=False) if controls else "") + f"</span>{opened}</li>")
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


#: Where an item of the one list is answered, by the anchor it points at: who asks, and the press that goes there.
#: The bands above the tabs and the questions drawn as asks already are not listed a second time.
ELSEWHERE = ("#from-streams", "#trunk", "#unlanded", "#checkout", "#col-waiting")
WHO = (("#mockups", "Storyboard", "Review the storyboard"), ("#storyboard-talk", "Storyboard", "Go to it"),
       ("#film-", "Demo", "Watch it"), ("#feedback", "Feedback reader", "Go to the feedback"),
       ("#stage-asks", "Board session", "Answer it"), ("#fitting", "Board session", "Open the session"))


def other_asks(listed: dict[str, Any], fleet: dict[str, Any], controls: bool = True) -> str:
    """Everything else on the one list, as asks on the *Needs you* tab: a storyboard waiting for its verdict,
    a capability on film or ready for a demo, feedback with a route to confirm, a question from the board's
    own session. Each was a line in the strip's list that led somewhere else on the page; the tab that says
    what needs a person left them out. A capability a person accepts has *Accept* here as well."""
    due = fleet.get("demo_due_in") or {}
    cards = ""
    for group, holds in (("holding", True), ("later", False)):
        for item in listed.get(group) or []:
            href = str(item.get("href") or "")
            if not href or href in ELSEWHERE or item.get("slice"):
                continue
            who, face = next(((who, face) for start, who, face in WHO if href.startswith(start)),
                             ("This project", "Go to it"))
            buttons = f'<a class="go" href="{esc(href)}">{esc(face)}</a>'
            capability = href.removeprefix("#film-") if href.startswith("#film-") else ""
            if capability in due and controls:
                accept = button("Accept", [("/feedback", {"verb": "accept", "capability": capability,
                                                          "fairway": due[capability]})])
                buttons = accept + buttons.replace("go", "quiet", 1)
            cards += ask({"who": who, "question": str(item.get("text") or ""), "buttons": buttons, "holds": holds,
                          "tag": "holds work up" if holds else "when you have time", "meta": "", "more": "",
                          "plain": True}, True)
    return f'<div class="w-section w-others">{cards}</div>' if cards else ""


def switches_html(fleet: dict[str, Any], controls: bool) -> str:
    """The check's two settings, each said as it stands with the press that changes it. They were lines in a
    file only; a person who does not want rows clearing by themselves turns it off here."""
    held = fleet.get("check_settings") or {}
    if not held or not controls:
        return ""
    lines = "".join(
        f'<li><span>{esc(face)}: <b>{"on" if held.get(name) else "off"}</b></span>'
        + button("Turn off" if held.get(name) else "Turn on",
                 [("/ask/setting", {"name": name, "on": not held.get(name)})], primary=False) + "</li>"
        for name, face in SETTINGS.items())
    return (f'<details class="w-switches"><summary>How the board checks before it asks</summary><ul>{lines}</ul>'
            f"</details>")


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
