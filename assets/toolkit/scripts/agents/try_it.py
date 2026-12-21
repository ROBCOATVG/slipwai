#!/usr/bin/env python3
"""Try it: the app at trunk's newest merge, running on this machine for a person to use.

`make demo` runs the checkout in containers and prints two addresses. Opening them on a voyage showed nothing
anyone could use: the slices' screens sat behind flags nothing turned on, the service in its container was
never told who may sign in, the database was empty, and an agent's leftover stack already held the ports.
Each of those is a reason a person stops trying. This is the one command that clears all of them, and the
board's Try it panel is a button on it.

**Its own workspace.** A detached worktree beside the checkout, `<root>-try`, at trunk's head. Never the
checkout itself: the harbourmaster merges there, and an app that reloads halfway through a merge shows a
person something no gate has passed. `refresh` moves the workspace to the newest merge.

**Its own ports and its own containers.** Every published port the Compose file names, and every app's port,
moved by `TRY_IT_PORT_OFFSET` (1000 unless set), under a Compose project of its own. A slice's stack and
this one can never take each other's ports or each other's data.

**The app on the host, the backing services in containers.** A browser and a service in a container reach a
sign-in server at two different addresses, and a service that checks a token's issuer against the address it
fetched its keys from refuses every token the browser was given. On the host there is one address.

**Settings built, never written.** `.env.example`, then `.env` where there is one, then the moved ports, then
every flag the code reads, `on` — handed to each process and never written to a file. Trying the app cannot
change what ships.

**What will stand in front of it, in front of it.** A deployment target may put something between the browser
and the app, and an app that is told things by it cannot be tried without them. Where the target ships
`scripts/in-front.py`, that runs in front of the browser app and is what the board opens.

**The data the slices' examples describe.** Each slice that has a `try-it.json` beside its `quickstart.md`
is a story of API calls, made as the user it names. They go through the front door, so a record seeded here
is one the app would have accepted from a person.

State is `.slipwai/run/try-it/state.json`, which the board reads; the processes are detached and outlive both
the board and this command, the way the captains do.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import date, timedelta
from pathlib import Path


def project_root(script: Path) -> Path:
    for candidate in script.parents:
        if (candidate / "project.json").is_file():
            return candidate
    return script.parents[2]


ROOT = project_root(Path(__file__).resolve())
sys.path.insert(0, str(Path(__file__).resolve().parent))
import logs  # noqa: E402 — carried beside this script; it owns where the run's state lives
try:
    import machine  # noqa: E402 — carried beside this script; what a port here is called from another machine
except ImportError:  # a tree that carries this script without it has no policy to read: every port is local
    from types import SimpleNamespace
    machine = SimpleNamespace(hosted=lambda: False, preview=lambda port: f"http://localhost:{port}",
                              host_of=lambda address: "", previews=lambda port: True)
HOME = logs.run_dir(ROOT) / "try-it"
STATE = HOME / "state.json"
#: Flags a person turned off on the panel. Kept apart from the state, which a fresh start rewrites.
FLAGS = HOME / "flags.json"
#: A published port in the Compose file: `'${KEYCLOAK_PORT:-8081}:8080'`.
PUBLISHED = re.compile(r"\$\{([A-Z][A-Z0-9_]*):-(\d+)\}:(\d+)")
#: How each browser framework's own reader is asked for a flag. The frameworks are the keel's own, so the
#: shape of their reader is too; a service's flags are declared, and read from where they are declared.
WEB_FLAG_CALLS = {"react-vite": re.compile(r"flagEnabled\(\s*['\"]([a-z0-9][a-z0-9-]*)['\"]")}
#: How each browser framework mounts a route, so a story's `open` paths can be held to screens that exist:
#: recap's hubs sat at rows 17 and 19 of 34 while every story opened on a path under them.
WEB_ROUTE_CALLS = {"react-vite": re.compile(r"<Route\s[^>]*?\bpath=['\"]([^'\"]+)['\"]")}
#: The people a feature declares, one JSON file each: `{"username", "name", "password", "realm"}`, with
#: `email` and `roles` where the story needs them. A cumulative artifact a slice may write, where the realm
#: file under `docker/` is not: recap's stories signed in as `ada` and `ines`, whom the plan stage invented
#: for the quickstart, and the realm held one user nobody's story named.
PEOPLE = "specs/*/people/*.json"
#: What runs beside the apps for the stories: a stub a story connects to, which the project declares because
#: nothing else here can know it exists. Each is `{"name", "run": [argv], "answers": url}`, run from the
#: workspace with the apps' settings, and started before them so a service that reaches one at start finds it.
ALONGSIDE = "docker/try-it/alongside.json"
#: A program a deployment target ships to stand in front of the browser app, as something will where it is
#: deployed. `--environment` prints, as JSON, what the apps are told because of it; `--listen <port> --to <url>`
#: serves the app at `url` on `port` and answers at `IN_FRONT_ANSWERS` once it does.
IN_FRONT = "scripts/in-front.py"
IN_FRONT_ANSWERS = "/.in-front"
#: How far past the browser app's own port the program in front of it listens.
IN_FRONT_STEP = 100
PERSON_FIELDS = ("username", "name", "password", "realm")
DECLARED_FLAGS = ROOT / "infra/service/flags.auto.tfvars"
DECLARED = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\"", re.M)
#: A line of a `KEY=value` settings file.
SETTING = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$")
#: How long a process gets to answer before the start is said to have failed.
PATIENCE = 240


# ---- what the project is ------------------------------------------------------------------------------------

def manifest() -> dict:
    return json.loads((ROOT / "project.json").read_text(encoding="utf-8"))


def deployables() -> list[dict]:
    """Every app this project runs, in `project.json`'s order, with the Make target and port variable the
    generated Makefile gives it: the first of each kind is `dev`/`PORT` and `dev-web`/`WEB_PORT`, every other
    `dev-<name>`/`PORT_<NAME>`. A service with no transport has nothing to serve and is left out."""
    found: list[dict] = []
    seen = {"service": 0, "web": 0}
    for name, record in (manifest().get("deployables") or {}).items():
        kind = record.get("kind")
        if kind not in seen or not isinstance(record.get("port"), int):
            continue
        if kind == "service" and str((record.get("selection") or {}).get("http", "none")) == "none":
            continue
        first = seen[kind] == 0
        seen[kind] += 1
        suffix = "" if first else "_" + name.upper().replace("-", "_")
        found.append({"name": name, "kind": kind, "path": record.get("path", ""), "port": record["port"],
                      "api": record.get("api", ""),
                      "target": ("dev" if kind == "service" else "dev-web") if first else f"dev-{name}",
                      "variable": ("PORT" if kind == "service" else "WEB_PORT") + suffix})
    return found


#: The offset Try it chose for itself where another project's Try it held the usual ports, kept so that this
#: project's addresses stay the same from one run to the next.
KEPT_OFFSET = "ports.json"
#: How far Try it moves at a time when it makes room, and how many times it tries.
MOVE, MOVES = 100, 9


def offset() -> int:
    """How far Try it's ports sit above the project's own: `TRY_IT_PORT_OFFSET` where a person set it, else the
    offset `make_room` kept for this project, else 1000."""
    try:
        return int(os.environ["TRY_IT_PORT_OFFSET"])
    except (KeyError, ValueError):
        pass
    try:
        return int(json.loads((HOME / KEPT_OFFSET).read_text(encoding="utf-8"))["offset"])
    except (OSError, ValueError, KeyError, TypeError):
        return 1000


def walks() -> Path:
    """Where the demo hand's recordings go: under the main checkout, which the board reads, whichever
    worktree the hand walked from."""
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    main = Path(common).parent if common else ROOT
    return logs.run_dir(main) / "walks"


def film(act: str, feature: str, capability: str, slice_id: str, example: str, says: str) -> str:
    """A capability's film: one recording of the whole walk, and the marks that say what each part of it is.

    The hand recorded a file per example, and what a person got was thirty clips of two seconds each, named
    `ac1-3`, one of them the sign-in page. A capability is walked as one flow, so it is recorded as one:
    `start` says where to record and starts the clock, `chapter` marks the instant an example begins with
    the slice it belongs to and a sentence in the actor's words, `stop` closes it. The marks are a file beside
    the recording, `film.json`, which is how the board offers chapters and says what is on screen.
    """
    if not feature or not capability or "/" in feature + capability:
        raise SystemExit("film: usage is `film start|chapter|stop <feature> <capability>`")
    home = walks() / feature / capability
    marks = home / "film.json"
    if act == "start":
        home.mkdir(parents=True, exist_ok=True)
        fresh = {"feature": feature, "capability": capability, "started": time.time(), "chapters": []}
        marks.write_text(json.dumps(fresh, indent=2), encoding="utf-8")
        return str(home / "film.webm")
    try:
        held = json.loads(marks.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise SystemExit(f"film {act}: no film was started for {capability} — `film start` first") from None
    at = round(time.time() - float(held.get("started") or time.time()), 1)
    if act == "chapter":
        if not slice_id or not says.strip():
            raise SystemExit("film chapter: needs --slice and --says, a sentence in the actor's own words")
        held["chapters"].append({"at": at, "slice": slice_id, "example": example, "says": says.strip()})
    elif act == "stop":
        held["length"] = at
    else:
        raise SystemExit("film: start, chapter or stop")
    marks.write_text(json.dumps(held, indent=2), encoding="utf-8")
    return f"{act} at {int(at) // 60}:{int(at) % 60:02d}"


def workspace() -> Path:
    return ROOT.parent / f"{ROOT.name}-try"


def git(*argv: str, where: Path = ROOT) -> str:
    done = subprocess.run(["git", "-C", str(where), *argv], capture_output=True, text=True, check=False,
                          encoding="utf-8", errors="replace")  # a quickstart's em dash, on Windows too
    return done.stdout.strip() if done.returncode == 0 else ""


def trunk() -> str:
    """The branch merges land on: the local one first, because the harbourmaster merges here."""
    for candidate in ("main", "master", "origin/main", "origin/master"):
        if git("rev-parse", "--verify", "--quiet", candidate):
            return candidate
    return "HEAD"


def compose_ports(where: Path) -> dict[str, tuple[int, int]]:
    """Each port variable the Compose file publishes, with its default and the port Try it moves it to."""
    path = where / "docker-compose.yml"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return {name: (int(default), int(default) + offset()) for name, default, _ in PUBLISHED.findall(text)}


def keycloak(where: Path) -> dict:
    """The sign-in server the Compose file runs, where it runs one: its port variable and its admin."""
    path = where / "docker-compose.yml"
    if not path.is_file():
        return {}
    block, inside = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^  [a-z][a-z0-9-]*:\s*$", line):
            inside = line.strip() == "keycloak:"
            continue
        if inside:
            block.append(line)
    text = "\n".join(block)
    if "keycloak" not in text:
        return {}
    port = PUBLISHED.search(text)
    user = re.search(r"KC_BOOTSTRAP_ADMIN_USERNAME:\s*'?([^'\s]+)", text)
    word = re.search(r"KC_BOOTSTRAP_ADMIN_PASSWORD:\s*'?([^'\s]+)", text)
    return {"variable": port.group(1) if port else "", "user": user.group(1) if user else "admin",
            "password": word.group(1) if word else "admin"}


def realms(where: Path) -> list[dict]:
    folder = where / "docker/keycloak/realms"
    found = []
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            found.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return found


def realm_people(where: Path) -> list[dict]:
    """The realm files' users: a fixture, so its password is no secret."""
    found = []
    for realm in realms(where):
        for user in realm.get("users") or []:
            word = next((c.get("value") for c in user.get("credentials") or [] if c.get("type") == "password"), "")
            if not word or not user.get("enabled", True):
                continue
            name = " ".join(part for part in (user.get("firstName"), user.get("lastName")) if part)
            found.append({"name": name or user.get("username", ""), "username": user.get("username", ""),
                          "password": word, "realm": realm.get("realm", ""), "source": "realm"})
    return found


