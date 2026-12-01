"""Contract 1, held: a forge's `scripts/forge.py` run against a stand-in on this machine.

A target and a forge are written in different repositories and meet inside a project where no keel is
present to hold either to a shape (`docs/forge-plan.md`, D4). So the verbs, the JSON and the exit codes of
`forge.py` are the API between them, versioned by `contract`, and this is where a forge is held to it.

**Against a stand-in, never the forge.** A suite that needed an account would be one no contributor could
run and no fork could gate on. The package ships `conformance/stand-in.json`, the answers its forge would
give, and the suite serves them: the HTTP routes from `http.server` on `127.0.0.1`, and any command-line
tool the script calls as a stub put first on `PATH`. The suite does not know any forge's API, so the
package says what its forge answers; what the suite holds is what `forge.py` makes of it.

What is checked, all at once:

- `describe` prints the contract's object, agrees with `forge.json`, names the repository the remote names,
  and **makes no request at all** — it is the one verb a caller may run anywhere, offline.
- `ci-runs` prints a list of runs in the harbourmaster's shape: newest first is the forge's to keep, but
  each run's five fields, and `headSha` as a full commit, are held here.
- A verb that is not contract 1's exits 2, and each verb the forge does not claim exits 3, with nothing on
  standard output: exit 3 is how a caller learns to skip, and a forge that answered 1 would read as broken.

The remote is always `<stand-in>/slipwai/conformance.git`, over plain HTTP, so a forge reaches its API by the
scheme the remote was typed with — which a forge served over plain HTTP needs anyway.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

CONTRACT = 1
#: Where a forge package keeps the answers its forge would give.
STAND_IN = "conformance/stand-in.json"
#: The repository every remote the suite hands `forge.py` names.
REPOSITORY = "slipwai/conformance"
#: The fields `describe` prints, every one of them owed.
DESCRIBED = ("contract", "forge", "host", "api", "repository", "identity", "ci", "capabilities")
#: The fields of one run, which are the harbourmaster's `gh run list --json` fields as they have always been.
RUN = ("status", "conclusion", "headSha", "workflowName", "url")
#: Each verb a forge owes only where it claims it, with arguments enough to get past a usage check.
CLAIMED = {"failed-log": ("failed-log", "--url", "https://forge.example/run/1"),
           "variables": ("set-variable", "SLIPWAI_CONFORMANCE", "1"),
           "secrets": ("set-secret", "SLIPWAI_CONFORMANCE"),
           "environments": ("ensure-environment", "production"),
           "dispatch": ("dispatch", "deploy.yml")}
SHA = re.compile(r"^[0-9a-f]{40}$")
#: Long enough for a slow interpreter to start, short enough that a forge waiting on a network that is not
#: there is a finding rather than a hung suite.
TIMEOUT = 60


class Stand(BaseHTTPRequestHandler):
    """Answers each request from the package's routes, and counts it."""

    routes: dict[str, Any] = {}
    asked: list[str] = []

    def answer(self) -> None:
        key = f"{self.command} {self.path.split('?', 1)[0]}"
        type(self).asked.append(key)
        route = self.routes.get(key)
        status, body = (route.get("status", 200), route.get("body")) if isinstance(route, dict) else (
            404, {"message": f"the stand-in has no route for {key}"})
        data = b"" if body is None else json.dumps(body).encode("utf-8")
        self.send_response(int(status))
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = answer

    def log_message(self, *_: object) -> None:  # the suite's output is its report, not a request log
        return


