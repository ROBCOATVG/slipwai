"""Where a project goes to production, and what that takes off its menus.

A **target** is the place a generated project is deployed to. `none` means local only: `make verify` is the
end of the road. It is asked right after the foundation because it decides the menus that follow — an option
declares the targets it is offered under beside the backends it is implemented for, and the same filter that
keeps `fastify` off a Go project's menu keeps a file-bound store off a cloud one. A backend declares its
targets too, so a target can be limited to the backends that can be built into an image for it.

Two rows ship, and neither of them is a place: `none`, and `existing` — the project deploys somewhere the
keel does not own, as a repository the method was installed around already does, so it offers what `none`
offers, provisions nothing, and turns on the documentation of where it goes and the release-constraint rung
of `/sail` instead. Every row that *is* a place arrives as a package. A target the keel *manages*
(`"managed": true`) comes with its infrastructure and never before it — a catalog entry with nothing behind
it would generate projects claiming a destination they cannot reach, which is the half-ported shape this
factory refuses everywhere else — and since phase 10 that infrastructure travels inside the package. So the
check is the one the fact now supports: a managed row with no installed package of that name is refused,
naming the install, and the loader has already refused a package whose stacks are files it does not ship.

A target may `require` an axis: one that deploys an HTTP service proves the deploy by asking it for
`/health`, so `--http none` cannot be taken there. The axis's no-infrastructure answer stays
*offered* (an absent answer is offered everywhere, so a menu never comes up empty) and is refused when
chosen, naming both ways out.

A target may also `reserve` words a project's name cannot contain. A cloud names what it creates after the
project, and some of its services refuse their own brand inside those names — a hosted-login domain built as
`<project>-<environment>-staff` can be rejected outright for a word the project happens to carry. The name
is checked the moment the target is known, where it is still a choice, rather than partway through an apply
that has already created half a stack in somebody's account.

A cloud does not always refuse a word the same way, so `reserved` is a mapping from *how* to the words
refused that way rather than one flat list. One of them publishes three classes at once — two words refused
anywhere inside a name, about forty more only as whole words, and one only at the start — and a list that
means one of those cannot express the other two. The classes are `anywhere` (a substring), `word`
(delimited by `.`, `_`, `-` or an end of the name, since those are the separators a project name may
contain) and `prefix`. A target declares the classes it needs and omits the rest.

**No module in `src/slipwai/` names a cloud, and that is a gate rather than a habit.** There is no `aws`
here, no `azure`, no Cognito and no Fargate: every place a project can be deployed to is a package, and
every answer the keel used to hold a row of per place is a member that place answers for itself
(`target_protocol.py`, read through `loaded_targets.py`). `tests/test_no_cloud_named.py` is what holds it,
and it carries the eight lines in the keel where a cloud's name still appears — a CI system, the format of
a leaked access key, a JDK distribution — each with why taking the name out would make it worse.

Where an option is provisioned differently per target, that lives on the option under the target's key —
`{"provisions": "<what it becomes>"}` under that target's key — so the infrastructure generator
reads a declaration rather than a product name, exactly as the traits in `features.py` are read. The
declaration is the target package's own, folded in by `target_directory.merge_targets`.
"""
from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Mapping
from typing import Any

from .assets import PRUNER, this_command
from .errors import GenerationError
from .machine_policy import allowed, allows, preferred_target

# How a cloud refuses a word it has reserved. `anywhere` is a substring anywhere in the name, `word` is the
# whole word between the separators a project name may contain, and `prefix` is the start of the name only.
# Ordered as they are checked and as a message lists them: widest refusal first.
RESERVED_CLASSES = ("anywhere", "word", "prefix")
# A project name is `[a-z0-9][a-z0-9._-]*`, so a word it could carry is alphanumeric runs joined by one
# separator. `web.config` and `app_code` are reserved words with a separator inside them.
RESERVED_WORD = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*")
SEPARATORS = "._-"