def declared_people(where: Path) -> list[dict]:
    """The people the features declare under `specs/<feature>/people/`, in file order, each saying which
    file it came from so a refusal can name it. A file that is not a person is kept with its fault, for
    `check-try` to refuse by name rather than for `people()` to drop in silence."""
    found = []
    for path in sorted(where.glob(PEOPLE)):
        where_said = path.relative_to(where).as_posix()
        try:
            body = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as fault:
            found.append({"source": where_said, "fault": f"not JSON: {fault}"})
            continue
        if not isinstance(body, dict):
            found.append({"source": where_said, "fault": "a person is one JSON object"})
            continue
        missing = [key for key in PERSON_FIELDS if not str(body.get(key) or "").strip()]
        if missing:
            found.append({"source": where_said, "fault": f"says no {', '.join(missing)}",
                          "username": str(body.get("username") or "")})
            continue
        found.append({"name": str(body["name"]), "username": str(body["username"]), "password": str(body["password"]),
                      "realm": str(body["realm"]), "email": str(body.get("email") or ""),
                      "roles": [str(role) for role in body.get("roles") or []], "source": where_said})
    return found


def sign_in_name(person: dict, where: Path) -> str:
    """What a person types to sign in: the email, where their realm makes the email the username.

    Keycloak with `registrationEmailAsUsername` stores a user created as `ines` under her email, so the
    name a story signs in as is not one the server knows. recap's customers realm is one: every story as
    `ines` or `ada` was refused `invalid_grant`, and the next start asked for `ines` by name, found nobody,
    created her again and was refused 409 for an email already taken. The story keeps the short name.
    """
    realm = next((one for one in realms(where) if one.get("realm") == person.get("realm")), {})
    return str(person["email"]) if realm.get("registrationEmailAsUsername") and person.get("email") \
        else str(person["username"])


def people(where: Path) -> list[dict]:
    """Everyone a person can sign in as: the realms' users first, then every person a feature declares.

    A declared person whose username a realm already has is the realm's, and `check-try` refuses the file:
    two passwords for one name is a sign-in that works for whichever was read last.
    """
    found = realm_people(where)
    known = {one["username"] for one in found}
    for person in declared_people(where):
        if "fault" in person or person["username"] in known:
            continue
        known.add(person["username"])
        kept = {key: value for key, value in person.items() if key in (*PERSON_FIELDS, "email", "roles", "source")}
        found.append(kept | {"sign_in": sign_in_name(kept, where)})
    return found


def flag_keys(where: Path) -> list[str]:
    """Every flag the code reads: the ones a target declares, and the ones each browser app asks for."""
    keys: set[str] = set()
    declared = where / DECLARED_FLAGS.relative_to(ROOT)
    if declared.is_file():
        keys |= {name.lower().removeprefix("flag_").replace("_", "-")
                 for name in DECLARED.findall(declared.read_text(encoding="utf-8"))}
    # A flag the settings declare: a service-only capability has no browser call to find it by, and recap's
    # `report-a-spoiler` stayed dark here while every other capability was lit. A commented line declares nothing.
    example = where / ".env.example"
    if example.is_file():
        keys |= {name.lower().replace("_", "-") for name in
                 re.findall(r"^FLAG_([A-Z0-9_]+)=", example.read_text(encoding="utf-8"), re.MULTILINE)}
    call = WEB_FLAG_CALLS.get(str(manifest().get("frontend", "")))
    for app in deployables():
        if app["kind"] != "web" or call is None:
            continue
        for path in (where / app["path"] / "src").rglob("*"):
            if path.is_file() and path.suffix in (".ts", ".tsx", ".js", ".jsx"):
                # Code, not the comments: the reader's own documentation names an example flag.
                code = "\n".join(line.split("//")[0] for line in path.read_text(encoding="utf-8", errors="replace")
                                 .splitlines() if not line.lstrip().startswith(("*", "/*")))
                keys |= set(call.findall(code))
    return sorted(keys)


def routes(where: Path) -> list[str] | None:
    """Every path the browser apps mount, or None where the project has no browser app to read.

    None and not an empty list: a story's `open` is held to the routes only where there is a route table
    to hold it to, and an API-only project's story opens nothing in a browser anyway.
    """
    call = WEB_ROUTE_CALLS.get(str(manifest().get("frontend", "")))
    webs = [app for app in deployables() if app["kind"] == "web"]
    if call is None or not webs:
        return None
    found: set[str] = set()
    for app in webs:
        for path in (where / app["path"] / "src").rglob("*"):
            if path.is_file() and path.suffix in (".ts", ".tsx", ".js", ".jsx"):
                found |= set(call.findall(path.read_text(encoding="utf-8", errors="replace")))
    return sorted(found)


def mounted(path: str, known: list[str]) -> bool:
    """Whether a story's `open` path starts with a route the app mounts: `/books/nw-1/player` is under
    `/books/:bookId/player`, a `*` matches the rest, and a query string is not part of the route."""
    asked = [part for part in path.split("?", 1)[0].split("#", 1)[0].strip("/").split("/") if part]
    for route in known:
        parts = [part for part in route.strip("/").split("/") if part]
        if len(parts) > len(asked) and "*" not in parts:
            continue
        if all(want == "*" or want.startswith(":") or want == got
               for want, got in zip(parts, asked, strict=False)) and (len(parts) == len(asked) or "*" in parts):
            return True
    return False


def flag_states(where: Path) -> dict[str, str]:
    off = turned_off()
    return {key: "off" if key in off else "on" for key in flag_keys(where)}