def stubs(tools: dict[str, Any], into: Path) -> None:
    """A stub on `PATH` for each tool the stand-in names, answering each call by the first matching prefix.

    A Python file the stub runs with this interpreter, behind a launcher each platform can start: a script
    with a `#!` line, and a `.cmd` beside it on Windows, where a `#!` line means nothing to `CreateProcess`.
    """
    for tool, answers in tools.items():
        replies = into / f"{tool}.json"
        replies.write_text(json.dumps(answers if isinstance(answers, list) else []), encoding="utf-8")
        program = into / f"{tool}-stub.py"
        program.write_text(
            "import json, sys\n"
            f"answers = json.load(open({str(replies)!r}, encoding='utf-8'))\n"
            "argv = sys.argv[1:]\n"
            "for one in answers:\n"
            "    if argv[:len(one.get('args', []))] == one.get('args', []):\n"
            "        sys.stdout.write(one.get('stdout', ''))\n"
            "        sys.stderr.write(one.get('stderr', ''))\n"
            "        raise SystemExit(one.get('exit', 0))\n"
            f"sys.stderr.write('the stand-in has no answer for {tool} ' + ' '.join(argv) + '\\n')\n"
            "raise SystemExit(1)\n", encoding="utf-8")
        launcher = into / tool
        launcher.write_text(f"#!{sys.executable}\nexec(open({str(program)!r}, encoding='utf-8').read())\n",
                            encoding="utf-8")
        launcher.chmod(0o755)
        if os.name == "nt":
            (into / f"{tool}.cmd").write_text(f'@"{sys.executable}" "{program}" %*\r\n', encoding="utf-8")


def ran(script: Path, argv: tuple[str, ...], env: dict[str, str], cwd: Path) -> tuple[int, str, str]:
    """`forge.py` run as the toolkit runs it — this interpreter, the repository as working directory."""
    try:
        done = subprocess.run([sys.executable, str(script), *argv], cwd=cwd, env=env, capture_output=True,
                              text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=TIMEOUT, check=False)
    except subprocess.TimeoutExpired:
        return -1, "", f"did not finish in {TIMEOUT}s"
    return done.returncode, done.stdout, done.stderr


def said(verb: str, code: int, err: str) -> str:
    """How a run is named in a finding: the verb, its exit, and the last line it wrote to stderr."""
    tail = next((line.strip() for line in reversed(err.splitlines()) if line.strip()), "nothing on stderr")
    return f"`forge.py {verb}` exited {code}: {tail[:300]}"


def describe_findings(described: Any, manifest: dict, host: str) -> list[str]:
    """What is wrong with `describe`'s object, measured against the manifest and the remote it was given."""
    if not isinstance(described, dict):
        return ["`forge.py describe` printed something other than one JSON object"]
    found = [f"`describe` printed no `{field}`" for field in DESCRIBED if field not in described]
    # Each field against what it must equal, and who says so: the contract, the remote, or the manifest.
    expected = {"contract": (CONTRACT, "contract 1"), "forge": (manifest["name"], "forge.json"),
                "host": (host, "the remote it was given"), "repository": (REPOSITORY, "the remote it was given"),
                "identity": (manifest["identity"], "forge.json"), "ci": (manifest["ci"], "forge.json"),
                "capabilities": (sorted(manifest.get("capabilities", [])), "forge.json")}
    for field, (want, who) in expected.items():
        if field not in described:
            continue
        given = sorted(described[field]) if field == "capabilities" and isinstance(described[field], list) \
            else described[field]
        if given != want:
            found.append(f"`describe` says {field} is {described[field]!r}, where {who} says {want!r}")
    if "api" in described and not (isinstance(described["api"], str) and described["api"]):
        found.append("`describe`'s api is not the URL of the forge's API")
    return found


def runs_findings(runs: Any, limit: int) -> list[str]:
    """What is wrong with `ci-runs`' list, by the harbourmaster's shape."""
    if not isinstance(runs, list):
        return ["`forge.py ci-runs` printed something other than one JSON list"]
    if not runs:
        return ["`ci-runs` printed no runs, so the stand-in proves nothing: give it a route with a run or two"]
    if len(runs) > limit:
        return [f"`ci-runs --limit {limit}` printed {len(runs)} runs"]
    found: list[str] = []
    for index, run in enumerate(runs):
        if not isinstance(run, dict) or any(field not in run for field in RUN):
            found.append(f"`ci-runs` run {index} is not {{{', '.join(RUN)}}}")
            continue
        if not all(isinstance(run[field], str) for field in ("status", "workflowName", "url")):
            found.append(f"`ci-runs` run {index}'s status, workflowName and url are strings")
        if not (run["conclusion"] is None or isinstance(run["conclusion"], str)):
            found.append(f"`ci-runs` run {index}'s conclusion is a word or null")
        if not (isinstance(run["headSha"], str) and SHA.match(run["headSha"])):
            found.append(f"`ci-runs` run {index}'s headSha {run['headSha']!r} is not a full commit")
    return found


