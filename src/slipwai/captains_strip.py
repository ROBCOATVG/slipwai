"""The agents on the board: a button a stream, the fleet's other agents, Tell every captain, and the project.

Under *Waiting on you* and above the tabs, one button a stream says what its slices are doing — *2 at work ·
1 queued · 1 waiting on you* — and carries a marker when its captain has said something a person has not
seen; it opens that captain in the agent view
(`agent_view`), where its window is the conversation. Beside them, **Tell every captain**: one message placed in each
captain's inbox, with a line a captain underneath saying where its copy stands and, once the captain has
routed it, which slices it went to. And **Ask about this project**, which opens the console that is already
on the page: it reads the run and answers, and never acts — what a person wants done goes to a captain or a
slice. A band of the one poll, so the states and the lines under the message move with the rest.

**Every agent is in the row**, so a person can see who there is to talk to and what each is doing: after the
captains, the merge agent (the process that lands work on trunk), the mender, the feedback reader, the
planner and Try it. One with no
conversation yet says so when opened rather than being left out. On a wide screen the row is a column
in the left margin, beside the board rather than above it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import talk
from .agent_view import opener
from .captain_decisions import status
from .captain_files import routed, said_to_you
from .feedback import items
from .fleet_halt import DIED
from .fleet_halt import found as halted
from .logs import run_dir
from .page_shell import esc
from .people import PERSON, named
from .talk_card import SCRIPT as CARD_SCRIPT
from .talk_card import STYLE as CARD_STYLE
from .talk_fold import heard as thread_heard
from .talk_fold import seen, unseen
from .talk_placed import running
from .talk_placed import said as placed_said
from .talk_said import every_stream, home, told_all
from .talk_waits import captain_window
from .voyage import fleet_running

STYLE = CARD_STYLE + """
#captains{display:grid;gap:8px;margin-top:18px}
#captains .say{font-size:.82rem;color:var(--ink-2);margin:0}
#captains .row{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch}
#captains .cap{font:inherit;text-align:left;cursor:pointer;
  flex:1 1 200px;min-height:56px;display:flex;flex-direction:column;justify-content:center;gap:2px;
  padding:8px 12px;border-radius:8px;border:1px solid var(--rule);background:var(--paper);color:inherit;
  text-decoration:none}
#captains .cap:hover{border-color:var(--teal)}
#captains .cap.new{border-color:var(--teal);box-shadow:inset 3px 0 0 var(--teal)}
#captains a.cap,#captains button.cap{color:inherit}
#captains .cap b{font-weight:600;font-size:.88rem}#captains .cap b i{font-style:normal;font-weight:400;
  font-size:.78rem;color:var(--teal)}
#captains .cap span{font-size:.8rem;color:var(--ink-2)}
#captains .cap span.alone{color:var(--brass);overflow-wrap:anywhere}
#captains .row>details,#captains .row>button{flex:0 0 auto}
#captains summary,#captains button.ask-console{list-style:none;min-height:56px;display:flex;align-items:center;
  padding:0 16px;border-radius:8px;border:1px solid var(--teal);color:var(--teal);cursor:pointer;font:inherit;
  font-size:.86rem;background:transparent}
#captains summary::-webkit-details-marker{display:none}
#captains button.ask-console{border-color:var(--rule);color:var(--ink)}
#captains details[open]{flex:1 1 100%}
#captains details[open] summary{display:none}
#captains .all{display:grid;gap:8px;padding:12px 14px;border:1px solid var(--teal);border-radius:8px;
  background:var(--paper)}
#captains .all label{font-size:.82rem;color:var(--ink-2)}
#captains .all .ask{margin-top:0;flex-wrap:wrap}
#captains .all .ask input{min-width:0;flex:1 1 240px;min-height:44px}
#captains .told{display:grid;gap:3px;padding:8px 10px;border:1px solid var(--rule);border-radius:6px;font-size:.84rem;
  overflow-wrap:anywhere}
