"""The Voyage's Update card and its routes: what `project_update.py` reads off the repository, shown, and each
press sent back to it. A card per state, in the board's own colours: brass while it is offered, teal while it
runs, red where it stopped, blue while the agent's work waits to be checked, green once it is done."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .app_version import recorded
from .assets import VERSION
from .init_run import Fitting
from .page_shell import esc
from .project_update import (
    RUNNING,
    back,
    catch_up,
    caught,
    changes,
    commit_and_start,
    git,
    head,
    held,
    keep,
    kept,
    phase,
    push,
    put_away,
    resolution,
    resolve,
    running,
    start,
    uncommitted,
    unmerged,
)
from .versions import base


def button(action: str, words: str, kind: str = "go", off: str = "") -> str:
    style = {"go": "", "plain": ' style="background:var(--paper);color:var(--ink);border-color:var(--rule)"',
             "danger": ' style="background:var(--paper);color:var(--critical);border-color:var(--critical)"'}[kind]
    return (f'<button class="go" data-update="{action}"{style}{" disabled" if off else ""}>{esc(words)}</button>'
            + (f'<span class="empty">{esc(off)}</span>' if off else ""))


def plain(owed: str) -> str:
    """A change's catch-up line as the card says it: its first sentence, "`slipwai migrate` brings the new …" as
    "Brings the new …" (the card is that command), and each `name` set as code rather than in backticks."""
    first = owed.split(". ")[0].rstrip(".") + "."
    first = re.sub(r"^`slipwai migrate` (\w)", lambda found: found.group(1).upper(), first)
    return coded(first)


def coded(text: str) -> str:
    """`text` escaped, with each `name` in it set as code rather than in backticks."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(text))


def rows(pairs: list[tuple[str, str]], shown: bool = False) -> str:
    """A list's rows; `shown`: both columns are HTML already, which the offered list's are."""
    def html(text: str) -> str:
        return text if shown else esc(text)
    return "".join(f'<li><span>{html(left)}</span><span class="empty">{html(right)}</span></li>'
                   for left, right in pairs)


def card(root: Path, bench: Any = None) -> str:
    """The Voyage's card for the state the update is in; `""` where there is nothing to say."""
    state = phase(root)
    if not state:
        return ""
    record, was = kept(root), recorded(root)
    versions = f'<span class="mono">{esc(record.get("was") or was)} → {esc(VERSION)}</span>'
    if state == "offered":
        asking, more, partial = changes(was)
        refused = held(root, bench)
        listed = [(coded(claim), plain(owed)) for claim, owed in asking]
        so_far = f" (everything in {base(VERSION)} so far: some you may have already)" if partial else ""
        body = (f"<h2>This project was made by an older slipwai. Update it to pick up "
                f"{len(asking) or 'its'} change{'' if len(asking) == 1 else 's'} to its own files{esc(so_far)}.</h2>"
                "<p class=\"empty\">It works as it is. Updating brings the project's agent rules, scripts and "
                "infrastructure up to date in one commit on this machine. Nothing is pushed or deployed until you "
                "say so, and you can undo it until then.</p>"
                f'<ul class="update-list">{rows(listed, shown=True)}</ul>'
                + (f'<p class="empty">{more} more change{"" if more == 1 else "s"} came with the board itself and '
                   "need nothing from this project.</p>" if more else "")
                + (committable(root, bench) if refused and not held(root, bench, committing=True) else
                   f'<div class="update-do">{button("start", "Update this project", off=refused)}'
                   + ("" if refused else button("put-away", "Not now", "plain")
                      + '<span class="empty">About a minute. The fleet stays stopped while it runs.</span>')
                   + "</div>"))
        return frame("Update available", "lacking", versions, body)
    if state in ("updating", "resolving", "catching-up"):
        lines = (running(root) or Fitting(root)).said()["lines"][-8:]
        title = {"updating": "Updating", "resolving": "The agent is settling the conflicts",
                 "catching-up": "Catching up"}[state]
        return frame(title, "working", versions,
                     f"<h2>{esc(title)} to slipwai {esc(VERSION)}</h2>"
                     f'<pre class="said">{esc(chr(10).join(lines))}</pre>'
                     '<p class="empty">You can leave this page: Activity keeps the log, and the Voyage shows the '
                     "result when it's done.</p>")
    if state == "conflicts":
        files = unmerged(root)
        from .stage_session import launchable  # noqa: PLC0415
        agent = launchable(root) is not None
        return frame("Update stopped", "conflicted", versions,
                     f"<h2>{len(files)} file{'' if len(files) == 1 else 's'} {'was' if len(files) == 1 else 'were'} "
                     "changed both by this project and by the update, in the same places.</h2>"
                     "<p class=\"empty\">Nothing has been committed. The project is paused halfway through the "
                     "update, and the fleet can't start until this is settled one way or the other.</p>"
                     f'<ul class="update-list">{rows([(one, "") for one in files])}</ul><div class="update-do">'
                     + (button("resolve", "Have the agent resolve them") if agent else "")
                     + button("cancel", "Cancel the update", "plain") + "</div>"
                     + ('<p class="empty">The agent keeps what this project meant and takes slipwai\'s mechanics. '
                        "You see every file before anything is committed.</p>" if agent else ""))
    if state == "review":
        changed = git(root, "diff", "--name-only", "HEAD").stdout.split()
        said = resolution(root) or [f"{one}: settled" for one in changed]
        return frame("Resolved by the agent, waiting for you", "paused", versions,
                     "<h2>The agent settled every file. Check them, then keep the update or cancel it.</h2>"
                     f'<ul class="update-list">{rows([(one, "") for one in said])}</ul><div class="update-do">'
                     + button("keep", "Keep the update") + '<a class="update-link" href="/update/diff">See every '
                     "file in full</a>" + button("cancel", "Cancel the update", "danger") + "</div>"
                     '<p class="empty">Keep the update commits it on this machine; it is pushed only when you say.</p>')
    if state == "updated":
        return updated(root, bench)
    fitting = RUNNING.get(root.resolve())
    lines = fitting.said()["lines"][-6:] if fitting is not None else []
    return frame("The update didn't finish", "conflicted", versions,
                 "<h2>Nothing was changed.</h2>"
                 f'<pre class="said">{esc(chr(10).join(lines))}</pre><div class="update-do">'
                 + button("undo", "Clear this and offer it again", "plain") + "</div>")


