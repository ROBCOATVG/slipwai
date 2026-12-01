"""The stand-in Gitea's `FORGE`: the one script it ships, and no tools, as the published gitea package says."""
from __future__ import annotations

from slipwai.forge_protocol import SCRIPTS, TOOLS, Forge

FORGE = Forge(name="gitea", answers={SCRIPTS: {"scripts/forge.py": "scripts/forge.py"}, TOOLS: ()})
