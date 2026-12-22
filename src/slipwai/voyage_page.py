"""The Voyage tab: where this project stands — the passage, the model, the screens built so far, the work.

The Board is the operations view: streams, speed, the inbox. This is the "where are we" view, and it is a
tab rather than a card for that reason — one link each way, and the page a generate lands on, because that
is the question a person has at that moment. Nothing on it is editable: a column somebody could drag a card
between would be a status field by another name, and the one action here, telling a stream, is the board's.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .agent_view import panel as agent_panel
from .board_layout import SCRIPT as LAYOUT_SCRIPT
from .board_layout import STYLE as LAYOUT_STYLE
from .board_layout import session_row
from .bridge_page import SCRIPT as BOARD_SCRIPT
from .bridge_page import fitting_card
from .captains_strip import SCRIPT as CAPTAINS_SCRIPT
from .captains_strip import STYLE as CAPTAINS_STYLE
from .console_page import console_card
from .decision_cards import SCRIPT as DECISIONS_SCRIPT
from .decision_cards import STYLE as DECISIONS_STYLE
from .feature_scope import SCRIPT as SCOPE_SCRIPT
from .feature_scope import STYLE as SCOPE_STYLE
from .feature_scope import Scoped
from .feedback_card import SCRIPT as FEEDBACK_SCRIPT
from .feedback_card import STYLE as FEEDBACK_STYLE
from .film import SCRIPT as FILM_SCRIPT
from .film import STYLE as FILM_STYLE
from .fleet_halt import SCRIPT as HALT_SCRIPT
from .fleet_halt import STYLE as HALT_STYLE
from .fleet_page import STYLE as FLEET_STYLE
from .fleet_tab import STYLE as MACHINERY_STYLE
from .fleet_tab import fleet_sub
from .intake_card import SCRIPT as INTAKE_SCRIPT
from .intake_card import STYLE as INTAKE_STYLE
from .intake_card import next_features
from .launch_lock import SCRIPT as LOCK_SCRIPT
from .launch_lock import STYLE as LOCK_STYLE
from .launch_lock import held_for, line
from .live_page import STYLE as LIVE_STYLE
from .page_shell import document, esc
from .passage import Stage, current, meanwhile
from .planner_card import STYLE as PLANNER_STYLE
from .project_removal import SCRIPT as REMOVAL_SCRIPT
from .project_removal import project_card
from .screens_card import TITLES, screens_card  # noqa: F401 — the card's names, kept importable here
from .slice_card import STYLE as SLICE_STYLE
from .slice_card import (  # noqa: F401 — the card's names, kept importable here
    answer_html,
    chip_of,
    compact_html,
    facts_html,
    slice_html,
)
from .storyboard_card import SCRIPT as STORYBOARD_SCRIPT
from .storyboard_card import STYLE as STORYBOARD_STYLE
from .storyboard_card import (  # noqa: F401 — the storyboard's names, kept importable here
    marker,
    mockups_card,
    placeholder,
    screens_band,
    verdict_form,
)
from .trunk_card import STYLE as TRUNK_STYLE
from .try_card import SCRIPT as TRY_SCRIPT
from .try_card import STYLE as TRY_STYLE
from .update_card import SCRIPT as UPDATE_SCRIPT
from .update_card import STYLE as UPDATE_STYLE
from .voyage import COLUMNS, SPEC, SPEC_ROUTE, states_of, viewer_config
from .waiting_inbox import SCRIPT as INBOX_SCRIPT
from .waiting_inbox import STYLE as INBOX_STYLE
from .waiting_lists import STYLE as LISTS_STYLE
from .your_turn import SCRIPT as TURN_SCRIPT
from .your_turn import STYLE as TURN_STYLE
from .your_turn import box, classes, turn

# budget: 812 — the model's controls wait for the viewer to draw in a hidden tab; the step box and the
# strip's current stage (`your_turn`), a locked Continue the build
# shown with why (`launch_lock`);
# the verdict due is a button and holds Model it next back (the storyboard, its verdict and its
# conversation went to `storyboard_card.py`) the one poll that keeps every band current, and the bands of one
# window, and who decided each state the storyboard's note counts: where the project stands, what to expect of
# the stage it is on, who answers at each stop of the run, the model, the screens built so far, and the work.
# A module per band would be copies of the poll that repaints them all — and the poll is now the reason as
# much as the bands are: it repaints the strip, and reloads the window when the signature says the page is
# built out of different files than the ones it was drawn from. Both halves have to agree on what a band is,
# so both are here. and a red card that opens on what its slice waits for, with a box that answers that slice
# and no other and the strip's amber attention beside its red stop and a slice card that is its number, its
# title and its stage until it is opened and the Try it card, placed here and drawn by `try_card.py` and the
# Now strip and a slice's live caption, drawn by `live_page.py` and the tabs the bands below the strip sit in,
# and the Feedback card in one of them (`feedback_card.py`) and the decision log's tab, drawn by
# `decision_cards.py` and the Next features tab, placed here and drawn by `intake_card.py`

#: The model's controls, in the order they sit on the bar: what each does, its face, and its tooltip.
MODEL_CONTROLS = (("left", "←", "Nudge left"), ("right", "→", "Nudge right"), ("up", "↑", "Nudge up"),
                  ("down", "↓", "Nudge down"), ("out", "−", "Zoom out"), ("in", "+", "Zoom in"),
                  ("reset", "1:1", "Actual size"), ("fit", "Fit", "Fit the whole model"),
                  ("lightbox", "⤢", "Open full screen"))
#: What each stage's dot says: a tick, a dot, or its number.
DOTS = {"done": "✓", "working": "●", "attention": "!", "waiting": "■", "skipped": "·"}

STYLE = """
.passage{display:grid;grid-template-columns:repeat(var(--stages,8),minmax(0,1fr));position:relative;padding-top:6px}
/* Below a certain width a nine-across strip is nine words broken into letters. Two rows of dots is still
   a strip; the rule behind them is not, so it goes. */
@media (max-width:860px){.passage{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 0}
  .passage::before{display:none}}
.passage::before{content:"";position:absolute;left:6%;right:6%;top:20px;height:3px;background:var(--rule);border-radius:2px}
.stage{display:grid;gap:6px;justify-items:center;text-align:center;padding:0 6px;position:relative;min-width:0}
.stage .dot{width:30px;height:30px;border-radius:50%;border:3px solid var(--rule);background:var(--paper);display:grid;
  place-items:center;font-size:.72rem;color:var(--ink-3);position:relative}
