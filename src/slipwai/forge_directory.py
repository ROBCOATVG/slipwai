"""The forge loader: a forge package on disk, read for its manifest and imported for its `FORGE`.

The fifth kind of package, found in the same directory and by the same walk as the other four. Only the
manifest differs, which is how each walk tells what is its own without being told: a directory holding a
`forge.json` is a forge's, and every other walk skips it.

**Two halves, for the reason a target's are two.** The manifest is read without importing anything, and it
is everything a listing, a refusal and the choosing of a forge need: the hosts, the probe, the credential,
the identity, the dialect. The Python is imported from the package's own directory and asked for `FORGE`
only where something needs the files it ships, so `slipwai forge list` never runs a forge's code.

**A refused forge is refused alone, in one line**, as every package is. Two forges can be installed beside
each other and one of them broken; the other still answers.

**Two forges claiming one host are both refused, each naming the other.** Nothing chooses between them —
not install order, not name order — for the reason two targets declaring one option are refused: a choice
the keel made silently would be a project pushed to the forge nobody meant.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .assets import this_command
from .errors import blame, one_line
from .forge_protocol import Forge, faults
from .forge_shape import overlap, validate
from .language_directory import VARIABLE, Refused, parse_manifest
from .versions import below, satisfies

MANIFEST = "forge.json"
#: Not a forge at all: the directory holds another kind of package, or nothing the keel reads.
NO_MANIFEST = f"has no {MANIFEST}"


@dataclass(frozen=True)
class ForgePackage:
    """One forge the walk kept: its name, the directory it is in, and its manifest as written."""

    name: str
    root: Path
    manifest: dict[str, Any]

    @property
    def hosts(self) -> list[str]:
        """The host suffixes this forge claims outright, which may be none."""
        return list(self.manifest.get("hosts", ()))


def module_name(name: str) -> str:
    """The Python package a forge's directory stands for: `slipwai_forge_` and its name, dashes as `_`."""
    return f"slipwai_forge_{name.replace('-', '_')}"


def refusal(name: str, root: Path, fault: str) -> str:
    """The one line a refusal is: `forge <name> (<where>): <why>`. A manifest's text cannot make a second line."""
    return one_line(f"forge {name} ({root}): {fault}")


def holds_manifest(entry: Path) -> bool:
    """Whether this directory is a forge at all, which is the one question the other walks ask it."""
    try:
        return (entry / MANIFEST).is_file()
    except OSError:
        return False


def schema_fault(name: str, manifest: dict[str, Any], core: str, installed: bool) -> str | None:
    """Why this keel cannot load the manifest's `core` range, ending on the move that fixes it.

    Both versions named, as every kind's refusal names them: a range is a statement about two versions, and
    a message naming one leaves its reader to guess which to move.
    """
    if satisfies(core, manifest["core"]):
        return None
    said = f"needs core schema {manifest['core']}, and this core speaks {core}"
    if below(core, manifest["core"]):
        return f"{said}: {this_command()} upgrade"
    if installed and not os.environ.get(VARIABLE):
        return f"{said}: {this_command()} forge install {name}"
    return f"{said}: it needs a version of {name} built for schema {core.split('.')[0]}"


def fault_in(name: str, root: Path, core: str, installed: bool = False) -> tuple[dict | None, str | None]:
    """The manifest of `root` a keel speaking schema `core` can load, or why it is refused."""
    manifest, fault = parse_manifest(root / MANIFEST, MANIFEST, NO_MANIFEST)
    if fault is not None:
        return None, fault
    try:
        validate(manifest)
    except ValueError as error:
        return None, str(error)
    if manifest["name"] != name:
        return None, (f"{MANIFEST}'s name is {manifest['name']}, and its directory is {name}. The two are one "
                      f"thing: a project records the forge by the name its directory is called")
    fault = schema_fault(name, manifest, core, installed)
    return (manifest, None) if fault is None else (None, fault)


