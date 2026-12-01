"""`slipwai forge use <name>`: a person choosing the forge for a project that already exists.

A project made before forges were packages records none, and nothing records one for it silently: the keel
works its forge out from `origin` at each Cast off and changes nothing on disk. This is how a person makes
the choice stick — the forge written to `project.json`, the package's `scripts/forge.py` given to the
project, one commit — so the harbourmaster reads trunk's CI through that script from then on. It is also how
a wrong guess is corrected, and how `none` is said: no forge, every path as it was before phase 26.

**Refused while a fleet is out**, as `slipwai migrate` is. The harbourmaster reads `project.json` and the
forge's script before every merge; changing both underneath it means one merge read through each.
"""
from __future__ import annotations

from pathlib import Path

from .assets import this_command
from .errors import GenerationError
from .forge_shape import NO_FORGE
from .language_directory import Refused
from .loaded_forges import SCRIPT, committed, installed, record
from .run_folder import live
from .shell_environment import login_environment


def use(root: Path, name: str) -> list[str]:
    """Record `name` (or `none`) as this project's forge, ship its script and commit both; the lines to print."""
    if not (root / "project.json").is_file():
        raise GenerationError(f"{root} has no project.json: `{this_command()} forge use` is run in a project "
                              f"slipwai made or adopted")
    running = live(root)
    if running:
        raise GenerationError(f"a fleet is out in this project — {', '.join(running)} — and its harbourmaster "
                              f"reads the forge before every merge. Stop the fleet, then run "
                              f"`{this_command()} forge use {name}` again")
    package = None
    if name != NO_FORGE:
        package = next((one for one in installed() if one.name == name), None)
        if package is None:
            offered = ", ".join(one.name for one in installed()) or "none"
            raise GenerationError(f"no forge called {name} is installed: `{this_command()} forge install {name}` "
                                  f"adds it (installed: {offered}), or `{this_command()} forge use none` says "
                                  f"this project has no forge")
    try:
        paths = record(root, package, replace=True)
    except Refused as refused:
        raise GenerationError(str(refused)) from None
    if not paths:
        raise GenerationError("project.json could not be read as an object, so no forge was recorded in it")
    why = "Chosen by a person with `slipwai forge use`"
    said = committed(root, paths, name, login_environment(root=root), why).strip()
    if package is None:
        return ["project.json says `\"forge\": \"none\"`: pushing and reading CI work as they did before "
                "forges were packages", *([said] if said else [])]
    return [f"project.json records the {name} forge, and {SCRIPT} is how this project asks it: trunk's CI is "
            "read through it from the next merge", *([said] if said else [])]
