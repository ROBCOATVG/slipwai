"""The agent view: one panel on the board where a person reads what an agent asked and talks to it.

The board asked in cards that carried everything: the question, the evidence, the stream's own lines, a box.
With every agent one press away, a card needs the question and its buttons, and the rest belongs where the
conversation is. So anything on the board carrying `data-agent-open` opens this panel: who it is and how soon
it hears, what it asked in full (the ask's own `<template>`, moved here whole, buttons and box working as
they did on the card), and under that its conversation.

**The conversation is the window that already exists**, in a frame: a slice's (`/slice`), a captain's
(`/captain-window`). Each already carries the thread, the receipts, Send and Interrupt, Pause and Stop
(`talk_card`, `captain_window`); a second drawing of them here would be a second thing to keep right.
An agent with no conversation says so in a line: `none` on the opener is that line.

Remembered across the reload a press makes, so answering from the panel does not close it. On a wide screen
it sits beside the board, which makes room for it, and opens by itself on the first thing that holds work up;
on a narrow one it slides over the board when asked for. A stage the board is running opens it on that
stage's session, on any screen, until the person closes it.
"""
from __future__ import annotations

import json

from .page_shell import esc

STYLE = """
#agent-view{position:fixed;top:0;right:0;bottom:0;z-index:30;width:min(30rem,100vw);display:flex;
  flex-direction:column;background:var(--paper);border-left:1px solid var(--rule);
  box-shadow:-8px 0 24px rgb(0 0 0 / 14%)}
#agent-view[hidden]{display:none}
@media (min-width:1500px){body.agent-open{padding-right:30rem}#agent-view{box-shadow:none}}
#agent-view header{display:flex;gap:10px;align-items:center;padding:12px 14px;border-bottom:1px solid var(--rule)}
#agent-view header div{flex:1;min-width:0;display:grid;gap:1px}
#agent-view header b{font-weight:600}
#agent-view header small{color:var(--ink-3);font-size:.78rem}
#agent-view header a,#agent-view header button{font:inherit;font-size:.8rem;color:var(--ink-3);background:none;
  border:0;cursor:pointer;text-decoration:underline;padding:4px}
#agent-view .about{display:grid;gap:8px;padding:12px 14px;border-bottom:1px solid var(--rule);overflow:auto;
  max-height:50vh}
#agent-view .about:empty{display:none}
#agent-view .about #fitting{border:0;padding:0;margin:0;background:none}
#agent-view .about:has(#fitting){max-height:none;flex:1}
#agent-view .about #fitting .said{max-height:14rem}
#agent-view .none{padding:14px;color:var(--ink-2);font-size:.9rem;margin:0}
#agent-view iframe{flex:1;min-height:12rem;width:100%;border:0;background:var(--ground)}
"""