def turned_off() -> set[str]:
    try:
        return set(json.loads(FLAGS.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return set()


# ---- the settings each process is handed --------------------------------------------------------------------

def settings_file(path: Path) -> dict[str, str]:
    found: dict[str, str] = {}
    if not path.is_file():
        return found
    for line in path.read_text(encoding="utf-8").splitlines():
        held = SETTING.match(line)
        if held and not line.lstrip().startswith("#"):
            found[held.group(1)] = held.group(2).strip().strip("'\"")
    return found


def own_settings() -> dict[str, str]:
    """The settings a berth's own `seed --slice` and `people` run with: the example's, then `.env`'s, then
    whatever the caller exported — which wins.

    It used to lose. A berth with no `.env` of its own exports its database's address, the example names
    the default one, and the example was read last: game-club-manager's GN1 seeded its story into whichever
    berth held port 5433, and two of its events are in AC1's database for good. A caller that says where
    its database is has said so on purpose.
    """
    return {**settings_file(ROOT / ".env.example"), **settings_file(ROOT / ".env"), **os.environ}


def environment(where: Path) -> dict[str, str]:
    """What every process Try it starts is handed: the project's settings with every port moved, the
    containers named for Try it, and the flags on."""
    moved = compose_ports(where)
    apps = {app["variable"]: (app["port"], app["port"] + offset()) for app in deployables()}
    ports = {**moved, **apps}
    told = {**settings_file(where / ".env.example"), **settings_file(ROOT / ".env")}
    for name, value in told.items():
        for old, new in ports.values():
            value = re.sub(rf"(localhost|127\.0\.0\.1):{old}\b", rf"\g<1>:{new}", value)
        told[name] = value
    env = {**os.environ, **told}
    env.update({name: str(new) for name, (_, new) in ports.items()})
    env["COMPOSE_PROJECT_NAME"] = f"{manifest().get('name', ROOT.name)}-try"
    off = turned_off()
    for key in flag_keys(where):
        spelled = key.upper().replace("-", "_")
        value = "off" if key in off else "on"
        env[f"FLAG_{spelled}"] = value
        env[f"VITE_FLAG_{spelled}"] = value
    env.update(told_in_front(where))
    env.pop("WEB_HOST", None)
    if machine.hosted():  # the browser is on another machine: the app answers on every address, by its name
        env["WEB_HOST"] = "0.0.0.0"  # noqa: S104 — reached only through the gateway the policy names
    return env


# ---- the record the board reads -----------------------------------------------------------------------------

def read_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"state": "stopped"}


def write_state(state: dict) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    held = STATE.with_suffix(".tmp")
    held.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    held.replace(STATE)


def step(state: dict, said: str) -> None:
    state.setdefault("steps", []).append(said)
    state["step"] = said
    write_state(state)
    print(said, flush=True)


def alive(pid: int) -> bool:
    """Whether that process is still running, asked without touching it.

    `os.kill(pid, 0)` is not a question on Windows: signal 0 there is `CTRL_C_EVENT`, delivered to every
    process sharing the console, so asking after the app would end the session that asked. Windows is asked
    through the process handle instead, as `fleet.py` asks after a captain."""
    if pid <= 0:
        return False
    if sys.platform == "win32":  # pragma: no cover — read on the platform it is for
        import ctypes

        query_limited_information, still_active = 0x1000, 259
        kernel = ctypes.windll.kernel32  # type: ignore[attr-defined]
        handle = kernel.OpenProcess(query_limited_information, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(kernel.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == still_active
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except (OSError, ValueError):
        return False
    return True


def status() -> dict:
    """The state as the board should say it: a ready app with a process gone is a failed one."""
    state = read_state()
    if state.get("state") == "ready":
        gone = [name for name, pid in (state.get("pids") or {}).items() if not alive(int(pid))]
        if gone:
            state.update(state="failed", error=f"{', '.join(gone)} stopped. Its log is in .slipwai/run/try-it/.")
    if state.get("state") == "starting" and not alive(int(state.get("runner", 0) or 0)):
        state.update(state="failed", error=f"stopped while {state.get('step', 'starting')}")
    commit = state.get("commit", "")
    if commit:
        state["behind"] = int(git("rev-list", "--count", f"{commit}..{trunk()}") or 0)
    return state


# ---- what a person is shown to try ---------------------------------------------------------------------------

def slice_quickstarts(commit: str) -> list[str]:
    listed = git("ls-tree", "-r", "--name-only", commit, "--", "specs")
    return [path for path in listed.splitlines() if re.search(r"^specs/[^/]+/slices/[^/]+/quickstart\.md$", path)]


def things_to_try(commit: str, path: str) -> dict:
    """A slice's quickstart, as a card: its title and its numbered steps, which already say what to do."""
    text = git("show", f"{commit}:{path}")
    lines = text.splitlines()
    heading = next((line for line in lines if line.startswith("# ")), "")
    title = re.split(r"\s[—-]\s", heading, maxsplit=1)[-1].strip() if heading else ""
    steps: list[str] = []
    for line in lines:
        if line.startswith("#") and steps:
            break  # the steps a person takes come first; what follows a heading is for someone else
        numbered = re.match(r"^\d+\.\s+(.*)", line)
        if numbered:
            steps.append(numbered.group(1))
        elif steps and line.startswith("   ") and line.strip():
            steps[-1] += " " + line.strip()
    parts = path.split("/")
    # Who the slice's own example data signs in as, which is who a person should be to follow its steps.
    try:
        told = json.loads(git("show", f"{commit}:{path.rsplit('/', 1)[0]}/try-it.json") or "{}")
    except ValueError:
        told = {}
    return {"feature": parts[1], "slice": parts[3], "title": title, "steps": steps[:8],
            "as": str(told.get("as", "")) if isinstance(told, dict) else ""}


def whats_new(commit: str, previous: str, state: dict | None = None) -> list[dict]:
    """The slices whose quickstart arrived or changed between the commit Try it showed before and this one;
    every merged slice the first time, when there is nothing before.

    With `state`, each is marked `dark` where its story did not seed — refused, or never run — with the step
    that refused and what it said, so the card lists it under *Merged but dark* rather than as something to
    try: recap's card said *Merged so far · 15* over fifteen stories that all answered 401.
    """
    paths = slice_quickstarts(commit)
    if previous and previous != commit:
        changed = set(git("diff", "--name-only", previous, commit, "--", "specs").splitlines())
        paths = [path for path in paths if path in changed]
    found = [things_to_try(commit, path) for path in paths]
    if state is None:
        return found
    seeded = set(state.get("seeded") or [])
    refused = {str(one.get("slice", "")): one for one in state.get("seed_failed") or []}
    stories = {name for name, _ in scenarios(workspace())} if workspace().is_dir() else set()
    for one in found:
        name = f"{one['feature']}/{one['slice']}"
        if name in seeded:
            one["given"] = bool((state.get("given") or {}).get(name))
            continue
        if name in refused:
            one.update(dark=f"{refused[name].get('step') or 'its story'}: {refused[name].get('said', '')}"[:300])
        elif name in stories:
            one.update(dark="its story has not run yet")
        else:
            one.update(dark="it has no try-it.json, so nothing seeds it")
    return found


# ---- capabilities and their stories ---------------------------------------------------------------------------
#: How long a story's title may be on the card. The whole label stays, under it.
TITLE = 90


def named(text: str) -> str:
    """A capability's name as a folder may spell it: the hand's films sit under either the name or this."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def short(label: str) -> str:
    """A link's label as a title: what comes before its first colon, where that is a clause of its own, with
    the clause after it where what comes before is only a name, and never the whole acceptance script. manda's labels averaged 174 characters and the longest was 832."""
    label = re.sub(r",?\s*given, not made\b", "", label)
    head, colon, rest = label.partition(": ")
    if not colon or len(head) < 12:
        head = label
    elif len(head.split()) < 4:  # a name alone says whose record and not what is on it
        head = f"{head}: {re.split(r'[,.;(]', rest, maxsplit=1)[0].strip()}"
    head = head.strip(" ,:")
    return head if len(head) <= TITLE else head[:TITLE - 1].rstrip() + "…"


def filmed() -> dict[tuple[str, str], list[dict]]:
    """Each capability the hand filmed, by feature and `named` capability: the chapters of its walk."""
    found: dict[tuple[str, str], list[dict]] = {}
    for path in sorted(walks().glob("*/*/film.json")) if walks().is_dir() else []:
        try:
            held = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        chapters = held.get("chapters") if isinstance(held, dict) else None
        found[(path.parent.parent.name, named(path.parent.name))] = [
            one for one in chapters or [] if isinstance(one, dict)]
    return found


def stories_of(rows: list[dict], home: dict[str, str], links: list[dict], failed: list[dict],
               films: dict[tuple[str, str], list[dict]]) -> list[dict]:
    """Each capability with the stories a person can try in it, in the chart's order.

    A capability is what a person judges, and a story is one thing its actor does in it. Where the hand
    filmed the capability's walk, each chapter is a story — it was walked from a real start, so it can be
    walked again — opening where that slice's example data is. A slice no chapter names gives one story per
    record its own story made. A slice whose story was refused gives one story that says what refused it,
    rather than no row. A capability with nothing merged and nothing to try is left out.

    `rows` is `capabilities.state`'s; `home` is each slice's feature; `links` and `failed` are the seed's.
    """
    by_slice: dict[str, list[dict]] = {}
    for one in links:
        by_slice.setdefault(str(one.get("slice", "")), []).append(one)
    refused = {str(one.get("slice", "")): one for one in failed}
    found = []
    for row in rows:
        members = [f"{home.get(slice_id, '')}/{slice_id}" for slice_id in row.get("slices") or []]
        feature = members[0].rsplit("/", 1)[0] if members else ""
        chapters = films.get((feature, named(str(row.get("capability", "")))), [])
        stories: list[dict] = []
        told: set[str] = set()
        for chapter in chapters:
            name = next((one for one in members if one.rsplit("/", 1)[-1] == str(chapter.get("slice", ""))), "")
            first = (by_slice.get(name) or [{}])[0]
            stories.append({"title": str(chapter.get("says", "")), "slice": name, "walked": True,
                            "path": str(first.get("path", "")), "as": str(first.get("as", "")),
                            **({"given": True} if first.get("given") else {}),
                            **({"failed": str(refused[name].get("said", ""))[:200]} if name in refused else {})})
            told.add(name)
        for name in members:
            if name in told:
                continue
            if name in refused:
                stories.append({"title": str(refused[name].get("step") or "its story")[:TITLE], "slice": name,
                                "failed": str(refused[name].get("said", ""))[:200]})
            for link in by_slice.get(name, []):
                label = str(link.get("label", ""))
                stories.append({"title": short(label) or str(link.get("path", "")), "slice": name,
                                "path": str(link.get("path", "")), "as": str(link.get("as", "")),
                                **({"detail": label} if short(label) != label else {}),
                                **({"given": True} if link.get("given") else {})})
        if not stories and not row.get("merged"):
            continue
        found.append({"capability": str(row.get("capability", "")), "feature": feature,
                      "features": sorted({one.rsplit("/", 1)[0] for one in members} - {""}),
                      "merged": int(row.get("merged") or 0), "of": len(members),
                      "whole": bool(row.get("whole")), "gated": bool(row.get("gated")),
                      "accepted": bool(row.get("accepted")), "blocked": bool(row.get("blockers")),
                      # What holds it back from done, as its record says it: a stand-in, a screen the walk
                      # could not reach, a slice whose story is empty. The card says which, and lists them.
                      "blockers": [str(one) for one in row.get("blockers") or []],
                      "stories": stories})
    return found


def capability_rows(state: dict) -> list[dict]:
    """`stories_of`, read off this project: its chart, its deck logs, the seed's own lists and the films.
    Nothing where the project has no chart or its records cannot be read: the card then lists by slice."""
    try:
        import capabilities
        import clearance
        charted, feature = capabilities.chart()
        if not charted:
            return []
        rows = capabilities.rows_of(feature, charted)
        home = {str(slice_id): clearance.feature_of_slice(str(slice_id), charted, feature)
                for slice_id in charted.get("slices") or {}}
    except (ImportError, SystemExit, OSError, ValueError, KeyError, AttributeError, TypeError):
        return []
    return stories_of(rows, home, state.get("links") or [], state.get("seed_failed") or [], filmed())


# ---- the steps ------------------------------------------------------------------------------------------------

def run(argv: list[str], where: Path, env: dict[str, str], log: Path) -> None:
    with log.open("a", encoding="utf-8") as out:
        out.write(f"\n$ {' '.join(argv)}\n")
        out.flush()
        done = subprocess.run(argv, cwd=where, env=env, stdout=out, stderr=subprocess.STDOUT, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"`{' '.join(argv)}` failed; the last lines are in {log.relative_to(ROOT)}")


def tail(log: Path, lines: int = 12) -> list[str]:
    try:
        return log.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]
    except OSError:
        return []


#: The project's own Make targets, beside the generated Makefile and never included by it: what the project
#: builds for itself where its packages bring nothing, such as a seed door. Not included, so nothing in it can
#: change what a gate runs, which is why the mender may write it and may not write the Makefile.
PROJECT_MAKE = "project.mk"


def make_targets(where: Path, name: str = "Makefile") -> set[str]:
    path = where / name
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return set(re.findall(r"^([a-z][a-z0-9-]*):", text, re.M))


def place(commit: str) -> bool:
    """The workspace at `commit`, made where there is none. Whether its dependencies need installing: the
    first time, and whenever a file at the top of a package moved — a manifest or a lockfile, in any
    ecosystem, sits at the top of its package and never under its sources."""
    where = workspace()
    if not where.is_dir():
        git("worktree", "add", "--detach", str(where), commit)
        if not where.is_dir():
            raise RuntimeError(f"could not make the Try it workspace at {where}")
        return True
    before = git("rev-parse", "HEAD", where=where)
    if before == commit:
        return False
    subprocess.run(["git", "-C", str(where), "checkout", "--quiet", "--detach", "--force", commit],
                   capture_output=True, check=True)
    packages = where / str((manifest().get("layout") or {}).get("packages") or "packages")
    tops = {".", *(app["path"] for app in deployables())}
    if packages.is_dir():
        tops |= {str(path.relative_to(where)) for path in packages.iterdir() if path.is_dir()}
    changed = git("diff", "--name-only", before, commit, where=where).splitlines()
    return any(str(Path(path).parent) in tops for path in changed if not path.endswith(".md"))


def admin_token(base: str, held: dict, patience: float = 90) -> str:
    """The throwaway sign-in server's admin token, waited for: healthy is the management port listening,
    and the admin realm answers a few seconds after."""
    waited = time.monotonic()
    while True:
        try:
            return post_form(f"{base}/realms/master/protocol/openid-connect/token",
                             {"grant_type": "password", "client_id": "admin-cli", "username": held["user"],
                              "password": held["password"]})["access_token"]
        except (OSError, ValueError, KeyError):
            if time.monotonic() - waited > patience:
                raise RuntimeError(f"the sign-in server at {base} did not let its admin in") from None
            time.sleep(2)


def create_people(base: str, token: str, where: Path) -> int:
    """Create, in the running sign-in server, every declared person its realm lacks; how many were made.

    Through the admin API and never by editing a realm file, which is the host's and under `docker/`. Asked
    by username first, so a second run makes nobody twice and the password a person already has stands.
    """
    made = 0
    for person in people(where):
        if person.get("source") == "realm":
            continue
        realm = person["realm"]
        found = request("GET", f"{base}/admin/realms/{realm}/users?exact=true&username="
                        + urllib.parse.quote(person.get("sign_in") or person["username"]), token=token) or []
        if found:
            continue
        first, _, last = person["name"].partition(" ")
        body = {"username": person["username"], "enabled": True, "emailVerified": True,
                "firstName": first, "lastName": last,
                "credentials": [{"type": "password", "value": person["password"], "temporary": False}]}
        if person.get("email"):
            body["email"] = person["email"]
        request("POST", f"{base}/admin/realms/{realm}/users", body, token=token)
        made += 1
    return made


def sign_in_server(where: Path, env: dict[str, str]) -> None:
    """Point the Try it sign-in server at the Try it ports: each client that sends a person back to a
    browser app sends them back to the moved one too, and allows a password grant so example data can be
    loaded as a user. Then create every person the features declare and the realm lacks. Only this
    throwaway server is changed; the realm files are not."""
    held = keycloak(where)
    if not held or not held["variable"]:
        return
    base = f"http://localhost:{env[held['variable']]}"
    token = admin_token(base, held)
    webs = [(app["port"], app["port"] + offset()) for app in deployables() if app["kind"] == "web"]
    for realm in realms(where):
        name = realm.get("realm", "")
        for client in request("GET", f"{base}/admin/realms/{name}/clients", token=token) or []:
            uris = client.get("redirectUris") or []
            if not any(f"localhost:{old}" in uri for uri in uris for old, _ in webs):
                continue
            moved = lambda values: sorted({*values, *(v.replace(f"localhost:{old}", f"localhost:{new}")
                                                      for v in values for old, new in webs)})
            client["redirectUris"] = moved(uris)
            client["webOrigins"] = moved(client.get("webOrigins") or [])
            attributes = client.get("attributes") or {}
            logout = attributes.get("post.logout.redirect.uris", "")
            if logout:
                attributes["post.logout.redirect.uris"] = "##".join(moved(logout.split("##")))
            client["attributes"] = attributes
            client["directAccessGrantsEnabled"] = True
            request("PUT", f"{base}/admin/realms/{name}/clients/{client['id']}", client, token=token)
            # Keycloak 25 moved `sub` into the `basic` scope, and a client whose scopes were listed before
            # that issues tokens without one — which a service keyed on `sub` refuses, every time.
            if "basic" not in (client.get("defaultClientScopes") or []):
                basic = next((one["id"] for one in request("GET", f"{base}/admin/realms/{name}/client-scopes",
                                                           token=token) or [] if one.get("name") == "basic"), "")
                if basic:
                    request("PUT", f"{base}/admin/realms/{name}/clients/{client['id']}/default-client-scopes/"
                                   f"{basic}", token=token)
        if machine.hosted():  # a browser that cannot reach this server cannot renew: one token lasts the day
            request("PUT", f"{base}/admin/realms/{name}", {"accessTokenLifespan": HANDED_FOR,
                                                              "ssoSessionMaxLifespan": HANDED_FOR}, token=token)
    made = create_people(base, token, where)
    if made:
        print(f"created {made} declared {'person' if made == 1 else 'people'} in the sign-in server", flush=True)


def alongside(where: Path) -> list[dict]:
    """The processes the project declares to run beside the apps, or none where it declares none.

    recap's stories connect to an Audiobookshelf server, and the project's stub for one was started by hand
    from a quickstart or nowhere: six stories answered `serverUnreachable` on every Try it.
    """
    try:
        found = json.loads((where / ALONGSIDE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [one for one in found if isinstance(one, dict) and one.get("name") and isinstance(one.get("run"), list)
            and one["run"] and all(isinstance(part, str) for part in one["run"])] if isinstance(found, list) else []


def start_alongside(where: Path, env: dict[str, str], pids: dict, state: dict) -> None:
    """Start what runs beside the apps and wait for each to answer, under the same patience as an app."""
    for one in alongside(where):
        out = (HOME / f"{one['name']}.log").open("w", encoding="utf-8")
        child = subprocess.Popen(one["run"], cwd=where, env=env, stdout=out, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, start_new_session=True)
        pids[one["name"]] = child.pid
    # Recorded before the wait, so a stub that never answers is one `stop` still finds.
    state["pids"] = pids
    write_state(state)
    for one in alongside(where):
        waited = time.monotonic()
        while one.get("answers") and not answers(str(one["answers"])):
            if not alive(pids[one["name"]]):
                raise RuntimeError(f"{one['name']} stopped before it answered: "
                                   + " / ".join(tail(HOME / f"{one['name']}.log", 3)))
            if time.monotonic() - waited > PATIENCE:
                raise RuntimeError(f"{one['name']} did not answer at {one['answers']} within {PATIENCE}s")
            time.sleep(1)


def in_front(where: Path) -> int | None:
    """The port the program in front of the browser app listens on, or None where there is nothing in front."""
    web = next((app for app in deployables() if app["kind"] == "web"), None)
    return web["port"] + offset() + IN_FRONT_STEP if web and (where / IN_FRONT).is_file() else None


def told_in_front(where: Path) -> dict[str, str]:
    """What the apps are told because of the program in front, which is the program's to say."""
    if in_front(where) is None:
        return {}
    done = subprocess.run([sys.executable, IN_FRONT, "--environment"], cwd=where, capture_output=True, text=True,
                          check=False)
    try:
        said = json.loads(done.stdout) if not done.returncode else None
    except ValueError:
        said = None
    if not isinstance(said, dict):
        raise RuntimeError(f"{IN_FRONT} --environment did not print one JSON object: {done.stderr.strip()[-300:]}")
    return {str(name): str(value) for name, value in said.items()}


def start_in_front(where: Path, env: dict[str, str], state: dict) -> None:
    """Start the program in front, once the app behind it answers, and wait for it to."""
    port = in_front(where)
    if port is None:
        return
    behind = f"http://localhost:{port - IN_FRONT_STEP}"
    log = HOME / "in-front.log"
    with log.open("w", encoding="utf-8") as out:
        child = subprocess.Popen([sys.executable, IN_FRONT, "--listen", str(port), "--to", behind], cwd=where, env=env,
                                 stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    state["pids"] = {**(state.get("pids") or {}), "in-front": child.pid}
    write_state(state)
    waited = time.monotonic()
    while not answers(f"http://localhost:{port}{IN_FRONT_ANSWERS}"):
        if not alive(child.pid) or time.monotonic() - waited > PATIENCE:
            raise RuntimeError("what stands in front of the app did not answer: " + " / ".join(tail(log, 3)))
        time.sleep(0.5)


def beyond_the_gateway() -> list[str]:
    """The apps a browser would be sent to on a port a hosted machine's gateway does not forward: every web
    app, or the first service where the project has no web app. None on a machine the browser sits at."""
    apps = deployables()
    handed = [app for app in apps if app["kind"] == "web"] or apps[:1]
    return [f"{app['name']} on port {app['port'] + offset()}" for app in handed
            if not machine.previews(app["port"] + offset())]


def start_apps(where: Path, env: dict[str, str], state: dict) -> None:
    ports = {app["name"]: app["port"] + offset() for app in deployables()}
    # A hosted machine's gateway forwards one range: an app outside it would start and never be reached.
    if beyond := beyond_the_gateway():
        low, high = machine.PREVIEW_PORTS[0], machine.PREVIEW_PORTS[-1]
        raise RuntimeError(f"Try it would serve {', '.join(beyond)}, and a browser reaches this machine only on "
                           f"ports {low} to {high}. Give the app a port in project.json that is in that range "
                           f"once Try it adds {offset()} to it, or move Try it with TRY_IT_PORT_OFFSET")
    # A port somebody else holds is a start that would report `ready` over their process: refused, by name.
    others = free_ports(where)
    if others:
        raise RuntimeError("; ".join(others) + ". Stop whatever holds it, then start Try it again")
    pids: dict[str, int] = {}
    start_alongside(where, env, pids, state)
    for app in deployables():
        mine = dict(env)
        mine[app["variable"]] = str(ports[app["name"]])
        if app["kind"] == "service":
            mine["PORT"] = str(ports[app["name"]])
        elif app["api"] in ports:
            mine["API_ORIGIN"] = f"http://localhost:{ports[app['api']]}"
        if app["kind"] == "web" and machine.hosted():  # Vite refuses a `Host` it was not told about
            mine["__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS"] = machine.host_of(machine.preview(ports[app["name"]]))
        log = HOME / f"{app['name']}.log"
        out = log.open("w", encoding="utf-8")
        child = subprocess.Popen(["make", app["target"]], cwd=where, env=mine, stdout=out, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, start_new_session=True)
        pids[app["name"]] = child.pid
    state["pids"] = pids
    write_state(state)
    for app in deployables():
        address = f"http://localhost:{ports[app['name']]}" + ("/health" if app["kind"] == "service" else "/")
        waited = time.monotonic()
        while not answers(address):
            if not alive(pids[app["name"]]):
                raise RuntimeError(f"{app['name']} stopped before it answered: "
                                   + " / ".join(tail(HOME / f"{app['name']}.log", 3)))
            if time.monotonic() - waited > PATIENCE:
                raise RuntimeError(f"{app['name']} did not answer at {address} within {PATIENCE}s")
            time.sleep(2)
    start_in_front(where, env, state)


def held_by_others(where: Path) -> bool:
    """Whether a process outside the workspace listens on a port Try it would serve on, where `lsof` can say."""
    return any(not runs_in(pid, where) for port in ports_of(where) for pid in listening(port))


def make_room(where: Path, state: dict) -> None:
    """Move Try it up where somebody else holds its ports, and keep where it moved to.

    Every project's Try it started on the same ports, so a second project's could not start while the first's
    ran: it stopped at *starting the app* with a pid to look up, and the way round was an environment
    variable set in a terminal. Now it steps up `MOVE` at a time to the first place nobody holds, says so as
    a step, and stays there on later runs. A person's own `TRY_IT_PORT_OFFSET` is never overridden, and a
    machine whose gateway forwards one range is never moved outside it."""
    if os.environ.get("TRY_IT_PORT_OFFSET") or not held_by_others(where):
        return
    kept, was = HOME / KEPT_OFFSET, offset()
    before = kept.read_text(encoding="utf-8") if kept.is_file() else None
    HOME.mkdir(parents=True, exist_ok=True)
    for moved in (was + MOVE * n for n in range(1, MOVES + 1)):
        kept.write_text(json.dumps({"offset": moved}), encoding="utf-8")
        if not held_by_others(where) and not beyond_the_gateway():
            step(state, f"another Try it holds the usual addresses, so this one runs {moved - 1000} higher")
            return
    if before is None:
        kept.unlink(missing_ok=True)
    else:
        kept.write_text(before, encoding="utf-8")


def ports_of(where: Path) -> list[int]:
    """Every port Try it serves on: each app's, moved by the offset, and each declared process's `answers`."""
    found = [app["port"] + offset() for app in deployables()]
    if front := in_front(where):
        found.append(front)
    for one in alongside(where):
        try:
            port = urllib.parse.urlparse(str(one.get("answers", ""))).port
        except ValueError:
            port = None
        if port:
            found.append(port)
    return found


def listening(port: int) -> list[int]:
    """The processes listening on a port, where `lsof` can say; none where it cannot."""
    if not shutil.which("lsof"):
        return []
    done = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True,
                          check=False)
    return sorted({int(line) for line in done.stdout.split() if line.isdigit()})


def taken(port: int) -> bool:
    """Whether something accepts a connection on a port, whoever it is and whatever `lsof` can see."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except OSError:
        return False


def runs_in(pid: int, where: Path) -> bool:
    """Whether a process's working directory is inside the workspace: Try it's own, and nobody else's."""
    proc = Path(f"/proc/{pid}/cwd")
    try:
        cwd = proc.resolve(strict=True) if proc.exists() else None
    except OSError:
        cwd = None
    if cwd is None and shutil.which("lsof"):
        done = subprocess.run(["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"], capture_output=True, text=True,
                              check=False)
        named = next((line[1:] for line in done.stdout.splitlines() if line.startswith("n")), "")
        cwd = Path(named) if named else None
    return cwd is not None and cwd.resolve().is_relative_to(where.resolve())


def free_ports(where: Path) -> list[str]:
    """Stop whatever of Try it's own still holds one of its ports, and say what else holds one.

    A stop signals the process groups it recorded, and a process that left its group, or one started by a run
    whose record was lost, outlived every stop: recap's service and web server answered on Try it's ports from
    a morning's run all day, so every start after it reported `ready` over the old code. A holder running in
    the workspace is Try it's and is stopped; anything else is somebody's, and is named rather than touched.
    A port that answers when `lsof` names nobody on it is held too, by a process it cannot name.
    """
    others: list[str] = []
    for port in ports_of(where):
        mine = [pid for pid in listening(port) if runs_in(pid, where)]
        for pid in mine:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                continue
        deadline = time.monotonic() + 8
        while any(alive(pid) for pid in mine) and time.monotonic() < deadline:
            time.sleep(0.3)
        for pid in mine:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                continue
        held = [pid for pid in listening(port) if pid not in mine]
        others += [f"port {port} is held by pid {pid}, which Try it did not start" for pid in held]
        # Where `lsof` cannot see a listener (a macOS runner's could not see its own child's), a port that still
        # answers is somebody's all the same: named as held, never taken as free.
        if not held and not mine and taken(port):
            others.append(f"port {port} is held by a process lsof could not name")
    return others


def end_tree(pid: int, hard: bool) -> None:
    """SIGTERM, or SIGKILL where `hard`, to an app's process group. Windows has no process groups to signal,
    so there the tree is ended through `taskkill /T`, as the harness ends a session's."""
    if os.name == "nt":  # pragma: no cover - the other platform's branch
        subprocess.run(["taskkill", "/T", *(["/F"] if hard else []), "/PID", str(pid)], capture_output=True,
                       check=False)
        return
    os.killpg(pid, signal.SIGKILL if hard else signal.SIGTERM)


def stop_apps(state: dict) -> None:
    for pid in (state.get("pids") or {}).values():
        try:
            end_tree(int(pid), hard=False)
        except (OSError, ValueError):
            continue
    deadline = time.monotonic() + 8
    while any(alive(int(pid)) for pid in (state.get("pids") or {}).values()) and time.monotonic() < deadline:
        time.sleep(0.3)
    for pid in (state.get("pids") or {}).values():
        try:
            end_tree(int(pid), hard=True)
        except (OSError, ValueError):
            continue
    state["pids"] = {}
    # Whatever of Try it's outlived its group, so a stop leaves none of it serving.
    free_ports(workspace())


# ---- HTTP, with nothing but the standard library ------------------------------------------------------------

def answers(address: str) -> bool:
    try:
        with urllib.request.urlopen(address, timeout=3) as reply:
            return reply.status < 500
    except urllib.error.HTTPError as refused:
        return refused.code < 500
    except (OSError, ValueError):
        return False


def request_within(wait: float, method: str, address: str, body: object = None, token: str = "",
                   headers: dict | None = None):
    """A story step that waits on a worker: asked again each second while the answer is a 4xx, until `wait`
    seconds have passed, and then the last refusal stands.

    recap's CU6 asks for a recap and then for its speech, which a sweep writes a second or two later; asked once,
    the speech is a 404 whenever the seed outruns the sweep, and the story failed on a machine that was merely
    quick. A step with no `wait` is asked once, as before."""
    deadline = time.monotonic() + wait
    while True:
        try:
            return request(method, address, body, token, headers)
        except urllib.error.HTTPError as refused:
            if not 400 <= refused.code < 500 or time.monotonic() >= deadline:
                raise
            refused.close()
        time.sleep(1)


def encoded(body: object, headers: dict) -> bytes | None:
    """The bytes a step sends: a string body under a content type that is not JSON goes as written, and
    everything else as JSON.

    manda's S141 uploads a broker's CSV sales cube with `Content-Type: application/octet-stream`, as the browser
    does. Every body went through `json.dumps`, so the app was sent one quoted line with each newline spelt
    `\\n`, read no grid in it, and recorded the cube unusable: the story could never seed green, and a slice may
    not edit this file. A string under JSON, or under no content type at all, is still a JSON string, as before."""
    if body is None:
        return None
    kind = next((str(value) for key, value in headers.items() if key.lower() == "content-type"), "")
    if isinstance(body, str) and kind and "json" not in kind.lower():
        return body.encode("utf-8")
    return json.dumps(body).encode()


def request(method: str, address: str, body: object = None, token: str = "", headers: dict | None = None):
    sent = {"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {}),
            **(headers or {})}
    data = encoded(body, headers or {})
    asked = urllib.request.Request(address, data=data, method=method, headers=sent)
    with urllib.request.urlopen(asked, timeout=20) as reply:
        raw = reply.read()
        kind = reply.headers.get_content_type()
    # JSON only where the service says JSON: a story may fetch a recap's speech, and its bytes decoded as text
    # failed the step with a codec error on an answer that was exactly the one asked for.
    return json.loads(raw) if raw.strip() and "json" in kind else None


def post_form(address: str, fields: dict[str, str]) -> dict:
    asked = urllib.request.Request(address, data=urllib.parse.urlencode(fields).encode(), method="POST",
                                   headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(asked, timeout=20) as reply:
        return json.loads(reply.read())


# ---- example data ----------------------------------------------------------------------------------------------

def scenarios(where: Path) -> list[tuple[str, Path]]:
    """Every slice's `try-it.json`, in slice order."""
    found = sorted(where.glob("specs/*/slices/*/try-it.json"), key=lambda path: (path.parts[-4], path.parts[-2]))
    return [(f"{path.parts[-4]}/{path.parts[-2]}", path) for path in found]


#: What a story may say, and what each step may. A key outside these is a typo the service would never see.
STORY_KEYS = ("as", "open", "steps", "given")
STEP_KEYS = ("say", "method", "path", "body", "keep", "headers", "as", "wait")
METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")


def story_faults(name: str, story: object, known: set[str], mounted_routes: list[str] | None,
                 sets: list[str], events: dict[str, list[dict]] | None) -> list[str]:
    """Why this story could not seed, read off the files alone: the shape `TRY_STORY` describes, every `as`
    a person somebody declared, every `open` a screen the app mounts, every `given` an event the model types.

    `known` is every username a realm or a people file declares; `mounted_routes` is None where the project
    has no browser app; `events` is each modelled event's attributes, or None on the standard profile, which
    has no `given`. Each fault is one sentence a person can act on, prefixed by the story it is in.
    """
    said: list[str] = []
    if not isinstance(story, dict):
        return [f"{name}: try-it.json is not one JSON object"]
    said += [f"{name}: says `{key}`, which a story has no use for (it has {', '.join(STORY_KEYS)})"
             for key in story if key not in STORY_KEYS]
    said += [f"{name}: `{token}` is not a date this reads, so it would be recorded as written. It reads "
             f"{{today}}, {{today+3}}, {{today-8}}, {{next-thu}} and {{next-thu+7}}"
             for token in undated([story.get("given"), story.get("steps"), story.get("open")])]
    who = story.get("as", "")
    if who and str(who) not in known:
        said.append(f"{name}: `as` names {who}, whom no realm or people file declares")
    for number, opened in enumerate(story.get("open") or [], start=1):
        path = str(opened.get("path", "")) if isinstance(opened, dict) else ""
        if not path.startswith("/"):
            said.append(f"{name}: open {number} names no `path` starting with /")
        elif mounted_routes is not None and not mounted(path, mounted_routes):
            said.append(f"{name}: open {number} is at {path}, which no browser route mounts")
    for number, step in enumerate(story.get("steps") or [], start=1):
        if not isinstance(step, dict) or not str(step.get("path", "")).startswith("/"):
            said.append(f"{name}: step {number} names no `path` starting with /")
            continue
        said += [f"{name}: step {number} says `{key}`, which a step has no use for" for key in step if key not in STEP_KEYS]
        if step.get("method", "GET") not in METHODS:
            said.append(f"{name}: step {number}'s method is one of {', '.join(METHODS)}, not {step.get('method')!r}")
        if step.get("as") and str(step["as"]) not in known:
            said.append(f"{name}: step {number} is `as` {step['as']}, whom no realm or people file declares")
        if not isinstance(step.get("keep", {}), dict):
            said.append(f"{name}: step {number}'s `keep` is a mapping of name to a field of the answer")
        wait = step.get("wait", 0)
        if isinstance(wait, bool) or not isinstance(wait, (int, float)) or not 0 <= wait <= 300:
            said.append(f"{name}: step {number}'s `wait` is a number of seconds from 0 to 300")
    for number, given in enumerate(story.get("given") or [], start=1):
        if events is None:
            said.append(f"{name}: given {number}: the standard profile has no `given`; it is defined for events "
                        f"a model types, and nothing here types a row")
            continue
        if not isinstance(given, dict) or not str(given.get("stream", "")).strip() or not given.get("event"):
            said.append(f"{name}: given {number} names no `stream` and `event`")
            continue
        event, data = str(given["event"]), given.get("data")
        if event not in events:
            said.append(f"{name}: given {number} is a {event}, which the model has no event of")
            continue
        if event in sets:
            said.append(f"{name}: given {number} is a {event}, which this slice itself sets — a story gives "
                        f"what its unbuilt setters would, never its own")
        if not isinstance(data, dict):
            said.append(f"{name}: given {number}'s `data` is an object in the model's shape")
            continue
        named = [str(one.get("name")) for one in events[event] if isinstance(one, dict) and one.get("name")]
        said += seal_faults(f"{name}: given {number}", given.get("seal"), data, named)
        if named:
            said += [f"{name}: given {number}: {event} has no attribute `{key}` (docs/event-model/model.yaml#{event})"
                     for key in data if key not in named]
            said += [f"{name}: given {number}: {event} identifies a {one.get('identifies')} by `{one['name']}`, "
                     f"which the data leaves out" for one in events[event]
                     if isinstance(one, dict) and one.get("identifies") and one.get("name") not in data]
    return said


def seal_faults(where: str, seal: object, data: dict, named: list[str]) -> list[str]:
    """Why a given's `seal` could not be honoured, read off the file: `{"key": "<whose key>", "fields": [...]}`.

    A product that seals personal fields under a per-workspace key cannot be given them as plain JSON, and
    manda's founder screens went unwalked for it. So a given names the fields its service's seed door seals,
    in plain text here, and the key they are sealed under; the language package's door hands both to the
    project's own sealing hook, because only the project knows its cryptography. Absent is nothing sealed."""
    if seal is None:
        return []
    if not isinstance(seal, dict) or not str(seal.get("key", "")).strip() or not seal.get("fields"):
        return [f"{where}'s `seal` is {{\"key\": \"<whose key>\", \"fields\": [\"<field>\", ...]}}"]
    fields = seal["fields"] if isinstance(seal["fields"], list) else [seal["fields"]]
    said = [f"{where} seals `{field}`, which its data does not give" for field in fields if field not in data]
    said += [f"{where} seals `{field}`, which is not plain text to seal" for field in fields
             if field in data and not isinstance(data[field], str)]
    return said + [f"{where} seals `{field}`, which the model's event has no attribute of" for field in fields
                   if named and field in data and field not in named]


#: How long a token lasts where the browser cannot ask for another, in seconds: a working day.
HANDED_FOR = 12 * 60 * 60
#: Where a browser app says it takes a sign-in handed to it (`session` below): a file of this name, in
#: whatever language the app is written in. The one path in an app the frontend protocol names, and optional.
TAKES_SIGN_IN = "src/auth/handed.*"


def hands_sign_in(where: Path) -> bool:
    """Whether the browser app takes a sign-in handed to it, so the board may offer *Open as*: its sign-in
    module carries the file that reads one. An app without it is signed in to by name and password."""
    return any(any((where / app["path"]).glob(TAKES_SIGN_IN)) for app in deployables() if app["kind"] == "web")


def claims(token: str) -> dict:
    """What a token says, read without checking it: the service checks it, and this only copies it."""
    import base64  # noqa: PLC0415 — one verb's
    try:
        middle = token.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(middle + "=" * (-len(middle) % 4)))
    except (IndexError, ValueError):
        return {}


def session_for(username: str, env: dict[str, str], where: Path) -> dict:
    """One person's sign-in, ready for the browser app to take: the tokens that person would have had from
    the sign-in server, and what the app's own client would have kept of them.

    The app Try it runs is signed in to at a server on this machine, which a browser on another machine
    cannot reach, and nobody trying a slice is there to try the sign-in page. So the board asks for this
    and hands it to the app (`docs/frontend-protocol.md`, *A sign-in handed to the app*). Nothing is skipped by it: the service checks these tokens exactly
    as it checks any. The refresh token is left out where the browser cannot reach the server to use it.
    """
    reply = signed_in(username, env, where)
    told = claims(reply.get("id_token", ""))
    return {"issuer": told.get("iss", ""), "client_id": told.get("azp", ""), "id_token": reply.get("id_token", ""),
            "access_token": reply["access_token"], "token_type": reply.get("token_type", "Bearer"),
            "scope": reply.get("scope", ""), "profile": told,
            "expires_at": int(time.time()) + int(reply.get("expires_in") or 0),
            **({} if machine.hosted() else {"refresh_token": reply.get("refresh_token", "")})}


def token_for(username: str, env: dict[str, str], where: Path) -> str:
    """A token for one of the fixture users, from the realm the service trusts, through the browser app's
    own client — so the token is the one that person would have had."""
    return signed_in(username, env, where)["access_token"]


def signed_in(username: str, env: dict[str, str], where: Path) -> dict:
    """What the sign-in server answers a fixture user's name and password with: the tokens and their terms."""
    person = next((one for one in people(where) if one["username"] == username), None)
    if person is None:
        raise RuntimeError(f"no person {username} in docker/keycloak/realms or specs/<feature>/people/")
    realm = next(r for r in realms(where) if r.get("realm") == person["realm"])
    issuer = next((value for name, value in env.items() if name.endswith("OIDC_ISSUER")
                   and value.rstrip("/").endswith(f"/realms/{person['realm']}")), "")
    if not issuer:
        held = keycloak(where)
        issuer = f"http://localhost:{env.get(held.get('variable', ''), '')}/realms/{person['realm']}"
    client = next((c["clientId"] for c in realm.get("clients") or [] if c.get("publicClient")
                   and c.get("redirectUris")), "")
    return post_form(f"{issuer.rstrip('/')}/protocol/openid-connect/token",
                     {"grant_type": "password", "client_id": client, "username": person.get("sign_in") or username,
                      "password": person["password"], "scope": "openid email profile"})


#: A date a story names relative to the day it is run: `{today}`, `{today+3}`, `{next-thu}`, `{next-thu+7}`.
#: The weekday is the first one strictly after today; the number is days on from there.
DATE = re.compile(r"\{(today|next-(mon|tue|wed|thu|fri|sat|sun))(?:([+-])(\d{1,3}))?\}")
#: Anything that set out to be a relative date. One of these `DATE` does not read is written into the record
#: as it stands: manda's S148 gave a workspace created at `{today-8}T08:00:00.000Z` when only `+` was read,
#: and the list of every deal answered 500 from then on, for everyone.
DATELIKE = re.compile(r"\{(?:today|next-)[^{}]*\}")
WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def dated(value: object, today: date | None = None) -> object:
    """A story's value with its relative dates written out, as `YYYY-MM-DD`.

    A story that names a day goes stale on its own: game-club-manager's GN1 gave *Thursday 19 and 26
    November*, the service takes only one of a club's next four nights, and from the 20th the story that
    had seeded green was refused with nothing changed. A date in a story is nearly always *soon*, so it can
    say that: `{next-thu}` is the next Thursday whenever the story is run, and `{next-thu+7}` the one after.
    A story about something that already happened says `{today-8}`.
    """
    if isinstance(value, str):
        def written(found: re.Match[str]) -> str:
            day = today or date.today()
            if found.group(2):
                ahead = (WEEKDAYS.index(found.group(2)) - day.weekday()) % 7 or 7
                day += timedelta(days=ahead)
            days = int(found.group(4) or 0) * (-1 if found.group(3) == "-" else 1)
            return (day + timedelta(days=days)).isoformat()
        return DATE.sub(written, value)
    if isinstance(value, list):
        return [dated(one, today) for one in value]
    if isinstance(value, dict):
        return {key: dated(one, today) for key, one in value.items()}
    return value


def undated(value: object) -> list[str]:
    """Every relative date in a story's value that `dated` would leave as it is written, in order, once each."""
    if isinstance(value, str):
        return [found for found in dict.fromkeys(DATELIKE.findall(value)) if not DATE.fullmatch(found)]
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return list(dict.fromkeys(token for one in value for token in undated(one)))
    return []


def filled(value: object, kept: dict[str, object]) -> object:
    """A step's path or body with `{name}` replaced by what an earlier step kept, and its relative dates
    (`dated`) written out."""
    if isinstance(value, str):
        value = str(dated(value))
        whole = re.fullmatch(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", value)
        if whole and whole.group(1) in kept:
            return kept[whole.group(1)]
        return re.sub(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", lambda m: str(kept.get(m.group(1), m.group(0))), value)
    if isinstance(value, list):
        return [filled(one, kept) for one in value]
    if isinstance(value, dict):
        return {key: filled(one, kept) for key, one in value.items()}
    return value


def picked(answer: object, path: str) -> object:
    for part in path.split("."):
        if isinstance(answer, dict):
            answer = answer.get(part)
        elif isinstance(answer, list) and part.isdigit() and int(part) < len(answer):
            answer = answer[int(part)]
        else:
            return None
    return answer


def seed_door(where: Path, env: dict[str, str], service: dict, given: list[dict], log: Path) -> str:
    """Append the events the stories give, through the service's own seed door — `make seed-<service>
    FILE=<json>` — before the first step. `""` where every event went in, else why not.

    Never through an HTTP route: the door is a process with the store's credentials, appending at the
    stream's current version with an id derived from the event, so a replay records nothing twice. The
    door is the language package's where it brings one, in the Makefile; where it does not, the project
    builds its own, as a target in `project.mk`, and a story waits on nobody's release. Where neither has
    one the story fails, because its steps read what the givens would have written, and the message says
    what the fleet builds, so the hand-back is the mender's and never a person's.
    """
    door = f"seed-{service['name']}"
    found = make_targets(where)
    target = door if door in found else "seed" if "seed" in found else ""
    argv = ["make", target]
    if not target and door in make_targets(where, PROJECT_MAKE):
        target, argv = door, ["make", "-f", PROJECT_MAKE, door]
    if not target:
        return (f"no seed door yet: neither the Makefile nor {PROJECT_MAKE} has a {door} target, so this story's "
                f"given events cannot be loaded and the story fails until they can. The project builds its own: "
                f"hand it back as a need by the fleet, with --check 'text:{PROJECT_MAKE}:\"{door}:\"' and --dark, "
                f"for a {door} target in {PROJECT_MAKE} (make -f {PROJECT_MAKE} {door} FILE=<json>) that runs a "
                f"script beside the {service['name']} service, which reads the file's {{stream, event, data}} "
                f"list and appends each through the service's own event-store adapter at its stream's current "
                f"version, skipping one already on that stream")
    HOME.mkdir(parents=True, exist_ok=True)
    file = HOME / f"given-{service['name']}.json"
    file.write_text(json.dumps(given, indent=2) + "\n", encoding="utf-8")
    try:
        # Forward slashes whatever the platform: `make` hands the value to a POSIX shell, which reads a Windows
        # path's backslashes as escapes, so the door was handed a file that is not there and always refused.
        run([*argv, f"FILE={file.as_posix()}"], where, env, log)
    except RuntimeError as fault:
        return f"the seed door refused: {fault}"
    return ""


def seed(where: Path, env: dict[str, str], state: dict, only_new: bool, api: str = "", only: str = "") -> None:
    """Each slice's story, through the API, as the person it names. One that fails stops that slice's story
    and no other's: the rest of the data is still worth having, and the failure names what refused it.

    `api` and `only` are a slice checking its own story before it merges: against the app its berth runs,
    not Try it's, which has none of its routes yet. What the stories *give* — events for marks whose
    setters are not built — goes through the seed door first, once per service with every story's givens
    in story order; a story whose givens were refused fails the way a refused step fails it."""
    service = next((app for app in deployables() if app["kind"] == "service"), None)
    if service is None:
        return
    base = api.rstrip("/") or f"http://localhost:{service['port'] + offset()}"
    done = set(state.get("seeded", [])) if only_new else set()
    failed = [] if not only_new else list(state.get("seed_failed", []))
    links = list(state.get("links", [])) if only_new else []
    tokens: dict[str, str] = {}
    stories: list[tuple[str, dict]] = []
    for name, path in scenarios(where):
        if name in done or (only and name.rsplit("/", 1)[-1] != only):
            continue
        try:
            stories.append((name, json.loads(path.read_text(encoding="utf-8"))))
        except ValueError as fault:
            failed.append({"slice": name, "step": "", "said": f"try-it.json is not JSON: {fault}"})
    unread = {name: undated([story.get("given"), story.get("steps")])
              for name, story in stories if isinstance(story, dict)}
    for name, left in unread.items():
        if left:
            failed.append({"slice": name, "step": "its dates",
                           "said": f"{', '.join(left)} is not a date this reads, so nothing of it was loaded"})
    stories = [(name, story) for name, story in stories if not unread.get(name)]
    giving = [(name, story) for name, story in stories if isinstance(story, dict) and story.get("given")]
    refused_given = ""
    if giving:
        events = [{**dict(dated(one)), "slice": name}  # type: ignore[call-overload]
                  for name, story in giving for one in story["given"] if isinstance(one, dict)]
        refused_given = seed_door(where, env, service, events, HOME / "seed-door.log")
        state.setdefault("given", {}).update({name: len(story["given"]) for name, story in giving})
    for name, story in stories:
        if not isinstance(story, dict):
            failed.append({"slice": name, "step": "", "said": "try-it.json is not one JSON object"})
            continue
        if story.get("given") and refused_given:
            failed.append({"slice": name, "step": "given", "said": refused_given})
            continue
        kept: dict[str, object] = {}
        for number, one in enumerate(story.get("steps") or [], start=1):
            who = one.get("as") or story.get("as", "")
            try:
                if who and who not in tokens:
                    tokens[who] = token_for(who, env, where)
                headers = {"Idempotency-Key": str(uuid.uuid4()), **(one.get("headers") or {})}
                answer = request_within(float(one.get("wait") or 0), one.get("method", "GET"),
                                        base + str(filled(one["path"], kept)), filled(one.get("body"), kept),
                                        tokens.get(who, ""), filled(headers, kept))
            except urllib.error.HTTPError as refused:
                said = refused.read().decode(errors="replace")[:300]
                refused.close()
                failed.append({"slice": name, "step": one.get("say") or f"step {number}",
                               "said": f"{refused.code} {said}"})
                break
            except (OSError, RuntimeError, KeyError, ValueError) as fault:
                failed.append({"slice": name, "step": one.get("say") or f"step {number}", "said": str(fault)})
                break
            for key, at in (one.get("keep") or {}).items():
                kept[key] = picked(answer, at)
        else:
            done.add(name)
            state.setdefault("records", {})[name] = len(story.get("steps") or [])
            # Where in the browser app the story's records are: an app with no list of them has no other way
            # to reach what was just made.
            for opened in story.get("open") or []:
                links.append({"slice": name, "label": str(opened.get("label", "")),
                              "path": str(filled(opened.get("path", "/"), kept)),
                              "as": str(opened.get("as") or story.get("as", "")),
                              # Given, not made: the person is looking at the slice, seeded to a state.
                              **({"given": True} if story.get("given") else {})})
    state["seeded"] = sorted(done)
    state["seed_failed"] = failed
    state["links"] = links
    write_state(state)


def fairway_of(feature: str, slice_id: str) -> str:
    """Which fairway's deck log a slice's line belongs in: the captain says so in `SLIPWAI_FAIRWAY` for
    every session it dispatches, and the chart says so for a session run by hand."""
    named = os.environ.get("SLIPWAI_FAIRWAY", "")
    if named:
        return named
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import clearance  # type: ignore[import-not-found]  # noqa: PLC0415
        # The one chart, where the slice's own feature has none: a further feature's slices are rows on it.
        charted = clearance.chart(feature)[0] or clearance.chart()[0]
        return str(((charted.get("slices") or {}).get(slice_id) or {}).get("fairway", ""))
    except Exception:  # noqa: BLE001 — no chart is an answer, said below
        return ""


def deck_of(feature: str, fairway: str) -> Path:
    """The stream's one log: where the captain said it is (`SLIPWAI_DECK`), else under the feature the chart
    is written under, which for a further feature's slice is not its own."""
    told = os.environ.get("SLIPWAI_DECK", "")
    if told:
        return ROOT / told
    return logs.deck_path(ROOT, logs.charted_feature(ROOT) or feature, fairway)


def write_seeded(name: str, records: int, given: int, api: str) -> str:
    """The `seeded` deck line for one story that ran green from a berth, or why none could be written.

    Written through `logs.entry`, the way a stage writes `mark-set`, into the fairway's own deck log: the
    captain holds the slice to this line, so a run that could not write it says so loudly rather than
    exiting 0 with the gate unmet.
    """
    feature, slice_id = name.split("/", 1)
    fairway = fairway_of(feature, slice_id)
    if not fairway:
        return (f"no `seeded` line for {slice_id}: nothing says which fairway it is in — set SLIPWAI_FAIRWAY or "
                f"put the slice on specs/{feature}/chart.yaml")
    commit = git("rev-parse", "HEAD") or "unrecorded"
    extra = {"api": api} if api else {}
    if given:
        extra["given"] = given
    line = logs.entry("seeded", fairway=fairway, slice=slice_id, records=records, commit=commit,
                      story=f"specs/{feature}/slices/{slice_id}/try-it.json", **extra)
    path = deck_of(feature, fairway)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line.line())
    return f"seeded: {slice_id} — {records} step(s) answered" + (f", {given} given" if given else "") + \
        f"; the line is in {path.relative_to(ROOT).as_posix()}"


# ---- the verbs -----------------------------------------------------------------------------------------------

def begin(verb: str) -> tuple[dict, Path]:
    HOME.mkdir(parents=True, exist_ok=True)
    state = read_state()
    if state.get("state") == "starting" and alive(int(state.get("runner", 0) or 0)) \
            and int(state["runner"]) != os.getpid():
        raise SystemExit(f"Try it is already {state.get('step', 'starting')}; wait for it")
    log = HOME / "try-it.log"
    log.write_text(f"{verb} at {time.strftime('%Y-%m-%dT%H:%M:%S')}\n", encoding="utf-8")
    return state, log


def data_mark(where: Path, env: dict[str, str]) -> str:
    """Which data this is: every Compose volume's name and when it was made, or `""` where Docker will not say.

    Try it keeps its data between runs and loads only the stories it has not loaded. That is a claim about a
    database, written in a file beside it, and nothing held the two together: manda's volume was made again
    under a state that still listed eighty stories as loaded, and twenty-four of its links opened *There is
    no such workspace*.
    """
    try:
        told = subprocess.run(["docker", "compose", "config", "--format", "json"], cwd=where, env=env,
                              capture_output=True, text=True, check=True, timeout=60)
        names = sorted(str(one.get("name", "")) for one in (json.loads(told.stdout).get("volumes") or {}).values()
                       if isinstance(one, dict) and one.get("name"))
        if not names:
            return ""
        made = subprocess.run(["docker", "volume", "inspect", "--format", "{{.Name}}={{.CreatedAt}}", *names],
                              capture_output=True, text=True, check=True, timeout=60)
        return " ".join(sorted(made.stdout.split("\n"))).strip()
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return ""


def data_gone(state: dict, mark: str) -> bool:
    """Whether the data the state describes is not the data that is there: both marks known, and different."""
    return bool(mark and state.get("data") and state["data"] != mark)


def backing(where: Path, env: dict[str, str]) -> bool:
    """Whether the Compose file has a service a plain `up` starts: one in no profile.

    A project on an embedded store keeps no database and no sign-in server there, only its own apps, each in
    the `app` profile. `docker compose up` then says *no service selected* and fails, and Try it stopped at
    *starting the database and sign-in* with nothing to start. True where Docker will not say, so what is
    wrong is said by the `up` itself."""
    try:
        told = subprocess.run(["docker", "compose", "config", "--services"], cwd=where, env=env,
                              capture_output=True, text=True, check=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return True
    return bool(told.stdout.split())


def up(state: dict, log: Path, fresh: bool, keep_data: bool) -> None:
    where = workspace()
    commit = git("rev-parse", trunk())
    previous = state.get("commit", "")
    state.update(state="starting", runner=os.getpid(), commit=commit, steps=[], error="",
                 previous=previous if previous and previous != commit else state.get("previous", ""),
                 started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    if not keep_data:
        state.update(seeded=[], seed_failed=[])
    write_state(state)
    try:
        install = place(commit)
        step(state, f"workspace at {commit[:7]}")
        make_room(where, state)
        env = environment(where)
        targets = make_targets(where)
        if install and "install" in targets:
            step(state, "installing dependencies")
            run(["make", "install"], where, env, log)
        if (where / "docker-compose.yml").is_file() and backing(where, env):
            if fresh:
                run(["docker", "compose", "down", "--volumes"], where, env, log)
            step(state, "starting the database and sign-in")
            run(["docker", "compose", "up", "-d", "--wait"], where, env, log)
            mark = data_mark(where, env)
            if keep_data and data_gone(state, mark):
                step(state, "its kept data was gone, so every story is loaded again")
                state.update(seeded=[], seed_failed=[], links=[], records={}, given={})
                keep_data = False
            state["data"] = mark or state.get("data", "")
            sign_in_server(where, env)
        if "migrate" in targets:
            step(state, "applying migrations")
            run(["make", "migrate"], where, env, log)
        step(state, "starting the app")
        start_apps(where, env, state)
        if scenarios(where):
            step(state, "loading example data")
            seed(where, env, state, only_new=keep_data)
        web = next((app for app in deployables() if app["kind"] == "web"), None)
        service = next((app for app in deployables() if app["kind"] == "service"), None)
        shown = web or service
        state.update(state="ready", step="ready", people=people(where), flags=flag_states(where),
                     new=whats_new(commit, state.get("previous", ""), state), capabilities=capability_rows(state),
                     url=machine.preview(in_front(where) or shown["port"] + offset()) if shown else "",
                     hands_sign_in=hands_sign_in(where))
        write_state(state)
    except (RuntimeError, OSError, subprocess.CalledProcessError, KeyError, ValueError) as fault:
        state.update(state="failed", error=str(fault), log=tail(log))
        write_state(state)
        raise SystemExit(str(fault)) from None


def down(state: dict, log: Path, forget: bool) -> None:
    stop_apps(state)
    where = workspace()
    if (where / "docker-compose.yml").is_file() and backing(where, env := environment(where)):
        run(["docker", "compose", "down", *(["--volumes"] if forget else [])], where, env, log)
    state.update(state="stopped", step="", runner=0, error="")
    write_state(state)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("verb", choices=("start", "refresh", "fresh", "stop", "status", "seed", "flag", "walks",
                                         "people", "film", "session"))
    parser.add_argument("rest", nargs="*")
    parser.add_argument("--slice", default="", help="seed: only this slice's story, from this checkout")
    parser.add_argument("--api", default="", help="seed --slice: the service to load it into, e.g. a berth's")
    parser.add_argument("--apply", action="store_true",
                        help="people: create the declared people the running sign-in server lacks (a berth's)")
    parser.add_argument("--example", default="", help="film chapter: the example being walked, as examples.md numbers it")
    parser.add_argument("--says", default="", help="film chapter: who is signed in and what they are about to do")
    asked = parser.parse_args(argv)
    if asked.verb == "film":
        act, feature, capability = (asked.rest + ["", "", ""])[:3]
        print(film(act, feature, capability, asked.slice, asked.example, asked.says))
        return 0
    if asked.verb == "people":
        # Who a story may sign in as, from this checkout; with `--apply`, made in whichever sign-in server
        # the environment names — a berth's, before `seed --slice` — the way Try it makes them in its own.
        env = own_settings()
        for person in people(ROOT):
            print(f"  {person['username']}  ({person['name']}, {person.get('source') or 'realm'})")
        if asked.apply:
            held = keycloak(ROOT)
            if not held or not held.get("variable") or not env.get(held["variable"]):
                raise SystemExit("people --apply: no sign-in server in docker-compose.yml, or its port is not set")
            base = f"http://localhost:{env[held['variable']]}"
            made = create_people(base, admin_token(base, held, patience=20), ROOT)
            print(f"created {made} in the sign-in server at {base}")
        return 0
    if asked.verb == "seed" and asked.slice:
        # A slice's own check, before it merges: its story from this checkout, into the app it runs, with
        # the settings this checkout has — nothing moved, nothing recorded in Try it's state. What *is*
        # recorded is the `seeded` deck line a green run earns, which is the gate the captain holds the
        # slice to: a story that was never run reads exactly like one that was refused.
        held: dict = {}
        env = own_settings()
        seed(ROOT, env, held, only_new=False, api=asked.api, only=asked.slice)
        print(json.dumps({"seeded": held["seeded"], "failed": held["seed_failed"], "links": held["links"]},
                         indent=2))
        if held["seed_failed"] or not held["seeded"]:
            return 1
        for name in held["seeded"]:
            said = write_seeded(name, held.get("records", {}).get(name, 0), held.get("given", {}).get(name, 0),
                                asked.api)
            print(said)
            if said.startswith("no `seeded` line"):
                return 1
        return 0
    if asked.verb == "status":
        print(json.dumps(status(), indent=2))
        return 0
    if asked.verb == "walks":
        print(walks())
        return 0
    if asked.verb == "session":  # one person's sign-in for the running app, as the board hands it over
        print(json.dumps(session_for((asked.rest + [""])[0], environment(workspace()), workspace())))
        return 0
    state, log = begin(asked.verb)
    if asked.verb == "flag":
        key, value = (asked.rest + ["", ""])[:2]
        off = turned_off()
        off = off - {key} if value == "on" else off | {key}
        FLAGS.write_text(json.dumps(sorted(off)) + "\n", encoding="utf-8")
        if state.get("state") == "ready":
            stop_apps(state)
            state.update(state="starting", runner=os.getpid())
            step(state, f"restarting the app with {key} {value}")
            start_apps(workspace(), environment(workspace()), state)
            state.update(state="ready", step="ready", flags=flag_states(workspace()))
            write_state(state)
        return 0
    if asked.verb == "stop":
        down(state, log, forget=False)
        print("Try it stopped")
        return 0
    if asked.verb == "seed":
        # Only what is not loaded yet: a story run twice is a second record, which the app may rightly refuse.
        seed(workspace(), environment(workspace()), state, only_new=True)
        print(json.dumps({"seeded": state["seeded"], "failed": state["seed_failed"]}, indent=2))
        return 1 if state["seed_failed"] else 0
    if asked.verb in ("refresh", "fresh") or state.get("state") in ("ready", "failed"):
        stop_apps(state)
    # Data is kept across a stop and a refresh, so only slices not yet seeded are; a fresh start forgets it.
    up(state, log, fresh=asked.verb == "fresh", keep_data=asked.verb != "fresh")
    print(f"Try it is ready at {state['url']}")
    for person in state.get("people") or []:
        print(f"  sign in as {person.get('sign_in') or person['username']} / {person['password']}  ({person['name']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
