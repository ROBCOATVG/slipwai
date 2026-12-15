"""The console's dock: a transcript, a box to type in, and three questions to start from, on every tab.

Markup, style and script for `console.py`, which holds the conversation. The dock is written closed and empty and the
script fills it from `/console.json`, so a reload that happens to land mid-answer shows the whole exchange so
far rather than a blank panel over a session that is still running. It sits bottom-right on the page rather
than in a tab, because a question about what a fleet is doing is asked from wherever the person was looking.

It does not use the board's `send`, which reloads the page after every control: a conversation that
reloaded on every question would lose the scroll and the half-typed next one. It talks to its own three
routes and draws its own turns, with `textContent` throughout — what the agent said is data, and was read
out of a project's files on the way.

**A talk about one waiting thing.** *Talk about this* on a row of the inbox (`waiting_inbox.talk_button`) opens
the dock on that row in a conversation of its own: it ends the one before, says which question the talk is
about, puts the question to the session, and shows a
box for the answer under the conversation. The session still cannot act, so the answer is the person's: typed,
or drafted from the talk at a press and then theirs to change, and sent by the board's own `/tell` to the slice
that asked. What the talk is about is kept in the browser, so the reload a build causes does not lose it.
"""
from __future__ import annotations

from .page_shell import esc
from .turn_cards import SCRIPT as DRAW
from .turn_cards import STYLE as CARDS

STARTERS = ("What is waiting on me?", "Why is anything stalled or paused?", "What happened in the last hour?")

STYLE = """
#console{position:fixed;right:16px;bottom:16px;z-index:20;display:grid;justify-items:end;gap:10px;
  max-width:calc(100vw - 32px)}
#console .launch{font:inherit;font-size:.88rem;padding:8px 16px;border-radius:8px;cursor:pointer;
  border:1px solid var(--teal);background:var(--teal);color:#fff;box-shadow:0 2px 8px rgb(0 0 0 / 18%)}
#console .panel{width:min(30rem,calc(100vw - 32px));margin:0;box-shadow:0 8px 24px rgb(0 0 0 / 18%)}
#console .panel[hidden]{display:none}
#console .log{max-height:min(22rem,45vh);min-height:5rem;overflow:auto;display:grid;gap:8px;align-content:start;
  padding:2px 2px 10px}
#console .log:empty{min-height:0;padding:0}
#console .turn{max-width:min(46rem,92%);padding:8px 12px;border-radius:10px;border:1px solid var(--rule);
  white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45;font-size:.9rem}
#console .turn.person{justify-self:end;background:var(--teal);border-color:var(--teal);color:#fff}
#console .turn.harbourmaster{justify-self:start;background:var(--paper)}
#console .turn.read{justify-self:start;border:0;padding:0 4px;color:var(--ink-3);font-size:.78rem;
  font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
#console .turn.error{justify-self:start;border-color:var(--brass);color:var(--brass)}
#console .empty{color:var(--ink-3);font-size:.88rem;margin:0}
#console .starters{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}
#console .starters button{font:inherit;font-size:.8rem;padding:4px 10px;border-radius:8px;cursor:pointer;
  border:1px solid var(--rule);background:transparent;color:var(--ink-2)}
#console .starters button:hover{border-color:var(--teal);color:var(--ink)}
#console .head{display:flex;align-items:baseline;gap:10px;justify-content:space-between}
#console .head h2{margin:0;white-space:nowrap}
#console .head .on{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
  font-size:.8rem;color:var(--ink-3)}
#console .head button{font:inherit;font-size:.8rem;background:none;border:0;color:var(--ink-3);cursor:pointer;
  white-space:nowrap}
#console .to{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}
#console .to button{font:inherit;font-size:.78rem;padding:3px 10px;border-radius:999px;cursor:pointer;
  border:1px solid var(--rule);background:var(--paper);color:var(--ink-2)}
#console .to button.on{background:var(--teal-soft);color:var(--teal);border-color:var(--teal)}
#console.as-agent .starters{display:none}
#console .turn.did{justify-self:start;border:1px dashed var(--teal);color:var(--teal);font-size:.84rem;
  background:transparent}
#console .note{color:var(--ink-3);font-size:.78rem;margin:2px 0 10px}
#console .panel{max-height:calc(100vh - 80px);overflow:auto}
#console .about{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;margin:0 0 10px;padding:8px 10px;
  border-radius:8px;background:var(--brass-soft);font-size:.84rem}
#console .about[hidden],#console .answer[hidden]{display:none}
#console .about span{color:var(--ink-3);font-size:.78rem}
#console .about b{grid-column:1/-1;font-weight:500;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical}
#console .about small{grid-column:1/-1;color:var(--ink-3);font-size:.78rem}
#console .about button{font:inherit;font-size:.8rem;background:none;border:0;color:var(--ink-3);cursor:pointer;
  white-space:nowrap;padding:0}
#console.talking .starters{display:none}
#console.talking .log{max-height:min(16rem,32vh)}
#console .answer{display:grid;gap:6px;margin-top:10px;padding-top:10px;border-top:1px solid var(--rule)}
#console .answer label{font-size:.8rem;color:var(--ink-3)}
#console .answer textarea{font:inherit;font-size:.9rem;padding:8px 10px;border:1px solid var(--rule);
  border-radius:8px;background:var(--paper);color:var(--ink);resize:vertical;min-height:3.2rem}
#console .answer .row{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}
"""

