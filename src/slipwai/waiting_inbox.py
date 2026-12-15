"""Waiting on you as an inbox: one compact row per thing, one button that finishes it, in the order attention goes.

manda's list held thirty-eight items, each a card of seven hundred pixels with its why, its numbered steps and
its checklist open, and three of them needed the person. The rest were edits a slice may not make itself,
hand-backs probably landed already, a park an earlier slipwai wrote, and decisions to read — all drawn alike,
so the person read the whole list as work to do by hand and could not find the three.

So each row is a title, one line of why, where it came from, and the button that finishes it; the card it was
is kept under *Details*, for the steps and the box to answer in. A row that needs a judgement has **Talk about
this** where its answer box was: one line is rarely where a judgement gets made, so the press opens the
console on that question, the person talks it through, and the answer is sent from under the conversation
(`console_page`), to the same slice and carrying the same marks the box carried. The sections are what a
person does with them:
**Needs your judgement** (what only they can decide), **The mender tried these** (the trunk mender would
land them and has spent its attempts: *Have the mender try again*), **Needs your hands** (a thing on this
machine, or a need only a person can tick, with why it is theirs), and **Tidy up** (probably done, obsolete,
notes and decisions to read), each section finished in one press. Every button is a list of the board's own
POSTs, so this adds no new way to change anything but `/keep`, which confirms a chart question's
recommendation.

What the mender will do, or what lands with its slice's merge, is not here at all: it waits on nobody, so it
is its own card, **The mender will do these** (`mender_card`). manda's *Waiting on you* held seven things and
one needed the person (#172). Each row leads with the session's plain line, and the agent's own words are under
*Details*; a line written before there was a plain one says the wording is the agent's.
"""
from __future__ import annotations

import json
from typing import Any

from .ask_card import SCRIPT as ASK_SCRIPT
from .ask_card import STYLE as ASK_STYLE
from .ask_card import card as ask
from .ask_card import no_button, who_of
from .ask_check import cleared, key_of
from .block_card import go_html, verdict_html
from .bridge_page import inbox_rows
from .fleet_page import first_sentence, group_card, needs_title, when
from .page_shell import esc

#: Section key, its heading, what it is for, the bulk button's face, and whether its rows count as needing you.
SECTIONS = (
    ("judgement", "Needs your judgement", "Only you can answer these. Each says what is assumed meanwhile.", "", True),
    ("harness", "The mender tried these",
     "Edits a slice may not make itself. The trunk mender would make them, and has spent its attempts: each says "
     "what stopped it.", "Have the mender try all again", False),
    ("hands", "Needs your hands", "Something on this machine, or a need only a person can tick.", "", True),
    ("tidy", "Tidy up", "Nothing waits on these. Clear them so the real ones stand out.", "Clear all", False),
)

STYLE = ASK_STYLE + """
.w-head{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 12px}
.w-count{display:inline-flex;gap:6px;align-items:baseline;padding:6px 12px;border-radius:999px;background:var(--rule-2);
  color:var(--ink-2);font-size:.86rem}
.w-count b{font-size:1rem;color:var(--ink)}
.w-count.you{background:var(--brass-soft);color:var(--brass)}.w-count.you b{color:var(--brass)}
.w-section{display:grid;gap:8px;margin:14px 0}
.w-section>header{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:baseline;justify-content:space-between}
.w-section h3{margin:0;font-size:1rem}.w-section header p{margin:0;color:var(--ink-3);font-size:.84rem;flex:1 1 320px}
.w-act{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.w-cleared{margin:0;padding:0;list-style:none;display:grid;gap:6px}
.w-cleared li{display:flex;gap:10px;align-items:center;justify-content:space-between;padding:8px 12px;
  border-radius:8px;border:1px solid var(--rule-2);font-size:.88rem}
.w-cleared li span{min-width:0;display:grid;gap:2px}.w-cleared small{color:var(--ink-3);font-size:.78rem}
.w-cleared li span::before{content:"✓ done";color:var(--good);font-size:.74rem;font-weight:600}
"""

#: One handler for every button here: `data-w-post` is a list of [route, body], posted in order, then one reload.
SCRIPT = """
document.addEventListener('click', async event => {
  const press = event.target.closest('[data-w-post]');
  if (!press) return;
  press.disabled = true;
  const scope = press.dataset.wBulk ? document.getElementById(press.dataset.wBulk) : null;
  const calls = scope ? [...scope.querySelectorAll('[data-w-post]:not([data-w-bulk])')]
                          .filter(one => one.dataset.wPrimary === 'yes').flatMap(one => JSON.parse(one.dataset.wPost))
                      : JSON.parse(press.dataset.wPost);
  for (const [path, body] of calls) {
    const answer = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'},
                                      body: JSON.stringify(body)});
    if (!answer.ok) { press.disabled = false; alert(await answer.text()); return; }
  }
  location.reload();
});
""" + ASK_SCRIPT


