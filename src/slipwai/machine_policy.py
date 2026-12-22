"""What this machine's owner allows a board on it to offer, and where a browser reaches that board.

A board on somebody's own laptop offers every harness the registry can launch, every model an agent offers
and every target installed, because the person choosing is the person who answers for the choice. A board
an organisation hosts for its people is not that: the organisation has agreed which agents and models run
on its account and where a product may be deployed, and a list that shows the rest is a list somebody
picks from once.

**One file, written by whoever administers the machine and read by everything.** `/etc/slipwai/policy.json`
(`%ProgramData%\\slipwai\\policy.json` on Windows), outside any person's home so the person the board runs
as cannot edit it:

    {
      "harnesses": ["claude", "codex"],
      "models": {"claude": ["opus", "sonnet"]},
      "profiles": {"claude": {"fast": "sonnet"}},
      "targets": ["none", "existing"],
      "target": "existing",
      "repository": "https://github.com/example/{name}",
      "installs": false,
      "sign_in": false,
      "origin": "https://board.example.org",
      "preview": "https://try-{port}.example.org",
      "projects": "~/projects",
      "person": {"header": "X-Slipwai-User", "from": "10.77.0.1"}
    }

**A missing key is no limit, and a missing file is no policy.** A machine without the file behaves exactly
as it did before this module existed, which is every machine there was. A list names what is allowed and
everything else is not offered at all: not greyed out, not listed with a reason, because a row a person
cannot choose is a row that asks to be chosen.

**The order of `harnesses` is the order they are preferred in**: a board nobody has set an agent for runs on the
first of them this machine can launch. **The order of a harness's `models` is the same**: where nobody has picked
one, a session is put on the first of them its agent offers. `profiles` is what a new project's `fast`, or any
other, runs on for each harness; one it does not name runs on the project's default model.

**A file that cannot be read allows nothing.** A policy that lifted every limit the day somebody left a
comma out would be a policy that held only while nobody touched it. `fault()` is the sentence the settings
page says instead.

**`installs: false` is the machine's owner installing everything.** No tool from the machine card, and no
package from the Packages tab: that tab lists only what is here, and its install route refuses.

**`origin` and `preview` are where, not what.** A board behind a gateway is asked for by a name it does not
bind, and the app Try it starts is on a port of a machine the browser is not on. `origin` is the one other
address `post_guard.py` takes a POST from; `preview` is what a port on this machine is called from outside,
with `{port}` where the number goes. `projects` is the one folder a hosted board keeps its projects in:
with it, nobody at the board is asked for a path on a machine they cannot see (`hosted_folders.py`). The
project's own `scripts/agents/machine.py` reads the same file,
because those scripts cannot import the keel.

**`target` is where a project goes when nobody has said**, one of the targets allowed. Without it that is the
catalogue's default, this machine. `repository` is where a project that deploys is pushed when nobody has said,
with `{name}` for the project's own: a hosted board's projects belong to one organisation, and a project with no
repository is one that is never deployed.

**`person` is who is at the board, where a gateway in front of it has checked.** Several people share a
hosted board, and the gateway that signed them in passes the login on in `header`. The board believes it
only from `from`, the one address that gateway reaches it from; from anywhere else, an agent on the same
machine included, the header is nobody (`people.py`).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

#: The lists a policy may carry, each a list of names.
LISTS = ("harnesses", "targets")
#: The things a policy may turn off, each `false` to do so.
SWITCHES = ("installs", "sign_in")


def where() -> Path:
    """The policy file's path on this platform. Looked up when asked, so a test can move it."""
    if sys.platform == "win32":
        return Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "slipwai" / "policy.json"
    return Path("/etc/slipwai/policy.json")


def read(path: Path | None = None) -> tuple[dict, str]:
    """The policy and what is wrong with it: `({}, "")` with no file, `({}, <why>)` with one nobody can read."""
    path = where() if path is None else path
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}, ""
    except OSError as error:
        return {}, f"{path} could not be read ({error.strerror or error}), so this machine's policy allows nothing"
    try:
        held = json.loads(text)
    except ValueError as error:
        return {}, f"{path} is not JSON ({error}), so this machine's policy allows nothing"
    if not isinstance(held, dict):
        return {}, f"{path} is not a JSON object, so this machine's policy allows nothing"
    return held, ""


def fault() -> str:
    """Why the policy allows nothing, or `''` where it reads or there is none."""
    return read()[1]


