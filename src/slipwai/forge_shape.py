"""What a `forge.json` declares: the fifth manifest, and the declaration half of a forge package.

A forge is where a project's repository lives and its CI runs — GitHub, a Gitea, later a GitLab. The keel
named one of them by hand in six places (`docs/forge-plan.md`, section 1), and this is the other answer: the
keel names no forge, as it names no language and no cloud, and a forge is a package.

**Most of what a forge is, is data.** Which hosts it claims outright, the one GET that recognises a host it
does not, the credential every refusal has to name, whether a pipeline on it can become a cloud identity
with no stored secret, and which CI dialect it runs. All of it is read without importing anything, so a
listing, a menu and a refusal never run a forge's code — and the probe in particular is a path and a status,
so the keel makes the one request itself rather than handing a typed host to a package.

**Checked on the publisher's machine**, by the same rule every other manifest is held to: a manifest that is
wrong is wrong where it was written, and finding it out in somebody's project makes it their fault.

**`none` is not a name a package may take.** It is what a person types to say a project has no forge chosen,
which is the state every project made before forges were packages is in, and a package claiming it would
make that state unsayable.
"""
from __future__ import annotations

import re
from typing import Any

from .language_shape import name_fault, strings

KIND = "forge"
#: What a person says to choose no forge at all, which keeps every frozen path running as it does today.
NO_FORGE = "none"
#: What every forge's manifest declares. The first five are every manifest's; the other three are what the
#: keel cannot work without asking: the credential every refusal names, whether a pipeline here can become
#: a cloud identity, and which CI dialect the files it writes have to be in.
REQUIRED = ("name", "label", "description", "kind", "core", "credential", "identity", "ci")
#: Declarable and not required. A forge claiming no host outright and answering no probe is still a forge: it
#: is chosen by name, which is how a person corrects a wrong guess anyway.
OPTIONAL = ("hosts", "probe", "capabilities", "publisher", "tags")
#: What `forge.py` may answer beyond the three verbs every forge owes, each named by the verb it unlocks.
#: A capability not listed here is not one any keel reads, so it is refused rather than carried unread.
CAPABILITIES = ("environments", "dispatch", "failed-log", "pages", "variables", "secrets")
#: Whether a pipeline on this forge can become a cloud identity with no stored credential (`oidc`), or has to
#: be handed one (`stored`). What `deploy_with` decided from the forge's name inside each target until now.
IDENTITIES = ("oidc", "stored")
#: The two ways a forge is signed in to, and the fields each has. Never a value: a manifest is published.
CREDENTIALS: dict[str, tuple[str, ...]] = {
    "cli": ("kind", "tool", "check", "sign_in"),
    "token": ("kind", "env", "where"),
}
#: A host suffix as a remote's host is compared against it: lower-case labels, separated by dots.
HOST = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*$")
#: An environment variable a token is read from: the shape every shell on every platform accepts.
VARIABLE = re.compile(r"^[A-Z][A-Z0-9_]*$")


def validate(manifest: dict) -> None:
    """A `forge.json`, or a refusal naming the field and what it is for."""
    if not isinstance(manifest, dict):
        raise ValueError("a forge.json is an object")
    for field in REQUIRED[:5]:
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            raise ValueError(f"a forge declares a non-empty `{field}`; this one does not")
    if (fault := name_fault(KIND, manifest["name"])) is not None:
        raise ValueError(f"{fault}. The name becomes a directory, a module and what `project.json` records, "
                         f"so it is held to what all three allow; `label` is where the forge's own prose goes")
    if manifest["name"] == NO_FORGE:
        raise ValueError(f"`{NO_FORGE}` is what a person says to choose no forge, so no package may be called it")
    if manifest["kind"] != KIND:
        raise ValueError(f"`kind` is `{KIND}` for a forge; this one says `{manifest['kind']}`. Each kind declares "
                         f"its own manifest, and the loader reads them apart")
    credential_fault(manifest.get("credential"))
    if manifest.get("identity") not in IDENTITIES:
        raise ValueError(f"`identity` is {' or '.join(IDENTITIES)}: whether a pipeline on this forge can become a "
                         f"cloud identity with no stored credential, which a target reads before writing one")
    ci_fault(manifest.get("ci"))
    hosts = manifest.get("hosts", [])
    if not strings(hosts) or not all(HOST.fullmatch(host) for host in hosts):
        raise ValueError("`hosts` is a list of host suffixes this forge claims outright, lower-case, as "
                         "`[\"github.com\"]`; it may be empty, and then the forge is found by its probe or chosen "
                         "by name")
    if "probe" in manifest:
        probe_fault(manifest["probe"])
    capabilities = manifest.get("capabilities", [])
    if not strings(capabilities) or len(set(capabilities)) != len(capabilities):
        raise ValueError(f"`capabilities` is a list, each once, from {', '.join(CAPABILITIES)}")
    if unknown := sorted(set(capabilities) - set(CAPABILITIES)):
        raise ValueError(f"`capabilities` names {', '.join(unknown)}, which no keel reads. A forge may answer "
                         f"{', '.join(CAPABILITIES)}")
    if "tags" in manifest and not strings(manifest["tags"]):
        raise ValueError("`tags` is a list of strings, which is what `slipwai search` matches against")
    if undeclared := set(manifest) - set(REQUIRED) - set(OPTIONAL):
        raise ValueError(f"a forge declares {', '.join(sorted(undeclared))}, which the keel does not read. "
                         f"It may declare: {', '.join(sorted({*REQUIRED, *OPTIONAL}))}")