def check(package: Path, manifest: dict, script: Path) -> list[str]:
    """Every way `script` breaks contract 1 against the package's own stand-in, all at once."""
    try:
        stand = json.loads((package / STAND_IN).read_text(encoding="utf-8"))
    except OSError:
        return [f"ships no {STAND_IN}, so its contract cannot be run without an account: the routes and tool "
                f"answers its forge would give, as `slipwai package new --kind forge` writes them"]
    except (ValueError, UnicodeDecodeError) as error:
        return [f"{STAND_IN} is not valid JSON: {error}"]
    if not isinstance(stand, dict):
        return [f"{STAND_IN} is an object holding `routes` and `tools`"]
    Stand.routes, Stand.asked = dict(stand.get("routes") or {}), []
    server = ThreadingHTTPServer(("127.0.0.1", 0), Stand)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(prefix="slipwai-forge-") as scratch:
            area = Path(scratch)
            (area / "bin").mkdir()
            (area / "repository").mkdir()
            stubs(dict(stand.get("tools") or {}), area / "bin")
            return contract(script, manifest, f"http://127.0.0.1:{server.server_address[1]}", area)
    finally:
        server.shutdown()
        server.server_close()


def contract(script: Path, manifest: dict, base: str, area: Path) -> list[str]:
    """The verbs run against the stand-in at `base`, with the credential filled by a value nothing accepts."""
    env = {**os.environ, "PATH": os.pathsep.join([str(area / "bin"), os.environ.get("PATH", "")]),
           "NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost", "PYTHONDONTWRITEBYTECODE": "1"}
    credential = manifest.get("credential", {})
    if credential.get("kind") == "token":
        env[credential["env"]] = "slipwai-conformance-token"
    remote = ("--remote", f"{base}/{REPOSITORY}.git")
    cwd = area / "repository"
    found: list[str] = []
    code, out, err = ran(script, ("describe", *remote), env, cwd)
    if Stand.asked:
        found.append(f"`describe` made {len(Stand.asked)} request(s); it is answered from the remote and the "
                     f"forge's own facts, with no network")
    found += [said("describe", code, err)] if code != 0 else describe_findings(loaded(out), manifest, "127.0.0.1")
    code, out, err = ran(script, ("ci-runs", "--branch", "main", "--limit", "5", *remote), env, cwd)
    found += [said("ci-runs", code, err)] if code != 0 else runs_findings(loaded(out), 5)
    code, out, _ = ran(script, ("no-such-verb", *remote), env, cwd)
    if code != 2 or out.strip():
        found.append(f"a verb that is not contract 1's exited {code}{' and printed on stdout' if out.strip() else ''},"
                     f" where the contract says 2 with nothing on stdout")
    unclaimed = {capability: argv for capability, argv in CLAIMED.items()
                 if capability not in manifest.get("capabilities", [])}
    if manifest.get("identity") != "oidc":
        unclaimed["identity: oidc"] = ("oidc-subject",)
    for claim, argv in unclaimed.items():
        code, out, _ = ran(script, (*argv, *remote), env, cwd)
        if code != 3 or out.strip():
            found.append(f"`forge.py {argv[0]}` exited {code}, and this forge does not claim {claim}: the contract "
                         f"says 3 with nothing on stdout, which is how a caller knows to skip it")
    return found


def loaded(out: str) -> Any:
    """Standard output as the one JSON value the contract says it is, or None where it is anything else."""
    try:
        return json.loads(out)
    except ValueError:
        return None
