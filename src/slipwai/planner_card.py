"""The planner on the board: feedback it could not turn into slices, said as a question, with *Plan it again*.

A piece of feedback a person confirms becomes an idea, and the carrier of more work (`more_work.py`) has it
modelled, charted and landed. Where trunk's gate refuses the chart three times it stops, and one project's
board then said only that a branch "was not landed", with a command to run. The reason was often not the
chart at all: trunk had been red, and the gate fails on a red trunk whatever is rebased onto it.

So each idea the carrier gave up on is asked about here, under the strip, by the planner: what the feedback
was, how many tries, what the gate said last, and one button. *Plan it again* gives the idea its tries
afresh — the carrier's own `--again` — and the merge agent's next pass carries it. The same thing can be
asked of the planner in words (`console_agents`).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

from .logs import run_dir
from .page_shell import esc
from .shell_environment import login_environment, project_python, with_tools

STYLE = """
#planner-asks{display:grid;gap:8px}#planner-asks h2,#planner-asks p{margin:0}
#planner-asks .row{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between}
#planner-asks .row>span{flex:1 1 20rem;min-width:0;overflow-wrap:anywhere;font-size:.92rem}
#planner-asks details{margin-top:2px}#planner-asks summary{cursor:pointer;color:var(--ink-3);font-size:.8rem}
#planner-asks details p{font-family:var(--mono);font-size:.76rem;color:var(--ink-2);white-space:pre-wrap}
"""
#: An idea's folder name, which is all `plan_again` ever passes to the script.
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,120}")


def stuck(root: Path) -> dict[str, dict[str, Any]]:
    """Each idea the carrier gave up on, by slug: what it last wrote of it, with why."""
    try:
        held = json.loads((run_dir(root) / "more-work.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {slug: said for slug, said in held.items()
            if isinstance(said, dict) and said.get("why")} if isinstance(held, dict) else {}


def title_of(root: Path, slug: str) -> str:
    """What the feedback was about, as its idea says it: the first sentence of the idea's brief."""
    for name in ("idea.md", "brief.md", "README.md"):
        try:
            text = (root / "docs/intake" / slug / name).read_text(encoding="utf-8")
        except OSError:
            continue
        for line in text.splitlines():
            said = line.strip().lstrip("#").strip()
            if said and not said.startswith("---"):
                return re.split(r"(?<=[.!?])\s", said)[0][:160]
    words = re.sub(r"-feedback(-\d+.*)?$", "", slug).replace("-", " ").strip()
    return f"{words[:1].upper()}{words[1:]}"


def branches(root: Path) -> set[str]:
    """The branches of ideas asked about here, which the list of refused landings then leaves to this card."""
    return {str(said.get("branch")) for said in stuck(root).values() if said.get("branch")}


def band(root: Path) -> str:
    """The planner's asks, one a stuck idea; nothing where it is stuck on none."""
    rows = ""
    for slug, said in sorted(stuck(root).items()):
        post = esc(json.dumps([["/planner/again", {"slug": slug}]]))
        rows += (f'<div class="row"><span><b>{esc(title_of(root, slug))}</b><br>I tried {int(said.get("tries") or 0)} '
                 f"times to turn this feedback into slices and the full check did not pass. Shall I plan it again?"
                 f'<details><summary>What the check said last</summary><p>{esc(str(said["why"])[:1200])}</p>'
                 f"</details></span><button type=\"button\" class=\"go\" data-w-primary=\"yes\" data-w-post='{post}'>"
                 f'Plan it again</button><button type="button" class="install" data-open-console="planner">'
                 f"Ask the planner</button></div>")
    if not rows:
        return ""
    return (f'<div class="card lacking" id="planner-asks" role="status"><h2>Planner · feedback that is not slices '
            f"yet</h2>{rows}</div>")


def plan_again(root: Path, slug: str) -> str:
    """Give one stuck idea its tries afresh, as the carrier's own `--again` does; `ValueError` where the idea
    is not one it gave up on, so nothing else can be handed to the script from the board."""
    if not SLUG.fullmatch(slug) or slug not in stuck(root):
        raise ValueError("that is not a piece of feedback the planner is stuck on")
    script = root / "scripts/agents/more_work.py"
    if not script.is_file():
        raise ValueError("this project has no planner to ask: run `slipwai migrate` in it first")
    # Under the project's own Python, as every script of its toolkit is run. The board's own interpreter is
    # the app's in a packaged build: handed the script, it read the path as one of its verbs and refused.
    done = subprocess.run([project_python(root), str(script), "--again", slug], cwd=root, capture_output=True,
                          text=True, check=False, timeout=60, env=with_tools(login_environment(os.environ)))
    if done.returncode:
        raise ValueError((done.stderr or done.stdout).strip().splitlines()[-1][:300] if (done.stderr or done.stdout)
                         else "the planner would not take it again")
    return f"{title_of(root, slug)} has its tries afresh: the merge agent's next pass plans it again"
