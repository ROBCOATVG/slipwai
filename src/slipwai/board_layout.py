"""How the Voyage is laid out around who asks: the agents' column, the folded strip, the board's own session.

The board listed everything in one column: the strip with every step's evidence, the board's own session as a
terminal's log, what waited on a person, the captains, then the tabs. One project's owner scrolled past all of
it to reach a question. The layout now is three things side by side (`voyage_page.page`): the agents down the
left, the board in the middle with the work first, and whoever is opened on the right (`agent_view`).

What is here is what that layout adds to the page:

- **The column** (`STYLE`): the feature rail where a project has several, the board's own session, then every
  agent (`captains_strip`), sticky beside the board and stacked above it on a narrow screen.
- **The strip folds** (`SCRIPT`): its dots and names until *Show every step* is pressed, remembered in the
  browser. The steps are read once; the work is read every day.
- **The board's own session is an agent** (`session_row`): the stage this board is running or last ran. Its
  card waits in a hidden holder and is moved into the agent view when it is opened, where its turns are drawn
  as a conversation's are (`bridge_page`).
"""
from __future__ import annotations

from .page_shell import esc

STYLE = """
.board-shell{display:grid;grid-template-columns:minmax(200px,250px) minmax(0,1fr);gap:18px;align-items:start}
.board-shell>.feature-main{min-width:0}
.board-side{display:grid;gap:14px;position:sticky;top:12px;max-height:calc(100vh - 24px);overflow:auto}
.board-side .rail{position:static}
.board-side #captains{margin-top:0}.board-side #captains .row{flex-direction:column}
.board-side #captains .cap,.board-side #captains .row>details,.board-side #captains .row>button{flex:0 0 auto}
@media (max-width:900px){.board-shell{grid-template-columns:1fr}.board-side{position:static;max-height:none}}
.side-agent{font:inherit;text-align:left;cursor:pointer;display:grid;gap:2px;width:100%;padding:8px 12px;
  border-radius:8px;border:1px solid var(--rule);background:var(--paper);color:inherit}
.side-agent:hover,.side-agent.new{border-color:var(--teal)}.side-agent.new{box-shadow:inset 3px 0 0 var(--teal)}
.side-agent b{font-weight:600;font-size:.88rem}.side-agent span{font-size:.8rem;color:var(--ink-2)}
#passage h2{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
#passage.folded .stage small,#passage.folded .stage .ev,#passage.folded~[data-band="expect"]{display:none}
#passage.folded .stage .dot{width:20px;height:20px;border-width:2px;font-size:.62rem}
#passage.folded .passage::before{top:15px}#passage.folded .stage b{font-size:.76rem}
[data-band]:not(:empty)+.none-here{display:none}
.tabs .count.quiet{background:var(--rule-2);color:var(--ink-3)}
"""

SCRIPT = """
// The step strip, folded to its dots and names until asked for: the steps are read once, the work every day.
(function(){
  const card = document.getElementById('passage'), press = card && card.querySelector('[data-steps]');
  if (!press) return;
  const set = open => { card.classList.toggle('folded', !open);
    press.textContent = open ? 'Fold the steps' : 'Show every step';
    try { localStorage.setItem('voyage-steps', open ? '1' : ''); } catch (fault) {} };
  let was = false;
  try { was = !!localStorage.getItem('voyage-steps'); } catch (fault) {}
  set(was);
  press.addEventListener('click', () => set(card.classList.contains('folded')));
})();
"""


def session_row(made: dict | None) -> str:
    """The board's own session as an agent in the column: the stage this board is running or last ran — a
    draft, a drawing, a plan, the build continued. Its card was a terminal's log in the middle of the page;
    it is opened in the agent view like any other agent now, and says here only what it is doing."""
    if not made:
        return ""
    step = str(made.get("step") or "a stage")
    said = (f"{step} · running" if not made.get("done") else f"{step} · stopped" if made.get("code")
            else f"{step} · finished")
    return (f'<button type="button" class="side-agent{"" if made.get("done") else " new"}" data-agent-session>'
            f"<b>Board session</b><span>{esc(said)}</span></button>")