def button(face: str, calls: list[tuple[str, dict]], primary: bool = True) -> str:
    """A button that posts `calls` in order; the primary one is what the section's bulk button presses for it."""
    shape = "go" if primary else "install"
    return (f'<button type="button" class="{shape}" data-w-primary="{"yes" if primary else ""}" '
            f"data-w-post='{esc(json.dumps(calls))}'>{esc(face)}</button>")


#: How much of what was asked goes with the press. The console reads the logs for the rest.
ASKED = 1500


def talk_button(title: str, asked: str, fairway: str, slice_id: str, of: str, question: str = "",
                primary: bool = True) -> str:
    """*Talk about this*, where a question or a park had a one-line box: it opens the console on this row
    (`console_page`), and what it carries is what the box carried — the slice that asked, what the answer is
    an answer to — so the answer sent at the end of the talk lands where a typed one did."""
    about = {"title": title, "asked": asked[:ASKED], "fairway": fairway, "slice": slice_id, "of": of,
             "question": question}
    return (f'<button type="button" class="{"go" if primary else "install"}" '
            f"data-w-talk='{esc(json.dumps(about))}'>Talk about this</button>")


def opener(face: str, primary: bool = True) -> str:
    """A button whose answer is in the agent view: it opens it, on the ask it sits in (`ask_card.SCRIPT`)."""
    return f'<button type="button" class="{"go" if primary else "install"}" data-ask-no="">{esc(face)}</button>'


def ticks(group: dict) -> list[tuple[str, dict]]:
    """Every unmet need of every park in a group, ticked: what *Mark done* and *Confirm* post."""
    return [("/need", {"fairway": park["fairway"], "parked": park["t"], "need": int(need.get("index", i))})
            for park in group.get("parks") or [] for i, need in enumerate(group.get("needs") or [])
            if need.get("met") != "yes"]


#: Said under a row whose needs carry no plain line: written before there was one, in the agent's words.
OWN_WORDS = "In the agent's own words: the session that raised it wrote no plain line."
#: What *No* asks for in the box, by what the row is.
NOT_YET = "Say what is still wrong, then press Send"


def group_row(group: dict, controls: bool, answers: str = "",
              checks: dict[str, dict[str, Any]] | None = None) -> tuple[str, dict[str, Any]]:
    """Which section a park or hand-back goes in, and its ask; `answers` is the box a hand-back is answered in,
    and `checks` what a read of trunk found for a row that is probably done (`ask_check`)."""
    needs = group.get("needs") or []
    action = group.get("action") or {}
    kind = str(action.get("kind") or "")
    parks = group.get("parks") or []
    said = needs_title(needs) or str(group.get("plain") or group.get("what") or "")
    title = first_sentence(said, 110) or "A park"
    met = sum(1 for need in needs if need.get("met") == "yes")
    slices = list(dict.fromkeys(group.get("slices") or []))
    meta = " · ".join(bit for bit in (", ".join(slices), f"since {when(group['t'])}",
                                      f"{met} of {len(needs)} done" if needs else "") if bit)
    unmet = [need for need in needs if need.get("met") != "yes"]
    # Why it is the person's, where a need says (`need_who`), before the steps' first sentence.
    whose = next((str(need["whose"]) for need in unmet if need.get("whose")), "")
    own = OWN_WORDS if unmet and not any(need.get("plain") for need in unmet) else ""
    newest = max(parks or [{}], key=lambda park: str(park.get("t", "")))
    fairway, aim = str(newest.get("fairway") or ""), str(newest.get("aim") or newest.get("slice") or "")
    row: dict[str, Any] = {
        "title": title, "question": title, "detail": first_sentence(whose or str(action.get("why") or ""), 160),
        "meta": meta, "more": group_card(group, controls) + answers, "buttons": "", "own": own,
        "who": who_of(fairway), "to": {"fairway": fairway, "slice": aim, "of": str(newest.get("key") or "")},
        "found": [str(need.get("plain") or need.get("what")) for need in needs if need.get("met") == "yes"][:3],
        "unproven": [], "tag": "", "holds": False, "done": (met, len(needs))}
    if group.get("obsolete"):
        row.update(question="An older version of slipwai left this note, and nothing acts on it now. Clear it?",
                   detail=title, tag="left over", to={})
        row["buttons"] = button("Clear it", [("/dismiss", {"fairway": park["fairway"], "told": park["t"]})
                                             for park in parks])
        return "tidy", row
    if group.get("probably"):
        key = key_of(group)
        checked = (checks or {}).get(key) or {}
        again = button("Check again", [("/ask/check", {"key": key})], primary=False) if checked else ""
        row.update(question=checked.get("question") or "Is this done now?", detail=first_sentence(said, 400),
                   tag={"proven": "found done", "not-done": "not done yet"}.get(str(checked.get("verdict")),
                                                                               "probably done"),
                   found=[f"{', '.join(slices) or 'Its slice'} has merged.", *(checked.get("found") or row["found"])],
                   unproven=checked.get("unproven") or (
                       [] if checked else ["Nothing on trunk can show it is done, so only you can say."]))
        if checked.get("verdict") == "not-done":
            row["buttons"] = (no_button("Tell its stream", "Say what you want done about it, then press Send")
                              + button("It is done", ticks(group), primary=False) + again)
            return "hands", row
        row["buttons"] = button("Yes, clear it", ticks(group)) + no_button("No, not yet", NOT_YET) + again
        return "tidy", row
    if group.get("acts") == "fleet":
        return "mender", row
    if group.get("source") == "told":
        if any(need.get("who") == "spent" for need in unmet):
            # Only where the mender would take it and has spent its attempts: anywhere else `mend-again` is a
            # line nothing reads, and the button did nothing on five of manda's seven cards (#172).
            row.update(who="Mender", question="I tried this and could not land it. Shall I fix it?", detail=title,
                       tag="the mender tried")
            row["buttons"] = (button("Fix it", [("/mend-again", {"fairway": park["fairway"], "parked": park["t"]})
                                                for park in parks])
                              + button("It is done already", ticks(group), primary=False))
            return "harness", row
        row.update(tag="needs your hands", holds=True)
        row["buttons"] = button("I have done it", ticks(group), primary=False) + opener("Show what it needs", False)
        return "hands", row
    if kind == "machine":
        row.update(tag="it stopped", holds=True, question=f"{aim or fairway} stopped. Run it again?", detail=title)
        row["buttons"] = go_html(action.get("go"), parks) + opener("Show what it said", False)
        return "hands", row
    if kind in ("ceiling", "decisions"):
        row.update(tag="to read")
        row["buttons"] = opener("Read them")
        return "tidy", row
    asked = " ".join(bit for bit in (str(group.get("plain") or group.get("what") or ""),
                                     *(str(need.get("what") or "") for need in unmet)) if bit)
    row.update(tag="your answer", holds=True)
    verdict = verdict_html(action, fairway, aim, str(newest.get("key") or "")) if "verdict" in action else ""
    row["buttons"] = (verdict or go_html(action.get("go"), parks)) + talk_button(
        title, asked, fairway, aim, str(newest.get("key") or ""), primary=not (verdict or action.get("go")))
    return "judgement", row


