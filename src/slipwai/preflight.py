"""What a production target needs on this machine, checked before a project is written.

Everything here is asked of the target, because a second cloud needs a different CLI and a different way of
saying where it deploys, and nothing else about the check changes. A target that answers neither needs
nothing beyond what any project needs, which is what `none` is.

A project going to a managed target is not finished until `./init` has pushed it and bootstrapped the
account, and that needs tools scaffolding itself does not: whatever applies the stacks, the cloud's own CLI,
and a way to configure the repository on the forge. Finding that out at the end of `./init`, with Spec Kit
installed and a repository half made, is the wrong moment; the right one is the moment the target
is chosen. So `generate` asks this module then — right
after the target question interactively, before anything is written from flags — and refuses with what is
missing and where to get it. `--skip-checks` is for the case where another machine will run `./init`.

Presence on the PATH is all that is checked. Whether `gh` is signed in or a token has the right scope is the
forge's to say, and `make bootstrap` says it plainly when the time comes.
"""
from __future__ import annotations

import os
import shutil
import subprocess

from .catalog import CATALOG, TARGETS
from .errors import GenerationError
from .forge_directory import ForgePackage, import_package
from .forge_protocol import TOOLS as FORGE_TOOLS
from .forge_offer import offer
from .language_directory import Refused
from .loaded_forges import choose, installed
from .loaded_targets import answer, setup_for
from .target_protocol import REGION, TOOLS
from .targets import managed
from .versions import satisfies

FORGE = (
    "gh or GITEA_TOKEN",
    "a way to configure the repository the project is pushed to: `gh` on the PATH and signed in for GitHub, "
    "or GITEA_TOKEN set to a token with write access for Gitea",
    "https://cli.github.com/ · Gitea: Settings → Applications → Generate token",
)


def answers(probe: tuple[str, ...]) -> bool:
    """Whether the target's own CLI already knows the setting, from its configuration or a profile."""
    if shutil.which(probe[0]) is None:
        return False
    result = subprocess.run(list(probe), text=True, capture_output=True)
    return bool(result.stdout.strip())


def forge_needs(forge: ForgePackage) -> list[tuple[str, str, str]]:
    """What the chosen forge needs on this machine and this machine lacks: its `tools`, and its credential —
    a token variable that is not set, or a sign-in tool that is not on the PATH. Read from the forge's
    package, never from a table here, so a Gitea project is asked for GITEA_TOKEN and never for `gh`."""
    try:
        declared = import_package(forge).answers.get(FORGE_TOOLS)
        tools: tuple[tuple[str, str, str], ...] = tuple(declared) if isinstance(declared, tuple) else ()
    except Refused as refused:
        return [(f"the {forge.name} forge", str(refused), f"slipwai forge install {forge.name}")]
    found = [(tool, why, where) for tool, why, where in tools if shutil.which(tool) is None]
    credential = forge.manifest.get("credential") or {}
    if credential.get("kind") == "token" and not os.environ.get(str(credential.get("env"))):
        found.append((str(credential.get("env")), f"the token the {forge.name} forge is asked with",
                      str(credential.get("where"))))
    elif credential.get("kind") == "cli" and shutil.which(str(credential.get("tool"))) is None and not any(
            row[0] == credential.get("tool") for row in found):
        found.append((str(credential.get("tool")), f"how the {forge.name} forge is signed in to",
                      f"then `{credential.get('sign_in')}`"))
    return found


def missing_for(target: str, forge: ForgePackage | None = None) -> list[tuple[str, str, str]]:
    """Every requirement this machine does not meet for the target, as (what, why, where).

    Nothing at all for a target that provisions nothing: `none` goes nowhere and `existing` goes somewhere
    the keel does not own, so neither has a CLI to sign in with, a region to be told, or a pipeline to
    configure on the forge. Asked before the target is known to be managed, this would refuse a local-only
    project for want of a tool nothing was ever going to run.

    `forge` is the one chosen for the project's remote, where one is (`loaded_forges.choose`): its tools and
    credential replace the `gh or GITEA_TOKEN` row. With none, that row is asked as it always was.
    """
    if not managed(CATALOG, target):
        return []
    found = [(tool, why, where) for tool, why, where in answer(target, TOOLS, default=()) or ()
             if shutil.which(tool) is None]
    region = answer(target, REGION)
    if region is not None:
        variable, probe, requirement = region
        if not os.environ.get(variable) and not answers(probe):
            found.append(requirement)
    if forge is not None:
        found += forge_needs(forge)
    elif shutil.which("gh") is None and not os.environ.get("GITEA_TOKEN"):
        found.append(FORGE)
    return found


