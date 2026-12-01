"""Where trunk's CI is read: a remote, or a person's word that there is none, settled before the fleet sails.

The harbourmaster grants no merge it cannot check. Before each one it asks the forge whether trunk is green,
and a repository with no remote has no forge to ask, so every merge is refused until it has one or
`harbour.json` says `"ci": "off"`. game-club-manager found that out with three slices built and none merged:
the repository its person typed on the board had gone nowhere, because only a target that deploys was ever
handed it. So the board gives every project the remote it was told, and where it was told none it asks at
Cast off and Continue the build, once, rather than at the first merge after a day of work.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path

from .cli_telegraph import read, write
from .errors import GenerationError
from .init_run import Step
from .page_shell import esc
from .project.harbour import CONFIG
from .shell_environment import login_environment

#: What Cast off and Continue the build say while the question stands, and what the card says above them.
#: A remote on GitHub, as `owner/name`, in either spelling git takes: `git@github.com:o/n.git` or `https://...`.
GITHUB = re.compile(r"github\.com[:/](?P<repository>[^/\s]+/[^/\s]+?)(?:\.git)?/?$")
#: Any other forge over https, which is asked whether it is a Gitea: `https://host/owner/name(.git)`. An ssh
#: remote is not asked — its host is often not the one the API answers on (`git-ssh.` beside `git.`).
HTTPS = re.compile(r"^(?P<scheme>https?)://(?P<host>[^/\s]+)/(?P<repository>[^/\s]+/[^/\s]+?)(?:\.git)?/?$")

ASK = ("This repository has no remote, so the harbourmaster can read no CI before a merge and would refuse "
       "every one the fleet asks for. Add the remote trunk's CI runs on, or say this project has no CI.")


def has_remote(root: Path) -> bool:
    return subprocess.run(["git", "remote", "get-url", "origin"], cwd=root, capture_output=True,
                          check=False).returncode == 0


def ci_off(root: Path) -> bool:
    try:
        return read(root / CONFIG).get("ci") == "off"
    except GenerationError:
        return False


def unasked(root: Path) -> bool:
    """Whether a fleet cast off here would build slices it can never merge: a harbour with no `origin` and no
    `"ci": "off"`. Not a harbour at all — no git, no `harbour.json` — is nothing this can settle."""
    if not (root / ".git").exists() or not (root / CONFIG).is_file():
        return False
    return not has_remote(root) and not ci_off(root)


def add_remote(root: Path, url: str, now: bool = True) -> str:
    """`origin`, set to the URL a person gave; what to do next, or a refusal saying why not.

    Then published — created on GitHub where it is missing, and main pushed — so the forge has a trunk whose
    CI the harbourmaster can read before the first merge. Not `now` when the project is still being made:
    `publishing` does it once `./init`'s work is committed."""
    url = url.strip()
    if not url:
        raise ValueError("a remote is a URL: git@github.com:you/name.git, or https://github.com/you/name.git")
    if has_remote(root):
        raise ValueError("this repository has an `origin` already; `git remote -v` says where")
    done = subprocess.run(["git", "remote", "add", "origin", url], cwd=root, capture_output=True, text=True,
                          check=False)
    if done.returncode != 0:
        said = (done.stderr or done.stdout).strip().splitlines()
        raise ValueError(f"git would not add it: {said[-1] if said else 'it gave no reason'}")
    lines: list[str] = []
    if now:
        publish(root, lines.append)
    return " ".join([f"origin is {url}.", *lines])


