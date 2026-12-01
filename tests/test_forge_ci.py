"""Trunk's CI read through the project's own forge, and never with `gh` for a remote that is not GitHub (26.2).

Before phase 26 the harbourmaster asked `gh run list` whatever `origin` was. A project on a Gitea asked
GitHub's client about a repository GitHub had never heard of, read "unasked" at every merge, and was told
to run `gh auth login`, which could never have helped. These run the project's copies of the scripts, in a
project laid out as a generated one is, and read what each would run — never running a forge or `gh`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT

AGENTS = TOOLKIT_ROOT / "scripts/agents"
#: What each case asks the project's scripts, in a child, so no module state is shared between cases.
ASK = """import json, sys
sys.path.insert(0, "scripts/agents")
import harbourmaster, mender, session
from pathlib import Path
argv, why = harbourmaster.ci_command("main")
log = mender.failed_log("https://forge.example/me/demo/actions/runs/7", Path.cwd() / "mend" / "w")
print(json.dumps({"argv": argv, "why": why, "way": harbourmaster.unread_way(), "log": log,
                  "controls": list(session.control_paths()), "workflows": list(mender.workflows())}))
"""
#: A project's `scripts/forge.py` that says where its CI lives and hands back a failed log.
FORGE = """import json, sys
if sys.argv[1] == "describe":
    print(json.dumps({"contract": 1, "forge": "gitea", "ci": {"dialect": "actions",
                      "directory": ".forgejo/workflows", "also": [".gitea/workflows"]}}))
elif sys.argv[1] == "failed-log":
    print("the failed job's log for " + sys.argv[3])
else:
    raise SystemExit(3)
"""


class ForgeCITest(unittest.TestCase):
    def setUp(self) -> None:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.root = Path(held.name)
        (self.root / "project.json").write_text('{"name": "demo"}', encoding="utf-8")
        place = self.root / "scripts/agents"
        place.mkdir(parents=True)
        for script in AGENTS.glob("*.py"):
            (place / script.name).write_text(script.read_text(encoding="utf-8"), encoding="utf-8")
        (self.root / "mend").mkdir()
        subprocess.run(["git", "init", "--quiet"], cwd=self.root, check=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        gh = self.bin / "gh"
        gh.write_text("#!/bin/sh\necho 'the run log, from gh'\n", encoding="utf-8")
        gh.chmod(0o755)

    def origin(self, url: str) -> None:
        subprocess.run(["git", "remote", "add", "origin", url], cwd=self.root, check=True)

    def choose(self, name: str) -> None:
        (self.root / "project.json").write_text(json.dumps({"name": "demo", "forge": name}), encoding="utf-8")
        (self.root / "scripts/forge.py").write_text(FORGE, encoding="utf-8")

    def asked(self) -> dict:
        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"}
        done = subprocess.run([sys.executable, "-c", ASK], cwd=self.root, capture_output=True, text=True, env=env,
                              check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout.strip().splitlines()[-1])

    def test_a_gitea_remote_with_no_forge_is_never_asked_with_gh(self) -> None:
        self.origin("https://git.example.dev/me/demo.git")
        found = self.asked()
        self.assertEqual(found["argv"], [])
        self.assertIn("CI unread: no forge for git.example.dev", found["why"])
        self.assertIn("slipwai forge install gitea", found["why"])
        self.assertNotIn("gh auth login", found["why"] + found["way"])
        self.assertEqual(found["log"], "", "the mender asks no gh for a failed log off GitHub")

    def test_a_chosen_forge_is_asked_through_the_project_s_forge_py(self) -> None:
        self.origin("https://git.example.dev/me/demo.git")
        self.choose("gitea")
        found = self.asked()
        self.assertEqual(found["argv"][1:], ["scripts/forge.py", "ci-runs", "--branch", "main", "--limit", "20"])
        self.assertNotIn("gh auth login", found["way"])
        self.assertIn("forge's credential", found["way"])
        self.assertIn("the failed job's log for https://forge.example/me/demo/actions/runs/7",
                      Path(found["log"]).read_text(encoding="utf-8"))

    def test_the_forge_s_ci_paths_are_guarded_beside_github_s(self) -> None:
        self.choose("gitea")
        found = self.asked()
        self.assertIn(".forgejo/workflows", found["controls"])
        self.assertEqual(found["controls"].count(".gitea/workflows"), 1)
        self.assertEqual(found["workflows"], [".github/workflows/", ".forgejo/workflows/", ".gitea/workflows/"])

    @unittest.skipIf(sys.platform == "win32", "the stand-in gh is a shell script, which Windows does not run")
    def test_github_with_no_forge_reads_ci_with_gh_as_it_always_has(self) -> None:
        self.origin("git@github.com:me/demo.git")
        found = self.asked()
        self.assertEqual(found["argv"][:3], ["gh", "run", "list"])
        self.assertIn("gh auth login", found["way"])
        self.assertEqual(found["controls"][:5], ["Makefile", "scripts", "tools", ".github/workflows",
                                                 ".gitea/workflows"])
        self.assertEqual(found["workflows"], [".github/workflows/"])

    @unittest.skipIf(sys.platform == "win32", "the stand-in gh is a shell script, which Windows does not run")
    def test_a_person_s_ci_gh_keeps_gh_whatever_the_remote(self) -> None:
        self.origin("https://git.example.dev/me/demo.git")
        (self.root / "harbour.json").write_text('{"ci": "gh"}', encoding="utf-8")
        self.assertEqual(self.asked()["argv"][:3], ["gh", "run", "list"])

    def test_forge_none_keeps_every_path_it_had(self) -> None:
        self.origin("https://git.example.dev/me/demo.git")
        (self.root / "project.json").write_text('{"name": "demo", "forge": "none"}', encoding="utf-8")
        found = self.asked()
        self.assertNotIn("no forge for", found["why"])


if __name__ == "__main__":
    unittest.main()