def credential_fault(credential: Any) -> None:
    """The credential block: one of the two kinds, with exactly that kind's fields, and never a value.

    Exactly, because the block is published: a field the keel does not read is a field somebody might fill
    with the token itself, and refusing every field but the named ones is the one way to make that a refusal
    on the publisher's machine rather than a secret in a chandlery.
    """
    if not isinstance(credential, dict) or credential.get("kind") not in CREDENTIALS:
        raise ValueError("`credential` says how this forge is signed in to, as "
                         "`{\"kind\": \"cli\", \"tool\": \"gh\", \"check\": [\"gh\", \"auth\", \"status\"], "
                         "\"sign_in\": \"gh auth login\"}` or `{\"kind\": \"token\", \"env\": \"GITEA_TOKEN\", "
                         "\"where\": \"<where a person makes one>\"}`: what every refusal names. Never a value")
    fields = CREDENTIALS[credential["kind"]]
    if set(credential) != set(fields):
        raise ValueError(f"a {credential['kind']} credential has exactly {', '.join(fields)}; a field the keel "
                         f"does not read is one somebody fills with the secret, and this block is published")
    if credential["kind"] == "cli":
        if not (strings(credential["check"]) and credential["check"]) or not all(
                isinstance(credential[key], str) and credential[key] for key in ("tool", "sign_in")):
            raise ValueError("a cli credential names its `tool`, the argv that exits 0 when it is signed in "
                             "(`check`, a non-empty list), and the command a person runs to sign in (`sign_in`)")
        return
    if not (isinstance(credential["env"], str) and VARIABLE.fullmatch(credential["env"])):
        raise ValueError("a token credential's `env` is the environment variable the token is read from, as "
                         "`GITEA_TOKEN`: a token is never passed in argv, where every process can read it")
    if not (isinstance(credential["where"], str) and credential["where"].strip()):
        raise ValueError("a token credential says `where` a person makes one, because a refusal naming a "
                         "variable and not where its value comes from costs a search")


def relative_path(value: Any) -> bool:
    """Whether `value` is a path inside a repository, written with `/`: no root, no `..`, no backslash."""
    return (isinstance(value, str) and bool(value) and not value.startswith("/") and "\\" not in value
            and ".." not in value.split("/"))


def ci_fault(ci: Any) -> None:
    """The CI block: the dialect the forge runs, where its files go, and what else holds CI there."""
    if not isinstance(ci, dict) or not isinstance(ci.get("dialect"), str) or name_fault("dialect", ci["dialect"]):
        raise ValueError("`ci` names the `dialect` this forge's CI runs, as `{\"dialect\": \"actions\", "
                         "\"directory\": \".github/workflows\"}`: a generated project's CI files are written in it")
    if not relative_path(ci.get("directory")):
        raise ValueError("`ci`'s `directory` is where the CI files go, a path inside the repository written "
                         "with `/`, as `.github/workflows`")
    also = ci.get("also", [])
    if not strings(also) or not all(relative_path(path) for path in also):
        raise ValueError("`ci`'s `also` is a list of the other paths that hold CI on this forge, each inside "
                         "the repository: a slice's session may write none of them")
    if unknown := sorted(set(ci) - {"dialect", "directory", "also"}):
        raise ValueError(f"`ci` declares {', '.join(unknown)}, which the keel does not read. It holds dialect, "
                         f"directory and also")


def probe_fault(probe: Any) -> None:
    """The probe: one path and the statuses that mean "this host is one of mine", and nothing else.

    Data rather than code, so recognising a host a person typed is one GET the keel makes itself, with no
    token sent, and no package's code runs to list a menu.
    """
    if not isinstance(probe, dict) or set(probe) != {"path", "status"}:
        raise ValueError("`probe` is `{\"path\": \"/api/v1/version\", \"status\": [200]}`: the one GET that "
                         "recognises a host no `hosts` row claims, or it is left out")
    path, status = probe["path"], probe["status"]
    if not (isinstance(path, str) and path.startswith("/") and not any(c.isspace() for c in path)):
        raise ValueError("`probe`'s `path` starts with `/` and has no space in it: it is asked of the host as typed")
    if not (isinstance(status, list) and status and all(
            isinstance(code, int) and not isinstance(code, bool) and 100 <= code <= 599 for code in status)):
        raise ValueError("`probe`'s `status` is a non-empty list of the HTTP statuses that mean the host is "
                         "this forge, as `[200]`")


def claims(host: str, suffix: str) -> bool:
    """Whether a `hosts` suffix claims this host: the host itself, or any host under it."""
    return host == suffix or host.endswith(f".{suffix}")


def overlap(one: str, other: str) -> bool:
    """Whether two suffixes would both claim some host: equal, or one under the other.

    Under as well as equal, because `github.com` claims `ghe.github.com` too, and a second forge claiming the
    latter would leave that host with two answers and nothing to choose between them.
    """
    return claims(one, other) or claims(other, one)
