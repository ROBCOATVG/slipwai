"""`slipwai forge list|install|remove|check|use`: where a project's repository lives and its CI runs.

The fifth kind's verb, its own word for the reason a target has one: a forge is neither a language nor dev
tooling, and the person looking for "which forges can this machine speak to" should not have to know that
it is a flag on something else.

`list` reads manifests and imports nothing, so listing never runs a forge's code; it prints the refused
ones too, because a forge that could not be listed is one nobody can remove. `check` is what a publisher
runs on a directory before releasing it: the manifest read and the `FORGE` imported, every fault at once.
The contract — `scripts/forge.py` run against a stand-in — is the conformance suite's, and `check` says so.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .assets import this_command
from .catalog import CORE, REFUSALS
from .errors import GenerationError, refuse
from .forge_directory import MANIFEST, ForgePackage, fault_in, import_package
from .forge_install import catalogue, install, remove
from .forge_protocol import PROTOCOL
from .forge_use import use
from .language_directory import Refused, directory

VERBS = ("list", "install", "remove", "check", "use")


def credential_of(manifest: dict) -> str:
    """The credential as a refusal would name it: the tool and its sign-in, or the variable."""
    credential = manifest.get("credential")
    if not isinstance(credential, dict):
        return "unreadable"
    if credential.get("kind") == "cli":
        return f"{credential.get('tool')}, signed in with `{credential.get('sign_in')}`"
    return f"a token in {credential.get('env')}"


def rows() -> list[str]:
    """The installed forges, each with the hosts it claims and the credential it needs."""
    found = catalogue(directory())
    if not found:
        return [f"  none installed; `{this_command()} forge install <name-or-path>` adds one. Without one, a "
                f"project pushes and reads its CI exactly as it always has"]
    lines: list[str] = []
    for name, manifest in found:
        lines.append(f"  {name}  {manifest.get('label', f'unreadable {MANIFEST}')}")
        hosts = manifest.get("hosts") or []
        probe = manifest.get("probe")
        claimed = ", ".join(hosts) if isinstance(hosts, list) and hosts else "no host outright"
        lines.append(f"      claims: {claimed}" + (f"; asks {probe.get('path')} of any other"
                                                    if isinstance(probe, dict) else ""))
        lines.append(f"      credential: {credential_of(manifest)}")
    return lines


def list_forges() -> None:
    print("forges")
    for line in rows():
        print(line)
    for line in REFUSALS:
        if line.startswith("forge "):
            print(f"  {line}")


def check_main(path: str) -> None:
    """`slipwai forge check <dir>`: what a package would install as, and its `FORGE` held to the protocol."""
    root = Path(path).expanduser()
    manifest, fault = fault_in(root.name if root.name else path, root, CORE["schemaVersion"])
    if manifest is None:
        raise GenerationError(f"{root}: {fault}")
    name = manifest["name"]
    print(f"{root}: a readable {MANIFEST}")
    print(f"  name         {name}")
    print(f"  shown as     {manifest['label']}")
    print(f"  core         {manifest['core']}")
    print(f"  hosts        {', '.join(manifest.get('hosts', [])) or 'none claimed outright'}")
    print(f"  credential   {credential_of(manifest)}")
    print(f"  identity     {manifest['identity']}")
    print(f"  ci           {manifest['ci']['dialect']}, in {manifest['ci']['directory']}")
    try:
        import_package(ForgePackage(name, root, manifest))
    except Refused as error:
        raise GenerationError(str(error)) from None
    print("  FORGE        answers the protocol, and is accepted:")
    for member in PROTOCOL:
        print(f"    {member.name:<16} {member.shape} ({'required' if member.required else 'optional'})")
    print(f"  the contract, `scripts/forge.py` run against the package's stand-in, is the conformance suite's: "
          f"`{this_command()} package check {root}`")


def forge_main(argv: list[str]) -> None:
    """Dispatch `slipwai forge <verb>`."""
    parser = argparse.ArgumentParser(prog=f"{this_command()} forge",
                                     description="Where a project's repository lives and its CI runs")
    parser.add_argument("verb", choices=VERBS)
    parser.add_argument("arguments", nargs="*", metavar="<name-or-path>")
    parser.add_argument("--root", default=".", help="the project `use` records the forge in (default: here)")
    parser.add_argument("--accept-publisher", action="store_true",
                        help="accept this package's publisher without being asked, and remember it")
    parsed = parser.parse_args(argv)
    try:
        if parsed.verb == "list":
            list_forges()
        elif parsed.verb == "install":
            for line in install(parsed.arguments, directory(), parsed.accept_publisher):
                print(line)
            print("Nothing about an existing project changes by installing a forge: a project is on a forge "
                  "only once one is chosen for it")
        elif parsed.verb == "remove":
            for line in remove(parsed.arguments, directory()):
                print(line)
        elif parsed.verb == "use":
            if len(parsed.arguments) != 1:
                raise GenerationError(f"`{this_command()} forge use <name>` takes one forge, or `none`")
            for line in use(Path(parsed.root).expanduser().resolve(), parsed.arguments[0]):
                print(line)
        else:
            if len(parsed.arguments) != 1:
                raise GenerationError(f"`{this_command()} forge check <directory>` takes one directory")
            check_main(parsed.arguments[0])
    except GenerationError as error:
        refuse(f"{this_command()} forge", error)