def managed(catalog: dict, target: str) -> bool:
    """Whether the keel provisions and deploys this target — `infra/`, the images, the pipeline. `none`
    and `existing` are not managed: the first goes nowhere, the second goes somewhere the keel does not own."""
    return bool(catalog["targets"][target].get("managed"))


def validate_targets(catalog: dict, packaged: Collection[str] = ()) -> None:
    """The targets block, the default, and every backend's declaration of where it is offered.

    `packaged` is the targets that arrived as packages. A managed target arrives with its
    infrastructure and never before it, and since phase 10 that infrastructure travels inside the
    package: its stacks are its `TARGET`'s `shapes`, which the loader has already refused it for
    answering with files it does not ship. So a packaged target has been held to that rule somewhere
    stricter than here, and what is left for this check is the keel's own rows.
    """
    targets = catalog.get("targets")
    if not isinstance(targets, dict) or not targets:
        raise ValueError("catalog must define at least one production target")
    if "none" not in targets:
        raise ValueError("the targets must include none: local only is always an answer")
    for name, target in targets.items():
        if not target.get("label"):
            raise ValueError(f"target {name} must carry the label the prompt shows")
        required = target.get("requires", [])
        if not isinstance(required, list) or not set(required) <= set(catalog.get("axes", {})):
            raise ValueError(f"target {name} requires an axis the catalog does not define")
        if name == "none" and required:
            raise ValueError("the none target deploys nothing, so it cannot require an axis")
        reserved = target.get("reserved", {})
        if not isinstance(reserved, dict) or not set(reserved) <= set(RESERVED_CLASSES):
            raise ValueError(
                f"target {name}'s reserved words must be a mapping from how a word is refused "
                f"({', '.join(RESERVED_CLASSES)}) to the words refused that way"
            )
        for how, words in reserved.items():
            if not isinstance(words, list) or not words:
                raise ValueError(
                    f"target {name}'s reserved {how} words must be a non-empty list, or the class left out"
                )
            if not all(isinstance(word, str) and RESERVED_WORD.fullmatch(word) for word in words):
                raise ValueError(
                    f"target {name}'s reserved {how} words must be lowercase alphanumeric words, "
                    f"separated by '.', '_' or '-' as a project name may be, each one a name may not carry"
                )
        if reserved and not target.get("managed"):
            raise ValueError(
                f"target {name} provisions nothing, so it names nothing after the project and reserves no words"
            )
        if target.get("managed") and name not in packaged:
            raise ValueError(
                f"target {name} is managed — the keel provisions and deploys it — and no target package of "
                f"that name is installed, so there is nothing behind the row. A catalog entry with nothing "
                f"behind it generates projects claiming a destination they cannot reach; "
                f"`{this_command()} target install {name}` is what puts something there"
            )
    # The keel's own rows only. A package's `requires` reaches a project's pruner through the emission that
    # writes it there (`project.pruner`), so the keel's own copy has no row for it to disagree with.
    own = [name for name in targets if name not in packaged]
    if {name: tuple(targets[name].get("requires", [])) for name in own} != {
        name: tuple(PRUNER.TARGET_REQUIRES.get(name, ())) for name in own
    }:
        raise ValueError(
            "catalog and assets/backing-services/prune.py disagree about which axes a target requires"
        )
    default = catalog["default"].get("target")
    if default not in targets:
        raise ValueError(f"the default target '{default}' is not one this catalog defines")
    for name, backend in catalog["backends"].items():
        check_targets(f"backend {name}", backend, targets)