def allowed(kind: str) -> set[str] | None:
    """The names the policy allows of one kind, or `None` where it sets no limit on that kind."""
    held, wrong = read()
    if wrong:
        return set()
    listed = held.get(kind)
    return {str(one) for one in listed} if isinstance(listed, list) else None


def first(kind: str, names: list[str]) -> str:
    """The one of `names` this machine's owner lists first, or `''` where the policy lists none of them: what is
    used where nobody has said, so a name added to the end of a list changes nobody's."""
    listed = read()[0].get(kind)
    return next((str(one) for one in listed if one in names), "") if isinstance(listed, list) else ""


def allows(kind: str, name: str) -> bool:
    limit = allowed(kind)
    return limit is None or name in limit


def narrowed(kind: str, names: list[str] | tuple[str, ...]) -> list[str]:
    """`names`, in their own order, without the ones the policy does not allow."""
    limit = allowed(kind)
    return list(names) if limit is None else [one for one in names if one in limit]


def models(harness: str) -> set[str] | None:
    """The model identifiers the policy allows one harness, or `None` where it sets no limit for it."""
    held, wrong = read()
    if wrong:
        return set()
    listed = held.get("models")
    mine = listed.get(harness) if isinstance(listed, dict) else None
    return {str(one) for one in mine} if isinstance(mine, list) else None


def models_listed(harness: str) -> list[str]:
    """The models the policy allows one harness in the order it lists them, or none where it sets no limit: the
    first is what a session runs on where nobody has picked, so the strongest goes first."""
    listed = read()[0].get("models")
    mine = listed.get(harness) if isinstance(listed, dict) else None
    return [str(one) for one in mine] if isinstance(mine, list) else []


def profiles(harness: str) -> dict[str, str]:
    """The model the policy gives each of a harness's profiles in a new project, where it allows that model."""
    listed = read()[0].get("profiles")
    mine = listed.get(harness) if isinstance(listed, dict) else None
    return {str(name): str(model) for name, model in mine.items() if allows_model(harness, str(model))} \
        if isinstance(mine, dict) else {}


def allows_model(harness: str, model: str) -> bool:
    limit = models(harness)
    return limit is None or model in limit


def preferred_target() -> str:
    """The target a project goes to when nobody has said, or `''` where the policy names none it allows."""
    named = str(read()[0].get("target") or "")
    return named if named and allows("targets", named) else ""


def repository(name: str) -> str:
    """Where a project of this name is pushed when nobody has said, or `''`: the policy's `repository` with the
    name in it."""
    template = str(read()[0].get("repository") or "")
    return template.replace("{name}", name) if name and "{name}" in template else ""


def off(switch: str) -> bool:
    """Whether the policy turns one of `SWITCHES` off. Only `false` does: a missing key leaves it on."""
    held, wrong = read()
    return bool(wrong) or held.get(switch) is False


def origin() -> str:
    """The address a browser reaches this board at when it is not the one bound, as `scheme://host[:port]`
    in lower case — or `''`. Anything that is not an origin is none: a path, a name with no scheme."""
    split = urlsplit(str(read()[0].get("origin") or ""))
    return f"{split.scheme}://{split.netloc}".lower() if split.scheme in ("http", "https") and split.netloc else ""


def preview(port: int) -> str:
    """What a browser calls a port on this machine: the policy's `preview` with the number in it, else
    `http://localhost:<port>`, which is what it is called from the machine itself."""
    template = str(read()[0].get("preview") or "")
    if "{port}" in template and urlsplit(template).scheme in ("http", "https"):
        return template.replace("{port}", str(port)).rstrip("/")
    return f"http://localhost:{port}"


def projects() -> Path | None:
    """The folder a hosted board keeps its projects in, or `None` where the policy names none — which is
    every machine a person sits at, where a folder is chosen with that machine's own dialog. Absolute, or
    under the home of whoever the board runs as (`~/projects`); anything else is no answer."""
    named = str(read()[0].get("projects") or "")
    path = Path(named).expanduser() if named else None
    return path if path is not None and path.is_absolute() else None


def hosted() -> bool:
    """Whether a browser reaches this machine's ports by another name: the policy carries a `preview`."""
    return preview(1) != "http://localhost:1"


def person() -> tuple[str, str] | None:
    """The header a gateway names the signed-in person in and the address it alone sends it from, or `None`
    where the policy names no gateway — every machine a person sits at."""
    held = read()[0].get("person")
    if not isinstance(held, dict):
        return None
    header, sender = str(held.get("header") or "").strip(), str(held.get("from") or "").strip()
    return (header, sender) if header and sender else None