def needs_forge_script(target: str) -> bool:
    """Whether this target's scripts ask the forge through `scripts/forge.py` (contract 1) rather than carrying
    their own forge code: a target whose `core` range no longer admits schema 9.0, the last before forges."""
    for package in TARGETS:
        if package.name == target:
            try:
                return not satisfies("9.0", str(package.manifest.get("core", "")))
            except ValueError:
                return False
    return False


def forge_for(target: str, remote: str) -> ForgePackage | None:
    """The forge the remote a project will be pushed to is on, for a target that deploys; None where there is
    no remote, the target deploys nothing, or the remote is on GitHub with no forge package (today's path).

    Refused where the target asks its forge through `scripts/forge.py` and no installed forge claims the
    remote's host: the project would be written with nothing to answer its bootstrap, so the refusal ends on
    the forge to install instead."""
    if not remote.strip() or not managed(CATALOG, target):
        return None
    choice = choose(None, remote)
    if choice.package is None and choice.refusal and needs_forge_script(target):
        named = {package.name for package in installed()}
        raise GenerationError(f"--target {target} asks the forge through scripts/forge.py, and "
                              f"{choice.refusal[0].lower()}{choice.refusal[1:]}. {offer(choice.where, named)}")
    return choice.package


def check(target: str, skip: bool = False, remote: str = "") -> str:
    """Refuse a target this machine cannot take a project to, naming each gap and the way past it — or, for a
    target whose own setup hook will put the gaps right, the notice that says so and what it will do.

    The notice rather than silence: a person who sees nothing assumes the machine is ready, and the hook runs
    later, on whichever machine runs `./init`. Nothing here is a status; `./init` looks again.
    """
    if skip:
        return ""
    missing = missing_for(target, forge_for(target, remote))
    if not missing:
        return ""
    hook = setup_for(target)
    if hook:
        return (f"--target {target}: this machine is short {', '.join(what for what, _, _ in missing)}. `./init` runs "
                f"{hook}, the target's own setup, which puts them here — or run `./init --no-install` to be told "
                f"instead; `gh` is signed in there too.")
    width = max(len(what) for what, _, _ in missing)
    rows = "\n".join(f"  {what.ljust(width)}  {why} — {where}" for what, why, where in missing)
    raise GenerationError(
        f"--target {target} needs more than this machine has:\n{rows}\n"
        f"Install what is missing and run again, or generate with --skip-checks if another machine will run "
        f"./init — which is where these are used (docs/requirements.md has the full table)."
        f"{searched(target, missing)}"
    )


def searched(target: str, missing: list[tuple[str, str, str]]) -> str:
    """The sentence that says where the tools were looked for, when any tool was not found.

    A machine with every tool installed and signed in was refused with every row at once,
    because `generate` had been run from an agent's shell — a sandbox with `PATH=/usr/bin:/bin` and no
    exported token. Every check here is `which` and the environment, so that is exactly what such a shell
    reports, and the refusal read as "install OpenTofu" to somebody who had. Naming the `PATH` that was
    searched is what tells those two cases apart.
    """
    tools = {tool for tool, _, _ in answer(target, TOOLS, default=()) or ()}
    if not any(what in tools for what, _, _ in missing):
        return ""
    return (f"\nSearched PATH={os.environ.get('PATH', '')!r}. A sandbox or an agent's shell often has a "
            f"shorter PATH and no exported tokens than your terminal; if `which {sorted(tools)[0]}` answers "
            f"there, run generate from there, or pass --skip-checks.")
