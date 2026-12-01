"""Putting a forge in the package directory, and taking it out again.

**A stage, an admission and a rename**, as a target's install is, and for the same reason: a forge's Python
is imported and asked for `FORGE`, and a forge whose `scripts` do not hold `scripts/forge.py` is one a project
could be pointed at and never asked anything through. The admission adds the one check a forge has and no
other kind does — that no installed forge already claims one of its hosts — because the walk would refuse
both on the next start, and a person who installed one forge should not find out by losing the other.

**The same four kinds of source** every install takes — a name looked up in the chandlery, a package
directory, a release file, a git URL — read from `extension_install` rather than written a third time.

**Nothing is installed half-way.** Staged under a hidden name the loader skips, admitted, then renamed into
place; an interrupted install leaves a hidden directory and nothing else, which the next install clears.
"""
from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from .assets import this_command
from .catalog import CORE
from .errors import GenerationError
from .extension_install import CAME_FROM, cloned, is_path, is_remote, staged
from .forge_directory import MANIFEST, ForgePackage, contested, fault_in, import_package, walked
from .index_schema import FORGE
from .language_directory import Refused
from .language_release import unpack
from .trust import SAID, admitted, state_of

STAGING = ".install-forge-"


def from_index(name: str, area: Path, accept_publisher: bool = False) -> Path:
    """One named forge, fetched from the chandlery and unpacked. Raises with the reason it could not be.

    Imported here rather than at the top, as every install does: the index client reaches the network, and a
    verb installing from a directory should not pay for a module that exists to talk to a server.
    """
    from .language_index import Unreachable, download, newest, read_index, snapshots
    try:
        found = read_index()
    except Unreachable as error:
        raise GenerationError(f"{error}. `{this_command()} forge install <path-or-url>` installs one from a "
                              f"directory, a release file or a git URL without the index") from None
    release = newest(found, name, CORE["schemaVersion"], snapshots(), lambda one: one.kind == FORGE)
    if release is None:
        raise GenerationError(f"{found.name} lists no forge `{name}` this keel can install. "
                              f"`{this_command()} search --kind forge` lists what it does")
    where = release.channel or found.name
    # The publisher before the bytes: somebody who has not accepted this publisher is asked before anything
    # is fetched, not after.
    admitted(name, release.publisher, release.signature, confirm=accept_publisher)
    data = download(found, release)
    CAME_FROM[name] = (f"{where} {release.version}, "
                       f"{SAID[state_of(release.publisher, release.signature, data, where)]}")
    archive = area / "release.tar.gz"
    archive.write_bytes(data)
    unpacked = area / "unpacked"
    unpack(archive, unpacked)
    return unpacked


def sourced(request: str, area: Path, accept_publisher: bool = False) -> Path:
    """One request as a directory holding a `forge.json`, whatever form it arrived in."""
    if is_remote(request):
        return cloned(request, area)
    path = Path(request).expanduser()
    if path.is_dir():
        return path
    if path.is_file():
        unpacked = area / "unpacked"
        unpack(path, unpacked)
        return unpacked
    if is_path(request):
        raise GenerationError(f"{request} is neither a package directory nor a release file. A name with no "
                              f"separator in it is looked up in the chandlery instead")
    return from_index(request, area, accept_publisher)


def name_of(root: Path, request: str) -> str:
    """The name this package installs under: its manifest's own, not the directory it arrived in.

    A repository called `slipwai-forge-gitea` is `gitea` everywhere a person says it, and what a project
    records; installing under the clone's name would make the forge unfindable by the name it declares.
    """
    try:
        manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        raise GenerationError(f"{request} holds no readable {MANIFEST}, so it is not a forge") from None
    name = manifest.get("name") if isinstance(manifest, dict) else None
    if not isinstance(name, str) or not name.strip():
        raise GenerationError(f"{request}: its {MANIFEST} declares no `name`, which is what a project records "
                              f"and what the installed directory is called")
    return name.strip()


def admit(name: str, root: Path, directory: Path, replacing: bool) -> None:
    """Refuse a staged forge the next start would not load, one whose name is another kind's, or one that
    claims a host an installed forge already claims — naming both."""
    manifest, fault = fault_in(name, root, CORE["schemaVersion"])
    if manifest is None:
        raise GenerationError(f"forge {name} ({root}): {fault}")
    arriving = ForgePackage(name, root, manifest)
    try:
        import_package(arriving)
    except Refused as error:
        raise GenerationError(str(error)) from None
    place = directory / name
    if not replacing and place.is_dir() and any(place.iterdir()):
        raise GenerationError(f"{name} is already installed as another kind of package. Two packages cannot "
                              f"share a name: rename one, or remove the other first")
    installed_forges, _ = walked(directory, CORE["schemaVersion"])
    others = [one for one in installed_forges if one.name != name]
    if said := contested([arriving, *others]).get(name):
        raise GenerationError(f"forge {name}: {'; '.join(said)}")


def install(requests: list[str], directory: Path, accept_publisher: bool = False) -> list[str]:
    """Install each request, and return a line each saying what landed. Every refusal names a fix."""
    if not requests:
        raise GenerationError(f"`{this_command()} forge install` takes a name, a path, a release file or a "
                              f"git URL")
    directory.mkdir(parents=True, exist_ok=True)
    said: list[str] = []
    for request in requests:
        with tempfile.TemporaryDirectory(dir=directory, prefix=STAGING) as area:
            root = sourced(request, Path(area), accept_publisher)
            name = name_of(root, request)
            place = directory / name
            holding = staged(root, name, Path(area))
            admit(name, holding, directory, replacing=(place / MANIFEST).is_file())
            if place.is_dir():
                shutil.rmtree(place)
            shutil.move(str(holding), str(place))
            said.append(f"{name} installed from {CAME_FROM.pop(request, request)}")
    return said


def installed(directory: Path) -> list[str]:
    """Every installed forge's name, in name order, whether or not the loader admits it: a refused one can
    still be listed and removed."""
    return [entry.name for entry in sorted(directory.iterdir())
            if not entry.name.startswith(".") and (entry / MANIFEST).is_file()] if directory.is_dir() else []


def remove(names: list[str], directory: Path) -> list[str]:
    """Take each named forge out, or say which is not installed and what is.

    Here although the plan names three verbs, because two forges claiming one host are refused with a line
    that has to end on the command that fixes it, and that command is this one.
    """
    said: list[str] = []
    for name in names:
        place = directory / name
        if not (place / MANIFEST).is_file():
            offered = ", ".join(installed(directory)) or "none"
            raise GenerationError(f"{name} is not an installed forge; installed: {offered}")
        shutil.rmtree(place)
        said.append(f"{name} removed")
    return said


def catalogue(directory: Path) -> list[tuple[str, dict]]:
    """Every installed forge's name and manifest, readable or not, in name order — what `list` prints."""
    found: list[tuple[str, dict]] = []
    for name in installed(directory):
        try:
            manifest = json.loads((directory / name / MANIFEST).read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeDecodeError):
            manifest = {}
        found.append((name, manifest if isinstance(manifest, dict) else {}))
    return found