def inbox_row(row: dict, controls: bool, streams: dict | None) -> tuple[str, dict[str, Any]] | None:
    """A question, a note, the unread decisions or an unreadable log, as an ask."""
    kind = row.get("kind")
    more = inbox_rows([row], controls, streams)
    text = str(row.get("asked") or row.get("what") or "")
    fairway = str(row.get("fairway") or "")
    # A question's title is the question: what is taken meanwhile is said under it, not run on after it.
    said = first_sentence(text[:text.index("?") + 1] if kind == "question" and "?" in text else text, 110)
    meta = " · ".join(bit for bit in (str(row.get("slice") or fairway),
                                      f"since {when(str(row.get('t') or ''))}" if row.get("t") else "") if bit)
    found: dict[str, Any] = {
        "title": said, "question": said, "detail": "", "meta": meta, "more": more, "buttons": "", "own": "",
        "who": who_of(fairway, str(row.get("slice") or "")), "to": {}, "found": [], "unproven": [], "tag": "",
        "holds": False}
    if kind == "question" and row.get("slice") != "chart":
        # Its plain line first, where the session wrote one; the question as asked stays under its own lines.
        found["title"] = found["question"] = first_sentence(str(row["plain"]), 160) if row.get("plain") else said
        found["own"] = "" if row.get("plain") else OWN_WORDS
    if kind == "question":
        aim = str(row.get("aim") or row.get("slice") or "")
        found.update(tag="your answer", holds=row.get("slice") != "chart",
                     to={"fairway": fairway, "slice": aim, "of": str(row.get("key") or ""),
                         "question": str(row.get("id") or "")})
        if row.get("slice") == "chart":
            found["detail"] = "Nothing waits on this: the chart went ahead on the recommendation it names."
            found["buttons"] = (button("Keep the recommendation", [("/keep", {"fairway": fairway,
                                                                             "id": str(row.get("id") or "")})])
                                + talk_button(found["title"], text, fairway, "chart",
                                              str(row.get("key") or ""), str(row.get("id") or ""), primary=False))
            return "judgement", found
        found["buttons"] = talk_button(found["title"], text, fairway, aim, str(row.get("key") or ""),
                                       str(row.get("id") or ""))
        return "judgement", found
    if kind == "unreadable":
        found.update(who="Merge agent", tag="a log cannot be read", holds=True,
                     question=f"One line of the {fairway} log cannot be read, so that stream stops at every start.",
                     unproven=["Nothing here can repair the line yet; what it says is under its own lines."])
        found["buttons"] = opener("Show the line")
        return "judgement", found
    if kind == "decisions":
        stamps = [str(one.get("t") if isinstance(one, dict) else one) for one in row.get("decisions") or []]
        found["title"] = found["question"] = f"{len(stamps)} decision(s) in {fairway} were taken for you. Read them?"
        found["detail"] = ("The stream is over its limit of unread decisions and parks until they are read."
                           if row.get("blocking") == "yes" else "Nothing is held up by them yet.")
        found.update(tag="to read", holds=row.get("blocking") == "yes")
        found["buttons"] = button("Mark all read", [("/read", {"fairway": fairway, "decisions": stamps})])
        if row.get("blocking") == "yes":
            found["buttons"] += button(f"Raise the limit to {len(stamps)}",
                                       [("/set", {"pairs": [f"decision_ceiling={len(stamps)}"]})], primary=False)
        return "tidy", found
    if kind == "told":
        found.update(tag="a note", to={"fairway": fairway, "slice": str(row.get("slice") or "")})
        found["buttons"] = button("Done", [("/dismiss", {"fairway": fairway, "told": row["t"]})])
        return "tidy", found
    return None


