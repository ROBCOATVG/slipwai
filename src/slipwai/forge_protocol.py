"""The forge protocol: what a forge package's module answers, and which of it is required.

A language exports `LANGUAGE`, a target `TARGET`; a forge exports `FORGE`, a `Forge` of `ForgeMember`s,
and is held to this. It is small on purpose (`docs/forge-plan.md`, D3). Every line of a protocol is a
promise no keel can withdraw, and almost everything the keel needs of a forge is already said elsewhere: the
manifest says which hosts, which credential, which identity and which dialect, and the shipped
`scripts/forge.py` is the one implementation of every call to the forge's API (D2). What is left for code
to answer is two things:

- `scripts` — what a project gets under `scripts/`, by the path it lands at. It must hold
  `scripts/forge.py`, because that file is how a project and a target ask the forge anything.
- `tools` — the command-line tools that file needs on the machine, each with why and where to get it, as
  a target's are. A forge spoken to through `gh` needs `gh`; one spoken to over HTTP needs nothing.

And one optional answer, read where it is given and worked out from the manifest where it is not:

- `control_paths` — the paths a slice's session may not write, because they are the forge's control
  files. Absent, they are the manifest's `ci` directory and its `also`.

The protocol grows by optional members only, as the keel finds something only code can answer (26.4's CI
files in a second dialect, its pages, its renovate manager), so a forge written against this one loads on
every keel of the same major.

This module imports nothing but the foundation and the name rule, so a forge's answer can be held to its
shape without the catalog, the selection or any part of a project being read.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

from .language_shape import name_fault

T = TypeVar("T")

#: The one script every forge ships, at the one path everything that asks a forge runs it from.
FORGE_SCRIPT = "scripts/forge.py"


@dataclass(frozen=True)
class ForgeMember(Generic[T]):
    """One answer a forge gives: its name, whether every forge owes it, and the shape it must have."""

    name: str
    required: bool
    kind: Any
    shape: str


M = ForgeMember
SCRIPTS: ForgeMember[Any] = M("scripts", True, dict, f"path in the project -> the package file; holds {FORGE_SCRIPT}")
TOOLS: ForgeMember[Any] = M("tools", True, tuple, "(command, why, where to get it) per tool; may be empty")
CONTROL_PATHS: ForgeMember[Any] = M("control_paths", False, tuple,
                                    "paths a slice's session may not write; absent, read from the manifest's ci")

PROTOCOL: tuple[ForgeMember[Any], ...] = (SCRIPTS, TOOLS, CONTROL_PATHS)


def required() -> tuple[ForgeMember[Any], ...]:
    """The members every forge owes, in the protocol's order."""
    return tuple(member for member in PROTOCOL if member.required)


@dataclass(frozen=True)
class Forge:
    """What one forge module exports as `FORGE`: the name it is installed under, and its answers."""

    name: str
    answers: Mapping[ForgeMember[Any], object] = field(default_factory=dict)


def faults(forge: Forge) -> list[str]:
    """Everything wrong with this `FORGE`, each one line, all of them at once rather than the first.

    All at once for the reason every other protocol's check gives: a publisher fixing one fault per run is a
    publisher running the suite once per fault to find out what their package owes.
    """
    found: list[str] = []
    said = f"forge {forge.name}"
    if (fault := name_fault("forge", forge.name)) is not None:
        found.append(fault)
    answers = forge.answers
    found += [f"{said} answers a key that is not a protocol member: {key!r}"
              for key in answers if not isinstance(key, ForgeMember)]
    for member in PROTOCOL:
        if member not in answers:
            if member.required:
                found.append(f"{said} is missing {member.name} ({member.shape})")
            continue
        value = answers[member]
        if not isinstance(value, member.kind):
            found.append(f"{said} answers {member.name} with {type(value).__name__}, where the protocol "
                         f"wants {member.kind.__name__}")
            continue
        found += content_faults(said, member, value)
    return found


def content_faults(said: str, member: ForgeMember[Any], value: Any) -> list[str]:
    """What is wrong inside an answer of the right kind."""
    if member is SCRIPTS:
        found = [f"{said}'s scripts row {where!r}: {source!r} is not a project path and a package file"
                 for where, source in value.items()
                 if not (isinstance(where, str) and where and isinstance(source, str) and source)]
        if FORGE_SCRIPT not in value:
            found.append(f"{said} answers scripts without {FORGE_SCRIPT}, which is how a project and a target ask "
                         f"the forge anything: every call to its API is that one file")
        return found
    if member is TOOLS:
        return [f"{said}'s tools row {row!r} is not a command, why it is needed and where to get it: a person "
                f"told a tool is missing and not told where it comes from is a person left searching"
                for row in value
                if not (isinstance(row, tuple) and len(row) == 3
                        and all(isinstance(part, str) and part for part in row))]
    return [f"{said}'s control path {path!r} is not a path inside the repository written with `/`"
            for path in value
            if not (isinstance(path, str) and path and not path.startswith("/") and ".." not in path.split("/"))]
