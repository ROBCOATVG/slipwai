"""What `slipwai package new --kind forge` writes, as text.

Beside the other kinds' templates rather than in them, for the reason `target_templates` gives: a split by
kind is a seam a reader navigating by kind actually wants.

**The scaffold is a forge this keel loads and whose contract passes.** Its `scripts/forge.py` speaks a small
made-up HTTP API — the one its own `conformance/stand-in.json` answers — so `slipwai package check` passes
the moment it is written, and a publisher replaces the API calls with their forge's one function at a time
while the suite keeps saying whether the contract still holds. The in-tree toy forge (`packages/toy-forge`)
is this scaffold, written once and kept as the suite's fixture.

The tokens are `@NAME@`, `@MODULE@`, `@TITLE@`, `@VARIABLE@` and `@COMMAND@` rather than `str.format`
fields, because a Python file and a JSON document are mostly braces.
"""
from __future__ import annotations

FORGE_MODULE = '''"""@TITLE@: the forge protocol, as this keel asks it.

The loader imports this module from the package directory and reads `FORGE`. Almost everything a keel needs
of a forge is in `forge.json` (the hosts, the credential, the identity, the CI dialect) or is a verb of
`scripts/forge.py`, which is the one implementation of every call to the forge's API. This module says which
files a project is given and which tools they need.
"""
from __future__ import annotations

from slipwai.forge_protocol import SCRIPTS, TOOLS, Forge

FORGE = Forge(
    name="@NAME@",
    answers={
        # What a project gets under `scripts/`, by the path it lands at. `scripts/forge.py` is owed.
        SCRIPTS: {"scripts/forge.py": "scripts/forge.py"},
        # The tools `scripts/forge.py` needs on the machine: (command, why, where to get it). A forge spoken
        # to over HTTP with the standard library needs none; one spoken to through its CLI names it here.
        TOOLS: (),
    },
)
'''

