# Written by scripts/shared-modules.py from src/slipwai/feature_stages.py. Do not edit: edit the keel's module,
# run `make shared`, and commit both. A generated project has no slipwai to import, and both runtimes need
# this one — so there is one source and this copy, and `make check-shared` refuses a copy that has drifted.
"""Which feature is in hand, and whether the model and the split hold *that* feature yet.

Every stage above the chart once asked whether the project had the artifact: a model that names a slice, a
chart that names one, a storyboard anywhere under `specs/`. A first feature answers yes to all three for
every feature after it, so a further feature that had only its specification was launched straight past its
storyboard, its model and its split: the launch read the finished feature's chart, cast off a fleet with
nothing to start, and said it had continued the build.

The model is global and there is one chart per project, so a slice says which feature it belongs to
(`feature: <the directory under specs/>`), and the chart carries it. A slice that says nothing belongs to
the feature the chart is written under — which is every slice written before this, so a project with one
feature reads exactly as it did.

Read as text, as `passage.names_slices` is and for its reason: the keel reads no YAML.

Carried into a generated project as `scripts/agents/feature_stages.py` (`scripts/shared-modules.py`), where
`launch.py`, `model.py` and `surfaces.py` ask the same questions: one reading, or the board and the script it
runs disagree about whether a feature is split. So this imports nothing but the standard library.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

MODEL = "docs/event-model/model.yaml"
#: Beside an intake idea's brief: the feature it is more work for (`project/intake.py`'s `EXTENDS`).
EXTENDS = "extends"
#: Beside it, where a person asked for an order: the number of the feedback whose idea this one is planned after.
AFTER = "after"


def specifications(root: Path) -> list[Path]:
    specs = root / "specs"
    return sorted(specs.glob("*/spec.md")) if specs.is_dir() else []


def charts(root: Path) -> list[Path]:
    specs = root / "specs"
    return sorted(specs.glob("*/chart.yaml")) if specs.is_dir() else []


def in_hand(root: Path) -> Path | None:
    """The feature the steps above the chart are about: the one `.specify/feature.json` names, else the only
    specification no chart holds yet, else the only specification; None where nothing says which."""
    try:
        held = json.loads((root / ".specify/feature.json").read_text(encoding="utf-8"))
        named = (root / str(held.get("feature_directory") or "")).resolve()
        if named.is_relative_to(root.resolve()) and (named / "spec.md").is_file():
            return named
    except (OSError, ValueError, AttributeError):
        pass
    specs = specifications(root)
    uncharted = [path.parent for path in specs if not (path.parent / "chart.yaml").is_file()]
    if len(uncharted) == 1:
        return uncharted[0]
    return specs[0].parent if len(specs) == 1 else None


def name_in_hand(root: Path) -> str:
    """`in_hand` by its directory name, or `""`."""
    found = in_hand(root)
    return found.name if found is not None else ""


def claims(page: Path, key: str = "feature") -> tuple[set[str], bool]:
    """The features a model's or a chart's slices name, and whether any slice names none.

    A model lists its slices (`- id: S1`), a chart maps them by id; both are read. `feature:` counts only as
    a slice's own key, never one nested inside a frame. `key` reads another of a slice's own keys the same way:
    `intake`, which names the idea a slice was added for (`extension_in_hand`).
    """
    named: set[str] = set()
    unnamed = False
    for said in keyed(page, key).values():
        if said:
            named.add(said)
        else:
            unnamed = True
    return named, unnamed


def keyed(page: Path, key: str) -> dict[str, str]:
    """Each slice of a model or a chart by its id, with the value of one of its own keys, or `""`."""
    try:
        text = page.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    lines = [line for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    start = next((index for index, line in enumerate(lines) if line.startswith("slices:")), None)
    if start is None:
        return {}
    rest = lines[start].partition(":")[2].strip()
    if rest:  # written on one line: nothing in it can be read as a slice's own key
        return {} if rest in ("[]", "{}", "null", "~") else {"": ""}
    block: list[str] = []
    for line in lines[start + 1:]:
        if not line.startswith((" ", "-")):
            break
        block.append(line)
    if not block:
        return {}
    depth = len(block[0]) - len(block[0].lstrip())
    listed = block[0].lstrip().startswith("-")
    items: list[tuple[str, list[str]]] = []
    for line in block:
        indent = len(line) - len(line.lstrip())
        if indent == depth and (not listed or line.lstrip().startswith("-")):
            # A list item's first key is on the line with the dash; read it where its other keys are.
            items.append(("", [" " * (depth + 2) + line.lstrip()[1:].lstrip()]) if listed
                         else (line.strip().rstrip(":").strip("'\""), []))
        elif items:
            items[-1][1].append(line)
    pattern = re.compile(rf"{re.escape(key)}:\s*(?P<name>.*?)\s*$")
    found: dict[str, str] = {}
    for number, (ident, item) in enumerate(items):
        keys = min((len(line) - len(line.lstrip()) for line in item), default=0)
        said, named = "", ident
        for line in item:
            if len(line) - len(line.lstrip()) != keys:
                continue
            if (held := pattern.match(line.strip())) is not None:
                said = held.group("name").strip("'\"")
            elif listed and (held := re.match(r"id:\s*(?P<id>.*?)\s*$", line.strip())) is not None:
                named = held.group("id").strip("'\"")
        found[named or f"#{number}"] = "" if said in ("null", "~") else said
    return found


def home(root: Path) -> str:
    """The feature the slices that name none belong to: the one the chart is written under, else the first
    with a specification. A chart under a directory with no specification (`specs/model/`) is nobody's."""
    for chart in charts(root):
        if any(claims(chart)) and (chart.parent / "spec.md").is_file():
            return chart.parent.name
    specs = specifications(root)
    return specs[0].parent.name if specs else ""