def walked(root: Path, core: str, installed: bool = False) -> tuple[list[ForgePackage], list[str]]:
    """Every forge in `root` whose manifest this keel can load, and a line for each it cannot.

    Only a directory holding a `forge.json` is looked at, so another kind's directory is not refused here
    for lacking one — the walks share a tree and each ignores what the others own.
    """
    found: list[ForgePackage] = []
    refusals: list[str] = []
    if not root.is_dir():
        return found, refusals
    try:
        entries = sorted(root.iterdir())
    except OSError:  # a directory the keel may not list holds no forge it can name
        return found, refusals
    for entry in entries:
        if entry.name.startswith(".") or not holds_manifest(entry):
            continue
        manifest, fault = fault_in(entry.name, entry, core, installed)
        if manifest is None:
            refusals.append(refusal(entry.name, entry, fault or NO_MANIFEST))
        else:
            found.append(ForgePackage(entry.name, entry, manifest))
    return found, refusals


def contested(packages: list[ForgePackage]) -> dict[str, list[str]]:
    """Each forge that shares a host with another, and the lines naming who and which host."""
    said: dict[str, list[str]] = {}
    for package in packages:
        for other in packages:
            if other.name == package.name:
                continue
            # The longer of two overlapping suffixes is the host both claim: `github.com` and
            # `ghe.github.com` meet at the second.
            shared = sorted({max(mine, theirs, key=len)
                             for mine in package.hosts for theirs in other.hosts if overlap(mine, theirs)})
            if shared:
                said.setdefault(package.name, []).append(
                    f"claims {', '.join(shared)}, which forge {other.name} also claims; nothing chooses between "
                    f"two forges for one host: `{this_command()} forge remove` one of them")
    return said


def read(root: Path, core: str, installed: bool = False) -> tuple[list[ForgePackage], list[str]]:
    """Every forge this keel can load from `root`, and a line for each it cannot — host claims included."""
    found, refusals = walked(root, core, installed)
    said = contested(found)
    refusals += [refusal(package.name, package.root, "; ".join(said[package.name]))
                 for package in found if package.name in said]
    return [package for package in found if package.name not in said], refusals


def forget(module: str) -> None:
    """Take a module and its submodules out of `sys.modules`."""
    for loaded in [loaded for loaded in sys.modules if loaded == module or loaded.startswith(f"{module}.")]:
        del sys.modules[loaded]


def import_package(package: ForgePackage) -> Forge:
    """The package's `FORGE`, imported from its own directory, or `Refused` with the one line."""
    module = module_name(package.name)

    def refused(fault: str) -> Refused:
        return Refused(refusal(package.name, package.root, fault))

    init = package.root / module / "__init__.py"
    if not init.is_file():
        raise refused(f"has no Python package {module}")
    specification = importlib.util.spec_from_file_location(module, init, submodule_search_locations=[str(init.parent)])
    if specification is None or specification.loader is None:
        raise refused(f"has no Python package {module}")
    forget(module)
    imported = importlib.util.module_from_spec(specification)
    sys.modules[module] = imported
    try:
        specification.loader.exec_module(imported)
        return declared_forge(package, imported, module, refused)
    except Refused:
        forget(module)
        raise
    except BaseException as error:  # a package's code can raise anything; none of it is the keel's to crash on
        forget(module)
        raise refused(f"{module} failed to import: {blame(error)}") from None


def declared_forge(package: ForgePackage, imported: Any, module: str, refused: Any) -> Forge:
    """The imported module's `FORGE`, checked against the manifest and against the protocol, or `Refused`."""
    forge = getattr(imported, "FORGE", None)
    if forge is None:
        raise refused(f"{module} has no FORGE")
    if not isinstance(forge, Forge):
        raise refused(f"{module}'s FORGE is a {type(forge).__name__}, not a Forge")
    if forge.name != package.name:
        raise refused(f"{MANIFEST} is {package.name} and its FORGE is {forge.name}. One name: it is the "
                      f"directory, the module and what a project records")
    if found := faults(forge):
        raise refused("; ".join(found))
    return forge
