"""The conformance profile a forge package is held to: five checks, in the order a publisher meets them.

1. **declaration** — `forge.json` is a manifest this keel reads, and its name is the directory it is in.
   Nothing that reads against it runs if it fails.
2. **protocol** — the module imports, exports `FORGE`, and answers what every forge owes. In a child
   (`forge_probe`), because importing a package runs its code, as a target's probe is.
3. **scripts** — every file `scripts` names is shipped, `scripts/forge.py` among them, and that file is the
   standard library only and reads no `/dev/tty`, because it runs inside a project on every platform.
4. **contract** — `forge.py` run against the package's stand-in, served on this machine (`forge_contract`).
5. **version** — `VERSION`, `CHANGELOG.md` and `changelog.d/` agree, as every package of every kind.

What is **not** here, as with a target: anything that reaches the forge. The stand-in is the forge's answers
as the publisher wrote them down, so a pass proves the script speaks the contract over those answers — not
that the forge still gives them, which is the package's own integration test to keep.
"""
from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from ..forge_shape import validate
from . import child
from .forge_contract import check as contract
from .run import CORE_PATH
from .version_rule import problems

MANIFEST = "forge.json"
#: The checks, in the order they run and are reported.
CHECKS = ("declaration", "protocol", "scripts", "contract", "version")
#: The ones that read against the declaration, and so are not run without one.
READ_AGAINST = ("protocol", "scripts", "contract")
UNDECLARED = "its forge.json is not one this keel reads, so there is nothing to read its answers against"
#: Why the contract was not run: there is no `forge.py` to run it against.
NO_SCRIPT = "the package's FORGE names no scripts/forge.py that it ships, so there is nothing to run"


@dataclass
class Report:
    """What each check found. Empty findings is a pass; `not_run` says why one was not checked."""

    name: str
    findings: dict[str, list[str]] = field(default_factory=dict)
    not_run: dict[str, str] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return not self.not_run and not any(self.findings.values())

    def count(self) -> int:
        return sum(len(found) for found in self.findings.values())


def declaration(package: Path) -> tuple[dict | None, list[str]]:
    """The manifest this keel reads, or the one line saying why it is not one."""
    path = package / MANIFEST
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        return None, [f"{package} holds no {MANIFEST}, so it is not a forge package"]
    except (ValueError, UnicodeDecodeError) as error:
        return None, [f"{path} is not valid JSON: {error}"]
    try:
        validate(manifest)
    except ValueError as error:
        return None, [str(error)]
    if manifest["name"] != package.name:
        return None, [f"{MANIFEST}'s name is {manifest['name']}, and its directory is {package.name}. The two are "
                      f"one thing: a project records the forge by the name its directory is called"]
    return manifest, []


def probed(package: Path, name: str) -> tuple[dict[str, list[str]], dict[str, str], str | None]:
    """The two checks that need the package imported, in an interpreter of their own, and the path of the
    `forge.py` they found. A probe that cannot report is both checks not run — never a pass."""
    path = os.pathsep.join([str(CORE_PATH), *filter(None, [os.environ.get("PYTHONPATH")])])
    with tempfile.TemporaryDirectory(prefix="slipwai-forge-") as scratch:
        destination = Path(scratch) / "report.json"
        done = child.run("slipwai.conformance.forge_probe", [str(package), name, str(destination)],
                         {**os.environ, "PYTHONPATH": path})
        try:
            said = json.loads(destination.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            said = None
    if not isinstance(said, dict) or not all(isinstance(said.get(key), dict) for key in ("findings", "not_run")):
        why = (f"the probe for {name} did not report (exit {done.returncode}); the package's import is the "
               f"likely cause if it ended the process. Last line: {done.last_line()}")
        return {}, dict.fromkeys(("protocol", "scripts"), why), None
    script = said.get("script")
    return said["findings"], {key: str(value) for key, value in said["not_run"].items()}, \
        script if isinstance(script, str) else None


def check(package: Path) -> Report:
    """Run the five against the package in `package`, and say what each found."""
    whole = package.resolve()
    report = Report(whole.name)
    manifest, refused = declaration(whole)
    report.findings["declaration"] = refused
    if manifest is None:
        report.not_run.update(dict.fromkeys(READ_AGAINST, UNDECLARED))
    else:
        findings, not_run, script = probed(whole, manifest["name"])
        report.findings.update({key: value for key, value in findings.items() if key in ("protocol", "scripts")})
        report.not_run.update({key: value for key, value in not_run.items() if key in ("protocol", "scripts")})
        if script is None:
            report.not_run["contract"] = report.not_run.get("scripts", NO_SCRIPT)
        else:
            report.findings["contract"] = contract(whole, manifest, Path(script))
    report.findings["version"] = problems(whole)
    return Report(report.name, {name: report.findings[name] for name in CHECKS if name in report.findings},
                  {name: report.not_run[name] for name in CHECKS if name in report.not_run})


__all__ = ["CHECKS", "Report", "check"]
