"""Hand-over from a brief: what the start page settles from the folder, and what it says before asking anything.

A person who has just finished a brief on the first page has answered everything in plain words. The start
page used to meet them with the same seventeen questions it asks anyone, language and store and write
model among them. What the brief settles is read off the folder here: the project's name from the sketch's,
a browser app from whether the brief drew surfaces, who signs in from *Who runs it*, the service's purpose
from the brief's own first paragraph, the agent from the Settings tab. What the brief cannot settle is the
builder's — language, store, write model — and those come from a quickstart: the one *Where it runs* names,
where this machine can reach it, and otherwise the smallest start, the laptop quickstart's answers: one
service on this machine, a real store in one file, nothing to install. The page says all of it in a few
lines, with one button to make it and one to change something.

One builder's choice a brief may settle: the kind of app, where the product decides it. A product that has
to be installed on a phone is not a matter of taste, and a hand-over that answered it with the usual browser
app would start a project that has to be started again. So a `- Built as:` line naming a browser app this
machine can write is that app, and the smallest start is then written in that app's own language where its
family writes services too: one toolchain to install and gate, not two.

**Where it runs and how it goes live are the two things the page asks.** A person has to see them before the
project exists, and pick: a brief says who uses it and seldom where, and whether a change goes live by itself
is nobody's to guess. So the brief, or this machine's policy, only decides what is picked first.

Where it runs has to be settled here. A deployment's shape can be moved after generation; the place it
deploys to cannot, so a brief that named a cloud and was generated on the laptop would have to start again.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from . import goes_live, who_builds, who_opens
from .board_settings import chosen as agent_chosen
from .board_settings import read
from .brief_check import clouds, sections, service, shape_of
from .browser_app import frontend_menu
from .catalog import (
    CATALOG,
    axis_default,
    axis_options,
    axis_required,
    default_language,
    families,
    framework_of,
)
from .design_docs import briefed, played
from .identity import EVERYONE, INTERNAL, STAFF, WHO, absent, asks
from .interview_page import chosen, extensions_offered
from .language_directory import directory
from .language_install import builtin, installed
from .loaded_targets import answer, loaded
from .machine_policy import preferred_target, repository
from .quickstart import Quickstart, answered, carried, find
from .shell_environment import login_environment
from .target_protocol import TOOLS
from .targets import managed, offered_backends

#: On the page's own answers: that a person picked where it runs, so no line explains the pick.
PICKED = "picked"
#: The builder's defaults for a project that starts from a brief: the smallest start there is.
BASE = "laptop-trial"
SLUG = re.compile(r"[^a-z0-9._-]+")
#: What the quickstart's answers are called, in a person's words, for the lines the page says.
STORES = {"sqlite": "a real store in one file", "memory": "no store kept between runs", "postgres": "Postgres"}
TRUTH = {"events": "keeping every change as its history", "state": "keeping current state"}
PLACES = {"none": "on this machine, deployed nowhere", "existing": "on infrastructure somebody else runs"}
#: Another team's platform, as the quickstart that starts there; a staff screen there is the internal tool.
#: A cloud starts from the carried quickstart that targets it. Nowhere, or not said, is `BASE`.
PLATFORM = "existing-platform-service"
STAFF_TOOL = "internal-tool"


def starts(place: str) -> str:
    """The carried quickstart a brief's place starts from, or `""` for one that starts from `BASE`."""
    if place == "platform":
        return PLATFORM
    if place not in clouds():
        return ""
    return next((name for name in carried() if answered(find(name)).get("target") == place), "")


def short_of(one: Quickstart) -> list[str]:
    """What this machine lacks to start where a quickstart does, in plain words; nothing where it lacks nothing.

    Its languages and its target installed, and the target's own tools on the PATH a login shell has — the
    board is started at login, with less of a PATH than a terminal. Signing in is the target's to check,
    which its setup script does when `./init` runs."""
    have = {*families(), *installed(directory()), *builtin()}
    lacking = [f"the {each.name} language" for each in one.languages if each.name not in have]
    return [*lacking, *place_short_of(answered(one).get("target", ""))]


