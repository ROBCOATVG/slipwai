"""A storyboard a person turned down, drawn again over the Agent Client Protocol.

The project's own script tells a redraw from a first drawing: `SLIPWAI_REDRAW`, the reason as the brief, a check
that something changed, and the old verdicts put aside. A drawing run from the board did none of it. The agent was
asked for the same command, found its drawings there and ended its turn, and the board called that drawn.
"""
from __future__ import annotations

import re
import time
from pathlib import Path

from .drawn import digest
from .passage import disapproved

RETIRED = "disapproved.md"
PARKED = re.compile(r"^-\s.*?— parked:\s*(?P<why>.+?)(?:\s*\((?:decided by [^)]*|proposed[^)]*)\))?\s*$", re.MULTILINE)


def home_of(root: Path, feature: str) -> Path:
    return root / "specs" / feature / "mockups"


def reason(root: Path, feature: str) -> str:
    """Why the storyboard of `feature` was turned down, or `""` where it was not."""
    if not feature or disapproved(root) != feature:
        return ""
    found = PARKED.search((home_of(root, feature) / "mock-states.md").read_text(encoding="utf-8", errors="replace"))
    return found.group("why").strip() if found else ""


def words(feature: str, why: str) -> str:
    """What the session is told besides its command, where this is a redraw."""
    return "\n\n".join((
        f"This is a redraw (`SLIPWAI_REDRAW=1`): a person looked at the storyboard of {feature} and disapproved it. "
        "Their reason:",
        f"> {why}",
        f"The drawings under specs/{feature}/mockups/ are the ones they turned down, so the stage is not done because "
        "they are there. Change every page the reason concerns, and storyboard.html with them, and leave the rest as "
        f"it was. Where the reason goes against specs/{feature}/spec.md, the person's reason wins: change the story, "
        "the scenarios, the requirements and the success criteria it contradicts as well, or the next stage builds "
        "what they said no to. Say both under `## Redrawn` in research.md. Leave mock-states.md alone: the board puts "
        "it aside once the redraw lands."))


def pages(root: Path, feature: str) -> dict[str, str]:
    """Every drawing and stylesheet of the storyboard, by what it says."""
    home = home_of(root, feature)
    return {path.name: digest(path, raw=True) for kind in ("*.html", "*.css") for path in home.glob(kind)}


def untouched(root: Path, feature: str, before: dict[str, str]) -> str:
    """What a redraw that changed no drawing says, or `""` where one did."""
    if pages(root, feature) != before:
        return ""
    return (f"Nothing under specs/{feature}/mockups/ was redrawn, so the disapproval stands: change the drawings to "
            "answer its reason.")


def retire(root: Path, feature: str) -> None:
    """The verdicts on the old drawing put aside, so the new one waits on its own. Kept for their reason, in the
    file and the words the project's script keeps them in."""
    if disapproved(root) != feature:
        return
    home = home_of(root, feature)
    log, verdicts = home / RETIRED, home / "mock-states.md"
    before = log.read_text(encoding="utf-8") if log.is_file() else "# Disapproved storyboards\n"
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    log.write_text(f"{before.rstrip()}\n\n## Redrawn {stamp}\n\n{verdicts.read_text(encoding='utf-8').strip()}\n",
                   encoding="utf-8")
    verdicts.unlink()