#captains .told span{font-size:.8rem;color:var(--ink-2)}#captains .told span.good{color:var(--good)}
#captains .told span.bad{color:var(--critical)}#captains .told span.wait{color:var(--brass)}
#captains .fault{color:var(--critical);font-size:.82rem;margin:0}
@media (min-width:1760px){#captains{position:fixed;left:max(12px,calc(50vw - 600px - 16.5rem));top:110px;
  width:15rem;max-height:calc(100vh - 130px);overflow:auto;margin:0}
  #captains .row{flex-direction:column}#captains .cap{flex:0 0 auto}#captains details[open]{flex:0 0 auto}}
"""

SCRIPT = CARD_SCRIPT + """
// Tell every captain, and the console opened from the strip: no reload, so the board does not jump.
document.addEventListener('click', async event => {
  if (event.target.closest('[data-open-console]')) {
    const launch = document.querySelector('#console .launch'), panel = document.querySelector('#console .panel');
    if (launch && panel && panel.hidden) launch.click();
    return;
  }
  const go = event.target.closest('[data-tell-all]');
  if (!go) return;
  const box = document.getElementById('tell-all'), fault = document.querySelector('#captains .fault');
  if (!box.value.trim()) { box.focus(); return; }
  go.disabled = true;
  const answer = await fetch('/talk/all', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                           body: JSON.stringify({message: box.value.trim()})});
  go.disabled = false;
  fault.textContent = answer.ok ? '' : await answer.text();
  if (answer.ok) { box.value = ''; box.blur(); }
});
"""


def state(rows: list[dict[str, str]], fairway: str, held: set[str]) -> str:
    """A stream's slices in a line: how many are at work, queued, and waiting on a person."""
    mine = [row for row in rows if row.get("fairway") == fairway]
    waiting = len([row for row in mine if row["slice"] in held])
    working = len([row for row in mine if row["state"] == "working" and row["slice"] not in held])
    queued = len([row for row in mine if row["state"] in ("queued", "waiting") and row["slice"] not in held])
    parts = [f"{working} at work"] + ([f"{queued} queued"] if queued else []) \
        + ([f"{waiting} waiting on you"] if waiting else [])
    return " · ".join(parts)


def alone(root: Path, fairway: str) -> str:
    """Under a stream's button, where its captain program said its agent is off or failed: that the stream is
    running on the program alone, and why."""
    said = status(root, fairway)
    if not said or said.get("agent") is not False:
        return ""
    why = str(said.get("why") or "")
    return f'<span class="alone">Running on the program alone{f": {esc(why)}" if why else ""}</span>'


def heard(root: Path, fairway: str) -> int:
    """How many lines of a captain's conversation speak to a person: its thread's and its own words."""
    return thread_heard(talk.thread(home(root, fairway))) + len(said_to_you(root, fairway))


def told_lines(root: Path, record: dict[str, Any], live: bool) -> str:
    """Under a "Tell every captain": where each captain's copy honestly stands, and the slices it went to."""
    lines = ""
    for fairway, ident in sorted(record["ids"].items()):
        try:
            said, tone = placed_said(root, fairway, "", str(ident), live)
        except ValueError:
            continue
        went = routed(root, fairway, str(ident))
        if went:
            said, tone = f"{said} · went to {', '.join(went)}", "good"
        lines += f'<span class="{esc(tone)}">Captain · {esc(fairway)} · {esc(said)}</span>'
    teller = named(record.get(PERSON), "You")  # the reader, or whoever else told them: `people.py`
    return (f'<div class="told"><b>{esc(teller)} told every captain:</b> {esc(record.get("text", ""))}{lines}</div>')


#: Try it's state as the row says it, by the word its script writes.
TRYING = {"ready": "running the newest merge", "starting": "starting", "failed": "could not start",
          "stopped": "not running"}


def trying(root: Path) -> str:
    """The word Try it's script last wrote for its state; `stopped` where it has written none."""
    try:
        return str(json.loads((run_dir(root) / "try-it/state.json").read_text(encoding="utf-8")).get("state"))
    except (OSError, ValueError, AttributeError):
        return "stopped"


#: Said in the agent view for the planner, which works from what a person confirmed and takes no words.
PLANS = ("The planner turns each piece of feedback you confirm into slices, one at a time, and lands them on "
         "trunk by itself. To change the order or what a piece becomes, tell the feedback reader before you "
         "confirm. To change a slice it has planned, tell that slice's captain.")