def place_short_of(target: str) -> list[str]:
    """What this machine lacks to start on a target: its package, and its own tools."""
    lacking: list[str] = []
    if target in CATALOG["targets"] and not managed(CATALOG, target):
        return lacking
    if target not in loaded():
        return [*lacking, f"the {target} target"]
    path = login_environment().get("PATH")
    return [*lacking, *(str(why).split(" — ")[0] for command, why, _where in answer(target, TOOLS, ())
                        if shutil.which(command, path=path) is None)]


def destination(found: dict, pages: bool) -> tuple[str, str]:
    """The quickstart to start from, and the line saying why it is not the one the brief named, or `""`.

    Another team's platform is a service joining it — or, for a staff screen, the internal tool. A place
    this machine cannot reach yet starts on the laptop and says what it needs, rather than generating a
    project that cannot be bootstrapped from here; that line is what the board installs from, later."""
    place = str(found.get("runs_on") or "")
    name = starts(place)
    if not name:
        return BASE, ""
    if name == PLATFORM and found.get("used_by") == "staff" and pages:
        name = STAFF_TOOL
    lacking = short_of(find(name))
    if not lacking:
        return name, ""
    needs = lacking[0] if len(lacking) == 1 else ", ".join(lacking[:-1]) + " and " + lacking[-1]
    said = (clouds().get(place) or str(found.get("runs_named") or place)
            if place in clouds() else "a platform another team runs")
    return BASE, (f"You said {said}. This machine cannot start there yet: it needs {needs}. "
                  f"Starting on this machine for now.")


def settled_place(found: dict, pages: bool, picked: str = "") -> tuple[str, str, str]:
    """The quickstart to start from, the target it goes to, and the line saying why that is not the place named.

    What a person picked on the page is where it goes. Otherwise the brief's place; otherwise the one this
    machine's policy names; otherwise this machine. Only a place the brief itself names starts from the quickstart
    carried for it, whose language and framework somebody chose for that place; any other is the smallest start
    moved there (`moved`), in the language the brief's app is written in."""
    named = str(found.get("runs_on") or "")
    if picked and picked != named:
        return BASE, picked, ""
    start, why = destination(found, pages)
    if start != BASE or why:
        return start, answered(find(start)).get("target", "none"), why
    # "Nowhere yet" that the drawing proposed is nobody's word, and does not outrank where projects here go.
    said = named and not found.get("runs_guessed")
    place = named if named in clouds() else "" if said else preferred_target()
    if not place:
        return BASE, "none", ""
    if lacking := place_short_of(place):
        return BASE, "none", (f"This machine cannot start on {goes_live.place(place)} yet: it needs "
                              f"{' and '.join(lacking)}. Starting on this machine for now.")
    return BASE, place, ""


def moved(held: dict[str, str], target: str) -> None:
    """The smallest start, taken to a place it was not written for: each answer that place cannot be given is the
    catalogue's own default there. Who signs people in is not picked: how a product's people sign in is its
    owner's to say, so the page says that nothing does yet."""
    held["target"] = target
    if not managed(CATALOG, target):
        return
    if not set(families().get(held.get("language", ""), ())) & set(offered_backends(CATALOG, target)):
        held.pop("language", None)
    backend = chosen(held)["backend"]
    for axis, spec in CATALOG["axes"].items():
        options = axis_options(axis, backend, target)
        offered = [one for one in options if one != spec["absent"]] if axis_required(axis, target) else options
        if held.get(axis) not in offered:
            held[axis] = axis_default(axis, backend, target)


