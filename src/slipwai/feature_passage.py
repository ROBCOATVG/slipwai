"""The step strip for the feature in view: where that feature is, not where the project is.

The strip at the top of the Voyage read the project: its PRD, its constitution, and the stages of whichever
feature was "in hand". On a project with several features it said the same thing whichever one a person
chose from the rail, so a feature built weeks ago and an idea handed in that morning both showed the fleet
at work on a third. One project's owner chose each in turn and saw nothing move.

So a window about one feature draws that feature's own steps: handed in, assessed, specified, its storyboard,
its model, its split, its slices, accepted — each from what the board already read of it. **An idea has a
strip too**, from the moment it is handed in: it is selected from the rail like any feature and its steps say
it is being assessed, by a session now or waiting for one, and what it waits on. All features keeps the
project's strip, which is the one that is about all of them.

The buttons under the strip are the project's — Continue the build, Draw the storyboard — and act on the
feature in hand, so they are offered only in that feature's window (`flags_for`).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .feature_fold import Feature
from .feature_stages import approved_for, name_in_hand
from .passage import EVENT_PROFILE, Stage, profile_of

#: The flags of the project's own buttons: shown in the window of the feature they act on, and no other.
BUTTONS = ("launchable", "castable", "drawable", "modelable", "draftable")


def assessing(feature: Feature, receipt: dict | None, mends: dict[str, Any]) -> Stage:
    """An idea's one live step: a session on it now, its branch being mended, a yes it waits for, or its turn."""
    said = receipt or {}
    running = said.get("step") == "assess" and not said.get("done") and feature.name[:24] in str(said.get("about", ""))
    mend = next((one for branch, one in mends.items() if branch.startswith("assess/") and isinstance(one, dict)
                 and branch.removeprefix("assess/")[:24] == feature.name[:24]), None)
    detail = feature.detail or "not assessed yet"
    if running:
        return Stage("assessed", "Assessment", "working", "", "its verdict, and a specification where it is worth one",
                     "a session is assessing it now: open the board session to follow it")
    if mend and mend.get("at") in ("mending", "handed", "waiting"):
        return Stage("assessed", "Assessment", "working", "", "its work to pass the full check",
                     "assessed; its branch did not pass the full check and is being mended")
    if mend and mend.get("at") == "left":
        return Stage("assessed", "Assessment", "attention", "", "you to land it again or ask the merge agent",
                     "assessed; its branch did not pass the full check and could not be mended")
    if "waiting" in detail:
        return Stage("assessed", "Assessment", "waiting", "", "your yes on the Ingest a feature tab", detail)
    if feature.state == "assessing":
        # Agreed, and no session on it: one that was never started, or one the board's restart ended. It read
        # as working, so an idea nothing was assessing looked like one that was, for as long as nobody pressed.
        return Stage("assessed", "Assessment", "waiting", "",
                     "you to press Continue the next feature on the Ingest a feature tab",
                     f"no session is assessing it — {detail}")
    return Stage("assessed", "Assessment", "todo", "", "its verdict, and a specification where it is worth one", detail)


def stages_of(root: Path, feature: Feature, rows: list[dict[str, str]], held: set[str],
              receipt: dict | None = None, mends: dict[str, Any] | None = None) -> list[Stage]:
    """One feature's steps, in order, each with where it stands."""
    name = feature.name
    todo = "todo"
    found = [Stage("handed", "Handed in", "done", f"docs/intake/{feature.idea}/" if feature.idea else f"specs/{name}/",
                   "nothing: it is here", "what was asked for, in your words")]
    if feature.idea:
        found.append(assessing(feature, receipt, mends or {}))
        found += [Stage(key, title, todo, "", after, "") for key, title, after in (
            ("specification", "Specification", "its assessment"), ("storyboard", "Storyboard", "its specification"),
            ("split", "Split", "its storyboard's verdict"), ("slices", "Slices", "its split"),
            ("accepted", "Accepted", "its slices"))]
        return found
    found.append(Stage("assessed", "Assessment", "done", "", "nothing", "worth building"))
    spec = (root / "specs" / name / "spec.md").is_file()
    found.append(Stage("specification", "Specification", "done" if spec else todo, f"specs/{name}/spec.md",
                       "its storyboard", "" if spec else "no specification yet"))
    drawn = (root / "specs" / name / "mockups").is_dir()
    approved = approved_for(root, name)
    found.append(Stage("storyboard", "Storyboard", "done" if approved else "waiting" if drawn else todo,
                       f"specs/{name}/mockups/", "your verdict on the Screens tab" if drawn and not approved
                       else "its model", "approved" if approved else "drawn: waiting for your verdict" if drawn
                       else "not drawn yet"))
    count = len(feature.slices)
    if profile_of(root) == EVENT_PROFILE:
        found.append(Stage("model", "Event model", "done" if count else todo, "docs/event-model/model.yaml",
                           "its split", "modelled" if count else "not modelled yet"))
    found.append(Stage("split", "Split", "done" if count else todo, f"specs/{name}/chart.yaml", "its slices",
                       f"{count} slice{'s' if count != 1 else ''}" if count else "not split into slices yet"))
    mine = [row for row in rows if row.get("slice") in set(feature.slices)]
    waiting = sum(1 for row in mine if row["slice"] in held)
    working = sum(1 for row in mine if row.get("state") == "working" and row["slice"] not in held)
    said = " · ".join(part for part in (f"{feature.done} of {count} done", f"{working} building" if working else "",
                                        f"{waiting} waiting on you" if waiting else "") if part)
    state = (todo if not count else "done" if feature.done >= count else "waiting" if waiting
             else "working" if working else todo)
    found.append(Stage("slices", "Slices", state, "deck logs", "your answer on the Needs you tab" if waiting
                       else "the fleet", said if count else "none yet"))
    owed = len(feature.owed)
    if feature.built and owed and not feature.finished:
        # Built, with things still owed: its own step, so the box under the strip says to read and settle
        # them and not to watch demos that were given their verdict long ago.
        found.append(Stage("owed", "Owed", "attention", "the Owed tab", "Close feature, which settles each",
                           f"built · {owed} owed: read them on the Owed tab"))
    else:
        found.append(Stage("accepted", "Accepted", "done" if feature.built else todo, "accepted lines", "nothing",
                           "finished" if feature.built else "after its slices"))
    return found


def flags_for(root: Path, feature: Feature, flags: dict[str, Any]) -> dict[str, Any]:
    """The project's buttons, in the window of the feature they act on; switched off in any other, where
    pressing one would move a feature the person is not looking at."""
    if not feature.idea and feature.name == name_in_hand(root):
        return flags
    return {**flags, **dict.fromkeys(BUTTONS, False), "held": ""}