FORGE_SCRIPT = '''#!/usr/bin/env python3
"""@TITLE@: the forge, as a project and a target ask it. Contract 1.

Run from the repository's root as `python3 scripts/forge.py <verb> [arguments] [--remote <url>]`. It reads
`origin` as typed (`git config --get remote.origin.url`, never an `insteadOf` rewrite), or the `--remote`
it is given, and prints JSON on stdout and nothing else there. The token comes from @VARIABLE@ and never
from argv, where every process on the machine can read it.

The standard library only, one file, no `/dev/tty`: it runs inside a generated project, where no slipwai is
installed, on Linux, macOS and Windows under Git Bash.

Exit codes: 0 done; 1 failed, with one line on stderr ending in what fixes it; 2 usage; 3 this forge does
not do that; 4 the forge could not be reached or the credential was refused, naming the credential.

TODO: this speaks a small made-up API — the one `conformance/stand-in.json` answers. Replace `api_of`,
`ensure_repo` and `ci_runs` with your forge's own calls, one at a time, keeping `slipwai package check .`
green as you go: the stand-in's routes change with them.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

CONTRACT = 1
FORGE = "@NAME@"
TOKEN = "@VARIABLE@"
#: Facts about this forge, said here as `forge.json` says them: `describe` answers them with no network.
IDENTITY = "stored"
CI = {"dialect": "actions", "directory": ".github/workflows"}
CAPABILITIES: list[str] = []
#: The verbs contract 1 names that this forge does not do. Each exits 3, which a caller reads as "not here".
NOT_HERE = ("failed-log", "set-variable", "set-secret", "ensure-environment", "dispatch", "oidc-subject")
#: An scp-like remote, `git@host:owner/name.git`, which has no scheme for `urlsplit` to read.
SCP = re.compile(r"^(?:[^@/]+@)?(?P<host>[^:/]+):(?P<path>[^/].*)$")


class Refused(Exception):
    """A failure this script says in one line, with the exit code that classifies it."""

    def __init__(self, line: str, code: int = 1) -> None:
        super().__init__(line)
        self.code = code


def origin(given: str | None) -> str:
    """The remote this repository is on: the one given, or `origin` exactly as it was typed."""
    if given:
        return given
    try:
        said = subprocess.run(["git", "config", "--get", "remote.origin.url"], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, check=False)
    except OSError:
        said = None
    if said is None or said.returncode != 0 or not said.stdout.strip():
        raise Refused("this repository has no origin: git remote add origin <url>, or pass --remote <url>")
    return said.stdout.strip()


def parsed(remote: str) -> tuple[str, str, str]:
    """(scheme, host with any port, repository path) of a remote, whichever of the three ways it is written.

    The API is reached by the scheme the remote was typed with, so a forge served over plain HTTP (and the
    conformance suite's stand-in) is reached that way; an ssh remote's API is https.
    """
    split = urllib.parse.urlsplit(remote)
    if split.scheme in ("http", "https", "ssh") and split.hostname:
        scheme = split.scheme if split.scheme != "ssh" else "https"
        netloc = split.hostname + (f":{split.port}" if split.port and split.scheme != "ssh" else "")
        path = split.path
    elif match := SCP.match(remote):
        scheme, netloc, path = "https", match["host"], match["path"]
    else:
        raise Refused(f"{remote} is not a remote this forge reads: give an https or ssh URL with --remote <url>")
    path = path.strip("/")
    path = path[:-4] if path.endswith(".git") else path
    if path.count("/") < 1:
        raise Refused(f"{remote} names no owner and repository: git remote set-url origin <url>")
    return scheme, netloc, path


def api_of(scheme: str, netloc: str) -> str:
    """Where this forge's API is. TODO: your forge's own path, such as `/api/v1`."""
    return f"{scheme}://{netloc}/api"


def call(method: str, url: str, body: object | None = None) -> tuple[int, object]:
    """One request with the token, as (status, decoded JSON). 401 and 403 and an unreachable host exit 4."""
    token = os.environ.get(TOKEN, "")
    if not token:
        raise Refused(f"{TOKEN} is not set: make a token on the forge and export {TOKEN}", 4)
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"token {token}", "Accept": "application/json", "Content-Type": "application/json",
        "User-Agent": f"slipwai-forge-{FORGE}",
    })
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            status, raw = answer.status, answer.read()
    except urllib.error.HTTPError as error:
        if error.code in (401, 403):
            raise Refused(f"the forge refused {TOKEN} ({error.code}): make a new token and export {TOKEN}", 4) from None
        status, raw = error.code, error.read()
    except (urllib.error.URLError, OSError) as error:
        raise Refused(f"{url} could not be reached ({error}): check the remote and the network", 4) from None
    try:
        return status, json.loads(raw.decode("utf-8")) if raw.strip() else None
    except (UnicodeDecodeError, ValueError):
        raise Refused(f"{url} answered {status} with something that is not JSON: is the remote this forge?") from None


def describe(remote: str) -> dict:
    """Which forge, which repository, and the facts about the forge. No network."""
    scheme, netloc, path = parsed(remote)
    return {"contract": CONTRACT, "forge": FORGE, "host": urllib.parse.urlsplit(f"//{netloc}").hostname,
            "api": api_of(scheme, netloc), "repository": path, "identity": IDENTITY, "ci": CI,
            "capabilities": CAPABILITIES}


def ensure_repo(remote: str, private: bool) -> dict:
    """The repository, created only on a clear "not there". Anything else is a refusal, never a create."""
    scheme, netloc, path = parsed(remote)
    api = api_of(scheme, netloc)
    status, _ = call("GET", f"{api}/repos/{path}")
    if status == 200:
        return {"repository": path, "created": False}
    if status != 404:
        raise Refused(f"asking for {path} answered {status}, which is not \\"not there\\": nothing was created")
    status, _ = call("POST", f"{api}/repos", {"name": path, "private": private})
    if status not in (200, 201):
        raise Refused(f"creating {path} answered {status}: create it on the forge, then push")
    return {"repository": path, "created": True}


def ci_runs(remote: str, branch: str, limit: int) -> list[dict]:
    """The newest runs on a branch, in the harbourmaster's shape and words, newest first."""
    scheme, netloc, path = parsed(remote)
    query = urllib.parse.urlencode({"branch": branch, "limit": limit})
    status, said = call("GET", f"{api_of(scheme, netloc)}/repos/{path}/runs?{query}")
    if status == 404:
        raise Refused(f"{path} is not on the forge: python3 scripts/forge.py ensure-repo")
    if status != 200 or not isinstance(said, list):
        raise Refused(f"the run list for {path} answered {status}: try again, or read the runs on the forge")
    # TODO: map your forge's own words. `status` is `completed` or anything else; `conclusion` is read as
    # green for success, skipped and neutral, red for failure, timed_out and startup_failure, and a word that
    # cannot be mapped is passed through, which the reader calls "not a verdict".
    return [{"status": "completed" if run.get("done") else "in_progress", "conclusion": run.get("result"),
             "headSha": run.get("commit"), "workflowName": run.get("workflow"), "url": run.get("link")}
            for run in said[:limit] if isinstance(run, dict)]


def arguments(argv: list[str]) -> tuple[str, dict]:
    """The verb and its flags, or a usage refusal (exit 2). `--remote` may come anywhere."""
    if not argv:
        raise Refused("usage: forge.py <describe|ensure-repo|ci-runs> [--remote <url>]", 2)
    verb, rest, flags = argv[0], argv[1:], {}
    while rest:
        word = rest.pop(0)
        if word == "--private":
            flags["private"] = True
        elif word in ("--remote", "--branch", "--limit") and rest:
            flags[word[2:]] = rest.pop(0)
        else:
            raise Refused(f"{verb} does not take {word}: forge.py <describe|ensure-repo|ci-runs> [--remote <url>]", 2)
    return verb, flags


def main(argv: list[str]) -> int:
    try:
        if argv[:1] and argv[0] in NOT_HERE:
            raise Refused(f"{FORGE} does not do {argv[0]}; a caller skips it here", 3)
        verb, flags = arguments(argv)
        remote = origin(flags.get("remote"))
        if verb == "describe":
            said: object = describe(remote)
        elif verb == "ensure-repo":
            said = ensure_repo(remote, bool(flags.get("private")))
        elif verb == "ci-runs":
            limit = flags.get("limit", "20")
            if not str(limit).isdigit():
                raise Refused("--limit is a whole number of runs", 2)
            said = ci_runs(remote, flags.get("branch", "main"), int(limit))
        else:
            raise Refused(f"{verb} is not a verb of contract {CONTRACT}: describe, ensure-repo or ci-runs", 2)
    except Refused as refused:
        print(f"forge.py: {refused}", file=sys.stderr)
        return refused.code
    print(json.dumps(said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
'''