def app_of(found: dict, pages: bool) -> tuple[str, str]:
    """The browser app a brief gets, and the line saying why it is not the one the brief named, or `""`.

    None where the brief drew no surfaces. The one `- Built as:` names where this machine can write it,
    found as a whole word, so a name that only begins another's is not that one. Otherwise the catalogue's
    own default, which family ships it being the catalogue's to say — with a line where the brief named
    something this machine cannot write, as a place it cannot reach has one."""
    offered, default, _ = frontend_menu()
    if not pages:
        return "none", ""
    named = str(found.get("built_as") or "")
    if not named:
        return default, ""
    chosen = next((name for name in offered if name != "none"
                   and re.search(rf"(?<![a-z0-9-]){re.escape(name)}(?![a-z0-9-])", named)), "")
    if chosen:
        return chosen, ""
    instead = "with no browser app" if default == "none" else f"as {default}"
    return default, (f"You said it is built as {named}. This machine cannot write that kind of app yet. "
                     f"Starting {instead} for now.")


def slug_of(folder: Path) -> str:
    """The project's name, from the sketch's: the folder is `<sketch>/brief`, or named for the product."""
    name = folder.parent.name if folder.name == "brief" and folder.parent.name else folder.name
    return SLUG.sub("-", name.lower()).strip("-.") or "product"


def purpose_of(document: Path | None) -> str:
    """The brief's own first paragraph after its title: the one sentence, as the service's purpose."""
    if document is None:
        return ""
    head = next((text for title, text in sections(document) if title == ""), "")
    body = re.sub(r"^#.*$", "", head, flags=re.MULTILINE).strip()
    paragraph = re.split(r"\n\s*\n", body)[0].replace("\n", " ").strip() if body else ""
    return paragraph[:300]


def answers(folder: Path, picked: str = "") -> dict[str, str]:
    """Every answer the start page can give itself from this brief, over the quickstart's it starts from.
    `picked` is where a person said it runs, on the page this fills in."""
    try:
        document, rest = briefed(folder)
    except Exception:  # noqa: BLE001 — a folder that will not sort is still one the form can be given
        document, rest = None, []
    pages = [one for one in rest if one.parent.name == "surfaces" and one.suffix.lower() == ".html"]
    found = service(document) if document else {}
    start, target, _why = settled_place(found, bool(pages), picked)
    held = dict(answered(find(start)))
    held["brief"] = str(folder)
    held["name"] = slug_of(folder)
    held["frontend"] = app_of(found, bool(pages))[0]
    # The smallest start names a language only because its quickstart has to name one, so the hand-over does
    # not take it. Where there is an app, its family's is the one already needed, so the service is written in
    # it too; with no app, the catalogue's own default. A place's own quickstart keeps its language: that one
    # was chosen for the place.
    if start == BASE:
        family = CATALOG["frontends"].get(held["frontend"], {}).get("family")
        held["language"] = family if family in families() else default_language()
    held[WHO] = STAFF if found.get("used_by") == "staff" else EVERYONE
    if held.get("target") != target:
        moved(held, target)
    if goes_live.asks(target):
        held[goes_live.LIVE] = goes_live.suggested(str(folder))
    if who_opens.rows(target):
        held[who_opens.OPENS] = who_opens.opens({"brief": str(folder)}, target)
    if managed(CATALOG, target):
        held["repository"] = repository(held["name"])
    words = held["name"].split("-")
    held["service-name"] = words[-1] if len(words) > 1 and len(words[-1]) > 2 else held["name"]
    held["purpose"] = purpose_of(document)
    agent = agent_chosen(read())
    if agent is not None and agent.able:
        held["init"] = agent.key
    # Every extension this machine has, ticked: the hand-over is the one start where nobody has read a menu,
    # and a project that quietly had none was the omission `./init`'s silent menu used to make.
    held["extensions"] = ",".join(key for key, _, _ in extensions_offered())
    return held