def updated(root: Path, bench: Any = None) -> str:
    """Updated, not pushed: what catch-up found, and Push held until it has run and passed."""
    found = caught(root)
    result, lines = found if found is not None else ("", [])
    from .stage_session import launchable  # noqa: PLC0415
    agent = launchable(root) is not None
    said = {"passed": "Catch-up passed: nothing needed changing, and the project's checks pass.",
            "changed": "Catch-up changed what the update asked for, and the project's checks pass. "
                       "What it did is below, as a commit of its own.",
            "failing": "Catch-up finished, but something still fails. Push is held until it passes.",
            "": "Catch-up hasn't run on this update yet. It works through what the newer slipwai asks of this "
                "project's own code, and Push is held until it passes."}[result]
    off = "" if result in ("passed", "changed") else "Held until catch-up passes."
    again = ("" if result in ("passed", "changed") or not agent else
             button("catch-up", "Run catch-up" if not result else "Run catch-up again"))
    return frame("Updated", "good" if not off else "paused",
                 f'<span class="mono">now on {esc(VERSION)} · commit {esc(head(root)[:7])}, not pushed</span>',
                 f"<h2>{esc(root.name)} is up to date.</h2><p>{esc(said)}</p>"
                 + (f'<ul class="update-list">{rows([(one, "") for one in lines])}</ul>' if lines else "")
                 + ("" if agent or not off else '<p class="empty">This board cannot run the project\'s agent, so '
                    "run <code>/catch-up</code> in the project before pushing.</p>")
                 + '<p class="empty">The update is on this machine only. Pushing it changes the pipeline and the '
                 'infrastructure, so it starts a deploy.</p><div class="update-do">' + again
                 + button("push", "Push and deploy", off=off) + '<a class="update-link" href="/update/notes">Read '
                 "the catch-up notes</a>" + button("undo", "Undo the update", "danger") + "</div>"
                 "<p class=\"empty\">Not pushing now is fine: the update goes with the fleet's next push. Undo "
                 "stays here until it's pushed, and takes catch-up's changes back with it.</p>")


def committable(root: Path, bench: Any = None) -> str:
    """Held only by work nobody has committed: the files, and the press that commits them and updates."""
    files = uncommitted(root)
    shown = "".join(f"<li><code>{esc(one)}</code></li>" for one in files[:8])
    more = f'<li class="empty">and {len(files) - 8} more</li>' if len(files) > 8 else ""
    return (f'<p class="empty">{len(files)} file{"" if len(files) == 1 else "s"} here '
            f'{"has" if len(files) == 1 else "have"} changes nobody has committed yet, most likely what the last '
            "steps wrote. They're committed first, as work in progress, so Undo comes back to them and nothing "
            f'is lost.</p><ul class="update-files">{shown}{more}</ul><div class="update-do">'
            + button("commit-start", "Commit them and update") + button("put-away", "Not now", "plain") + "</div>")


def frame(eyebrow: str, tone: str, versions: str, body: str) -> str:
    return (f'<div class="card update {tone}" id="update-card" data-update-phase="{esc(tone)}">'
            f'<p class="update-eyebrow"><b>{esc(eyebrow)}</b> {versions}</p>{body}</div>')


