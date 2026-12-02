"""Close feature, Reopen and Clear on a feature's window: the buttons, the dialog, and the routes they post to.

The dialog lists what the built feature owes, grouped by kind, each with its outcome chosen from the default
(`feature_closed.choices`) and a reason where it is written off — *predates gates* already filled in for a
capability built before gating existed, so closing such a feature is one press with the list in view. Above
the confirm it says what clearing will receipt. The confirm stays disabled while any item says *Fix before
closing* or *Review now*: the feature stays Built. The dialog sits outside every band, as the decision
filters do, so the poll never repaints a choice half made.
"""
from __future__ import annotations

import json
from typing import Any

from .board_read import fold
from .capability_rows import rows as capability_rows
from .carried_over import items, write_off
from .decision_log import decisions
from .feature_closed import HOLDING, SAID, WRITTEN_OFF, choices, clear, close, default, reopen
from .feature_fold import KINDS, Feature, careen_rows
from .page_shell import esc

TEXT = "text/plain; charset=utf-8"
#: Each kind's heading in the dialog.
HEADINGS = {"held": "Holding work up", "gates": "Capabilities owed their gates", "blocker": "Release blockers",
            "demo": "Demos not accepted", "careen": "Careen rows", "decisions": "Decisions nobody has read",
            "unknown": "What this project cannot say yet"}

STYLE = """
.feature-dialog{max-width:760px;width:calc(100% - 32px);border:1px solid var(--rule);border-radius:10px;
  background:var(--paper);color:var(--ink);padding:16px 18px}
.feature-dialog::backdrop{background:rgba(0,0,0,.35)}
.feature-dialog h2{margin:0 0 6px;font-size:1.05rem}.feature-dialog h3{font-size:.82rem;margin:14px 0 4px}
.feature-dialog ul{list-style:none;padding:0;margin:0;display:grid;gap:6px}
.feature-dialog li{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:.86rem}
.feature-dialog li .what{flex:1 1 280px}
.feature-dialog .reason{font:inherit;font-size:.82rem;min-width:160px}
.feature-dialog .actions{display:flex;gap:8px;margin-top:14px}
.feature-dialog .holds{color:var(--critical);font-size:.82rem}
"""

#: Opening and closing the dialogs, the reason box beside a write-off, the confirm held while anything holds,
#: and each POST; the page reloads on the answer.
SCRIPT = """
(function(){
  const post = async (where, body) => {
    const answer = await fetch(where, {method: 'POST', headers: {'Content-Type': 'application/json'},
                                       body: JSON.stringify(body)});
    if (answer.ok) location.reload(); else alert(await answer.text());
  };
  const holding = new Set(__HOLDING__);
  const check = dialog => {
    const picks = [...dialog.querySelectorAll('select[data-owed]')];
    picks.forEach(pick => {
      const reason = dialog.querySelector('[data-reason="' + CSS.escape(pick.dataset.owed) + '"]');
      if (reason) reason.hidden = pick.value !== 'written-off';
    });
    const held = picks.filter(pick => holding.has(pick.value)).length;
    const confirm = dialog.querySelector('[data-close-confirm]');
    if (confirm) confirm.disabled = held > 0;
    const said = dialog.querySelector('.holds');
    if (said) said.textContent = held ? held + ' held: the feature stays Built until each is fixed or reviewed' : '';
  };
  document.addEventListener('change', event => {
    const dialog = event.target.closest('dialog.feature-dialog');
    if (dialog) check(dialog);
    const pick = event.target.closest('select[data-owed]');
    if (pick && pick.value === 'review') { dialog.close(); location.hash = '#tab-decisions'; }
  });
  document.addEventListener('click', event => {
    const open = event.target.closest('[data-close-open]') ? 'close-feature'
      : event.target.closest('[data-carried-open]') ? 'carried-over' : '';
    const dialog = open && document.getElementById(open);
    if (dialog) { dialog.showModal(); check(dialog); return; }
    if (event.target.closest('[data-dialog-close]')) { event.target.closest('dialog').close(); return; }
    const confirm = event.target.closest('[data-close-confirm]');
    if (confirm) {
      const outcomes = {};
      confirm.closest('dialog').querySelectorAll('select[data-owed]').forEach(pick => {
        const reason = confirm.closest('dialog').querySelector('[data-reason="' + CSS.escape(pick.dataset.owed) + '"]');
        outcomes[pick.dataset.owed] = {outcome: pick.value, reason: reason ? reason.value : ''};
      });
      confirm.disabled = true;
      post('/feature/close', {feature: confirm.dataset.closeConfirm, outcomes})
        .finally(() => { confirm.disabled = false; });
    }
    for (const [attribute, where] of [['featureReopen', '/feature/reopen'], ['featureClear', '/feature/clear']]) {
      const button = event.target.closest('[data-' + attribute.replace(/[A-Z]/g, c => '-' + c.toLowerCase()) + ']');
      if (button) { button.disabled = true; post(where, {feature: button.dataset[attribute]}); }
    }
    // Start a feature from the ticked items: the ingest form, its brief written from them and their keys kept
    // for the capture; whether it is a new feature or more work for one stays the person's choice there.
    if (event.target.closest('[data-carried-start]')) {
      const picked = [...document.querySelectorAll('[data-carried-pick]:checked')];
      const box = document.getElementById('handover-said'), keys = document.querySelector('[data-carries]');
      if (!picked.length || !box) { alert('Tick what the feature should close first.'); return; }
      box.value = 'Close what earlier features carried over:\\n' + picked.map(one =>
        '- ' + one.dataset.what + ' (from ' + one.dataset.from + ')').join('\\n');
      if (keys) keys.value = JSON.stringify(picked.map(one => one.value));
      event.target.closest('dialog').close();
      location.hash = '#tab-next';
      box.focus();
      return;
    }
    const off = event.target.closest('[data-carried-off]');
    if (off) {
      const reason = document.querySelector('[data-carried-reason="' + CSS.escape(off.dataset.carriedOff) + '"]');
      post('/carried/write-off', {key: off.dataset.carriedOff, reason: reason ? reason.value : ''});
    }
  });
})();
""".replace("__HOLDING__", json.dumps(list(HOLDING)))


