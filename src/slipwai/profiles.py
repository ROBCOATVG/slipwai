"""Which model each profile of a project runs on: the default, and the ones `.specify/models.json` gives a stage.

A stage names a profile — `strong`, `fast`, `decide`, `review` — and the Models tab could change which. What a profile
runs on was a command typed in an agent, so a project whose `fast` had no model said `null` and a person had nowhere
to put one. Written by the project's own scripts, as everything on that tab is.
"""
from __future__ import annotations

import json
from pathlib import Path

from .harness import from_spec_kit, name_of, row_of
from .project.stage_models import HOST
from .who_builds import CONFIG, MODEL, models, project_model

MODELS_CONFIG = ".specify/models.json"
#: The key the default model is addressed by on the tab; a profile's is `<agent>.<profile>`, as `models.py` takes it.
DEFAULT_MODEL = MODEL
SAME = "Same as the default model"
OWN = "The agent's own choice"
#: What each profile is for, in the order a person reads them; one a project added follows, by its name.
FOR = {"strong": "decides: the specification, the storyboard, the model, the plan",
       "fast": "writes and tests the code, and walks the demos",
       "decide": "answers a product question when nobody is at the wheel",
       "review": "reads what was written before it merges"}


def agent_of(root: Path) -> str:
    """The agent this project's `./init` was run for, or `""` before it was."""
    recorded = from_spec_kit(root)
    return str(recorded.harness or "") if recorded is not None else ""


def table(root: Path, agent: str) -> dict[str, str | None]:
    """What each profile maps to for one agent, or nothing where the project has no such table."""
    try:
        found = json.loads((root / MODELS_CONFIG).read_text(encoding="utf-8"))["roles"][agent]
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    return {str(key): value for key, value in found.items()} if isinstance(found, dict) else {}


def rows(root: Path) -> list[tuple[str, str, str, dict[str, str]]]:
    """Each row of the tab: its key, what it is, the value it is on, and every value it takes with its name. None
    before `./init`, or for an agent no model of which is known here: there is nothing to offer."""
    agent = agent_of(root)
    offered = models(agent) if agent else {}
    if not offered:
        return []
    now = project_model(root, agent)
    found = []
    if (root / CONFIG).is_file():
        found.append((DEFAULT_MODEL, f"Default model, on {name_of(agent)}", now or "null",
                      {**({} if now else {"null": OWN}), **offered}))
    if not isinstance(row_of(agent).get("subagentModel"), dict):
        return found  # this agent runs every stage on the one model
    mapped = table(root, agent)
    for name in [*(one for one in FOR if one in mapped), *(one for one in mapped if one not in FOR)]:
        value = mapped[name] or HOST  # with none of its own it runs on the default, which is what `host` says
        found.append((f"{agent}.{name}", f"{name.capitalize()}: {FOR[name]}" if name in FOR else name, value,
                      {HOST: SAME, **offered, **({} if value in {HOST, *offered} else {value: value})}))
    return found