def signs_in(held: dict[str, str]) -> str:
    """Who signs in, and whether anything makes them yet. The page said "the people who work here, and nobody
    else" of a project with no sign-in at all; deployed, that is an open door described as a locked one."""
    # A place that decides who can open what is deployed there says it itself.
    if said_there := who_opens.says(held, held.get("target", "")):
        return said_there
    who = "the people who work here" if held.get(WHO) == STAFF else "everyone it is for"
    given = {axis: held.get(axis) or absent(axis) for axis in asks(held.get(WHO) or EVERYONE)}
    issuer = next((one for axis, one in given.items() if one != absent(axis)), "")
    open_door = (" Until then anyone who has its address can open it."
                 if managed(CATALOG, held.get("target", "")) else "")
    if not issuer:
        return f"For {who}, and nothing signs them in yet.{open_door}"
    axis = next(axis for axis, one in given.items() if one == issuer)
    label = str(CATALOG["axes"][axis]["options"].get(issuer, {}).get("label", issuer))
    provider = label.split(" — ")[0]
    # The external login is the browser app's and works; whether the service checks what it is handed is a
    # framework's to do, and a service with none has it still to write.
    if axis != INTERNAL and "NOT implemented" in label and framework_of(chosen(held)["backend"]) is None:
        return (f"Signed in by {who}, through {provider}, in the browser. The service does not check who is calling "
                f"it yet: that has to be built before real data goes in.")
    if axis == INTERNAL and "NOT implemented" in label:
        return (f"For {who}. {provider} is set up for them, but the sign-in itself is not written: it has to be "
                f"built before real data goes in.{open_door}")
    return f"Signed in by {who}, through {provider}."


def said(held: dict[str, str]) -> list[str]:
    """What the page says it will make, in a few lines a person reads before pressing."""
    folder = Path(held.get("brief") or ".")
    try:
        document, rest = briefed(folder)
    except Exception:  # noqa: BLE001
        document, rest = None, []
    pages = [one for one in rest if one.parent.name == "surfaces" and one.suffix.lower() == ".html"]
    found = service(document) if document else {}
    lines = []
    target = held.get("target", "")
    shape = shape_of(found)
    if not shape:
        lines.append("Who runs it is not said yet; the first build starts small, one environment.")
    elif managed(CATALOG, target):
        # Not how big it is or where: the page asks both under these lines, and what is picked there stands.
        down = "an annoyance" if found["when_down"] == "annoyance" else "an emergency"
        lines.append(f"For {found['used_by']}, {down} when it is down.")
    else:
        # Sized only where something is deployed: on the laptop, the size is what it will be when it goes live.
        down = "an annoyance" if found["when_down"] == "annoyance" else "an emergency"
        size = "one environment" if shape == "skiff" else "the full stack, with a staging environment"
        lines.append(f"For {found['used_by']}, {down} when it is down: when it goes live it will be {size}.")
    note = "" if held.get(PICKED) else settled_place(found, bool(pages))[2]
    if note:
        lines.append(note)
    play = " and the prototype you played, which the surfaces follow" if played(folder) else ""
    drawn = f"drawn from the brief's {len(pages)} surface{'s' if len(pages) != 1 else ''}{play}"
    frontend = held.get("frontend", "none")
    named, missing = app_of(found, bool(pages))
    if missing:
        lines.append(missing)
    if frontend == "none":
        lines.append("No browser app: the brief draws no surfaces.")
    elif found.get("built_as") and frontend == named and not missing:
        # The kind the brief named, in the words its package offers it by: the label, before its detail.
        kind = str(CATALOG["frontends"].get(frontend, {}).get("label") or frontend).split(" — ")[0]
        lines.append(f"An app built as {kind}, as the brief says, {drawn}.")
    else:
        lines.append(f"A browser app, {drawn}.")
    store = STORES.get(held.get("persistence", ""), held.get("persistence", ""))
    target = held.get("target", "")
    # A place that is a package says its own name: the catalogue's label for it, never a word of this keel's.
    place = PLACES.get(target) or f"on {goes_live.place(target)}"
    lines.append(f"One service, {held.get('service-name', 'service')}, in {held.get('language', '')} with {store}, "
                 f"{TRUTH.get(held.get('write-model', ''), '')}, {place}.")
    lines.append(signs_in(held))
    lines.append(who_builds.says(held)
                 if held.get("init") else "./init is left for you to run in a terminal.")
    return lines