STYLE = """
.card.update{display:grid;gap:12px}.card.update h2{font-size:1.1rem;line-height:1.35;margin:0}
.card.update.lacking{border-color:var(--brass)}.card.update.working{border-color:var(--teal)}
.card.update.conflicted{border-color:var(--critical)}.card.update.good{border-color:var(--good)}
.card.update.paused{border-color:var(--paused)}
.update-eyebrow{margin:0;display:flex;gap:10px;flex-wrap:wrap;font-size:.8rem}
.update.lacking .update-eyebrow b{color:var(--brass)}.update.working .update-eyebrow b{color:var(--teal)}
.update.conflicted .update-eyebrow b{color:var(--critical)}.update.good .update-eyebrow b{color:var(--good)}
.update.paused .update-eyebrow b{color:var(--paused)}
.update-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule-2)}
.update-list li{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,220px);gap:16px;padding:9px 0;
  border-bottom:1px solid var(--rule-2)}
.update-do{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.update-do button{min-height:40px}
.update-link{padding:0 6px}
.update-files{margin:0;padding-left:1.2em;display:grid;gap:2px;font-size:.85rem}
"""

#: A press posts to `/update/<action>` and reloads; while it runs, the card asks every two seconds whether its
#: state has moved, so the result shows without a reload by hand.
SCRIPT = """
document.addEventListener('click', async event => {
  const button = event.target.closest('[data-update]');
  if (!button || button.disabled) return;
  button.disabled = true;
  try {
    const answer = await fetch(`/update/${button.dataset.update}`,
                               {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'});
    if (!answer.ok) { alertLine(button, await answer.text()); button.disabled = false; return; }
  } catch (fault) { alertLine(button, fault.message); button.disabled = false; return; }
  location.reload();
});
function alertLine(button, words) {
  let line = button.parentElement.querySelector('.update-said');
  if (!line) {
    line = document.createElement('p');
    line.className = 'empty update-said';
    line.setAttribute('role', 'status');
    button.parentElement.after(line);
  }
  line.textContent = words;
}
(function watchUpdate() {
  const card = document.getElementById('update-card');
  if (!card || card.dataset.updatePhase !== 'working') return;
  setInterval(async () => {
    try {
      const now = await (await fetch('/update.json')).json();
      if (!['updating', 'resolving', 'catching-up'].includes(now.phase)) location.reload();
    }
    catch (fault) { /* the board restarting: the next tick asks again */ }
  }, 2000);
})();
"""


def notes_page(root: Path) -> str:
    try:
        text = (root / ".slipwai/run/catch-up.md").read_text(encoding="utf-8")
    except OSError:
        text = "No catch-up notes were written for this project."
    return f'<div class="card"><h2>Catch-up notes</h2><pre class="said">{esc(text)}</pre></div>'


def route_get(bridge: Any, where: str, query: str) -> bool:
    """`/update.json` (the card's state, for its poll), `/update/diff` and `/update/notes` (what it links to)."""
    if where == "/update.json":
        bridge.send(200, json.dumps({"phase": phase(bridge.root)}), "application/json; charset=utf-8")
        return True
    if where == "/update/diff":
        bridge.send(200, git(bridge.root, "diff", "HEAD").stdout or "nothing differs", "text/plain; charset=utf-8")
        return True
    if where == "/update/notes":
        from .page_shell import document  # noqa: PLC0415
        bridge.send(200, document("Catch-up notes", "", notes_page(bridge.root), "", now="/voyage"))
        return True
    return False


def route_post(bridge: Any, where: str, held_: dict) -> bool:
    """The card's presses: `/update/<start|commit-start|put-away|resolve|catch-up|cancel|keep|undo|push>`."""
    if not where.startswith("/update/"):
        return False
    action, root = where.removeprefix("/update/"), bridge.root
    lines = bridge.fitting.said()["lines"] if bridge.fitting else None
    try:
        if action in ("start", "commit-start", "resolve", "keep", "catch-up"):
            bridge.fitting = {"start": lambda: start(root, lines, bridge.bench),
                              "commit-start": lambda: commit_and_start(root, lines, bridge.bench),
                              "resolve": lambda: resolve(root, lines),
                              "keep": lambda: keep(root, lines),
                              "catch-up": lambda: catch_up(root, lines, bridge.bench)}[action]()
            said = {"start": "updating", "commit-start": "committed the work so far; updating",
                    "resolve": "settling the conflicts", "keep": "keeping the update",
                    "catch-up": "catching up"}[action]
        elif action in ("cancel", "undo"):
            said = back(root)
        elif action == "push":
            said = push(root)
        elif action == "put-away":
            said = put_away(root)
        else:
            bridge.send(404, "no such update action", "text/plain; charset=utf-8")
            return True
    except (ValueError, OSError) as refused:
        bridge.send(409, str(refused), "text/plain; charset=utf-8")
        return True
    bridge.send(200, said, "text/plain; charset=utf-8")
    return True
