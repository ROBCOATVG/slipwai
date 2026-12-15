"""What the session reading a person's feedback is doing, as it does it, on the Feedback card.

The card said one sentence while triage ran — *Reading what you said* — and nothing else for the minute or
several it takes. A person who had just sent something watched a line that did not move and could not tell
a session at work from one that had never started. The session's turns were already kept for the board
(`stage_session.py`, served at `/stage.json`); this draws them where the person is looking, with the same
rows the console and the first page draw (`turn_cards.py`): each file opened, each search, what it says.

**Outside the list.** The card's list is swapped whole when what it shows changes, and a log inside it
would be emptied at every swap. This block sits beside the box, which is kept for the same reason.

When the session ends the log folds to one line with how long it took, and a button opens it again: the
reasons behind a proposal are worth reading before confirming it, and not worth the room afterwards.

**The reader can be answered.** Under the folded log is a box: what a person types is said to the same
session (`/feedback/say`, `agent_routes`), which changes the records it wrote — an order, a route, a split —
and its turns are drawn here as they were the first time. Nothing it changes moves until a person confirms.
"""
from __future__ import annotations

#: The stage whose turns this draws, as `stage_session` names it.
COMMAND = "triage"

STYLE = """
#feedback-reading{border:1px solid var(--rule);border-radius:8px;margin:10px 0;overflow:hidden}
#feedback-reading.live{border-color:var(--teal)}
#feedback-reading .bar{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;justify-content:space-between;
  padding:8px 12px;font-size:.88rem;color:var(--ink-2)}
#feedback-reading.live .bar{background:var(--teal-soft);color:var(--teal)}
#feedback-reading .bar b{font-weight:500}
#feedback-reading .bar b::before{content:"";display:none;width:8px;height:8px;border-radius:50%;
  background:var(--teal);margin-right:8px;animation:feedback-reading 1.4s ease-in-out infinite}
#feedback-reading.live .bar b::before{display:inline-block}
@keyframes feedback-reading{50%{opacity:.25}}
@media (prefers-reduced-motion:reduce){#feedback-reading .bar b::before{animation:none}}
#feedback-reading .t{font-family:var(--mono);font-size:.78rem;font-variant-numeric:tabular-nums}
#feedback-reading .turns{display:grid;gap:6px;padding:10px 12px;max-height:17rem;overflow:auto;
  border-top:1px solid var(--rule)}
#feedback-reading .turns[hidden]{display:none}
#feedback-reading .say{display:flex;gap:8px;padding:8px 12px;border-top:1px solid var(--rule)}
#feedback-reading .say[hidden]{display:none}
#feedback-reading .say input{flex:1;min-width:0;font:inherit;font-size:.88rem;padding:6px 10px;border-radius:8px;
  border:1px solid var(--rule);background:var(--paper);color:var(--ink)}
#feedback-reading .turn.agent{justify-self:start;max-width:92%;padding:8px 12px;border-radius:10px;
  border:1px solid var(--rule);background:var(--paper);font-size:.88rem;white-space:pre-wrap}
"""

SCRIPT = """
// The Feedback card's reading log: the triage session's turns from /stage.json, drawn as they are said.
(function(){
  const block = document.getElementById('feedback-reading');
  if (!block || typeof drawTurn !== 'function') return;
  const log = block.querySelector('.turns'), said = block.querySelector('b'), clock = block.querySelector('.t');
  const more = block.querySelector('button');
  const reply = (id, body) => fetch('/stage/answer', {method: 'POST',
    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, ...body})});
  const form = block.querySelector('form.say');
  // Said to the reader: the triage session carried on (`/feedback/say`), its turns drawn here as they come.
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const box = form.querySelector('input'), words = box.value.trim();
    if (!words) { box.focus(); return; }
    const answer = await fetch('/feedback/say', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                                 body: JSON.stringify({message: words})});
    if (answer.ok) { box.value = ''; fold(true); } else alert(await answer.text());
  });
  let seen = 0, began = 0, live = false, ticking = 0;
  const took = () => {
    const seconds = Math.round((Date.now() - began) / 1000);
    return seconds < 60 ? seconds + 's' : Math.floor(seconds / 60) + 'm ' + String(seconds % 60).padStart(2, '0') + 's';
  };
  const fold = open => { log.hidden = !open; more.textContent = open ? 'Hide what it did' : 'Show what it did'; };
  more.addEventListener('click', () => fold(log.hidden));
  const read = async () => {
    let found;
    try { found = await (await fetch('/stage.json?since=' + seen)).json(); }
    catch (fault) { setTimeout(read, 3000); return; }
    if (found.command !== '%COMMAND%') { setTimeout(read, 3000); return; }
    if (found.at < seen) { log.replaceChildren(); seen = 0; live = false; read(); return; }  // a new session
    const stuck = log.scrollHeight - log.scrollTop - log.clientHeight < 40;
    found.turns.forEach(turn => drawTurn(log, turn, reply));
    seen = found.at;
    if (!found.done) {
      if (!live) {
        live = true; began = Date.now(); block.hidden = false; block.classList.add('live');
        said.textContent = 'Reading what you said'; more.hidden = true; fold(true);
        ticking = setInterval(() => { clock.textContent = took(); }, 1000);
      }
      if (stuck) log.scrollTop = log.scrollHeight;
    } else if (live || (block.hidden && log.childNodes.length)) {
      clearInterval(ticking);
      said.textContent = live ? 'Read in ' + took() + '. Each proposal is below, waiting for you to confirm.'
                              : 'Your last feedback was read. Each proposal is below.';
      live = false; clock.textContent = ''; block.hidden = false; block.classList.remove('live');
      more.hidden = false; form.hidden = false; fold(false);
    }
    setTimeout(read, found.done ? 3000 : 900);
  };
  read();
})();
""".replace("%COMMAND%", COMMAND)


def block() -> str:
    """The holder the script fills: hidden until a triage session has said something."""
    return ('<div id="feedback-reading" hidden><div class="bar"><b></b><span class="t"></span>'
            '<button type="button" class="install" hidden>Show what it did</button></div>'
            '<div class="turns"></div><form class="say" hidden><input id="feedback-say" autocomplete="off" '
            'placeholder="Tell the reader what to change: an order, a route, a split" '
            'aria-label="Message the feedback reader"><button type="submit" class="install">Send</button>'
            "</form></div>")