def modelled_for(root: Path, feature: str) -> bool:
    """Whether the event model holds a slice of `feature`."""
    named, unnamed = claims(root / MODEL)
    return bool(feature) and (feature in named or (unnamed and feature == home(root)))


def split_for(root: Path, feature: str) -> bool:
    """Whether a chart holds a slice of `feature`, which is what a captain is lit for."""
    if not feature:
        return False
    for chart in charts(root):
        named, unnamed = claims(chart)
        own = chart.parent.name if (chart.parent / "spec.md").is_file() else home(root)
        if feature in named or (unnamed and feature == own):
            return True
    return False


def split_written(root: Path, feature: str) -> bool:
    """Whether `feature` is split: a chart holds its slices *and* its split wrote `story-split.md`.

    The chart alone was the whole of "split", and on the event-modelling profile `make chart` puts the slices
    there from the model before the split has run. One launch charted, skipped the document because the model
    already held the order, and cast off a fleet with no slice graph, no surfaces and states per slice and
    nothing for a card to be called by. The document is the split's own output
    (`skills/story-splitting/SKILL.md`): without it the split has not run, whatever the chart holds.
    """
    return split_for(root, feature) and (root / "specs" / feature / "story-split.md").is_file()


def charted_unsplit(root: Path) -> str:
    """The feature in hand where a chart holds its slices and its split wrote no document, or `""`: there is
    a launch to finish and nothing to cast off, whatever the chart holds."""
    named = name_in_hand(root)
    return named if named and split_for(root, named) and not split_written(root, named) else ""


def approved_for(root: Path, feature: str) -> bool:
    """Whether a person has given `feature`'s storyboard its verdict and parked nothing: a state approved, or
    the written answer that it has no surface. What the model is made from, so what the model waits on."""
    try:
        said = (root / "specs" / feature / "mockups" / "mock-states.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return bool(feature) and ("\u2014 approved" in said or "surfaces: none" in said) and "\u2014 parked" not in said


def extension_in_hand(root: Path) -> tuple[str, str]:
    """More work for a feature already specified, waiting for its slices: the feature and the idea's slug.

    An idea under `docs/intake/<slug>/` with an `extends` file names the feature it is more work for. Its
    slices are added to that feature — each with `feature: <it>` and `intake: <slug>` — so a feature that is
    modelled and split already is not modelled or split *for this work* until a slice names the idea. The
    earliest such idea whose slices are not charted yet; `("", "")` where there is none. A hand-written
    `routed` file is not read here: that work was charted by hand before the board could drive it.
    """
    home = root / "docs/intake"
    owed: list[tuple[str, Path]] = []
    for folder in sorted(path for path in home.iterdir() if path.is_dir()) if home.is_dir() else []:
        try:
            named = (folder / EXTENDS).read_text(encoding="utf-8").strip().splitlines()[0].strip()
        except (OSError, IndexError):
            continue
        if named and (root / "specs" / named / "spec.md").is_file() and not extension_split(root, folder.name):
            owed.append((named, folder))
    # In the order a person asked for, where they asked: an idea planned `after` another waits for that one's
    # slices. Where every idea left waits on another, the earliest goes anyway, so an order cannot stop the work.
    free = [(named, folder) for named, folder in owed if not waits_on(root, folder)]
    for named, folder in (free or owed)[:1]:
        return named, folder.name
    return "", ""


def waits_on(root: Path, folder: Path) -> str:
    """What an idea planned after another is still waiting for, or `""`: the idea its `after` file names by the
    number of the feedback it came from, while that one's slices are not charted — or that feedback itself,
    while a person has neither confirmed nor dropped it."""
    try:
        number = (folder / AFTER).read_text(encoding="utf-8").strip().splitlines()[0].strip()
    except (OSError, IndexError):
        return ""
    for other in sorted(path for path in folder.parent.iterdir() if path.is_dir() and path != folder):
        try:
            if (other / "feedback").read_text(encoding="utf-8").strip() == number:
                return "" if extension_split(root, other.name) else other.name
        except OSError:
            continue
    for record in sorted((root / "docs/feedback").glob(f"{number}-*.md")):
        try:
            head = record.read_text(encoding="utf-8").partition("\n---")[0]
        except OSError:
            continue
        return "" if re.search(r"^(confirmed|dropped):", head, re.MULTILINE) else f"feedback {number}"
    return ""


def extension_modelled(root: Path, slug: str) -> bool:
    """Whether the model holds a slice added for this idea."""
    return bool(slug) and slug in claims(root / MODEL, "intake")[0]


def extension_split(root: Path, slug: str) -> bool:
    """Whether the chart holds this idea's slices: each the model added for it, or, with no model, any that
    names it."""
    if not slug:
        return False
    wanted = {ident for ident, said in keyed(root / MODEL, "intake").items() if said == slug}
    charted: set[str] = set()
    for chart in charts(root):
        found = keyed(chart, "intake")
        if not wanted and slug in found.values():
            return True
        charted |= set(found)
    return bool(wanted) and wanted <= charted


def work_in_hand(root: Path) -> tuple[str, str]:
    """What the steps above the chart are about: a new feature not yet split, else more work for one that is
    (`extension_in_hand`), else the feature in hand. The feature and, for more work, the idea's slug."""
    named = name_in_hand(root)
    if named and not split_for(root, named):
        return named, ""
    extended, slug = extension_in_hand(root)
    return (extended, slug) if slug else (named, "")
