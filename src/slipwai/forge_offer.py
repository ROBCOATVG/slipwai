"""A host no installed forge claims: the one GET that recognises it, and the forge a person could install.

A refusal that says "no installed forge handles git.example.dev" and stops there costs a person a search.
The package index carries every forge's manifest, and a forge's `probe` is data in it — a path and the
statuses that mean "this host is one of mine" — so the keel can ask the host itself, once per forge that is
listed and not installed, and say "git.example.dev answers as Gitea: install the gitea forge".

**Named, never installed.** Installing runs a publisher's code on this machine, so it is always a person's
own `slipwai forge install`; this module only finds what to name.

**One GET, no token, a short timeout.** The host is one a person typed; nothing is sent to it but the path
the manifest names, and a host that does not answer quickly is a host that does not answer. An ssh remote
is never probed: its host is often not the one the API answers on (`git-ssh.` beside `git.`).
"""
from __future__ import annotations

from typing import Any

from .assets import this_command
from .catalog import CORE
from .forge_shape import claims
from .loaded_forges import Where, answers


def plain(label: Any, name: str) -> str:
    """A forge's own name as a sentence says it: its label up to the dash, as `Gitea`, else its name."""
    return label.split(" — ")[0].strip() or name if isinstance(label, str) else name


def offer(at: Where, installed: set[str]) -> str:
    """The sentence after "no installed forge handles <host>": which forge in the index answers there, and how
    to install it; that none does; or, with the index out of reach, how to install one by name."""
    from .index_schema import FORGE
    from .language_index import Unreachable, offered, read_index, snapshots
    by_name = f"`{this_command()} forge install <name>` adds one by name"
    try:
        index = read_index()
    except (Unreachable, OSError):
        return f"The package index could not be read, so no forge was looked for: {by_name}."
    listed = offered(index, CORE["schemaVersion"], snapshots(), kind=FORGE)
    for name, release in sorted(listed.items()):
        if name in installed:
            continue
        fragment = release.fragment
        hosts = fragment.get("hosts")
        hosts = hosts if isinstance(hosts, list) else []
        if any(isinstance(suffix, str) and claims(at.host, suffix) for suffix in hosts) or answers(
                at, fragment.get("probe")):
            return (f"{at.host} answers as {plain(fragment.get('label'), name)}: install the {name} forge "
                    f"(`{this_command()} forge install {name}`), then press the button again.")
    return f"No forge in the package index answers at {at.host}: {by_name}."