.stage.done .dot{background:var(--teal);border-color:var(--teal);color:#fff}
.stage.working .dot{border-color:var(--brass);color:var(--brass);background:var(--brass-soft)}
.stage.working .dot::after{content:"";position:absolute;inset:-7px;border-radius:50%;border:2px solid var(--brass);
  opacity:.5;animation:pulse 1.6s ease-out infinite}
.stage.waiting .dot{border-color:var(--critical);background:var(--critical);color:#fff}
.stage.attention .dot{border-color:var(--warn);color:var(--warn);background:var(--brass-soft)}
.stage.attention .dot::after{content:"";position:absolute;inset:-7px;border-radius:50%;border:2px solid var(--warn);
  opacity:.5;animation:pulse 1.6s ease-out infinite}
@keyframes pulse{from{transform:scale(.85);opacity:.6}to{transform:scale(1.25);opacity:0}}
@media (prefers-reduced-motion:reduce){.stage.working .dot::after,.stage.attention .dot::after{animation:none}}
.stage b{font-size:.84rem;line-height:1.2}.stage.working b{color:var(--brass)}.stage.waiting b{color:var(--critical)}
.stage.attention b{color:var(--warn)}
.stage small{font-size:.74rem;color:var(--ink-3);line-height:1.3}
.stage .ev{font-family:var(--mono);font-size:.7rem;color:var(--ink-3);overflow-wrap:anywhere}
.stage.skipped{opacity:.4}.stage.todo .dot{opacity:.75}
.next{border-top:1px solid var(--rule-2);padding-top:12px;display:grid;gap:8px}
a.quiet{font:inherit;padding:7px 14px;border-radius:7px;border:1px solid var(--teal);background:transparent;
  color:var(--teal);text-decoration:none;align-self:center}
a.quiet:hover{background:var(--teal-soft)}
.expect .now{border-left:3px solid var(--brass);padding-left:12px;margin:0 0 10px}
.expect .now .who{display:block;font-size:.8rem;font-weight:500;
  color:var(--brass);margin-bottom:3px}
.expect .now p{margin:0;font-size:.9rem;color:var(--ink-2)}
.expect ol{margin:8px 0 0;padding:0 0 0 18px;display:grid;gap:7px;font-size:.86rem;color:var(--ink-2)}
.expect ol b.who{color:var(--ink);font-weight:500}
.expect ol li.gone{opacity:.45}
.columns{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}
.col h3{font-size:.8rem;font-weight:500;color:var(--ink-3);margin:0 0 8px;
  padding-bottom:6px;border-bottom:2px solid var(--rule)}
.col.queued h3{border-color:var(--brass-soft)}
.col.done h3{border-color:var(--teal)}.col.working h3{border-color:var(--brass)}
.col.waiting h3{border-color:var(--critical)}
.slice{border:1px solid var(--rule);border-radius:8px;padding:8px 10px;margin-bottom:8px;display:grid;gap:3px;
  background:var(--paper)}
.slice b{font-size:.86rem}.slice .fw{font-size:.72rem;color:var(--ink-3);font-family:var(--mono)}
.slice .why{font-size:.78rem;color:var(--ink-2)}
details.slice summary{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;cursor:pointer;
  list-style:none}
.slice .chip{font-size:.7rem;padding:1px 7px;border-radius:999px;border:1px solid var(--rule);color:var(--ink-2);
  white-space:nowrap}
.slice.working .chip{border-color:var(--brass);color:var(--brass)}
.slice.waiting .chip{border-color:var(--critical);color:var(--critical)}
details.slice .facts{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:6px 0 0;font-size:.78rem}
details.slice .facts dt{color:var(--ink-3)}details.slice .facts dd{margin:0;color:var(--ink-2);overflow-wrap:anywhere}
details.slice summary::-webkit-details-marker{display:none}
details.slice[open]{grid-column:1 / -1}
details.slice .park{font-size:.8rem;color:var(--ink-2);margin:6px 0 0;white-space:pre-wrap}
details.slice .asked{font-size:.8rem;margin:4px 0;padding-left:18px;display:grid;gap:4px}
details.slice textarea{width:100%;box-sizing:border-box;font:inherit;font-size:.84rem;margin-top:6px}
details.slice button{justify-self:start;margin-top:4px}
.slice.queued{border-style:dashed;border-color:var(--brass)}
.slice.waiting{border-color:var(--critical)}.slice.working{border-color:var(--brass)}.slice.done{border-color:var(--teal-soft)}
.mocks{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.mock{display:grid;gap:4px;text-decoration:none;color:inherit;border:1px solid var(--rule);border-radius:8px;
  padding:8px;background:var(--paper)}
.mock:hover{border-color:var(--teal)}
.mocks .board{grid-column:1 / -1;max-width:720px}.mocks .board iframe{aspect-ratio:16/9}
.mock iframe{width:100%;aspect-ratio:4/3;border:0;border-radius:4px;background:#fff;pointer-events:none;
  transform-origin:0 0}
.mock b{font-size:.84rem}.mock .fw{font-size:.72rem;color:var(--ink-3);font-family:var(--mono)}
.shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px}
.shot{display:grid;gap:4px;text-decoration:none;color:inherit}
.shot img{width:100%;aspect-ratio:4/3;object-fit:contain;object-position:top;border-radius:4px;background:#fff;
  border:1px solid var(--rule)}
.compare{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;align-items:start}
.compare h3{font-size:.8rem;font-weight:500;color:var(--ink-3);margin:0 0 8px}
.viewer{border:1px solid var(--rule);border-radius:8px;overflow:hidden;background:#fff}
.viewer .bar{display:flex;gap:8px;align-items:center;padding:6px 10px;border-bottom:1px solid var(--rule);
  background:var(--ground);color:var(--ink-2);font-size:.78rem}
.viewer .canvas{height:520px !important;width:auto !important;overflow:hidden !important;position:relative;
  background:#fff;cursor:grab}
.viewer .canvas:active{cursor:grabbing}
.viewer .sp{flex:1}
.viewer .model-dial{display:flex;gap:4px}
.viewer .model-dial button{font:inherit;font-size:.78rem;min-width:28px;padding:2px 7px;border:1px solid var(--rule);
  border-radius:6px;background:var(--paper);color:var(--ink-2);cursor:pointer}
.viewer .model-dial button:hover{border-color:var(--teal);color:var(--teal)}
.viewer .hint{font-size:.74rem;color:var(--ink-3);padding:6px 10px;margin:0;border-top:1px solid var(--rule);
  background:var(--ground)}
.tabs{display:flex;flex-wrap:wrap;gap:4px;margin:18px 0 0;border-bottom:1px solid var(--rule)}
.tabs button{font:inherit;font-size:.88rem;background:none;border:1px solid transparent;border-bottom:0;
  border-radius:8px 8px 0 0;padding:8px 14px;margin-bottom:-1px;color:var(--ink-2);cursor:pointer}
.tabs button[aria-selected="true"]{background:var(--paper);border-color:var(--rule);color:var(--ink);font-weight:500}
.tabs .count{font-size:.72rem;padding:0 6px;border-radius:999px;margin-left:6px;background:var(--brass-soft);
  color:var(--brass)}
.tab[hidden]{display:none}
@media (max-width:900px){.passage{grid-template-columns:repeat(4,minmax(0,1fr));row-gap:18px}
  .passage::before{display:none}.columns{grid-template-columns:repeat(2,minmax(0,1fr))}
  .compare{grid-template-columns:1fr}}
@media (max-width:520px){.columns{grid-template-columns:1fr}.passage{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""

SCRIPT = BOARD_SCRIPT + """
// The bands below the strip are tabs: one shown at a time, the choice kept in the address and in this
// browser, and a link to anything inside another tab — the strip's "Waiting on you" — opens that tab first.
(function(){
  const tabs = [...document.querySelectorAll('.tabs [data-tab]')];
  if (!tabs.length) return;
  const show = (name, keep) => {
    if (!tabs.some(one => one.dataset.tab === name)) name = tabs[0].dataset.tab;
    tabs.forEach(one => one.setAttribute('aria-selected', String(one.dataset.tab === name)));
    document.querySelectorAll('section.tab').forEach(one => { one.hidden = one.dataset.tab !== name; });
    if (keep) {
      try { localStorage.setItem('voyage-tab', name); } catch (fault) {}
      history.replaceState(null, '', location.pathname + location.search + '#tab-' + name);
    }
    document.dispatchEvent(new CustomEvent('voyage:tab', {detail: name}));
  };
  const into = id => {
    const node = id && document.getElementById(id);
    const panel = node && node.closest('section.tab');
    if (panel) { show(panel.dataset.tab, true); node.scrollIntoView({block: 'start'}); }
    return Boolean(panel);
  };
  let first = (location.hash.match(/^#tab-([a-z]+)$/) || [])[1];
  if (!first && !into(location.hash.slice(1))) { try { first = localStorage.getItem('voyage-tab'); } catch (fault) {} }
  if (first || !location.hash) show(first || '', false);
  document.addEventListener('click', event => {
    const tab = event.target.closest('.tabs [data-tab]');
    if (tab) {
      // The tab chosen starts under the bar, wherever the page was: left where the last one was scrolled
      // to, a short tab opened past its own end; and pressed from the top, it opened below the window.
      const bar = tab.closest('.tabs'), held = bar.getBoundingClientRect().top <= 1;
      show(tab.dataset.tab, true);
      const panel = document.querySelector('section.tab:not([hidden])');
      const top = panel ? panel.getBoundingClientRect().top : 0;
      if (panel && (held || top > innerHeight * 0.6)) window.scrollTo(0, scrollY + top - bar.offsetHeight);
      return;
    }
    const link = event.target.closest('a[href^="#"]');
    const named = link && (link.getAttribute('href').match(/^#tab-([a-z]+)$/) || [])[1];
    if (named && tabs.some(one => one.dataset.tab === named)) { show(named, true); event.preventDefault(); return; }
    if (link && into(link.getAttribute('href').slice(1))) event.preventDefault();
    // A Feedback button on a slice's card opens the box, which lives on the feedback tab.
    const opener = event.target.closest('[data-feedback]');
    const box = document.getElementById('feedback-box');
    const home = box && box.closest('section.tab');
    if (opener && home && !home.contains(opener)) show(home.dataset.tab, true);
  }, true);
})();
// The strip's stages, painted from the poll below: only their state and words change, so it never flickers.
function paintPassage(found){
  const strip = document.querySelector('.passage');
  if (!strip) return;
  for (const stage of found.stages) {
    const node = strip.querySelector('[data-stage="' + stage.key + '"]');
    if (!node) continue;
    node.className = 'stage ' + stage.state;
    node.querySelector('.dot').textContent = stage.dot;
    node.querySelector('small').textContent = stage.detail;
  }
  const now = document.getElementById('now');
  if (now && found.now) now.textContent = found.now;
  for (const [id, flag] of [['launch', 'launchable'], ['cast-off', 'castable'], ['stop', 'stoppable'],
                            ['draw', 'drawable'], ['draft', 'draftable'], ['model', 'modelable']]) {
    const button = document.getElementById(id);
    if (button) { button.hidden = !found[flag]; if (id !== 'launch' && id !== 'cast-off') button.disabled = false; }
  }
  paintHeld(found); paintTurn(found);
}
// One poll keeps the whole page current: /live.json every few seconds, one read on the server shared by
// every window, carrying each band's signature and drawing. A band is swapped only when its signature moved,
// and never while somebody is typing in it or has changed a control in it; the cards and drawers a person
// had open are opened again, and the view they chose for the work stays theirs.
(function(){
  const strip = document.querySelector('.passage');
  // What the page is *made of*: the storyboard, the model, the screens are drawn once, out of files that may
  // not exist yet, so a difference here is a reload — rare, since it is which cards exist that changed.
  let shape = strip ? strip.closest('.card').dataset.shape : null;
  const changed = box => box.matches('select') ? [...box.options].some(one => one.selected !== one.defaultSelected)
    : /^(checkbox|radio)$/.test(box.type) ? box.checked !== box.defaultChecked : box.value !== box.defaultValue;
  const busy = band => [...band.querySelectorAll('input, textarea, select')]
    .some(box => box === document.activeElement || changed(box));
  const keyOf = one => one.dataset.card || one.id || ((one.querySelector('summary') || one).textContent || '').trim();
  const swap = (band, html) => {
    const open = new Set([...band.querySelectorAll('details[open]')].map(keyOf));
    band.innerHTML = html;
    band.querySelectorAll('details').forEach(one => { if (open.has(keyOf(one))) one.open = true; });
    band.querySelectorAll('[data-tail]').forEach(one => { one.scrollTop = one.scrollHeight; });
  };
  const count = (selector, n, word) => document.querySelectorAll(selector).forEach(one => {
    one.textContent = n ? n + ' ' + word : ''; one.hidden = !n;
  });
  const poll = async () => {
    let found;
    try { found = await (await fetch('/live.json')).json(); }
    catch (fault) { setTimeout(poll, 8000); return; }
    // Not while somebody is typing an answer into a card: the reload would throw the words away.
    const typing = [...document.querySelectorAll('textarea, input')]
      .some(box => !/^(checkbox|radio|button|submit|hidden)$/.test(box.type) && box.value.trim() && changed(box));
    // Nor while a turn of conversation is writing the pages: it ends, and the next poll reloads once.
    const writing = found.passage.writing;
    if (shape !== null && found.passage.shape !== shape && !typing && !writing) { location.reload(); return; }
    paintPassage(found.passage);
    // The model is drawn once by draw.io's viewer, and drawing it again under somebody panning it is worse
    // than a colour a moment old: so the poll only says the strokes have moved, and Redraw redraws.
    const model = document.querySelector('[data-model-said]');
    if (model) model.querySelector('.stale').hidden = model.dataset.modelSaid === found.model;
    if (window.waiting) waiting.set(found.waiting);
    count('[data-waiting-count]', found.waiting_count ?? found.waiting.count, 'waiting');
    count('[data-decisions-unread]', found.decisions, 'to review');
    for (const [name, band] of Object.entries(found.bands)) {
      const node = document.querySelector('[data-band="' + name + '"]');
      if (!node || node.dataset.said === band.said || busy(node)) continue;
      swap(node, band.html);
      node.dataset.said = band.said;
    }
    // Never stopped, and slower only where nobody is looking: the stages that move a project on are run in
    // the agent, by a person, and the board is not told.
    setTimeout(poll, document.hidden ? 8000 : 2500);
  };
  setTimeout(poll, 2500);
  // Cards or Compact, remembered in this browser; a line in Compact opens its card in Cards.
  const view = name => {
    document.querySelectorAll('[data-band="work"]').forEach(one => { one.dataset.view = name; });
    try { localStorage.setItem('voyage-work-view', name); } catch (fault) {}
  };
  try { const kept = localStorage.getItem('voyage-work-view'); if (kept) view(kept); } catch (fault) {}
  document.addEventListener('click', event => {
    const pick = event.target.closest('[data-view-pick]');
    if (pick) view(pick.dataset.viewPick);
    const link = event.target.closest('a[href^="#card-"]');
    const card = link && document.getElementById(link.getAttribute('href').slice(1));
    if (card) { view('cards'); card.open = true; setTimeout(() => card.scrollIntoView({block: 'start'}), 0); }
    if (event.target.closest('[data-model-redraw]')) location.reload();
    if (event.target.closest('[data-fleet-stop]')) { event.target.disabled = true; send('/stop', {}); }
  }, true);
})();
// The controls on the strip and the cards: each is a POST, and the page reloads on its answer.
(function(){
  if (!document.querySelector('.passage')) return;
  document.addEventListener('click', event => {
    if (event.target.id === 'cast-off') { event.target.disabled = true; send('/cast-off', {}); }
    const url = event.target.id === 'remote-add' && document.getElementById('remote-url').value.trim();
    if (url) { event.target.disabled = true; send('/remote', {url}); }
    if (event.target.id === 'ci-off') { event.target.disabled = true; send('/ci-off', {}); }
    if (event.target.id === 'draw') { event.target.disabled = true; send('/draw', {}); }
    if (event.target.id === 'draft') { event.target.disabled = true; send('/draft', {}); }
    if (event.target.id === 'model') { event.target.disabled = true; send('/model', {}); }
    const answer = event.target.dataset && event.target.dataset.answer;
    if (answer) {
      const box = document.getElementById(event.target.dataset.box);
      if (box && box.value.trim()) {
        event.target.disabled = true;
        send('/tell', {fairway: answer, slice: event.target.dataset.slice, message: box.value.trim(),
                      of: event.target.dataset.of || '', replaces: event.target.dataset.replaces || ''});
      }
    }
    const story = event.target.dataset && event.target.dataset.storyboard;
    if (story) {
      const why = document.getElementById('why-' + story);
      const buttons = [...document.querySelectorAll('[data-storyboard]')]
        .filter(one => one.dataset.storyboard === story);
      buttons.forEach(one => { one.disabled = true; });
      fetch('/storyboard', {method:'POST', headers:{'Content-Type':'application/json'},
                            body: JSON.stringify({feature: story, verdict: event.target.dataset.verdict,
                                                  reason: why ? why.value : ''})})
        .then(async answer => {
          if (answer.ok) location.reload();
          else { buttons.forEach(one => { one.disabled = false; }); alert(await answer.text()); }
        })
        .catch(() => buttons.forEach(one => { one.disabled = false; }));
    }
    // No confirm(): a dialog blocks every later event in this window, and stopping is asked rather than
    // done — a captain finishes its stage, so there is nothing here to be sorry about afterwards.
    if (event.target.id === 'stop') { event.target.disabled = true; send('/stop', {}); }
    const dial = event.target.dataset && event.target.dataset.dial;
    if (dial) {
      event.target.disabled = true;
      send(dial === 'cruise' ? '/wheel' : '/dial',
           dial === 'cruise' ? {stop: event.target.dataset.key, value: event.target.dataset.value}
                             : {panel: dial, key: event.target.dataset.key,
                                value: event.target.dataset.value});
    }
  });
  // A menu rather than a dial, where a setting has twenty-two rows: the same send, on the value chosen.
  document.addEventListener('change', event => {
    const where = event.target.dataset && event.target.dataset.dial;
    if (where && event.target.tagName === 'SELECT') {
      send('/dial', {panel: where, key: event.target.dataset.key, value: event.target.value});
    }
  });
})();
"""


#: Runs after draw.io's viewer has loaded: the model drawn into the canvas by a viewer the page holds,
#: rather than one the script makes for itself, because the controls need the graph it holds. Panning is
#: turned on with the left button — the viewer's own default is off, since a page that embeds a diagram
#: usually scrolls — the wheel zooms, and each button is one call on the graph.
MODEL_SCRIPT = """
(function(){
  const box = document.getElementById('model-canvas');
  if (!box || typeof GraphViewer === 'undefined') return;
  const config = JSON.parse(box.dataset.model);
  const xml = config.xml; delete config.xml;
  box.textContent = '';
  let viewer;
  try { viewer = new GraphViewer(box, mxUtils.parseXml(xml).documentElement, config); }
  catch (fault) { box.textContent = 'the draw.io viewer could not draw the model: ' + fault; return; }
  box.viewer = viewer;  // for whoever wants to drive it from the console
  // In a hidden tab the viewer draws only once the tab is shown, with no graph until then: the controls
  // wait for its `render`, or the panel could not be used until a reload landed on the Model tab.
  if (viewer.graph) ready(); else viewer.addListener('render', ready);
  function ready(){
    const g = viewer.graph;
    // The viewer sizes its container to the picture; this canvas keeps its own size and shows a window on
    // it, which is what panning and zooming are for. Panning moves the picture, never a scrollbar.
    box.style.width = ''; box.style.height = ''; box.style.overflow = 'hidden';
    g.useScrollbarsForPanning = false;
    // A timeline is wider than it is tall by a long way, and fitted to the canvas's width it is a thin line
    // nobody can read: fit the lanes to the height instead, and start at the left, where the model starts.
    g.fit(12, false, 0, true, true, false);
    g.view.setTranslate(12 / g.view.scale, g.view.translate.y);
    g.setPanning(true);
    g.panningHandler.useLeftButtonForPanning = true;
    g.panningHandler.ignoreCell = true;
    mxEvent.addMouseWheelListener(function(evt, up){
      if (!box.contains(evt.target)) return;
      if (up) g.zoomIn(); else g.zoomOut();
      mxEvent.consume(evt);
    }, box);
    const nudge = (dx, dy) => {
      const t = g.view.translate, s = g.view.scale;
      g.view.setTranslate(t.x + dx / s, t.y + dy / s);
    };
    const step = 160;
    const act = {
      left: () => nudge(step, 0), right: () => nudge(-step, 0), up: () => nudge(0, step), down: () => nudge(0, -step),
      in: () => g.zoomIn(), out: () => g.zoomOut(),
      reset: () => { g.zoomTo(1); g.view.setTranslate(12, 12); },
      fit: () => { g.minFitScale = 0.01; g.fit(12); }, lightbox: () => viewer.showLightbox(),
    };
    document.querySelectorAll('[data-model-do]').forEach(button => {
      button.addEventListener('click', () => { const run = act[button.dataset.modelDo]; if (run) run(); });
    });
    box.addEventListener('keydown', evt => {
      const keys = {ArrowLeft:'left', ArrowRight:'right', ArrowUp:'up', ArrowDown:'down',
                    '+':'in', '=':'in', '-':'out', '0':'reset', f:'fit'};
      const key = keys[evt.key];
      if (key) { act[key](); evt.preventDefault(); }
    });
    box.tabIndex = 0;
    // Drawn while its tab was hidden, the canvas had no size to fit to: fit it again the first time it shows.
    let fitted = box.offsetWidth > 0;
    document.addEventListener('voyage:tab', () => {
      if (fitted || !box.offsetWidth) return;
      fitted = true;
      g.fit(12, false, 0, true, true, false);
      g.view.setTranslate(12 / g.view.scale, g.view.translate.y);
    });
  }
})();
"""


def stage_html(stage: Stage, index: int, extra: str = "") -> str:
    """One stage of the strip. A stage waiting on a person is a link to the thing that is waiting: the
    inbox for the fleet's stages, the receipt for the board's own child.

    A skipped stage shows no evidence, and that is the whole of what evidence is: the file that proves the
    stage done. A stage this profile has not got is never going to be done, so the path under it was a file
    the project will never have — `docs/event-model/model.yaml` under a faint Event model on the standard
    profile, which reads as a thing to go and make rather than a column that is there to be ignored.
    """
    dot = DOTS.get(stage.state, "") or str(index + 1)
    title = esc(stage.title)
    if stage.state in ("waiting", "attention"):
        where = ("#col-waiting" if stage.key == "slices" else "#feedback" if stage.key == "accepted"
                 else "#mockups" if stage.key == "storyboard" else "#fitting")
        title = f'<a href="{where}">{title}</a>'
    shown = "" if stage.state == "skipped" else stage.evidence
    named = f"{stage.state} {extra}".strip()
    return (f'<div class="stage {esc(named)}" data-stage="{esc(stage.key)}" role="listitem">'
            f'<div class="dot">{esc(dot)}</div><b>{title}</b><small>{esc(stage.detail)}</small>'
            f'<span class="ev">{esc(shown).replace("/", "/<wbr>")}</span></div>')


def stage_payload(found: list[Stage]) -> list[dict[str, Any]]:
    """What the poll repaints: the stage, its state, its dot and its words."""
    return [{"key": one.key, "state": one.state, "detail": one.detail, "elsewhere": one.elsewhere,
             "dot": DOTS.get(one.state, "") or str(index + 1)} for index, one in enumerate(found)]


def said(line: str) -> str:
    """One expectation, with the half that matters in bold.

    `**…**` and not markup, because the sentence is written in `passage.py`, where a stage knows what to
    expect of itself and nothing knows it is going to be read in a browser.
    """
    parts = esc(line).split("**")
    return "".join(f"<b>{part}</b>" if index % 2 else part for index, part in enumerate(parts))


def expect_card(found: list[Stage]) -> str:
    """What the stage this project is on will do, and whether it will stop for a person.

    The strip above says where the work is. This says whether what it is doing is normal, which is a
    different question and the one somebody asks at the twenty-minute mark: a stage that waits for a person
    by design looks exactly like a stage that has hung, and until this nothing on the page said which it
    was. The stage somebody is on is given its own space; the rest are the whole voyage in order, so the
    answer to "and then what" is one click from the answer to "what now".

    A skipped stage is left out. The strip keeps its faint column, which says something worth saying — that
    this project is on the standard profile — but there is nothing to expect of a stage that is not going to
    happen, and a line here about one would be the page mentioning a non-event twice.
    """
    now = current(found)
    rows = "".join(
        f'<li class="{"" if one.state in ("working", "attention", "waiting", "todo") else "gone"}">'
        f"<b class=\"who\">{esc(one.title)}</b> \u2014 {said(one.expect)}</li>"
        for one in found if one.expect and one.state != "skipped")
    here = (f'<div class="now"><span class="who">Now \u00b7 {esc(now.title)}</span>'
            f"<p>{said(now.expect)}</p></div>" if now and now.expect else "")
    # The whole voyage behind a click: above the tabs, eight paragraphs pushed them off the screen.
    return ('<div class="card expect"><h2>What to expect</h2>'
            f"{here}<details><summary>Every stage, in order</summary><ol>{rows}</ol></details></div>")


def passage_card(name: str, found: list[Stage], launchable: bool, model_next: bool, castable: bool = False,
                 stoppable: bool = False, feature: str = "", drawable: bool = False, shape: str = "",
                 modelable: bool = False, draftable: bool = False, held: str = "", form: str = "") -> str:
    extra = classes(found)
    strip = "".join(stage_html(one, index, extra[one.key]) for index, one in enumerate(found))
    wide = f"--stages:{max(1, len(found))}"
    said = now_said(found)
    # On the event profile the step after the specification is a conversation, not a button: the chart is
    # drawn from the model, so there is nothing to launch until somebody has modelled.
    # A fleet that is not running after the split is the one silence the tree cannot explain — a launch
    # whose captains never lit, a machine restarted — so the button to cast off again is here, and said.
    # The storyboard's verdict is on the Screens tab, three bands down a long page: the step said "on this
    # page" and a person who looked at this card found nothing to press. `#mockups` opens that tab.
    verdict_due = any(one.key == "storyboard" and one.state == "waiting" for one in found)
    button = ('<a class="go" href="#mockups">Review the storyboard</a>' if verdict_due else '')
    button += ('<span class="chip">Model it next: the event-modeling skill, in the agent, with a person</span>'
              if model_next else
              f'<button class="go" id="launch"{"" if launchable or held else " hidden"}'
              f'{" disabled" if held and not launchable else ""}>Continue the build</button>'
              f'<button class="go" id="cast-off"{"" if castable else " hidden"}>Cast off the fleet</button>')
    # Beside them whatever else the strip says, because the one thing a person wants at the moment they
    # want it is the way to make it stop. Not styled as the primary action: stopping is the exception.
    button += (f'<button class="install" id="stop"{"" if stoppable else " hidden"}>Stop the fleet</button>')
    # The stage between a specification and a model had no button at all, and its line said to go and type
    # a command in the agent — on the page a person had just run two headless sessions from. This runs the
    # half of it nobody has to be present for; the half they do is the storyboard, below.
    button += (f'<button class="go" id="draw"{"" if drawable else " hidden"}>Draw the storyboard</button>')
    # A draft that ended with nothing drafted left a project with a document, no specification and no way
    # on but a terminal. Shown by the poll, as Draw is.
    button += (f'<button class="go" id="draft"{"" if draftable else " hidden"}>Draft the specification</button>')
    # Approving starts the model once and locks the verdict, so a model step that failed had no way back but
    # the agent. Always in the page and shown by the poll, as Draw is, so the page's shape does not move.
    button += (f'<button class="go" id="model"{"" if modelable else " hidden"}>Model again</button>')
    # And the thing to do *before* pressing the primary one. Continue the build is a person's word that the
    # specification is good to build from, and a page that asks for that word while giving no way to read
    # the file is asking somebody to agree to something they have not opened. Quiet, beside it, and in its
    # own tab, so reading it does not cost the page the run is watched on.
    if feature:
        button += (f'<a class="quiet" href="{esc(SPEC_ROUTE)}{esc(feature)}" target="_blank" rel="noopener">'
                   f"Open specs/{esc(feature)}/{esc(SPEC)}</a>")
    return (f'<div class="card folded" id="passage" data-shape="{esc(shape)}"><h2>{esc(name)}'
            f'<button type="button" class="install" data-steps>Show every step</button></h2>'
            f'<div class="passage" role="list" style="{esc(wide)}">{strip}</div>'
            f'<div class="next">{box(found, said, button, line(held, form), held)}</div></div>')


def model_card(xml: str, note: str, viewer_fault: str, said: str = "") -> str:
    if not xml:
        return f'<div class="card"><h2>The model</h2><p class="empty">{esc(note)}</p></div>'
    # The controls are the board's, not the viewer's toolbar: the viewer's offers zoom in, out and fit, and a
    # timeline that grows sideways forever wants to be dragged, wheeled and nudged as well.
    dial = "".join(f'<button type="button" data-model-do="{what}" title="{esc(hint)}">{esc(label)}</button>'
                   for what, label, hint in MODEL_CONTROLS)
    bar = ('<div class="bar"><b>model.drawio</b><span>· read-only · each slice\'s caption is stroked by where it '
           f'stands</span><span class="sp"></span><span class="model-dial">{dial}</span></div>')
    # The viewer is given the canvas once its script has loaded; until then, and on a machine the script
    # never reaches, the words inside it are what a person sees.
    body = (f'<p class="empty">{esc(viewer_fault)}</p>' if viewer_fault else
            f'<div class="canvas" id="model-canvas" data-model="{esc(viewer_config(xml))}"><p class="empty">Drawing '
            f"the model with draw.io's viewer — fetched once from viewer.diagrams.net the first time, kept after. "
            f'Where that never arrives, docs/event-model/model.drawio opens in draw.io.</p></div>'
            f'<p class="hint">Drag to pan, wheel to zoom, arrows nudge; ⤢ opens it full screen.</p>')
    warn = f'<p class="empty">{esc(note)}</p>' if note else ""
    stale = ('<p class="empty stale" hidden>A slice has moved since this was drawn, so its stroke is out of date '
             '\u00b7 <button type="button" class="install" data-model-redraw>Redraw</button></p>')
    return (f'<div class="card" data-model-said="{esc(said)}"><h2>The model</h2>{warn}{stale}'
            f'<div class="viewer">{bar}{body}</div></div>')


def model_said(rows: list[dict[str, str]]) -> str:
    """What the model's strokes are drawn from: each slice's state, as the poll compares it."""
    return signature(json.dumps(states_of(rows), sort_keys=True))


def feedback_points_card(points: list[dict]) -> str:
    """The next three feedback points: the observables a person is asked to look at first, by what delaying
    their judgement would cost, each with the decisions it would let them test. From the project's own
    `clearance.py --feedback`, so the number here is the number a captain's split would argue with."""
    if not points:
        return ""
    items = []
    for row in points:
        sources = (row.get("uncertainty") or {}).get("sources") or []
        said = "; ".join(str(one).split(" — ", 1)[0] for one in sources[:3])
        reach = (row.get("blast_radius") or {}).get("score", 0)
        cost = (row.get("cost_to_surface") or {}).get("score", 0)
        actor = f" for {esc(str(row['actor']))}" if row.get("actor") else ""
        score = row.get("score") or 0
        items.append(f'<li><span class="sid">{esc(str(row.get("slice", "")))}</span>'
                     f'<b>{esc(str(row.get("pattern", "")))}{actor}</b> · score {esc(f"{score:g}")}'
                     f' · {esc(str(reach))} unmerged slice{"s" if reach != 1 else ""} build on its marks · '
                     f'{esc(f"{cost:g}")} to surface'
                     + (f'<div class="empty">would test {esc(said)}</div>' if said else "") + "</li>")
    return ('<div class="card" id="feedback-points"><h2>Next feedback points</h2><p class="empty">What a person '
            "could judge next, by what delaying the judgement would cost. From `clearance.py --feedback`; the split "
            f'proposes its order from the same ranking.</p><ul class="new">{"".join(items)}</ul></div>')


#: The switch over the work: the columns, or a line a slice.
VIEWS = ('<div class="views" role="group" aria-label="How the work is shown"><button type="button" '
         'data-view-pick="cards">Cards</button><button type="button" data-view-pick="compact">Compact</button></div>')


def column_of(row: dict[str, str], waiting: set[str] | None) -> str:
    """Which column a slice stands in. *Waiting on you* is exactly the slices the one list names
    (`on_you.waiting`), so the column and the strip above it cannot disagree about who is held."""
    if waiting is None:
        return row["state"]
    if row["slice"] in waiting:
        return "waiting"
    return "queued" if row["state"] == "waiting" else row["state"]


def work_card(rows: list[dict[str, str]], fault: str, waiting: set[str] | None = None) -> str:
    if fault:
        return f'<div class="card" id="work"><h2>The work</h2><p class="empty">{esc(fault)}</p></div>'
    if not rows:
        return ('<div class="card" id="work"><h2>The work</h2><p class="empty">No slices yet: the chart and the '
                "split are where they come from.</p></div>")
    columns = ""
    for state in COLUMNS:
        held = [row for row in rows if column_of(row, waiting) == state]
        cards = "".join(slice_html(row) for row in held) or '<p class="empty">none</p>'
        columns += (f'<div class="col {esc(state)}" id="col-{esc(state)}"><h3>{esc(TITLES[state])} · {len(held)}'
                    f"</h3>{cards}</div>")
    return (f'<div class="card" id="work"><div class="work-head"><h2>The work</h2>{VIEWS}</div>'
            f'<div class="columns">{columns}</div>{compact_html(rows)}</div>')


def signature(drawn: str) -> str:
    """What a band is compared by: its words. The poll swaps a band when it says something it did not."""
    return hashlib.sha1(drawn.encode("utf-8")).hexdigest()[:16]


def band(name: str, drawn: str, more: str = "") -> str:
    """A band of the page the poll keeps current: a holder that stays, and the drawing inside it that goes."""
    return f'<div data-band="{esc(name)}" data-said="{signature(drawn)}"{more}>{drawn}</div>'


def page(root: Path, found: list[Stage], rows: list[dict[str, str]], fault: str, xml: str, note: str,
         viewer_fault: str, made: dict | None, launchable: bool, fleet: dict | None = None,
         config: dict | None = None, mocks: list[dict[str, str]] | None = None, castable: bool = False,
         stoppable: bool = False, feature: str = "", drawable: bool = False, shape: str = "",
         ideas: list | None = None, shots: list[dict[str, str]] | None = None, app: str = "",
         modelable: bool = False, trying: str = "", strip: str = "", feedback: str = "",
         decisions: tuple[str, int] = ("", 0), points: list[dict] | None = None, adopting: str = "",
         dates: str = "", draftable: bool = False, machinery: str = "", streams: str = "", reading: str = "",
         waiting: dict | None = None, captains: str = "", stage: dict | None = None, trunk: str = "",
         locked: str = "", unlocking: str = "", scoped: Scoped | None = None, update: str = "") -> str:
    """The window. `strip` is Needs a look, `machinery` the Fleet tab and `streams` what the streams asked,
    each a band the poll keeps current; `waiting` is the one list, whose slices the column draws; `stage` is
    the stage with a tab of its own running now, which that tab says (`storyboard_card.live`). `scoped` is
    the feature in view and the rail, on a project with more than one (`feature_scope`)."""
    now = current(found)
    # An adopted repository walks its own steps until its first specification, and the strip a generated
    # project has would name a stage it is not on: the adoption's card stands where the strip does.
    sub = ("adopting" if adopting else f"now: {now.title.lower()}" if now else "complete") \
        + (f" · {fleet_sub(fleet)}" if fleet else "")
    # The storyboard's verdict comes before the model, so while it waits the chip saying to model next is the
    # wrong instruction: it stood beside a storyboard nobody had approved and was the only next step shown.
    verdict_due = any(one.key == "storyboard" and one.state == "waiting" for one in found)
    model_next = not verdict_due and any(one.key == "model" and one.state == "todo" for one in found)
    # A drawing that ended well has not finished what it is for while its storyboard waits: the card said
    # `done`, and a person read the stage as over and the board as stuck.
    waits = verdict_due and made is not None and made.get("step") == "surfaces"
    landed = fitting_card(made, "Adopted" if adopting else "Made", waits) if made else ""
    # Past it, the strategy's checkpoint stands above the strip, never in its place.
    named = scoped.scope if scoped and scoped.scope != "all" else root.resolve().name
    where = adopting or dates + passage_card(named, found, launchable, model_next, castable, stoppable,
                                     feature, drawable, shape, modelable, draftable, held_for(found, locked),
                                     unlocking if held_for(found, locked) else "")
    taken = {shot["feature"] for shot in (shots or [])}
    # A feature's mock-ups move next to its screenshots. One that has no screenshot yet stays where it was.
    left = [row for row in (mocks or []) if row["feature"] not in taken]
    listed = waiting or {}
    held = set(listed.get("slices") or []) if waiting is not None else None
    # What waits on a person first: it sat under ninety-six done slices, eighteen thousand pixels down.
    # And above the tabs altogether, under the strip: what a person is asked is the first thing on the page,
    # not a tab away. The agents who ask are in the column beside it, and whoever is opened, on the right.
    work = (band("look", strip) + band("points", feedback_points_card(points or []))
            + (scoped.work if scoped and scoped.work
               else band("work", work_card(rows, fault, held), ' data-view="cards"')))
    # The board first: on most days nothing is asked, and what a person came to see is the work moving. What
    # is asked has the tab beside it, with the count the strip has; what is only to be read, the one after.
    unread = re.search(r'data-count="(\d+)"', reading)
    asks = streams.count('class="ask-card')  # what the tab lists, which is not everything the strip counts
    tabs = [("work", "Board", work),
            ("needs", f'Needs you<span class="count"{"" if asks else " hidden"}>{asks or ""}</span>',
             band("streams", streams) + '<p class="empty none-here">Nothing is waiting on you.</p>'),
            ("read", f'To read<span class="count quiet"{"" if unread else " hidden"}>'
                     f'{unread.group(1) if unread else ""}</span>',
             band("reading", reading) + '<p class="empty none-here">Nothing to read.</p>'),
            ("try", "Try it & feedback" if trying else "Feedback", f"{trying}{feedback}"),
            ("screens", f"Screens{marker('surfaces', stage)}", screens_card(shots or [], mocks or [],
                                                                       "" if trying else app)
             + screens_band(root, left, stage)),
            ("model", f"Model{marker('model', stage)}",
             (placeholder("model", stage) if stage and stage.get("running") == "model" else "")
             + (model_card(xml, note, viewer_fault, model_said(rows)) if xml or note or viewer_fault else "")),
            ("fleet", "Fleet", machinery),
            ("decisions", f'Decisions<span class="count" data-decisions-unread{"" if decisions[1] else " hidden"}>'
                          f"{decisions[1]} to review</span>", decisions[0]),
            ("next", "Next features", next_features(root, ideas or [])),
            ("project", "Project", project_card(root))]
    # The bar leads the page and its tabs follow what stands on every one of them: under the strip it was a
    # window's height down, and nobody could change tab without scrolling to it first.
    bar, cut, panels = tabs_html(scoped.tabs(tabs) if scoped else tabs).partition("</nav>")
    inner = (f"{bar}{cut}{update}{where}{band('trunk', trunk)}<div id=\"session-home\" hidden>{landed}</div>"
             f"{'' if adopting else band('expect', expect_card(found))}{band('head', scoped.head) if scoped else ''}"
             f"{panels}{scoped.outside if scoped else ''}{console_card()}"
             f"{agent_panel()}")
    body = (f"<style>{STYLE}{TRY_STYLE if trying else ''}{FEEDBACK_STYLE if feedback else ''}"
            f"{DECISIONS_STYLE if decisions[0] or scoped else ''}{LIVE_STYLE}{SLICE_STYLE}{FILM_STYLE}{FLEET_STYLE}"
            f"{MACHINERY_STYLE}{CAPTAINS_STYLE}{STORYBOARD_STYLE}{TRUNK_STYLE}{INTAKE_STYLE}{LOCK_STYLE}{TURN_STYLE}"
            f"{INBOX_STYLE}{LISTS_STYLE}{HALT_STYLE}{PLANNER_STYLE}{LAYOUT_STYLE}{UPDATE_STYLE if update else ''}"
            f"{SCOPE_STYLE + scoped.style if scoped else ''}</style>"
            + f'<div class="board-shell"><aside class="board-side">{band("rail", scoped.rail) if scoped else ""}'
              f"{session_row(made)}"
              f'{band("captains", captains)}</aside><div class="feature-main">{inner}</div></div>')
    script = (SCOPE_SCRIPT + scoped.script if scoped else "") + SCRIPT + LOCK_SCRIPT + TURN_SCRIPT + INBOX_SCRIPT \
        + FILM_SCRIPT + CAPTAINS_SCRIPT + STORYBOARD_SCRIPT \
        + (TRY_SCRIPT if trying else "") + HALT_SCRIPT + LAYOUT_SCRIPT \
        + (FEEDBACK_SCRIPT if feedback else "") + (DECISIONS_SCRIPT if decisions[0] or scoped else "") + INTAKE_SCRIPT \
        + REMOVAL_SCRIPT + (UPDATE_SCRIPT if update else "") \
        + ("" if viewer_fault or not xml else "\n")
    # Named for the project rather than "Voyage": this is a window of its own now, and what a person
    # picks it out by — in the dock, in a window switcher, across two runs open at once — is its title.
    page_html = document(f"Voyage \u00b7 {root.resolve().name}", sub, body, script, now="/voyage")
    if xml and not viewer_fault:
        page_html = page_html.replace(
            "</body>", f'<script src="/drawio-viewer.js"></script><script>{MODEL_SCRIPT}</script></body>', 1)
    return page_html


def tabs_html(tabs: list[tuple[str, str, str]]) -> str:
    """The bands below the strip, one tab each, leaving out a band with nothing in it. The first is shown
    until the page's script says which one this person had open."""
    kept = [(key, face, body) for key, face, body in tabs if body.strip()]
    if not kept:
        return ""
    bar = "".join(f'<button type="button" role="tab" data-tab="{key}" aria-selected="{str(n == 0).lower()}">'
                  f"{face}</button>" for n, (key, face, _) in enumerate(kept))
    panels = "".join(f'<section class="tab" data-tab="{key}" role="tabpanel"{" hidden" if n else ""}>{body}</section>'
                     for n, (key, _, body) in enumerate(kept))
    return f'<nav class="tabs" role="tablist">{bar}</nav>{panels}'


def now_said(found: list[Stage]) -> str:
    """The one sentence about where the project is and what moves it, as the strip, the poll and the
    landing all say it."""
    now = current(found)
    said = (f"Now: {now.title.lower()} — {now.detail}. Next: {now.next}.{meanwhile(found, now)}" if now
            else "Every stage is done: the voyage is complete.")
    spec = next((one for one in found if one.key == "specification" and "waiting:" in one.detail), None)
    if spec and (now is None or now.key != "specification"):
        said += f" {spec.detail[spec.detail.index('waiting:'):]}."
    return said


def payload(found: list[Stage], launchable: bool, moving: bool, castable: bool = False,
            stoppable: bool = False, drawable: bool = False, shape: str = "", modelable: bool = False,
            waiting: dict | None = None, draftable: bool = False, writing: bool = False, held: str = "") -> str:
    return json.dumps({"stages": stage_payload(found), "launchable": launchable, "moving": moving,
                       "held": held_for(found, held), "turn": turn(found, held_for(found, held)),
                       "castable": castable, "stoppable": stoppable, "drawable": drawable, "modelable": modelable,
                       "draftable": draftable, "writing": writing,
                       "shape": shape, "now": now_said(found),
                       "waiting": waiting or {"count": 0, "text": "", "href": ""}})
