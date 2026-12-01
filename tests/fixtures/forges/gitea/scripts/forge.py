#!/usr/bin/env python3
"""A forge script for the suite's stand-in Gitea: `ensure-repo` of contract 1, and nothing else.

Not the published gitea package, which lives in its own repository: the keel's tests may not depend on a
package it does not pin. This answers what the keel asks at Cast off by the same calls and the same exit
codes — 0 done, 1 failed, 2 usage, 3 not here, 4 the token missing or refused or the forge unreachable.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request


def call(method: str, url: str, body: object | None = None) -> int:
    """One request with GITEA_TOKEN; its status. A missing or refused token, or no answer, exits 4."""
    token = os.environ.get("GITEA_TOKEN", "")
    if not token:
        print("forge.py: GITEA_TOKEN is not set: make a token on the Gitea and export GITEA_TOKEN", file=sys.stderr)
        raise SystemExit(4)
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"token {token}", "Content-Type": "application/json", "User-Agent": "slipwai-forge-gitea"})
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            return int(answer.status)
    except urllib.error.HTTPError as error:
        with error:
            if error.code in (401, 403):
                print(f"forge.py: the Gitea refused GITEA_TOKEN ({error.code}): export a new one", file=sys.stderr)
                raise SystemExit(4) from None
            return int(error.code)
    except (urllib.error.URLError, OSError):
        print(f"forge.py: {url} could not be reached: check the remote and the network", file=sys.stderr)
        raise SystemExit(4) from None


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "ensure-repo":
        return 3 if argv else 2
    if argv[1:] != ["--private"]:
        print("forge.py: this stand-in makes private repositories only: pass --private", file=sys.stderr)
        return 2
    remote = subprocess.run(["git", "config", "--get", "remote.origin.url"], capture_output=True, text=True,
                            check=False).stdout.strip()
    split = urllib.parse.urlsplit(remote)
    path = split.path.strip("/").removesuffix(".git")
    api = f"{split.scheme}://{split.netloc}/api/v1"
    if call("GET", f"{api}/repos/{path}") == 200:
        print(json.dumps({"repository": path, "created": False}))
        return 0
    status = call("POST", f"{api}/user/repos", {"name": path.split("/")[-1], "private": True,
                                                "default_branch": "main"})
    if status not in (200, 201):
        print(f"forge.py: {path} could not be created ({status}): create it, empty, then git push -u origin main",
              file=sys.stderr)
        return 1
    print(json.dumps({"repository": path, "created": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