SCRIPT = DRAW + """
{
  const card = document.getElementById('console');
  if (card) {
    const log = card.querySelector('.log'), input = card.querySelector('input'), go = card.querySelector('button.go');
    const empty = card.querySelector('.empty');
    const panel = card.querySelector('.panel'), launch = card.querySelector('.launch');
    const KEY = 'slipwai-console-open';
    let at = 0, busy = false, timer = null, to = '';  // `to`: the fleet's agent this panel is talking to
    const show = open => {
      panel.hidden = !open; launch.setAttribute('aria-expanded', String(open));
      try { localStorage.setItem(KEY, open ? '1' : ''); } catch (fault) { /* a private window: not remembered */ }
      if (open) { log.scrollTop = log.scrollHeight; input.focus(); }
      clear();
    };
    // The page ends above the open box, so the strip and the work are never under it.
    const clear = () => { document.body.style.paddingBottom = panel.hidden ? '' : (panel.offsetHeight + 48) + 'px'; };
    launch.addEventListener('click', () => show(panel.hidden));
    document.addEventListener('keydown', event => { if (event.key === 'Escape' && !panel.hidden) show(false); });
    let was = false;
    try { was = !!localStorage.getItem(KEY); } catch (fault) { /* nothing remembered */ }
    show(was);
    const post = (where, body) => fetch(where, {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(where.startsWith('/console') ? {...body, to} : body)});
    const draw = turn => drawTurn(log, turn, (id, body) => post('/console/answer', {id, ...body}));
    const stop = card.querySelector('button.stop'), on = card.querySelector('.head .on');
    const paint = said => { input.disabled = busy; go.disabled = busy;
      go.textContent = busy ? (said && said.thinking ? 'Thinking…' : 'Answering…') : 'Ask'; stop.hidden = !busy;
      if (said && said.agent) on.textContent = 'on ' + said.agent + (said.model ? ' · ' + said.model : ''); };
    // A talk about one waiting thing: what it is about, kept in the browser, and the answer sent from here.
    const TOPIC = 'slipwai-console-topic';
    const about = card.querySelector('.about'), answerBox = card.querySelector('.answer');
    const mine = answerBox.querySelector('textarea'), draft = answerBox.querySelector('[data-draft]');
    const sendIt = answerBox.querySelector('[data-send]');
    let topic = null, drafting = false, last = '';
    const ASK = input.placeholder;
    const topicIs = found => {
      topic = found;
      try { found ? localStorage.setItem(TOPIC, JSON.stringify(found)) : localStorage.removeItem(TOPIC); }
      catch (fault) { /* a private window: the talk lasts as long as the page */ }
      about.hidden = !found; card.classList.toggle('talking', !!found);
      answerBox.hidden = !found || !found.fairway;  // nothing to send where the talk is about no stream's ask
      input.placeholder = found ? 'Ask a follow-up…' : ASK;
      about.querySelector('b').textContent = found ? found.title : '';
      about.querySelector('small').textContent = found ? [found.fairway, found.slice].filter(Boolean).join(' · ') : '';
      clear();
    };
    try { topicIs(JSON.parse(localStorage.getItem(TOPIC) || 'null')); } catch (fault) { topicIs(null); }
    const poll = async () => {
      let said;
      const asked = to;
      try { said = await (await fetch('/console.json?since=' + at + '&to=' + to)).json(); }
      catch (fault) { return; }   // the board went away: stop asking
      if (asked !== to) return;  // the person chose another agent while this was on its way
      const stuck = log.scrollTop + log.clientHeight >= log.scrollHeight - 24;
      said.turns.forEach(draw);
      said.turns.filter(turn => turn.role === 'harbourmaster' && (turn.kind || 'text') === 'text')
        .forEach(turn => { last = turn.text; });
      at = said.at; busy = said.busy;
      if (drafting && !busy) { drafting = false; if (last) { mine.value = last; mine.focus(); } }
      drawWaiting(log, busy, said.thinking);
      if (said.turns.length || busy) { empty.hidden = true; if (stuck) log.scrollTop = log.scrollHeight; }
      paint(said);
      draft.disabled = busy; draft.textContent = drafting ? 'Drafting…' : 'Draft it for me';
      clear();
      clearTimeout(timer);
      timer = setTimeout(poll, busy ? 700 : 4000);  // and while idle, for a turn another window started
    };
    const ask = async text => {
      if (!text.trim() || busy) return;
      const answer = await post('/console/ask', {message: text});
      if (answer.status === 409) { busy = true; paint(); poll(); return; }  // another window's turn
      if (!answer.ok) { draw({role: 'harbourmaster', kind: 'error', text: await answer.text()}); return; }
      input.value = ''; busy = true; drawWaiting(log, true, false); paint(); poll();
      return true;
    };
    const afresh = async () => {
      await post('/console/reset', {});
      log.querySelectorAll('.turn').forEach(one => one.remove());
      empty.hidden = false; at = 0; busy = false; last = ''; mine.value = ''; paint();
    };
    // The *to* line: the project, or one of the fleet's own agents, each a conversation of its own that reads
    // and answers and changes nothing (`console_agents`). Choosing one shows what was last said with it.
    const tos = card.querySelector('.to'), title = card.querySelector('.head h2'), note = card.querySelector('.note');
    const NOTE = note.textContent, TITLE = title.textContent;
    const toIs = next => {
      to = next || ''; at = 0; busy = false; last = '';
      log.querySelectorAll('.turn').forEach(one => one.remove());
      empty.hidden = false;
      tos.querySelectorAll('button').forEach(one => one.classList.toggle('on', one.dataset.to === to));
      const named = to && tos.querySelector('[data-to="' + to + '"]').textContent;
      title.textContent = to ? 'Talk to the ' + named.toLowerCase() : TITLE;
      note.textContent = to ? 'It answers for itself, from the logs. Ask it for what it does — land refused work '
        + 'again, fix a red trunk — and the board checks that and does it, and says so here.' : NOTE;
      input.placeholder = to ? 'Ask the ' + named.toLowerCase() + '…' : ASK;
      card.classList.toggle('as-agent', !!to);
      paint(); poll();
    };
    tos.addEventListener('click', event => {
      const one = event.target.closest('[data-to]'); if (one) toIs(one.dataset.to); });
    window.consoleTo = next => { show(true); if ((next || '') !== to) toIs(next); };
    document.addEventListener('click', async event => {
      const press = event.target.closest('[data-w-talk]');
      if (!press) return;
      const found = JSON.parse(press.dataset.wTalk);
      if (to) toIs('');  // a talk about a waiting thing is with the project, which answers about all of it
      // Its own conversation: a talk about this row opened on the end of whatever was last asked read
      // as one more question in that, and the draft of its answer drew on both.
      await afresh();
      topicIs(found); show(true);
      const where = [found.fairway, found.slice, found.question].filter(Boolean).join(' · ');
      ask('Talk this through with me before I answer it (' + where + '): "' + (found.asked || found.title) +
          '" What is it asking me to decide, what does each answer lead to, and which would you pick?');
    });
    about.querySelector('button').addEventListener('click', () => topicIs(null));
    draft.addEventListener('click', async () => {
      if (busy) return;
      last = '';
      drafting = !!(await ask('Write the answer I have reached in this talk, as I would send it to the slice that ' +
        'asked: the answer itself in plain sentences, and nothing before or after it.'));
    });
    sendIt.addEventListener('click', async () => {
      if (!topic || !mine.value.trim()) { mine.focus(); return; }
      sendIt.disabled = true;
      // The board's own answer to a waiting thing, aimed as the row's box aimed it.
      const told = await post('/tell', {fairway: topic.fairway, message: mine.value.trim(), slice: topic.slice || '',
        of: topic.of || '', replaces: '', ...(topic.question ? {question: topic.question} : {})});
      if (!told.ok) { sendIt.disabled = false;
        draw({role: 'harbourmaster', kind: 'error', text: await told.text()}); return; }
      topicIs(null); location.reload();
    });
    card.querySelector('form').addEventListener('submit', event => { event.preventDefault(); ask(input.value); });
    stop.addEventListener('click', () => post('/console/cancel', {}));
    card.querySelectorAll('[data-ask]').forEach(one => one.addEventListener('click', () => ask(one.dataset.ask)));
    card.querySelector('[data-clear]').addEventListener('click', async () => { await afresh(); poll(); });
    poll();
  }
}
"""


