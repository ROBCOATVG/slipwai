"""Which forge a project's remote is on, and asking that forge, through its own script, to make the repository.

moustache-rating-app was given a Gitea remote on the board, and the keel knew how to create a repository on
GitHub and nowhere else: nothing was ever pushed, and the fleet cast off onto a remote that did not exist.
The keel's answer had been a second forge written into it by name. This module is the other answer: the
forge is a package (`docs/forge-plan.md`, phase 26), chosen here from what is installed, and asked through
the package's `scripts/forge.py` — the one implementation of every call to that forge's API.

**Worked out from `origin`, never defaulted.** A recorded `forge` in `project.json` first; else the host as
typed, claimed by an installed forge's `hosts`; else github.com with no forge claiming it, which keeps the
`gh` path the keel has always had, so an existing GitHub project changes in nothing; else each installed
forge's `probe`, in name order. Where nothing claims the host, nothing is guessed: no `gh` against a host
that is not GitHub, and no Gitea call the keel happens to know. `forge_offer` says what could be installed.

**Recorded only where a remote is newly given** — when a project is made with one, or a person adds one on
the board. A read never records: a project made before forges were packages is worked out from `origin`
each time until a person runs `slipwai forge use`.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .assets import this_command
from .catalog import CORE
from .errors import one_line
from .forge_directory import ForgePackage, import_package, read
from .forge_protocol import SCRIPTS
from .forge_shape import NO_FORGE, claims
from .language_directory import Refused, directory
from .shell_environment import login_environment, python3

#: The script every forge ships, by the path it is run from in the package and lands at in a project.
SCRIPT = "scripts/forge.py"
#: Long enough for a forge on the far side of a slow network to make a repository; short enough that a
#: board's request does not hang on one that will never answer.
TIMEOUT = 90
#: An scp-like remote, `git@host:owner/name.git`, which has no scheme for `urlsplit` to read.
SCP = re.compile(r"^(?:[^@/\s]+@)?(?P<host>[^:/\s]+):(?P<path>[^/\s].*)$")
#: A Windows path, `C:\\work\\demo.git`, which the scp shape would otherwise read as host `C`.
DRIVE = re.compile(r"^[A-Za-z]:[\\/]")
GITHUB = "github.com"


@dataclass(frozen=True)
class Where:
    """A remote's host: the scheme a probe may use (`""` for ssh, which is never probed), the host with any
    port, which a probe is asked of, and the bare host name, which a `hosts` suffix is compared against."""

    scheme: str = ""
    netloc: str = ""
    host: str = ""


@dataclass(frozen=True)
class Choice:
    """The forge a remote is on. `package` where one was chosen; `today` where the keel's own path runs as it
    always has (github.com with no forge for it, a remote on this disk, `"forge": "none"`); otherwise
    `refusal` says why there is none, and `where` is what an offer is worked out from."""

    where: Where
    package: ForgePackage | None = None
    today: bool = False
    refusal: str = ""


def located(url: str) -> Where:
    """The host of a remote, whichever of the three ways git takes it is written; empty for a local path."""
    url = url.strip()
    if not url or url.startswith(("/", ".", "file:")) or DRIVE.match(url):
        return Where()
    try:
        split = urllib.parse.urlsplit(url)
        port = split.port
    except ValueError:
        return Where()
    if split.scheme in ("http", "https", "ssh", "git") and split.hostname:
        scheme = split.scheme if split.scheme in ("http", "https") else ""
        netloc = split.hostname + (f":{port}" if port and scheme else "")
        return Where(scheme, netloc, split.hostname.lower())
    if found := SCP.match(url):
        return Where("", found["host"], found["host"].lower())
    return Where()


#: Seconds a probe waits. A forge that takes longer than this to say its version is not one to push to now.
PROBE_TIMEOUT = 5
#: The agent every probe names. Python's default is a banned signature on proxies in front of self-hosted
#: forges, which refuse it with a 403 before the forge sees the request (the 1010 rule in the gitea package).
USER_AGENT = "slipwai"


def answers(at: Where, probe: Any) -> bool:
    """Whether the host answers this probe: one GET of its path, by the scheme the remote was typed with, and
    a status the manifest lists. False for an ssh remote, a probe that is not one, and any failure at all."""
    if at.scheme not in ("http", "https") or not at.netloc or not isinstance(probe, dict):
        return False
    path, statuses = probe.get("path"), probe.get("status")
    if not isinstance(path, str) or not path.startswith("/") or not isinstance(statuses, list):
        return False
    request = urllib.request.Request(f"{at.scheme}://{at.netloc}{path}", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=PROBE_TIMEOUT) as answer:
            status = answer.status
    except urllib.error.HTTPError as error:
        with error:
            status = error.code
    except (urllib.error.URLError, OSError, ValueError):
        return False
    return status in statuses


def installed() -> list[ForgePackage]:
    """Every forge this keel can load, read from the package directory now rather than from the catalogue
    built at start: the board is one process, and a forge installed from its page is chosen at the next press."""
    return read(directory(), CORE["schemaVersion"], installed=True)[0]


#: The CI every project has been generated with, and what a project with no forge chosen keeps: Actions
#: workflows under `.github/workflows`. GitHub's and Gitea's packages both declare exactly this.
ACTIONS: dict[str, Any] = {"dialect": "actions", "directory": ".github/workflows", "also": []}


def ci_of(name: str | None) -> dict[str, Any]:
    """The `ci` block of the installed forge called `name`, or `ACTIONS` where none is named or installed."""
    for package in installed() if name else ():
        if package.name == name and isinstance(package.manifest.get("ci"), dict):
            return {**ACTIONS, **package.manifest["ci"]}
    return dict(ACTIONS)


def ci_directory(name: str | None = None) -> str:
    """Where the CI files of a project on this forge are written: the generators' one seam (26.4a)."""
    return str(ci_of(name)["directory"])


