"""Toy forge: the forge protocol, as this keel asks it.

The loader imports this module from the package directory and reads `FORGE`. Almost everything a keel needs
of a forge is in `forge.json` (the hosts, the credential, the identity, the CI dialect) or is a verb of
`scripts/forge.py`, which is the one implementation of every call to the forge's API. This module says which
files a project is given and which tools they need.
"""
from __future__ import annotations

from slipwai.forge_protocol import SCRIPTS, TOOLS, Forge

FORGE = Forge(
    name="toy-forge",
    answers={
        # What a project gets under `scripts/`, by the path it lands at. `scripts/forge.py` is owed.
        SCRIPTS: {"scripts/forge.py": "scripts/forge.py"},
        # The tools `scripts/forge.py` needs on the machine: (command, why, where to get it). A forge spoken
        # to over HTTP with the standard library needs none; one spoken to through its CLI names it here.
        TOOLS: (),
    },
)