SCRIPT = """
// The agent view: opened by anything carrying data-agent-open, which says who, how it hears and where its
// conversation is; an ask's own template is moved in above the conversation.
(function(){
  const view = document.getElementById('agent-view');
  if (!view) return;
  const who = view.querySelector('header b'), hears = view.querySelector('header small');
  const about = view.querySelector('.about'), frame = view.querySelector('iframe'), none = view.querySelector('.none');
  const own = view.querySelector('header a');
  const keep = said => { try { sessionStorage.setItem('agent-view', JSON.stringify(said)); } catch (fault) {} };
  // The board's own session: its card lives in a hidden holder and is moved in here whole when it is opened,
  // so its log, its reply box and its Stop keep the page's handlers. It goes home before anyone else is shown.
  const session = () => document.getElementById('fitting'), home = document.getElementById('session-home');
  // When the stage this page loaded on began, or 0 with none running: closing the panel on a running stage
  // is remembered for that stage alone, so the next one opens it again.
  const lit = session() && session().querySelector('[data-state]');
  const going = lit && lit.dataset.state === 'running';
  const began = going ? Date.now() / 1000 - Number(lit.dataset.seconds || 0) : 0;
  const sendHome = () => { const one = session(); if (one && home && one.parentNode === about) home.appendChild(one); };
  const show = (said, full) => {
    sendHome();
    who.textContent = said.who || 'This project';
    hears.textContent = said.hears || '';
    about.replaceChildren(); if (full) about.appendChild(full.content.cloneNode(true));
    frame.hidden = !said.src; none.hidden = !!said.src; own.hidden = !said.src;
    none.textContent = said.none || '';
    // The frame is fetched by the browser with no script's help, so this window's seat goes on its address
    // here: unseated, it asked about whichever project another window was looking at, and a captain's
    // conversation opened on "This project has no stream called quest".
    const where = said.src && (typeof seated === 'function' ? seated(said.src) : said.src);
    if (where && frame.getAttribute('src') !== where) frame.setAttribute('src', where);
    if (where) own.setAttribute('href', where);
    view.hidden = false; document.body.classList.add('agent-open');
  };
  const asked = key => key && [...document.querySelectorAll('.ask-card')].find(one => one.dataset.askKey === key);
  window.openAgent = (opener, focus) => {
    const said = JSON.parse(opener.dataset.agentOpen), card = opener.closest('.ask-card');
    show(said, card && card.querySelector('template'));
    keep({...said, key: card ? card.dataset.askKey : ''});
    if (focus) { const box = about.querySelector('.ask-say input'); if (box) { box.placeholder = focus; box.focus(); } }
  };
  document.addEventListener('click', event => {
    if (event.target.closest('[data-agent-close]')) {
      sendHome(); view.hidden = true; document.body.classList.remove('agent-open');
      keep({closed: true, shut: began}); return; }
    if (event.target.closest('[data-agent-session], a[href="#fitting"]')) {
      event.preventDefault(); openSession(); return; }
    const opener = event.target.closest('[data-agent-open]');
    if (opener) openAgent(opener);
  });
  const openSession = () => {
    if (!session()) return;
    show({who: 'Board session', hears: 'What you type is said to it when its turn ends.', src: '', none: ''});
    about.appendChild(session()); keep({session: true});
  };
  let kept = null;
  try { kept = JSON.parse(sessionStorage.getItem('agent-view') || 'null'); } catch (fault) {}
  // A stage that is running shows what it is saying without a press: its log was in the middle of the page
  // once, and moved in here it was a draft or a plan going on behind a button nobody knew to press.
  const shut = kept && kept.closed && began && Math.abs((kept.shut || 0) - began) < 30;
  const running = began && !shut && (!kept || kept.closed);
  if (running || (kept && kept.session)) openSession();
  else if (kept && !kept.closed) { const card = asked(kept.key); show(kept, card && card.querySelector('template')); }
  // Nothing remembered, and room beside the board: open on whoever is asking first, so the question, what
  // is known about it and where to answer are on the screen without a press.
  const openers = [...document.querySelectorAll('.ask-card.holds [data-agent-open]')];
  const wide = !kept && !running && window.innerWidth >= 1500;
  const first = wide && openers.find(one => JSON.parse(one.dataset.agentOpen).src);
  if (first) openAgent(first);
})();
"""


def opener(who: str, src: str = "", hears: str = "", none: str = "") -> str:
    """The attribute that makes anything open the agent view on this agent: who it is, where its conversation
    is, how soon it hears what a person types, and the line said where it has no conversation."""
    said = {"who": who, "src": src, "hears": hears, "none": none}
    return f"data-agent-open='{esc(json.dumps(said))}'"


def panel() -> str:
    """The panel, closed, once on the page."""
    return ('<aside id="agent-view" hidden aria-label="Agent"><header><div><b></b><small></small></div>'
            '<a target="_blank" rel="noopener">Open in a window</a>'
            '<button type="button" data-agent-close>Close</button></header><div class="about"></div>'
            '<p class="none" hidden></p><iframe title="Conversation" hidden></iframe></aside>')