def actions_html(feature: Feature) -> str:
    """The buttons on a feature's head: Close feature once it is built and owes something, Clear once it is
    finished with nothing owed and nothing cleared, and Reopen while a close record stands."""
    name = esc(feature.name)
    if feature.state == "built":
        return '<button type="button" data-close-open>Close feature</button>'
    found = ""
    if feature.finished and not feature.owed and not feature.closed and feature.slices:
        found += f'<button type="button" class="quiet-button" data-feature-clear="{name}">Clear</button>'
    if feature.closed and not feature.reopened:
        found += f'<button type="button" class="quiet-button" data-feature-reopen="{name}">Reopen</button>'
    return found


def item_html(owed: Any, before: dict | None) -> str:
    picked, reason = default(owed, before)
    options = "".join(f'<option value="{esc(one)}"{" selected" if one == picked else ""}>{esc(SAID[one])}</option>'
                      for one in choices(owed))
    box = (f'<input type="text" class="reason" data-reason="{esc(owed.key)}" value="{esc(reason)}" '
           f'placeholder="why it is written off"{"" if picked == WRITTEN_OFF else " hidden"}>'
           if WRITTEN_OFF in choices(owed) else "")
    return (f'<li><span class="what">{esc(owed.what)}</span><select data-owed="{esc(owed.key)}" '
            f'aria-label="What happens to it">{options}</select>{box}</li>')


def dialog_html(feature: Feature, due: dict) -> str:
    """The close dialog for a built feature, or nothing for one that is not."""
    if feature.state != "built":
        return ""
    before = feature.closed or None
    groups = ""
    for kind in [*KINDS, "unknown"]:
        mine = [one for one in feature.owed if one.kind == kind]
        if mine:
            listed = "".join(item_html(one, before) for one in mine)
            groups += f"<h3>{esc(HEADINGS[kind])} · {len(mine)}</h3><ul>{listed}</ul>"
    said = (f"Closing clears it: a read receipt for {len(due['decisions'])} decision"
            f"{'s' if len(due['decisions']) != 1 else ''} taken with high confidence and {len(due['notes'])} note"
            f"{'s' if len(due['notes']) != 1 else ''} about its slices. A receipt cannot be taken back; parks, "
            "questions and anything a gate reads are left as they are.")
    return (f'<dialog id="close-feature" class="feature-dialog"><h2>Close {esc(feature.name)}</h2>'
            f'<p class="empty">Every slice is done. Say what happens to each thing it still owes.</p>{groups}'
            f'<p class="empty">{esc(said)}</p><p class="holds" role="status"></p><div class="actions">'
            f'<button type="button" data-close-confirm="{esc(feature.name)}">Close feature</button>'
            '<button type="button" class="quiet-button" data-dialog-close>Not now</button></div></dialog>')


def route_post(board: Any, where: str, held: dict) -> bool:
    """`/feature/close`, `/feature/clear`, `/feature/reopen` and `/carried/write-off`, or `False`."""
    if where not in ("/feature/close", "/feature/clear", "/feature/reopen", "/carried/write-off"):
        return False
    root = board.root
    try:
        if where == "/carried/write-off":
            said = write_off(root, str(held.get("key") or ""), str(held.get("reason") or ""))
        elif where == "/feature/reopen":
            said = reopen(root, str(held.get("feature") or ""))
        else:
            read = fold(root)
            feature = next((one for one in read.features if one.name == str(held.get("feature") or "")), None)
            if feature is None:
                raise ValueError(f"this project has no feature called {held.get('feature')!r}")
            inbox, found = list(read.fleet.get("inbox") or []), decisions(root)
            given = held.get("outcomes")
            picked = {str(key): value for key, value in given.items() if isinstance(value, dict)} \
                if isinstance(given, dict) else {}
            said = (close(root, feature, picked, found, inbox) if where == "/feature/close"
                    else clear(root, feature, found, inbox))
        board.send(200, said, TEXT)
    except (ValueError, OSError) as refused:
        board.send(400, str(refused) or type(refused).__name__, TEXT)
    return True


def carried(root: Any, fleet: dict) -> list:
    """The Carried over list as it stands, against the sources the board read this time."""
    return items(root, capability_rows(fleet.get("capabilities") or {}), {row["key"] for row in careen_rows(root)})


def clear_finished(root: Any) -> str:
    """*Before it starts: Clear finished features*, on the ingest form: Clear each feature finished with nothing
    owed and not yet cleared. A feature that owes something is closed with its own dialog, never here."""
    read = fold(root)
    due = [one for one in read.features if one.finished and not one.owed and not one.closed and one.slices]
    found, inbox = decisions(root), list(read.fleet.get("inbox") or [])
    return "; ".join(clear(root, one, found, inbox) for one in due) or "no finished feature waited to be cleared"