def check_targets(what: str, entry: dict, targets: dict) -> None:
    """An option or a backend says where it is offered: a non-empty subset of the catalog's targets."""
    declared = entry.get("targets")
    if not isinstance(declared, list) or not declared:
        raise ValueError(f"{what} must declare the targets it is offered under")
    if unknown := sorted(set(declared) - set(targets)):
        offered = ", ".join(sorted(targets))
        raise ValueError(
            f"{what} declares {'a target' if len(unknown) == 1 else 'targets'} the catalog does not "
            f"offer: {', '.join(unknown)}. The catalog offers {offered}"
        )
    # What the option is provisioned as under a target, keyed by the target's name. Only under a target the
    # option is offered under: a provisioning nothing can select is a claim nothing checks.
    for target in targets:
        provisioning = entry.get(target)
        if provisioning is None:
            continue
        if target not in declared:
            raise ValueError(f"{what} says how it is provisioned under {target}, where it is not offered")
        if not isinstance(provisioning, dict) or not provisioning.get("provisions"):
            raise ValueError(f"{what}'s {target} entry must say what it provisions")


def validate_axis_targets(catalog: dict, axis: str, spec: dict, packaged: Collection[str] = ()) -> None:
    """Every option says where it is offered, "nothing" is offered everywhere, and the default still resolves.

    The no-infrastructure answer has to be offered under every target so that an axis always has an answer
    there. And the default is held to the rule it already meets per backend: under a target where the axis
    offers something real, a default that is not offered there would fall back to nothing — a recommendation
    that silently stopped being made — so it is refused instead.

    The shipped pruner carries the same declaration, because a generated project's `./init` filters by it
    without this catalog to hand; the two are the two halves of one fact, checked here the way `FEATURES` is.
    """
    targets = catalog["targets"]
    absent = spec["absent"]
    for name, option in spec["options"].items():
        check_targets(f"{axis}/{name}", option, targets)
    if set(spec["options"][absent]["targets"]) != set(targets):
        raise ValueError(
            f"{axis}/{absent} means no infrastructure, so it must be offered under every target"
        )
    # Only the options the keel itself declares are mirrored: a package's option is written in one
    # place and copied into a project's pruner from there, so it has no second copy to drift from.
    # The keel's own targets only. A packaged target's offer reaches a project's pruner through the
    # emission that writes it there (`project.pruner`), so the keel's static copy has nothing to mirror.
    shipped = PRUNER.AXES.get(axis, {}).get("options", {})
    for name, option in spec["options"].items():
        if name in shipped and set(shipped[name]["targets"]) != set(option["targets"]) - set(packaged):
            raise ValueError(
                f"catalog and assets/backing-services/prune.py disagree about where {axis}/{name} is offered"
            )
    default = catalog["default"][axis]
    for target in targets:
        for backend in sorted(catalog["backends"]):
            named = default.get(backend) if isinstance(default, dict) else default
            if named is None or named == absent or named not in spec["options"]:
                continue  # nothing to resolve, or a defect validate_axes reports by name
            if target in spec["options"][named]["targets"]:
                continue
            offered = [
                name
                for name, option in spec["options"].items()
                if name != absent and backend in option["backends"] and target in option["targets"]
            ]
            if offered and backend in spec["options"][named]["backends"]:
                raise ValueError(
                    f"the {axis} default '{named}' is not offered under the {target} target, which can be "
                    f"given {', '.join(offered)}"
                )


def offered_backends(catalog: dict, target: str) -> list[str]:
    """The backends a project going to this target may be written on, in catalog order — none where this
    machine's policy does not allow the target, which is what keeps it off every list of targets."""
    if not allows("targets", target):
        return []
    return [name for name, backend in catalog["backends"].items() if target in backend["targets"]]


def first_target(catalog: dict, declared: list[str]) -> str:
    """Of the targets on offer, the one picked before anybody picks: this machine's policy's, where it names one
    that is on offer, else the catalogue's default, else the first."""
    preferred = (preferred_target(), str(catalog["default"]["target"]))
    return next((name for name in preferred if name in declared), next(iter(declared), preferred[1]))


def required_axes(catalog: dict, target: str) -> list[str]:
    """The axes this target cannot take the no-infrastructure answer to."""
    return list(catalog["targets"][target].get("requires", []))