#: What the conformance suite serves while it runs `forge.py`: a route per request, keyed by method and path
#: with no query, each the status and JSON body the forge would answer. The suite's remote is always
#: `<stand-in>/slipwai/conformance.git`.
STAND_IN = '''{
  "routes": {
    "GET /api/repos/slipwai/conformance": {"status": 200, "body": {"name": "slipwai/conformance"}},
    "GET /api/repos/slipwai/conformance/runs": {"status": 200, "body": [
      {"done": true, "result": "success", "commit": "0123456789abcdef0123456789abcdef01234567",
       "workflow": "verify", "link": "https://forge.example/slipwai/conformance/runs/2"},
      {"done": true, "result": "failure", "commit": "89abcdef0123456789abcdef0123456789abcdef",
       "workflow": "verify", "link": "https://forge.example/slipwai/conformance/runs/1"}
    ]}
  },
  "tools": {}
}
'''

FORGE_README = '''# @TITLE@

A slipwai forge package: where a project's repository lives and its CI runs. `forge.json` says which hosts
it claims, how it is signed in to and which CI dialect it runs; `scripts/forge.py` is every call to its API,
and a project is given that file.

TODO: which forge this is, in two sentences.

## Installing

```sh
@COMMAND@ forge install <this directory>
```

## Checking it

```sh
@COMMAND@ package check .
```

The manifest, `FORGE`, the scripts it ships, and the **contract**: `scripts/forge.py describe` and `ci-runs`
run against `conformance/stand-in.json`, served on this machine. No network and no account.
'''
