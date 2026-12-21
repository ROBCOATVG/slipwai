"""How a deployed project goes live, asked once in a person's words, and the two answers it settles.

Two things decide it and neither was asked where somebody could see it. `--shape` says whether there is a test
environment at all, and was read off a brief's two lines; `AUTO_PROMOTE` says whether production waits for a
person, and was `./init`'s to ask on a terminal a board does not have. So a board could make a project whose
every change went straight to production without a word saying so.

**Three answers, because one of the four combinations is not a choice**: production alone, with nobody to
promote it from. The smoke test after every deployment is said in each, since it is what the answers differ
over: with no test environment it runs on the live product, so a failure there puts the last release back.

Asked only of a target that offers both shapes. What a target is called on the page is here too, short: its
label up to the dash, and plain words for the two answers that are not a cloud.
"""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from .brief_check import service, shape_of
from .catalog import CATALOG
from .deployment_shapes import CHOICES
from .design_docs import briefed
from .errors import GenerationError
from .loaded_targets import answer
from .target_protocol import DEPLOYMENT_SHAPES
from .targets import managed

#: The answer's name on the form. Never a flag: `shape_for` and `promotes` turn it into the two that are.
LIVE = "goes-live"
LABEL = "How it goes live"
PRODUCTION, HELD, THROUGH = "production", "held", "through"
ROWS: tuple[tuple[str, str], ...] = (
    (PRODUCTION, "Production only — every change that passes its checks goes live, and is smoke tested there"),
    (HELD, "Test, then production when you say so — a change goes to test and is smoke tested; you release it "
           "to production"),
    (THROUGH, "Test, then production automatically — a change that passes its smoke test in test goes live "
              "without waiting for you"),
)
#: The two places that are not a cloud, as a person says them.
PLACES = {"none": "This machine only", "existing": "A platform another team runs"}
PLACE_SAYS = {"none": "not deployed; you try it from the board",
              "existing": "another team deploys it"}


def place(target: str) -> str:
    """What a target is called on the page: its package's label up to the dash."""
    return PLACES.get(target) or str(CATALOG["targets"].get(target, {}).get("label", target)).split(" — ")[0].strip()


def place_row(target: str) -> str:
    """A target as a row to pick: its name, and what picking it means."""
    return f"{place(target)} — {PLACE_SAYS.get(target, 'deployed there for people to use')}"


def asks(target: str) -> bool:
    """Whether this target leaves it to be asked: it deploys, and offers the project both shapes."""
    return managed(CATALOG, target) and set(CHOICES) <= set(answer(target, DEPLOYMENT_SHAPES, default={}) or {})


def suggested(brief: str) -> str:
    """What is picked first. A brief that says customers use it, or that its outage is an emergency, gets a test
    environment with production held; anything else starts with production alone. Never `THROUGH`: that a change
    may go live unseen is for a person to say."""
    if not brief.strip():
        return PRODUCTION
    try:
        document, _rest = briefed(Path(brief))
    except (OSError, GenerationError):
        return PRODUCTION
    return HELD if document and shape_of(service(document)) == "liner" else PRODUCTION


def live(answers: Mapping[str, str], target: str) -> str:
    """The answer in force under this target, or `""` where it is not asked."""
    if not asks(target):
        return ""
    said = answers.get(LIVE) or ""
    return said if said in dict(ROWS) else suggested(answers.get("brief") or "")


def shape_for(said: str) -> str:
    """The `--shape` an answer stands for."""
    return "skiff" if said == PRODUCTION else "liner"


def promotes(said: str) -> str | None:
    """What `./init --auto-promote` is given, or nothing where there is no test environment to promote from."""
    return {HELD: "false", THROUGH: "true"}.get(said)


def sentence(said: str, target: str) -> str:
    """The choice in one line, as the page repeats it back."""
    if not managed(CATALOG, target):
        return {"none": "Runs on this machine only. Nothing is deployed."}.get(target, "Another team deploys it.")
    how = {PRODUCTION: "production only. Every change is smoke tested as soon as it is live",
           HELD: "test first, then production when you release it. Smoke tested in both",
           THROUGH: "test first, then production if the smoke test passes. Smoke tested in both"}.get(said)
    return f"Deploys to {place(target)}: {how}." if how else f"Deploys to {place(target)}."


__all__ = ["HELD", "LABEL", "LIVE", "PRODUCTION", "ROWS", "THROUGH", "asks", "live", "place", "place_row",
           "promotes", "sentence", "shape_for", "suggested"]