def publish(root: Path, say: Callable[[str], None]) -> None:
    """`main` pushed to `origin`, the repository created first where it is not there — on GitHub with `gh`, on a
    Gitea with `GITEA_TOKEN` (`ensure_gitea`): what the cloud
    targets' `bootstrap.py push` has always done at the end of `./init`, for a target that deploys nothing.

    game-club-manager-new was given a remote on the board and nothing ever created it: a remote that does not
    exist is one the harbourmaster cannot read trunk's CI on, so its first merge would have been refused.
    Private, as the cloud targets make it. Anything that goes wrong is said, never raised — the project is
    made either way, and pushing is one command a person can run afterwards."""
    url = remote_url(root)
    if not url:
        return
    env = login_environment(root=root)

    def run(*argv: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(list(argv), cwd=root, env=env, capture_output=True, text=True, check=False)

    found = GITHUB.search(url)
    if found and shutil.which("gh", path=env.get("PATH")) and run("gh", "repo", "view", found["repository"]).returncode:
        made = run("gh", "repo", "create", found["repository"], "--private")
        if made.returncode:
            say(f"{found['repository']} is not on GitHub and could not be created ({last_line(made)}). Create it, "
                "empty, then `git push -u origin main`; until then the fleet's first merge is refused.")
            return
        say(f"Created {found['repository']} on GitHub, private.")
    elif not found and (other := HTTPS.match(url)) and not ensure_gitea(other, env.get("GITEA_TOKEN", ""), say):
        return
    pushed = run("git", "push", "-u", "origin", "HEAD")
    if pushed.returncode:
        # On a forge nothing here could create it on — no token, or not a Gitea — say how it gets made:
        # moustache-rating-app's fleet cast off onto a remote that did not exist and read it as a forge it
        # could not reach.
        if not found and HTTPS.match(url) and not env.get("GITEA_TOKEN"):
            first = "Create the repository, empty — or set GITEA_TOKEN where the board runs, so it can — then"
        else:
            first = "Once the repository exists and you can push to it, run"
        say(f"main was not pushed to {url} ({last_line(pushed)}). {first} `git push -u origin main`; until then "
            "the fleet cannot claim work or merge it.")
        return
    say(f"Pushed main to {url}. Each merge the fleet makes is pushed there, and trunk's CI is read there.")


def gitea(api: str, token: str, method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
    """One call on a Gitea's API: its status and its JSON, `0` where the forge could not be reached."""
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(f"{api}{path}", data=data, method=method,
                                     headers={"Authorization": f"token {token}", "Content-Type": "application/json",
                                              "User-Agent": "slipwai"})
    try:
        with urllib.request.urlopen(request, timeout=20) as answer:
            return answer.status, json.loads(answer.read() or b"{}")
    except urllib.error.HTTPError as error:
        with error:
            return error.code, {}
    except (urllib.error.URLError, OSError, ValueError):
        return 0, {}


def ensure_gitea(found: re.Match[str], token: str, say: Callable[[str], None]) -> bool:
    """A remote on a forge that is not GitHub, created on it where it is a Gitea and the repository is not
    there — private, as the cloud targets' `bootstrap.py push` makes it, and by the same calls. False only
    where it was found missing and could not be made, which is said; anything not known to be a Gitea, or no
    `GITEA_TOKEN`, is left to the push, which says what the forge answers."""
    if not token:
        return True
    api, repository = f"{found['scheme']}://{found['host']}/api/v1", found["repository"]
    if gitea(api, token, "GET", "/version")[0] != 200:
        return True
    # Only a 404 means it is not there. Anything else — a token refused, a proxy in the way — is no reason to
    # try making what may exist; the push says what it is.
    if gitea(api, token, "GET", f"/repos/{repository}")[0] != 404:
        return True
    owner, name = repository.split("/", 1)
    me = gitea(api, token, "GET", "/user")[1].get("login")
    made, _ = gitea(api, token, "POST", "/user/repos" if me == owner else f"/orgs/{owner}/repos",
                    {"name": name, "private": True, "default_branch": "main"})
    if made >= 300 or made == 0:
        answered = made or "nothing"
        say(f"{repository} is not on {found['host']} and could not be created (the forge answered {answered}). "
            "Create it, empty, then `git push -u origin main`; until then the fleet cannot claim work or merge it.")
        return False
    say(f"Created {repository} on {found['host']}, private.")
    return True


def unpublished(root: Path) -> bool:
    """An `origin` nothing has ever been pushed to or fetched from: no `refs/remotes/origin/*` at all. Every
    claim a captain takes is a push there, so a fleet cast off onto it waits for ever on its first claim."""
    if not has_remote(root):
        return False
    refs = subprocess.run(["git", "for-each-ref", "--count=1", "refs/remotes/origin/"], cwd=root,
                          capture_output=True, text=True, check=False)
    return refs.returncode == 0 and not refs.stdout.strip()


def ready_to_sail(root: Path) -> None:
    """Before Cast off and Continue the build: no remote and no `"ci": "off"` is refused with the question
    (`ASK`); an `origin` never published is published now, and where that still leaves nothing there the
    button is refused with what was said — every claim a captain takes is a push there, and a fleet sailed
    onto a missing one waits for ever."""
    if unasked(root):
        raise ValueError(ASK)
    if not unpublished(root):
        return
    lines: list[str] = []
    publish(root, lines.append)
    if unpublished(root):
        raise ValueError(" ".join(lines) or f"nothing has been pushed to origin ({remote_url(root)}) yet")


def publishing(root: Path) -> tuple[Step, ...]:
    """The step that publishes, for after `./init`'s commit; none where there is no `origin` to publish to —
    a target that deploys is given its remote by `./init` itself, and its bootstrap pushes."""
    if not has_remote(root):
        return ()
    return (Step([], "", lambda code: "", "init", stops=False,
                 session=lambda fitting: published(root, fitting.say)),)


def published(root: Path, say: Callable[[str], None]) -> int:
    """`publish` as a step: always 0, because what went wrong is said and the project is made either way."""
    publish(root, say)
    return 0


def remote_url(root: Path) -> str:
    """`origin` as it was given, not as `insteadOf` rewrites it: the forge is named by what the person typed."""
    done = subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=root, capture_output=True,
                          text=True, check=False)
    return done.stdout.strip() if done.returncode == 0 else ""


def last_line(done: subprocess.CompletedProcess[str]) -> str:
    said = (done.stderr or done.stdout).strip().splitlines()
    return said[-1] if said else f"exit {done.returncode}"


def given(root: Path, url: str) -> str:
    """The remote typed when the project was made, added for a target that deploys nothing, or `""`.

    A target that deploys is handed it by `./init`, which pushes there as its last step. Every other target
    was handed nothing, and its fleet refused every merge for want of the remote the person had typed."""
    if not url.strip():
        return ""
    try:
        return add_remote(root, url, now=False)
    except ValueError as refused:
        return f"The remote was not added ({refused}); the board asks for it again before the fleet sails."


def no_ci(root: Path) -> str:
    """`"ci": "off"` in `harbour.json`, a person's word that this project has no CI to read."""
    held = read(root / CONFIG)
    held["ci"] = "off"
    write(root / CONFIG, held)
    return ("harbour.json says `\"ci\": \"off\"`: each merge is granted unverified, and the board says so rather "
            "than calling trunk green.")


def card(root: Path) -> str:
    """The question, above the strip, while it stands; nothing once it is answered."""
    if not unasked(root):
        return ""
    return ('<div class="card" id="remote-card"><h2>Before the fleet sails: where is trunk&#8217;s CI?</h2>'
            f'<p>{esc(ASK)}</p><div class="ask"><input id="remote-url" placeholder="git@github.com:you/name.git">'
            '<button class="go" id="remote-add">Add the remote</button>'
            '<button class="install" id="ci-off">This project has no CI</button></div></div>')
