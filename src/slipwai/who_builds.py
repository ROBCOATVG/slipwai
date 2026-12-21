"""Which agent builds a project and on which model, asked on the page before it is made.

The board's Settings say what its own conversations run on, and a project started from here took that agent
without being asked and named no model at all. Both are asked here, with the Settings' answer picked, and the
answer is the project's alone: `./init` is run for the agent, and the model is `.specify/cruise.json`'s, which
every session the project starts is put on.
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path

from . import machine_policy
from .board_settings import launches, model_set, read
from .harness import from_spec_kit, name_of

AGENT, MODEL = "init", "model"
CONFIG = ".specify/cruise.json"


def agents() -> dict[str, str]:
    """The agents this machine can run, by key, each with what it would run on where that is no choice."""
    said = {}
    for one in launches():
        if one.able:
            only = models(one.key)
            said[one.key] = f"{one.name} — on {next(iter(only.values()))}" if len(only) == 1 else one.name
    return said


def models(agent: str) -> dict[str, str]:
    """The models one agent may be put on, by the name it takes: what it offered when a session last began, within
    this machine's policy; before one has, what the policy lists. Empty where neither says."""
    offered = (read().offered.get(agent) or [{}])[0].get("values") or []
    shown = {str(one.get("value")): str(one.get("name") or one.get("value")) for one in offered}
    limit = machine_policy.models(agent)
    if limit is None:
        return shown
    within = {key: name for key, name in shown.items() if key in limit}
    return within or {key: key.rpartition("/")[2] for key in sorted(limit)}


def model(answers: Mapping[str, str]) -> str:
    """The model picked, where the agent picked takes it; else the one Settings has for that agent, else the one it
    runs on by itself, else the first. Another agent's model is no answer to this one."""
    agent = str(answers.get(AGENT) or "")
    found = models(agent)
    if not found:
        return ""
    settings = read()
    current = str((settings.offered.get(agent) or [{}])[0].get("current") or "")
    said = (str(answers.get(MODEL) or ""), model_set(settings, agent), current)
    return next((one for one in said if one in found), next(iter(found)))


def says(answers: Mapping[str, str]) -> str:
    """The page's line on it."""
    agent = str(answers.get(AGENT) or "")
    picked = model(answers)
    on = f", on {models(agent)[picked]}" if picked else ""
    return f"Built with {name_of(agent)}{on}: ./init runs here and projects into it."


def hand(root: Path, answers: Mapping[str, str]) -> None:
    """Write the model into the project, with the agent it is for, before `./init` is run and committed. Nothing for
    a project handed to no agent, or one with no settings of a run to write it in."""
    agent, picked, path = str(answers.get(AGENT) or ""), model(answers), root / CONFIG
    if not picked or not path.is_file():
        return
    table = json.loads(path.read_text(encoding="utf-8"))
    table.update({MODEL: picked, f"{MODEL}_for": agent})
    path.write_text(json.dumps(table, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def project_model(root: Path, agent: str) -> str:
    """The model this project's sessions on one agent are put on, or `''` where the project names none for it, or
    names one this machine's policy no longer allows. A name with no agent beside it is the project's own agent's."""
    try:
        table = json.loads((root / CONFIG).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    named = table.get(MODEL) if isinstance(table, dict) else None
    if not isinstance(named, str) or not named:
        return ""
    recorded = from_spec_kit(root)
    meant = table.get(f"{MODEL}_for") or (recorded.harness if recorded is not None else "")
    return named if meant == agent and machine_policy.allows_model(agent, named) else ""