def recorded(root: Path) -> str | None:
    """The forge `project.json` names, or None where it names none or cannot be read."""
    try:
        document = json.loads((root / "project.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    forge = document.get("forge") if isinstance(document, dict) else None
    return forge if isinstance(forge, str) and forge else None


def choose(root: Path | None, url: str) -> Choice:
    """The forge `url` is on, by the rule this module's docstring gives. Makes the probes' GETs, and no other
    request: what could be installed instead is `forge_offer.offer`'s, asked only where a refusal is said."""
    at = located(url)
    forges = installed()
    named = recorded(root) if root is not None else None
    if named == NO_FORGE:
        return Choice(at, today=True)
    if named is not None:
        for package in forges:
            if package.name == named:
                return Choice(at, package)
        return Choice(at, refusal=f"This project.json names the {named} forge, which is not installed here: "
                                  f"`{this_command()} forge install {named}` brings it")
    if not at.host:
        return Choice(at, today=True)
    for package in forges:
        if any(claims(at.host, suffix) for suffix in package.hosts):
            return Choice(at, package)
    if claims(at.host, GITHUB):
        return Choice(at, today=True)
    answered = [package for package in forges if answers(at, package.manifest.get("probe"))]
    if len(answered) > 1:
        return Choice(at, refusal=f"{at.host} answers as the {answered[0].name} forge and as the "
                                  f"{answered[1].name} forge, and nothing chooses between two: record one in "
                                  f"project.json as \"forge\"")
    if answered:
        return Choice(at, answered[0])
    return Choice(at, refusal=f"No installed forge handles {at.host}")


def forge_of(root: Path) -> ForgePackage | None:
    """The forge this project's `origin` is on, where one is installed and chosen; None otherwise."""
    done = subprocess.run([shutil.which("git") or "git", "config", "--get", "remote.origin.url"], cwd=root,
                          capture_output=True, text=True, check=False)
    return choose(root, done.stdout.strip()).package if done.returncode == 0 else None


def record(root: Path, package: ForgePackage | None, replace: bool = False) -> list[str]:
    """`"forge"` in `project.json`, beside `target`, and the package's scripts copied into the project: the
    paths written, relative to `root`. `None` records `"none"`, a person's word that no forge is chosen.
    Nothing where `project.json` cannot be read, or already names a forge and this is not a person's
    `replace` — a forge a person or an adoption recorded is never overwritten by a guess. Raises `Refused`
    where the package's Python will not say which scripts it ships, before anything is written."""
    path = root / "project.json"
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return []
    if not isinstance(document, dict) or (document.get("forge") and not replace):
        return []
    declared = import_package(package).answers.get(SCRIPTS) if package is not None else {}
    shipped: dict[str, str] = dict(declared) if isinstance(declared, dict) else {}
    name = package.name if package is not None else NO_FORGE
    # After the last of the keys `metadata` and `release_state` write beside `target`, so a migration's
    # replay, which writes none of this, merges around it rather than into the same line.
    beside = next((key for key in ("state", "shape", "target") if key in document), None)
    ordered: dict = {}
    for key, value in document.items():
        if key == "forge":
            continue
        ordered[key] = value
        if key == beside:
            ordered["forge"] = name
    ordered.setdefault("forge", name)
    path.write_text(json.dumps(ordered, indent=2) + "\n", encoding="utf-8")
    source = package.root if package is not None else root
    for there, here in sorted(shipped.items()):
        (root / there).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / here, root / there)
    return ["project.json", *sorted(shipped)]


def committed(root: Path, paths: list[str], name: str, env: dict[str, str],
              why: str = "Chosen from origin's host when the remote was given") -> str:
    """The recorded forge committed on its own, so the push that follows carries it; `""`, or why not."""
    git = shutil.which("git", path=env.get("PATH")) or "git"
    message = (f"The forge is {name}: project.json records it, and {SCRIPT} is how the project asks it\n\n"
               f"{why} (docs/forge-plan.md, section 3).")
    for argv in (["add", "--", *paths], ["commit", "--quiet", "-m", message, "--", *paths]):
        done = subprocess.run([git, *argv], cwd=root, env=env, capture_output=True, text=True, check=False)
        if done.returncode:
            said = (done.stderr or done.stdout).strip().splitlines()
            return f" It was not committed ({said[-1] if said else f'exit {done.returncode}'}); commit it yourself."
    return ""


def settle(root: Path, url: str, commit: bool) -> str:
    """Choose the forge for a remote just given, and record it; one sentence saying so, or `""`."""
    choice = choose(root, url)
    if choice.package is None:
        return ""
    try:
        paths = record(root, choice.package)
    except Refused as refused:
        return f"The {choice.package.name} forge handles {choice.where.host} and cannot be read: {refused}"
    if not paths:
        return ""
    said = (f"The {choice.package.name} forge handles {choice.where.host}: project.json records it, and "
            f"{SCRIPT} is how the project asks it.")
    return said + (committed(root, paths, choice.package.name, login_environment(root=root)) if commit else "")


def interpreter(env: dict[str, str]) -> str:
    """What runs a forge's script: this Python, except in the frozen app, where `sys.executable` is slipwai
    itself and would take the script's path for a verb — there, the machine's own Python 3."""
    if not getattr(sys, "frozen", False):
        return sys.executable
    return shutil.which("python3", path=env.get("PATH")) or python3()


def credential_fix(package: ForgePackage) -> str:
    """What a person does about the credential this forge's manifest names, as an imperative clause."""
    credential = package.manifest.get("credential") or {}
    if credential.get("kind") == "cli":
        return f"sign in with `{credential.get('sign_in')}` on this machine"
    return f"set {credential.get('env')} where the board runs (make a token at {credential.get('where')})"


def ensure(root: Path, package: ForgePackage, at: Where, env: dict[str, str],
           say: Callable[[str], None]) -> bool:
    """`ensure-repo --private` asked of the forge; whether the push should follow, and what happened, said.

    Always `--private`: without it a forge makes the repository public, and a project's code is not
    published by a button that said nothing about it. A forge that cannot make repositories (exit 3) is
    still pushed to, because the repository may be there; every other failure stops before the push, since
    the push would only say the same thing worse."""
    script = package.root / SCRIPT
    host = at.host or package.name
    if not script.is_file():
        say(f"The {package.name} forge has no {SCRIPT}, so it cannot be asked to make the repository: "
            f"`{this_command()} forge install {package.name}` reinstalls it.")
        return False
    try:
        done = subprocess.run([interpreter(env), str(script), "ensure-repo", "--private"], cwd=root, env=env,
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=TIMEOUT,
                              check=False)
    except subprocess.TimeoutExpired:
        say(f"The {package.name} forge did not answer within {TIMEOUT} seconds about the repository on {host}. "
            "Press the button again once it can be reached; until then the fleet cannot claim work or merge it.")
        return False
    except OSError as error:
        say(f"The {package.name} forge could not be started ({one_line(str(error))}).")
        return False
    lines = [line.strip() for line in done.stderr.splitlines() if line.strip()]
    line = one_line(lines[-1].removeprefix("forge.py:").strip()) if lines else f"exit {done.returncode}"
    if done.returncode == 0:
        try:
            made = json.loads(done.stdout)
        except ValueError:
            made = {}
        if isinstance(made, dict) and made.get("created") is True:
            say(f"Created {made.get('repository')} on {host}, private.")
        return True
    if done.returncode == 3:
        return True
    if done.returncode == 4:
        say(f"The {package.name} forge was not let in to {host}: its credential is missing or was refused, or "
            f"the host did not answer ({line}). "
            f"To fix it, {credential_fix(package)}, then press the button again; until then the fleet cannot "
            "claim work or merge it.")
    elif done.returncode == 2:
        say(f"The {package.name} forge did not understand what this keel asked ({line}): "
            f"`{this_command()} forge install {package.name}` brings a version that does.")
    else:
        say(f"The repository could not be made on {host} ({line}). Until it is there, the fleet cannot claim "
            "work or merge it.")
    return False