def reserved(catalog: dict, target: str) -> dict[str, list[str]]:
    """The words this target's cloud refuses, keyed by how it refuses them, in `RESERVED_CLASSES` order."""
    declared = catalog["targets"][target].get("reserved", {})
    return {how: list(declared[how]) for how in RESERVED_CLASSES if how in declared}


def reserved_words(catalog: dict, target: str) -> list[str]:
    """Every word a project's name may carry no part of, whichever way the target's cloud refuses it."""
    return [word for words in reserved(catalog, target).values() for word in words]


def carries(how: str, word: str, name: str) -> bool:
    """Whether this name falls foul of that word, refused that way."""
    if how == "anywhere":
        return word in name
    if how == "prefix":
        return name.startswith(word)
    delimiter = f"[{re.escape(SEPARATORS)}]"
    return re.search(rf"(?:^|{delimiter}){re.escape(word)}(?:{delimiter}|$)", name) is not None


# What the refusal says the cloud does with the word, in the sentence the message builds.
REFUSES = {
    "anywhere": "contains '{word}', which the {target} target reserves anywhere in a name",
    "word": (
        "uses '{word}' as a word, which the {target} target reserves: a name carries it as a word when "
        "it stands between the start or end of the name and one of '.', '_' or '-'"
    ),
    "prefix": "starts with '{word}', which the {target} target reserves at the start of a name",
}


def declared_for(catalog: Mapping[str, Any], names: Iterable[str]) -> list[str]:
    """The targets a backend, or an option a language brings, is offered under: the ones the language
    wrote beside it, and every target in the catalog that takes any backend (`target_shape.ANY_BACKEND`).

    A language names the targets it has written something for, and the one thing a backend writes for a
    target by name is a reader for that cloud's own flag service (`flag_route.flag_transports`). A target
    that asks for none of that needs nothing the backend protocol does not already require of every
    backend, and no published language can name a target it has never heard of — so such a target says so
    itself, and is offered with every backend there is. A target that does need something of a language
    leaves the member out, and is offered where a language names it, as before.
    """
    names = list(names)
    return names + [name for name, row in catalog["targets"].items()
                    if name not in names and row.get("any_backend")]


def check_allowed(target: str) -> None:
    """Refuse a target this machine's policy does not allow (`machine_policy.py`), naming the ones it does."""
    if not allows("targets", target):
        named = ", ".join(f"`{one}`" for one in sorted(allowed("targets") or ()))
        raise GenerationError(f"the `{target}` target is not one this machine's policy allows: "
                              + (f"it allows {named}" if named else "it allows no target at all"))


def check_project_name(catalog: dict, target: str, name: str) -> None:
    """Refuse a project name the target's cloud will reject, naming the word and both ways out.

    Refused at generation and not at plan: the stack is one `tofu apply` and the resources that carry the
    name are created late in it, so a name the cloud will not take fails after the network, the cluster,
    the balancer and the distributions are already up — leaving somebody a half-built environment to clean
    out before they can try again. The word is in the project's name, which nothing but a rename can fix.

    The first thing both ways of generating ask about a target, so it is also where one the machine's
    policy does not allow is refused.
    """
    check_allowed(target)
    for how, words in reserved(catalog, target).items():
        for word in words:
            if not carries(how, word, name):
                continue
            raise GenerationError(
                f"project name '{name}' {REFUSES[how].format(word=word, target=target)}: this cloud names "
                f"what it creates after the project, and refuses its own brand inside those names — a stack "
                f"for this project would fail partway through its first apply. Generate with a name that "
                f"does not, or with --target none. The {target} target reserves "
                f"{len(reserved_words(catalog, target))} words in all, listed in docs/{target}-target.md."
            )


def provisioned_as(catalog: dict, axis: str, option: str, target: str) -> str | None:
    """What this option is provisioned as under this target — the product name the target package
    records against it — or None where the target does nothing for it beyond carrying it."""
    entry = catalog["axes"][axis]["options"][option].get(target)
    return entry["provisions"] if entry else None