def planning(root: Path) -> str:
    """What the carrier of more work last wrote of itself, in a few words (`more_work.py`'s state file)."""
    try:
        held = json.loads((run_dir(root) / "more-work.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        held = {}
    said = [one for one in held.values() if isinstance(one, dict)] if isinstance(held, dict) else []
    if any(one.get("at") == "landing" for one in said):
        return "its slices are landing on trunk"
    if stuck := sum(1 for one in said if one.get("why")):
        return f"{stuck} piece(s) of feedback it could not chart"
    return "nothing to plan" if not said else "everything confirmed is planned"


#: Said in the agent view for an agent nobody can type to yet.
NO_TALK = ("Nothing can be typed to this agent yet. What it needs from you is asked under Waiting on you, and "
           "answered with the buttons there.")


def others(root: Path, trunk: dict[str, Any]) -> str:
    """The agents that are not captains: the merge agent, the mender and Try it, each with what it is doing."""
    halt = halted(root).get("state")
    merge = ("stopped; nothing is landing" if halt == DIED else "landing work as it finishes"
             if fleet_running(root) else "not running")
    red = trunk.get("state") == "red"
    asked = sum(1 for one in items(root) if one.state == "proposed")
    mend = "trunk is red" if red else "trunk is green, nothing to mend"
    return (f'<button type="button" class="cap" {opener("Merge agent", none=NO_TALK)}><b>Merge agent</b>'
            f"<span>{esc(merge)}</span></button>"
            f'<button type="button" class="cap{" new" if red else ""}" {opener("Mender", none=NO_TALK)}><b>Mender</b>'
            f"<span>{esc(mend)}</span></button>"
            f'<a class="cap{" new" if asked else ""}" href="#feedback"><b>Feedback reader</b><span>'
            f'{f"{asked} proposal(s) for you" if asked else "nothing waiting to be confirmed"}</span></a>'
            f'<button type="button" class="cap" {opener("Planner", none=PLANS)}><b>Planner</b>'
            f"<span>{esc(planning(root))}</span></button>"
            f'<a class="cap" href="#try"><b>Try it</b><span>{esc(TRYING.get(trying(root), "not running"))}</span></a>')


def strip_html(root: Path, rows: list[dict[str, str]], held: set[str], trunk: dict[str, Any] | None = None) -> str:
    """The captains, one button a stream, with Tell every captain and Ask about this project beside them.
    Nothing where the project has no stream yet: there is no captain to open."""
    streams = every_stream(root)
    if not streams:
        return ""
    kept = seen(root)
    buttons = ""
    for fairway in streams:
        try:
            fresh = unseen(root, fairway, "", heard(root, fairway), kept)
        except ValueError:
            continue
        mark = " <i>· new</i>" if fresh else ""
        said = status(root, fairway)
        hears = ("It reads what you say at its next step, and does not reply: this stream has no captain agent."
                 if said and said.get("agent") is False else "It hears at its next wake-up.")
        buttons += (f'<button type="button" class="cap{" new" if fresh else ""}" '
                    f'{opener(f"Captain · {fairway}", captain_window(fairway), hears)}>'
                    f"<b>Captain · {esc(fairway)}{mark}</b>"
                    f"<span>{esc(state(rows, fairway, held))}</span>{alone(root, fairway)}</button>")
    buttons += others(root, trunk or {})
    records = told_all(root)
    live = running(root)
    told = "".join(told_lines(root, one, live) for one in records)
    tell = (f'<details id="tell-every"{" open" if records else ""}><summary>Tell every captain</summary>'
            f'<div class="all"><label for="tell-all">One message to every captain. Each works out which of its own '
            f"slices it is for, and its line below says where it went.</label><div class=\"ask\">"
            f'<input id="tell-all" autocomplete="off"><button type="button" class="go" data-tell-all>Tell every '
            f'captain</button></div><p class="fault" role="alert"></p>{told}</div></details>')
    return (f'<div id="captains"><p class="say">Agents. Open one to see what it is doing and to talk to it.'
            f'</p><div class="row">{buttons}{tell}<button type="button" class="ask-console" '
            f'data-open-console>Ask about this project</button></div></div>')
