"""The conformance profile a forge package is held to, run over the toy forge and packages this suite breaks.

Slow, and in the Makefile's `SLOW` list for it: every case starts interpreters — the probe that imports the
package, and `forge.py` once per verb against a stand-in served on `127.0.0.1`. No case reaches a network
or needs an account, which is the point of the profile.

What is proved is the suite, not any forge: `packages/toy-forge` is what `slipwai package new --kind forge`
writes, and every broken package here is a copy of it with one thing taken away or turned wrong.
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import checkout_packages

from slipwai import package_new
from slipwai.conformance.__main__ import main
from slipwai.conformance.forge import CHECKS, check

TOY = checkout_packages.PACKAGES / "toy-forge"
#: A forge spoken to through a command-line tool rather than HTTP, as a GitHub forge speaks through `gh`:
#: the contract run with the tool stubbed on `PATH`.
THROUGH_A_TOOL = '''import json, shutil, subprocess, sys
NOT_HERE = ("failed-log", "set-variable", "set-secret", "ensure-environment", "dispatch", "oidc-subject")
argv = sys.argv[1:]
if argv[:1] and argv[0] in NOT_HERE:
    raise SystemExit(3)
if argv[:1] == ["describe"]:
    print(json.dumps({"contract": 1, "forge": "toy-forge", "host": "127.0.0.1", "api": "via the tool",
                      "repository": "slipwai/conformance", "identity": "stored",
                      "ci": {"dialect": "actions", "directory": ".github/workflows"}, "capabilities": []}))
elif argv[:1] == ["ci-runs"]:
    tool = shutil.which("toyctl") or "toyctl"  # by PATHEXT: on Windows the tool is `toyctl.cmd`, or `gh.exe`
    print(subprocess.run([tool, "runs", "--json"], capture_output=True, text=True, check=True).stdout)
else:
    raise SystemExit(2)
'''


def copied(into: Path) -> Path:
    """The toy forge, copied somewhere a case may break it."""
    place = into / "toy-forge"
    shutil.copytree(TOY, place)
    return place


class ProfileTest(unittest.TestCase):
    def setUp(self) -> None:
        self.area = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.area, True)

    def test_the_toy_forge_passes_every_check(self) -> None:
        report = check(TOY)
        self.assertEqual(report.findings, dict.fromkeys(CHECKS, []))
        self.assertTrue(report.passed)

    def test_what_package_new_writes_passes_every_check(self) -> None:
        package_new.write("forge", "harbour", self.area, "9.1")
        report = check(self.area / "harbour")
        self.assertEqual(report.findings, dict.fromkeys(CHECKS, []))

    def test_a_forge_spoken_to_through_a_tool_is_run_with_the_tool_stubbed(self) -> None:
        place = copied(self.area)
        (place / "scripts/forge.py").write_text(THROUGH_A_TOOL, encoding="utf-8")
        runs = [{"status": "completed", "conclusion": "success", "headSha": "a" * 40, "workflowName": "verify",
                 "url": "https://forge.example/1"}]
        (place / "conformance/stand-in.json").write_text(json.dumps(
            {"routes": {}, "tools": {"toyctl": [{"args": ["runs"], "stdout": json.dumps(runs)}]}}), encoding="utf-8")
        report = check(place)
        self.assertEqual(report.findings["contract"], [])

    def test_a_broken_forge_has_every_fault_named_at_once(self) -> None:
        place = copied(self.area)
        script = place / "scripts/forge.py"
        text = script.read_text(encoding="utf-8")
        # describe asks the network and names the wrong forge; ci-runs drops a field; an unclaimed verb exits
        # 1 where the contract says 3; and the script reaches past the standard library.
        text = text.replace('def describe(remote: str) -> dict:\n    """Which forge, which repository, and the '
                            'facts about the forge. No network."""\n',
                            'def describe(remote: str) -> dict:\n    """Asks."""\n'
                            '    call("GET", api_of(*parsed(remote)[:2]) + "/repos/" + parsed(remote)[2])\n')
        text = text.replace('"forge": FORGE, "host"', '"forge": "other", "host"')
        text = text.replace('"workflowName": run.get("workflow"), ', "")
        text = text.replace('NOT_HERE = ("failed-log", ', 'NOT_HERE = (')
        text = text.replace("import json\n", "import json\nimport yaml  # noqa\n", 1)
        script.write_text(text, encoding="utf-8")
        report = check(place)
        said = "\n".join(report.findings["contract"] + report.findings["scripts"])
        for expected in ("`describe` made 1 request(s)", "says forge is 'other'", "run 0 is not",
                         "`forge.py failed-log` exited", "imports yaml"):
            self.assertIn(expected, said)
        self.assertFalse(report.passed)

    def test_no_stand_in_is_a_contract_finding_naming_the_file(self) -> None:
        place = copied(self.area)
        (place / "conformance/stand-in.json").unlink()
        self.assertIn("ships no conformance/stand-in.json", check(place).findings["contract"][0])

    def test_a_script_that_is_not_shipped_fails_scripts_and_the_contract_is_not_run(self) -> None:
        place = copied(self.area)
        (place / "scripts/forge.py").unlink()
        report = check(place)
        self.assertIn("scripts/forge.py names scripts/forge.py, which this package does not ship",
                      report.findings["scripts"])
        self.assertIn("contract", report.not_run)

    def test_a_declaration_the_keel_does_not_read_stops_what_reads_against_it(self) -> None:
        place = copied(self.area)
        (place / "forge.json").write_text(json.dumps({"name": "toy-forge", "kind": "forge"}), encoding="utf-8")
        report = check(place)
        self.assertTrue(report.findings["declaration"])
        self.assertEqual(sorted(report.not_run), ["contract", "protocol", "scripts"])


class CommandTest(unittest.TestCase):
    def test_the_command_passes_the_toy_and_exits_1_on_a_broken_one(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--forge", str(TOY)]), 0)
        self.assertIn("contract    ok", out.getvalue())
        with tempfile.TemporaryDirectory() as scratch:
            place = copied(Path(scratch))
            (place / "conformance/stand-in.json").unlink()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["--forge", str(place)]), 1)
        self.assertIn("contract    FAILED", out.getvalue())


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