def console_card() -> str:
    """The dock, closed: the script above fills it from the server's copy of the conversation."""
    starters = "".join(f'<button type="button" data-ask="{esc(one)}">{esc(one)}</button>' for one in STARTERS)
    return (f'<style>{STYLE}{CARDS}</style><div id="console">'
            f'<div class="card panel" hidden>'
            f'<div class="head"><h2>Ask about this project</h2><span class="on"></span>'
            f'<button type="button" data-clear>New conversation</button></div>'
            f'<div class="to" role="group" aria-label="Who this goes to"><button type="button" data-to="" '
            f'class="on">The project</button><button type="button" data-to="merge">Merge agent</button>'
            f'<button type="button" data-to="mender">Mender</button>'
            f'<button type="button" data-to="planner">Planner</button></div>'
            f'<p class="note">It reads this project\'s logs and answers from them. It cannot change anything — '
            f'what needs doing, you do from the board.</p>'
            f'<p class="about" hidden><span>Talking about</span><button type="button">End this talk</button>'
            f'<b></b><small></small></p>'
            f'<div class="log turns" role="log" aria-live="polite"></div>'
            f'<p class="empty">Nothing asked yet.</p>'
            f'<div class="starters">{starters}</div>'
            f'<form class="ask"><input placeholder="Why is ORD-02 waiting on me?" autocomplete="off" '
            f'aria-label="Ask about this project"><button class="go" type="submit">Ask</button>'
            f'<button class="stop" type="button" hidden>Stop</button></form>'
            f'<div class="answer" hidden><label for="console-answer">Your answer, when you have one. It goes to the '
            f'slice that asked.</label><textarea id="console-answer" rows="2"></textarea><div class="row">'
            f'<button type="button" class="quiet-button" data-draft>Draft it for me</button>'
            f'<button type="button" class="go" data-send>Send answer</button></div></div></div>'
            f'<button type="button" class="launch" aria-expanded="false">Ask about this project</button></div>')