def row_html(row: dict[str, Any], controls: bool) -> str:
    return ask(row, controls)


def placed_rows(fleet: dict[str, Any], controls: bool = True) -> dict[str, list[dict[str, Any]]]:
    """Every row, by the section it goes in, and `mender` for what the fleet does itself."""
    placed: dict[str, list[dict[str, Any]]] = {key: [] for key, *_ in SECTIONS}
    placed["mender"] = []
    # A hand-back is answered as a park is, from the box its own row carried: kept under its group's Details.
    handed = {(one["fairway"], one["t"]): one for one in fleet.get("inbox") or []
              if one.get("kind") == "told" and one.get("needs")}
    for group in fleet.get("groups") or []:
        if group.get("paused") == "yes":
            continue
        mine = [handed[at] for park in group.get("parks") or [] if (at := (park["fairway"], park["t"])) in handed]
        where, row = group_row(group, controls, inbox_rows(mine, controls, fleet.get("streams")) if mine else "",
                               fleet.get("checks"))
        placed[where].append(row)
    for one in fleet.get("inbox") or []:
        if one.get("kind") == "parked" or (one.get("kind") == "told" and one.get("needs")):
            continue  # drawn from its group above
        found = inbox_row(one, controls, fleet.get("streams"))
        if found:
            placed[found[0]].append(found[1])
    return placed


def mender_card(fleet: dict[str, Any], controls: bool = True) -> str:
    """What the fleet does itself — the mender lands it, or it lands with its slice's merge — as a card of its
    own beside *Waiting on you* rather than in it, since nothing in it waits on a person; `""` where empty."""
    rows = placed_rows(fleet, controls)["mender"]
    if not rows:
        return ""
    return (f'<div class="card" id="mender-will"><h2>The mender will do these · {len(rows)}</h2><p class="empty">'
            f"Edits a slice may not make itself. The trunk mender makes each on a branch of its own and lands it "
            f"through the full gate, or it lands with its slice's merge. Nothing here waits on you.</p>"
            + "".join(row_html(row, controls) for row in rows) + "</div>")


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


def inbox(fleet: dict[str, Any], controls: bool = True) -> str:
    """The whole list as sections of rows, with the three counts over it; `""` where nothing waits."""
    placed = placed_rows(fleet, controls)
    placed.pop("mender")
    done = cleared_html(fleet, controls)
    if not any(placed.values()):
        return '<p class="empty">Nothing is waiting on you.</p>' + done
    you = sum(len(placed[key]) for key, *_, mine in SECTIONS if mine)
    counts = (f'<div class="w-head"><span class="w-count you"><b>{you}</b> need you</span>'
              f'<span class="w-count"><b>{len(placed["harness"])}</b> the mender tried</span>'
              f'<span class="w-count"><b>{len(placed["tidy"])}</b> to tidy</span></div>')
    said = counts
    for key, title, hint, bulk, _ in SECTIONS:
        rows = placed[key]
        if not rows:
            continue
        press = (f'<button type="button" class="install" data-w-bulk="w-{key}" data-w-post="[]">{esc(bulk)} '
                 f"{len(rows)}</button>" if bulk and controls and len(rows) > 1 else "")
        body = "".join(row_html(row, controls) for row in rows)
        said += (f'<section class="w-section" id="w-{key}"><header><h3>{esc(title)} · {len(rows)}</h3>'
                 f"<p>{esc(hint)}</p>{press}</header>{body}</section>")
    return said + done
