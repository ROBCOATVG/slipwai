"""Who can open a deployed app, where the place it is deployed to has a say in it.

How people sign in to an app, and how accounts are kept, is the business of whoever owns the app, and the keel
has no view on either. A place may have one: a company's own landing zone can put a sign-in in front of
everything deployed there. Such a target says so in its `access` answer, in its own words, and what is here
only asks its question on the page a project is made from, hands the answer to the project's `./init`, and
says on the page what the target says it means. No target the keel knows of answers it.

    {"label": "Who can open it",
     "rows": (("members", "People at Example — they sign in first"), ("anyone", "Anyone with its address")),
     "says": {"members": "Signed in by ...", "anyone": "Nobody is signed in ..."},
     "customers": "anyone"}

The first row is picked first; `customers`, which a target may leave out, is the row for a brief that says the
people using it are customers. `./init` is told the answer in `SLIPWAI_ACCESS`, and a target's own scripts do
what it means: the keel writes nothing down.
"""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from .brief_check import service
from .catalog import CATALOG
from .design_docs import briefed
from .errors import GenerationError
from .loaded_targets import answer
from .target_protocol import ACCESS
from .targets import managed

#: The answer's name on the form, and the variable `./init` is told it in.
OPENS = "opens"
TOLD = "SLIPWAI_ACCESS"


def declared(target: str) -> dict:
    """What the target says about who can open an app there, or `{}` where it says nothing."""
    return dict(answer(target, ACCESS, default={}) or {}) if managed(CATALOG, target) else {}


def rows(target: str) -> dict[str, str]:
    """The answers there are, in the target's order and words."""
    return {str(name): str(label) for name, label in declared(target).get("rows", ())}


def opens(answers: Mapping[str, str], target: str) -> str:
    """The answer in force, or `""` where the target does not ask."""
    offered = rows(target)
    said = answers.get(OPENS) or ""
    if said in offered or not offered:
        return said if offered else ""
    outside = str(declared(target).get("customers") or "")
    return outside if outside in offered and for_customers(answers.get("brief") or "") else next(iter(offered))


def for_customers(brief: str) -> bool:
    """Whether a brief says, in so many words, that the people using it are customers."""
    try:
        document = briefed(Path(brief))[0] if brief.strip() else None
    except (OSError, GenerationError):
        return False
    return document is not None and service(document).get("used_by") == "customers"


def says(answers: Mapping[str, str], target: str) -> str:
    """The target's own sentence for the answer in force, or `""`."""
    return str((declared(target).get("says") or {}).get(opens(answers, target)) or "")


def told(answers: Mapping[str, str], target: str) -> dict[str, str]:
    """What `./init` is told, as environment: nothing where nothing was asked."""
    said = opens(answers, target)
    return {TOLD: said} if said else {}


__all__ = ["OPENS", "TOLD", "declared", "opens", "rows", "says", "told"]
